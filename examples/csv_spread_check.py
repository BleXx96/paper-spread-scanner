"""Measure spreads from a synthetic CSV file - paper only, offline.

Run from the repo root:
    PYTHONPATH=src python3 examples/csv_spread_check.py
    PYTHONPATH=src python3 examples/csv_spread_check.py path/to/quotes.csv

Input format (header required, ``#`` comment and blank lines allowed):
    pair,buy_price,sell_price
    SYNTH-BTC/USDC,100000.00,100050.00

The bundled ``sample_quotes.csv`` contains invented, synthetic prices -
not market data. This script only measures gross vs. net spread after
the default cost model (10 bps fee + 5 bps slippage per side). It places
no orders, needs no keys, uses no network, and makes no profit claim:
a net-positive row is a measurement only, nothing more.
"""

from __future__ import annotations

import csv
import math
import sys
from dataclasses import dataclass
from pathlib import Path

from paper_spread_scanner import gross_spread_bps, net_spread_bps

EXPECTED_HEADER = ["pair", "buy_price", "sell_price"]


@dataclass(frozen=True)
class Quote:
    pair: str
    buy_price: float
    sell_price: float
    line_no: int


def parse_quotes(lines) -> tuple[list[Quote], list[str]]:
    """Parse CSV lines into quotes plus human-readable error messages.

    Malformed rows (missing/non-numeric/non-positive prices, wrong
    column count) are reported with their line number instead of
    raising a traceback or being silently skipped. Valid rows around
    them are still returned.
    """
    quotes: list[Quote] = []
    errors: list[str] = []
    header_seen = False

    for line_no, row in enumerate(csv.reader(lines), start=1):
        if not row or all(not cell.strip() for cell in row):
            continue  # blank line
        if row[0].strip().startswith("#"):
            continue  # comment line (e.g. the synthetic-data label)

        cells = [cell.strip() for cell in row]
        if not header_seen:
            if cells != EXPECTED_HEADER:
                errors.append(
                    f"line {line_no}: expected header "
                    f"'{','.join(EXPECTED_HEADER)}', got '{','.join(cells)}'"
                )
                return quotes, errors
            header_seen = True
            continue

        if len(cells) != 3:
            errors.append(
                f"line {line_no}: expected 3 columns "
                f"(pair,buy_price,sell_price), got {len(cells)}: {cells!r}"
            )
            continue
        pair, buy_raw, sell_raw = cells
        if not pair:
            errors.append(f"line {line_no}: missing pair name")
            continue
        prices = []
        for name, raw in (("buy_price", buy_raw), ("sell_price", sell_raw)):
            if not raw:
                errors.append(f"line {line_no}: missing {name} for {pair!r}")
                prices = None
                break
            try:
                value = float(raw)
            except ValueError:
                errors.append(
                    f"line {line_no}: {name} is not a number for {pair!r}: {raw!r}"
                )
                prices = None
                break
            if not math.isfinite(value) or value <= 0:
                errors.append(
                    f"line {line_no}: {name} must be positive and finite "
                    f"for {pair!r}: {raw!r}"
                )
                prices = None
                break
            prices.append(value)
        if prices is not None:
            quotes.append(Quote(pair, prices[0], prices[1], line_no))

    if not header_seen and not errors:
        errors.append(
            f"empty input: expected header '{','.join(EXPECTED_HEADER)}'"
        )
    return quotes, errors


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else Path(__file__).with_name("sample_quotes.csv")

    print("Synthetic quotes - invented prices, not market data (paper only).")
    print("Costs: 10 bps fee + 5 bps slippage per side. Measurement only,")
    print("no orders, no keys, no network, no profit claim.\n")

    try:
        with path.open(newline="", encoding="utf-8") as handle:
            quotes, errors = parse_quotes(handle)
    except OSError as exc:
        print(f"error: cannot read {path}: {exc}", file=sys.stderr)
        return 1

    for quote in quotes:
        gross = gross_spread_bps(quote.buy_price, quote.sell_price)
        net = net_spread_bps(quote.buy_price, quote.sell_price)
        verdict = (
            "net positive (measurement only)"
            if net > 0
            else "NET NEGATIVE after costs (measurement only)"
        )
        print(
            f"{quote.pair}: buy {quote.buy_price:,.2f} -> "
            f"sell {quote.sell_price:,.2f} | gross {gross:+.1f} bps | "
            f"net {net:+.1f} bps | {verdict}"
        )

    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    if errors:
        print(f"\n{len(errors)} malformed row(s) reported above.", file=sys.stderr)
        return 1
    if not quotes:
        print("error: no quote rows found.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
