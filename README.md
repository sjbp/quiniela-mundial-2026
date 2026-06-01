# quiniela-mundial-2026

An **eval-first research framework** for the [porra.lat](https://porra.lat/) prediction pool
for the 2026 FIFA World Cup. We predict the scoreline of every group-stage match to maximise
**expected PORRA points**, and we hunt — rigorously — for signals that beat a strong baseline.

> **Scoring (per match):** `+2` correct winner/draw · `+1` home goals · `+1` away goals · `+1` goal difference · max **5** (exact). A score of **4 is mathematically impossible**.

## The thesis (so far)

1. **Pick the winner first, scoreline second.** The `+2` winner term dominates the EV.
2. **"Favourite wins 1-0" is ~optimal.** It captures ~99% of the theoretical maximum and, on
   144 real WC group matches (2014/18/22), scored **2.14 pts/match — the best single fixed
   prediction.** Predicting draws is the worst thing you can do (1.2 pts).
3. **A full Elo model fit on 49k internationals does _not_ (yet) significantly beat it**
   (+0.02 pts/match, 95% CI includes 0). The bar is high — see `leaderboard.md`.
4. The real edge likely lives in the **game-theory / decorrelation** and **matchday-3 live
   information** layers, not in exotic strength signals. See `docs/strategy.md`.

## Current leaderboard

See [`leaderboard.md`](leaderboard.md) (auto-generated). Snapshot:

| Strategy | Mean pts/match | vs baseline |
|---|---|---|
| `favorite_1_0` (baseline) | 2.139 | — |
| `elo_poisson` | 2.160 | +0.02 (within noise) |

## Layout

```
docs/        scoring · strategy · methodology · research_log (lab notebook) · limitations (the audit)
porra/       scoring · data · ratings (Elo) · models/ · signals/ · backtest (eval harness)
             stats (FDR + power + n_eff gate) · field (pool-ranking metric: P(win), not just EV)
experiments/ one numbered, reproducible script per experiment
autoresearch/ the propose→implement→eval→log loop (scaffold)
data/        raw/ (immutable source pulls) · processed/
figures/     analysis charts
leaderboard.md   auto-generated ranking of strategies by out-of-sample PORRA points
```

> **Before running the loop autonomously, read [`docs/limitations.md`](docs/limitations.md).** An
> adversarial audit found the loop would (without guards) fool itself statistically and optimise the
> wrong objective. The statistical gate (`porra/stats.py`) and the pool-ranking metric
> (`porra/field.py`) are now in place; the accumulation layer and MD3 evaluator are still TODO.

## Run it

```bash
uv sync                                            # or: pip install -e .
python data/fetch.py                               # pull raw datasets (not committed)
python experiments/exp_0001_baseline_validation.py # reproduce the empirical validation
python experiments/exp_0002_elo_ratings.py         # first signal; FDR/power gate + leaderboard.md
python experiments/exp_0003_pool_ranking.py        # pool-ranking metric: P(win) vs EV (fig6)
pytest                                             # scoring engine, stats gate, pool-rank harness
```

### CI

A ready-to-use GitHub Actions config lives at [`ci/ci.yml`](ci/ci.yml) (runs tests + reproduces the
backtest/leaderboard on every push). To enable it, move it to `.github/workflows/ci.yml` — that
requires a `gh` token with the `workflow` scope (`gh auth refresh -s workflow`).

## How research works here (eval-first, Karpathy-style)

The **backtest harness is sacred and deterministic**; nothing is "confirmed" until it beats the
baseline *out-of-sample* and a human promotes it in `docs/research_log.md`. Every hypothesis is
**pre-registered** before it's run, and we guard hard against overfitting (only ~144 eval matches).
See `docs/methodology.md`.

## Data sources

- [martj42/international_results](https://github.com/martj42/international_results) — 49k internationals (rating fit)
- [jfjelstul/worldcup](https://github.com/jfjelstul/worldcup) — World Cup results (evaluation)
- FIFA pre-tournament rankings (favorite proxy) — see `data/README.md`

## License

MIT. Not affiliated with porra.lat or FIFA. For fun and research.
