"""C2 invariances (exact) and path agreement."""
import warnings, tempfile, os; warnings.simplefilter("ignore")
from base import *
import cleverly
from cleverly import LearnedRuleContrast
from cleverly.estimators import TMLE
from cleverly.interventions import LearnedRule, Static
from sklearn.linear_model import LogisticRegression, LinearRegression
df, _ = synth(n=1500, seed=21)
LR = lambda: LogisticRegression(C=1e6, max_iter=5000, tol=1e-10)
def m(**kw):
    rt = dict(random_state=9, n_jobs=1); rt.update(kw.pop("rt", {}))
    return TMLEMethod(models=ModelSpec(outcome_learner=kw.pop("q", oq()), treatment_learner=LR()), cross_fitting=CrossFitting(n_folds=5, fold_evaluation=kw.pop("fe", True)), runtime=Runtime(**rt))
def val(r): k = list(r.keys())[0]; return r[k].psi, r[k].std_error
base_r = sstudy(df).estimate(LearnedRuleValue(), method=m())
b = val(base_r); print("base", b)
def cmp(label, r):
    v = val(r); print(f"{label:34s} dpsi={v[0]-b[0]:+.2e} dse={v[1]-b[1]:+.2e}")
#cmp("repeat same seed", sstudy(df).estimate(LearnedRuleValue(), method=m()))
#cmp("column order", sstudy(df[["Y", "W2", "A", "W1"]]).estimate(LearnedRuleValue(), method=m()))
#cmp("adjustment order", sstudy(df, adj=("W2", "W1")).estimate(LearnedRuleValue(), method=m()))
d2 = df.copy(); d2["A"] = 1 - d2["A"]; cmp("arm relabel (A->1-A)", sstudy(d2).estimate(LearnedRuleValue(), method=m()))
d3 = df.copy(); d3["A"] = np.where(df.A == 1, "b", "a"); cmp("string arms", sstudy(d3).estimate(LearnedRuleValue(), method=m()))
d4 = df.copy(); d4.index = [f"r{i}" for i in range(len(df))]; cmp("string index", sstudy(d4).estimate(LearnedRuleValue(), method=m()))
d5 = df.copy(); d5[["W1","W2"]] = d5[["W1","W2"]].astype("float32"); cmp("float32 covariates", sstudy(d5).estimate(LearnedRuleValue(), method=m()))
d6 = df.copy(); d6["W1"] = 10*d6.W1 + 3; cmp("covariate affine (asymptotic)", sstudy(d6).estimate(LearnedRuleValue(), method=m()))
#cmp("n_jobs=4", sstudy(df).estimate(LearnedRuleValue(), method=m(rt=dict(n_jobs=4))))
#cmp("keep_learners=True", sstudy(df).estimate(LearnedRuleValue(), method=m(rt=dict(keep_learners=True))))
# engine path
eng = TMLE(outcome_learner=oq(), treatment_learner=LR(), learned_rule=LearnedRule(), cv_evaluation=True, n_folds=5, random_state=9).fit(df, outcome="Y", treatment="A", covariates=["W1", "W2"])
print("engine type", type(eng))
try: cmp("engine TMLE(learned_rule=)", eng.single())
except Exception as e: print("engine", type(e).__name__, e)
# contrast: study vs engine
c1 = sstudy(df).estimate(LearnedRuleContrast(against=(Static(1),)), method=m())
c2 = TMLE(outcome_learner=oq(), treatment_learner=LR(), learned_rule=LearnedRule(), interventions=[Static(1)], cv_evaluation=True, n_folds=5, random_state=9).fit(df, outcome="Y", treatment="A", covariates=["W1", "W2"]).single()
for k in c1.keys(): print("contrast", k, c1[k].psi - c2[k].psi, c1[k].std_error - c2[k].std_error)
# save/load, summary, to_frame
with tempfile.TemporaryDirectory() as t:
    p = os.path.join(t, "r.clv"); base_r.save(p); lr = cleverly.load(p)
    print("save/load", val(lr)[0] - b[0], type(lr.extra.get("learned_rule")).__name__, lr.extra["learned_rule"] == base_r.extra["learned_rule"])
    try: print("loaded summary ok", len(str(lr.summary())) > 0)
    except Exception as e: print("loaded summary", type(e).__name__, e)
fr = base_r.to_frame(); print(fr.T.head(12)); print("to_frame psi matches", float(fr["estimate"].iloc[0]) - b[0] if "estimate" in fr else fr.columns.tolist())
print(repr(base_r)[:300])
print(base_r.extra["learned_rule"])
