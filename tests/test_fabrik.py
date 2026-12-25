"""Tests for the agent factory (fabrik/erzeuger.py). No network."""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "fabrik"))
sys.path.insert(0, str(ROOT / "bot"))
import erzeuger  # noqa: E402
import paper_bot  # noqa: E402


def agent(name="SCAN", typ="scan", takt=15, aktiv=True, geboren="2026-12-25",
          kill=14, letztes=None):
    return {"name": name, "typ": typ, "takt_minuten": takt, "aktiv": aktiv,
            "geboren": geboren, "kill_nach_tagen_ohne_ergebnis": kill,
            "parameter": {},
            "bewertung": {"laeufe": 0, "ergebnisse": 0,
                          "letzter_lauf": None, "letztes_ergebnis": letztes}}


def kerzen(n=80, start=100.0, schritt=0.1):
    out, preis = [], start
    for i in range(n):
        out.append({"ts": i, "open": preis, "high": preis + 0.2,
                    "low": preis - 0.2, "close": preis + schritt,
                    "volume": 10.0})
        preis += schritt
    return out



class FabrikTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self._orig = (erzeuger.REGISTRY_PATH, erzeuger.JOURNAL_PATH,
                      erzeuger.STATUS_PATH, erzeuger.RESULTS_DIR)

    def tearDown(self):
        (erzeuger.REGISTRY_PATH, erzeuger.JOURNAL_PATH,
         erzeuger.STATUS_PATH, erzeuger.RESULTS_DIR) = self._orig
        self.tmp.cleanup()

    def test_registry_laedt_start_agenten(self):
        reg = erzeuger.lade_registry()
        namen = [a["name"] for a in reg["agenten"]]
        assert namen == ["HANDEL", "SCAN", "CRAWLER", "WAECHTER", "RADAR",
                         "BERICHT"]
        # Nur HANDEL darf handeln; SCAN/WAECHTER sind andere Typen.
        typen = {a["name"]: a["typ"] for a in reg["agenten"]}
        assert typen["HANDEL"] == "handel"
        assert typen["SCAN"] != "handel" and typen["WAECHTER"] != "handel"


    def test_registry_lehnt_unbekannten_typ_ab(self):
        pfad = Path(self.tmp.name) / "aufgaben.json"
        pfad.write_text(json.dumps({"agenten": [agent(typ="zauber")]}))
        try:
            erzeuger.lade_registry(pfad)
            assert False, "ValueError erwartet"
        except ValueError:
            pass


    def test_faelligkeit_slots(self):
        um = lambda h, m: datetime(2026, 12, 25, h, m, tzinfo=timezone.utc)
        assert erzeuger.ist_faellig(agent(takt=15), um(10, 7))
        assert erzeuger.ist_faellig(agent(takt=60), um(10, 7))
        assert not erzeuger.ist_faellig(agent(takt=60), um(10, 22))
        assert erzeuger.ist_faellig(agent(takt=360), um(12, 7))
        assert not erzeuger.ist_faellig(agent(takt=360), um(13, 7))
        assert erzeuger.ist_faellig(agent(takt=1440), um(0, 7))
        assert not erzeuger.ist_faellig(agent(takt=1440), um(1, 7))
        assert not erzeuger.ist_faellig(agent(aktiv=False), um(10, 7))


    def test_kill_regel(self):
        jetzt = datetime(2026, 12, 25, tzinfo=timezone.utc)
        assert not erzeuger.pruefe_sterben(agent(geboren="2026-12-20"), jetzt)
        assert erzeuger.pruefe_sterben(agent(geboren="2026-12-01"), jetzt)
        # Ergebnis setzt die Frist zurueck.
        assert not erzeuger.pruefe_sterben(
            agent(geboren="2026-12-01", letztes="2026-12-24T00:00:00+00:00"),
            jetzt)
        # Kern-Agenten (kill=None) sterben nie automatisch.
        assert not erzeuger.pruefe_sterben(
            agent(geboren="2020-01-01", kill=None), jetzt)


    def test_scan_meldet_nur_handelt_nie(self):
        a = agent()
        a["parameter"] = {"symbole": ["BTCUSDT"]}
        zustand_vorher = (ROOT / "bot" / "state.json").read_text()
        text, daten = erzeuger.agent_scan(
            a, datetime.now(timezone.utc),
            {"bot": paper_bot, "fetch_candles": lambda s: kerzen()})
        # Kein Dip/Ausbruch in ruhigen Kerzen -> kein Ergebnis, kein Handel.
        assert text is None and daten is None
        assert (ROOT / "bot" / "state.json").read_text() == zustand_vorher


    def test_crawler_und_radar_mit_fake_daten(self):
        a = agent(name="CRAWLER", typ="crawler")
        a["parameter"] = {"symbole": ["BTCUSDT"]}
        text, daten = erzeuger.agent_crawler(
            a, datetime.now(timezone.utc),
            {"bot": paper_bot, "fetch_candles": lambda s: kerzen(),
             "hole_json": lambda url: {"data": [{"value": "15",
                                                 "value_classification":
                                                 "Extreme Fear"}]}})
        assert "Fear&Greed 15" in text and daten["kurse"]["BTCUSDT"] > 0

        r = agent(name="RADAR", typ="radar")
        r["parameter"] = {"quellen": [{"name": "q", "url": "https://x",
                                       "feld": "total_count"}]}
        text, daten = erzeuger.agent_radar(
            r, datetime.now(timezone.utc),
            {"hole_json": lambda url: {"total_count": 42}})
        assert "42 offene Treffer" in text


    def test_waechter_ohne_positionen_still(self):
        pfad = Path(self.tmp.name) / "state.json"
        pfad.write_text(json.dumps({"balance": 1000, "open": [], "closed": []}))
        text, daten = erzeuger.agent_waechter(
            agent(name="WAECHTER", typ="waechter"),
            datetime.now(timezone.utc),
            {"bot": paper_bot, "bot_state_path": pfad})
        assert text is None


    def test_lauf_bewertet_und_schaltet_ab(self):
        reg = {"agenten": [
            agent(name="ALT", geboren="2026-12-01"),
            agent(name="CRAWLER", typ="crawler", takt=60),
        ]}
        reg["agenten"][1]["parameter"] = {"symbole": ["BTCUSDT"]}
        pfad = Path(self.tmp.name) / "aufgaben.json"
        pfad.write_text(json.dumps(reg))
        erzeuger.REGISTRY_PATH = pfad
        erzeuger.JOURNAL_PATH = Path(self.tmp.name) / "JOURNAL.md"
        erzeuger.STATUS_PATH = Path(self.tmp.name) / "STATUS.md"
        erzeuger.RESULTS_DIR = Path(self.tmp.name) / "ergebnisse"
        jetzt = datetime(2026, 12, 25, 10, 7, tzinfo=timezone.utc)
        ergebnis = erzeuger.lauf(jetzt=jetzt, kontext={
            "registry_path": pfad, "bot": paper_bot,
            "fetch_candles": lambda s: kerzen(),
            "hole_json": lambda url: {"data": [{"value": "15",
                                                "value_classification": "Fear"}]}})
        assert any("TOD ALT" in e for e in ergebnis["ereignisse"])
        assert any(e.startswith("CRAWLER:") for e in ergebnis["ereignisse"])
        gespeichert = json.loads(pfad.read_text())
        alt, crawler = gespeichert["agenten"]
        assert alt["aktiv"] is False and "gestorben" in alt
        assert crawler["bewertung"]["ergebnisse"] == 1
        assert (Path(self.tmp.name) / "ergebnisse" / "crawler-latest.json").exists()


if __name__ == "__main__":
    unittest.main()
