"""Run the four original assertions, measuring the local values even on failure."""
from pathlib import Path
import sys
import numpy as np
import cleverly
from tests.unit import test_drtmle_projection as p
from tests.conftest import _first_order_curves
from tests.unit.test_effect_modification_exact import curves_at, multi_first_rows
from cleverly.estimators import targeting

tree = sys.argv[1]
file = Path(cleverly.__file__).resolve().relative_to(Path.cwd())
assert file == Path(tree + "/src/cleverly/__init__.py")
print(file.as_posix())
if hasattr(targeting, "span_basis"):
    span = targeting.span_basis
    def trace(h, w, *sizes):
        u, back = span(h, w, *sizes)
        print("rank", u.shape[1], "peaks", abs(h).max(0))
        if sizes:
            print("relative RMS", np.sqrt(np.average(h**2, weights=w, axis=0))/sizes[0])
        return u, back
    targeting.span_basis = trace

def run(label, fn, *args):
    values = {}
    def capture(frame, event, arg):
        if event == "return" and frame.f_code is fn.__code__:
            values.update(frame.f_locals)
    sys.setprofile(capture)
    try:
        fn(*args)
        status = "pass"
    except AssertionError:
        status = "fail"
    finally:
        sys.setprofile(None)
    result = values["result"]
    if label == "multi":
        actual = curves_at(result, multi_first_rows())
    else:
        actual = p.curves(result)
    expected = values["expected"]
    print(label, status, "max curve gap", abs(actual-expected).max())
    if label == "g":
        print("SE", [e.plugin_std_error for e in result.estimates.values()],
              "expected", expected.std(0, ddof=1)/np.sqrt(len(expected)))
    if label == "Q":
        m = result.fluctuations["effect_modification"].mechanism
        print("max tilt", abs(m.propensity-result.nuisance.propensity.arm(1.)).max())
    assert status == ("fail" if tree == "before" else "pass")

with _first_order_curves():
    q = p.Law(p.law.G, p.Q_TIED)
    run("Q", p.TestTheOutcomeCorrection().test_the_point_is_exact_and_the_curve_weights_d_y,
        p.fit(q.frame, p.estimator(p.G_WRONG,q.q0)), q)
    run("Q-only", p.TestTheGuards().test_the_q_guard_subtracts_d_a_only, q)
    run("g", p.TestTheEstimatedMechanism().test_the_oracle_point_is_exact_and_the_interval_withheld,
        p.Law(p.G_TIED,p.law.Q))
    run("multi", p.TestTheMultiArmPair().test_the_saturated_fit_is_exact)
