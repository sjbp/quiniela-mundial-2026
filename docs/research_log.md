# Research log (lab notebook)

Append-only. **Pre-register each hypothesis before running it.** Every entry: hypothesis, method,
result (out-of-sample, with CI), verdict. The repo *is* the notebook.

Hypotheses tested so far: **1** (track this count for multiple-testing correction).

---

## Backlog (pre-registered, not yet run)

| # | Signal | Hypothesis | Data needed | Expected headroom |
|---|---|---|---|---|
| 2 | **Market odds → λ** | Closing 1X2 odds are the best per-match prior and the true bar to beat | historical WC odds | high (but it's the bar) |
| 3 | Elo momentum / recent form | recent results add signal beyond the static rating | (have) | low–medium |
| 4 | Rest / travel / time-zone | 2026's extreme distances & altitudes (Mexico City, heat) move outcomes | schedule + geo | medium (novel) |
| 5 | MD3 match-state | dead-rubber vs must-win intent beats talent on matchday 3 | live group table | high (temporal) |
| 6 | **Model the field** | predict opponents' picks to decorrelate and win the *ranking*, not the EV | pick aggregators | high (relative layer) |
| 7 | Squad value / xG / availability | finer strength proxies than rank/Elo | Transfermarkt / xG | low–medium |

---

## Experiments

### #1 — Elo (fit on 49k internationals) → Poisson optimal scoreline · `exp_0002` · ⚠️ NOT CONFIRMED
**Pre-registration:** Elo ratings identify the favourite and mismatch size better than the FIFA
ranking; fed through the Poisson optimal solver they beat `favorite_1_0` out-of-sample.

**Method:** World-football Elo (`K=40`, goal-diff multiplier, `home_adv=65`) fit chronologically on
all internationals; Elo→goals calibrated on matches before 2014-06-12 (`β=0.0057`, `μ=2.75`,
n=17,839); per-WC ratings frozen pre-tournament (no leakage). Backtest on 144 WC group matches,
paired bootstrap vs `favorite_1_0`.

**Result:** `elo_poisson` = **2.160** pts/match vs baseline **2.139**. Diff **+0.021**, 95% CI
**[−0.17, +0.20]**, `P(elo better)=57%`. P(exact) 16% vs 14%.

**Verdict:** ⚠️ **Within noise — not promoted.** Consistent with the headline finding that
`favorite_1_0` is already near the ceiling. A strength model alone does not clear the bar; the
likely edge is in odds (#2), the relative/game-theory layer (#6), and the MD3 temporal layer (#5).
The harness, calibration, and Elo infra built here are reused by all of those.

**Next:** wire #2 (odds → λ) — if even market odds barely beat `favorite_1_0` on porra points,
that quantifies the (small) ceiling on strength-signal headroom and refocuses effort on #5/#6.
