#!/usr/bin/env python3
"""Agenten-Fabrik: Erzeuger fuer Regel-Agenten auf GitHub Actions.

Liest fabrik/aufgaben.json (Registry), startet alle faelligen Agenten,
sammelt Ergebnisse, bewertet Leben/Sterben und loggt Geburt/Tod.

Ehrlich: Regel-Agenten denken nicht. Sie fuehren Regeln aus, die ein
Mensch/eine KI ihnen gegeben hat. Takt ist 15 Minuten (GitHub Actions),
nicht Echtzeit. Nur oeffentliche Daten, keine API-Schluessel, kein
Echtgeld, keine Anmeldungen, kein Spam. Paper-Gewinn ist kein Einkommen.

Handel: Nur der HANDEL-Agent ruft die Paper-Bot-Logik auf
(bot/paper_bot.py) und oeffnet/schliesst Paper-Positionen. SCAN und
WAECHTER lesen nur und melden; sie handeln nie. So gibt es kein
doppeltes Trading.

Neuer Agent = neuer Eintrag in aufgaben.json mit bekanntem Typ
(handel, scan, crawler, waechter, radar, bericht), ohne Codeaenderung.

Leben/Sterben: Ein Agent mit kill_nach_tagen_ohne_ergebnis wird
abgeschaltet, wenn seit Geburt bzw. letztem Ergebnis so viele Tage
ohne Ergebnis vergangen sind. Kern-Agenten (HANDEL, WAECHTER, BERICHT)
haben null = nie automatisch abschalten.

Dateien werden nur bei Ereignissen geschrieben (Ergebnis, Geburt, Tod,
Tagesbericht, stuendliche Crawler-Daten), damit der Workflow nicht alle
15 Minuten einen Commit erzeugt. Die Takt-Steuerung laeuft ueber
Zeit-Slots (Minute des Tages), nicht ueber gespeicherte Laufzeiten.
"""
from __future__ import annotations

import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REGISTRY_PATH = HERE / "aufgaben.json"
STATUS_PATH = HERE / "STATUS.md"
JOURNAL_PATH = HERE / "JOURNAL.md"
RESULTS_DIR = HERE / "ergebnisse"
BOT_STATE_PATH = ROOT / "bot" / "state.json"
BEKANNTE_TYPEN = {"handel", "scan", "crawler", "waechter", "radar", "bericht"}
FNG_URL = "https://api.alternative.me/fng/?limit=1"
SLOT_MINUTEN = 15


def _bot():
    sys.path.insert(0, str(ROOT / "bot"))
    import paper_bot  # noqa: E402
    return paper_bot


# ---------- Registry ----------
def lade_registry(pfad=REGISTRY_PATH):
    daten = json.loads(Path(pfad).read_text())
    agenten = daten.get("agenten")
    if not isinstance(agenten, list) or not agenten:
        raise ValueError("Registry ohne Agenten")
    namen = set()
    for a in agenten:
        for feld in ("name", "typ", "takt_minuten", "aktiv", "geboren"):
            if feld not in a:
                raise ValueError(f"Agent ohne Feld {feld}: {a!r}")
        if a["typ"] not in BEKANNTE_TYPEN:
            raise ValueError(f"Unbekannter Typ {a['typ']} bei {a['name']}")
        if a["name"] in namen:
            raise ValueError(f"Doppelter Agentenname {a['name']}")
        namen.add(a["name"])
        a.setdefault("parameter", {})
        a.setdefault("kill_nach_tagen_ohne_ergebnis", 14)
        bew = a.setdefault("bewertung", {})
        for feld, start in (("laeufe", 0), ("ergebnisse", 0),
                            ("letzter_lauf", None), ("letztes_ergebnis", None)):
            bew.setdefault(feld, start)
    return daten


def ist_faellig(agent, jetzt):
    """Slot-Logik: faellig, wenn der aktuelle 15-Minuten-Slot auf den
    Takt des Agenten faellt (Minute des Tages modulo Takt < 15)."""
    if not agent["aktiv"]:
        return False
    takt = int(agent["takt_minuten"])
    if takt <= SLOT_MINUTEN:
        return True
    minute_des_tages = jetzt.hour * 60 + jetzt.minute
    return (minute_des_tages % takt) < SLOT_MINUTEN


def pruefe_sterben(agent, jetzt):
    """True, wenn der Agent nach der Kill-Regel abgeschaltet wird."""
    grenze = agent.get("kill_nach_tagen_ohne_ergebnis")
    if not agent["aktiv"] or grenze is None:
        return False
    bezug = agent["bewertung"].get("letztes_ergebnis") or agent["geboren"]
    bezug_dt = datetime.fromisoformat(str(bezug).replace("Z", "+00:00"))
    if bezug_dt.tzinfo is None:
        bezug_dt = bezug_dt.replace(tzinfo=timezone.utc)
    return (jetzt - bezug_dt).days >= int(grenze)


# ---------- oeffentliche Daten ----------
def hole_json(url, timeout=20):
    req = urllib.request.Request(
        url, headers={"User-Agent": "paper-spread-scanner-fabrik",
                      "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


# ---------- Agenten (jeder gibt (ergebnis_text|None, daten|None) zurueck) ----------
def agent_handel(agent, jetzt, kontext):
    bot = kontext.get("bot") or _bot()
    ergebnis = bot.run_once(dry_run=kontext.get("dry_run", False))
    if ergebnis["events"]:
        return ("; ".join(ergebnis["events"]),
                {"equity": round(ergebnis["equity"], 2),
                 "offen": ergebnis["open"], "geschlossen": ergebnis["closed"]})
    return None, None


def agent_scan(agent, jetzt, kontext):
    bot = kontext.get("bot") or _bot()
    fetch = kontext.get("fetch_candles") or bot.fetch_candles
    treffer = []
    for symbol in agent["parameter"].get("symbole", bot.SYMBOLS):
        try:
            kerzen = fetch(symbol)
        except Exception:
            continue
        if len(kerzen) < 60:
            continue
        signal, info = bot.find_signal(kerzen)
        if signal:
            treffer.append({"symbol": symbol, "signal": signal,
                            "kurs": info["close"],
                            "rsi": round(info["rsi"], 1) if info["rsi"] else None})
    if treffer:
        text = ", ".join(f"{t['symbol']} {t['signal']} RSI {t['rsi']}"
                         for t in treffer)
        return f"Setup(s) gefunden (nur Meldung, kein Handel): {text}", treffer
    return None, None


def agent_crawler(agent, jetzt, kontext):
    bot = kontext.get("bot") or _bot()
    fetch = kontext.get("fetch_candles") or bot.fetch_candles
    hole = kontext.get("hole_json") or hole_json
    kurse = {}
    for symbol in agent["parameter"].get("symbole", bot.SYMBOLS):
        try:
            kerzen = fetch(symbol)
            if kerzen:
                kurse[symbol] = kerzen[-1]["close"]
        except Exception:
            continue
    fng = None
    try:
        daten = hole(FNG_URL)
        eintrag = (daten.get("data") or [{}])[0]
        fng = {"wert": int(eintrag["value"]),
               "label": eintrag.get("value_classification")}
    except Exception:
        pass
    if not kurse and fng is None:
        return None, None
    daten = {"zeit": jetzt.isoformat(), "kurse": kurse, "fear_greed": fng}
    text = f"Kurse {kurse}" + (f", Fear&Greed {fng['wert']} ({fng['label']})"
                               if fng else "")
    return text, daten


def agent_waechter(agent, jetzt, kontext):
    bot = kontext.get("bot") or _bot()
    fetch = kontext.get("fetch_candles") or bot.fetch_candles
    zustand_pfad = kontext.get("bot_state_path") or BOT_STATE_PATH
    if not Path(zustand_pfad).exists():
        return None, None
    zustand = json.loads(Path(zustand_pfad).read_text())
    offene = zustand.get("open") or []
    if not offene:
        return None, None
    meldungen = []
    for pos in offene:
        try:
            kerzen = fetch(pos["symbol"])
            kurs = kerzen[-1]["close"] if kerzen else pos["entry"]
        except Exception:
            kurs = pos["entry"]
        r_dist = pos["entry"] - pos["initial_stop"]
        gain_r = (kurs - pos["entry"]) / r_dist if r_dist else 0.0
        meldungen.append(
            f"{pos['symbol']} {pos['strategy']} Kurs {kurs:.6g} "
            f"({gain_r:+.2f}R), Stopp {pos['stop']:.6g}, "
            f"Ziel {pos['target']:.6g}, TRAIL gesichert "
            f"{pos.get('locked_r', -1)}R")
    return "Offene Paper-Positionen: " + "; ".join(meldungen), meldungen


def agent_radar(agent, jetzt, kontext):
    hole = kontext.get("hole_json") or hole_json
    treffer = []
    for quelle in agent["parameter"].get("quellen", []):
        try:
            daten = hole(quelle["url"])
        except Exception as exc:
            treffer.append({"quelle": quelle["name"], "fehler": str(exc)[:120]})
            continue
        wert = daten.get(quelle.get("feld", "total_count"))
        treffer.append({"quelle": quelle["name"], "treffer": wert})
    ok = [t for t in treffer if "treffer" in t]
    if not ok:
        return None, treffer
    text = ", ".join(f"{t['quelle']}: {t['treffer']} offene Treffer"
                     for t in ok)
    return f"Radar: {text} (nur Zaehlung, keine Anmeldung)", treffer


def agent_bericht(agent, jetzt, kontext):
    zustand_pfad = kontext.get("bot_state_path") or BOT_STATE_PATH
    zeilen = [f"# Fabrik-Tagesbericht {jetzt.strftime('%Y-%m-%d')}",
              "", "Regel-Agenten, Spielgeld, kein Einkommen.", ""]
    if Path(zustand_pfad).exists():
        zustand = json.loads(Path(zustand_pfad).read_text())
        geschlossen = zustand.get("closed") or []
        siege = sum(1 for c in geschlossen if c.get("pnl", 0) > 0)
        zeilen += [f"- Paper-Balance: ${zustand.get('balance', 0):.2f} "
                   f"von $1.000 Start",
                   f"- Offene Positionen: {len(zustand.get('open') or [])}",
                   f"- Geschlossene Trades: {len(geschlossen)} "
                   f"({siege} Gewinne / {len(geschlossen) - siege} Verluste)"]
    for a in kontext.get("agenten", []):
        bew = a["bewertung"]
        zeilen.append(f"- {a['name']} ({a['typ']}): "
                      f"{'aktiv' if a['aktiv'] else 'abgeschaltet'}, "
                      f"{bew['ergebnisse']} Ergebnisse, "
                      f"letztes {bew['letztes_ergebnis'] or 'nie'}")
    return "Tagesbericht geschrieben", "\n".join(zeilen) + "\n"


AGENTEN_FUNKTIONEN = {
    "handel": agent_handel,
    "scan": agent_scan,
    "crawler": agent_crawler,
    "waechter": agent_waechter,
    "radar": agent_radar,
    "bericht": agent_bericht,
}


# ---------- Erzeuger ----------
def render_status(registry, jetzt):
    zeilen = ["# Agenten-Fabrik Status", "",
              "Regel-Agenten auf GitHub Actions, 15-Minuten-Takt.",
              "Sie denken nicht; sie fuehren Regeln aus. Spielgeld,",
              "kein Einkommen, keine Schluessel, kein Echtgeld.", "",
              f"Stand: {jetzt.strftime('%Y-%m-%d %H:%M UTC')}", ""]
    for a in registry["agenten"]:
        bew = a["bewertung"]
        zeilen.append(
            f"- **{a['name']}** ({a['typ']}, alle {a['takt_minuten']} Min): "
            f"{'aktiv' if a['aktiv'] else 'ABGESCHALTET'}, "
            f"geboren {a['geboren']}, {bew['ergebnisse']} Ergebnisse, "
            f"letztes Ergebnis {bew['letztes_ergebnis'] or 'nie'}")
    return "\n".join(zeilen) + "\n"


def lauf(jetzt=None, kontext=None, dry_run=False):
    jetzt = jetzt or datetime.now(timezone.utc)
    kontext = dict(kontext or {})
    kontext["dry_run"] = dry_run
    registry = lade_registry(kontext.get("registry_path") or REGISTRY_PATH)
    kontext["agenten"] = registry["agenten"]
    ereignisse = []

    for agent in registry["agenten"]:
        if pruefe_sterben(agent, jetzt):
            agent["aktiv"] = False
            agent["gestorben"] = jetzt.date().isoformat()
            ereignisse.append(
                f"TOD {agent['name']}: abgeschaltet, "
                f"{agent['kill_nach_tagen_ohne_ergebnis']} Tage ohne Ergebnis")
            continue
        if not ist_faellig(agent, jetzt):
            continue
        agent["bewertung"]["laeufe"] += 1
        agent["bewertung"]["letzter_lauf"] = jetzt.isoformat()
        funktion = AGENTEN_FUNKTIONEN[agent["typ"]]
        try:
            text, daten = funktion(agent, jetzt, kontext)
        except Exception as exc:  # ein Agent darf die Fabrik nicht stoppen
            ereignisse.append(f"FEHLER {agent['name']}: {str(exc)[:160]}")
            continue
        if text:
            agent["bewertung"]["ergebnisse"] += 1
            agent["bewertung"]["letztes_ergebnis"] = jetzt.isoformat()
            ereignisse.append(f"{agent['name']}: {text}")
            if daten is not None and not dry_run:
                RESULTS_DIR.mkdir(exist_ok=True)
                ziel = RESULTS_DIR / f"{agent['name'].lower()}-latest.json"
                if isinstance(daten, str):
                    ziel = RESULTS_DIR / f"{agent['name'].lower()}-latest.md"
                    ziel.write_text(daten)
                else:
                    ziel.write_text(json.dumps(
                        {"zeit": jetzt.isoformat(), "agent": agent["name"],
                         "daten": daten}, indent=2) + "\n")

    geaendert = bool(ereignisse)
    if geaendert and not dry_run:
        REGISTRY_PATH.write_text(json.dumps(registry, indent=2,
                                            ensure_ascii=False) + "\n")
        with JOURNAL_PATH.open("a") as fh:
            for e in ereignisse:
                fh.write(f"- {jetzt.strftime('%Y-%m-%d %H:%M UTC')} {e}\n")
        STATUS_PATH.write_text(render_status(registry, jetzt))
    return {"ereignisse": ereignisse, "geaendert": geaendert,
            "agenten": [(a["name"], a["aktiv"]) for a in registry["agenten"]]}


if __name__ == "__main__":
    trocken = "--dry-run" in sys.argv
    ergebnis = lauf(dry_run=trocken)
    print(json.dumps(ergebnis, indent=2, ensure_ascii=False))
