# Changelog

All notable changes to this project are documented here. Format loosely
follows [Keep a Changelog](https://keepachangelog.com/); versions follow
SemVer. Honest entries only — including "nothing earned yet".

## [Unreleased]

- (nothing yet)

## [0.2.0] — 2026-12-25

The three good-first-issue drafts were implemented and published.
Still €0 earned, still no external feedback (stage 3 not reached).

### Added
- `break_even_spread_bps()` helper (issue draft 1).
- Synthetic CSV example `examples/csv_spread_check.py` +
  `examples/sample_quotes.csv` (issue draft 2).
- Demo `--lang en|de`, English by default (issue draft 3).

### Changed
- 28 unit tests, all passing. Version bumped to 0.2.0.

## [0.1.1] — 2026-12-25

Feedback-readiness update (stage 3 of the experiment: first external
feedback). No change to the calculation logic.

### Added
- Issue templates: bug report, feature request, and a short
  "I ran it — feedback" template.
- Pull-request template (incl. AI-assistance disclosure checkbox).
- `CODE_OF_CONDUCT.md`, `CHANGELOG.md`.
- `examples/example_usage.py` — runnable worked example.
- `docs/GOOD_FIRST_ISSUES.md` — three scoped starter tasks.
- README: "Feedback wanted" section, FAQ, stage status updated
  (repo public; stage 3 in progress; still €0 earned).

### Changed
- `EXPERIMENT.md`: log entry for publishing the repo; stage table updated.
- Version bumped to 0.1.1 (`pyproject.toml`, `__init__.py`).

## [0.1.0] — 2026-12-25

### Added
- `paper_spread_scanner` core math: gross/net spread in bps after fees and
  slippage on both sides, `fee_amount`, `max_drawdown`, latched
  `KillSwitch` (default 10 % drawdown limit).
- Strict input validation (NaN/inf, negative prices, ≥100 % per-side
  costs rejected).
- Offline demo on synthetic quotes (`python -m paper_spread_scanner`);
  3 of 4 demo spreads are net negative after costs, reported as-is.
- 15 unit tests, all passing (see `TEST_RESULTS.md`).
- `README.md`, `EXPERIMENT.md`, `CONTRIBUTING.md`, `docs/DEMO.md`, MIT
  license. AI-assisted development disclosed in the README.
- Earned so far: **€0**. No orders, no keys, no exchange connection.
