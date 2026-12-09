"""C4: refusal table rows 1-10 and LearnedRule declaration refusals: type, reason, before any learner, planned_fits agrees."""
import warnings; warnings.simplefilter("ignore")
from base import *
from spy import *
import cleverly
from cleverly import OptimalRuleValue, LearnedRuleContrast, CollaborativeTMLEMethod, DRTMLEMethod, Inference
from cleverly.estimators import TMLE
from cleverly.interventions import LearnedRule, Static
from cleverly.bases import Modifiers
from sklearn.neighbors import KNeighborsRegressor
from sklearn.linear_model import LinearRegression
df, _ = synth(n=600, seed=2); df3, _ = synth(n=600, seed=2, arms=3)
df["Z"] = (df.W2 > 0).astype(float); df["S"] = (df.W2 > 0.3).astype(int); df["cid"] = np.arange(len(df)) // 6; df["wt"] = 1 + (df.W1 > 0)
dfm = df.copy(); dfm.loc[:30, "Y"] = np.nan
dfx = df.copy(); dfx["A"] = df.W1 + np.random.default_rng(0).normal(size=len(df))
def mm(**kw):
    cf = dict(n_folds=5, fold_evaluation=True); cf.update(kw.pop("cf", {}))
    return TMLEMethod(models=ModelSpec(outcome_learner=SpyClf(), treatment_learner=SpyClf()), cross_fitting=CrossFitting(**cf), **kw)
def run(label, fn_est, fn_plan=None):
    CALLS["fit"] = 0
    try:
        fn_est(); out = "NO REFUSAL"
    except Exception as e:
        out = f"{type(e).__name__}[{getattr(e,'reason',None)}] fits={CALLS['fit']}: {str(e)[:160]}"
    pl = ""
    if fn_plan:
        try: fn_plan(); pl = "planned_fits: NO REFUSAL"
        except Exception as e: pl = f"planned_fits: {type(e).__name__}[{getattr(e,'reason',None)}]"
    print(f"{label:34s} {out}\n{'':34s} {pl}")
S = lambda d=df, **kw: sstudy(d, **kw)
cases = [
 ("1 CTMLE", lambda: S().estimate(LearnedRuleValue(), method=CollaborativeTMLEMethod()), lambda: S().planned_fits(LearnedRuleValue(), method=CollaborativeTMLEMethod())),
 ("1 DRTMLE", lambda: S().estimate(LearnedRuleValue(), method=DRTMLEMethod()), lambda: S().planned_fits(LearnedRuleValue(), method=DRTMLEMethod())),
 ("2 engine ate", lambda: TMLE(outcome_learner=SpyClf(), treatment_learner=SpyClf(), learned_rule=LearnedRule(), estimands=["ate"]).fit(df, outcome="Y", treatment="A", covariates=["W1","W2"]), None),
 ("2 optimal+learned", lambda: TMLE(outcome_learner=SpyClf(), treatment_learner=SpyClf(), learned_rule=LearnedRule(), estimands=["ey_optimal_rule","ey_learned_rule"]).fit(df, outcome="Y", treatment="A", covariates=["W1","W2"]), None),
 ("3 continuous", lambda: S(dfx, treatment_kind="continuous").estimate(LearnedRuleValue(), method=mm()), lambda: S(dfx, treatment_kind="continuous").planned_fits(LearnedRuleValue(), method=mm())),
 ("4 blip 3 arms", lambda: S(df3).estimate(LearnedRuleValue(rule=LearnedRule(loss="blip", learner=SpyReg())), method=mm()), lambda: S(df3).planned_fits(LearnedRuleValue(rule=LearnedRule(loss="blip", learner=SpyReg())), method=mm())),
 ("4 ep 3 arms", lambda: S(df3).estimate(LearnedRuleValue(rule=LearnedRule(loss="ep", modifiers=Modifiers(["W1"], domains={"W1": (-9, 9)}))), method=mm()), None),
 ("5 missing outcome", lambda: S(dfm).estimate(LearnedRuleValue(), method=mm()), lambda: S(dfm).planned_fits(LearnedRuleValue(), method=mm())),
 ("6 intermediate blip", lambda: S(intermediate="Z").estimate(LearnedRuleValue(rule=LearnedRule(loss="blip", learner=SpyReg()), intermediate=1.0), method=mm()), lambda: S(intermediate="Z").planned_fits(LearnedRuleValue(rule=LearnedRule(loss="blip", learner=SpyReg()), intermediate=1.0), method=mm())),
 ("7 strata+id", lambda: S(adj=("W1","W2","S"), strata=("S",), cluster="cid").estimate(LearnedRuleValue(), method=mm()), lambda: S(adj=("W1","W2","S"), strata=("S",), cluster="cid").planned_fits(LearnedRuleValue(), method=mm())),
 ("8 repeats+id", lambda: S(cluster="cid").estimate(LearnedRuleValue(), method=mm(cf=dict(repeats=2))), lambda: S(cluster="cid").planned_fits(LearnedRuleValue(), method=mm(cf=dict(repeats=2)))),
 ("9 bootstrap", lambda: S().estimate(LearnedRuleValue(), method=mm(inference=Inference(n_bootstrap=20))), lambda: S().planned_fits(LearnedRuleValue(), method=mm(inference=Inference(n_bootstrap=20)))),
 ("10 blip weights knn", lambda: S(weights="wt").estimate(LearnedRuleValue(rule=LearnedRule(loss="blip", learner=KNeighborsRegressor())), method=mm()), lambda: S(weights="wt").planned_fits(LearnedRuleValue(rule=LearnedRule(loss="blip", learner=KNeighborsRegressor())), method=mm())),
 ("ep modifier not adjusted", lambda: S().estimate(LearnedRuleValue(rule=LearnedRule(loss="ep", modifiers=Modifiers(["Z"], domains={"Z": (-1, 2)}))), method=mm()), lambda: S().planned_fits(LearnedRuleValue(rule=LearnedRule(loss="ep", modifiers=Modifiers(["Z"], domains={"Z": (-1, 2)}))), method=mm())),
 ("ep row outside domain", lambda: S().estimate(LearnedRuleValue(rule=LearnedRule(loss="ep", modifiers=Modifiers(["W1"], domains={"W1": (-1, 1)}))), method=mm()), lambda: S().planned_fits(LearnedRuleValue(rule=LearnedRule(loss="ep", modifiers=Modifiers(["W1"], domains={"W1": (-1, 1)}))), method=mm())),
 ("optimal ep narrow modifiers", lambda: S().estimate(OptimalRuleValue(rule=LearnedRule(loss="ep", modifiers=Modifiers(["W1"], domains={"W1": (-9, 9)}))), method=mm()), lambda: S().planned_fits(OptimalRuleValue(rule=LearnedRule(loss="ep", modifiers=Modifiers(["W1"], domains={"W1": (-9, 9)}))), method=mm())),
 ("one fold", lambda: S().estimate(LearnedRuleValue(), method=mm(cf=dict(n_folds=1))), lambda: S().planned_fits(LearnedRuleValue(), method=mm(cf=dict(n_folds=1)))),
 ("in-sample repeats 2", lambda: S().estimate(LearnedRuleValue(), method=mm(cf=dict(enabled=False, repeats=2, fold_evaluation=False))), None),
 ("contrast vs learned name", lambda: S().estimate(LearnedRuleContrast(against=(Static(1, name="learned rule") if 'name' in Static.__init__.__code__.co_varnames else Static(1),)), method=mm()), None),
 ("contrast against empty", lambda: S().estimate(LearnedRuleContrast(against=()), method=mm()), None),
 ("LearnedRule plug_in+learner", lambda: LearnedRule(learner=SpyReg()), None),
 ("LearnedRule blip no learner", lambda: LearnedRule(loss="blip"), None),
 ("LearnedRule blip classifier", lambda: LearnedRule(loss="blip", learner=SpyClf()), None),
 ("LearnedRule wc regressor", lambda: LearnedRule(loss="weighted_classification", learner=SpyReg()), None),
 ("LearnedRule bad loss", lambda: LearnedRule(loss="hinge"), None),
 ("LearnedRule ep no modifiers", lambda: LearnedRule(loss="ep"), None),
]
for c in cases: run(*c)
