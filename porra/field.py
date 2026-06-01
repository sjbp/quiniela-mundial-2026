"""Pool-ranking harness — measures what actually wins the porra: RANK vs the field.

The audit (docs/limitations.md, gap #6) showed backtest.py is blind to the highest-headroom
layer: you don't win the pool by maximising absolute expected points, you win by ranking #1
against a field of friends whose picks are highly CORRELATED (everyone backs the favourite).
A chalk entry co-moves with the field, so its rank is decided by luck; a decorrelated entry has
independent upside variance and spikes above the pack more often — even at LOWER expected points.

This module simulates a tournament many times from a data-generating process (DGP) of per-match
(lambda_h, lambda_a), scores our entry and a synthetic field, and reports P(win), expected rank,
and expected prize under a configurable payoff. Compare strategies by P(win), not by mean points.
"""
from __future__ import annotations
import numpy as np
from .models.poisson import optimal_scoreline


def chalk_pick(lh: float, la: float) -> tuple[int, int]:
    """The EV-optimal scoreline — what a sensible 'chalk' player predicts."""
    return optimal_scoreline(round(lh, 2), round(la, 2))


def make_field(dgp, n_opp: int, dev_rate: float, rng) -> np.ndarray:
    """A field of `n_opp` friends. Each predicts the chalk scoreline, but on a fraction
    `dev_rate` of matches makes a plausible idiosyncratic deviation. Returns (n_opp, n_matches, 2).
    Correlation across the field is emergent: they share the same chalk core + the same results."""
    n = len(dgp)
    preds = np.zeros((n_opp, n, 2), int)
    for m, (lh, la) in enumerate(dgp):
        ch = chalk_pick(lh, la)
        fav_home = lh >= la
        # plausible deviations a casual might make
        alts = [(1, 1), (ch[1], ch[0]),                       # a draw, or back the other side
                ((ch[0] + 1, ch[1]) if fav_home else (ch[0], ch[1] + 1))]  # one more goal for the fav
        for o in range(n_opp):
            if rng.random() < dev_rate:
                preds[o, m] = alts[rng.integers(len(alts))]
            else:
                preds[o, m] = ch
    return preds


def _points_vec(ph, pa, ah, aa):
    """Vectorised PORRA points. ph,pa broadcast against ah,aa arrays."""
    return (2 * (np.sign(ph - pa) == np.sign(ah - aa))
            + (ph == ah) + (pa == aa) + ((ph - pa) == (ah - aa)))


def simulate_pool(our_pred, dgp, field_preds, n_sims=4000, payoff=None, seed=0):
    """Simulate `n_sims` tournaments from the DGP; score our entry + the field each time.

    our_pred:   (n_matches, 2) array of our predicted scorelines.
    field_preds:(n_opp, n_matches, 2).
    payoff:     prize per finishing rank (1-indexed); default winner-take-all (=1.0 for rank 1).
    Returns: p_win (ties split), expected_rank, expected_prize, our_mean_pts.
    """
    rng = np.random.default_rng(seed)
    lam = np.asarray(dgp, float)
    n_matches = lam.shape[0]
    our = np.asarray(our_pred, int)
    ah = rng.poisson(lam[:, 0], size=(n_sims, n_matches))
    aa = rng.poisson(lam[:, 1], size=(n_sims, n_matches))

    our_pts = _points_vec(our[:, 0][None, :], our[:, 1][None, :], ah, aa).sum(axis=1)  # (n_sims,)
    fp = field_preds
    opp_pts = _points_vec(fp[:, :, 0][:, None, :], fp[:, :, 1][:, None, :],
                          ah[None, :, :], aa[None, :, :]).sum(axis=2)                   # (n_opp, n_sims)

    beaten = (opp_pts > our_pts[None, :]).sum(axis=0)      # opponents strictly above us
    tied = (opp_pts == our_pts[None, :]).sum(axis=0)       # opponents tied with us
    at_top = beaten == 0
    p_win = float((at_top / (tied + 1)).mean())            # split credit among those tied at the top
    expected_rank = float((1 + beaten + 0.5 * tied).mean())

    if payoff is None:
        payoff = {1: 1.0}
    rank_int = (1 + beaten).astype(int)                    # integer finishing position
    prize = np.array([payoff.get(int(r), 0.0) for r in rank_int])
    return {"p_win": p_win, "expected_rank": expected_rank,
            "expected_prize": float(prize.mean()), "our_mean_pts": float(our_pts.mean() / n_matches)}


def build_entry(dgp, deviations: int = 0, seed: int = 0) -> np.ndarray:
    """Our entry: chalk everywhere, then decorrelate on the `deviations` MOST EVEN matches
    (smallest |lambda_h - lambda_a|) by backing the other side 1-0. Cheap EV cost, high
    decorrelation — the doc's recommended tactic."""
    lam = np.asarray(dgp, float)
    pred = np.array([chalk_pick(lh, la) for lh, la in lam], int)
    if deviations > 0:
        evenness = np.abs(lam[:, 0] - lam[:, 1])
        for m in np.argsort(evenness)[:deviations]:
            lh, la = lam[m]
            pred[m] = (0, 1) if lh >= la else (1, 0)   # back the slight underdog 1-0
    return pred
