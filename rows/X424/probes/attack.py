import screen as s
from unittest.mock import patch
import numpy as np
from cleverly.exceptions import CapabilityError

reach=s.fix.ratio_reach
def probe(order,y,alpha,value,wb,wo,pi,t,B,O):
    idx,k,v,q=s.fix.cuts(order,y,alpha,value)
    if k.size:
        after=O-q*np.cumsum(wo[idx])[k]
        poles.extend(after[(v!=0)&(after<=0)])
    return reach(order,y,alpha,value,wb,wo,pi,t,B,O)

for name in ['few','complete']:
    for route in ['plain','reverse','weight','scaled','strata','id','fold','stack','repeat']:
        s.pairs=[]
        try:
            old=s.fit(name,5,route)[0]['paf']
            with patch.object(s.res,'attributable',s.bind):
                f,t,_=s.fit(name,5,route)
                b=f['paf']
                np.testing.assert_allclose(s.loads(s.dumps(f))['paf'].ci,b.ci,atol=1e-10)
                np.testing.assert_allclose(s.fit(name,5,route)[0]['paf'].ci,b.ci,atol=1e-10)
            print(name,route,old.std_error,b.std_error,b.psi,b.ci,
                  [k for k in f.estimates if k.startswith('paf')],flush=True)
        except CapabilityError as exc:
            print(route,str(exc)[:95])

with patch.object(s.fix,'ratio_reach',probe),patch.object(s.res,'attributable',s.bind):
    for name in ('few','ref_p2','ratio_m1','few_m2'):
        hits=[]
        for i in range(150):
            poles=[]
            s.pairs=[]
            f,t,_=s.fit(name,i)
            if poles:
                lo,hi=f['paf'].ci
                if not hits:
                    print(name,i,min(poles),lo,hi,t)
                hits.append(lo<=t<=hi)
        print(name,len(hits),sum(hits),flush=True)
