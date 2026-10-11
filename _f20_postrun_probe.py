"""Post-run review probe: F21 and F5 refusal claims for PAR/PAF with missing outcomes."""

import sys

sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f20")

import cleverly
from tests.unit.test_natural_course_boundary import _frame
from tests.unit._natural_course_support import NeverFit, never_fit_learners

from cleverly.estimators import CTMLE, DRTMLE, TMLE

assert "beta-f20" in cleverly.__file__, cleverly.__file__

cases = {
    "tmle cv repeats=2 par": lambda e: TMLE(estimands=e, cross_fit=True, repeats=2, **never_fit_learners()),
    "tmle cv fold targeting par": lambda e: TMLE(
        estimands=e, cross_fit=True, targeting_scheme="fold", **never_fit_learners()
    ),
    "drtmle in-sample": lambda e: DRTMLE(estimands=e, cross_fit=False, **never_fit_learners()),
    "ctmle greedy in-sample": lambda e: CTMLE(estimands=e, cross_fit=False, **never_fit_learners()),
}
for est in (("par",), ("paf", "ey_obs", "ey0")):
    for label, build in cases.items():
        NeverFit.calls = 0
        try:
            build(est).fit(_frame(), outcome="Y", treatment="A", covariates=("W",), delta="Delta")
            print(label, est, "FITTED")
        except Exception as exc:  # noqa: BLE001
            print(label, est, type(exc).__name__, "calls", NeverFit.calls, "|", str(exc)[:160])
