"""The D3 seeds and floor rule, checked: `python -m pytest -q test_d3_select.py` from d3/."""
import os
import sys
import zlib

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d3  # noqa: E402
import d3_select as S  # noqa: E402
import d3cells as C  # noqa: E402


# ------------------------------------------------------------------------------- seeds
def test_rep_seq_is_the_spawned_child():
    for cell in ("L0.02_id", "A3", "SLdet_noid"):
        parent = np.random.SeedSequence(zlib.crc32(b"x151-f5-d3"), spawn_key=(zlib.crc32(cell.encode()),))
        kids = parent.spawn(5)
        for r in (0, 4):
            assert np.array_equal(d3.rep_seq(cell, r).generate_state(4), kids[r].generate_state(4))


def test_seed_pools_disjoint_from_earlier_and_between_cells():
    cells = [c["name"] for c in C.CELLS] + ["SLdet_noid"]
    ours = {tuple(d3.rep_seq(c, r).generate_state(4)) for c in cells for r in range(50)}
    assert len(ours) == len(cells) * 50
    for prefix in ("d2:", "", "x151-f5-d3"):     # D2's form, SeedSequence([crc32(prefix + cell), rep])
        old = {tuple(np.random.SeedSequence([zlib.crc32((prefix + c).encode()), r]).generate_state(4))
               for c in cells for r in range(50)}
        assert not ours & old
    smoke = {tuple(d3.rep_seq(c, r, "x151-f5-d3-smoke").generate_state(4)) for c in cells for r in range(50)}
    assert not ours & smoke


def test_rep_seeds_split_data_and_learner():
    g1, s1 = d3.rep_seeds("L0.02_id", 3)
    g2, s2 = d3.rep_seeds("L0.02_id", 3)
    assert g1.random() == g2.random() and s1 == s2 and 0 <= s1 < 2 ** 31 - 1
    assert d3.rep_seeds("L0.02_id", 4)[1] != s1


# ------------------------------------------------------------------------------- bins, Holm
def test_bins():
    k = np.array([-np.inf, 59.9, 60, 89.9, 90, 134.9, 135, 400])
    idx, nb = S.bins(k, 60)
    assert list(idx) == [-1, -1, 0, 0, 1, 1, 2, 4]
    assert nb == 5                                   # edges 60, 90, 135, 202.5, 303.75, 455.6 > 400
    idx, nb = S.bins(np.array([10.0, 50.0]), 60)
    assert nb == 0 and list(idx) == [-1, -1]


def test_holm_rejects_any_iff_min_p_below_alpha_over_m():
    rng = np.random.default_rng(1)
    for _ in range(500):
        m = int(rng.integers(1, 60))
        p = rng.random(m) ** rng.uniform(1, 8)
        assert bool(S.holm(p)) == (p.min() < 0.01 / m)
    assert S.holm([0.001, 0.006, 0.2]) == [0]        # 0.001 < 0.01/3; 0.006 >= 0.01/2: stop
    assert S.holm([0.001, 0.003, 0.2]) == [0, 1]


def test_ratio_boot_seeded_per_bin():
    rng = np.random.default_rng(2)
    psi, se = rng.normal(size=300), np.full(300, 1.0)
    r1, b1 = S.ratio_boot(se, psi, ("c", "ate", 100, 0))
    r2, b2 = S.ratio_boot(se, psi, ("c", "ate", 100, 0))
    _, b3 = S.ratio_boot(se, psi, ("c", "ate", 100, 1))
    assert r1 == r2 and np.array_equal(b1, b2) and not np.array_equal(b1, b3)
    assert b1.size == S.B_BOOT and abs(b1.std() * np.sqrt(300) - 0.71) < 0.15


# ------------------------------------------------------------------------------- rules 1-3
GATED = [("G1", "ate"), ("G1", "ey1"), ("G2", "att")]


def _rows(cell, est, kappa, covered, rng, se_scale=1.0):
    n = len(kappa)
    psi = rng.normal(size=n)
    return pd.DataFrame({"cell": cell, "est": est, "rep": np.arange(n), "kappa": kappa, "truth": 0.0,
                         "psi": psi, "se": se_scale, "lo": np.where(covered, -1.0, 1.0), "hi": 2.0,
                         "err": ""})


def _frame(F_low=60.0, F_high=1000.0, n=12000, cov_rate=0.95, ctl_kappa=800.0, se_scale=1.0, seed=0,
           bad_bin=None):
    """Gated cells with kappa log-uniform on [F_low, F_high] and the controls at ctl_kappa."""
    rng = np.random.default_rng(seed)
    parts = []
    for cell, est in GATED:
        k = np.exp(rng.uniform(np.log(F_low), np.log(F_high), n))
        cov = rng.random(n) < cov_rate
        if bad_bin is not None:                       # (lo, hi, rate): a failing band of kappa
            lo, hi, rate = bad_bin
            band = (k >= lo) & (k < hi)
            cov[band] = rng.random(band.sum()) < rate
        parts.append(_rows(cell, est, k, cov, rng, se_scale))
    for cell in S.CONTROLS:
        for est in C.BY_NAME[cell]["estimands"]:
            k = np.full(2000, ctl_kappa) if np.isscalar(ctl_kappa) else ctl_kappa
            parts.append(_rows(cell, est, k, np.ones(len(k), bool), rng))
    return S.prepare(pd.concat(parts, ignore_index=True))


def test_calibrated_passes():
    e = S.evaluate(_frame(), 100, GATED)
    assert e["outcome"] == "pass", e["holm_rejected"]
    assert e["m"] > 0 and not e["rule3_fail"] and not e["rule3_missing"]
    assert all(v["status"] == "pass" for v in e["rule2"].values())


def test_rule1_catches_a_failing_bin_far_above_F():
    d = _frame(bad_bin=(400, 1000, 0.85))
    e = S.evaluate(d, 100, GATED)
    assert e["outcome"] == "fail" and e["holm_rejected"]
    assert all(t[4] == "coverage" and t[3] >= 3 for t in e["holm_rejected"])
    assert all(v["status"] == "pass" for v in e["rule2"].values())     # the boundary is fine


def test_rule1_se_ratio():
    e = S.evaluate(_frame(se_scale=0.85), 100, GATED)                 # coverage fine, SE too small
    assert e["outcome"] == "fail"
    assert {t[4] for t in e["holm_rejected"]} == {"SE ratio"}


def test_rule2_boundary_fail_and_unresolved():
    # a boundary at 0.925: rule 1 cannot reject at these bin sizes under Holm, rule 2 fails it
    d = _frame(bad_bin=(100, 150, 0.925), n=6000, seed=3)
    e = S.evaluate(d, 100, GATED)
    assert e["rule2"]["contrast"]["status"] == "fail" and e["outcome"] == "fail"
    # ATT group with fewer than 400 boundary replicates: unresolved, not fail
    d = _frame(F_low=60, F_high=1000, n=900, seed=4)
    e = S.evaluate(d, 100, GATED)
    assert e["rule2"]["ATT"]["n"] < 400 and e["rule2"]["ATT"]["status"] == "unresolved"
    assert e["outcome"] == "unresolved"
    e = S.evaluate(d[d.cell != "G2"], 100, GATED)                     # no ATT rows at all
    assert e["rule2"]["ATT"] == {"x": 0, "n": 0, "status": "unresolved"}


def test_rule3_controls():
    k = np.r_[np.full(1975, 800.0), np.full(25, 90.0)]                # 1.25% below 100
    e = S.evaluate(_frame(ctl_kappa=k), 100, GATED)
    assert e["outcome"] == "fail" and len(e["rule3_fail"]) == 2 * len(C.BY_NAME[S.CONTROLS[0]]["estimands"])
    k = np.r_[np.full(1985, 800.0), np.full(15, 90.0)]                # 0.75%: holds
    assert S.evaluate(_frame(ctl_kappa=k), 100, GATED)["outcome"] == "pass"
    d = _frame()
    d = d[~((d.cell == S.CONTROLS[1]) & (d.est == "att"))]
    e = S.evaluate(d, 100, GATED)
    assert e["rule3_missing"] == [(S.CONTROLS[1], "att")] and e["outcome"] == "fail"


def test_errors_and_missing_intervals():
    d = _frame(n=1000)
    raw = d.drop(columns=["ok", "cov", "kap"]).copy()
    raw.loc[raw.index[:5], "err"] = "ValueError: x"
    raw.loc[raw.index[5:10], ["lo", "hi"]] = np.nan
    raw.loc[raw.index[10:12], "kappa"] = np.nan
    p = S.prepare(raw)
    assert not p["ok"].iloc[:5].any() and not p["cov"].iloc[5:10].any()
    assert np.isneginf(p["kap"].iloc[10:12]).all()


def test_select_order():
    def ev(*outs):
        return {F: {"outcome": o} for F, o in zip(S.CANDS, outs)}
    assert S.CANDS == (60, 80, 100, 120, 150, 200, 300)
    assert S.select(ev("fail", "pass", "pass", "pass", "pass", "pass", "pass")) == "80"
    assert S.select(ev("fail", "unresolved", "pass", "pass", "pass", "pass", "pass")) == "review@80"
    assert S.select(ev(*["fail"] * 5, "pass", "unresolved")) == "200"
    assert S.select(ev(*["fail"] * 6, "unresolved")) == "review@300"
    assert S.select(ev(*["fail"] * 7)) == "none"
    assert S.selected_floor("120") == 120 and S.selected_floor("review@80") is None
    assert S.selected_floor("none") is None


# ------------------------------------------------------------------------------- detector lo
def test_rung_lo():
    med = {0.03: 84.0, 0.04: 109.0, 0.05: 135.0, 0.07: 187.0}
    lo, how = S._rung_lo(100, med)                    # target 110; 109 and 135 lie in [100, 120]? 109 only
    assert lo == 0.04 and how.startswith("rung")
    lo, how = S._rung_lo(150, med)                    # target 165; none in [150, 180]: interpolate 0.05-0.07
    assert 0.05 < lo < 0.07 and how.startswith("interpolated")
    assert abs(np.exp(np.interp(lo, [0.05, 0.07], np.log([135, 187]))) - 165) < 0.5
    lo, how = S._rung_lo(60, med)                     # target 66: below every rung
    assert lo < 0.03 and how.startswith("EXTRAPOLATED")
    lo, _ = S._rung_lo(120, {0.03: 84.0, 0.04: 125.0, 0.05: 140.0})   # two inside; nearer 132 wins
    assert lo == 0.04
    with pytest.raises(SystemExit):
        S._rung_lo(120, {0.05: 109.0})
    with pytest.raises(SystemExit):
        S._rung_lo(150, {0.03: 90.0, 0.04: 80.0})


def test_routed_set_counts():
    routed, gated = S.routed_sets()
    c1 = {c["name"] for c in C.C1}
    assert len(c1) == 43 and len(routed) == 59 and len(gated) == 99
    assert not set(routed) & set(gated)
    assert {c for c, _ in routed + gated} == c1
    assert sum(len(C.BY_NAME[c]["estimands"]) for c in c1) == 158
