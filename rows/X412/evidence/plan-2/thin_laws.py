"Coverage of the two thin-fold laws of the screen, yes/no outcome. 400 data sets each."
import warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from multiprocessing import Pool
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
LR = lambda: LogisticRegression(C=1e6, max_iter=500)
def one(z):
    k, i = z; r = np.random.default_rng([412, i]); n = 80 if k == "eval" else 400; x = r.normal(size=n); a = r.binomial(1, .5 if k == "eval" else .2, n)
    y = r.binomial(1, .5 if k == "eval" else np.where(a, .4, .3), n); nm, t = ("ey1", .5) if k == "eval" else ("ey1", .4)
    kw = dict(n_folds=20, cv_evaluation=True) if k == "eval" else dict(n_folds=10, targeting_scheme="fold")
    try: e = TMLE(cross_fit=True, estimands=(nm,), outcome_learner=LR(), treatment_learner=LR(), random_state=1, **kw).fit(pd.DataFrame(dict(X=x, A=a, Y=y.astype(float))), outcome="Y", treatment="A", covariates=["X"]).single()[nm]
    except Exception as x: return type(x).__name__+": "+str(x)[:120]
    return "withheld" if not e.supplies_inference else bool(e.ci[0] <= t <= e.ci[1])
if __name__ == "__main__":
    with Pool(4) as p:
        for k in ("eval", "fold"):
            o = p.map(one, [(k, i) for i in range(400)], chunksize=10); s = [v for v in o if isinstance(v, bool)]; b = [v for v in o if not isinstance(v, bool)]
            print(k, "shown", len(s), "covers", round(np.mean(s), 3) if s else None, {v: b.count(v) for v in set(b)}, flush=True)
