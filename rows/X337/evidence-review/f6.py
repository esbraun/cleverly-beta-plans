"""How wide must q_bounds be before the 1e-12 guard sets the pair; true Q and right g, then natural costs."""
from common import *
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression
import cleverly.exceptions as X
def fit(d,q,U,g,**kw):
    with warnings.catch_warnings(record=True) as wl:
        warnings.simplefilter("always")
        r=TMLE(outcome_learner=Known(q,U),treatment_learner=g,q_bounds=(0,U),n_folds=2,random_state=0,estimands=["ate","ey"],**kw).fit(d,outcome="y",treatment="a",covariates=["w"]).single()
    return r,sorted({w.category.__name__+": "+str(w.message)[:80] for w in wl if "leverly" in w.category.__module__})
n=4000
a=np.tile([0,1],n//2); s=np.where(np.arange(n)//2%2,1,-1); 
d=pd.DataFrame(dict(w=np.zeros(n)+np.arange(n)%7,a=a,y=np.where(a==1,10,.1)+.05*s))
for U in (1e6,1e8,1e9,1e10,1e11,1e12,1e13):
    r,w=fit(d,lambda x:np.where(x[:,0]>.5,10,.1),U,half())
    print("review U=%.0e"%U,w); show("",r); info(r)
rng=np.random.default_rng(1); w=rng.normal(size=n); a=rng.binomial(1,ex(w)); mu=lambda a,w:40*np.exp(.3*w)*(1+.5*a)
d=pd.DataFrame(dict(w=w,a=a,y=rng.gamma(4,mu(a,w)/4)))
print("cost truth",mu(0,w).mean(),mu(1,w).mean())
for U in (1e3,1e6,1e9,1e11,1e12,1e13,1e14):
    r,ww=fit(d,lambda x:mu(x[:,0],x[:,1]),U,LogisticRegression())
    print("cost U=%.0e"%U,ww); show("",r); info(r)
