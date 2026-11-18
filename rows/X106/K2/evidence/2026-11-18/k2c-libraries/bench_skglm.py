import sys, time, warnings
sys.path.append('/tmp/claude-0/glumpkgs')
import numpy as np
from scipy.special import expit
from cleverly.learners import _l1_logistic as L
n=int(sys.argv[1]); p=int(sys.argv[2])
rng=np.random.default_rng(20261114)
w=rng.normal(size=(n,4)); t=rng.binomial(1,expit(.2*w[:,0]-.2*w[:,1]))
if p>4: w=np.column_stack([w,rng.normal(size=(n,p-4))])
wt=np.ones(n); grid=L.default_penalty_grid(w,t,wt)
prob=L._Problem(w,np.asarray(t,np.int64),wt,2); z=prob.z
from skglm import GeneralizedLinearEstimator
from skglm.datafits import Logistic
from skglm.penalties import L1
from skglm.solvers import AndersonCD
ys=2.0*t-1
def run():
    est=None; res=[]
    for lam in grid[:-1]:
        if est is None:
            est=GeneralizedLinearEstimator(datafit=Logistic(),penalty=L1(lam),solver=AndersonCD(tol=1e-12,fit_intercept=True,warm_start=True,max_iter=500))
        else: est.penalty=L1(lam)
        est.fit(z,ys)
        c=np.zeros((z.shape[1],2)); c[:,1]=est.coef_.ravel()
        res.append(prob.kkt(np.array([0.0,float(np.ravel(est.intercept_)[0])]),c,lam))
    return res
with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    run()  # JIT warm
    s=time.perf_counter(); res=run(); ts=time.perf_counter()-s
print(f"p={p} skglm path (warm JIT) {ts:.2f}s max kkt {max(res):.2e}")
