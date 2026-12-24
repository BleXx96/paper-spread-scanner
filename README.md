# Paper Spread Scanner

An offline, dependency-free Python library for **paper-trading** spread
measurement: gross vs. net spread after fees and slippage, maximum drawdown,
and a drawdown kill-switch.

> **Paper trading only.** This project places no orders, holds no API keys,
> connects to no exchange, and moves no money. It is a measurement and
> learning tool — not financial advice, not a trading bot, and not a promise
> of profit. In the bundled demo, most example spreads are *net negative*
> after costs; that is the honest, expected result for small spreads.

## The experiment behind this repo

This repository is part of a transparent experiment: **can you build
something real starting with no prior knowledge in this field and zero
starting capital (€0)?**

Progress, mistakes, and dead ends are documented openly instead of being
polished away — see [`EXPERIMENT.md`](EXPERIMENT.md) for the staged goals
and the running log (including discarded paths and negative results).
No numbers in this project are cherry-picked: demo data is synthetic and
labelled as such, and test results are reported as they ran.

Success is measured in stages, not just money:

1. **A built product** — working, tested code exists. *(this repo)*
2. **A learned skill** — e.g. cost modelling, drawdown, kill-switch logic.
3. **First external feedback** — someone else reads, runs, or reviews it.
4. **First earned cent / USDC** — only through legal, disclosed channels.
5. **Reinvestment** — earnings fund the next step instead of starting capital.

Current stage: **1–2**. Nothing has been earned with this code, and it may
never earn anything. That, too, would be documented.

## What it does

- `gross_spread_bps(buy, sell)` — spread before costs, in basis points
  (1 bps = 0.01 %).
- `net_spread_bps(...)` / `net_spread(...)` — spread after fees and
  slippage on **both** sides. Default model: 10 bps fee + 5 bps slippage
  per side. Network/transfer/withdrawal costs, funding, and taxes are
  *not* included and would need separate modelling.
- `fee_amount(notional, fee_bps)` — fee on a notional amount.
- `max_drawdown(equity_curve)` — worst peak-to-trough decline (0.0–1.0).
- `KillSwitch` — latches on when drawdown from the peak reaches a limit
  (default 10 %) or when triggered manually; stays on until an explicit
  `reset()` after review.

All inputs are validated: non-finite values (`NaN`/`inf`), negative prices,
and per-side costs ≥ 100 % are rejected with `ValueError`, so they cannot
silently bypass the drawdown/kill-switch logic.

## Quick start (offline, no keys, no account)

Requires Python ≥ 3.10. No third-party dependencies.

```bash
# from the repo root
PYTHONPATH=src python3 -m paper_spread_scanner   # synthetic offline demo
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Or install locally:

```bash
pip install .
paper-spread-scanner
```

Demo output (synthetic prices, virtual capital 10,000 USDC — not real
market data, not real money):

```text
BTC/USDC: Kauf 100,000.00 -> Verkauf 100,050.00 | brutto +5.0 bps | netto -25.0 bps (-2.50 USDC je 1.000 USDC Nominal) | netto nicht positiv
BTC/USDC: Kauf 100,000.00 -> Verkauf 100,400.00 | brutto +40.0 bps | netto +9.9 bps (+0.99 USDC je 1.000 USDC Nominal) | netto positiv (nur Messung)
ETH/USDC: Kauf 3,000.00 -> Verkauf 3,001.50 | brutto +5.0 bps | netto -25.0 bps (-2.50 USDC je 1.000 USDC Nominal) | netto nicht positiv
ETH/USDC: Kauf 3,000.00 -> Verkauf 2,990.00 | brutto -33.3 bps | netto -63.2 bps (-6.33 USDC je 1.000 USDC Nominal) | netto nicht positiv
Max. Drawdown: 4.15 % | Kill-Switch (Limit 10 %): nicht ausgelöst
```

The lesson the demo is built to teach: a +5 bps gross spread looks like an
opportunity until 15 bps of costs per side turn it into −25 bps net.
Simple live arbitrage is unrealistic at this scale once fees, slippage,
latency, and transfer costs are counted — this tool exists to measure
that, not to pretend otherwise.

## Usage

```python
from paper_spread_scanner import net_spread_bps, KillSwitch

print(net_spread_bps(100_000.0, 100_050.0))  # negative after costs

switch = KillSwitch(max_drawdown_pct=10.0)
switch.update(10_000.0)
print(switch.update(9_000.0))  # True: -10 % from peak, latched on
```

## What it deliberately does not do

- No exchange connection, no API keys, no orders, no wallet access.
  A public-data connector exists only as a clearly marked skeleton
  (`fetch_public_ticker_skeleton`) that raises `NotImplementedError`.
- No price prediction, no signals, no backtest performance claims.
- No profit promises. A net-positive *measurement* on synthetic data
  says nothing about live tradability.

## Project layout

```text
src/paper_spread_scanner/
  core.py    # pure, testable math: spreads, fees, drawdown, kill-switch
  demo.py    # offline demo with synthetic quotes
  __main__.py
tests/
  test_core.py
docs/
  DEMO.md    # how to record a faceless terminal demo
EXPERIMENT.md  # staged goals, progress log, mistakes & dead ends
TEST_RESULTS.md  # test/demo results exactly as run
```

## AI-assisted development disclosure

This project was built with AI assistance (code, tests, and documentation
were drafted and reviewed with an AI agent; a human maintainer is
responsible for the result). Where a platform or community requires AI
disclosure, this section is that disclosure. No part of this repo claims
to be unaided human work, and no results are fabricated.

## License

MIT — see [`LICENSE`](LICENSE).
