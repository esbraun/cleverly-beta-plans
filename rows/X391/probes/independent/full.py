"""Full fits on main f692d5fe: weighted natural-course mean and ATE, fold evaluated, V=10, n=2000."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]))
from base import *
from need_f import ok
import time
seed=int(sys.argv[1]); 
def go(law,n,B):
    c={}
    big=np.random.default_rng(1).normal(size=2_000_000)
    for b in range(B):
        r=np.random.default_rng([seed,b,n]); x=r.normal(size=n); a=r.integers(2,size=n)
        w=np.exp(.5*x) if law=='lognormal' else np.where(np.arange(n)==0,1e-3,1.)
        z=pd.DataFrame(dict(x=x,a=a,y=5+x+a*(1+.5*x)+r.normal(size=n),w=w))
        e=.5 if law=='lognormal' else 0.
        truth=dict(ey_obs=5+e+.5*(1+.5*e),ate=1+.5*e)
        res=fit(z,estimands=('ey_obs','ate'),n_folds=10,cv_evaluation=True,q_bounds=(-15.,25.)).single()
        for k,v in res.estimates.items():
            for nm,u in (('fold',v),('stacked',res.cv_targeting.pooled[k])):
                c.setdefault((k,nm),[]).append(u.ci[0]<=truth[k]<=u.ci[1])
        c.setdefault('label',set()).add((v.support.label,v.inference))
        c.setdefault('rule shows',[]).append(ok(n/10,10,w.max()/w.min()))
    print(law,n,B,{k:(v if isinstance(v,set) else round(float(np.mean(v)),3)) for k,v in c.items()},flush=True)
go('lognormal',2000,250); go('tiny',2000,250)
