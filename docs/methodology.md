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
- **Current reality (be honest):** there is a *single fixed* pre-2014 calibration (`β`, `μ`) applied
  to all three eval WCs, with **per-tournament reporting** (`backtest.evaluate.by_tournament`). This
  is leakage-free but is **not** a per-fold refit. True leave-one-WC-out (refit excluding the test
  WC; require the edge to hold in every fold) is a TODO — see `limitations.md` and `research_log.md`.
- **Sacred holdout = WC 2026 itself.** The real out-of-sample test. We do not tune against it. Note:
  it is a *single* shot — it can reject a final pick but cannot protect the many intermediate
  decisions, so it is not a substitute for the FDR/power gate below or a rotating validation slice.

## Baselines (the bar to clear)
`favorite_1_0` → Elo-λ → **bookmaker closing odds** (the hard bar). A signal that doesn't beat
`favorite_1_0` out-of-sample is not promoted, period.

## Significance, power & multiple testing — enforced in code (`porra/stats.py`)
- Every comparison reports a **paired bootstrap** over matches: mean diff, 95% CI, one-sided p-value
  (`backtest.paired_bootstrap`).
- Promotion goes through **`stats.promotion_gate`**, which jointly requires: mean_diff > 0, the
  p-value survives **Benjamini–Hochberg FDR** across **all** tests in `stats.TestRegistry`
  (`results/registry.jsonl` — the authoritative, code-maintained hypothesis counter, idempotent by
  name), and enough **effective sample size** (`n_effective` = matches where the predictions differ).
- **Power is reported, not assumed.** The gate computes the minimum detectable effect and the power
  to see a realistic 0.10-pt edge; underpowered comparisons return *INCONCLUSIVE*, not "confirmed".
  At n≈144 the MDE is ~0.19–0.27 pts/match while real edges are <0.10 — so most strength-signal
  results *should* read inconclusive until the eval universe is expanded. That is correct behaviour.

## Two objectives, two metrics
- **Absolute EV** (mean porra points) — for strength signals, gated as above. Near-saturated.
- **Pool rank** (`porra/field.py`: `P(win pool)`, expected rank, `E[prize]`) — for the relative /
  decorrelation layer (#6). These objectives *diverge*: the EV-max entry is rarely the pool-win-max
  entry (see `exp_0003`). Promotion for #6 gates on `P(win)`, never on mean points.

## Reproducibility
- One numbered, self-contained script per experiment in `experiments/`.
- Raw data in `data/raw/` is immutable; provenance in `data/README.md`.
- `leaderboard.md` is auto-generated; never hand-edited.
- Fixed seeds for any randomness.

## Promotion workflow (human-gated)
A signal moves from `signals/` (candidate) to the "confirmed" model only when: (1) CI clears 0
out-of-sample, (2) it also improves the proper score, (3) a human signs off in `research_log.md`.
