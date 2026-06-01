"""exp_0001 — Reproduce the empirical validation + heuristic backtest (docs/strategy.md).

Run:  python experiments/exp_0001_baseline_validation.py
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from porra.data import load_wc_group_matches
from porra.scoring import points, achievable_totals
from porra.models.baseline import favorite_fixed

gs = load_wc_group_matches()
print(f"group-stage matches (WC 2014/18/22): n={len(gs)}")
print(f"achievable per-match totals = {sorted(achievable_totals())}  (4 impossible: {4 not in achievable_totals()})")
print(f"mean goals/match = {gs.tot.mean():.3f}   draw rate = {(gs.margin==0).mean():.1%}")
print("goal-difference distribution:", {int(m): round(float((gs.margin==m).mean()),3) for m in range(5)})
print(f"share with total<=2 goals = {(gs.tot<=2).mean():.0%}")

print("\nHEURISTIC BACKTEST (predicting for the FIFA favorite):")
def pf(fav):
    return lambda r: favorite_fixed(r.rh, r.ra, fav)
for name, fav in [("FAV 1-0",(1,0)),("FAV 2-1",(2,1)),("FAV 2-0",(2,0)),
                  ("FAV 3-1",(3,1)),("draw 1-1",(1,1)),("draw 0-0",(0,0))]:
    pr = gs.apply(lambda r: points(*favorite_fixed(r.rh, r.ra, fav), r.h, r.a), axis=1)
    print(f"  {name:<10} mean={pr.mean():.2f}  sd={pr.std():.2f}  P(exact)={(pr==5).mean():.0%}")
