"""Offline demo of the paper spread scanner / Offline-Demo des Scanners.

Default run: fully offline with synthetic prices, no API keys, no orders.
Virtual capital: 10,000 USDC, only BTC/USDC and ETH/USDC.
Output language: English by default (the README is English);
``--lang de`` prints the original German output. Numbers, synthetic-data
labelling, and the "paper only, no orders, no keys" wording mean the
same in both languages.

Public endpoints exist below only as a clearly separated skeleton and
are NOT called by default.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from .core import KillSwitch, gross_spread_bps, max_drawdown, net_spread, net_spread_bps

VIRTUAL_CAPITAL_USDC = 10_000.0
PAIRS = ("BTC/USDC", "ETH/USDC")

# Synthetic demo quotes: (pair, buy price/ask source A, sell price/bid source B)
DEMO_QUOTES = [
    ("BTC/USDC", 100_000.0, 100_050.0),   # +5 bps gross -> net negative after costs
    ("BTC/USDC", 100_000.0, 100_400.0),   # +40 bps gross -> net positive (measurement!)
    ("ETH/USDC", 3_000.0, 3_001.5),       # +5 bps gross -> net negative after costs
    ("ETH/USDC", 3_000.0, 2_990.0),       # negative spread
]

# Synthetic equity curve of the paper simulation (USDC)
DEMO_EQUITY_CURVE = [10_000.0, 10_120.0, 9_980.0, 10_050.0, 9_700.0]

# The German strings are the original demo output, kept verbatim except
# for the header, which now also labels the prices as synthetic (as the
# English header does). Only the words change between languages, never
# the numbers.
_STRINGS = {
    "en": {
        "header": "Paper spread scanner — offline demo "
                  "(paper only, synthetic prices, no orders, no keys)",
        "capital": "Virtual capital: {capital:,.0f} USDC | Pairs: {pairs}",
        "assumptions": "Assumptions: fee 10 bps/side, slippage 5 bps/side\n",
        "quote": "{pair}: buy {buy:,.2f} -> sell {sell:,.2f} | "
                 "gross {gross:+.1f} bps | net {net_bps:+.1f} bps "
                 "({net_usdc:+.2f} USDC per 1,000 USDC notional) | {verdict}",
        "net_positive": "net positive (measurement only)",
        "net_not_positive": "net not positive",
        "equity_curve": "\nDemo equity curve: {curve}",
        "drawdown": "Max. drawdown: {dd:.2f} % | Kill switch (limit 10 %): {state}",
        "triggered": "TRIGGERED: {reason}",
        "not_triggered": "not triggered",
    },
    "de": {
        "header": "Paper-/Spread-Scanner — Offline-Demo "
                  "(nur Paper, synthetische Preise, keine Orders, keine Keys)",
        "capital": "Virtuelles Kapital: {capital:,.0f} USDC | Paare: {pairs}",
        "assumptions": "Annahmen: Gebühr 10 bps/Seite, Slippage 5 bps/Seite\n",
        "quote": "{pair}: Kauf {buy:,.2f} -> Verkauf {sell:,.2f} | "
                 "brutto {gross:+.1f} bps | netto {net_bps:+.1f} bps "
                 "({net_usdc:+.2f} USDC je 1.000 USDC Nominal) | {verdict}",
        "net_positive": "netto positiv (nur Messung)",
        "net_not_positive": "netto nicht positiv",
        "equity_curve": "\nDemo-Equity-Kurve: {curve}",
        "drawdown": "Max. Drawdown: {dd:.2f} % | Kill-Switch (Limit 10 %): {state}",
        "triggered": "AUSGELÖST: {reason}",
        "not_triggered": "nicht ausgelöst",
    },
}


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments; argparse rejects any --lang other than en/de."""
    parser = argparse.ArgumentParser(
        prog="paper-spread-scanner",
        description="Offline paper-trading spread demo with synthetic prices "
                    "(paper only, no orders, no keys).",
    )
    parser.add_argument(
        "--lang",
        choices=("en", "de"),
        default="en",
        help="output language: en (default, matches the README) or de "
             "(original German output)",
    )
    return parser.parse_args(argv)


def run_demo(lang: str = "en") -> None:
    if lang not in _STRINGS:
        raise ValueError(f"unsupported language {lang!r}; expected 'en' or 'de'")
    text = _STRINGS[lang]
    print(text["header"])
    print(text["capital"].format(capital=VIRTUAL_CAPITAL_USDC, pairs=", ".join(PAIRS)))
    print(text["assumptions"])

    for pair, buy, sell in DEMO_QUOTES:
        gross = gross_spread_bps(buy, sell)
        net_bps = net_spread_bps(buy, sell)
        # Position size purely arithmetical: 1,000 USDC notional / buy price
        quantity = 1_000.0 / buy
        net_usdc = net_spread(buy, sell, quantity)
        verdict = text["net_positive"] if net_bps > 0 else text["net_not_positive"]
        print(text["quote"].format(
            pair=pair, buy=buy, sell=sell, gross=gross,
            net_bps=net_bps, net_usdc=net_usdc, verdict=verdict,
        ))

    dd = max_drawdown(DEMO_EQUITY_CURVE)
    switch = KillSwitch(max_drawdown_pct=10.0)
    for equity in DEMO_EQUITY_CURVE:
        switch.update(equity)
    state = (text["triggered"].format(reason=switch.reason)
             if switch.triggered else text["not_triggered"])
    print(text["equity_curve"].format(curve=DEMO_EQUITY_CURVE))
    print(text["drawdown"].format(dd=dd * 100, state=state))


def main(argv: Sequence[str] | None = None) -> None:
    """Console entry point: ``python -m paper_spread_scanner [--lang en|de]``."""
    run_demo(parse_args(argv).lang)


def fetch_public_ticker_skeleton(pair: str) -> dict:
    """SKELETON — not called by default.

    A public, key-free endpoint (read-only, respecting rate limits) could
    be wired up here later, after checking the terms of use. Deliberately
    not implemented: no network, no keys, no orders in this MVP.
    """
    raise NotImplementedError(
        f"Public data connection for {pair} is only a skeleton "
        "and requires checking the API terms and rate limits first."
    )


if __name__ == "__main__":
    main()
