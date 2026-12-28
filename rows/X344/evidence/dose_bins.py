"""X344: the drift of the dose-shift bound as the density gains bins, in SE.

PYTHONPATH=<cleverly-tmle> python dose_bins.py OUT.csv N STEP DRAWS
A dose on 3 * STEP + 1 equal atoms of [0, 3], independent of two binary covariates and uniform, and
P(Y = 1) = expit(-.6 + .4 a + .5 W1 - .4 W2). Both nuisances are correct main-terms logistic models:
the density one holds a free baseline over the bins, the outcome one the atoms' indicators.
`drift` as in dose_drift.py.
"""
import os, sys, time, warnings
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
warnings.filterwarnings("ignore")
from multiprocessing import Pool
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.sensitivity import omitted_variable as ov

OUT, N, STEP, DRAWS = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
J = 3 * STEP + 1
DOSE = np.linspace(0, 3, J)
MOVE = np.array([k + STEP if k + STEP < J else k for k in range(J)])
ALPHA = np.bincount(MOVE, minlength=J).astype(float)
PW = {(a, b): (.5 if a else .5) * (.4 if b else .6) for a in (0, 1) for b in (0, 1)}
def risk(k, w1, w2): return expit(-.6 + .4 * DOSE[k] + .5 * w1 - .4 * w2)
k = np.arange(J)
PSI = sum(p * risk(MOVE, *w).mean() for w, p in PW.items()); NAT = sum(p * risk(k, *w).mean() for w, p in PW.items())
S2 = sum(p * (risk(k, *w) * (1 - risk(k, *w))).mean() for w, p in PW.items()); NU2 = (ALPHA ** 2).mean()

def one(seed):
    rng = np.random.default_rng([3443, seed, N, J])
    w1, w2, a = rng.binomial(1, .5, N), rng.binomial(1, .4, N), rng.integers(J, size=N)
    q = risk(a, w1, w2); y = rng.binomial(1, q)
    f = pd.DataFrame(dict(W1=w1.astype(float), W2=w2.astype(float), A=DOSE[a], Y=y.astype(float)))
    lr = lambda: LogisticRegression(C=1e8, max_iter=2000, solver="newton-cholesky")
    est = TMLE(outcome_learner=lr(), treatment_learner=lr(), cross_fit=False, simultaneous=False, g_bounds=(.01, .99), random_state=0,
               density_bins=J, policies=[Shift(0.0, cap=3.0, name="natural course"), Shift(1.0, cap=3.0, name="+1")])
    r = est.fit(f, outcome="Y", treatment="A", covariates=["W1", "W2"], dose_atoms=tuple(DOSE)).single()
    al, moved, qd = ALPHA[a], ALPHA[MOVE[a]], risk(MOVE[a], w1, w2)
    rows = []
    for name, t0, n2, phi in (("ey_policy[+1]", PSI, NU2, al * (y - q) + qd - PSI),
                              ("ate_policy[+1 vs natural course]", PSI - NAT, NU2 - 1, al * (y - q) + qd - y - (PSI - NAT))):
        scale = np.sqrt(S2 * n2); phi_b = (n2 * ((y - q) ** 2 - S2) + S2 * (2 * moved - al ** 2 - NU2)) / (2 * scale)
        rows.append(dict(estimand=name, strength=0.0, end="point", drift=r[name].psi - t0 - phi.mean(), sd=phi.std() / N ** .5))
        for cy, cd in ((.03, .03), (.3, .2)):
            s = np.sqrt(cy * cd / (1 - cd)); b = ov.omitted_variable_bounds(r, name, cf_y=cy, cf_d=cd, level=.95)
            for side, end, lim in ((-1, "lower", b.ci_lower), (1, "upper", b.ci_upper)):
                c, t = phi + side * s * phi_b, t0 + side * s * scale
                rows.append(dict(estimand=name, strength=round(s, 4), end=end, drift=getattr(b, end) - t - c.mean(), sd=c.std() / N ** .5,
                                 covered=float(side * (lim - t) >= 0), licensed=b.limit_reading.licensed))
    return [dict(n=N, atoms=J, seed=seed) | x for x in rows]

if __name__ == "__main__":
    start = time.time()
    with Pool(int(os.environ.get("JOBS", "4"))) as pool:
        rows = pd.DataFrame([x for found in pool.imap_unordered(one, range(DRAWS)) for x in found])
    rows.to_csv(OUT, index=False); rows["z"] = rows.drift / rows.sd
    print(f"n={N} atoms={J} draws={DRAWS} {time.time()-start:.0f}s")
    print(rows.groupby(["estimand", "strength", "end"]).agg(z=("z", "mean"), se=("z", "sem"), cov=("covered", "mean"), lic=("licensed", "mean")).round(4).to_string(), flush=True)
