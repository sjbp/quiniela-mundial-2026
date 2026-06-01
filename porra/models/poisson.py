"""Independent-Poisson model: (lambda_h, lambda_a) -> EV-optimal PORRA scoreline."""
from __future__ import annotations
from functools import lru_cache
from ..scoring import joint_poisson, best_prediction


@lru_cache(maxsize=4096)
def optimal_scoreline(lh: float, la: float) -> tuple[int, int]:
    """EV-maximizing (home_goals, away_goals) prediction for a Poisson(lh) x Poisson(la) match.

    lambdas are rounded to 2 decimals for caching; that resolution is far below
    any meaningful difference in the optimal prediction.
    """
    ph, pa, _ = best_prediction(joint_poisson(lh, la))
    return ph, pa
