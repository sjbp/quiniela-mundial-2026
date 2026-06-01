"""The scoring engine is sacred — these tests pin down its verified properties."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from porra.scoring import points, achievable_totals, joint_poisson, ev, best_prediction


def test_four_is_impossible():
    assert achievable_totals(8) == {0, 1, 2, 3, 5}


def test_point_examples():
    assert points(2, 1, 2, 1) == 5          # exact
    assert points(1, 0, 2, 1) == 3          # winner + diff
    assert points(3, 0, 2, 1) == 2          # winner only
    assert points(2, 1, 0, 1) == 1          # wrong winner, away goals right
    assert points(0, 0, 2, 1) == 0          # nothing


def test_ev_decomposition_matches_bruteforce():
    J = joint_poisson(1.7, 0.9)
    # EV computed via the vectorized decomposition must equal a brute-force sum.
    brute = sum(J[i, j] * points(2, 0, i, j) for i in range(J.shape[0]) for j in range(J.shape[0]))
    assert abs(ev(2, 0, J) - brute) < 1e-9


def test_favorite_regimes():
    # 1-0 is optimal across a wide favourite band; 2-0 only for blowouts.
    assert best_prediction(joint_poisson(1.9, 0.85))[:2] == (1, 0)
    assert best_prediction(joint_poisson(2.9, 0.55))[:2] == (2, 0)
