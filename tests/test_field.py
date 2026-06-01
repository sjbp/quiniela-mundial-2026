"""Tests for the pool-ranking harness — including the core divergence claim."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from porra.field import make_field, build_entry, simulate_pool


def _dgp(n=24, seed=0):
    rng = np.random.default_rng(seed)
    base = rng.uniform(1.0, 1.5, n)
    gap = rng.uniform(-0.2, 0.2, n)              # mostly EVEN games (decorrelation has room)
    return [(max(0.3, b + g/2), max(0.3, b - g/2)) for b, g in zip(base, gap)]


def test_simulate_pool_basic_invariants():
    dgp = _dgp()
    field = make_field(dgp, n_opp=8, dev_rate=0.15, rng=np.random.default_rng(1))
    our = build_entry(dgp, deviations=0)
    r = simulate_pool(our, dgp, field, n_sims=2000, seed=2)
    assert 0.0 <= r["p_win"] <= 1.0
    assert r["expected_rank"] >= 1.0
    assert r["our_mean_pts"] > 0


def test_build_entry_deviations_change_picks():
    dgp = _dgp()
    base = build_entry(dgp, deviations=0)
    dev = build_entry(dgp, deviations=5)
    assert (base != dev).any()
    assert int((base != dev).any(axis=1).sum()) == 5   # exactly 5 matches changed


def test_decorrelation_raises_pwin_at_lower_ev():
    """The headline: some deviation>0 wins the pool MORE often than pure chalk,
    even though its expected points are LOWER. (The EV-only backtest is blind to this.)"""
    dgp = _dgp(n=30)
    field = make_field(dgp, n_opp=10, dev_rate=0.15, rng=np.random.default_rng(3))
    chalk = simulate_pool(build_entry(dgp, 0), dgp, field, n_sims=4000, seed=5)
    best_pwin = max(simulate_pool(build_entry(dgp, d), dgp, field, n_sims=4000, seed=5)["p_win"]
                    for d in (4, 6, 8))
    dev_ev = simulate_pool(build_entry(dgp, 6), dgp, field, n_sims=4000, seed=5)["our_mean_pts"]
    assert best_pwin > chalk["p_win"]            # decorrelation wins more
    assert dev_ev < chalk["our_mean_pts"]        # ...at lower expected points
