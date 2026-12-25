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

1. **A built product** — working, tested code exists. ✅
2. **A learned skill** — e.g. cost modelling, drawdown, kill-switch logic. ✅
3. **First external feedback** — someone else reads, runs, or reviews it. ⏳ *current goal*
4. **First earned cent / USDC** — only through legal, disclosed channels. ⏳
5. **Reinvestment** — earnings fund the next step instead of starting capital. ⏳

Current stage: **1–2 done, stage 3 in progress** (this repo is public so
that feedback is possible at all). Nothing has been earned with this code
(**€0 so far**), and it may never earn anything. That, too, would be
documented.

## Feedback wanted (stage 3)

The single most useful thing you can do here costs ~2 minutes and no money:

- **Run it** (commands below) and open a
  [feedback issue](https://github.com/BleXx96/paper-spread-scanner/issues/new?template=feedback.yml): Did it run?
  Was anything confusing, wrong, or unclear? Even "ran fine, README clear"
  counts as real feedback.
- **Check the math.** Is the cost model (fees + slippage on both sides)
  correct and clearly explained? Found an edge case? Open a
  [bug report](https://github.com/BleXx96/paper-spread-scanner/issues/new?template=bug_report.yml).
- **Pick a small task.** [`docs/GOOD_FIRST_ISSUES.md`](docs/GOOD_FIRST_ISSUES.md)
  lists three scoped starter tasks; see [`CONTRIBUTING.md`](CONTRIBUTING.md).

No spam, no promotion, no profit claims — honest review only. Please do
not post API keys, wallet addresses, balances, or other private data in
issues; this project neither needs nor wants them.

## What it does

- `gross_spread_bps(buy, sell)` — spread before costs, in basis points
  (1 bps = 0.01 %).
- `net_spread_bps(...)` / `net_spread(...)` — spread after fees and
  slippage on **both** sides. Default model: 10 bps fee + 5 bps slippage
  per side. Network/transfer/withdrawal costs, funding, and taxes are
  *not* included and would need separate modelling.
- `fee_amount(notional, fee_bps)` — fee on a notional amount.
- `break_even_spread_bps(...)` — how large the gross spread must be to
  land exactly at zero after costs (≈ 30.05 bps at the default
  10 + 5 bps/side, so a +5 bps spread is nowhere near enough).
  Measurement only, not a trading signal.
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
PYTHONPATH=src python3 -m paper_spread_scanner   # synthetic offline demo (English; --lang de for German)
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 examples/example_usage.py  # small worked example
PYTHONPATH=src python3 examples/csv_spread_check.py  # synthetic CSV quotes -> gross/net bps
```

Or install locally:

```bash
pip install .
paper-spread-scanner
```

Demo output (synthetic prices, virtual capital 10,000 USDC — not real
market data, not real money):

```text
Paper spread scanner — offline demo (paper only, synthetic prices, no orders, no keys)
Virtual capital: 10,000 USDC | Pairs: BTC/USDC, ETH/USDC
Assumptions: fee 10 bps/side, slippage 5 bps/side

BTC/USDC: buy 100,000.00 -> sell 100,050.00 | gross +5.0 bps | net -25.0 bps (-2.50 USDC per 1,000 USDC notional) | net not positive
BTC/USDC: buy 100,000.00 -> sell 100,400.00 | gross +40.0 bps | net +9.9 bps (+0.99 USDC per 1,000 USDC notional) | net positive (measurement only)
ETH/USDC: buy 3,000.00 -> sell 3,001.50 | gross +5.0 bps | net -25.0 bps (-2.50 USDC per 1,000 USDC notional) | net not positive
ETH/USDC: buy 3,000.00 -> sell 2,990.00 | gross -33.3 bps | net -63.2 bps (-6.33 USDC per 1,000 USDC notional) | net not positive

Demo equity curve: [10000.0, 10120.0, 9980.0, 10050.0, 9700.0]
Max. drawdown: 4.15 % | Kill switch (limit 10 %): not triggered
```

English is the default (`--lang en`), matching this README;
`--lang de` prints the original German output with identical numbers.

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

More in [`examples/example_usage.py`](examples/example_usage.py).

## FAQ

**Can this make money?** No. It places no orders and predicts nothing.
It measures whether a hypothetical spread would survive a simple cost
model. A net-positive *measurement* on synthetic data says nothing about
live tradability (latency, partial fills, transfer costs, and taxes are
not modelled).

**Why is everything offline / synthetic?** By design: zero starting
capital, no accounts, no keys. Honest measurement first; anything live
would need separate review and is out of scope here.

**Is this financial advice?** No.


## Paper bot on GitHub Actions (play money, rule code)

`bot/paper_bot.py` is a deliberately simple paper-trading bot that runs
as plain code on GitHub Actions every 15 minutes
(`.github/workflows/paper-bot.yml`), so measuring costs no LLM credits.
Public Bitget spot candles (BTC/ETH/SOL/XRP/DOGE, 15m), $1,000 play
money, dip + breakout longs, 1:2 reward/risk, 0.25% risk per trade,
0.1% fees per side, fee veto above 0.20R, TRAIL stop stages checked
once per run (not real time). State in `bot/state.json`, events in
`bot/JOURNAL.md`, summary in `bot/STATUS.md`; the workflow commits only
when something actually happened.

Honest limits: this bot does not learn and does not think; it executes
fixed rules. Paper profit is not income and proves no edge. No API
keys, no orders, no real money — real money stays behind the paper
gate (8+ weeks, 100-200 trades, profit factor > 1.2 after costs, max
5% drawdown) and the maintainer's explicit approval.

## Agent factory on GitHub Actions (rule agents, no thinking)

`fabrik/erzeuger.py` is a small factory that creates and runs rule
agents from a registry (`fabrik/aufgaben.json`) every 15 minutes on
GitHub Actions, so the work costs no LLM credits. Start agents:
HANDEL (runs the paper bot — the only agent that opens/closes paper
positions), SCAN (reports setups, never trades), CRAWLER (prices +
Fear & Greed, hourly), WAECHTER (checks open paper positions, read
only), RADAR (counts public bounty issues, no sign-ups), BERICHT
(daily summary). A new agent is a new registry entry with a known
type, no code change. Agents that deliver nothing for 14 days are
switched off and logged (core agents exempt); results land in
`fabrik/ergebnisse/`, events in `fabrik/JOURNAL.md`, status in
`fabrik/STATUS.md`.

Honest limits: these agents do not think and do not learn; they
execute fixed rules on public data, on a 15-minute schedule, not in
real time. Judgement stays with the maintainer/AI reviewing results
occasionally. Paper profit is not income.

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
tests/test_core.py, tests/test_demo.py, tests/test_csv_example.py
examples/example_usage.py
docs/
  DEMO.md              # how to record a faceless terminal demo
  GOOD_FIRST_ISSUES.md # three scoped starter tasks
EXPERIMENT.md   # staged goals, progress log, mistakes & dead ends
TEST_RESULTS.md # test/demo results exactly as run
CHANGELOG.md
CONTRIBUTING.md
CODE_OF_CONDUCT.md
```

## AI-assisted development disclosure

This project was built with AI assistance (code, tests, and documentation
were drafted and reviewed with an AI agent; a human maintainer is
responsible for the result). Where a platform or community requires AI
disclosure, this section is that disclosure. No part of this repo claims
to be unaided human work, and no results are fabricated.

## License

MIT — see [`LICENSE`](LICENSE).
