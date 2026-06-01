# Research log (lab notebook)

Append-only. **Pre-register each hypothesis before running it.** Every entry: hypothesis, method,
result (out-of-sample, with CI), verdict. The repo *is* the notebook.

Hypothesis count for multiple-testing correction is now maintained **in code** by
`porra.stats.TestRegistry` (`results/registry.jsonl`, idempotent by name) — not by this line.
The BH-FDR gate reads it automatically. See [`limitations.md`](limitations.md) for the audit.

---

## Backlog (pre-registered). **Blocked items may not be selected until their prerequisite lands.**

| # | Signal | Hypothesis | Headroom | Status / blocker |
|---|---|---|---|---|
| 2 | **Market odds → λ** | Closing 1X2 odds are the best per-match prior and the true bar to beat | high (= the bar) | 🔒 BLOCKED — no odds loader/data |
| 3 | Elo momentum / recent form | recent results add signal beyond the static rating | low–medium | ✅ runnable now |
| 4 | Rest / travel / time-zone | 2026's distances/altitudes (Mexico City, heat) move outcomes | medium (novel) | 🔒 BLOCKED — no schedule+geo |
| 5 | MD3 match-state | dead-rubber vs must-win intent beats talent on matchday 3 | high (temporal) | 🔒 BLOCKED — needs `sequential.py` evaluator |
| 6 | **Model the field** | decorrelate to win the *ranking*, not the EV | high (relative) | 🟡 measurable now via `field.py`; needs real pick data |
| 7 | Squad value / xG / availability | finer strength proxies than rank/Elo | low–medium | 🔒 BLOCKED — no Transfermarkt/xG |

### Infrastructure tasks (build these before the signals that need them)
| Task | Why | Status |
|---|---|---|
| `porra/stats.py` — FDR + power + n_eff gate | stop the loop fooling itself (audit B) | ✅ landed |
| `porra/field.py` — pool-rank metric | make #6 measurable (audit C) | ✅ landed |
| `porra/sequential.py` — matchday/standings eval | unblock #5 without leakage | ☐ TODO |
| `ConfirmedModel` registry + append-only leaderboard | let gains accumulate / bar rise (audit A) | ☐ TODO |
| Expand eval universe (Euros, Copa América, qualifiers) | raise n→~1000 for power (audit B) | ☐ TODO |
| Odds / schedule-geo / pick-aggregator loaders | unblock #2, #4, #6-data | ☐ TODO |
| Agent wiring for `propose()`/`implement()` + loop budget | autonomy (audit A) — do LAST | ☐ TODO |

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

### Audit (2026-06) — framework readiness for autonomous iteration · meta
**Finding:** 3-agent adversarial audit (see [`limitations.md`](limitations.md)). The eval core is
sound (leakage-clean, scoring proven), but the loop was (A) unable to accumulate, (B) statistically
self-deceiving — a junk signal clears a raw 95%-CI gate 2.53% of the time (→ false discovery near-
certain by ~120 iterations) while power to confirm a real +0.10 edge is only 18%, and (C) blind to
the high-headroom layers: pure chalk maximises EV but wins a 10-friend pool only 15.8% vs **32%**
for a 6-deviation decorrelated entry.
**Action taken:** landed `porra/stats.py` (FDR + power + n_eff promotion gate, wired into exp_0002,
which now reads *INCONCLUSIVE — underpowered* — the honest verdict) and `porra/field.py` +
`exp_0003` (pool-ranking metric, makes #6 measurable). Remaining work tracked in the infra table above.

### exp_0003 — pool-ranking harness demo · infrastructure
On a WC-2022 Elo DGP vs a 10-friend chalk field: EV peaks at 0 deviations (2.233 pts) but
P(win pool) peaks at **6 deviations (32.0%)** vs 15.8% for chalk. Confirms the absolute-EV backtest
points the opposite way to winning the pool; promotion for #6 must gate on P(win), not mean points.
