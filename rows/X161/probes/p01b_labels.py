import warnings
from base import *
from cleverly import OptimalRuleValue, OptimalRuleContrast
from cleverly.interventions import LearnedRule, Static
from cleverly.bases import Modifiers, Sieve
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import GradientBoostingRegressor
import inspect; print(inspect.signature(Sieve))
df, _ = synth(n=1200, seed=3)
df["S"] = (df.W2 > 0.3).astype(int); df["g1"] = expit(0.4*df.W1 - 0.3*df.W2); df["g0"] = 1 - df.g1
dom = {"W1": (-6, 6), "W2": (-6, 6)}
ep = LearnedRule(loss="ep", modifiers=Modifiers(["W1", "W2"], domains=dom))
ep_l = LearnedRule(loss="ep", modifiers=Modifiers(["W1", "W2"], domains=dom), learner=GradientBoostingRegressor(max_depth=2, n_estimators=50))
try:
    ep_s = LearnedRule(loss="ep", modifiers=Modifiers(["W1", "W2"], domains=dom), sieve=Sieve.default(Modifiers(["W1", "W2"], domains=dom)).__class__(Sieve.default(Modifiers(["W1", "W2"], domains=dom)).basis, size=3))
except Exception as e:
    print("sieve build", e); ep_s = None
tp = {"treatment_probabilities": {0.0: "g0", 1.0: "g1"}}
cases = [
 ("optimal plug-in known g", df, tp, OptimalRuleValue(), smethod(), "supported?"),
 ("optimal plug-in known g stacked", df, tp, OptimalRuleValue(), smethod(fold_evaluation=False), "?"),
 ("optimal ep known g", df, tp, OptimalRuleValue(rule=ep), smethod(), "supported T51.optimal"),
 ("opt contrast known g", df, tp, OptimalRuleContrast(against=(Static(1),)), smethod(), "supported"),
 ("ep declared learner", df, {}, LearnedRuleValue(rule=ep_l), smethod(), "UG experimental / TR supported"),
 ("ep declared size", df, {}, LearnedRuleValue(rule=ep_s), smethod(), "UG experimental / TR supported"),
 ("optimal ep learner known g", df, tp, OptimalRuleValue(rule=ep_l), smethod(), "experimental"),
 ("strata FE", df, {"strata": ("S",)}, LearnedRuleValue(), smethod(), "supported (strata)"),
 ("strata stacked", df, {"strata": ("S",)}, LearnedRuleValue(), smethod(fold_evaluation=False), "experimental"),
 ("strata FE blip", df, {"strata": ("S",)}, LearnedRuleValue(rule=LearnedRule(loss="blip", learner=LinearRegression())), smethod(), "experimental"),
]
for name, d, kw, est, m, promise in cases:
    if est is None: continue
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            r = sstudy(d, adj=("W1","W2","S") if "strata" in kw else ("W1","W2"), **kw).estimate(est, method=m); lab = labels(r)
        except Exception as e:
            lab = f"{type(e).__name__}: {str(e)[:300]}"
    print(f"{name:30s} | promise: {promise:32s} | {lab}")
