# Does a K-times threshold make the plain interval under-cover on L2 (correct Q) vs a wrong Q?
import warnings, sys, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly.fluctuation._score as S
from cleverly.estimators import TMLE
orig = S.rule_thresholds
K = float(sys.argv[1]); R = int(sys.argv[2]); wrong = sys.argv[3] == "wrong"
def patched(c, stop, stopping): return K * orig(c, stop, stopping)
S.rule_thresholds = patched
import importlib
for mod in list(sys.modules.values()):
    if mod is not None and getattr(mod, "__name__", "").startswith("cleverly") and getattr(mod, "rule_thresholds", None) is orig:
        mod.rule_thresholds = patched
def expit(x): return 1/(1+np.exp(-x))
rows = []
for rep in range(R):
    r = np.random.default_rng(7000 + rep); n = 2000
    W1 = r.normal(size=n); W2 = r.normal(size=n)
    A = r.binomial(1, expit(0.4*W1 - 0.3*W2))
    Y = 4*W1 + 0.5*W2 + 0.1*A + r.normal(size=n)
    fr = pd.DataFrame(dict(W1=W1, W2=W2, A=A, Y=Y))
    cov = ["W2"] if wrong else ["W1", "W2"]
    # wrong Q: outcome regression on (A, W2) only, via a column selector
    from sklearn.compose import ColumnTransformer
    from sklearn.pipeline import make_pipeline
    ql = make_pipeline(ColumnTransformer([("k", "passthrough", [0, 2])]), LinearRegression()) if wrong else LinearRegression()
    res = TMLE(outcome_learner=ql, treatment_learner=LogisticRegression(C=1e6, max_iter=2000), cross_fit=False,
               simultaneous=False, random_state=0, max_iter=200, estimands=("ate", "ey1"), targeting="one_step",
               stopping="scaled_var").fit(fr, outcome="Y", treatment="A", covariates=["W1", "W2"]).single()
    for est, tv in (("ate", 0.1), ("ey1", 0.1)):
        e = res.estimates[est]; se = float(e.std_error); s = float(e.score); p = float(e.psi)
        rows.append(dict(est=est, b=s/se, err=(p-tv)/se, cv=abs(p-tv) <= 1.96*se, covw=abs(p-tv) <= 1.96*se+abs(s)))
d = pd.DataFrame(rows); g = d.groupby("est")
print(f"K={K} R={R} wrong={wrong}")
print(pd.DataFrame(dict(cov=g.cv.mean(), covw=g.covw.mean(), mean_b=g.b.mean(), mean_absb=g.b.apply(lambda x: x.abs().mean()), bias=g.err.mean(), sd=g.err.std(), corr_b_err=g.apply(lambda x: np.corrcoef(x.b, x.err)[0,1]))).round(4).to_string())
