# Rev 2 pilot for rows/Fix-8/plan.md. Run from /home/user/cleverly-tmle with its .venv python and one BLAS thread;
# arguments are read from sys.argv as the first lines of the script show.
# It writes per-draw CSVs under /tmp/claude-0/fix8-plan; create that directory first.
# Part E law: W ~ U(0,1); L2 and Y linear-probability (so LinearRegression is correct at every
# iterated regression), logistic treatment and censoring (LogisticRegression correct).
import warnings, sys, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import LTMLE, SDR
R = int(sys.argv[1]); seed0 = int(sys.argv[2]); a1 = float(sys.argv[3]); a2 = float(sys.argv[4]); bw = float(sys.argv[5]); TQ = float(sys.argv[6])
class DropFirst(BaseEstimator, RegressorMixin):
    """Linear regression without the first column (W): wrong at both nodes, error largest at low W."""
    def fit(self, X, y, sample_weight=None):
        X = np.asarray(X, float)
        if X.shape[1] < 2:
            self.c_ = float(np.average(y, weights=sample_weight)); self.m_ = None; return self
        self.m_ = LinearRegression().fit(X[:, 1:], y, sample_weight=sample_weight); return self
    def predict(self, X):
        X = np.asarray(X, float)
        return np.full(len(X), self.c_) if self.m_ is None else self.m_.predict(X[:, 1:])
def expit(x): return 1/(1+np.exp(-x))
def draw(n, rng):
    W = rng.uniform(size=n)
    A1 = rng.binomial(1, expit(a1 + 4*W)); C1 = rng.binomial(1, expit(2.5 + 0.5*W))
    L2 = rng.binomial(1, 0.2 + 0.3*W + 0.2*A1)
    A2 = rng.binomial(1, expit(a2 + 3*W + 0.5*L2 + 0.5*A1)); C2 = rng.binomial(1, expit(2.5 + 0.5*W))
    Y = rng.binomial(1, 0.05 + bw*W + 0.15*L2 + 0.05*A1 + 0.1*A2).astype(float)
    fr = pd.DataFrame(dict(W=W, A1=A1.astype(float), C1=C1.astype(float), L2=L2.astype(float), A2=A2.astype(float), C2=C2.astype(float), Y=Y))
    fr.loc[fr.C1 == 0, ["L2", "A2", "C2", "Y"]] = np.nan
    fr.loc[fr.C2 == 0, ["Y"]] = np.nan
    return fr
# always: Q2 = 0.2 + bw W + 0.15 L2; E[L2|W,A1=1] = 0.4 + 0.3 W
TRUTH = 0.2 + 0.15*0.4 + (bw + 0.15*0.3)*0.5
logit = LogisticRegression(C=np.inf, max_iter=2000)
def fit(cls, fr, q, trim):
    extra = dict(max_iter=100, tol=1e-10) if cls is LTMLE else {}
    return cls({"always": 1}, outcome_learner=clone(q), pseudo_learner=clone(q), treatment_learner=clone(logit),
               censoring_learner=clone(logit), n_folds=1, simultaneous=False,
               random_state=0, ratio_trim=trim, g_bounds=(1e-8, 1.0), **extra).fit(fr, outcome="Y", treatment=["A1", "A2"], baseline=["W"],
               time_varying=[[], ["L2"]], censoring=["C1", "C2"])
rows = []
for rep in range(R):
    fr = draw(2000, np.random.default_rng(seed0 + rep))
    for cls in (LTMLE, SDR):
        for qn, q in (("right", LinearRegression()), ("wrong", DropFirst())):
            for trim in (None, TQ):
                f = fit(cls, fr, q, trim); e = f.estimates["ey_regimen[always]"]
                rows.append(dict(est=cls.__name__, q=qn, trim=trim or 0, psi=float(e.psi), se=float(e.plugin_std_error if trim else e.std_error)))
d = pd.DataFrame(rows); d.to_csv(f"/tmp/claude-0/fix8-plan/trim_{a1}_{a2}_{bw}_{TQ}_{seed0}.csv", index=False)
g = d.groupby(["est", "q", "trim"])
out = pd.DataFrame(dict(bias=g.psi.mean() - TRUTH, sd=g.psi.std(), mean_se=g.se.mean()))
out["std_bias"] = out.bias / out.sd; out["se_ratio"] = out.mean_se / out.sd
print(f"a1={a1} a2={a2} R={R} truth={TRUTH}"); print(out.round(4).to_string())
