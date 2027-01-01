"""Real build against the main tree with an independent mechanism: same CI? argv: law c s n p R"""
import sys,warnings; sys.path.insert(0,'/home/user/cleverly-tmle/src')
import numpy as np,pandas as pd
from scipy.special import expit
from joblib import Parallel,delayed
def one(c,s,n,p,seed,cf,wt):
    warnings.simplefilter('ignore')
    from cleverly.estimators import CTMLE
    from cleverly.learners import ParametricOutcome,ParametricMechanism
    g=np.random.default_rng([seed,n]); x=g.normal(size=(n,p)); a=g.binomial(1,expit(x[:,0])); mu=expit(c+s*x[:,-1]+.2*a)
    df=pd.DataFrame({f'X{j}':x[:,j] for j in range(p)}|dict(A=a,Y=g.binomial(1,mu).astype(float)))
    kw={}
    if wt: df['w']=np.linspace(.4,1.6,n); kw=dict(weights='w')
    z,w=np.polynomial.hermite_e.hermegauss(60); w=w/w.sum(); t=w@(expit(c+s*z+.2)-expit(c+s*z))
    try: r=CTMLE(strategy='oat',outcome_learner=ParametricOutcome(),treatment_learner=ParametricMechanism(),cross_fit=cf,**(dict(n_folds=5) if cf else {}),simultaneous=False,estimands=('ey0','ey1','ate'),random_state=0).fit(df,outcome='Y',treatment='A',**kw).single()
    except Exception as ex: return (-1,0,0,0,t) if "ParametricOutcome" in str(ex) else 1/0
    rec=r.nuisance.diagnostics['stack'].retry
    k=0 if rec is None else sum(e is not None for arm in rec for e in arm)
    e=r['ate']; return k,e.psi,*e.ci,t
if __name__=='__main__':
    sys.path[:0]=['/home/user/cleverly-beta-plans/rows/X379/independent-plan-review']
    for c,s,n,p,cf,wt,R in [(-4,.1,1000,2,True,True,250)]:
        o=np.array(Parallel(4)(delayed(one)(c,s,n,p,i,cf,wt) for i in range(R))); q=o[o[:,0]>0]
        print(c,s,n,p,cf,wt,'fits',len(o),'recovered',len(q),'cover %.3f'%np.mean((q[:,2]<=q[:,4])&(q[:,4]<=q[:,3])),flush=True)
