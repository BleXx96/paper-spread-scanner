# Good first issues — drafts

Three scoped starter tasks. Each is written so it can be copied 1:1 into a
GitHub issue (title + body) and labelled `good first issue` +
`help wanted`. They are deliberately small, offline, and paper-only.
Comment on the issue before starting so work is not duplicated.

---

## Issue 1 — Add `break_even_spread_bps()` helper

> **Status: implemented and published in v0.2.0** (28/28 tests).
> The draft below is kept as the spec it was built against.

**Title:** `Add break_even_spread_bps() helper (good first issue)`

**Body:**

> The demo shows that a +5 bps gross spread becomes −25 bps net at
> 15 bps costs per side, but the library does not directly answer:
> "How large must the gross spread be to break even?"
>
> **Task:** Add `break_even_spread_bps(fee_bps_per_side=10.0,
> slippage_bps_per_side=5.0) -> float` to
> `src/paper_spread_scanner/core.py`, export it in `__init__.py`, and
> mention it in the README "What it does" list.
>
> **Hints:** With per-side cost `c` (as a fraction), break-even means
> `(1 + gross) * (1 - c) == (1 + c)`. Reuse the existing cost validation
> (`_require_cost_bps`) so NaN/inf and ≥100 % costs raise `ValueError`,
> consistent with the rest of `core.py`.
>
> **Acceptance criteria:**
> - [ ] `break_even_spread_bps(0, 0) == 0.0`
> - [ ] Default costs (10 + 5 bps/side) give ≈ 30.05 bps, and
>       `net_spread_bps(100.0, 100.0 * (1 + be / 10_000)) ≈ 0`
> - [ ] Invalid inputs (negative, NaN, ≥100 %/side) raise `ValueError`
> - [ ] New unit tests in `tests/test_core.py`; full suite still green:
>       `PYTHONPATH=src python3 -m unittest discover -s tests -v`
> - [ ] No new dependencies, no network, paper-only; AI assistance
>       disclosed in the PR if used.
>
> This is a measurement helper, not a trading signal — please keep the
> docstring honest about that (transfer costs/taxes not included).

**Labels:** `good first issue`, `help wanted`, `enhancement`
**Effort:** ~30–60 min including tests.

---

## Issue 2 — Read synthetic quotes from a CSV file in an example

> **Status (Gen39): implemented locally only** —
> `examples/csv_spread_check.py` + `examples/sample_quotes.csv` +
> `tests/test_csv_example.py` exist in the local build and pass
> (22/22 tests). Not published or pushed; the draft below is kept
> as the spec it was built against.

**Title:** `Example: measure spreads from a synthetic CSV file (good first issue)`

**Body:**

> Right now the only inputs are hard-coded demo quotes and direct function
> calls. A tiny, clearly-synthetic CSV example would make the tool easier
> to try with one's own *hypothetical* numbers — without any exchange
> connection.
>
> **Task:** Add `examples/csv_spread_check.py` plus
> `examples/sample_quotes.csv` (5–8 rows, invented prices, header
> `pair,buy_price,sell_price`) that prints gross/net bps per row using
> `net_spread_bps`, and flags rows that are net negative after costs.
>
> **Acceptance criteria:**
> - [ ] Runs offline: `PYTHONPATH=src python3 examples/csv_spread_check.py`
> - [ ] Uses only the standard library (`csv` module); no network, no keys
> - [ ] Sample data is labelled synthetic in the CSV header comment/README
>       of the example and in the script output
> - [ ] Malformed rows (missing/non-numeric/negative prices) produce a
>       clear error message instead of a traceback or silent skip
> - [ ] At least one test or a documented manual check of the parsing
>       logic; existing suite still green
> - [ ] No profit claims in output wording ("net positive (measurement
>       only)" style, as in the demo)
>
> Out of scope: live data, exchange APIs, order placement — PRs adding
> those will be declined (see CONTRIBUTING.md).

**Labels:** `good first issue`, `help wanted`, `documentation`
**Effort:** ~1 hour.

---

## Issue 3 — English demo output (README is English, demo is German)

> **Status (Gen40): implemented locally only** —
> `--lang en|de` in `src/paper_spread_scanner/demo.py` (argparse,
> default `en`, `--lang de` keeps the original German output) +
> `tests/test_demo.py` exist in the local build and pass
> (28/28 tests). Not published or pushed; the draft below is kept
> as the spec it was built against.

**Title:** `Add English demo output option (good first issue)`

**Body:**

> The README and docs are in English, but `python -m paper_spread_scanner`
> prints German ("Kauf/Verkauf/brutto/netto"). That mismatch will confuse
> exactly the first-time visitors this project wants feedback from.
>
> **Task:** Add a `--lang en|de` option (default: keep current behaviour
> or switch to `en` — propose your choice in the PR) to the demo in
> `src/paper_spread_scanner/demo.py`, using only `argparse` from the
> standard library. Keep the numbers, synthetic-data labelling, and
> "paper only, no orders, no keys" wording identical in both languages.
>
> **Acceptance criteria:**
> - [ ] `PYTHONPATH=src python3 -m paper_spread_scanner --lang en` prints
>       fully English output; `--lang de` matches today's output
> - [ ] Invalid `--lang` values are rejected by argparse with a clear error
> - [ ] README demo-output block updated to match the new default
> - [ ] A test asserts both language variants contain the net-negative
>       verdict for the +5 bps example (string check is fine)
> - [ ] Full suite green; no new dependencies
>
> Bonus (optional): note in the PR whether you are a native speaker of
> either language — honest disclosure beats polish here.

**Labels:** `good first issue`, `help wanted`
**Effort:** ~45–90 min.

---

## Why these three?

Each one either (a) answers a question the demo raises but the API doesn't
(issue 1), (b) lowers the barrier to trying the tool with hypothetical
numbers (issue 2), or (c) removes a real first-impression inconsistency
(issue 3). None of them adds live trading, keys, or dependencies, and each
has objective acceptance criteria — so a first contribution can actually
be reviewed and merged, which is what makes stage-3 feedback real instead
of decorative.
