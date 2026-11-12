# Rev 2 pilot for rows/Fix-8/plan.md. Run from /home/user/cleverly-tmle with its .venv python and one BLAS thread;
# arguments are read from sys.argv as the first lines of the script show.
# It writes per-draw CSVs under /tmp/claude-0/fix8-plan; create that directory first.
# Part A necessity redesign: misspecified initial Q (omits a confounding W1^2 term), heavy noise,
# correct g; read EY1 under one-step scaled_var with the threshold multiplied by K.
import warnings, sys, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
import cleverly.fluctuation._score as S
from cleverly.estimators import TMLE
orig = S.rule_thresholds
K = float(sys.argv[1]); R = int(sys.argv[2]); seed0 = int(sys.argv[3]); sig = float(sys.argv[4]); qmode = sys.argv[5]
S.rule_thresholds = lambda c, st, s: K * orig(c, st, s)
def expit(x): return 1/(1+np.exp(-x))
rows = []
for rep in range(R):
    r = np.random.default_rng(seed0 + rep); n = 2000
    W1 = r.normal(size=n); W2 = r.normal(size=n); Q2 = W1**2 - 1
    A = r.binomial(1, expit(0.2 + 0.5*W1 - 0.3*W2 + 0.5*Q2).clip(0.03, 0.97))
    Y = W1 + 0.5*W2 + 1.0*Q2 + 0.1*A + sig*r.normal(size=n)
    fr = pd.DataFrame(dict(W1=W1, W2=W2, Q2=Q2, A=A, Y=Y))
    ql = make_pipeline(ColumnTransformer([("k", "passthrough", [0, 1, 2])]), LinearRegression()) if qmode == "wrong" else LinearRegression()
    fit = TMLE(outcome_learner=ql, treatment_learner=LogisticRegression(C=1e6, max_iter=2000), cross_fit=False,
               simultaneous=False, random_state=0, max_iter=200, estimands=("ey1",), targeting="one_step",
               stopping="scaled_var").fit(fr, outcome="Y", treatment="A", covariates=["W1", "W2", "Q2"]).single()
    e = fit.estimates["ey1"]; se = float(e.std_error); s = float(e.score); p = float(e.psi)
    rows.append(dict(b=s/se, err=(p-0.1)/se, se=se, psi=p, cv=abs(p-0.1) <= 1.96*se, covw=abs(p-0.1) <= 1.96*se+abs(s)))
d = pd.DataFrame(rows)
d.to_csv(f"/tmp/claude-0/fix8-plan/nec_arm_K{K}_s{sig}_{qmode}_{seed0}.csv", index=False)
print(f"K={K} sig={sig} q={qmode} R={R} cov={d.cv.mean():.4f} covw={d.covw.mean():.4f} mean_b={d.b.mean():.4f} "
      f"mean_absb={d.b.abs().mean():.4f} sd_b={d.b.std():.4f} bias_se={d.err.mean():.4f} sd_err={d.err.std():.4f} "
      f"sd_psi/mean_se={d.psi.std()/d.se.mean():.4f} corr={np.corrcoef(d.b, d.err)[0,1]:.3f}")
