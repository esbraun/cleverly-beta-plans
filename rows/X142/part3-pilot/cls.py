import sys, tracemalloc, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,'/tmp/wt-x142main'); from tests.diagnostics.x136_point_memory.generate import L0
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.data import CausalData
import cleverly.learners.density_ratio as dr, cleverly.interventions.policy as pol
n, p = int(sys.argv[1]), int(sys.argv[2])
rng = np.random.default_rng(0)
W = rng.normal(size=(n, p)); A = W[:, 0] + rng.normal(size=n)
Y = (rng.random(n) < 1 / (1 + np.exp(-(0.3 * A + W[:, 1])))).astype(float)
frame = pd.DataFrame(W, columns=[f"W{j}" for j in range(p)]); frame["A"] = A; frame["Y"] = Y
data = CausalData.from_frame(frame, outcome="Y", treatment="A", covariates=[f"W{j}" for j in range(p)], treatment_kind="continuous")
D=8*n*p; log=[]
o=dr.classifier_ratio
def w(*a, **k):
    b=tracemalloc.get_traced_memory()[0]; tracemalloc.reset_peak()
    out=o(*a, **k); c,pk=tracemalloc.get_traced_memory()
    log.append(((b-s)/D,(pk-s)/D,(c-s)/D)); tracemalloc.reset_peak(); return out
pol.classifier_ratio = w; dr.classifier_ratio = w
os_=dr._stacked_design
def ws(parts,h,keep):
    b0=tracemalloc.get_traced_memory()[0]; tracemalloc.reset_peak(); out=os_(parts,h,keep); log.append(("stack peak", (tracemalloc.get_traced_memory()[1]-s)/D)); log.append(("stack at",(tracemalloc.get_traced_memory()[0]-s)/D, out.nbytes/D)); return out
dr._stacked_design=ws
import cleverly.learners._fitting as F, cleverly.learners.density_ratio as dr2
olr=dr2.learner_for_rows
dr2.learner_for_rows=lambda *a, **k: (lambda m: (log.append(("lfr", type(m).__name__)), m)[1])(olr(*a, **k))
of=F.fit_learner
def wf(*a, **k):
    b=tracemalloc.get_traced_memory()[0]; tracemalloc.reset_peak(); out=of(*a, **k); c,pk=tracemalloc.get_traced_memory(); log.append(("fit_learner", (b-s)/D, (pk-s)/D, getattr(a[1],"shape",None))); return out
F.fit_learner=wf; dr.fit_learner=wf
eng = TMLE(outcome_learner=L0(), treatment_learner=L0(), policies=[Shift(1.0, cap=float(np.median(A))), Shift(0.0, cap=None)], n_folds=3, random_state=0, simultaneous=False, n_jobs=1)
tracemalloc.start(); s=tracemalloc.get_traced_memory()[0]
eng.fit(data)
c,pk=tracemalloc.get_traced_memory(); print("overall peak since last reset", (pk-s)/D)
for l in log: print(l)
