"""Probe: which score-check rows fail on a converged DRTMLE fit under a declared rule."""
import sys
import warnings

sys.path.insert(0, "/tmp/claude-0/x22-review-wt")
from tests.unit.test_stopping_rule_engines import _missing_drtmle, _trial, _complete  # noqa: E402
from tests.unit import test_stopping_rule_engines as eng  # noqa: E402
from cleverly.validation.score import score_check  # noqa: E402

warnings.simplefilter("ignore")


def show(label, res):
    check = score_check(res)
    print("==", label, "passed", check.passed)
    for r in check.rows:
        if not r.passed:
            print("  FAIL", r.kind, r.name, "score", r.score, "thr", r.threshold, "stopping", r.stopping)
    print(check.one_line())


for rule in ("sample_size", "scaled_var", "relative"):
    res = _missing_drtmle(rule).fit(_trial(), outcome="Y", treatment="A", delta="Delta").single()
    show(f"missing {rule}", res)

for rule in ("sample_size", "scaled_var", "relative"):
    for order in ("drtmle", "benkeser"):
        est = eng.DRTMLE(**eng.linear_drtmle(stopping=rule, cross_fit=False, update_order=order,
                                              estimands=("ate",), learner_folds=2))
        res = est.fit(_complete(), outcome="Y", treatment="A").single()
        show(f"complete newton {rule} {order}", res)
