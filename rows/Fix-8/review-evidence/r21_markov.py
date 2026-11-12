# Rev 2 pilot for rows/Fix-8/plan.md. Run from /home/user/cleverly-tmle with its .venv python and one BLAS thread;
# arguments are read from sys.argv as the first lines of the script show.
# It writes per-draw CSVs under /tmp/claude-0/fix8-review; create that directory first.
# Usage: markov_order_pilot.py <draws> <seed> <LF1|LF2|LF1b|LF2b> <n> <orders, e.g. 1,2,0,full>
# Part F law: W ~ U(0,1), four nodes; L_t and Y linear-probability (LinearRegression is correct for
# every iterated regression on the order-1 window), logistic A_t and C_t on the window.
import warnings, sys, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from sklearn.base import clone
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import LTMLE, LongitudinalData
R = int(sys.argv[1]); seed0 = int(sys.argv[2]); law = sys.argv[3]; N = int(sys.argv[4]); KS = sys.argv[5].split(",")
def expit(x): return 1/(1+np.exp(-x))
T = 4
def pL(W, Lp, Ap): return 0.15 + 0.3*W + 0.3*Lp - 0.1*Ap
def pY(W, L4, L3, A4, A3):
    lag = 1.0
    return 0.15 + 0.15*W + 0.15*L4 + 0.35*L3 - 0.05*A4 - 0.05*A3
def draw(n, rng):
    W = rng.uniform(size=n); cols = {"W": W}
    Lp = np.zeros(n); Ap = np.zeros(n); alive = np.ones(n, bool); Ls = []; As = []
    for t in range(1, T+1):
        L = rng.binomial(1, pL(W, Lp, Ap)).astype(float)
        if law == "LF1":
            A = rng.binomial(1, expit(-0.6 + 0.4*W - 0.5*L + 0.3*Ap + 1.5*Lp)).astype(float)
        elif law == "LF1b":  # milder weights on both static paths: strong treatment persistence
            A = rng.binomial(1, expit(-1.0 + 0.4*W - 0.5*L + 2.0*Ap + 1.5*Lp)).astype(float)
        elif law == "LF2b":
            A = rng.binomial(1, expit(-1.0 + 0.4*W - 0.5*L + 2.0*Ap)).astype(float)
        else:  # LF2: mechanisms read W, L_t and A_{t-1} only (an order-0 window)
            A = rng.binomial(1, expit(-0.1 + 0.4*W - 0.5*L + 0.3*Ap)).astype(float)
        C = rng.binomial(1, expit(2.8 + 0.3*W - 0.4*L)).astype(float)
        Lc = L.copy(); Ac = A.copy(); Cc = C.copy()
        Lc[~alive] = np.nan; Ac[~alive] = np.nan; Cc[~alive] = np.nan
        cols[f"L{t}"] = Lc; cols[f"A{t}"] = Ac; cols[f"C{t}"] = Cc
        alive = alive & (C == 1); Ls.append(L); As.append(A); Lp, Ap = L, A
    Y = rng.binomial(1, pY(W, Ls[3], Ls[2], As[3], As[2])).astype(float); Y[~alive] = np.nan
    cols["Y"] = Y
    return pd.DataFrame(cols)
def truth(a):
    W = 0.5; p = 0.15 + 0.3*W  # E[L1 | W] (A_0 = 0, L_0 = 0)
    ps = [p]
    for t in range(2, T+1):
        p = 0.15 + 0.3*W + 0.3*p - 0.1*a; ps.append(p)
    return 0.15 + 0.15*W + 0.15*ps[3] + 0.35*ps[2] - 0.05*a - 0.05*a
TR = {"ey_regimen[always]": truth(1), "ate_regimen[always vs never]": truth(1) - truth(0)}
logit = LogisticRegression(C=np.inf, max_iter=2000)
def fit(fr, k):
    data = LongitudinalData.from_frame(fr, outcome="Y", treatment=[f"A{t}" for t in range(1, T+1)], baseline=["W"],
                                       time_varying=[[f"L{t}"] for t in range(1, T+1)], censoring=[f"C{t}" for t in range(1, T+1)])
    if k != "full":
        data = data.with_markov_order(int(k))
    return LTMLE({"never": 0, "always": 1}, reference="never", outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(),
                 treatment_learner=clone(logit), censoring_learner=clone(logit), n_folds=1, simultaneous=False,
                 g_bounds=(1e-8, 1.0), max_iter=100, tol=1e-10, random_state=0).fit(data)
rows = []
for rep in range(R):
    fr = draw(N, np.random.default_rng(seed0 + rep))
    for k in KS:
        f = fit(fr, k)
        for nm, tv in TR.items():
            e = f.estimates[nm]; se = float(e.std_error); p = float(e.psi)
            rows.append(dict(law=law, n=N, k=k, rep=rep, est=nm[:3], psi=p, se=se, err=p - tv, cv=abs(p - tv) <= 1.96*se))
d = pd.DataFrame(rows); d.to_csv(f"/tmp/claude-0/fix8-review/mkF_{law}_{N}_{sys.argv[5].replace(",","")}_{seed0}.csv", index=False)
print(TR)
