import sys, warnings
sys.path.insert(0, "/tmp/claude-0/x22-review-wt")
from tests.unit import test_stopping_rule_engines as eng
from cleverly.validation.score import score_check
warnings.simplefilter("ignore")
for rule in ("sample_size", "scaled_var"):
    for order in ("drtmle", "benkeser"):
        for extra in ({"targeting": "one_step", "step_size": 0.01}, {"step_bound": 0.01, "max_iter": 200}):
            est = eng.DRTMLE(**eng.linear_drtmle(stopping=rule, cross_fit=False, update_order=order,
                                                  estimands=("ate",), learner_folds=2, **extra))
            res = est.fit(eng._complete(), outcome="Y", treatment="A").single()
            f = res.repeats[0].fluctuations["mean"]
            check = score_check(res)
            print(rule, order, extra, "record.converged", f.reduction.converged, "failure", f.failure,
                  "check.passed", check.passed)
            for r in check.rows:
                if not r.passed:
                    print("   FAIL", r.kind, r.name, r.score, r.threshold, r.stopping)
