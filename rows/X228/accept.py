"""X228 acceptance on a checkout: clustered and unclustered fits, duplicate and distinct draws."""
from dataclasses import replace
import numpy as np, pandas as pd, cleverly
from scipy.special import expit
from sklearn.linear_model import LogisticRegression as LR
from cleverly.estimators import TMLE
from cleverly.inference.multiplier import median_bands, simultaneous_bands
print(cleverly.__file__)
def fit(seed, clustered):
    rng=np.random.default_rng(seed); c=np.repeat(np.arange(60),40); w=rng.normal(size=c.size)
    a=rng.binomial(1,expit(.4*w)); y=rng.binomial(1,expit(2.5*rng.normal(size=60)[c]+.5*a+.2*w))
    d=pd.DataFrame(dict(W=w,A=a,Y=y,cl=c))
    if not clustered: d=d.iloc[:150]
    r=TMLE(outcome_learner=LR(),treatment_learner=LR(),estimands=["ey","ate"],random_state=0).fit(
      d,outcome="Y",treatment="A",covariates=["W"],**({"id":"cl"} if clustered else {})).single()
    return {k:r.estimates[k] for k in r.simultaneous.bands}, (c if clustered else None)
strip=lambda f:{k:replace(e,variance=e.variance/e.leverage.multiplier,leverage=None) if e.leverage else e for k,e in f.items()}
hw=lambda b,k:b.bands[k][1]-b.bands[k][0]
for cl in (True,False):
    f1,c=fit(149,cl); f2,_=fit(150,cl)
    o=dict(cluster=c,random_state=0,band_scale="identity")
    print("clustered",cl,"m",{k:e.leverage and (e.leverage.multiplier,e.leverage.scales_variance) for k,e in f1.items()})
    for ref in ("normal","t"):
        o["band_reference"]=ref
        s=simultaneous_bands(f1,**o); d=median_bands([f1,f1],f1,**o); p=median_bands([strip(f1)]*2,strip(f1),**o)
        print(ref,"dup==single",s.critical_value==d.critical_value,s.bands==d.bands,"critical stripped-corrected",p.critical_value-d.critical_value,
          "width ratio^2/m",[ (hw(d,k)/hw(p,k))**2/(e.leverage.multiplier if e.leverage else 1) for k,e in f1.items()])
    x=median_bands([f1,f2],f1,**o); a,b=(simultaneous_bands(f,**o).critical_value for f in (f1,f2))
    print("distinct",x.draw_critical_values==(a,b),a!=b,x.critical_value==np.median([a,b]))
