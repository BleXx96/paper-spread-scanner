# Contributing

Thanks for looking at this project. It is a small, offline, paper-trading
measurement tool and part of a documented zero-capital learning experiment
(see `EXPERIMENT.md`). Contributions that keep it honest and simple are
welcome.

## Ground rules

- **Paper only.** No live trading, no exchange order placement, no API-key
  handling, no wallet code. Pull requests adding those will be declined.
- **No profit claims.** Docs, comments, and examples must not promise or
  imply returns. Synthetic data must be labelled synthetic.
- **Disclose AI assistance.** If you used AI tools for code or text, say so
  in the PR description — this project discloses its own AI assistance in
  the README and expects the same.
- **No private data.** No real names, faces, account details, keys, or
  screenshots containing them, in code, issues, or demos.

## Development

Python ≥ 3.10, no third-party dependencies (please keep it that way;
discuss in an issue before adding one).

```bash
PYTHONPATH=src python3 -m paper_spread_scanner          # offline demo
PYTHONPATH=src python3 -m unittest discover -s tests -v # tests
```

- New math needs tests, including invalid-input cases (NaN/inf, negative
  prices, absurd costs) — validation is a feature here, not boilerplate.
- Keep `core.py` pure: no network, no file I/O, no global state.
- Update `EXPERIMENT.md` honestly if your change affects the log
  (mistakes and dead ends included).

## Reporting issues

Include the exact inputs, expected vs. actual output, and your Python
version. For calculation questions, show the fee/slippage assumptions you
used — most "bugs" in spread math are unstated cost assumptions.
