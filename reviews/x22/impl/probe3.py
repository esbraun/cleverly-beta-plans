"""Probe: DRTMLE missing-outcome reduction under a declared rule. Does the score check's
outcome row agree with the record's convergence (standard ratio vs stacked ratio)?"""
import sys
import warnings

sys.path.insert(0, "/tmp/claude-0/x22-review-wt")
from tests.unit.test_stopping_rule_engines import _missing_drtmle, _trial  # noqa: E402
from cleverly.validation.score import score_check  # noqa: E402

warnings.simplefilter("ignore")
for rule in ("sample_size", "scaled_var"):
    for max_outer in (1, 2, 3, 12):
        for step in (0.01, 0.002):
            est = _missing_drtmle(rule, max_outer=max_outer) if False else None
            from tests.unit import test_stopping_rule_engines as eng
            eng.STEP = step
            est = _missing_drtmle(rule)
            est.max_outer = max_outer
            try:
                res = est.fit(_trial(), outcome="Y", treatment="A", delta="Delta").single()
            except Exception as exc:  # noqa: BLE001
                print(rule, max_outer, step, "raised", type(exc).__name__, str(exc)[:120])
                continue
            for g, f in res.repeats[0].fluctuations.items():
                red = f.reduction
                rows = [r for r in score_check(res).rows if r.kind == "fluctuation" and r.name == g]
                last = red.rule_trace[-1] if red is not None and red.rule_trace else None
                print(rule, max_outer, step, g, "record.converged", None if red is None else red.converged,
                      "fl.failure", f.failure, "fl.rule_ratio", round(f.rule_ratio, 4),
                      "last exit ratio", last, "row.passed", [r.passed for r in rows],
                      "verdict.passed", score_check(res).passed)
