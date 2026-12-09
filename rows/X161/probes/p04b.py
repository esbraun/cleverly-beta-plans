import warnings; warnings.simplefilter("ignore")
from base import *
from spy import *
from cleverly import Inference
df, _ = synth(n=600, seed=2); dfm = df.copy(); dfm["R"] = 1.0; dfm.loc[:30, "R"] = 0.0; dfm.loc[:30, "Y"] = np.nan
m = lambda **kw: TMLEMethod(models=ModelSpec(outcome_learner=SpyClf(), treatment_learner=SpyClf()), cross_fitting=CrossFitting(n_folds=5, fold_evaluation=True), **kw)
for lab, f in [("missing declared", lambda: sstudy(dfm, missingness="R").estimate(LearnedRuleValue(), method=m())),
               ("boot", lambda: sstudy(df).estimate(LearnedRuleValue(), method=m(inference=Inference(n_bootstrap=20))))]:
    CALLS["fit"]=0
    try: f(); print(lab, "NO REFUSAL")
    except Exception as e: print(lab, type(e).__name__, CALLS, "\n", str(e), "\n", repr(getattr(e, "refusal", None)))
