"""C2 Monte Carlo smoke: oracle outcome regression (remainder zero whatever g), logistic pooled-hazard
density. 200 reps at n=2000. Alarm rule (plan s2): coverage < 0.90 or |bias| > 4 MCSE and > 0.1 SD."""
import warnings, json, sys, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from scipy import integrate
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LogisticRegression
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE
from common import law
sys.path.insert(0, "/home/user/cleverly-tmle"); from tests.studies.dose_response import hazard_learner
class OracleQ(ClassifierMixin, BaseEstimator):
    def fit(self, X, y, sample_weight=None): self.classes_ = np.array([0.0, 1.0]); return self
    def predict_proba(self, X):
        X = np.asarray(X); p = 1/(1+np.exp(-(-0.5+0.6*np.sin(X[:,0])+0.5*X[:,1]-0.4*X[:,2])))
        return np.column_stack([1-p, p])
C = DoseResponse(doses=[1.0, 2.5, 4.0], bandwidths=[0.8, 1.2], support=(0.5, 4.5))
rng = np.random.default_rng(99); W1 = rng.normal(size=400000); W2 = rng.binomial(1, .4, 400000)
def truth(mask):
    def theta(a): return (1/(1+np.exp(-(-0.5+0.6*np.sin(a)+0.5*W1[mask]-0.4*W2[mask])))).mean()
    return {(h,a0): integrate.quad(lambda a: C.weight(h,a0,np.array([a]))[0]*theta(a), max(a0-h,.5), min(a0+h,4.5), limit=200)[0] for h in C.bandwidths for a0 in C.doses}
T = {"all": truth(np.ones(W1.size, bool)), "0": truth(W2==0), "1": truth(W2==1)}
mode = sys.argv[1]; reps = int(sys.argv[2]); out = open(f"smoke_{mode}.jsonl", "a")
for rep in range(reps):
    f = law(2000, 1000+rep)
    e = DoseResponseTMLE(C, outcome_learner=OracleQ(), treatment_learner=hazard_learner(2) if "sieve" in mode else LogisticRegression(max_iter=5000), density_bins=None if "sieve" in mode else 10, random_state=rep)
    try:
        r = e.fit(f, outcome="Y", treatment="A", covariates=["W1","W2"], **({"strata": ["W2"]} if "strata" in mode else {}))
    except Exception as x:
        out.write(json.dumps({"rep": rep, "error": repr(x)[:300]})+"\n"); out.flush(); continue
    fr = r.to_frame(); rows = []
    for _, row in fr.iterrows():
        s = "all"
        if "[W2=" in row.estimand: s = "0" if "W2=0" in row.estimand else "1"
        rows.append(dict(name=row.estimand, psi=row.psi, se=row.std_err, lo=row.ci_lower, hi=row.ci_upper, blo=row.band_lower, bhi=row.band_upper, truth=T[s][(row.bandwidth,row.dose)], support=row.support, kish=row.kish))
    out.write(json.dumps({"rep": rep, "rows": rows})+"\n"); out.flush()
