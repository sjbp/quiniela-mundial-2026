# The PORRA scoring system — structure & math

For a prediction `(ph, pa)` (home/away goals) vs an actual result `(ah, aa)`:

| Points | Condition |
|---|---|
| **+2** | correct winner / draw class — `sign(ph−pa) == sign(ah−aa)` |
| **+1** | correct home goals — `ph == ah` |
| **+1** | correct away goals — `pa == aa` |
| **+1** | correct goal difference — `(ph−pa) == (ah−aa)` |

Maximum = **5** (exact score).

## Result 1 — achievable totals are {0, 1, 2, 3, 5}; a **4 is impossible**

Proof (brute-force verified in `tests/test_scoring.py` via `scoring.achievable_totals`):
a score of 4 would require the winner (`+2`) plus exactly **two** of {home, away, diff}. But:

- **Any two of {home-exact, away-exact, diff-exact} force the exact score (=5).**
  e.g. home-exact AND diff-exact => `ah=ph` and `ah-aa=ph-pa` => `aa=pa`.
- **diff-exact => winner-correct** (equal differences have the same sign).
- A non-winner can score **at most 1** (one of home/away exact; two would imply diff-exact, hence the winner).

So the only attainable tuples are `0` (nothing), `1` (one goal-count, wrong winner), `2` (winner
only), `3` (winner + one of home/away/diff), `5` (exact). **There is no path to 4.**

### Strategic consequence
The decisive line is between **3 and 1** — i.e. **getting the winner right or wrong**. That `+2`
is where the pool is won or lost; the exact-score `5` is mostly luck (capped ~12–15%, see below).

## Result 2 — expected points decompose linearly

For any distribution over results with marginals/joint as below:

```
EV(ph, pa) = 2·P(winner) + P(home=ph) + P(away=pa) + P(diff = ph−pa)
```

This is exact (each indicator is linear; `scoring.ev` computes it). It tells you the four levers:

- **Winner (weight 2):** maximised by predicting the most likely outcome class. *Biggest lever.*
- **Home / Away goals:** maximised at the modes of each team's goal marginal.
- **Goal difference:** maximised at the modal margin. A correct difference is a **2-for-1**: it
  scores `+1` *and* guarantees the `+2` winner. Among same-winner scorelines, prefer the most
  probable margin (for a favourite that's a 1-goal win → another reason `1-0` dominates).

## Result 3 — the exact-score cap

Even with the EV-optimal prediction, `P(exact) ≈ 12–15%` per match (15% at the extremes). So
**don't chase the 5** — bank the partial points; the winner term and the margin decide the season.

See `docs/strategy.md` for the EV-optimal prediction by match type and the empirical validation.
