import numpy as np
import pandas as pd
from cleverly.estimators import AdaptiveIPTW
from cleverly.interventions import Stochastic,Rule,Static
from tests.studies import adaptive_iptw_laws as laws
from sklearn.linear_model import LogisticRegression, LinearRegression

def case(mode, form, i=4, n=4000, **extra):
    rng = np.random.default_rng([3533, n, i])
    S = rng.binomial(1, 0.05, n)
    A = rng.binomial(1, 0.1, n)
    Y = rng.binomial(1, np.where(S, 0.1, 0.2))
    X = rng.normal(size=n)
    g = np.tile([0.9, 0.1], (n, 1))
    opts = dict(
        random_state=i,
        cross_fit=True,
        n_folds=5,
        form=form,
        simultaneous=False,
        reduced_outcome_learner=laws.DesignBasisGLM(1),
    )
    kw = dict(treatment_probabilities=g)
    rule = Rule(lambda w: np.asarray(w["S"]).astype(int), name="d", rule_kind="known")
    if mode == "none":
        rule = Rule(lambda w: np.zeros(len(w)), name="d", rule_kind="known")
    if mode == "empty":
        S[A == 1] = 0
    if mode == "constant":
        Y[A == 1] = 0
    if mode == "cluster":
        kw.update(id="id")
    if mode == "strata":
        kw.update(strata=["Z"])
    if mode == "cap":
        opts.update(max_iter=1, tol=1e-13)
    if mode == "sample":
        opts.update(cross_fit=False, n_folds=1)
    if mode == "even":
        opts.update(repeats=2)
    if mode == "ten":
        opts.update(n_folds=10)
    if mode == "bound":
        opts.update(g_bounds=(0.2, 0.8))
    if mode == "stochastic":

        def density(w):
            p = np.where(np.asarray(w["S"]), 0.9, 0.01)
            return np.column_stack([1 - p, p])

        rule = Stochastic(density, name="s", density_kind="known")
    w = np.where((A == 1) & (S == 1), 0.0, 1.0)
    if mode in ("weight", "scaled"):
        kw.update(weights="w", mechanism_law="target")
        if mode == "scaled":
            w *= 100
    f = pd.DataFrame(
        dict(Y=Y, A=A, S=S, X=X, id=np.arange(n) // 4, w=w, Z=(X > 0).astype(int))
    )
    if mode=="continuous":
        f.Y=f.Y+.01*X
        opts["reduced_outcome_learner"]=LinearRegression()
    if mode=="disjoint":
        rule=Static(1,name="d")
    if mode=="missing":
        f["seen"]=(np.arange(n)%7!=0).astype(int)
        f["Y"]=f.Y.where(f.seen==1)
        kw.update(delta="seen")
        opts.update(missingness_learner=LogisticRegression())
    if mode=="estimated":
        kw.clear()
        opts.update(treatment_learner=LogisticRegression())
    if mode=="estimated_weights":
        kw.update(weights="w",weights_estimated=True,mechanism_law="target")
    opts.update(extra)
    est = AdaptiveIPTW(interventions=[Static(0, name="never"), rule], **opts)
    result = est.fit(
        f,
        outcome="Y",
        treatment="A",
        covariates=["S", "X"] + (["Z"] if mode == "strata" else []),
        **kw,
    ).single()

    return result
