"""The D5 selection, checked: `python -m pytest -q test_d5_select.py` from d5/.

Test 17 (plan 6b.8): the twin-test statistic on D3's 174 matched keys, with its deliberate-mutation
controls. The test 16 analog: the twin response's discriminator (`d5laws.const_within_clusters`
through `d5_select.twin_label`) on three hand-built clustered fits, with its mutation controls.
The D5 ATT label count (declaration.md "What changed from D4"): a witness whose control block alone
reads below F but whose pooled count reads at or above it, with the control-only mutation that
must fail it, and the converse dominant-row fixture that must still fire.
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import d5_select as S  # noqa: E402
import d5cells as C  # noqa: E402
import d5laws as L  # noqa: E402


# ------------------------------------------------------------------------------- test 17
@pytest.fixture(scope="module")
def keys():
    with open(os.path.join(HERE, "twin_fixture.json")) as fh:
        fx = json.load(fh)
    k = fx["keys"]
    ns = np.array([x["ns"] for x in k], float)
    nt = np.array([x["nt"] for x in k], float)
    pt = np.array([x["xt"] for x in k], float) / nt
    assert len(k) == 174 and ns.sum() == 3876 and fx["F"] == 15 and fx["b"] == 0
    return ns, nt, pt


def cases(stat, ns, nt, pt):
    """The four fixed tables of test 17, counts at the rounded expected values: {case: (ub, triggers)}."""
    r = np.round
    out = {"below 0.02": stat(r(ns * (pt - 0.02)), ns, r(nt * pt), nt),
           "swapped": stat(r(ns * pt), ns, r(nt * (pt - 0.02)), nt),
           "equal": stat(r(ns * pt), ns, r(nt * pt), nt),
           "below 0.005": stat(r(ns * (pt - 0.005)), ns, r(nt * pt), nt)}
    return {k: (v[2], bool(v[2] < 0)) for k, v in out.items()}


EXPECTED = {"below 0.02": (-0.00698, True), "swapped": (0.03594, False), "equal": (0.01528, False),
            "below 0.005": (0.00971, False)}


def passes(stat, keys):
    got = cases(stat, *keys)
    return all(got[k][1] == EXPECTED[k][1] and abs(got[k][0] - EXPECTED[k][0]) < 5e-4 for k in EXPECTED)


def test_twin_stat_cases(keys):
    got = cases(S.twin_stat, *keys)
    for k, (ub, trig) in EXPECTED.items():
        assert got[k][1] is trig, (k, got[k])
        assert got[k][0] == pytest.approx(ub, abs=5e-5), (k, got[k])


def _sign_flipped(xs, ns, xt, nt):
    d, se, _ = S.twin_stat(xs, ns, xt, nt)
    return -d, se, -d + S.Z99 * se


def _pooled_twins(xs, ns, xt, nt):
    _, se, _ = S.twin_stat(xs, ns, xt, nt)
    w = ns / ns.sum()
    d = float((w * xs / ns).sum() - xt.sum() / nt.sum())
    return d, se, d + S.Z99 * se


def _point(xs, ns, xt, nt):
    d, se, _ = S.twin_stat(xs, ns, xt, nt)
    return d, se, d


@pytest.mark.parametrize("mutant", [_sign_flipped, _pooled_twins, _point])
def test_twin_stat_mutations_fail(keys, mutant):
    assert passes(S.twin_stat, keys)
    assert not passes(mutant, keys)


def test_twin_mutation_witnesses(keys):
    ns, nt, pt = keys
    r = np.round
    assert cases(_sign_flipped, *keys)["below 0.02"][1] is False          # stops triggering
    d, _, ub = _pooled_twins(r(ns * pt), ns, r(nt * pt), nt)
    assert d == pytest.approx(-0.01384, abs=5e-5) and ub < 0               # the equal case triggers
    assert cases(_point, *keys)["below 0.005"][1] is True                  # the point difference triggers


def test_twin_keys_match_drop_and_bins():
    F = 15
    s = pd.DataFrame({"cell": ["L0.02_id"] * 3 + ["mix6_id"], "est": ["ey1"] * 3 + ["att"],
                      "c_lab": [15.0, 16.5, 80.0, 15.2], "cov": [True, False, True, True]})
    t = pd.DataFrame({"cell": ["L0.02_noid"] * 3, "est": ["ey1"] * 3, "c_lab": [15.9, 16.0, 61.0],
                      "cov": [True, True, False]})
    xs, ns, xt, nt, info = S.twin_keys(s, t, F)
    # bins: 15 -> [15, 16), 16.5 -> [16, 17), 80 and 61 -> [60, inf); mix6 att has no twin: dropped
    assert info == {"keys": 3, "matched": 3, "stratum": 4}
    assert list(ns) == [1, 1, 1] and list(nt) == [1, 1, 1]
    assert list(xs) == [1, 0, 1] and list(xt) == [1, 1, 0]
    assert S.twin_law("ATT30_0.7_id") == S.twin_law("ATT30_0.7_noid") == "ATT30_0.7"
    assert S.twin_law("mix6_id") == "mix6"


def test_twin_stratum_and_twins_declared():
    assert len(C.TWIN_STRATUM) == 12
    assert all(c.endswith("_id") for c in C.TWIN_STRATUM)
    twins = {S.twin_law(c["name"]) for c in C.D3CELLS if c["cross_fit"] and c["name"].endswith("_noid")}
    assert {S.twin_law(c) for c in C.TWIN_STRATUM} <= twins


# ------------------------------------------------------------------------------- test 16 analog
F16 = 15


def _fits():
    """Three clustered fits with c_lab >= F > c_fac: (A, cl, expected label)."""
    varying = (np.array([0, 1, 1, 1, 0, 0]), np.array([0, 0, 1, 1, 2, 2]), True)
    ct_singleton = (np.array([1, 1, 0, 0, 1]), np.array([0, 0, 1, 1, 2]), False)
    # nonzero witness: one two-row cluster with both values; every other cluster constant, three or more rows
    A = np.r_[np.repeat([0, 1, 0, 1, 0], 4), [0, 1]]
    cl = np.r_[np.repeat(np.arange(5), 4), [5, 5]]
    witness = (A, cl, True)
    return [varying, ct_singleton, witness]


def _label(discr, A, cl, floor="c_fac"):
    c_lab, c_fac = 20.0, 12.0
    const = float(discr(A, cl))
    if floor == "c_lab":
        return bool((c_lab >= F16) & (c_lab < F16) & (const == 0))
    return bool(S.twin_label(True, c_lab, c_fac, const, F16))


def _labels_ok(discr, floor="c_fac"):
    return all(_label(discr, A, cl, floor) == want for A, cl, want in _fits())


def test_constancy_flag_and_label():
    assert [L.const_within_clusters(A, cl) for A, cl, _ in _fits()] == [False, True, False]
    assert _labels_ok(L.const_within_clusters)
    # only clustered, supported fits under c_fac < F are labelled
    assert not S.twin_label(False, 20.0, 12.0, 0.0, F16)
    assert not S.twin_label(True, 14.0, 12.0, 0.0, F16)
    assert not S.twin_label(True, 20.0, 15.0, 0.0, F16)


def _majority(A, cl):
    A = np.asarray(A, float)
    ok = [np.ptp(A[cl == g]) == 0 for g in np.unique(cl)]
    return bool(np.mean(ok) > 0.5)


def _three_or_more(A, cl):
    A = np.asarray(A, float)
    return all(np.ptp(A[cl == g]) == 0 for g in np.unique(cl) if (cl == g).sum() >= 3)


def _singleton_varying(A, cl):
    A = np.asarray(A, float)
    with np.errstate(invalid="ignore", divide="ignore"):
        v = [np.var(A[cl == g], ddof=1) if (cl == g).sum() > 1 else np.nan for g in np.unique(cl)]
    return all(x == 0 for x in v)                  # NaN on a singleton reads as varying


def _dropped(A, cl):
    return False                                   # every fit under c_fac < F labelled


@pytest.mark.parametrize("mutant", [_majority, _three_or_more, _singleton_varying, _dropped])
def test_constancy_mutations_fail(mutant):
    assert not _labels_ok(mutant)


def test_floor_on_c_lab_mutation_fails():
    assert not _labels_ok(L.const_within_clusters, floor="c_lab")


# ------------------------------------------------------------------------------- statistics
def test_holm_le_convention():
    rng = np.random.default_rng(1)
    for _ in range(300):
        m = int(rng.integers(1, 60))
        p = rng.random(m) ** rng.uniform(1, 8)
        assert bool(S.holm(p)) == (p.min() <= 0.01 / m)
    assert S.holm([0.001, 0.006, 0.2]) == [0]
    assert S.holm([0.001, 0.005, 0.2]) == [0, 1]        # 0.005 <= 0.01 / 2
    assert S.holm([0.04, 0.2], 0.05) == []              # 0.04 > 0.05 / 2


def test_ratio_boot_seeded_per_band_shared_over_b():
    rng = np.random.default_rng(2)
    psi = rng.normal(size=300)
    q = np.stack([np.full(300, 1.0), np.full(300, 1.1)])
    r1, s1 = S.ratio_boot(q, psi, ("r1", "c", "ate", 15, "[F,2F)"))
    r2, s2 = S.ratio_boot(q, psi, ("r1", "c", "ate", 15, "[F,2F)"))
    _, s3 = S.ratio_boot(q, psi, ("r1", "c", "ate", 15, "[2F,4F)"))
    assert np.array_equal(r1, r2) and np.array_equal(s1, s2) and not np.array_equal(s1, s3)
    assert r1[1] / r1[0] == pytest.approx(1.1) and s1[1] / s1[0] == pytest.approx(1.1)


def test_tq():
    assert S.tq(np.array([np.inf, np.nan]))[0] == pytest.approx(1.959964, abs=1e-6)
    assert S.tq(np.array([np.nan]))[0] == pytest.approx(1.959964, abs=1e-6)
    assert S.tq(np.array([10.0]))[0] == pytest.approx(2.228139, abs=1e-6)


# ------------------------------------------------------------------------------- rules 1', 2'
def _frame(cell, est, c_lab, cov, rng, *, clustered=False, c_fac=None, se=1.0):
    n = len(c_lab)
    psi = rng.normal(scale=se, size=n)
    half = 1.96 * se
    lo = np.where(cov, -half, half / 2 + 1)            # covered: truth 0 inside; not: interval above 0
    hi = np.where(cov, half, half / 2 + 1 + 2 * half)
    lo, hi = lo + 0 * psi, hi + 0 * psi
    d = {"cell": cell, "rep": np.arange(n), "est": est, "truth": 0.0, "psi": psi, "lo": lo, "hi": hi, "err": "",
         "clustered": int(clustered), "c_lab": np.asarray(c_lab, float),
         "c_fac": np.asarray(c_lab if c_fac is None else c_fac, float), "t_c_fac": 50.0,
         "t_c_lab": 50.0, "const_cl": 0.0 if clustered else np.nan, "df_c": np.inf}
    for b in C.BS:
        d[f"lo_b{b}"], d[f"hi_b{b}"] = lo, hi
    return pd.DataFrame(d)


def _readings(frames):
    d = S.prepare(pd.concat(frames, ignore_index=True))
    return d, S.Readings(d)


def test_rule2_merge_down_and_unresolved():
    rng = np.random.default_rng(3)
    F = 15
    # arm mean: 300 in [4F, inf), 300 in [2F, 4F), 500 in [F, 2F): top carries into the middle (600), bottom 500
    c = np.r_[np.full(300, 100.0), np.full(300, 40.0), np.full(500, 20.0)]
    f1 = _frame("L0.02_noid", "ey1", c, np.ones(c.size, bool), rng)
    # contrast: 100 + 100 + 150 = 350 < 400: unresolved
    c2 = np.r_[np.full(100, 100.0), np.full(100, 40.0), np.full(150, 20.0)]
    f2 = _frame("L0.02_noid", "ate", c2, np.ones(c2.size, bool), rng)
    # ATT: 450 at the top, 100 in the middle, 100 at the bottom: the leftover 200 joins the top band
    c3 = np.r_[np.full(450, 100.0), np.full(100, 40.0), np.full(100, 20.0)]
    f3 = _frame("L0.02_noid", "att", c3, np.ones(c3.size, bool), rng)
    d, R = _readings([f1, f2, f3])
    sets = {"contrast": [("L0.02_noid", "ate")], "arm mean": [("L0.02_noid", "ey1")], "ATT": [("L0.02_noid", "att")],
            "in-sample": []}
    e = S.evaluate(R, sets, S.XF_GROUPS, 0, F)
    am = e["rule2"]["arm mean"]["bands"]
    assert [(x["bands"], x["n"]) for x in am] == [(["[2F,4F)", "[4F,inf)"], 600), (["[F,2F)"], 500)]
    assert e["rule2"]["contrast"]["status"] == "unresolved"
    att = e["rule2"]["ATT"]["bands"]
    assert [(x["bands"], x["n"]) for x in att] == [(["[4F,inf)", "[F,2F)", "[2F,4F)"], 650)]
    assert e["outcome"] == "unresolved"


def test_rule1_bands_and_rule4_filing():
    rng = np.random.default_rng(4)
    F = 15
    n = 600
    c = np.full(n, 16.0)                               # all in [F, 2F) and the near-floor band
    cov = rng.random(n) < 0.86                         # clearly short
    d, R = _readings([_frame("L0.01_id", "ey1", c, cov, rng, clustered=True, c_fac=np.full(n, 10.0))])
    sets = {"contrast": [], "arm mean": [("L0.01_id", "ey1")], "ATT": [], "in-sample": []}
    e = S.evaluate(R, sets, S.XF_GROUPS, 0, F)
    names = sorted(r["band"] for r in e["bands"])
    assert names == sorted(["[F,2F)", "[F,4F/3)", "c_fac<F"])
    assert e["m"] == 6 and e["outcome"] == "fail"
    cells, filed = S.rule4(R, e, sets, S.XF_GROUPS, 0, F)
    assert [c["cell"] for c in cells] == ["L0.01_id"] and len(filed) == 3
    # the twin label removes every fit (clustered, c_fac < F, treatment varying): nothing left to read
    drops = S.twin_drops(R, F)
    e2 = S.evaluate(R, sets, S.XF_GROUPS, 0, F, drops)
    assert e2["bands"] == [] and e2["rule2"]["arm mean"]["status"] == "unresolved"


def test_select_order():
    G = {(b, F): {"outcome": "fail"} for b in C.BS for F in C.FS}
    assert S.select(G) is None
    G[(2, 10)] = {"outcome": "pass"}; G[(1, 25)] = {"outcome": "unresolved"}
    assert S.select(G) == (1, 25)                      # smallest b first, the first candidate not failing
    G[(1, 25)] = {"outcome": "fail"}
    assert S.select(G) == (2, 10)


def test_calibration_choice():
    med = {0.015: 18.0, 0.02: 24.0, 0.03: 39.2, 0.04: 50.4, 0.05: 63.7, 0.07: 93.2}
    assert S.calibration_choice(15, med) == (0.02, 22.5)
    assert S.calibration_choice(10, med) == (0.015, 15.0)
    assert S.calibration_choice(25, med)[0] == 0.03


# ------------------------------------------------------------------------------- rule 3' (a)
def _controls(F, share):
    """The three rule 3' (a) controls; share[(cell, est)] of each cell's 1000 fits read c_lab >= F."""
    rng = np.random.default_rng(5)
    frames = []
    for cell in C.CONTROLS_3A:
        for est in C.BY_NAME[cell]["estimands"]:
            n = 1000
            k = int(round(share.get((cell, est), 1.0) * n))
            c = np.r_[np.full(k, 100.0), np.full(n - k, F - 1.0)]
            frames.append(_frame(cell, est, c, np.ones(n, bool), rng, clustered=C.BY_NAME[cell]["id"]))
    return _readings(frames)[1]


def test_rule3a_law_average():
    F = 15
    # the iid law short on the ATT (0.986 on both of its cells), ct_equal100 full: law average 0.993
    R = _controls(F, {("iid_equal100", "att"): 0.986, ("iid_equal100_noid", "att"): 0.986})
    r3 = S.rule3(R, 0, F)
    assert r3["share"]["att"] == pytest.approx((0.986 + 1.0) / 2)
    assert r3["fail_a"] == [] and not r3["fail"]
    assert r3["cell_share"][("iid_equal100", "att")] == pytest.approx(0.986)
    # mutation: the per-cell reading (rule 3' (a) as first written) fails this run
    assert [k for k, v in r3["cell_share"].items() if v < S.CONTROL_SHARE] == [("iid_equal100", "att"),
                                                                               ("iid_equal100_noid", "att")]
    # ct_equal100 at 0.975, the iid law full: law average 0.9875 fails; pooling the three cells
    # equally (0.9917) would pass, so the two laws carry equal weight
    R = _controls(F, {("ct_equal100", "ey0"): 0.975})
    r3 = S.rule3(R, 0, F)
    assert r3["share"]["ey0"] == pytest.approx(0.9875) and r3["fail_a"] == ["ey0"] and r3["fail"]
    assert (2 * 1.0 + 0.975) / 3 >= S.CONTROL_SHARE


# ------------------------------------------------------------------------------- the ATT label count
def _att_fit(n_t, odds, w_t=None, w_c=None, cl=None):
    """A binary fit with n_t treated rows and one control row per entry of `odds` (g / (1 - g)), as
    all_counts reads it: arms (0, 1), the same bounded, ATT-bounded and raw propensity."""
    odds = np.asarray(odds, float)
    g = np.r_[np.full(n_t, 0.5), odds / (1 + odds)]
    A = np.r_[np.ones(n_t), np.zeros(odds.size)]
    w = np.r_[np.ones(n_t) if w_t is None else w_t, np.ones(odds.size) if w_c is None else w_c]
    P = np.c_[1 - g, g]
    return A, w, L.all_counts(A, w, P, P, P, (0.0, 1.0), cl, 1e-9, 1e-9)


def _control_only(est, counts, arms, clustered, prefix=""):
    """The mutation: D4's ATT label, the control block's row count."""
    c = L.est_count(est, counts, arms, "vs", prefix)
    return c, (L.est_count(est, counts, arms, "vscl", prefix) if clustered else c)


WITNESS = (100, [4.0] * 5 + [0.2] * 95)      # vs_att 5.5, pooled 24.5
DOMINANT = (3, [9.0] + [0.05] * 97)          # vs_att 1.0, pooled 1.1


def test_att_label_pooled_witness():
    F = 20
    _, _, cnt = _att_fit(*WITNESS)
    S_c, Q_c = 5 * 16 + 95 * 0.04, 5 * 256 + 95 * 0.2 ** 4
    assert cnt["vs_att"] == pytest.approx(S_c ** 2 / Q_c) and cnt["vs_att"] < F
    assert cnt["vs_attpool"] == pytest.approx((100 + S_c) ** 2 / (100 + Q_c)) and cnt["vs_attpool"] >= F
    c_lab, c_fac = L.label_factor("att", cnt, (0.0, 1.0), False)
    assert c_lab >= F                                      # supported: the label is withheld
    assert c_fac == cnt["vs_att"]                          # the factor stays on the control block
    # mutation: reverting the label to the control-only count S_c^2 / Q_c labels this fit
    assert _control_only("att", cnt, (0.0, 1.0), False)[0] < F


def test_att_label_dominant_row_still_fires():
    F = 10
    _, _, cnt = _att_fit(*DOMINANT)
    assert cnt["vs_att"] < cnt["vs_attpool"] < 2
    assert L.label_factor("att", cnt, (0.0, 1.0), False)[0] < F


def test_att_pooled_weighted_clustered_and_other_estimands():
    rng = np.random.default_rng(3)
    odds = rng.uniform(0.1, 3.0, 40)
    w_t, w_c = rng.uniform(0.5, 2.0, 30), rng.uniform(0.5, 2.0, 40)
    cl = np.arange(70) // 7
    A, w, cnt = _att_fit(30, odds, w_t, w_c, cl)
    h_c = w_c * odds
    S_c, Q_c = (h_c ** 2).sum(), (h_c ** 4).sum()
    assert cnt["vs_att"] == pytest.approx(S_c ** 2 / Q_c)
    assert cnt["vs_attpool"] == pytest.approx(((w_t ** 2).sum() + S_c) ** 2 / ((w_t ** 4).sum() + Q_c))
    h = np.r_[w_t, h_c]
    g2 = np.bincount(cl, weights=h ** 2)
    assert cnt["vscl_attpool"] == pytest.approx((h ** 2).sum() ** 2 / (g2 ** 2).sum())
    c_lab, c_fac = L.label_factor("att", cnt, (0.0, 1.0), True)
    assert c_lab == cnt["vs_attpool"] and c_fac == cnt["vscl_att"]    # label on rows, factor on clusters
    for est in ("ate", "ey1", "ey0"):                                  # unchanged from D4
        assert L.label_factor(est, cnt, (0.0, 1.0), True) == _control_only(est, cnt, (0.0, 1.0), True)
    assert "t_vs_attpool" in L.true_counts(A, w, np.c_[1 - 0.4 * np.ones(70), 0.4 * np.ones(70)],
                                           (0.0, 1.0), cl, (0.01, 0.99), (0.01, 0.99))


def test_one_rep_att_label_and_cap_on_pooled_count():
    import d5
    cell = C.BY_NAME["iid_equal100"]
    truths = {e: 0.0 for e in cell["estimands"]}
    row = next(r for r in d5.one_rep(cell, 0, truths, "x151-f5-d5-test") if r["est"] == "att")
    assert row["clustered"] == 1 and row["c_lab"] == row["vs_attpool"] and row["c_fac"] == row["vscl_att"]
    assert row["cap"] == pytest.approx(max(row["c_lab"] - 1.0, d5.DF_MIN))


# ------------------------------------------------------------------------------- reading R1
@pytest.fixture(scope="module")
def unclustered_fit():
    import d3
    import d5
    cell = C.BY_NAME["L0.02_noid"]
    rng, rs = d5.rep_seeds(cell["name"], 0, "x151-f5-d5-test")
    d, cov, _, _ = L.draw(cell, rng)
    return d5, d3.fit(cell, d, cov, rs)


@pytest.mark.parametrize("est, scale", [("ate", "mover"), ("ey1", "range_logit")])
def test_emulate_keeps_shape_and_caps_df(unclustered_fit, est, scale):
    import dataclasses

    from cleverly.inference.influence import interval_reference
    d5, r = unclustered_fit
    e = r[est]
    assert e.n_clusters == e.n and e.interval_scale == scale
    big, _ = d5.emulate(e, 1.0, 1e6)
    small, _ = d5.emulate(e, 1.0, 9.0)
    assert big.interval_scale == small.interval_scale == scale
    assert (big.lower, big.upper) == pytest.approx(tuple(map(float, e.ci)), rel=1e-4)   # z limit: shipped
    assert small.lower < big.lower - 1e-4 and small.upper > big.upper + 1e-4             # the cap widens
    if scale == "mover":
        # mutation: the library's MOVER over the t-referenced components ignores their df (normal
        # component limits at a8e33bfe), so it would store the shipped z interval at cap 9
        comps = tuple(d5._with_df(dataclasses.replace(c, curve_t_reference=True), 9.0) for c in e.components)
        z = interval_reference(dataclasses.replace(e, components=comps))
        assert (z.lower, z.upper) == pytest.approx(tuple(map(float, e.ci)), rel=1e-4)


# ------------------------------------------------------------------------------- routing (review F-1)
def _factor_only(name, p1_fac, p1_lab):
    """Mutation: D5's first routing, on the factor count alone."""
    return bool(p1_fac >= C.ROUTE_MIN) and name not in C.CONTROLS_CL and not C.BY_NAME[name]["report_only"]


def test_routing_reads_label_and_factor():
    # witness: the smoke's S0.01_2 ATT, p1 t_c_fac 1101 and p1 pooled t_c_lab 50.2, is gated
    assert not C.routed("S0.01_2", 1101.0, 50.2)
    assert _factor_only("S0.01_2", 1101.0, 50.2)            # the mutation routes it
    assert C.routed("S0.01_2", 1101.0, 450.0)
    assert not C.routed("S0.01_2", 399.9, 1101.0)
    assert not C.routed("S0.01_2", float("nan"), 1101.0) and not C.routed("S0.01_2", 1101.0, float("nan"))
    assert not C.routed("iid_equal100", 1e4, 1e4)            # the clustered controls: always gated
    assert not C.routed("W_cf", 1e4, 1e4)                    # report-only: never routed


def test_selection_routing_check_reads_label(tmp_path):
    rng = np.random.default_rng(5)
    f = _frame("S0.01_2", "att", np.full(300, 900.0), np.ones(300, bool), rng)
    f["t_c_fac"], f["t_c_lab"] = 1100.0, 60.0
    d = S.prepare(f)
    key = "k"
    os.makedirs(tmp_path / key)

    def write(routed):
        with open(tmp_path / key / "routing.json", "w") as fh:
            json.dump({"readings": [{"cell": "S0.01_2", "est": "att"}], "routed": routed}, fh)

    write([])
    assert S.routing(d, key, str(tmp_path))[0] == set()
    write([["S0.01_2", "att"]])                               # a factor-only routing.json is refused
    with pytest.raises(SystemExit):
        S.routing(d, key, str(tmp_path))
    d["t_c_lab"] = 1100.0
    assert S.routing(d, key, str(tmp_path))[0] == {("S0.01_2", "att")}


def test_routing_on_draws_gates_rare_treatment_att():
    import d5
    res = {(r["cell"], r["est"]): r for r in d5.routing([C.BY_NAME["S0.01_2"]], 100, "x151-f5-d5-test", 1)}
    att = res[("S0.01_2", "att")]
    assert att["p1"] >= C.ROUTE_MIN > att["p1_lab"] and not att["routed"]   # factor clears, label does not
    assert _factor_only("S0.01_2", att["p1"], att["p1_lab"])
