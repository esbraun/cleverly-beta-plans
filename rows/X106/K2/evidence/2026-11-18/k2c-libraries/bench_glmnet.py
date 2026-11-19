import sys, time, warnings
sys.path.append('/tmp/claude-0/glmnetpkgs')
import numpy as np
from scipy.special import expit
from cleverly.learners import _l1_logistic as L
from glmnet import LogitNet
n=int(sys.argv[1]); p=int(sys.argv[2])
rng=np.random.default_rng(20261114)
w=rng.normal(size=(n,4)); t=rng.binomial(1,expit(.2*w[:,0]-.2*w[:,1]))
if p>4: w=np.column_stack([w,rng.normal(size=(n,p-4))])
wt=np.ones(n); grid=L.default_penalty_grid(w,t,wt)
prob=L._Problem(w,np.asarray(t,np.int64),wt,2); z=prob.z
s=time.perf_counter(); ref=L.penalty_path(w,t,wt,grid,classes=[0,1]); tr=time.perf_counter()-s
s=time.perf_counter()
m=LogitNet(alpha=1.0,lambda_path=grid[:-1],standardize=False,fit_intercept=True,tol=1e-14,max_iter=100000,n_splits=0)
m.fit(z,t,sample_weight=prob.w)
tg=time.perf_counter()-s
res=[]
for k,lam in enumerate(grid[:-1]):
    c=np.zeros((z.shape[1],2)); c[:,1]=m.coef_path_[0][:,k]
    res.append(prob.kkt(np.array([0.0,m.intercept_path_[0][k]]),c,lam))
s=time.perf_counter(); worst=0
for k,lam in enumerate(grid[:-1]):
    if lam>=prob.null_gradient(): continue
    c=np.zeros((z.shape[1],2)); c[:,1]=m.coef_path_[0][:,k]
    i0=np.array([0.0,m.intercept_path_[0][k]])
    if prob.kkt(i0,c,lam)<=L.KKT_TOLERANCE: continue
    nfix=globals().get('nfix',0)+1; globals()['nfix']=nfix
    _,_,r=L._solve(prob,i0,c,float(lam)); worst=max(worst,r)
tp=time.perf_counter()-s
print(f"p={p} ours {tr:.2f}s | glmnet {tg:.2f}s max kkt {max(res):.2e} median {np.median(res):.2e} | +our polish {tp:.2f}s worst {worst:.1e} polished {globals().get('nfix',0)}")
