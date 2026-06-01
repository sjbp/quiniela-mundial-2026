"""The evaluation harness — eval-first, deterministic, the single arbiter of progress.

A `predict_fn(row) -> (ph, pa)` returns a scoreline in the *actual* home/away orientation.
A `prob_fn(row) -> (p_home, p_draw, p_away)` (optional) enables the lower-variance RPS metric.

Why two metrics: with only ~144 matches, mean porra-points differences are noisy (we saw
2.14 vs 2.13). RPS / log-loss on 1X2 are lower-variance signals of a *real* modelling gain;
we optimise those internally and confirm on porra points, the business metric.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from .scoring import points


def porra_points(df: pd.DataFrame, predict_fn) -> np.ndarray:
    out = np.empty(len(df))
    for i, row in enumerate(df.itertuples()):
        ph, pa = predict_fn(row)
        out[i] = points(ph, pa, row.h, row.a)
    return out


def _outcome(h, a):  # ordered: 0=home, 1=draw, 2=away
    return 0 if h > a else (1 if h == a else 2)


def rps(df: pd.DataFrame, prob_fn) -> np.ndarray:
    out = np.empty(len(df))
    for i, row in enumerate(df.itertuples()):
        p = np.asarray(prob_fn(row), float); p = p / p.sum()
        o = np.zeros(3); o[_outcome(row.h, row.a)] = 1.0
        cp, co = np.cumsum(p), np.cumsum(o)
        out[i] = 0.5 * float(((cp - co) ** 2).sum())   # 2-category cumulative RPS
    return out


def evaluate(df: pd.DataFrame, predict_fn, name: str, prob_fn=None) -> dict:
    pts = porra_points(df, predict_fn)
    res = {
        "name": name,
        "n": len(df),
        "mean_pts": float(pts.mean()),
        "sd_pts": float(pts.std()),
        "p_exact": float((pts == 5).mean()),
        "by_tournament": {t: float(porra_points(g, predict_fn).mean())
                          for t, g in df.groupby("tournament_id")},
        "by_gap": {},
    }
    for lo, hi, lbl in [(0, 7, "even"), (8, 25, "moderate"), (26, 999, "mismatch")]:
        g = df[(df.gap >= lo) & (df.gap <= hi)]
        res["by_gap"][lbl] = float(porra_points(g, predict_fn).mean()) if len(g) else None
    if prob_fn is not None:
        res["rps"] = float(rps(df, prob_fn).mean())
    return res


def paired_bootstrap(df: pd.DataFrame, model_fn, baseline_fn,
                     n_boot: int = 10000, seed: int = 0) -> dict:
    """Paired bootstrap over matches of (model - baseline) mean porra points.

    Returns the point estimate, a 95% CI, and P(model > baseline). This is the
    inferential bar: a signal is interesting only if the CI clears 0 out-of-sample.
    """
    a = porra_points(df, model_fn)
    b = porra_points(df, baseline_fn)
    diff = a - b
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diff), size=(n_boot, len(diff)))
    boot = diff[idx].mean(axis=1)
    return {
        "mean_diff": float(diff.mean()),
        "ci95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
        "p_model_better": float((boot > 0).mean()),
        # one-sided p-value (H0: model <= baseline) for the FDR / promotion gate
        "p_value": float((boot <= 0).mean()),
        "sd_diff": float(diff.std()),
    }
