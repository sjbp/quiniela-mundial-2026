"""World-football Elo, fit on the full international-match history.

Why Elo on all internationals (not just World Cups): there are only ~144 WC group
matches in our eval window — far too few to fit anything without overfitting. So we
fit team strength on ~49k internationals and only *evaluate* the porra strategy on WC
group stages. Ratings as-of a tournament use ONLY matches strictly before it (no leak).
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class EloParams:
    base: float = 1500.0
    K: float = 40.0
    home_adv: float = 65.0      # Elo points; applied only to non-neutral home side
    floor_lambda: float = 0.15


def _gd_multiplier(gd: int) -> float:
    """World-Football-Elo goal-difference index: bigger wins move ratings more."""
    g = abs(gd)
    if g <= 1:
        return 1.0
    if g == 2:
        return 1.5
    return (11 + g) / 8.0


def _replay(df: pd.DataFrame, p: EloParams, collect: bool = False):
    """Single chronological pass. Returns (ratings, records).

    records (only if collect): list of (eff_diff, supremacy, total) for established
    matchups, used to calibrate the Elo-diff -> goals mapping.
    """
    R: dict[str, float] = {}
    n_games: dict[str, int] = {}
    records: list[tuple[float, int, int]] = []
    for ht, at, hs, as_, neutral, year in zip(
        df.home_team.values, df.away_team.values, df.home_score.values,
        df.away_score.values, df.neutral.values, df.date.dt.year.values
    ):
        rh = R.get(ht, p.base); ra = R.get(at, p.base)
        ha = 0.0 if neutral else p.home_adv
        eff = rh - ra + ha
        exp_home = 1.0 / (1.0 + 10 ** (-eff / 400.0))
        if collect and n_games.get(ht, 0) >= 10 and n_games.get(at, 0) >= 10 and year >= 1994:
            records.append((eff, int(hs - as_), int(hs + as_)))
        res = 1.0 if hs > as_ else (0.5 if hs == as_ else 0.0)
        delta = p.K * _gd_multiplier(hs - as_) * (res - exp_home)
        R[ht] = rh + delta; R[at] = ra - delta
        n_games[ht] = n_games.get(ht, 0) + 1; n_games[at] = n_games.get(at, 0) + 1
    return R, records


def ratings_asof(intl: pd.DataFrame, cutoff: str, p: EloParams = EloParams()) -> dict[str, float]:
    """Elo ratings using only matches strictly before `cutoff` (YYYY-MM-DD)."""
    sub = intl[intl.date < pd.Timestamp(cutoff)]
    return _replay(sub, p)[0]


def calibrate_lambda(intl: pd.DataFrame, before: str, p: EloParams = EloParams()):
    """Fit (beta, mu): supremacy ~= beta * eff_elo_diff, mu = mean total goals.

    Calibrated on matches before `before` so there is no leakage into the eval WCs.
    """
    _, recs = _replay(intl[intl.date < pd.Timestamp(before)], p, collect=True)
    d = np.array([r[0] for r in recs], float)
    s = np.array([r[1] for r in recs], float)
    tot = np.array([r[2] for r in recs], float)
    beta = float((d @ s) / (d @ d))          # least squares through the origin
    mu = float(tot.mean())
    return beta, mu, len(recs)


def elo_to_lambda(r_home, r_away, neutral, beta, mu, p: EloParams = EloParams()):
    """Map Elo ratings -> (lambda_home, lambda_away) goal expectations."""
    ha = 0.0 if neutral else p.home_adv
    supremacy = beta * (r_home - r_away + ha)
    lh = max(p.floor_lambda, (mu + supremacy) / 2.0)
    la = max(p.floor_lambda, (mu - supremacy) / 2.0)
    return lh, la
