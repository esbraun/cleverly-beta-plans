import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from reach import scan,I
warnings.filterwarnings("ignore")
r=np.random.default_rng(413)
out=[]
for i in range(100):
    n=900
    x=r.binomial(1,.15,n)
    z=r.binomial(1,.5,n)*x
    g=np.where(x,.05,.5)
    a=r.binomial(1,g)
    y=r.binomial(1,np.where(x,np.where(z,.5,.01),.15))
    d=pd.DataFrame(dict(x=x,z=z,a=a,y=y))
    f=TMLE(cross_fit=False,estimands=('ey1',),outcome_learner=LogisticRegression(C=1e6),
        g_bounds=(.005,.995),random_state=1).fit(d,outcome='y',treatment='a',
        covariates=['x','z'],treatment_probabilities=g).single()
    e=f['ey1']
    D=np.asarray(e.influence_curve)
    q=np.asarray(f.nuisance.outcome.arms[1.])
    def flag(k):
        return scan(1/g[k],g[k],np.ones(n),q[k],D[k],1)[0]>1
    low=flag(np.argsort(z,kind='stable'))
    high=flag(np.argsort(-z,kind='stable'))
    b=x==1
    m=g[b].sum()
    qb=q[b].mean()
    ds=np.exp(I([[m,np.clip(min(qb,1-qb),.01,.5)]]))[0]
    tied=b.sum()>np.linalg.norm(D[~b])*ds
    l,u=e.plugin_interval
    out.append([low,high,low!=high,tied,e.support.label=='supported',l<=.16575<=u])
print(np.sum(out,axis=0))
