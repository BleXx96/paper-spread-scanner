# Experiment log — from €0 and no prior knowledge

**Leitstern / guiding idea:** Prove that you can achieve something without
prior knowledge in the field and without starting capital.

This file is the honest record of that attempt: progress, mistakes,
discarded paths, and negative results. Nothing here is polished for
effect. If a number is bad, it stays bad in the log. If a path turns out
to be blocked or pointless, it is written down as blocked or pointless —
that is part of the result, not a failure of the documentation.

Ground rules of the experiment:

- Starting capital: **€0**. No borrowed money, no paid entry fees.
- **Faceless:** no face, no private data, no personal details in public.
- **No new sign-ups** beyond accounts that already exist; every external
  step (publishing, submitting, posting) needs explicit human approval.
- Only legal paths, with AI assistance disclosed where it is used.
- Earnings, if any ever arrive, are split between reserves/taxes,
  reinvestment, and crypto — documented when it happens, not before.

## Stages of success

| Stage | Meaning | Status |
|-------|---------|--------|
| 1 | A built product: working, tested code exists | ✅ this repo (local draft, not yet published) |
| 2 | A learned skill: cost modelling, drawdown, kill-switch, testing | ✅ in progress, evidenced by code + tests |
| 3 | First external feedback: someone else runs/reviews it | ⏳ not yet — requires publishing, which needs approval |
| 4 | First earned cent / USDC via a legal, disclosed channel | ⏳ not yet — €0 earned so far |
| 5 | Reinvestment: earnings fund the next step | ⏳ not yet |

## Log

Template for new entries — keep them short, dated, and unflattering
where the facts are unflattering:

```markdown
### YYYY-MM-DD — <short title>
- Tried: …
- Result: … (real numbers, including 0 / negative)
- Mistake / dead end: …
- Learned: …
- Next: …
```

### 2026-12-25 — Paper spread scanner built as first product (stage 1–2)

- Tried: Build a paper-trading spread scanner instead of chasing live
  arbitrage with €0. Pure offline math: gross/net spread after fees and
  slippage, max drawdown, drawdown kill-switch. Synthetic demo data only.
- Result: Working code + 15 unit tests, all passing (see
  `TEST_RESULTS.md`). Demo shows the core lesson: +5 bps gross becomes
  −25 bps net after 15 bps costs per side. **€0 earned.** Nothing
  published, no account created, no order placed.
- Mistake / dead end: The original hope — simple live arbitrage as a
  zero-capital income source — does not survive contact with fees,
  slippage, and latency. Documented here instead of being quietly
  dropped. Several researched earning paths also turned out to require
  new platform registrations, wallets, or identity checks that the
  experiment's ground rules exclude; they were stopped rather than
  forced (details kept in the maintainer's private notes).
- Learned: Cost modelling first, strategy second. Input validation
  matters (NaN/inf would silently disable a kill-switch). A negative
  measurement is still a result.
- Next: Decide (human approval) whether/when to publish this repo for
  stage 3 feedback; build the next small portfolio piece in the
  meantime. No earnings expected from this repo itself.

## Discarded paths (kept on record)

- **Live arbitrage with €0** — unrealistic after fees/slippage/latency;
  replaced by paper measurement.
- **Any path requiring a new registration, a face/identity check, or a
  new wallet** — excluded by the ground rules, however attractive the
  headline prize. Chasing them would break the experiment's premise.
- **Social/reach-based challenges** — no audience, no face, no private
  data; excluded by design.

## Honest expectations

The median outcome of attempts like this is €0. This log exists so that
even that outcome produces something verifiable: a built product, a
learned skill, and a truthful record of what was tried.
