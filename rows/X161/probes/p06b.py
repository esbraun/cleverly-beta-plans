import warnings; warnings.simplefilter("ignore")
from base import *
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
df, _ = synth(n=1500, seed=21)
def q(): return make_pipeline(PolynomialFeatures(2, interaction_only=True, include_bias=False), StandardScaler(), LogisticRegression(C=1e6, max_iter=20000, tol=1e-12))
def m(): return TMLEMethod(models=ModelSpec(outcome_learner=q(), treatment_learner=LogisticRegression(C=1e6, max_iter=5000, tol=1e-12)), cross_fitting=CrossFitting(n_folds=5, fold_evaluation=True), runtime=Runtime(random_state=9))
def v(d): r = sstudy(d).estimate(LearnedRuleValue(), method=m()); k=list(r.keys())[0]; return r[k].psi, r.nuisance.regimes.values[:,1,0]
b, rb = v(df)
d2 = df.copy(); d2["A"] = 1 - d2.A; x, rx = v(d2); print("relabel", x-b, "rule rows differ", (rx != (1-rb)).sum() if False else None)
d6 = df.copy(); d6["W1"] = 10*d6.W1+3; y, ry = v(d6); print("affine", y-b, "rule rows differ", (ry != rb).sum())
