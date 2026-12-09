import warnings, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
import cleverly
from cleverly import CausalStudy, LearnedRuleValue, PointTreatment, CrossFitting, ModelSpec, Runtime, TMLEMethod
from cleverly.datasets import make_treatment_rules

def frame(n=2000, seed=7):
    f, t = make_treatment_rules(n=n, seed=seed); return f, t

def oq(): return make_pipeline(PolynomialFeatures(2, interaction_only=True, include_bias=False), LogisticRegression(C=1e6, max_iter=5000))
def og(): return LogisticRegression(C=1e6, max_iter=1000)

def method(n_folds=10, fold_evaluation=True, enabled=True, seed=13, **kw):
    cf = CrossFitting(n_folds=n_folds, fold_evaluation=fold_evaluation, **kw) if enabled else CrossFitting(enabled=False)
    return TMLEMethod(models=ModelSpec(outcome_learner=oq(), treatment_learner=og()), cross_fitting=cf, runtime=Runtime(random_state=seed, n_jobs=1))

DESIGN = dict(outcome="home_30", treatment="offer", adjustment=("need", "lives_alone"))
def study(f, **kw):
    d = dict(DESIGN); d.update(kw)
    return CausalStudy(f, design=PointTreatment(**d))

def expit(x): return 1/(1+np.exp(-x))
def synth(n=2000, seed=0, arms=2, blip=1.0, continuous=False, clusters=None, extra=0):
    """W1,W2 ~ N(0,1); A ~ multinomial logit on W; Y binary with blip*W1 per arm."""
    rng = np.random.default_rng(seed)
    W1, W2 = rng.normal(size=n), rng.normal(size=n)
    if arms == 2:
        g1 = expit(0.4*W1 - 0.3*W2); A = rng.binomial(1, g1).astype(float)
    else:
        lin = np.stack([0.3*k*W2 for k in range(arms)], 1); p = np.exp(lin); p /= p.sum(1, keepdims=True)
        A = np.array([rng.choice(arms, p=pp) for pp in p]).astype(float)
    def q(a): return expit(-0.2 + 0.5*W2 + blip*(a==1)*W1 + 0.3*(a==2)*(W1 - 0.5))
    Y = rng.binomial(1, q(A)).astype(float)
    if continuous: Y = q(A) + rng.normal(scale=0.1, size=n)
    df = pd.DataFrame({"W1": W1, "W2": W2, "A": A, "Y": Y})
    for j in range(extra): df[f"X{j}"] = rng.normal(size=n)
    if clusters: df["cid"] = np.repeat(np.arange(clusters), int(np.ceil(n/clusters)))[:n]
    qs = np.stack([q(a) for a in range(arms)], 1)
    truth = dict(opt=qs.max(1).mean(), ey=[qs[:, a].mean() for a in range(arms)])
    return df, truth

def smethod(n_folds=5, fold_evaluation=True, enabled=True, seed=1, q=None, g=None, n_jobs=1, **kw):
    from sklearn.linear_model import LogisticRegression
    cf = CrossFitting(n_folds=n_folds, fold_evaluation=fold_evaluation, **kw) if enabled else CrossFitting(enabled=False)
    return TMLEMethod(models=ModelSpec(outcome_learner=q if q is not None else oq(), treatment_learner=g if g is not None else LogisticRegression(max_iter=1000)), cross_fitting=cf, runtime=Runtime(random_state=seed, n_jobs=n_jobs))
def sstudy(df, adj=("W1", "W2"), **kw):
    return CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj, **kw))
def labels(r):
    return {k: (r[k].support.label, r[k].support.row) for k in r.keys()}
