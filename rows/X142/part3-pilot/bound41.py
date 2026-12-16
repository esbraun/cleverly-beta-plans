"""X142 part 3 term pilot: rev 4.1's model (plan-part3.md section 2) against traced peaks.

usage: python bound41.py <n> <p> <bins: 0 = classifier route> [L0]
Review 4's bound4.py with the step arrays (classifier) and the fill block's covariate gather
(density) of rev 4.1.
"""
import sys, tracemalloc, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE, _memory
from cleverly.estimators.tmle import TMLE as T
from cleverly.interventions import Shift
from cleverly.data import CausalData
from cleverly.learners import density as dens
sys.path.insert(0,'/tmp/wt-x142main'); from tests.diagnostics.x136_point_memory.generate import L0
LRN = L0 if (len(sys.argv)>4 and sys.argv[4]=='L0') else (lambda: LogisticRegression(max_iter=200))
n, p, bins = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(0)
W = rng.normal(size=(n, p)); A = W[:, 0] + rng.normal(size=n)
Y = (rng.random(n) < 1 / (1 + np.exp(-(0.3 * A + W[:, 1])))).astype(float)
frame = pd.DataFrame(W, columns=[f"W{j}" for j in range(p)]); frame["A"] = A; frame["Y"] = Y
data = CausalData.from_frame(frame, outcome="Y", treatment="A", covariates=[f"W{j}" for j in range(p)], treatment_kind="continuous")
T._point_memory_scope = lambda self, d: None
seen=[]; orig=_memory.predict
_memory.predict = lambda c: (seen.append(orig(c)), seen[-1])[1]
tables=[]
if bins:
    ol=dens._long_expansion
    def wl(c, b, h, *a, **k):
        out=ol(c, b, h, *a, **k); tables.append((out[0].nbytes, out[0].shape[0], h)); return out
    dens._long_expansion = wl
else:
    from cleverly.learners import density_ratio as dr
    os_=dr._stacked_design
    def ws(parts, h, keep):
        out=os_(parts, h, keep); tables.append((out.nbytes, out.shape[0], out.shape[1])); return out
    dr._stacked_design = ws
kw = {} if bins == 0 else {"density_bins": bins}
eng = TMLE(outcome_learner=LRN(), treatment_learner=LRN(),
           policies=[Shift(1.0, cap=float(np.median(A))), Shift(0.0, cap=None)], n_folds=3, random_state=0, simultaneous=False, n_jobs=1, **kw)
tracemalloc.start(); s = tracemalloc.get_traced_memory()[0]
eng.fit(data)
peak = tracemalloc.get_traced_memory()[1] - s
pr = seen[0]; D = 8*n*p
vec = 8*n*_memory.vector_count(pr.counts)
if bins:
    tb, rec, H = max(tables); B = H + 1
    r = (n*2)//3
    mech = tb + 4*8*rec + 8*r*p + 8*p*min(rec, dens._fill_records(p, H - 1))
    reading = 30*8*min(n*B, 500_000)
    kept = 3*8*n*B
else:
    tb, rec, cols = max(tables); count = 2
    r = (n*2)//3
    mech = tb + 3*8*rec + 8*min(r*p, 1<<22) + 2*8*rec*(cols - p)
    kept = 8*n*count**2; reading = 0
pred = _memory.MARGIN*max(max(mech, reading+2*kept*(1 if bins else 0)) + vec, pr.nuisance + kept)
print(f"{sys.argv[4:]} n={n} p={p} bins={bins}: traced {peak/D:.2f} D; rev4.1 model {pred/D:.2f} D (mech {mech/D:.2f}, kept {kept/D:.2f}, nuisance {pr.nuisance/D:.2f}); traced/pred {peak/pred:.2f}")
