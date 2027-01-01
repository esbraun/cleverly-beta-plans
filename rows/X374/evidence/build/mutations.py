"""Run with the library source and repository on PYTHONPATH."""
import pytest
from tests.unit import test_projection_basis as t, test_best_iterate as raw
from cleverly.fluctuation import iterative as it

name = "_solve_fluctuation_bounded"
original = getattr(it,name)
guard = "best is not None and submodel.free_basis and met"
def point():
    t.test_keep_passing_projection(None,"scaled_var",False,2)
def carry():
    with pytest.MonkeyPatch.context() as mp:
        t.test_passing_boundary_keeps_companion(mp)
def ordinary():
    raw.TestConvergedIsJudgedAtTheReportedIterate().test_the_last_iterate_meets_the_rule_and_the_best_does_not()

for label,old,new,check in [
    ("restore",guard,"False",point),
    ("flag only",guard+":\n        reported = iterations",guard+":\n        reported = best.k\n        epsilon,current,carried,score,thresholds,ratio,state,_ = best.state",point),
    ("drop carry","carried=carried,", "carried=() if best is not None else carried,",carry),
    ("strict","state.statistic) <= tol","state.statistic) < tol",carry),
    ("ignore separation","rooted = separation is None","rooted = True",t.test_passing_score_cannot_clear_separation),
    ("always last",guard,"best is not None and submodel.free_basis",t.test_unsolved_projection_keeps_information_minimum),
    ("raw ranking",guard,"best is not None and met",ordinary),
]:
    check()
    with pytest.MonkeyPatch.context() as mp:
        t.mutate(mp,it,it,name,[(old,new)])
        try:
            check()
        except (AssertionError,pytest.fail.Exception) as exc:
            print(label,"detected",type(exc).__name__)
        else:
            raise AssertionError(label)
    assert getattr(it,name) is original
    check()
    print(label,"restored and passed")
