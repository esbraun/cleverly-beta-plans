"""Coverage of today's fits and of the recovered ones. argv: law s n reps"""
import sys, warnings, os
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]/'probes'))
import numpy as np, pandas as pd
from scipy.special import expit
from joblib import Parallel, delayed
def one(law,c,s,n,p,seed):
    warnings.simplefilter('ignore')
    import retry
    from cleverly.estimators import CTMLE
    from cleverly.learners import ParametricOutcome, ParametricMechanism
    if not getattr(retry,'done',0): retry.install(); retry.done=1
    retry.rescues.clear()
    g=np.random.default_rng([seed,n])
    x=g.normal(size=(n,p)); a=g.binomial(1,expit(x[:,0]))
    eta=c+s*x[:,-1]
    d=.2
    mu=expit(eta+d*a)
    if law=='bin': y=g.binomial(1,mu).astype(float); kw={}
    else: y=np.clip(mu+.1*expit(c)*g.normal(size=n),0,1); kw=dict(q_bounds=(0.,1.))
    df=pd.DataFrame({f'X{j}':x[:,j] for j in range(p)}|dict(A=a,Y=y))
    z,w=np.polynomial.hermite_e.hermegauss(60); w=w/w.sum()
    t=w@(expit(c+s*z+d)-expit(c+s*z))
    try:
        r=CTMLE(strategy='oat',outcome_learner=ParametricOutcome(),treatment_learner=ParametricMechanism(),cross_fit=True,n_folds=5,simultaneous=False,estimands=('ey0','ey1','ate'),random_state=0,**kw).fit(df,outcome='Y',treatment='A').single()['ate']
        lo,hi=r.ci
        return len(retry.rescues),r.psi-t,(hi-lo)/3.92,lo<=t<=hi,'ok'
    except Exception as e: return len(retry.rescues),np.nan,np.nan,np.nan,type(e).__name__+' '+str(e)[:40]
if __name__=='__main__':
    law,c,s,n,p,R=sys.argv[1],*map(float,sys.argv[2:4]),*map(int,sys.argv[4:7])
    o=pd.DataFrame(Parallel(4)(delayed(one)(law,c,s,n,p,i) for i in range(R)),columns='k err se cov st'.split())
    print(law,c,s,n,p,o.st.value_counts().to_dict())
    ok=o[o.st=='ok'].astype({'cov':float,'err':float,'se':float})
    for nm,q in [('today',ok[ok.k==0]),('recovered',ok[ok.k>0])]:
        if len(q): print('  ',nm,len(q),'cover %.3f  se/sd %.3f  bias/sd %.3f'%(q['cov'].mean(),q.se.mean()/q.err.std(),q.err.mean()/q.err.std()))
