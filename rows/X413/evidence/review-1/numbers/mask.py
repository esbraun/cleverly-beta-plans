import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from reach import scan
warnings.filterwarnings("ignore")
r=np.random.default_rng(413)
out=[]
for i in range(180):
    n=4000
    x=r.binomial(1,.05,n)
    z=r.binomial(1,.5,n)*x
    g=np.where(x,.02,.5)
    a=r.binomial(1,g)
    y=r.binomial(1,np.where(x,np.where(z,.99,.01+.9*a),.1))
    d=pd.DataFrame(dict(x=x,z=z,a=a,y=y))
    f=TMLE(cross_fit=False,estimands=('ey1','ey0','ate'),outcome_learner=LogisticRegression(C=1e6),
        g_bounds=(.005,.995),random_state=1).fit(d,outcome='y',treatment='a',
        covariates=['x','z'],treatment_probabilities=g).single()
    e=f['ey1']
    D=np.asarray(e.influence_curve)
    q=np.asarray(f.nuisance.outcome.arms[1.])
    def flag(k):
        return scan(1/g[k],g[k],np.ones(n),q[k],D[k],1)[0]>1
    low=flag(np.argsort(z,kind='stable'))
    high=flag(np.argsort(-z,kind='stable'))
    raw=flag(np.arange(n))
    l,u=e.plugin_interval
    out.append([low,high,raw,e.support.label=='supported',l<=.1425<=u])
o=np.array(out)
for a in o.T[:4]:
 print(a.sum(),(~a).sum(),o[~a,-1].sum())
print(o[:,-1].sum())
