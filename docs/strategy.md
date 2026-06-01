# Optimal strategy for the PORRA — findings

This is the consolidated result of the analysis. Scoring mechanics live in
[`scoring.md`](scoring.md); evaluation rigor in [`methodology.md`](methodology.md).

## TL;DR — the master rule

**Pick the winner first, the scoreline second.** The `+2` winner term is double any other and
far easier to move (you can be 60–75% sure of a favourite's 1X2; the exact score is capped at
~12–15%). Everything below follows from this.

---

## 1. The EV-optimal prediction by match type

Modelling each match as independent Poisson goals `(λ_home, λ_away)` and maximising
`EV = 2·P(winner) + P(home) + P(away) + P(diff)` (`porra.scoring.best_prediction`) gives:

| Match type | Predict | EV (pts) |
|---|---|---|
| Toss-up (even, low-scoring) | **1-1** (≈ tied with a 1-goal pick) | ~1.6 |
| Favourite — slight to **strong** | **1-0** ← the workhorse | 1.9–2.5 |
| Clear blowout (elite vs minnow) | **2-0** | ~2.7 |
| Extreme mismatch (rare) | **3-0** | ~2.9 |

The `1-0` regime is **wide** — it's optimal for slight, clear *and* strong favourites. `2-0` only
wins for genuine blowouts; `3-0` essentially never. (See `figures/fig1_optimal_map.png` for the
full `(λ_home, λ_away)` map and `fig2_ev_decomposition.png` for where the points come from — the
winner term dominates.) Robust to a Dixon-Coles draw correction: no recommendation flips.

## 2. The counter-intuitive headline

Over a simulated 72-match group stage, **"favourite wins 1-0" captures ~99% of the theoretical
maximum** and *beats* the sophisticated-sounding "predict the single most-likely exact score"
(`fig3_strategy_showdown.png`). High-scoring "fun" predictions (3-1, 2-2) hurt on both EV and
jackpot chance. **Among same-winner scorelines, prefer the most probable goal difference** (a
1-goal margin for favourites) — it's a 2-for-1 (scores `+1` and guarantees the `+2`).

## 3. Empirical validation (144 real WC group matches, 2014/18/22)

`fig4_validation.png`, `fig5_backtest.png` — reproduce with `exp_0001`. The model assumptions hold:

| Assumption | Reality | |
|---|---|---|
| ~2.5–2.9 goals/match | **2.63** | ✅ |
| Margin of 1 goal dominates | **45%** of games | ✅✅ |
| Low scorelines dominate | {1-0,1-1,2-1,2-0,0-0} = **69%**; 1-0 & 2-1 most common (21% each) | ✅ |
| Exact-hit cap ~12–15% | backtest `FAV 1-0` hit exactly **14%** | ✅ |

**Backtest (predicting for the FIFA favourite):** `FAV 1-0` = **2.14 pts/match — the single best
fixed prediction**; `FAV 2-1` = 2.13; `FAV 2-0` = 1.97; always-draw = 1.19–1.22 (worst). The
favourite by rank wins 58% / draws 19% / loses 23%.

### The one refinement
Draws are only **19%** at the WC (vs ~26% from a naïve symmetric Poisson) — driven by mismatch
heterogeneity, **not** club-style draw inflation. Conditional check: even games (rank gap ≤7) draw
26% ≈ Poisson's 27% (no inflation); mismatches collapse to 13% draws / 72% favourite wins. **Upshot:
even in "even" games, backing a side 1-0 beats predicting the draw** (a side wins ~52% vs draw ~26%).
So the rule simplifies to: **favourite 1-0 almost always; 1-1 only for a genuinely even *and*
low-scoring game.** With 2026's 48 teams there will be *more* mismatches → this only strengthens.

## 4. Beyond EV — winning the pool (relative ranking)

You're scored against friends, not in a vacuum. If everyone picks chalk, scores correlate and the
pool is decided by a few differentiating games + luck (sd ≈ 13 pts over 72 games; the winner of a
10-person pool typically beats the mean by ~20 pts). So:

- **Convex payoff** (winner-take-all / top-heavy) → add *uncorrelated* variance: deviate on a small
  set of games. Dose ≈ **5–10** deviations (small pool) to **12–20** (large pool).
- **Concave payoff** (many prizes) → pure chalk EV-max; let gamblers eliminate themselves.
- **Deviate cheaply:** back the other side only on near-coin-flips the field treats as chalk.
  **Do NOT** sprinkle draws — a wrong draw forfeits the entire `+2`, the most expensive miss.

## 5. The temporal edge (matchday 3) — biggest untapped lever

Confirmed from the porra.lat FAQ: **each prediction locks at its own kickoff**, not before the
tournament. So predict MD3 games *after* seeing the group table and (leaked) lineups:

- **Dead rubbers** (both teams settled) → rotation, low intensity → **low scores / draws**.
- **Must-win desperation** → open, high-scoring; bump the scoreline up.
- **Qualified vs still-fighting** → motivation often beats talent; back the team that needs it.

Spend effort on **MD3, not MD1** (on MD1 everyone is equally blind and picks converge).

## 6. The playbook (do these)

1. Win the winner; scoreline second.
2. Default **favourite 1-0**; `1-1` only for even+low-scoring; `2-0` for clear blowouts; `3-0` ≈ never.
3. Among same-winner options, pick the most probable **goal difference**.
4. Concentrate effort and variance on **MD3** (table + lineups known).
5. Match contrarian **dose to the pool**; deviate only on cheap near-coin-flips.
6. Confirm the **tiebreaker rule** with the organiser (undocumented; can decide a close pool).

## Caveats
- Model = independent Poisson (Dixon-Coles tested, immaterial here). FIFA rank is a noisy favourite
  proxy; bookmaker odds would be cleaner. Eval n=144 is small — treat 0.01-pt gaps as noise.
- Data is 2014–2022; the 48-team 2026 format shifts the mix toward more mismatches.
