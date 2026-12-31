import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from reach import scan,I
warnings.filterwarnings("ignore")
r=np.random.default_rng(8431)
out=[]
for i in range(2):
    n=4000
    x=r.binomial(1,.05,n)
    z=r.binomial(1,.5,n)*x
    g=np.where(x,.02,.5)
    a=r.binomial(1,g)
    y=r.binomial(1,np.where(x,np.where(z,.99,.01+.9*a),.1))
    d=pd.DataFrame(dict(x=x,z=z,a=a,y=y))
    f=TMLE(cross_fit=False,estimands=('ey1',),outcome_learner=LogisticRegression(C=1e6),
        g_bounds=(.005,.995),random_state=1).fit(d,outcome='y',treatment='a',
        covariates=['x','z'],treatment_probabilities=g).single()
    e=f['ey1']
    print(e.support.reason if hasattr(e.support,"reason") else e.support.label,e.inference)
    print(np.unique(f.nuisance.propensity.values),np.unique(f.nuisance.outcome.arms[1.]))
    D=np.asarray(e.influence_curve)
    q=np.asarray(f.nuisance.outcome.arms[1.])
    def flag(k):
        return scan(1/g[k],g[k],np.ones(n),q[k],D[k],1)[0]
    def block(b):
        if not b.any(): return False
        qb=q[b].mean()
        ds=np.exp(I([[g[b].sum(),np.clip(min(qb,1-qb),.01,.5)]]))[0]
        return b.sum()>np.linalg.norm(D[~b])*ds
    raw=flag(np.arange(n))
    split=any(block((x==1)&s) for s in (q<.5,q>=.5))
    l,u=e.ci
    out.append([e.support.label!='supported',raw>1,raw>.8,split,
                flag(np.argsort(z,kind='stable'))>1,l<=.1425<=u])
o=np.array(out)
print(o[:,-1].sum())
for v in o.T[:-1]:
    print(v.sum(),(~v).sum(),o[~v,-1].sum())
