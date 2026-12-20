"""D2 independent support review. Pass the pinned source checkout as argv[1]."""
import os
import sys
import warnings
from pathlib import Path

for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"
root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root / "src"), str(root)]
sys.dont_write_bytecode = True

from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.learners.density import bin_edges
from tests.studies import _option_adjustment_laws as adjustment
from tests.studies import _option_by_arm_law as arm
from tests.studies import canonical_shift_policies as shift
from tests.studies import point_survival_properties as survival


def report(e, expected, limits=False):
    s = e.support
    print(e.name, "expect", expected, "got", s.label, s.row, s.evidence,
          e.inference, e.supplies_inference, e.psi, e.ci, s.reason)
    if limits:
        print("limits", s.limits)


def shifts():
    frame, _ = shift.draw_from_seed(shift.SCENARIO, 2000, 191221)
    law = shift.shift_dgp(curvature=shift.PRIMARY_CURVATURE)
    for bins, delta in ((320, 0.5), (320, 1.0), (3, 0.5)):
        print("density bins and delta", bins, delta)
        edges = tuple(bin_edges(frame["A"].to_numpy(), bins))
        policies = (*shift.shifts()[:2], Shift(delta, cap=3.0, name="capped"))
        model = TMLE(policies=policies, density_bins=bins, ratio="density",
                     treatment_learner=shift.OracleShiftDensity(law, edges),
                     outcome_learner=shift.QuadraticShiftOutcome(), cross_fit=False,
                     simultaneous=False, max_iter=100, tol=1e-10, random_state=0)
        res = model.fit(frame, outcome="Y", treatment="A", covariates=list(law.covariate_names)).single()
        for name, e in res.estimates.items():
            if "capped" in name:
                report(e, "supported" if (bins, delta) == (320, 0.5) else "experimental", True)


def held():
    frame = survival.draw("survival_t5", 2000, 191214)
    for cell in ("survival_t5", "weighted_t5"):
        result = survival.fit_label(cell, frame)
        report(survival.estimate_of(result, cell), "numeric X13 limit only if weighted", True)
        if cell == "survival_t5":
            for tau in (5, 4):
                report(result.rmst("arm1", tau, versus="arm0"),
                       "supported" if tau == 5 else "experimental")
            report(result.rmst("arm1", 5), "experimental")
        else:
            report(result["risk_regimen[arm0 @ t=5]"], "experimental")


def ratios():
    for law, design, prefix, seed in ((arm, "LB", "binary", 191253),
                                       (adjustment, "LDA", "lda", 191254)):
        frame = law.draw(design, 2000, seed)
        for split in ("in_sample", "stacked"):
            setting = prefix + "_" + split
            print(setting)
            model = (law.estimator(law.SETTINGS[setting], estimands=("ate", "rr", "or"))
                     if law is arm else
                     law.estimator(law.SETTINGS[setting], len(frame), estimands=("ate", "rr", "or")))
            options = {} if law is arm else {"treatment_covariates": list(law.SUBSET)}
            result = model.fit(frame, outcome="Y", treatment="A",
                               covariates=list(law.COVARIATES), **options).single()
            for key in ("ate", "rr", "or"):
                report(result[key], "supported" if key == "ate" else "experimental", key == "rr")


for check in (shifts, held, ratios):
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        try:
            check()
        except Exception as exc:
            print(check.__name__, "ERROR", repr(exc))
        print("warnings", sorted({(w.category.__name__, str(w.message)) for w in captured}))
