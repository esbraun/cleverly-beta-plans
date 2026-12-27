"""Two results of one identified effect share no learner. Usage: own_each.py CHECKOUT"""
import sys, time, warnings

warnings.simplefilter("ignore")
sys.path.insert(0, sys.argv[1])
from sklearn.ensemble import RandomForestRegressor

from cleverly import CausalStudy, LearnedRuleValue, PointTreatment
from cleverly.interventions import LearnedRule
from tests.unit import _learned_rule_support as S

forest = RandomForestRegressor(20, min_samples_leaf=20, random_state=0)
study = CausalStudy(S.law_frame(n=403), design=PointTreatment(outcome="Y", treatment="A", adjustment=S.COVARIATES))
effect = study.identify(LearnedRuleValue(LearnedRule(loss="blip", learner=forest)))
fit = lambda: effect.estimate(outcome_learner=S.outcome_learner(), treatment_learner=S.treatment_learner(), n_folds=5, cv_evaluation=True, simultaneous=False, random_state=0)
one, two = fit(), fit()


def learners(value, seen=None, depth=0):
    seen = {} if seen is None else seen
    if id(value) in seen or depth > 9:
        return []
    seen[id(value)] = value
    if isinstance(value, RandomForestRegressor):
        return [value]
    items = value.values() if isinstance(value, dict) else value if isinstance(value, (list, tuple)) else (
        vars(value).values() if type(value).__module__.startswith("cleverly") and hasattr(value, "__dict__") else ())
    return [x for item in items for x in learners(item, seen, depth + 1)]


sets = {name: {id(x) for x in learners(o)} for name, o in dict(effect=effect, one=one.estimator, one_effect=one.identified_effect, two=two.estimator).items()}
print({k: len(v) for k, v in sets.items()})
print("caller's forest reached:", any(id(forest) in s for s in sets.values()))
print("one shares with two:", bool(sets["one"] & sets["two"]), "; one shares with the study's question:", bool(sets["one"] & sets["effect"]))
print("the estimator and the effect of one result hold the same:", sets["one"] == sets["one_effect"])
try:
    from cleverly.learners._settled import own_copy
    t = time.perf_counter()
    for _ in range(200):
        own_copy(effect, {})
    print("ms per copy of the effect", round((time.perf_counter() - t) * 5, 3))
except ImportError:
    pass
