import sys, warnings
sys.path.insert(0, "/tmp/claude-0/x22-review-wt")
from tests.unit.test_stopping_rule_engines import KINDS
from tests.conftest import linear_in_sample
from cleverly.estimators import TMLE
from cleverly.validation.score import score_check
warnings.simplefilter("ignore")
for kind in sorted(KINDS):
    frame, columns, settings, units = KINDS[kind]()
    for extra in ({"step_bound": 0.01, "max_iter": 300},):
        if settings.get("targeting") == "one_step":
            continue
        try:
            res = TMLE(**linear_in_sample(stopping="sample_size", **settings, **extra)).fit(
                frame, outcome="Y", treatment="A", **columns).single()
        except Exception as exc:
            print(kind, "raised", type(exc).__name__, str(exc)[:150]); continue
        check = score_check(res)
        conv = {g: f.converged for g, f in res.repeats[0].fluctuations.items()}
        print(kind, "converged", conv, "check.passed", check.passed)
        for r in check.rows:
            if not r.passed:
                print("   FAIL", r.kind, r.name, r.score, r.threshold, r.stopping)
