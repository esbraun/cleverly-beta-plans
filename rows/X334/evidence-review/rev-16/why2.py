import warnings,sys
warnings.filterwarnings('ignore')
import numpy as np
from dataclasses import replace
from tests.studies import correlated_contrast_interval as c
for q in [.01,.05,.15]:
    rows=[]
    for j in range(int(sys.argv[1])):
        rng=np.random.default_rng([66411,j])
        d,_,_,cov,_,g,_,known=c._point('two_ways',rng,1000)
        d['S']=(d.X<.03).astype(int)
        d['g1']=np.where(d.S,.2,.5);d['g0']=1-d.g1
        d.A=rng.binomial(1,d.g1);d.Y=rng.binomial(1,np.where(d.S,q,.15))
        d.X=(d.X>.075).astype(int)
        rule=c.Rule(lambda h:(np.asarray(h['X'])>.8).astype(float),name='rule',rule_kind='known')
        e,t=c._fit_point(d,0,None,['X','S'],c._logistic(),g,dict(interventions=[c.Static(1),rule]),{})
        if not e.supplies_inference:continue
        if not j:print(e.support.reason)
        b=replace(e);object.__setattr__(b,'_added',0.)
        f=e.std_error/b.std_error
        hit=lambda x:x.ci[0]<=0<=x.ci[1]
        rows.append([e.support.label=='supported',f,f>1.3000000013,hit(e),abs(e.psi)<=1.959964*b.std_error,hit(b),np.ptp(e.ci)/(3.919928*b.std_error),e.std_error,b.std_error,e.psi])
    x=np.array(rows);print(q,len(x),np.round(x[:,:7].mean(0),4),'SE/SD built,bare',np.round(x[:,7:9].mean(0)/x[:,9].std(ddof=1),4))
