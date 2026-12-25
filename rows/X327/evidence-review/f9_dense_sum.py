"""Finding 9: the effect in a large stratum, as a sum of two labelled coefficients and as a coefficient."""
from common import *
def panel(seed=0, n=2000, thin=20, treated=10):
    r = np.random.default_rng(seed); m = np.ones(n,int); m[r.choice(n,thin,replace=False)] = 0
    a2 = r.integers(0,2,n); i=np.flatnonzero(m==0); a2[i]=0; a2[i[:treated]]=1
    y = (r.random(n) < .3+.1*a2).astype(float); y[i[:4]]=1; y[i[4:treated]]=0
    return pd.DataFrame(dict(W=r.normal(size=n),M=m,R=1-m,A1=r.integers(0,2,n),L2=r.normal(size=n),A2=a2,Y=y,id=np.arange(n)//5))
import sys
from cleverly.longitudinal import StructuralNestedMean
def go(d, feat, **k):
    cols={x:k.pop(x) for x in ("id",) if x in k}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return StructuralNestedMean(None, blip_features={1:[],2:[feat]}, outcome_learner=GLM(family="binomial"),treatment_learner=GLM(family="binomial"),regression_learner=GLM(family="gaussian"),n_folds=5,random_state=1,simultaneous=False,**k).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W","M"],time_varying=[[],["L2"]],family="binomial",**cols)
if __name__=="__main__":
  d=panel()
  for k in ({},{"id":"id"},{"repeats":3}):
    r=go(d,"M",**k); r2=go(d.assign(M=1-d.M),"M",**k)
    print(k); names=["blip[A2:1:intercept]","blip[A2:1:M]"]
    for n in names: print(show(r[n],n))
    c=r.contrast(lambda v: float(v[0]+v[1]),names); print(show(c,"sum")); print("   ",c.support.label, c.support.reason[:160]); print(show(r2[names[0]],"direct"), r2[names[0]].support.label)
