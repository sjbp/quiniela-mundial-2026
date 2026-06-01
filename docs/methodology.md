# Methodology — how we avoid fooling ourselves

We have only **~144 WC group matches** in the eval window. That is tiny. The single biggest risk
in this project is **overfitting / data-snooping**, so the rules below are not optional.

## The objective
Maximise **expected PORRA points per match, out-of-sample**. Because that metric is noisy at n=144
(we observed 2.14 vs 2.13 between strategies), we **optimise a lower-variance proper score
internally** — RPS / log-loss on the 1X2 (and on the scoreline) — and **confirm gains on porra
points**, the business metric. A model that improves RPS but not porra points is still progress;
one that "improves" porra points but not RPS is probably noise.

## Splits & leakage
- **Fit ratings/calibration on the large universe** (`international_results`, ~49k matches), never
  only on World Cups.
- **No look-ahead:** ratings as-of a tournament use only matches strictly *before* its start date
  (`ratings.ratings_asof`); the Elo→goals calibration is fit on matches before **2014-06-12**, so
  it never sees any of the three eval World Cups.
- **Leave-one-World-Cup-out** is the working cross-validation; per-tournament scores are always
  reported (`backtest.evaluate.by_tournament`).
- **Sacred holdout = WC 2026 itself.** The real out-of-sample test. We do not tune against it.

## Baselines (the bar to clear)
`favorite_1_0` → Elo-λ → **bookmaker closing odds** (the hard bar). A signal that doesn't beat
`favorite_1_0` out-of-sample is not promoted, period.

## Significance & multiple testing
- Every comparison reports a **paired bootstrap** over matches: mean diff, 95% CI, `P(model better)`
  (`backtest.paired_bootstrap`). A signal is "confirmed" only if the **95% CI clears 0**.
- We **pre-register** every hypothesis in `research_log.md` *before* running it, and we **count the
  hypotheses tested**. With many tests, apply Benjamini–Hochberg FDR (or deflate the CI). Reporting
  the count is mandatory — silent fishing is how you find fake signals in 144 games.

## Reproducibility
- One numbered, self-contained script per experiment in `experiments/`.
- Raw data in `data/raw/` is immutable; provenance in `data/README.md`.
- `leaderboard.md` is auto-generated; never hand-edited.
- Fixed seeds for any randomness.

## Promotion workflow (human-gated)
A signal moves from `signals/` (candidate) to the "confirmed" model only when: (1) CI clears 0
out-of-sample, (2) it also improves the proper score, (3) a human signs off in `research_log.md`.
