"""Baseline predictors. The bar every signal must clear.

`favorite_1_0` is the headline baseline from docs/strategy.md: it captures ~99% of
the theoretically-optimal EV and beat every other simple heuristic in backtest.
"""
from __future__ import annotations


def favorite_1_0(rank_home: int, rank_away: int) -> tuple[int, int]:
    """Predict the better-ranked team to win 1-0 (oriented to the actual home/away)."""
    return (1, 0) if rank_home <= rank_away else (0, 1)


def favorite_fixed(rank_home: int, rank_away: int, fav=(1, 0)) -> tuple[int, int]:
    """Predict the favorite to win by a fixed scoreline `fav` = (fav_goals, dog_goals)."""
    fg, dg = fav
    return (fg, dg) if rank_home <= rank_away else (dg, fg)
