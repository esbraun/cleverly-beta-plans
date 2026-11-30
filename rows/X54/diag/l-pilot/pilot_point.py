"""Pilot: ATT, ATC, rr, or of in-sample known and stacked estimated TMLE on a treated-share law."""
import sys, time, warnings, math
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.special import expit
from scipy import stats
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly.inference.cluster import influence_variance
from tests.studies import clustered_unequal_laws as laws

C, M, DELTA, GAMMA, V_G, V_Y = 3.0, 0.0, 1.0, -3.0, 0.8, 0.5   # unequal_arms + cluster covariate V
def draw(J, rng, sizes=None):
    n_j = rng.integers(2, 19, size=J) if sizes is None else np.full(J, sizes)
    cl = np.repeat(np.arange(J), n_j); n = cl.size
    w1, w2 = rng.normal(size=n), rng.normal(size=n)
    w3 = rng.normal(size=J)[cl]; v = rng.normal(size=J)[cl]
    g = expit(0.3*w1 + 0.6*w2 + V_G*v)
    a = rng.binomial(1, g).astype(float)
    s = laws.size_score(n_j[cl])
    lo = -0.4 + 0.8*a + 0.5*w1 + 0.3*w2 + C*w3 + M*a*w3 + DELTA*s + GAMMA*a*s + V_Y*v
    y = rng.binomial(1, expit(lo)).astype(float)
    return pd.DataFrame(dict(Y=y, A=a, W1=w1, W2=w2, V=v, cluster=cl, g1=g, g0=1-g))

def truth(rng):
    J = 400_000
    n_j = rng.integers(2, 19, size=J); cl = np.repeat(np.arange(J), n_j); n = cl.size
    w1, w2, v = rng.normal(size=n), rng.normal(size=n), rng.normal(size=J)[cl]
    g = expit(0.3*w1 + 0.6*w2 + V_G*v); s = laws.size_score(n_j[cl])
    x, wt = np.polynomial.hermite_e.hermegauss(60); wt = wt/wt.sum()
    def m(a):
        base = -0.4 + 0.8*a + 0.5*w1 + 0.3*w2 + DELTA*s + GAMMA*a*s + V_Y*v
        return sum(wi*expit(base + (C+M*a)*xi) for xi, wi in zip(x, wt))
    m1, m0 = m(1.0), m(0.0)
    ey1, ey0 = m1.mean(), m0.mean()
    return dict(att=np.sum(g*(m1-m0))/g.sum(), atc=np.sum((1-g)*(m1-m0))/(1-g).sum(),
                rr=ey1/ey0, **{"or": (ey1/(1-ey1))/(ey0/(1-ey0))}, ey1=ey1, ey0=ey0)

def fit(kind, f, J):
    roles = dict(outcome="Y", treatment="A", covariates=["W1","W2","V"], id="cluster")
    s = dict(outcome_learner=LogisticRegression(C=1e6, max_iter=1000), treatment_learner=GLM(family="binomial"),
             estimands=("att","atc","rr","or","ate"), simultaneous=False, max_iter=100, tol=1e-10, random_state=0,
             targeting_scheme="pooled", stratify_folds="none")
    if kind == "in_sample_known":
        roles["treatment_probabilities"] = {1.0: "g1", 0.0: "g0"}; s.update(cross_fit=False, g_bounds=(1e-9, 1-1e-9))
    else:
        s.update(cross_fit=True, n_folds=min(5, J), g_bounds="auto")
    return TMLE(**s).fit(f, **roles).single()

if __name__ == "__main__":
    shard, R = int(sys.argv[1]), int(sys.argv[2])
    tr = truth(np.random.default_rng(99))
    print("truth", {k: round(v, 4) for k, v in tr.items()}, flush=True)
    rows = []
    t0 = time.process_time()
    for J in (6, 8, 10):
        for r in range(R):
            rng = np.random.default_rng([2026_1129, shard, J, r])
            f = draw(J, rng)
            for kind in ("in_sample_known", "stacked_estimated"):
                try:
                    res = fit(kind, f, J)
                except Exception as e:
                    rows.append(dict(J=J, kind=kind, est="lost", r=r)); continue
                for name in ("att","atc","rr","or"):
                    e = res[name]
                    ratio = name in ("rr","or")
                    psi = e.log_psi if ratio else e.psi
                    t = math.log(tr[name]) if ratio else tr[name]
                    se = float(e.plugin_std_error); iid = float(np.sqrt(influence_variance(e.influence_curve)))
                    q = stats.t.ppf(0.975, J-2)
                    rows.append(dict(J=J, kind=kind, est=name, r=r, psi=psi, truth=t, se=se, iid=iid,
                                     shown=int(e.supplies_inference), cover=int(abs(psi-t) <= q*se), status=e.inference))
    pd.DataFrame(rows).to_csv(f"/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l/pilot_point_{shard}.csv", index=False)
    print("cpu", time.process_time()-t0, flush=True)
