# Test results (as run, not polished)

## Agent factory — 2026-12-25

`PYTHONPATH=src python3 -m unittest discover -s tests`: **43 tests
run, 43 passed, 0 failed** (28 core/demo/csv + 7 paper bot + 8
factory: registry, schedule slots, kill rule, scan never trades,
crawler/radar with fake data, evaluation + shutdown). Dry run
against live public data: prices for 5 symbols, Fear & Greed 15
(Extreme Fear), radar counted 5,613 open bounty-labelled GitHub
issues (count only, no sign-up); SCAN found no setup. Earned: **€0**.

## v0.2.0 — 2026-12-25

`PYTHONPATH=src python3 -m unittest discover -s tests`: **28 tests
run, 28 passed, 0 failed**. Demo `--lang en` and the synthetic CSV
example run offline with exit code 0; 3 of 4 demo spreads and 4 of 6
CSV rows are net negative after costs, reported as-is. Earned: **€0**.
External feedback: **none yet** (stage 3 not reached).

## v0.1.1 — feedback-readiness update (2026-12-25)

Python 3.12.3, run locally from the package root. No network, no API
keys, synthetic data only. Calculation logic (`core.py`, `demo.py`,
`tests/test_core.py`) is unchanged from v0.1.0; this update is
documentation/templates/example plus a version bump.

### Unit tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Result: **15 tests run, 15 passed, 0 failed** (`OK`, exit code 0) —
same 15 as v0.1.0, no tests added or removed in this update.

### Offline demo

`PYTHONPATH=src python3 -m paper_spread_scanner` (exit code 0):
+5.0 bps gross → −25.0 bps net; +40.0 → +9.9; +5.0 → −25.0;
−33.3 → −63.2. 3 of 4 example spreads net negative after costs,
reported as-is. Max drawdown 4.15 %, kill-switch (10 %) not triggered.
Note: demo output is German while the README is English — known
inconsistency, drafted as good-first-issue #3 in
`docs/GOOD_FIRST_ISSUES.md`, not hidden.

### Example

`PYTHONPATH=src python3 examples/example_usage.py` (exit code 0):
gross +5.0 bps, net −25.0 bps at default costs, +1.0 bps net at
1+1 bps/side; max drawdown 4.15 %; kill-switch latches at −10 %
(equity 9,000 from peak 10,000) and stays on at 11,000.

### Issue-template YAML

All four files in `.github/ISSUE_TEMPLATE/` parse as valid YAML
(checked locally with PyYAML `safe_load`). Whether GitHub renders the
forms exactly as intended can only be verified after upload — not
claimed here.

### Privacy / secrets check

Grepped the whole package for credential patterns (API keys, tokens,
passwords, private keys, `ghp_`/`github_pat_`/`sk-` prefixes), wallet
address patterns (ETH/BTC), email domains, exchange names, local home
paths, and the maintainer's real first name. No secrets or private data
found; the only hits were false positives on ordinary words
(e.g. "risk-management" in keywords/topics). `__pycache__` directories
were removed from the package.

### Honest status

- Earned so far: **€0**. External feedback so far: **none** (stage 3
  prepared, not reached).
- This package was prepared locally only. Nothing was published,
  pushed, submitted, or sent anywhere by the agent; uploading is the
  maintainer's manual step.

## v0.1.0 — initial release (2026-12-25)

Date: 2026-12-25. Python 3.12.3. No network, no API keys, synthetic
data only.

- Unit tests: **15 run, 15 passed, 0 failed** (`OK`, exit code 0).
  Coverage: fee calculation, gross/net spread (small spread net-negative
  after costs, large spread net-positive, zero-cost identity), invalid
  prices, max drawdown, kill-switch trigger/latch/reset/ratcheted peak,
  rejection of NaN/inf and ≥100 % per-side costs.
- Offline demo (exit code 0): same output as v0.1.1 above;
  3 of 4 spreads net negative — a measurement on synthetic prices,
  not a performance claim.
- Packaging check: `pip install --no-build-isolation --target <tmpdir> .`
  succeeded; installed package imported as `paper_spread_scanner`
  version 0.1.0 and `net_spread_bps(100000, 100050)` returned −25.0.
  Build artifacts were removed afterwards.
