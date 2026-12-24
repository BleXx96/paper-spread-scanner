# Test results (as run, not polished)

Date: 2026-12-25. Python 3.12.3. No network, no API keys, synthetic data only.

## Unit tests

Command (from repo root):

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Result: **15 tests run, 15 passed, 0 failed** (`OK`, exit code 0).
Coverage areas: fee calculation, gross/net spread (small spread net-negative
after costs, large spread net-positive, zero-cost identity), invalid prices,
max drawdown, kill-switch trigger/latch/reset/ratcheted peak, and rejection
of NaN/inf and ≥100 % per-side costs.

## Offline demo

Command: `PYTHONPATH=src python3 -m paper_spread_scanner` (exit code 0)

```text
BTC/USDC: brutto +5.0 bps  -> netto -25.0 bps  (netto nicht positiv)
BTC/USDC: brutto +40.0 bps -> netto +9.9 bps   (nur Messung, synthetisch)
ETH/USDC: brutto +5.0 bps  -> netto -25.0 bps  (netto nicht positiv)
ETH/USDC: brutto -33.3 bps -> netto -63.2 bps  (netto nicht positiv)
Max. Drawdown (Demo-Kurve): 4.15 % | Kill-Switch (10 %): nicht ausgelöst
```

3 of 4 example spreads are net negative after costs — reported as-is.
This is a measurement on synthetic prices, not a performance claim.

## Packaging check

`pip install --no-build-isolation --target <tmpdir> .` succeeded;
installed package imports as `paper_spread_scanner` version 0.1.0 and
`net_spread_bps(100000, 100050)` returns −25.0 as expected.
Build artifacts were removed afterwards; nothing was published.
