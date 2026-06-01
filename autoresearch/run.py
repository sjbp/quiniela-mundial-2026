"""autoresearch orchestrator — SCAFFOLD.

The deterministic eval+log path is real (see --demo). The propose/implement steps are LLM-driven
and intentionally not auto-wired yet (v1 = foundations first). See autoresearch/README.md.

    python autoresearch/run.py --demo      # exercise eval+log on the existing Elo signal
"""
from __future__ import annotations
import argparse, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))


def propose(state) -> dict:
    """STEP 1 (LLM). Read research_log + leaderboard, return the next hypothesis.
    Wire an agent here with prompts/proposer.md. Not auto-run in v1."""
    raise NotImplementedError("Proposer agent not wired — see autoresearch/README.md")


def implement(hypothesis: dict) -> pathlib.Path:
    """STEP 2 (LLM). Write porra/signals/<name>.py + experiments/exp_NNNN.py. Not auto-run in v1."""
    raise NotImplementedError("Implementer agent not wired — see autoresearch/README.md")


def evaluate_and_log():
    """STEPS 3-4 (deterministic). Run the harness and refresh the leaderboard.
    For the scaffold demo we just invoke the existing Elo experiment, which writes leaderboard.md."""
    import runpy
    exp = pathlib.Path(__file__).resolve().parent.parent / "experiments" / "exp_0002_elo_ratings.py"
    print(f"[eval] running {exp.name} (deterministic harness + leaderboard refresh)\n")
    runpy.run_path(str(exp), run_name="__main__")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true", help="exercise the deterministic eval+log path")
    args = ap.parse_args()
    if args.demo:
        evaluate_and_log()
        print("\n[promote] HUMAN GATE: review the result above + docs/research_log.md, then decide.")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
