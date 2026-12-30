import warnings,sys
warnings.filterwarnings('ignore')
import numpy as np
from dataclasses import replace
from tests.studies import correlated_contrast_interval as c
for q in [.01,.02,.04]:
    rows=[]
    for j in range(int(sys.argv[1])):
        rng=np.random.default_rng([19771,j])
        d,_,_,cov,_,g,_,known=c._point('two_ways',rng,1000)
        d.Y=rng.binomial(1,q,len(d))
        rule=c.Rule(lambda h:(np.asarray(h['X'])>.98).astype(float),name='rule',rule_kind='known')
        e,t=c._fit_point(d,0,None,cov,c._logistic(),g,dict(interventions=[c.Static(1),rule]),known)
        if not e.supplies_inference:continue
        b=replace(e);object.__setattr__(b,'_added',0.)
        f=e.std_error/b.std_error
        hit=lambda x:x.ci[0]<=0<=x.ci[1]
        rows.append([e.support.label=='supported',f,f>1.3000000013,hit(e),abs(e.psi)<=1.959964*b.std_error,hit(b),np.ptp(e.ci)/(3.919928*b.std_error),e.std_error,b.std_error,e.psi])
    x=np.array(rows);print(q,len(x),np.round(x[:,:7].mean(0),4),'SE/SD built,bare',np.round(x[:,7:9].mean(0)/x[:,9].std(ddof=1),4))
