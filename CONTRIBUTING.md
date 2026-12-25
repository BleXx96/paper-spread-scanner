# Contributing

Thanks for looking at this project. It is a small, offline, paper-trading
measurement tool and part of a documented zero-capital learning experiment
(see `EXPERIMENT.md`). Contributions that keep it honest and simple are
welcome. The most valuable contribution right now is simply running it and
reporting back — see the feedback issue template.

## Ground rules

- **Paper only.** No live trading, no exchange order placement, no API-key
  handling, no wallet code. Pull requests adding those will be declined.
- **No profit claims.** Docs, comments, and examples must not promise or
  imply returns. Synthetic data must be labelled synthetic.
- **Disclose AI assistance.** If you used AI tools for code or text, say so
  in the PR description — this project discloses its own AI assistance in
  the README and expects the same.
- **No private data.** No real names, faces, account details, keys, wallet
  addresses, or balances in code, issues, or demos.
- **Be kind.** See `CODE_OF_CONDUCT.md`.

## Development

Python ≥ 3.10, no third-party dependencies (please keep it that way;
discuss in an issue before adding one).

```bash
PYTHONPATH=src python3 -m paper_spread_scanner          # offline demo
PYTHONPATH=src python3 -m unittest discover -s tests -v # tests
PYTHONPATH=src python3 examples/example_usage.py        # example
```

- New math needs tests, including invalid-input cases (NaN/inf, negative
  prices, absurd costs) — validation is a feature here, not boilerplate.
- Keep `core.py` pure: no network, no file I/O, no global state.
- Update `CHANGELOG.md` (Unreleased section) and, if your change affects
  the experiment log, `EXPERIMENT.md` — honestly, mistakes included.

## Good first issues

Three scoped starter tasks with acceptance criteria are drafted in
[`docs/GOOD_FIRST_ISSUES.md`](docs/GOOD_FIRST_ISSUES.md). Comment on the
corresponding issue before starting so work is not duplicated.

## Reporting issues

Use the issue templates. Include the exact inputs, expected vs. actual
output, and your Python version. For calculation questions, show the
fee/slippage assumptions you used — most "bugs" in spread math are
unstated cost assumptions.
