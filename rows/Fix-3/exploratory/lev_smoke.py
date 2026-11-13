"""Rev 3 (finding B4): design smoke of the leverage pair, 400 fits per arm (the runs used R = 400), on the boundary law
(tests.studies.stratified_law, a diagnosis law; not a held-out law).  Random-forest outcome
learner (200 trees, min_samples_leaf=5), correct logistic treatment model, plain stratified
TMLE; arm "cf" cross-fits with ten folds, arm "in" fits in sample.  Seeds 770000 + r, disjoint
from every other exploratory stream.  Records est, se, truth for ey[1][V=2] and ate[V=2].
Usage (from cleverly-tmle, PYTHONPATH=.:<this dir>): python lev_smoke.py <arm> <R> <out.parquet>"""
import sys, warnings, numpy as np, pandas as pd
from joblib import Parallel, delayed

NAMES = ["ey[1][V=2]", "ate[V=2]"]

def one(arm, seed):
    warnings.filterwarnings("ignore")
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from cleverly.estimators import TMLE
    from tests.studies import stratified_law as law
    f = law.sample(2000, seed)
    r = TMLE(outcome_learner=RandomForestClassifier(n_estimators=200, min_samples_leaf=5, random_state=0, n_jobs=1),
             treatment_learner=LogisticRegression(C=1e6, max_iter=2000),
             cross_fit=(arm == "cf"), n_folds=10, estimands=("ey", "ate"), simultaneous=False,
             max_iter=100, tol=1e-10, random_state=0).fit(
        f, outcome="Y", treatment="A", covariates=["W", "V"], strata=["V"]).single()
    return [dict(arm=arm, seed=seed, name=nm, est=r[nm].psi, se=r[nm].plugin_std_error,
                 truth=law.truth(nm)) for nm in NAMES]

if __name__ == "__main__":
    arm, R, path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    import lev_smoke
    res = Parallel(n_jobs=4)(delayed(lev_smoke.one)(arm, 770000 + s) for s in range(R))
    pd.DataFrame([x for r in res for x in r]).to_parquet(path)
    print("done", arm, R)
