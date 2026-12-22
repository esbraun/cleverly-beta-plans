import sys,time,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from cleverly.estimators import TMLE
from tests.studies import canonical_multi_arm_tmle as M
old=pd.read_pickle(sys.argv[1]+'/multi_arm_tmle3_old.pkl'); new=pd.read_pickle(sys.argv[1]+'/multi_arm_tmle3_new.pkl')
sel=lambda d:d[d.implementation.str.startswith('cleverly')].set_index(['replicate','estimand']).std_error
old,new=sel(old),sel(new); R=[];t=time.time()
for r in range(40):
    f,_=M.draw_scenario('multi_arm_binary',1500,r); d={}
    for flag in(True,False):
        TMLE._calibrates_variance=flag; res=M.fit_cleverly(f,'multi_arm_binary')
        res=getattr(res,'result',res)
        for k,e in res.estimates.items():
            d.setdefault(k,{})[flag]=float(e.std_error)
    for k,v in d.items():
        if (r,k) in old.index: R.append((k,v[True]/new[r,k],v[False]/old[r,k],v[True]/v[False]))
print(pd.DataFrame(R,columns=['k','replay','nocal/old','cal/nocal']).groupby('k').agg(['mean','min','max']).round(4).to_string(),time.time()-t)
