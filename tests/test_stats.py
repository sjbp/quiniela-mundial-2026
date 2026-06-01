"""Tests for the statistical guards."""
import sys, pathlib, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from porra.stats import (min_detectable_effect, power_for_effect, bh_fdr,
                         TestRegistry, promotion_gate)


def test_power_monotonic_and_mde_consistent():
    # power rises with effect size and with n
    assert power_for_effect(0.05, 1.6, 144) < power_for_effect(0.20, 1.6, 144)
    assert power_for_effect(0.10, 1.6, 144) < power_for_effect(0.10, 1.6, 1000)
    # at the 80%-power MDE, achieved power should be ~0.8
    mde = min_detectable_effect(1.6, 144, power=0.8)
    assert abs(power_for_effect(mde, 1.6, 144) - 0.8) < 0.01


def test_bh_fdr():
    # a single tiny p-value among nulls is discovered; pure nulls are not
    assert bh_fdr([0.0001, 0.6, 0.7, 0.8, 0.9], q=0.10)[0] is True
    assert not any(bh_fdr([0.4, 0.5, 0.6, 0.7], q=0.10))


def test_promotion_gate_rejects_underpowered_null(tmp_path=None):
    import os
    d = tempfile.mkdtemp()
    reg = TestRegistry(path=pathlib.Path(d) / "reg.jsonl")
    # the real Elo-like result: tiny diff, p~0.43, small n_eff -> must NOT promote
    g = promotion_gate("elo_like", 0.02, 0.43, 1.14, 144, 43, registry=reg)
    assert g["verdict"] != "PROMOTE"
    # a strong, well-powered, significant result with enough differing matches -> promote
    g2 = promotion_gate("strong", 0.6, 0.001, 1.14, 144, 120, registry=reg)
    assert g2["verdict"] == "PROMOTE"


def test_registry_upsert_is_idempotent():
    d = tempfile.mkdtemp()
    reg = TestRegistry(path=pathlib.Path(d) / "reg.jsonl")
    reg.record("a", 0.1, 0.2, 144, 50)
    reg.record("a", 0.1, 0.2, 144, 50)   # same name twice
    reg.record("b", 0.1, 0.2, 144, 50)
    assert reg.count() == 2               # not 3
