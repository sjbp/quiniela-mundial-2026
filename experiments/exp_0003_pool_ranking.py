"""exp_0003 — Demonstrate the pool-ranking harness (porra/field.py).

Shows the divergence the absolute-EV backtest is blind to: as we decorrelate from a chalk
field, our expected POINTS fall but our probability of WINNING the pool rises and peaks.
The DGP is the Elo lambdas for WC-2022's group matches (a realistic strength slate).

Run:  python experiments/exp_0003_pool_ranking.py
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from porra.data import load_intl_results, load_wc_group_matches
from porra.signals.elo import EloModel
from porra.field import make_field, build_entry, simulate_pool

intl = load_intl_results()
gs = load_wc_group_matches()
model = EloModel(intl)
g22 = gs[gs.tournament_id == "WC-2022"]
dgp = [model.lambdas("WC-2022", r.home_team_name, r.away_team_name) for r in g22.itertuples()]
print(f"DGP = {len(dgp)} WC-2022 group matches (Elo lambdas).  Field = 10 chalk-ish friends.\n")

rng = np.random.default_rng(7)
field = make_field(dgp, n_opp=10, dev_rate=0.15, rng=rng)

print(f"{'deviations':>10}{'EV pts/match':>14}{'P(win pool)':>13}{'E[rank]':>9}")
rows = []
for dev in [0, 2, 4, 6, 8, 10, 12, 16]:
    our = build_entry(dgp, deviations=dev)
    r = simulate_pool(our, dgp, field, n_sims=8000, seed=1)
    rows.append((dev, r["our_mean_pts"], r["p_win"], r["expected_rank"]))
    print(f"{dev:>10}{r['our_mean_pts']:>14.3f}{r['p_win']:>13.1%}{r['expected_rank']:>9.2f}")

ev = [r[1] for r in rows]; pw = [r[2] for r in rows]; devs = [r[0] for r in rows]
best = int(np.argmax(pw))
print(f"\nEV is maximised at {devs[int(np.argmax(ev))]} deviations ({max(ev):.3f} pts);"
      f" P(win) is maximised at {devs[best]} deviations ({pw[best]:.1%}).")
print("=> The absolute-EV backtest would REJECT the very strategy that best wins the pool.")

try:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    M="#4A25AA"; L="#8066C4"
    fig, ax1 = plt.subplots(figsize=(8, 5))
    ax1.plot(devs, ev, "o-", color=L, label="EV (pts/match)")
    ax1.set_xlabel("# decorrelating deviations (on the most even games)")
    ax1.set_ylabel("Expected points / match", color=L)
    ax2 = ax1.twinx()
    ax2.plot(devs, [p*100 for p in pw], "s-", color=M, label="P(win pool)")
    ax2.set_ylabel("P(win pool), %", color=M)
    ax2.axvline(devs[best], ls="--", color=M, alpha=0.5)
    ax1.set_title("Pool-ranking vs absolute-EV: they point different ways\n(10-friend chalk field, WC-2022 DGP)",
                  color=M, fontweight="bold")
    fig.tight_layout()
    out = pathlib.Path(__file__).resolve().parent.parent / "figures" / "fig6_pool_ranking.png"
    fig.savefig(out, dpi=150, bbox_inches="tight"); print(f"wrote {out}")
except Exception as e:
    print(f"(chart skipped: {e})")
