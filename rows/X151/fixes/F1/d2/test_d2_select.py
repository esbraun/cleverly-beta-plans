"""(D-a) and the candidate code, checked: `python -m pytest -q test_d2_select.py` from d2/."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d2_select as S  # noqa: E402
import family as F  # noqa: E402
import rules as RL  # noqa: E402


def _data(R=300, seed=0):
    rng = np.random.default_rng(seed)
    psi = rng.normal(size=R); se = np.abs(rng.normal(1, 0.1, R)); z = rng.normal(size=R)
    sup = rng.random(R) < 0.7
    return psi, se, z, sup, S.boot_counts(R, 7)


def test_nan_outside_mask_leaves_interval_unchanged():
    psi, se, z, sup, M = _data()
    ref_f = S.ratio_interval(M, (psi, se), sup, "fixed")
    ref_r = S.ratio_interval(M, z, sup, "random")
    i = np.flatnonzero(~sup)[0]
    psi2, se2, z2 = psi.copy(), se.copy(), z.copy()
    psi2[i] = np.nan; se2[i] = np.nan; z2[i] = np.nan
    assert S.ratio_interval(M, (psi2, se2), sup, "fixed") == ref_f
    assert S.ratio_interval(M, z2, sup, "random") == ref_r
    assert all(np.isfinite(ref_f)) and all(np.isfinite(ref_r))


def test_fewer_than_two_supported_is_nan():
    psi, se, z, sup, M = _data()
    one = np.zeros(sup.size, bool); one[3] = True
    assert all(np.isnan(S.ratio_interval(M, (psi, se), one, "fixed")))


def _d(n=500, seed=1, jk1=False):
    rng = np.random.default_rng(seed)
    kt = rng.uniform(1, 60, n)
    return {"kt": kt, "k0": kt + rng.uniform(0, 5, n), "kr": rng.uniform(1.5, 70, n), "raw": np.full(n, 61.0),
            "kmass": kt * 2, "karm": kt, "v3": rng.uniform(0.5, 2, n) * 1e-4, "v0": rng.uniform(0.5, 2, n) * 1e-4,
            "I": rng.uniform(1, 1.2, n), "pw": rng.uniform(0, 0.003, n), "fp": rng.uniform(0, 0.003, n),
            "kt_branch": rng.integers(0, 3, n), "floor": np.full(n, 9.0), "lib_se": np.full(n, 0.01),
            "lib_df": np.full(n, 30.0), "lib_var": np.full(n, 1e-4), "jk1": jk1, "kind": "jk1" if jk1 else "point"}


def test_controls_match_d1_readout():
    """Candidates 5 to 7 equal D1's `family.readout` (the same code D1 ran) replicate by replicate."""
    d = _d()
    kvec = np.zeros((d["kt"].size, len(F.KCOLS)))
    kvec[:, F._KIDX["Ktest_css"]] = d["kt"]; kvec[:, F._KIDX["Krho_ik_V3"]] = d["kr"]; kvec[:, F._KIDX["raw"]] = d["raw"]
    var = np.zeros((d["kt"].size, len(F.VARIANCES)))
    var[:, F._VIDX["V3"]] = d["v3"]; var[:, F._VIDX["V0"]] = d["v0"]
    for name, (V, K) in (("rT (rev 4)", ("V3c", "Ktest_css@rT")), ("no gate", ("V3c", "Ktest_css")),
                         ("today", ("V0", "raw"))):
        lab, _, _, hw = RL.candidate(name, d)
        for r in range(d["kt"].size):
            _, l1, h1 = F.readout(var[r], kvec[r], d["I"][r], 9.0, V, K, fp=d["fp"][r])
            assert lab[r] == l1, (name, r)
            assert (np.isnan(hw[r]) and np.isnan(h1)) or abs(hw[r] - h1) <= 1e-12 * abs(h1), (name, r)


def test_lead_label_never_reads_tw():
    d = _d()
    a = RL.candidate("lead", {**d, "pw": np.zeros_like(d["pw"])})
    b = RL.candidate("lead", {**d, "pw": np.ones_like(d["pw"])})
    assert np.array_equal(a[0], b[0])
    w = (a[0] > 0)
    assert np.all(a[3][w] >= b[3][w] - 1e-15)     # the gate only widens


def test_l3_removes_supported_only_on_chi_square_branch():
    d = _d()
    lab = RL.candidate("lead", d)[0]; lab3 = RL.candidate("lead", d, l3=True)[0]
    moved = lab != lab3
    assert np.all(d["kt_branch"][moved] == 1) and np.all(lab3[moved] == RL.PLUGIN)


PIN = "a" * 40


def _meta(commit=PIN, prefix="d2:", dirty=False, clev="7fec4e78" + "0" * 32):
    return (commit, clev, dirty, prefix)


def _refused(*args):
    try:
        S.check_provenance(*args)
    except SystemExit:
        return True
    return False


def test_unset_decisions_refuse_d2_units_even_partial():
    """Design review 1, finding 1: --allow-partial does not bypass the decisions guard on `d2:` units."""
    assert _refused({_meta()}, True, True, PIN)
    assert _refused({_meta(), _meta(commit="b" * 40, prefix="d2smoke:", dirty=True)}, True, True, PIN)
    assert _refused({_meta()}, False, True, PIN)
    assert not _refused({_meta(commit="b" * 40, prefix="d2smoke:", dirty=True)}, True, True, PIN)
    assert not _refused({_meta()}, False, False, PIN)
    assert not _refused({_meta()}, True, False, PIN)


def test_units_must_carry_the_pinned_run():
    """Design review 1, finding 6: the units' plans commit is the pinned RUN."""
    assert _refused({_meta(commit="b" * 40)}, False, False, PIN)
    assert _refused({_meta(commit="b" * 40)}, True, False, PIN)
    assert _refused({_meta(), _meta(commit="b" * 40)}, False, False, PIN)
    assert _refused({_meta(dirty=True)}, False, False, PIN)
    assert _refused({_meta(prefix="d2smoke:")}, False, False, PIN)
    assert len(S.run_pin()) == 40


def test_g1_clauses_both_sides():
    """Design review 1, findings 2 and 3: G1 for a mutation reads both sides of the band and names the clause."""
    assert S.g1_clauses(0.98, 1.03, 0.94, 0.96) == []
    assert S.g1_clauses(1.02, 1.09, 0.94, 0.96) == []                    # conservative
    assert S.g1_clauses(0.97, 1.09, 0.93, 0.96) == []                    # finite-sample red
    assert S.g1_clauses(1.111, 1.381, 0.99, 1.0) == ["SE ratio lower end > 1.07 (too wide)"]
    assert S.g1_clauses(0.89, 0.95, 0.93, 0.96) == ["SE ratio lower end < 0.93 (too narrow)"]
    assert S.g1_clauses(0.97, 1.09, 0.93, 0.945) == [
        "SE ratio upper end > 1.07, not conservative, coverage upper end < 0.95"]
    assert S.g1_clauses(1.42, 1.84, 0.885, 0.955) == ["SE ratio lower end > 1.07 (too wide)",
                                                     "coverage lower end < 0.92"]
    assert S.g1_clauses(0.98, 1.03, 0.90, 0.93) == ["coverage lower end < 0.92", "coverage upper end < 0.935"]
