"""C5: support label of each learned-rule composition against the user guide and tech ref."""
import warnings
from base import *
from cleverly import OptimalRuleValue, LearnedRuleContrast, OptimalRuleContrast
from cleverly.interventions import LearnedRule, Static
from cleverly.bases import Modifiers
from sklearn.linear_model import LinearRegression, LogisticRegression
from catboost import CatBoostClassifier
df, _ = synth(n=1200, seed=3)
df3, _ = synth(n=1500, seed=3, arms=3)
dfc, _ = synth(n=1200, seed=3, clusters=60)
dfc_small, _ = synth(n=1200, seed=3, clusters=30)
df["wt"] = 1 + 1.5*(df.W1 > 0); df["S"] = (df.W2 > 0.3).astype(int)
df["Z"] = (df.W2 > 0).astype(float)
df["gk"] = expit(0.4*df.W1 - 0.3*df.W2)
ep = LearnedRule(loss="ep", modifiers=Modifiers(["W1", "W2"], domains={"W1": (-6, 6), "W2": (-6, 6)}))
cases = [
 ("FE plug-in rows", df, {}, LearnedRuleValue(), smethod(), "supported T24"),
 ("stacked plug-in rows", df, {}, LearnedRuleValue(), smethod(fold_evaluation=False), "supported T42"),
 ("in-sample donsker", df, {}, LearnedRuleValue(), smethod(enabled=False), "supported T43"),
 ("in-sample catboost", df, {}, LearnedRuleValue(), smethod(enabled=False, q=CatBoostClassifier(iterations=50, verbose=0, allow_writing_files=False)), "experimental + warning"),
 ("FE blip", df, {}, LearnedRuleValue(rule=LearnedRule(loss="blip", learner=LinearRegression())), smethod(), "supported T39.blip?"),
 ("stacked blip", df, {}, LearnedRuleValue(rule=LearnedRule(loss="blip", learner=LinearRegression())), smethod(fold_evaluation=False), "?"),
 ("FE wc", df, {}, LearnedRuleValue(rule=LearnedRule(loss="weighted_classification", learner=LogisticRegression())), smethod(), "supported T39.wc?"),
 ("FE ep default", df, {}, LearnedRuleValue(rule=ep), smethod(), "supported T51"),
 ("stacked ep default", df, {}, LearnedRuleValue(rule=ep), smethod(fold_evaluation=False), "UG: needs FE"),
 ("optimal plug-in est g", df, {}, OptimalRuleValue(), smethod(), "experimental"),
 ("optimal plug-in known g", df, {"treatment_probabilities": "gk"}, OptimalRuleValue(), smethod(), "supported?"),
 ("optimal ep known g", df, {"treatment_probabilities": "gk"}, OptimalRuleValue(rule=ep), smethod(), "supported T51.optimal"),
 ("contrast static FE", df, {}, LearnedRuleContrast(against=(Static(1),)), smethod(), "supported T44.fe"),
 ("contrast static stacked", df, {}, LearnedRuleContrast(against=(Static(1),)), smethod(fold_evaluation=False), "supported T44.st"),
 ("opt contrast est g", df, {}, OptimalRuleContrast(against=(Static(1),)), smethod(), "experimental"),
 ("3 arms FE", df3, {}, LearnedRuleValue(), smethod(), "UG supported / TR experimental"),
 ("3 arms stacked", df3, {}, LearnedRuleValue(), smethod(fold_evaluation=False), "experimental"),
 ("repeats 3 FE", df, {}, LearnedRuleValue(), smethod(repeats=3), "supported (split-mean)"),
 ("repeats 3 stacked", df, {}, LearnedRuleValue(), smethod(repeats=3, fold_evaluation=False), "experimental"),
 ("weights FE", df, {"weights": "wt"}, LearnedRuleValue(), smethod(), "supported (compositions)"),
 ("weights stacked", df, {"weights": "wt"}, LearnedRuleValue(), smethod(fold_evaluation=False), "supported T42"),
 ("weights estimated FE", df, {"weights": "wt", "weights_estimated": True}, LearnedRuleValue(), smethod(), "experimental"),
 ("fold targeting FE", df, {}, LearnedRuleValue(), smethod(targeting_scheme="fold"), "supported"),
 ("60 equal clusters FE", dfc, {"cluster": "cid"}, LearnedRuleValue(), smethod(), "supported"),
 ("30 clusters FE", dfc_small, {"cluster": "cid"}, LearnedRuleValue(), smethod(), "experimental"),
 ("strata FE", df, {"strata": ("S",)}, LearnedRuleValue(), smethod(), "supported (strata)"),
 ("strata stacked", df, {"strata": ("S",)}, LearnedRuleValue(), smethod(fold_evaluation=False), "experimental"),
 ("intermediate FE z=1", df, {"intermediate": "Z"}, LearnedRuleValue(intermediate=1.0), smethod(), "supported"),
 ("intermediate stacked z=1", df, {"intermediate": "Z"}, LearnedRuleValue(intermediate=1.0), smethod(fold_evaluation=False), "experimental"),
]
for name, d, kw, est, m, promise in cases:
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            r = sstudy(d, **kw).estimate(est, method=m)
            lab = labels(r)
        except Exception as e:
            lab = f"{type(e).__name__}: {str(e)[:200]}"
    ws = sorted({type(x.message).__name__ for x in w if "Learner" in type(x.message).__name__ or "InSample" in type(x.message).__name__})
    print(f"{name:28s} | promise: {promise:32s} | {lab} {ws}")
