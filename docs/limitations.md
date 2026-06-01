# Limitations & known failure modes (read before turning the loop on)

An adversarial audit (3 independent agents, each running the live code) asked: *is this
framework well-defined enough to iterate autonomously, and what happens over many iterations?*
Verdict: **the deterministic core is solid, but as built the loop is not safe to run unattended.**
Three independent failure modes, with demonstrated numbers. Status tags show what's now fixed.

## A. It can't actually iterate or accumulate — *(software)*
- `autoresearch/run.py` `propose()`/`implement()` are `NotImplementedError` stubs — no agent wiring, parser, loop, budget, or stop rule. The loop halts at iteration 1.
- **Zero accumulation.** There is no "confirmed model" object; every signal is scored against a *fixed* `favorite_1_0` (2.139) forever. *Demonstrated:* promoting 5 "winners" leaves the baseline at 2.139 each time. The bar never rises → gains can't compound.
- `leaderboard.md` is clobbered (2 hardcoded rows); `research_log.md` is hand-written. No memory of past proposals → the proposer would re-propose the same backlog.
- **Status: OPEN.** Needs a `ConfirmedModel` registry, a results-store-driven append-only leaderboard, an auto-written machine-readable log, and agent wiring (JSON-structured proposer, scoped Write/exec, `--max-iters/--budget/--patience`).

## B. It would fool itself statistically — *(inference)* — **now guarded**
Demonstrated with 20,000 Monte-Carlo junk signals (true effect = 0):
- A useless signal clears a raw "95% CI > 0" gate **2.53%** of the time. P(≥1 false discovery): **50% by 27 iterations, 95% by 117, 99% by 180.**
- Selection inflates the leaderboard's best "edge" to **+0.14 (10 signals), +0.21 (50), +0.26 (200)** — vs the real Elo signal of +0.02.
- **Underpowered:** power to confirm a true +0.10 edge = **18%**; +0.05 = **8%**. 80% power at +0.10 needs **~1,015 matches** (we have 144). The Elo signal differs from baseline on only ~43/144 matches → effective n is far below 144.
- BH-FDR was documented but **implemented nowhere** (`grep` = 0 hits).
- **Status: FIXED for the gate, PARTIAL overall.** `porra/stats.py` adds power/MDE, `n_effective`, Benjamini-Hochberg FDR over an append-only `TestRegistry` (idempotent by hypothesis name), and `promotion_gate()` — now wired into `exp_0002` (which correctly returns *INCONCLUSIVE — underpowered* instead of "within noise"). **Still open:** raising n by expanding the eval universe (Euros / Copa América / qualifiers); true leave-one-WC-out refit; a rotating internal validation slice so the single WC-2026 holdout isn't the only uncontaminated test.

## C. It optimised the wrong dimension — *(scope)* — **now measurable**
The strategy doc says the edge is in the **relative/pool-ranking** (#6) and **temporal MD3** (#5)
layers, not strength signals. But `backtest.py` only scores **absolute EV per match** — exactly
the near-saturated layer.
- *Demonstrated (now reproducible via `exp_0003`):* against a 10-friend chalk field, pure chalk maximises EV (2.233 pts) but wins the pool only **15.8%**; deviating on **6** even games barely dents EV (2.221) yet **doubles pool-win probability to 32%**. The EV-only harness would *reject* the strategy that best wins the pool.
- The harness has no notion of matchday/standings, so any MD3 (#5) experiment must either leak (read other rows' results) or give up.
- **Status: #6 FIXED, #5 OPEN.** `porra/field.py` adds an opponent-field simulator + `P(win pool)` / expected-rank / `E[prize]` metric — the loop can now *see* #6. **Still open:** a matchday-sequential, standings-aware, leakage-safe evaluator for #5; odds/pick/schedule data loaders; gating the backlog so the proposer can't select a signal whose harness/data doesn't exist yet.

## What this means for "let it iterate"
Order matters: **fix what you measure and the inference before wiring autonomy.** With the gate
(B) and the pool metric (C) landed, a human-driven loop is now safe and honest. Full autonomy
still needs the accumulation layer (A), the MD3 evaluator (C/#5), data loaders, and an expanded
eval universe for power (B). Until then, expect strength-signal experiments to read *inconclusive*
(correctly) and the real progress to come from the #5/#6 harnesses.
