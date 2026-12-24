# Faceless demo guide

How to show this project without a face, voice, or private data —
terminal only. Nothing here requires an account or publishing anything;
recording/sharing a demo is a separate, explicitly approved step.

## 60-second terminal demo (script)

Run from the repo root, in a clean terminal with a large font:

```bash
# 1. Tests first — proof it works, not a claim
PYTHONPATH=src python3 -m unittest discover -s tests -v

# 2. Offline demo on synthetic prices (say so on screen)
PYTHONPATH=src python3 -m paper_spread_scanner
```

Talking points (as on-screen text / captions, no voice needed):

1. "Paper trading only — no orders, no keys, no real money."
2. "+5 bps gross spread → −25 bps net after fees + slippage. Small
   spreads are not free money."
3. "Drawdown + kill-switch: the simulation stops itself at −10 %."
4. "Built from €0 as a documented experiment — see EXPERIMENT.md,
   including the mistakes."

## Recording checklist (privacy)

- [ ] Terminal only; no webcam, no voice, no desktop notifications.
- [ ] Prompt shows no real name, hostname, or private paths
      (e.g. `PS1='$ '` before recording).
- [ ] No browser tabs, wallets, balances, or account pages on screen.
- [ ] Synthetic data labelled as synthetic in the caption/description.
- [ ] AI-assisted development disclosed in the description.
- [ ] No profit promises in title, thumbnail, or description.

A plain text transcript of the demo output is an acceptable substitute
for video everywhere this project is shown.
