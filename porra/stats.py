"""Statistical guards for autonomous iteration.

The audit (docs/limitations.md) showed the harness, used naively, will fool itself:
a useless signal clears a raw "95% CI > 0" gate 2.5% of the time, so a long loop is
near-certain to manufacture a false discovery; meanwhile it is underpowered (power
8-18%) to confirm any realistically-small real edge. This module adds the missing
guards: minimum-detectable-effect / power, effective sample size, Benjamini-Hochberg
FDR over an append-only test registry, and a promotion gate that combines them.

numpy/stdlib only (no scipy): normal CDF via erf, inverse-normal via Acklam.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import erf, sqrt, log
from pathlib import Path
import json
import numpy as np

REGISTRY = Path(__file__).resolve().parent.parent / "results" / "registry.jsonl"


def _Phi(x: float) -> float:
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))


def _norm_ppf(p: float) -> float:
    """Inverse standard-normal CDF (Acklam's rational approximation; |err| < 1.2e-9)."""
    if not 0.0 < p < 1.0:
        raise ValueError("p must be in (0,1)")
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = sqrt(-2 * log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > phigh:
        q = sqrt(-2 * log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5
    r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


def min_detectable_effect(sd: float, n: int, alpha: float = 0.05, power: float = 0.8) -> float:
    """Smallest one-sided effect detectable at the given alpha & power (paired mean)."""
    se = sd / sqrt(n)
    return (_norm_ppf(1 - alpha) + _norm_ppf(power)) * se


def power_for_effect(effect: float, sd: float, n: int, alpha: float = 0.05) -> float:
    """Probability a true `effect` (per-match) is detected by a one-sided test."""
    se = sd / sqrt(n)
    return _Phi(effect / se - _norm_ppf(1 - alpha))


def n_effective(model_pred, baseline_pred, df) -> int:
    """Matches where the two predictors actually DIFFER — the real basis of the comparison."""
    k = 0
    for row in df.itertuples():
        if model_pred(row) != baseline_pred(row):
            k += 1
    return k


def bh_fdr(pvalues, q: float = 0.10):
    """Benjamini-Hochberg. Returns a boolean list: True = reject null (discovery) at FDR<=q."""
    p = np.asarray(pvalues, float)
    m = len(p)
    order = np.argsort(p)
    thresh = q * (np.arange(1, m + 1) / m)
    passed = p[order] <= thresh
    reject = np.zeros(m, bool)
    if passed.any():
        kmax = np.where(passed)[0].max()
        reject[order[: kmax + 1]] = True
    return reject.tolist()


@dataclass
class TestRegistry:
    """Append-only, code-maintained record of every candidate ever evaluated.

    This is the authoritative hypothesis counter (NOT the hand-edited markdown line),
    so the multiple-testing correction actually binds under autonomous operation.
    """
    path: Path = REGISTRY

    def record(self, name: str, mean_diff: float, p_value: float, n: int, n_eff: int,
               stamp: str = "") -> None:
        """Upsert by hypothesis name (idempotent): re-running a test updates its entry rather
        than inflating the count, so the BH-FDR denominator = number of DISTINCT hypotheses."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        entries = {e["name"]: e for e in self.all()}
        entries[name] = {"name": name, "mean_diff": mean_diff, "p_value": p_value,
                         "n": n, "n_eff": n_eff, "stamp": stamp}
        with open(self.path, "w") as f:
            for e in entries.values():
                f.write(json.dumps(e) + "\n")

    def all(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text().splitlines() if line.strip()]

    def count(self) -> int:
        return len(self.all())


def promotion_gate(name: str, mean_diff: float, p_value: float, sd: float, n: int, n_eff: int,
                   registry: TestRegistry | None = None, q_fdr: float = 0.10,
                   min_n_eff: int = 20, realistic_effect: float = 0.10, stamp: str = "") -> dict:
    """Decide promote / reject / underpowered, accounting for multiple testing & power.

    A candidate is PROMOTED only if, jointly: it beats the baseline (mean_diff>0), its
    p-value survives Benjamini-Hochberg across ALL tests run so far, and the comparison
    rests on enough differing matches (n_eff>=min_n_eff). Underpowered designs are flagged
    rather than trusted.
    """
    registry = registry or TestRegistry()
    registry.record(name, mean_diff, p_value, n, n_eff, stamp)
    tests = registry.all()
    rejects = bh_fdr([t["p_value"] for t in tests], q_fdr)
    fdr_significant = rejects[[t["name"] for t in tests].index(name)] if tests else False

    mde = min_detectable_effect(sd, max(n_eff, 1))
    power = power_for_effect(realistic_effect, sd, max(n_eff, 1))
    underpowered = power < 0.5
    enough = n_eff >= min_n_eff

    if mean_diff > 0 and fdr_significant and enough:
        verdict = "PROMOTE"
    elif not enough:
        verdict = f"REJECT (n_eff={n_eff} < {min_n_eff}: too few differing matches)"
    elif underpowered and mean_diff > 0:
        verdict = (f"INCONCLUSIVE (underpowered: {power:.0%} power to see a {realistic_effect} edge; "
                   f"need diff > {mde:.2f} to confirm)")
    else:
        verdict = "REJECT (does not survive FDR / no edge)"

    return {"name": name, "verdict": verdict, "mean_diff": mean_diff, "p_value": p_value,
            "fdr_significant": fdr_significant, "n_tests": len(tests), "q_fdr": q_fdr,
            "n_eff": n_eff, "mde_80pct": mde, "power_at_realistic": power}
