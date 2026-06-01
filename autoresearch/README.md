# autoresearch — the propose → implement → eval → log loop

A Karpathy-style automated research loop. The **eval harness is the sacred, deterministic core**;
the LLM is only the *proposer/implementer*. Nothing is trusted until it clears the bar
out-of-sample and a human promotes it.

```
┌─ 1. PROPOSE  (LLM) ── reads research_log.md + leaderboard.md → next hypothesis from the backlog
│
├─ 2. IMPLEMENT (LLM) ── writes porra/signals/<name>.py + experiments/exp_NNNN.py
│
├─ 3. EVALUATE (deterministic) ── leave-one-WC-out · vs baselines · porra pts + RPS · bootstrap CI
│
├─ 4. LOG (deterministic) ── append result to research_log.md · regenerate leaderboard.md
│
└─ 5. PROMOTE (HUMAN GATE) ── accept the signal into the confirmed model, or discard
        └─ loop
```

## Status: scaffold (loop not auto-run yet)

By design (v1 = foundations first), the proposer/implementer agent is **not** wired to run
autonomously. `run.py` documents the orchestration and exposes a `--demo` that exercises the
deterministic eval+log path on the existing Elo signal, proving the wiring end-to-end.

## Guardrails (see ../docs/methodology.md)
- Pre-register every hypothesis in `research_log.md` *before* running.
- Count hypotheses tested → Benjamini–Hochberg / deflated CI for multiple testing.
- A signal is "confirmed" only if its 95% CI clears 0 **and** it improves the proper score (RPS).
- WC 2026 is a sacred holdout; never tuned against.

## When you do turn the loop on
Plug an agent (e.g. Claude via the Agent SDK, or the same Workflow tooling used to build this repo)
into `propose()` / `implement()` with `prompts/proposer.md`. Keep the human promotion gate.
