import sys,warnings
warnings.filterwarnings("ignore")
sys.path.append('plans/rows/X334/evidence')
from flag_probe import cells
from dataclasses import replace
import numpy as np
for label in ['ltmle','sdr']:
    key='mtp/pricing_'+label+'_tau5/option'
    draw,fit=cells()[key];rows=[]
    for i in range(30):
        d,truth=draw(39730+i);r=fit(d)
        for k,t in truth.items():
            e=r[k]
            if e.components is None or not e.supplies_inference:continue
            bare=replace(e);object.__setattr__(bare,'_added',0.)
            f=e.std_error/bare.std_error;flag=f>1.3000000013
            curve=np.sqrt(e.policy.influence_variance)
            wrong=e._added>.69000000338*curve**2
            hit=lambda x:x.ci[0]<=t<=x.ci[1]
            rows.append([e.support.label=='supported',flag,wrong,f,np.ptp(e.ci)/np.ptp(bare.ci),hit(e),abs(t-e.psi)<=1.959964*curve,hit(e if flag else bare),hit(bare)])
    print(label,len(rows),np.round(np.mean(rows,0),4))
