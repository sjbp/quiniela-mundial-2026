"""PORRA scoring engine — the single source of truth for how points work.

Per match, for a prediction (ph, pa) vs an actual result (ah, aa):
    +2  correct winner / draw class   sign(ph-pa) == sign(ah-aa)
    +1  correct home goals            ph == ah
    +1  correct away goals            pa == aa
    +1  correct goal difference       (ph-pa) == (ah-aa)

Verified properties (see tests/test_scoring.py):
  * Achievable per-match totals are exactly {0, 1, 2, 3, 5}. A 4 is IMPOSSIBLE.
  * E[points] decomposes linearly:
        EV = 2*P(winner) + P(home exact) + P(away exact) + P(diff exact)
"""
from __future__ import annotations
import numpy as np

__all__ = ["points", "joint_poisson", "ev", "ev_components", "best_prediction",
           "points_distribution", "achievable_totals"]


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def points(ph: int, pa: int, ah: int, aa: int) -> int:
    """PORRA points for predicting (ph, pa) when the actual result is (ah, aa)."""
    s = 0
    if _sign(ph - pa) == _sign(ah - aa):
        s += 2
    if ph == ah:
        s += 1
    if pa == aa:
        s += 1
    if (ph - pa) == (ah - aa):
        s += 1
    return s


def achievable_totals(maxg: int = 8) -> set[int]:
    """Brute-force the set of attainable per-match point totals (proves 4 is impossible)."""
    out = set()
    for ph in range(maxg + 1):
        for pa in range(maxg + 1):
            for ah in range(maxg + 1):
                for aa in range(maxg + 1):
                    out.add(points(ph, pa, ah, aa))
    return out


def joint_poisson(lh: float, la: float, kmax: int = 12) -> np.ndarray:
    """Independent-Poisson joint distribution. J[i, j] = P(home=i, away=j)."""
    from math import exp, factorial
    def pmf(lam):
        v = np.array([exp(-lam) * lam ** k / factorial(k) for k in range(kmax + 1)])
        return v / v.sum()  # renormalize truncated tail
    return np.outer(pmf(lh), pmf(la))


def ev(ph: int, pa: int, J: np.ndarray) -> float:
    """Expected PORRA points of predicting (ph, pa) under joint distribution J."""
    n = J.shape[0]
    i = np.arange(n)[:, None] * np.ones((1, n), int)
    j = np.ones((n, 1), int) * np.arange(n)[None, :]
    win = (np.sign(ph - pa) == np.sign(i - j)) * 2
    home = (ph == i)
    away = (pa == j)
    diff = ((ph - pa) == (i - j))
    return float((J * (win + home + away + diff)).sum())


def ev_components(ph: int, pa: int, J: np.ndarray) -> dict[str, float]:
    n = J.shape[0]
    i = np.arange(n)[:, None] * np.ones((1, n), int)
    j = np.ones((n, 1), int) * np.arange(n)[None, :]
    return {
        "winner": float((J * (np.sign(ph - pa) == np.sign(i - j)) * 2).sum()),
        "home":   float((J * (ph == i)).sum()),
        "away":   float((J * (pa == j)).sum()),
        "diff":   float((J * ((ph - pa) == (i - j))).sum()),
        "exact":  float(J[ph, pa]) if (ph < n and pa < n) else 0.0,
    }


def best_prediction(J: np.ndarray, rng: int = 7) -> tuple[int, int, float]:
    """Return the EV-maximizing (ph, pa, ev) over the grid [0, rng)."""
    best = (0, 0, -1.0)
    for ph in range(rng):
        for pa in range(rng):
            e = ev(ph, pa, J)
            if e > best[2] + 1e-12:
                best = (ph, pa, e)
    return best


def points_distribution(ph: int, pa: int, J: np.ndarray) -> dict[int, float]:
    """Probability of scoring each possible point total {0,1,2,3,5}."""
    n = J.shape[0]
    dist = {0: 0.0, 1: 0.0, 2: 0.0, 3: 0.0, 5: 0.0}
    for i in range(n):
        for j in range(n):
            dist[points(ph, pa, i, j)] += float(J[i, j])
    return dist
