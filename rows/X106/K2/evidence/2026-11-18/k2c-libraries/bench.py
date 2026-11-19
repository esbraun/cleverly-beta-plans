import sys, time, warnings
sys.path.append('/tmp/claude-0/glumpkgs')
import numpy as np
from scipy.special import expit
from cleverly.learners import _l1_logistic as L
n=int(sys.argv[1]); p=int(sys.argv[2]) if len(sys.argv)>2 else 4
rng=np.random.default_rng(20261114)
w=rng.normal(size=(n,4)); t=rng.binomial(1,expit(.2*w[:,0]-.2*w[:,1]))
if p>4: w=np.column_stack([w,rng.normal(size=(n,p-4))])
x=w; wt=np.ones(n)
grid=L.default_penalty_grid(x,t,wt)
s=time.perf_counter(); ref=L.penalty_path(x,t,wt,grid,classes=[0,1]); tr=time.perf_counter()-s
print(f"cleverly penalty_path {tr:.2f}s  max kkt {max(f.kkt for f in ref):.2e}")
prob=L._Problem(x,np.asarray(t,np.int64),wt,2)
z=prob.z
import glum
s=time.perf_counter()
m=glum.GeneralizedLinearRegressor(family='binomial',alpha_search=True,alphas=grid[:-1],l1_ratio=1.0,
    fit_intercept=True,scale_predictors=False,gradient_tol=1e-12,max_iter=1000)
with warnings.catch_warnings():
    warnings.simplefilter('ignore'); m.fit(z,t,sample_weight=prob.w)
tg=time.perf_counter()-s
coefs=m.coef_path_; icpt=m.intercept_path_
res=[]
for k,lam in enumerate(grid[:-1]):
    intercept=np.array([0.0,icpt[k]]); coef=np.zeros((z.shape[1],2)); coef[:,1]=coefs[k]
    res.append(prob.kkt(intercept,coef,lam))
print(f"glum path {tg:.2f}s  max kkt {max(res):.2e} median {np.median(res):.2e}")
# glum + our polish to 1e-10
s=time.perf_counter(); worst=0; maxdiff=0
for k,lam in enumerate(grid[:-1]):
    if lam>=prob.null_gradient(): continue
    intercept=np.array([0.0,icpt[k]]); coef=np.zeros((z.shape[1],2)); coef[:,1]=coefs[k]
    i2,c2,r=L._solve(prob,intercept,coef,float(lam)); worst=max(worst,r)
    pr=ref[k].predict_proba(x)[:,1]; ours=expit(i2[1]+z@c2[:,1]); maxdiff=max(maxdiff,np.max(np.abs(pr-ours)))
tp=time.perf_counter()-s
print(f"glum+polish polish {tp:.2f}s total {tg+tp:.2f}s worst kkt {worst:.2e} max |dprob| vs reference {maxdiff:.2e}")
