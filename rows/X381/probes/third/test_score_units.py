"""Draft of the tests of plan section 4 (T1 to T7), run against the prototype and its mutants."""
import warnings
import numpy as np, pytest
from sklearn.linear_model import LogisticRegression
from cleverly import effect_curves as ec
from cleverly.exceptions import DataError
from cleverly.inference.results import smooth_contrast
from tests.unit import test_score_assessment_tmle as t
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
        if form == "unit":
            assert (line.psi, line.std_error) == pytest.approx((want.psi, want.std_error), rel=1e-6)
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
    for value in (.5, 1e18):
        a = call(np.where(off, value, s))
        for label in (RD, IN, SL):
            assert (a[label].psi, a[label].std_error) == pytest.approx((base[label].psi, base[label].std_error), rel=1e-9)

@pytest.mark.parametrize("scale", ["difference", "log_ratio"])
def test_t5_refusals(scale, monkeypatch):
    call, s, _ = held(frame(pattern(600, 0., 1.)), scale, monkeypatch)
    for bad in (np.ones(600), .3 + 2.**-53 * s):
        with pytest.raises(DataError, match="constant"): call(bad)
    for unit in (1e-40, 1e40):
        with pytest.raises(DataError, match="other units"): call(unit * s)
    assert call(1e-25 * s)[SL].psi * 1e-25 == pytest.approx(call(s)[SL].psi, rel=1e-6)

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
