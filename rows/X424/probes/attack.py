import screen as s
from unittest.mock import patch
import numpy as np
from cleverly.exceptions import CapabilityError

import reset as z
s.bind=z.bind
z.Policy.pooled=staticmethod(z.pool)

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

with patch.object(s.res,'attributable',s.bind):
    for name in ('few','ref_p2','ratio_m1','few_m2'):
        hits=[]
        for i in range(150):
            z.before.clear()
            poles=z.before
            s.pairs=[]
            f,t,_=s.fit(name,i)
            if poles:
                lo,hi=f['paf'].ci
                if not hits:
                    print(name,i,min(poles),lo,hi,t)
                hits.append(lo<=t<=hi)
        print(name,len(hits),sum(hits),flush=True)
print('invalid',len(z.after),'fold bounds',z.bound[:3])
