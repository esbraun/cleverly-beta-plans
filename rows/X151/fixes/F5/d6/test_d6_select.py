"""D6, checked: `python -m pytest -q test_d6_select.py` from d6/ (the cleverly checkout at d6.CLEVERLY_COMMIT).

- kappa: the first-order t term the arms carry.
- The runner on real fits (smoke seed): the shipped interval is arm A0's; every arm equals
  `apply_leverage` at the declared term; the arms order A0 <= A1 <= A2 in width where the treatment
  varies within clusters; T keeps A0's interval and labels exactly the twin label; on an unclustered
  fit and on ct_equal100 (treatment constant in each cluster) every arm is A0.
- The mutation control: with the library's clustered term removed, the runner records violations
  and A2 collapses onto A0.
- The selection on synthetic units: the first passing arm is selected; A2 with its columns replaced by
  A0's fails; the per-law twin rejects a bad law that the pooled statistic dilutes; T's label cost on a
  control fails rule 4; no arm passing is rule 6'; A0 passing reads "did not replicate"; a defect
  (a violation, an arm differing on ct_equal100, a label off the twin label) stops the selection.
"""
import os
import sys

import numpy as np
import pandas as pd
import pytest
from scipy.stats import norm
from scipy.stats import t as student_t

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import d6  # noqa: E402
import d6_select as S  # noqa: E402
import d6cells as C  # noqa: E402

Z = float(norm.ppf(0.975))


# ------------------------------------------------------------------------------- kappa
def test_kappa_is_the_first_order_t_term():
    for nu in (500.0, 2000.0, 8000.0):
        t = float(student_t.ppf(0.975, nu))
        assert (t * t / (Z * Z) - 1.0) * nu == pytest.approx(C.KAPPA, rel=20.0 / nu)
    assert C.KAPPA == pytest.approx(2.4207, abs=1e-4)
    assert [a[0] for a in C.ARMS] == ["A0", "A1", "A2", "T"]


def test_cells_and_cost():
    assert len(C.CELLS) == 26 and sum(c["R"] for c in C.CELLS) == 188000
    assert all(C.BY_NAME[s]["gated"] and not C.BY_NAME[t]["gated"] for s, t in zip(C.STRATUM, C.TWINS))
    assert len(C.TWIN_FAMILY) == 34


# ------------------------------------------------------------------------------- real fits
@pytest.fixture(scope="module")
def truths():
    return d6.load_truths()


def _rows(name, reps, truths):
    out = []
    for rep in reps:
        out += d6.one_rep(C.BY_NAME[name], rep, truths[name], d6.SMOKE_SEED)
    return pd.DataFrame(out)


def _w(r, k):
    return r[f"hi_{k}"] - r[f"lo_{k}"]


def test_runner_arms_on_a_clustered_fit(truths):
    d = _rows("L0.02_id", range(3), truths)
    assert (d.viol == "").all() and (d.par_ship == 0.0).all() and (d.par_lit <= d6.PARITY_TOL).all()
    assert (d.varies == 1).all()
    assert (_w(d, "A1") > _w(d, "A0")).all() and (_w(d, "A2") > _w(d, "A1")).all()
    assert (d.lo_T == d.lo_A0).all() and (d.hi_T == d.hi_A0).all()
    tl = (d.c_fac < C.F) & (d.c_lab >= C.F)
    assert tl.any() and (~tl).any()                       # the witness: both sides of the label occur
    assert ((d.lab_T == 1) & (d.lab_A0 == 0)).eq(tl).all()
    np.testing.assert_allclose(d.allow_A2, C.B + C.KAPPA, rtol=0, atol=1e-12)
    a1 = C.KAPPA * np.maximum(1 - d.c_fac / d.r_fac, 0)
    np.testing.assert_allclose(d.allow_A1, a1, rtol=0, atol=1e-12)
    assert (a1 > 0).all()                                 # a nonzero transfer term on this law


@pytest.mark.parametrize("name", ["L0.02_noid", "ct_equal100"])
def test_runner_arms_vanish_where_the_term_must(name, truths):
    d = _rows(name, range(2), truths)
    assert (d.viol == "").all() and (d.varies == 0).all()
    for k in C.ARM_NAMES[1:]:
        assert (d[f"lo_{k}"] == d.lo_A0).all() and (d[f"hi_{k}"] == d.hi_A0).all()
        assert (d[f"lab_{k}"] == d.lab_A0).all()


def test_mutation_dropping_the_term_is_caught(truths, monkeypatch):
    _, al = d6._modules()
    monkeypatch.setattr(al, "cluster_arm_allowance", lambda *a, **k: 0.0)
    d = _rows("L0.02_id", range(1), truths)
    assert (d.viol != "").all()
    assert d.viol.str.contains("apply_leverage at the declared term").all()
    assert (d.lo_A2 == d.lo_A0).all() and (d.hi_A2 == d.hi_A0).all()


# ------------------------------------------------------------------------------- synthetic units
def _block(cell, est, n, h, rng, c_lab=25.0, c_fac=15.0, const=0.0, clustered=True, hs=None, lab_t=None):
    """n fits with psi at fixed normal quantiles (sd 1) and A0 half-width h (identity, infinite df).

    hs: {arm: half-width} overrides; lab_t: T's new label (default: the twin label)."""
    psi = norm.ppf((np.arange(n) + 0.5) / n)
    psi = rng.permutation(psi)
    tl = clustered and c_lab >= C.F and c_fac < C.F and const == 0
    hs = {"A0": h, "A1": h, "A2": h, "T": h, **(hs or {})}
    df = pd.DataFrame({"cell": cell, "rep": np.arange(n), "est": est, "truth": 0.0, "psi": psi, "err": "",
                       "clustered": int(clustered), "c_lab": c_lab, "c_fac": c_fac, "r_fac": c_lab,
                       "varies": int(const == 0 and clustered), "const_cl": const if clustered else np.nan,
                       "viol": ""})
    for k in C.ARM_NAMES:
        df[f"lo_{k}"] = psi - hs[k]
        df[f"hi_{k}"] = psi + hs[k]
        df[f"df_{k}"] = np.inf
        df[f"lab_{k}"] = 0
    df["lab_T"] = int(tl if lab_t is None else lab_t)
    return df


H90, H92, H95, H955 = float(norm.ppf(0.95)), float(norm.ppf(0.96)), Z, float(norm.ppf(0.9775))


def frame(a0=H90, a1=H92, a2=H955, laws=("L0.02",), n=3000, iid_att_low=0, bad_law=None):
    rng = np.random.default_rng(7)
    parts = []
    for law in laws:
        for est in C.BY_NAME[f"{law}_id"]["estimands"]:
            h0 = a0 if law != bad_law else H90
            hs = {"A1": a1, "A2": a2} if law != bad_law else {"A1": H90, "A2": H90}
            parts.append(_block(f"{law}_id", est, n, h0, rng, hs=hs))
            parts.append(_block(f"{law}_noid", est, n, H95, rng, c_fac=25.0, clustered=False))
    for cell, const in (("iid_equal100", 0.0), ("ct_equal100", 1.0)):
        for est in C.BY_NAME[cell]["estimands"]:
            parts.append(_block(cell, est, 1000, H95, rng, c_lab=100.0, c_fac=60.0, const=const))
            if cell == "iid_equal100" and est == "att" and iid_att_low:
                b = _block(cell, est, iid_att_low, H95, rng, c_lab=100.0, c_fac=15.0)
                b["rep"] += 1000
                parts.append(b)
    return S.prepare(pd.concat(parts, ignore_index=True))


def test_selection_picks_the_first_passing_arm():
    d = frame()
    S.checks(d)
    out = S.judge(d, B=200)
    assert not out["A0"]["pass"] and not out["A1"]["pass"] and out["A2"]["pass"]
    assert out["selected"] == "A2" and "TRANSFER = False" in out["verdict"]
    assert out["T"]["pass"]                                # T would pass too: order decides


def test_mutation_a2_with_a0_columns_fails():
    d = frame(a2=H90)
    out = S.judge(d, B=200)
    assert not out["A2"]["pass"] and out["selected"] == "T"


def test_t_label_cost_on_a_control_fails_rule_4():
    d = frame(a2=H90, iid_att_low=30)                      # 30 of 1030 newly labelled: 0.971 kept
    S.checks(d)
    out = S.judge(d, B=200)
    assert out["T"]["control"]["fail"] == [("iid_equal100", "att")]
    assert out["selected"] is None and out["verdict"].startswith("rule 6'")


def test_a0_passing_reads_did_not_replicate():
    d = frame(a0=H955, a1=H955, a2=H955)
    out = S.judge(d, B=200)
    assert out["selected"] == "A0" and "did not replicate" in out["verdict"]


LADDER = ("L0.01", "L0.02", "L0.03", "L0.04", "L0.05", "L0.07", "L0.1", "L0.12")


def test_per_law_twin_rejects_what_the_pool_dilutes():
    d = frame(laws=LADDER, n=2000, a0=H955, a1=H955, a2=H955,
              bad_law="L0.07")
    tw = S.twin_law_test(d, "A2")
    assert {(r["law"], r["est"]) for r in tw["rejected"]} == {("L0.07", e) for e in ("ate", "ey1", "ey0")}
    assert tw["pooled"]["ub"] > 0                          # D5's pooled statistic would not trigger
    # the mutation: the bad law's stratum read under the twin's own coverage passes
    good = frame(laws=LADDER, n=2000, a0=H955, a1=H955, a2=H955)
    assert not S.twin_law_test(good, "A2")["fail"]


def test_defects_stop_the_selection():
    d = frame()
    bad = d.copy(); bad.loc[0, "viol"] = "ate: x"
    with pytest.raises(SystemExit, match="parity violation"):
        S.checks(bad)
    bad = d.copy(); i = bad.index[bad.cell == "ct_equal100"][0]; bad.loc[i, "hi_A2"] += 0.1
    with pytest.raises(SystemExit, match="differs from A0"):
        S.checks(bad)
    bad = d.copy(); i = bad.index[bad.cell == "L0.02_id"][0]; bad.loc[i, "drop_T"] = False
    with pytest.raises(SystemExit, match="twin label"):
        S.checks(bad)
