"""SIGNAL (scaffold): market closing odds -> implied (lambda_h, lambda_a).

Hypothesis (pre-registered, see docs/research_log.md #2):
    Bookmaker closing odds are the strongest per-match prior available and define the
    bar to beat. Implied 1X2 probabilities -> goal expectations via a Poisson inversion.

STATUS: NOT IMPLEMENTED. Needs a historical odds source. Candidate sources:
    * football-data.co.uk      (club leagues; useful to calibrate the odds->lambda map)
    * oddsportal / odds API     (World Cup 1X2 + over/under closing lines)
    * The Odds API (the-odds-api.com) for live 2026 lines

Implementation plan:
    1. load_odds() -> per match: 1X2 decimal odds (+ over/under 2.5 if available).
    2. de-vig (proportional or Shin) -> p_home, p_draw, p_away.
    3. invert to (lambda_h, lambda_a): solve the independent-Poisson params whose
       implied 1X2 (and total) match the de-vigged probabilities (+ O/U line).
    4. feed lambdas to models.poisson.optimal_scoreline; backtest vs baseline.
"""
from __future__ import annotations


def load_odds(*args, **kwargs):
    raise NotImplementedError(
        "Odds signal not yet wired. See docstring for the data-source plan "
        "and docs/research_log.md hypothesis #2."
    )
