"""Review seeds. Compare slope with set at actual means on one shared fit."""
import time,warnings
from unittest.mock import patch
import numpy as np
import pandas as pd
import pole
import reset as z
from reset import s
from pole import c

def one(name,i):
    law=pole.LAWS[name]
    truth=c.means(dict(law,t=0.))['paf']
    rng=np.random.default_rng([424,5501,list(pole.LAWS).index(name),i])
    w=rng.choice(2,2000,p=law['pw'])
    a=rng.binomial(1,np.array(law['g'])[w])
    r=rng.binomial(1,np.array(law['pi'])[a,w])
    y=np.where(r,rng.binomial(1,np.array(law['q'])[a,w]),np.nan)
    frame=pd.DataFrame(dict(A=a,R=r,Y=y,W=w))
    m=r[(a==int(name!='ref_p2'))&(w==1)].sum()
    old=[]
    def capture(e,arm,n,B,O,**kw):
        if e.scale=='fraction':
            old.append(s.original(e,arm,n,B,O,**kw)._contrast)
            if name=='extrap' and i==6:
                print('extrap 6',B,O,np.mean(arm.predictions[0][w==1,1]))
        return z.bind(e,arm,n,B,O,**kw)
    z.after.clear()
    z.before.clear()
    with warnings.catch_warnings(record=True) as notes,patch.object(s.res,'attributable',capture):
        warnings.simplefilter('always')
        e=c.TMLE(outcome_learner=c.ix(),treatment_learner=c.lr(),missingness_learner=c.ix(),
                 cross_fit=False,simultaneous=False,random_state=1,estimands=('par','paf')).fit(
                 frame,delta='R',outcome='Y',treatment='A',covariates=['W']).single()['paf']
        base=z.replace(e,_contrast=old[0])
    lo,hi=e.plugin_interval
    l,h=base.plugin_interval
    if name=='extrap' and i==6:
        print(e.psi,l,h,lo,hi,e.support.label,e.inference,sorted(set(v.category.__name__ for v in notes)))
    return dict(empty=m==0,supported=e.support.label=='supported',guard=bool(z.after),
                pole=bool(z.before),hit=lo<=truth<=hi,main=l<=truth<=h,
                wider=e.std_error>base.std_error+1e-12,width=hi-lo)

start=time.process_time()
for name in ('extrap','ordinary','few','ref_p2','extrap_mild'):
    d=pd.DataFrame(one(name,i) for i in range(500))
    for k in ['all','supported','empty','pole','guard']:
        x=d if k=='all' else d[d[k]]
        print(name,k,len(x),x.main.sum(),x.hit.sum(),x.wider.sum(),round(x.width.median(),5))
    print('cpu',time.process_time()-start,flush=True)
