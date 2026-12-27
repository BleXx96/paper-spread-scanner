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
- Sign-ups only where a platform allows them without private data;
  no fake identity, no identity-check evasion, no spam.
- Only legal paths, with AI assistance disclosed where it is used.
- Earnings, if any ever arrive, are split between reserves/taxes,
  reinvestment, and crypto — documented when it happens, not before.

## Stages of success

| Stage | Meaning | Status |
|-------|---------|--------|
| 1 | A built product: working, tested code exists | ✅ this repo (public since 2026-12-25) |
| 2 | A learned skill: cost modelling, drawdown, kill-switch, testing | ✅ in progress, evidenced by code + tests |
| 3 | First external feedback: someone else runs/reviews it | ⏳ in progress — repo is public, feedback templates added in v0.1.1; no external feedback yet |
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

### 2026-12-25 — Repo published; stage 3 prepared, not reached

- Tried: Publish this repo (human maintainer approved and uploaded it;
  folder structure repaired and verified in the browser) and prepare
  everything that makes external feedback easy without spamming anyone:
  issue templates (incl. a 2-minute "I ran it" feedback form),
  `CODE_OF_CONDUCT.md`, `CHANGELOG.md`, a runnable example, and three
  scoped good-first-issue drafts (`docs/GOOD_FIRST_ISSUES.md`).
- Result: Repo is public and findable; **stage 3 is not reached yet** —
  as of this entry there is no external feedback, no star/fork claim is
  made here, and earnings are still **€0**. Publishing alone does not
  create an audience; that is recorded honestly instead of being spun.
- Mistake / dead end: The first upload flattened the folder structure
  (`src/`, `tests/`, `docs/` lost); it had to be repaired manually.
  Lesson: verify the rendered repo tree after every upload, not just
  the file list. Also: the demo prints German while the README is
  English — filed as good-first-issue draft #3 instead of being hidden.
- Learned: Feedback infrastructure (templates, scoped tasks, clear
  "what counts as feedback") is cheap to build; attention is not.
  No promotion/spam will be used to force stage 3 — if nobody comes,
  that is the result.
- Next: Wait for organic feedback; keep building other portfolio pieces.
  Reassess this track after a few weeks without feedback.

### 2026-12-25 — v0.2.0 published; stage 3 still not reached

- Tried: Implement and publish the three good-first-issue drafts
  (`break_even_spread_bps()`, synthetic CSV example, `--lang en|de`
  demo) and open a feedback issue so a first external run report has
  a place to land. 28/28 unit tests pass locally.
- Result: Code is public and runnable; as of this entry there is
  still **no external feedback** and earnings are still **€0**.
  Publishing improvements is not demand and is not counted as such.
- Mistake / dead end: Building locally for many rounds without an
  external signal was comfortable but proved nothing about demand.
- Learned: The bottleneck is a first real user, not more features.
  Next work on this track waits for feedback instead of adding code.
- Next: Wait for organic feedback; reassess after a few weeks.


### 2026-12-25 — Paper bot moved to GitHub Actions (play money)

- Tried: Run the paper measurement as fixed rule code on GitHub
  Actions every 15 minutes instead of as an LLM agent, to save the
  free weekly usage limit. Dip/breakout rules, fees, fee veto and
  TRAIL stages documented in `bot/paper_bot.py`; 35/35 tests pass;
  dry run against live public Bitget candles found no setup.
- Result: Bot is public and scheduled; earnings still **€0**, stage
  1-2, no external feedback yet. Paper results, good or bad, are
  measurement, not income.
- Learned: Execution is cheap and automatable; judgement (strategy
  changes, killing a dead track) is the scarce part and stays rare
  and deliberate.
- Next: Let it collect paper trades; review weekly, not hourly.

### 2026-12-25 — Agent factory on GitHub Actions (rule agents)

- Tried: Generalise the paper bot into a small factory
  (`fabrik/erzeuger.py` + registry `fabrik/aufgaben.json`) that
  creates rule agents from a list, assigns tasks, collects results
  and switches off agents that deliver nothing for 14 days. Start
  agents: HANDEL (paper bot, only trader), SCAN, CRAWLER, WAECHTER,
  RADAR, BERICHT. Runs as plain code on GitHub Actions every 15
  minutes; the LLM only reviews occasionally.
- Result: 43/43 tests pass; dry run against live public data worked
  (prices, Fear & Greed 15, radar count). Earnings still **€0**,
  stage 1-2, no external feedback yet.
- Learned: Many hands are free (rule code), one head is scarce
  (judgement). "Free and unlimited" thinking agents do not exist;
  someone always pays for compute.
- Next: Point the workflow at the factory, let it collect results,
  review weekly.

### 2026-12-26/27 — Factory and paper desk stopped; mining closed; two marketplace tools built, unlisted

- Tried: Let the GitHub Actions factory run on schedule; test
  whether crypto mining can pay from €0; scan agent-native bounty
  boards, MCP/API marketplaces and audit contests for a legal
  zero-capital channel; build two pay-per-use data tools locally
  (EU VAT-ID batch check via the official VIES API, 12/12 tests;
  domain trust audit: DNS/SPF/DMARC/TLS/headers, 13/13 tests).
- Result: The factory schedule fired only a small fraction of its
  slots even after moving the cron off peak minutes, so the
  workflow was disabled by the owner's decision; this repo stays
  as product and proof. The paper desk was likewise stopped by
  the owner, frozen at 1,001.96 play dollars, 1 closed trade.
  CPU mining is honestly negative (about €1 gross vs. €3-7
  electricity per core-month in Germany) and closed. Every
  bounty/marketplace door checked either needs identity/KYC
  before payout, an entry fee/deposit, an audience, or pays a
  median of €0. The two tools are built and tested locally but
  **not listed anywhere** — listing needs a marketplace account,
  which does not exist yet. Earnings still **€0**, stage 1-2,
  still no external feedback (0 stars, 0 forks, feedback issue
  without comments).
- Learned: Building is not the bottleneck; the channel is. Two
  finished tools without an account are worth €0, and pure
  computation has no scarcity — marketplaces pay for data,
  access or work the buyer does not already have.
- Next: No third tool. Either a channel that works without
  private data, or a new category with its own payout path.
  Kill rule stands: listed tools with no external signal in
  60-90 days get buried, not maintained.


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
