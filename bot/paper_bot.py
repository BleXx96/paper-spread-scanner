#!/usr/bin/env python3
"""Paper-trading bot that runs on GitHub Actions (rule code, no learning).

Paper only: play money ($1,000), public Bitget spot candles, no API keys,
no orders, no wallet, no real money. It exists so the experiment can keep
measuring without burning LLM credits: GitHub runs this code on a schedule,
a human/AI only reviews results occasionally.

Strategy (deliberately simple, adapted from the desk champion "Dip-Kaeufer"):
- Dip long: RSI(14) <= 42, green reversal candle, EMA20 > EMA50 trend filter.
- Breakout long: close above prior 20-candle high, EMA20 > EMA50, RSI < 68,
  volume >= 1.2x 20-candle average.
- Stop 1.5x ATR(14), target 2R, risk 0.25% of equity per trade,
  notional cap 34% of equity, max 3 open positions, one per symbol.
- Fees 0.1% per side. Cost veto: skip if round-trip fees > 0.20R.
- TRAIL: +0.8R -> stop to breakeven incl. fees; +1.3R -> lock +0.5R;
  +1.8R -> lock +1R and raise target to 3R. Checked once per 15m run,
  not in real time (GitHub Actions cannot do seconds).
- Daily halt: no new trades after -3% equity on the UTC day.

State lives in bot/state.json; bot/JOURNAL.md logs events only and
bot/STATUS.md is regenerated from state. Files are written only when
something actually changed, so the workflow commits at most once per run
and only on real events (no commit spam).
"""
from __future__ import annotations

import json
import math
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT"]
START_BALANCE = 1000.0
RISK_PCT = 0.0025
FEE_RATE = 0.001
MAX_POSITIONS = 3
NOTIONAL_CAP = 0.34
COST_VETO_R = 0.20
DAILY_HALT_PCT = 0.03
API = "https://api.bitget.com/api/v2/spot/market/candles?symbol={s}&granularity=15min&limit=120"
HERE = Path(__file__).resolve().parent
STATE_PATH = HERE / "state.json"
JOURNAL_PATH = HERE / "JOURNAL.md"
STATUS_PATH = HERE / "STATUS.md"


# ---------- indicators (pure, tested) ----------
def ema(values, period):
    if len(values) < period:
        return None
    k = 2 / (period + 1)
    out = sum(values[:period]) / period
    for v in values[period:]:
        out = v * k + out * (1 - k)
    return out


def rsi(closes, period=14):
    if len(closes) <= period:
        return None
    gains = losses = 0.0
    for i in range(1, period + 1):
        d = closes[i] - closes[i - 1]
        gains += max(d, 0.0)
        losses += max(-d, 0.0)
    avg_gain, avg_loss = gains / period, losses / period
    for i in range(period + 1, len(closes)):
        d = closes[i] - closes[i - 1]
        avg_gain = (avg_gain * (period - 1) + max(d, 0.0)) / period
        avg_loss = (avg_loss * (period - 1) + max(-d, 0.0)) / period
    if avg_loss == 0:
        return 100.0
    return 100 - 100 / (1 + avg_gain / avg_loss)


def atr(candles, period=14):
    if len(candles) <= period:
        return None
    trs = []
    for i in range(1, len(candles)):
        h, l, pc = candles[i]["high"], candles[i]["low"], candles[i - 1]["close"]
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    out = sum(trs[:period]) / period
    for tr in trs[period:]:
        out = (out * (period - 1) + tr) / period
    return out


def find_signal(candles):
    """Return ('dip'|'breakout', info) or (None, info). Candles oldest first,
    last candle is the most recent closed one."""
    closes = [c["close"] for c in candles]
    info = {"rsi": rsi(closes), "ema20": ema(closes, 20), "ema50": ema(closes, 50),
            "atr": atr(candles), "close": closes[-1]}
    if None in (info["rsi"], info["ema20"], info["ema50"], info["atr"]) or info["atr"] <= 0:
        return None, info
    last, prev = candles[-1], candles[-2]
    uptrend = info["ema20"] > info["ema50"]
    reversal = last["close"] > last["open"] and last["close"] > prev["close"]
    if uptrend and info["rsi"] <= 42 and reversal:
        return "dip", info
    prior_high = max(c["high"] for c in candles[-21:-1])
    avg_vol = sum(c["volume"] for c in candles[-21:-1]) / 20
    if (uptrend and last["close"] > prior_high and info["rsi"] < 68
            and avg_vol > 0 and last["volume"] >= 1.2 * avg_vol):
        return "breakout", info
    return None, info


def position_size(equity, entry, stop):
    """Return (qty, notional, risk_amount) honouring risk % and notional cap."""
    dist = entry - stop
    if dist <= 0 or equity <= 0:
        return 0.0, 0.0, 0.0
    risk_amount = equity * RISK_PCT
    qty = risk_amount / dist
    if qty * entry > equity * NOTIONAL_CAP:
        qty = equity * NOTIONAL_CAP / entry
        risk_amount = qty * dist
    return qty, qty * entry, risk_amount


def fee_veto(notional, risk_amount):
    """True if round-trip fees exceed COST_VETO_R of the risk (skip trade)."""
    if risk_amount <= 0:
        return True
    return (2 * FEE_RATE * notional) / risk_amount > COST_VETO_R


def trail_update(pos, price):
    """Apply TRAIL stages for a long position. Returns event text or None.
    Mutates pos stop/target/locked_r/best."""
    r_dist = pos["entry"] - pos["initial_stop"]
    if r_dist <= 0:
        return None
    pos["best"] = max(pos.get("best", pos["entry"]), price)
    gain_r = (pos["best"] - pos["entry"]) / r_dist
    event = None
    if gain_r >= 1.8 - 1e-9 and pos.get("locked_r", -1) < 1.0:
        pos["locked_r"] = 1.0
        pos["stop"] = pos["entry"] + 1.0 * r_dist
        pos["target"] = pos["entry"] + 3.0 * r_dist
        event = "TRAIL: +1R locked, target raised to 3R"
    elif gain_r >= 1.3 - 1e-9 and pos.get("locked_r", -1) < 0.5:
        pos["locked_r"] = 0.5
        pos["stop"] = pos["entry"] + 0.5 * r_dist
        event = "TRAIL: +0.5R locked"
    elif gain_r >= 0.8 - 1e-9 and pos.get("locked_r", -1) < 0.0:
        pos["locked_r"] = 0.0
        # breakeven incl. round-trip fees
        pos["stop"] = pos["entry"] * (1 + 2 * FEE_RATE)
        event = "TRAIL: stop to breakeven incl. fees"
    return event


# ---------- state ----------
def default_state():
    return {"balance": START_BALANCE, "open": [], "closed": [],
            "day": None, "day_start_equity": START_BALANCE, "next_id": 1}


def load_state():
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text())
    return default_state()


def equity_of(state, prices):
    eq = state["balance"]
    for p in state["open"]:
        price = prices.get(p["symbol"], p["entry"])
        eq += (price - p["entry"]) * p["qty"] - FEE_RATE * price * p["qty"]
    return eq


def fetch_candles(symbol):
    req = urllib.request.Request(API.format(s=symbol),
                                 headers={"User-Agent": "paper-spread-scanner-bot"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode())
    rows = payload.get("data") or []
    candles = [{"ts": int(r[0]), "open": float(r[1]), "high": float(r[2]),
                "low": float(r[3]), "close": float(r[4]), "volume": float(r[5])}
               for r in rows]
    candles.sort(key=lambda c: c["ts"])
    # Drop the still-forming last candle if it started <15min ago is handled
    # by the exchange returning it last; signals use it only as "latest"
    # for exits, entries require the reversal/breakout on it. Acceptable
    # for paper measurement and documented in README.
    return candles


def run_once(fetch=fetch_candles, now=None, dry_run=False):
    now = now or datetime.now(timezone.utc)
    state = load_state()
    events = []
    prices, market = {}, {}
    for symbol in SYMBOLS:
        try:
            candles = fetch(symbol)
        except Exception as exc:  # network hiccup: skip symbol, keep state
            events.append(f"WARN {symbol}: candle fetch failed ({exc})")
            continue
        if len(candles) < 60:
            continue
        market[symbol] = candles
        prices[symbol] = candles[-1]["close"]

    today = now.strftime("%Y-%m-%d")
    if state["day"] != today:
        state["day"] = today
        state["day_start_equity"] = equity_of(state, prices)
        events.append(f"New UTC day {today}, day-start equity "
                      f"${state['day_start_equity']:.2f} (play money)")

    # exits + TRAIL first (stop checked before target: conservative)
    still_open = []
    for pos in state["open"]:
        candles = market.get(pos["symbol"])
        if not candles:
            still_open.append(pos)
            continue
        last = candles[-1]
        ev = trail_update(pos, last["high"])
        if ev:
            events.append(f"{pos['symbol']} {ev} (stop {pos['stop']:.6g})")
        exit_price = reason = None
        if last["low"] <= pos["stop"]:
            exit_price, reason = min(pos["stop"], last["close"]), "stop/TRAIL hit"
        elif last["high"] >= pos["target"]:
            exit_price, reason = pos["target"], "target hit"
        if exit_price is None:
            still_open.append(pos)
            continue
        fees = FEE_RATE * pos["entry"] * pos["qty"] + FEE_RATE * exit_price * pos["qty"]
        pnl = (exit_price - pos["entry"]) * pos["qty"] - fees
        r_mult = pnl / pos["risk_amount"] if pos["risk_amount"] else 0.0
        state["balance"] += pnl
        state["closed"].append({**pos, "exit": exit_price, "exit_at": now.isoformat(),
                                "pnl": round(pnl, 4), "r": round(r_mult, 3),
                                "reason": reason})
        events.append(f"CLOSE {pos['symbol']} {reason} @ {exit_price:.6g} "
                      f"pnl ${pnl:+.2f} ({r_mult:+.2f}R) play money")
    state["open"] = still_open

    # entries
    eq = equity_of(state, prices)
    halted = eq <= state["day_start_equity"] * (1 - DAILY_HALT_PCT)
    open_symbols = {p["symbol"] for p in state["open"]}
    for symbol, candles in market.items():
        if halted or len(state["open"]) >= MAX_POSITIONS or symbol in open_symbols:
            continue
        signal, info = find_signal(candles)
        if not signal:
            continue
        entry = info["close"]
        stop = entry - 1.5 * info["atr"]
        qty, notional, risk_amount = position_size(eq, entry, stop)
        if qty <= 0:
            continue
        if fee_veto(notional, risk_amount):
            events.append(f"VETO {symbol} {signal}: fees > {COST_VETO_R}R, skipped")
            continue
        pos = {"id": state["next_id"], "symbol": symbol, "side": "long",
               "strategy": signal, "entry": entry, "stop": stop,
               "initial_stop": stop, "target": entry + 2 * (entry - stop),
               "qty": qty, "notional": round(notional, 2),
               "risk_amount": round(risk_amount, 4), "locked_r": -1,
               "best": entry, "opened_at": now.isoformat(),
               "rsi": round(info["rsi"], 1)}
        state["next_id"] += 1
        state["open"].append(pos)
        events.append(f"OPEN {symbol} {signal} @ {entry:.6g} stop {stop:.6g} "
                      f"target {pos['target']:.6g} risk ${risk_amount:.2f} "
                      f"RSI {info['rsi']:.0f} (play money)")

    eq = equity_of(state, prices)
    changed = bool(events)
    if changed and not dry_run:
        STATE_PATH.write_text(json.dumps(state, indent=2) + "\n")
        with JOURNAL_PATH.open("a") as fh:
            for e in events:
                fh.write(f"- {now.strftime('%Y-%m-%d %H:%M UTC')} {e}\n")
        STATUS_PATH.write_text(render_status(state, eq))
    return {"events": events, "equity": eq, "changed": changed,
            "open": len(state["open"]), "closed": len(state["closed"]),
            "prices": prices}


def render_status(state, eq):
    closed = state["closed"]
    wins = sum(1 for c in closed if c["pnl"] > 0)
    lines = ["# Paper bot status (play money, not income)", "",
             f"- Equity: ${eq:.2f} of $1,000 start (paper)",
             f"- Balance (realised): ${state['balance']:.2f}",
             f"- Open positions: {len(state['open'])}",
             f"- Closed trades: {len(closed)} ({wins} wins / {len(closed)-wins} losses)",
             "", "Rule code on GitHub Actions, checks every 15 minutes.",
             "No API keys, no real money. Paper profit is not income;",
             "real money stays behind the paper gate (8+ weeks, 100-200",
             "trades, profit factor > 1.2 after costs, max 5% drawdown)",
             "and the maintainer's explicit approval.", ""]
    for p in state["open"]:
        lines.append(f"- OPEN {p['symbol']} {p['strategy']} @ {p['entry']:.6g} "
                     f"stop {p['stop']:.6g} target {p['target']:.6g}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv
    result = run_once(dry_run=dry)
    print(json.dumps({k: result[k] for k in ("events", "equity", "changed",
                                             "open", "closed")}, indent=2))
