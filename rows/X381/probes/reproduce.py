"""Run from the workspace with tmle/src and tmle on PYTHONPATH."""
import warnings
import numpy as np
from tests.unit.test_score_silent_cells import (
    CausalStudy, PointTreatment, ConditionalContrast, Modifiers,
    LogisticRegression, LinearRegression, frame, pattern,
)

def fit(d, *, fixed=False, scale="difference", design=None, **options):
    if fixed:
        d = d.assign(B=d.B if "B" in d else pattern(len(d), 0., 1.))
    b = "B" if fixed else "S"
    obj = CausalStudy(d, design=PointTreatment(
        outcome="Y", treatment="A", adjustment=("W", b), **(design or {})
    )).identify(ConditionalContrast(Modifiers([b])))
    opts = dict(outcome_learner=LogisticRegression() if d.Y.dropna().isin([0,1]).all()
                else LinearRegression(), treatment_learner=LogisticRegression(),
                cross_fit=False, random_state=0)
    if "Z" in d:
        opts.update(compare="Z", compare_computed_from=["W", b])
    return obj.assess_score("S", computed_from=[b], score_kind="external",
                            scale=scale, **(opts | options))

if __name__ == "__main__":
    d = frame(pattern(1200, 0., 1.), seed=0)
    for fixed in [False, True]:
        for u in (1., 1e-8, 1e8, 1e-10, 5e-11, 1e10, 1e-12, 1e12):
            with warnings.catch_warnings(record=True) as log:
                warnings.simplefilter("always")
                a = fit(d.assign(S=u*d.S), fixed=fixed)
            print("fixed", fixed, u, a.status, a.span, "warnings", [str(x.message)[:70] for x in log])
            for _, k, e in a.rows():
                m = u if k=="calibration[S]" else 1
                print(k, e.support.label, e.inference, *(f"{x*m:.10g}" for x in
                      [e.psi, e.std_error, *e.ci]))
