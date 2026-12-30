"""Draft of the tests of plan section 4 (all but T7 and T9), run against the prototype and its mutants."""
import warnings
import numpy as np, pandas as pd, pytest
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer
from cleverly import ReplicateDesign, effect_curves as ec
from cleverly.exceptions import DataError
from cleverly.inference.results import smooth_contrast
from tests.unit import test_score_assessment_tmle as t
from tests.unit.test_replicate_weights import _jkn
from tests.unit.test_score_silent_cells import assess, frame, pattern
SL, IN, RD = "calibration[S]", "calibration[(intercept)]", "risk_difference"
UNITS = (1e-12, 1e-10, 1e-8, 1e8, 1e10, 1e12)
pytestmark = pytest.mark.filterwarnings("ignore")

def held(data, scale, monkeypatch, **kw):
    calls, shipped = [], ec.score_assessment
    with monkeypatch.context() as m:
        m.setattr(ec, "score_assessment", lambda *a, **k: calls.append((a, k)) or shipped(*a, **k))
        assess(data, scale, **kw)
    (fit, rows, scores), options = calls[0]
    return lambda s: shipped(fit, rows, {**scores, "S": s}, **options), np.asarray(scores["S"], float), rows

@pytest.mark.parametrize("scale", ["difference", "log_ratio"])
@pytest.mark.parametrize("unit", UNITS)
def test_t1_the_exact_law_in_every_unit(scale, unit):
    fit, data, d = t.six()
    a = ec.score_assessment(fit, data, {"S": unit * d.S.to_numpy()}, scale=scale)
    truth = t.six_truth(t.SIX_Q, scale, (t.S6,))
    assert a[SL].psi * unit == pytest.approx(truth[2], abs=1e-8)
    assert a[IN].psi == pytest.approx(truth[1], abs=1e-8)

@pytest.mark.parametrize("form", ["unit", "level", "stamp"])
@pytest.mark.parametrize("clustered", [False, True])
def test_t2_a_change_of_unit_or_level_on_the_difference_scale(form, clustered, monkeypatch):
    data = frame(pattern(1200, 0., .3, 1.))
    call, s, rows = held(data, "difference", monkeypatch, **({"cluster": "psu"} if clustered else {}))
    base = call(s)
    for unit, level in {"unit": [(u, 0.) for u in UNITS], "level": [(1., 1e3), (1e-8, 1.)], "stamp": [(3.6e12, 1.7e18)]}[form]:
        a = call(level + unit * s); e, o = a[SL], base[SL]; mid = s.mean(); centre = level + unit * mid
        tol = 1e-9 if form == "unit" else 1e-6
        assert (e.psi * unit, e.std_error * unit) == pytest.approx((o.psi, o.std_error), rel=tol)
        np.testing.assert_allclose(e.influence_curve * unit, o.influence_curve, atol=tol * o.influence_curve.std())
        assert e.deciding_df == (o.deciding_df and pytest.approx(o.deciding_df, rel=tol)) and e.support.label == o.support.label
        line = smooth_contrast(a.estimates, lambda x: float(x @ [1., centre]), [IN, SL], n=len(s), cluster=rows.cluster, gradient=lambda x: np.array([1., centre]))
        want = smooth_contrast(base.estimates, lambda x: float(x @ [1., mid]), [IN, SL], n=len(s), cluster=rows.cluster, gradient=lambda x: np.array([1., mid]))
        if form != "stamp" and unit != 1e-8 or form == "unit":
            assert (line.psi, line.std_error) == pytest.approx((want.psi, want.std_error), rel=1e-6)
        if form == "unit":
            own = a[SL].deciding[0]; ref = base[SL].deciding[0]
            assert own.design.row_counts(own.coefficients)[0] == pytest.approx(ref.row_count, rel=1e-6)
            for label in (IN, SL):
                p, q = a[label].deciding[0], base[label].deciding[0]
                scaled = p.design.units.quadratic(p.coefficients).sum() * (unit**2 if label == SL else 1.)
                assert scaled == pytest.approx(q.design.units.quadratic(q.coefficients).sum(), rel=1e-6)

def test_t3_the_log_ratio_fit_keeps_its_rank_and_its_error(monkeypatch):
    fit, data, d = t.six()
    ses = {}
    for u in (1e-12, 1e-9, 1e-6, 1e-2):
        a = ec.score_assessment(fit, data, {"S": u * d.S.to_numpy()}, scale="log_ratio")
        assert a.span["rank"] == 5 and a.span["reduced"] == 0
        ses[u] = a[SL].plugin_std_error * u
    assert max(ses.values()) / min(ses.values()) - 1 < 1e-3

@pytest.mark.parametrize("scale", ["difference", "log_ratio"])
def test_t4_rows_of_no_weight_take_no_part(scale, monkeypatch):
    data = frame(pattern(1200, 0., 1.)); data["wt"] = np.where(data.index % 12 == 0, 0., 1. + data.index % 3)
    call, s, _ = held(data, scale, monkeypatch, weights="wt"); off = data.wt.to_numpy() == 0
    base = call(s)
    for value in (.5, 1e18, 1e200):
        a = call(np.where(off, value, s))
        for label in (RD, IN, SL):
            assert (a[label].psi, a[label].std_error) == pytest.approx((base[label].psi, base[label].std_error), rel=1e-9)

def pair_of(data, scale, monkeypatch, **kw):
    """The assessment as a function of both scores, at one fit."""
    calls, shipped = [], ec.score_assessment
    with monkeypatch.context() as m:
        m.setattr(ec, "score_assessment", lambda *a, **k: calls.append((a, k)) or shipped(*a, **k))
        assess(data, scale, **kw)
    (fit, rows, _), options = calls[0]
    return lambda s, z: shipped(fit, rows, {"S": np.asarray(s, float), "Z": np.asarray(z, float)}, **options)

def test_t4_the_order_of_the_rows_changes_nothing_beside_rows_of_no_weight(monkeypatch):
    """The two scores are so close that the multiplicity of one row would set the rank."""
    d = frame(pattern(600, 0., 1.), seed=0); d.loc[300:, "wt"] = 0; s = .15 + .25 * d.W[:300]; out = []
    for first in (s.idxmin(), (s - .15).abs().idxmin()):
        r = d.loc[[first, *d.index.drop(first)]].reset_index(drop=True); x = .15 + .25 * r.W
        out.append(pair_of(r, "log_ratio", monkeypatch, weights="wt")(x, x + 2e-6))
    for one, two in zip(*(a.rows() for a in out)):
        assert (one[2].psi, one[2].plugin_std_error) == pytest.approx((two[2].psi, two[2].plugin_std_error), rel=1e-4)

def test_t4_two_scores_that_differ_only_on_rows_of_no_weight_are_refused(monkeypatch):
    d = frame(pattern(600, 0., 1.)); d.loc[::10, "wt"] = 0
    with pytest.raises(DataError, match="same value"):
        pair_of(d, "difference", monkeypatch, weights="wt")(d.S, np.where(d.wt == 0, .5, d.S))

@pytest.mark.parametrize("which", [0, 1])
@pytest.mark.parametrize("scale", ["difference", "log_ratio"])
def test_t5_refusals_at_their_edges(scale, which, monkeypatch):
    d = frame(pattern(600, 0., 1.)); run = pair_of(d, scale, monkeypatch); b = d.S.to_numpy(); w = d.W.to_numpy()
    call = lambda x: run(*((x, w) if which == 0 else (w, x)))
    name = "SZ"[which]
    eps = 2. ** -52
    for bad in (np.ones(600), 1. + 16 * eps * b):
        with pytest.raises(DataError, match=f"'{name}' is constant"): call(bad)
    of = lambda r: r[f"calibration[S]"] if which == 0 else r.compared["calibration[Z]"]
    if scale == "difference":
        assert of(call(1. + 17 * eps * b)).psi * 17 * eps == pytest.approx(of(call(b)).psi, rel=1e-9)
    else: call(1. + 17 * eps * b)
    for bad in (np.nextafter(1e30, np.inf) * b, 1.99999e-30 * b):
        with pytest.raises(DataError, match=f"'{name}'.*other units"): call(bad)
    call(1e30 * b); call(2.00001e-30 * b)

def test_t6_two_scores_in_reciprocal_units(monkeypatch):
    d = frame(pattern(1200, 0., 1.)).assign(S=lambda x: .15 + .25 * x.W, Z=lambda x: .08 + .22 * x.W**2 + .02 * x.S)
    calls, shipped = [], ec.score_assessment
    with monkeypatch.context() as m:
        m.setattr(ec, "score_assessment", lambda *a, **k: calls.append((a, k)) or shipped(*a, **k)); assess(d, "difference")
    (f, D, s), k = calls[0]; base = shipped(f, D, s, **k)
    for u in (1e-10, 1e10):
        a = shipped(f, D, {"S": u * s["S"], "Z": s["Z"] / u}, **k)
        for x, y, c in ((a[SL], base[SL], u), (a.compared["calibration[Z]"], base.compared["calibration[Z]"], 1 / u)):
            assert (x.psi * c, x.std_error * c) == pytest.approx((y.psi, y.std_error), rel=1e-8)

@pytest.mark.parametrize("scale,unit,level", [(s, u, 0.) for s in ("difference", "log_ratio") for u in (1., 1e-10, 1e10)] + [("difference", 1e-4, 1.)])
def test_t8_the_substitution_equals_the_one_step(scale, unit, level):
    """Slopes in the score's own unit, and risks against the size of the loss."""
    f, D, d = t.six(t.TIGHT_BOUNDS); s = {k: level + unit * x for k, x in t.six_scores(d).items()}
    axes = [ec._axis(k, x, np.ones(len(x))) for k, x in s.items()]
    p = ec._target_scores(f, D, axes, scale=scale, pair=(1., 0.)).pooled
    a = ec.score_assessment(f, D, s, scale=scale)
    one = ec._one_step_estimates(p.q_t, p.q_r, p.targeted_t, p.targeted_r, s, scale=scale, weights=D.weights)
    z = np.array([y for k in s for y in one[k].values()])[[0, 1, 2, 4, 5, 6, 3]]
    risk = 1 / max(1., unit ** (2 if scale == "difference" else 1))
    gap = abs(z - [e.psi for _, _, e in a.rows()]) * np.array([risk, 1., unit] * 2 + [risk])
    assert gap.max() < 1e-8

@pytest.mark.parametrize("scale", ["difference", "log_ratio"])
def test_t10_the_paired_row_of_two_small_scores(scale, monkeypatch):
    """With opposite scores both losses are linear in the unit, so the paired row scales exactly."""
    d = frame(pattern(1200, 0., 1.)); run = pair_of(d, scale, monkeypatch); b = d.S.to_numpy(); label = f"{RD}[S - Z]"
    base = run(b, -b)[label]
    for unit in (1e-8, 1e-20, 1e-29):
        e = run(unit * b, -unit * b)[label]
        assert e.psi / unit == pytest.approx(base.psi, rel=1e-6)
        assert e.std_error / unit == pytest.approx(base.std_error, rel=1e-6)
        assert e.deciding[0].row_count == pytest.approx(base.deciding[0].row_count, rel=1e-4)
        size = [p.design.units.quadratic(p.coefficients).sum() for p in (e.deciding[0], base.deciding[0])]
        assert size[0] / unit**2 == pytest.approx(size[1], rel=1e-6)
        assert e.support.label == base.support.label

@pytest.mark.parametrize("shift,seed", [(1e-5, 21), (1e-5, 26), (3e-6, 7), (1e-4, 0)])
def test_t11_a_rank_that_moves_between_rounds_settles(shift, seed, monkeypatch):
    """Two scores a constant apart: one direction is as thin as the cut, and beta moves it across."""
    d = frame(pattern(240, 0., 1.), seed=seed); s = .15 + .25 * d.W
    a = pair_of(d.assign(S=s), "log_ratio", monkeypatch, cross_fit=True, n_folds=3)(s, s + shift)
    assert a.status == a.compared.status == "supported" and a.span["out_of_span"] < 1e-8

@pytest.mark.parametrize("z", [lambda b: 1. - b, lambda b: .3 * b + .1])
def test_t12_scores_that_carry_the_same_information_share_one_span(z, monkeypatch):
    """Two binary scores of one split: every column is a function of the arm and the cell."""
    d = frame(pattern(600, 0., 1.)); b = d.S.to_numpy(); run = pair_of(d, "log_ratio", monkeypatch)
    a = run(b, z(b))
    assert a.span["rank"] == 4 and a.span["reduced"] == 0
    line = lambda r, x: r["calibration[(intercept)]"].psi + r[f"calibration[{r.column}]"].psi * x
    assert line(a, b) == pytest.approx(line(a.compared, z(b)), abs=1e-8)

@pytest.mark.parametrize("unit", [1e-12, 1e12])
def test_t13_a_score_in_another_unit_leaves_the_rows_of_the_other_alone(unit, monkeypatch):
    """On the difference scale S in any unit gives Z the same three rows."""
    d = frame(pattern(1200, 0., 1.)); w = d.W.to_numpy(); z = .08 + .22 * w**2
    run = pair_of(d, "difference", monkeypatch); base, a = run(.15 + .25 * w, z).compared, run(unit * (.15 + .25 * w), z).compared
    for label, e in a.estimates.items():
        o = base[label]
        # The leverage of the plug-in terms is joint, so the error may move a little.
        assert e.psi == pytest.approx(o.psi, rel=1e-8) and e.plugin_std_error == pytest.approx(o.plugin_std_error, rel=1e-3)
        assert (e.inference, e.support.label) == (o.inference, o.support.label)
        assert e.deciding[0].row_count == pytest.approx(o.deciding[0].row_count, rel=.01)

def test_t13_an_interval_is_not_withheld_for_the_size_of_the_other_score(monkeypatch):
    d = frame(pattern(240, 0., 1.), seed=76); w = d.W; s = .15 + .25 * w; z = .08 + .22 * w**2 + .02 * d.S
    run = pair_of(d.assign(S=s), "log_ratio", monkeypatch, cross_fit=True, n_folds=3)
    assert run(s, z).compared[RD].supplies_inference and run(1e4 * s, z / 1e4).compared[RD].supplies_inference

def test_t14_a_registered_draw_that_drops_two_directions_still_settles():
    """Measured on the centred columns, its distance from the span is 2.5 times what it is on the raw ones."""
    from tests.studies import score_assessment as sa, score_assessment_properties as pr
    fit = sa.fit_group(sa.GROUP_BY_LABEL["paired_crr_dr_4k"], pr._draw("paired_crr_dr_4k", 977)[0], random_state=977)
    assert fit["reduced"] == 2 and all(e.support.label == "experimental" for e in fit["estimates"].values())

def split_design(x):
    w, arm = np.asarray(x)[:, :1], np.asarray(x)[:, 1:]; split = (abs(w) > .5) * 1.
    return np.column_stack([w, split, arm, arm * split])

RIGHT = make_pipeline(FunctionTransformer(split_design), LogisticRegression(C=1e3, max_iter=500))

def near(kind, learner, n, seed, scale, monkeypatch):
    """A law whose treated regression jumps at |W| = .5, and two scores that differ by eps u(W)."""
    d = frame(pattern(n, 0., 1.), seed=seed); w = d.W.to_numpy(); split = (abs(w) > .5) * 1.
    d.Y = np.random.default_rng(700 + seed).binomial(1, 1 / (1 + np.exp(1 - 3 * split * d.A)))
    run = pair_of(d.assign(S=split), scale, monkeypatch, outcome_learner=learner)
    u = 2 * split - 1 if kind == "split" else 1 + .3 * w**2
    return lambda eps: run(.15 + .25 * w, .15 + .25 * w + eps * u)

@pytest.mark.parametrize("scale", ["difference", "log_ratio"])
def test_t15_scores_whose_difference_the_fit_lost_are_refused(scale, monkeypatch):
    """The regressions are right and the paired equation holds by chance, but the error would be a third of the true one."""
    call = near("split", RIGHT, 1200, 2, scale, monkeypatch); label = f"{RD}[S - Z]"
    with pytest.raises(DataError, match="'S' and 'Z' are too close"): call(1e-11)
    wide, close = call(1e-6)[label], call(1e-8)[label]
    assert close.psi * 1e2 == pytest.approx(wide.psi, rel=1e-3) and close.std_error * 1e2 == pytest.approx(wide.std_error, rel=1e-3)

def columns(x):
    x = np.asarray(x, float); names, arm = x[:, :-1], x[:, -1:]; both = np.column_stack([names, names**2])
    return np.column_stack([both, arm, arm * both])

def lost_direction(law, seed, monkeypatch):
    """Two scores that differ by eps (X + size B).  The fit keeps X and drops B, and B != 0 only on rows with X = 0."""
    rng = np.random.default_rng(seed); n = 4000; unit = np.arange(n) % 400; kw = dict(cross_fit=True, n_folds=3, q_bounds=(-60., 60.))
    shared = law in ("cluster", "replicates"); m, at = (400, unit) if shared else (n, np.arange(n))
    if law == "replicates": at = unit // 2 * 2  # two units of a stratum are alike, and share a noise of opposite signs
    loud = rng.random(m) < .5; x = np.where(loud, 0., rng.uniform(-1, 1, m))[at]; b = np.where(loud, rng.choice([-1., 1.], m), 0.)[at]
    size, quiet, wide = dict(noise=(.005, .001, 1.), small=(1e-6, .001, 1.), wrong=(.004, 1., 1.), silent=(.05, 1., 0.), replicates=(.0012, 1., 1.)).get(law, (.003, 1., 1.))
    noise = rng.normal(size=n)
    if shared: noise = np.where(b != 0, rng.normal(size=m)[at] * np.where((law == "replicates") & (unit % 2 == 1), -1, 1), noise)
    a = rng.binomial(1, .5, m)[at]; y = a * (.15 + .1 * x + (.5 * b if law == "wrong" else 0.)) + np.where(b != 0, wide, quiet) * noise
    d = pd.DataFrame(dict(Y=y, A=a, W=b, S=.15 + .25 * x, unit=unit, wt=1.))
    if law == "cluster": kw["cluster"] = "unit"
    if law == "replicates":
        d["stratum"] = unit % 40 // 2; reps = pd.DataFrame(_jkn(unit % 40, d.stratum.to_numpy()), columns=[f"r{j}" for j in range(40)])
        d = pd.concat([d, reps], axis=1); kw |= dict(weights="wt", replicates=ReplicateDesign(tuple(reps), "JKn", strata="stratum"))
    fit = LinearRegression() if law == "wrong" else make_pipeline(FunctionTransformer(columns), LinearRegression())
    call = pair_of(d, "difference", monkeypatch, outcome_learner=fit, **kw); seen, shipped = [], ec._pair_lost
    monkeypatch.setattr(ec, "_pair_lost", lambda *a: seen.append(shipped(*a)) or seen[-1])
    s = d.S.to_numpy()
    return lambda eps: call(s, s + eps * (x + size * b)), seen

@pytest.mark.parametrize("law, seed", [("noise", 0), ("wrong", 0), ("cluster", 2), ("replicates", 1)])
def test_t15_a_small_lost_part_that_carries_an_error_is_refused(law, seed, monkeypatch):
    """Less than 1% of the clever covariate is lost, but it holds the noise, a bias, or an error that units share."""
    call, seen = lost_direction(law, seed, monkeypatch)
    with pytest.raises(DataError, match="too close"): call(1e-10)
    assert seen[-1][0] < ec._PAIR_OUTSIDE_BOUND
    call(1e-3)

def test_t15_a_lost_part_without_residuals_is_refused(monkeypatch):
    """The outcome is exact where the lost direction stands, so its error reads as 0."""
    call, seen = lost_direction("silent", 0, monkeypatch)
    with pytest.raises(DataError, match="too close"): call(1e-11)
    assert seen[-1][1] < ec._PAIR_ERROR_BOUND

def test_t15_a_lost_part_that_changes_nothing_is_kept(monkeypatch):
    call, seen = lost_direction("small", 0, monkeypatch); label = f"{RD}[S - Z]"; close, wide = call(1e-10)[label], call(1e-3)[label]
    assert 0 < seen[0][1] < ec._PAIR_ERROR_BOUND and close.std_error * 1e7 == pytest.approx(wide.std_error, rel=1e-2)

def test_t16_a_fitted_curve_is_recognised_on_the_rows_that_have_a_weight():
    from cleverly import CausalStudy, ConditionalContrast, PointTreatment
    from cleverly.bases import Modifiers
    from cleverly.exceptions import CapabilityError
    d = frame(pattern(500, 0., 1.), seed=381); d.loc[::5, "wt"] = 0; curve = .3 * d.W.to_numpy()
    design = PointTreatment(outcome="Y", treatment="A", adjustment=("W", "S"), weights="wt")
    effect = CausalStudy(d.assign(X=np.where(d.wt == 0, 9., curve)), design=design).identify(ConditionalContrast(Modifiers(["S"])))
    effect._register_curve(curve)
    with pytest.raises(CapabilityError): effect._external_score("X", ["W"], "external")
