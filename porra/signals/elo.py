"""SIGNAL: Elo strength -> per-match lambdas -> EV-optimal PORRA scoreline.

Hypothesis (pre-registered, see docs/research_log.md #1):
    Elo ratings (fit on all internationals) identify the favorite and the size of the
    mismatch better than the FIFA ranking, and feeding them through the Poisson optimal
    solver beats the `favorite_1_0` baseline out-of-sample.
"""
from __future__ import annotations
import pandas as pd
from ..ratings import EloParams, ratings_asof, calibrate_lambda, elo_to_lambda
from ..models.poisson import optimal_scoreline
from ..data import WC_START

# jfjelstul -> martj42 team-name aliases (most names already match).
ALIASES = {"United States": "USA"}


class EloModel:
    """Build once; predict scorelines for WC group matches. WC games are neutral-venue
    except for the host nation, but we treat all as neutral for simplicity in v1."""

    def __init__(self, intl: pd.DataFrame, calibrate_before: str = "2014-06-12",
                 params: EloParams = EloParams()):
        self.p = params
        self.beta, self.mu, self.n_calib = calibrate_lambda(intl, calibrate_before, params)
        self.snapshots = {tid: ratings_asof(intl, start, params) for tid, start in WC_START.items()}
        self.missing: set[str] = set()

    def _rating(self, tid: str, team: str) -> float:
        snap = self.snapshots[tid]
        name = ALIASES.get(team, team)
        if name not in snap:
            self.missing.add(team)
        return snap.get(name, self.p.base)

    def lambdas(self, tid, home_team, away_team, neutral=True):
        rh = self._rating(tid, home_team)
        ra = self._rating(tid, away_team)
        return elo_to_lambda(rh, ra, neutral, self.beta, self.mu, self.p)

    def predict(self, tid, home_team, away_team, neutral=True):
        lh, la = self.lambdas(tid, home_team, away_team, neutral=neutral)
        return optimal_scoreline(round(lh, 2), round(la, 2))
