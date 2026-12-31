"""Paired public calls, only for the complete saturated identity designs below."""
from unittest.mock import patch
from cleverly.longitudinal import msm
from cleverly.exceptions import CapabilityError
from reproduce import *
from collections import Counter
import time,sys

def trial(*args, **kw):
    with patch.object(msm,'read_constant_cells',return_value=()):
        return fit(*args,**kw)

def ci(e):
    try: return e.ci
    except CapabilityError: return None

def oracle(N):
    warnings.simplefilter('ignore')
    start=time.process_time()
    counts=Counter()
    for i in range(N):
        opts=dict(modify=shift,q_bounds=(0,3))
        base=read(fit(i,**opts))
        e=read(trial(i,**opts))
        assert abs(e.psi-base.psi)<1e-12
        if ci(base):
            assert np.allclose(ci(e),ci(base))
            counts['old']+=1
        elif ci(e):
            counts['added']+=1
            lo,hi=ci(e)
            counts['hit']+=int(lo<=0<=hi)
            # Known treatment probabilities and conditional mean in each history.
            r=np.random.default_rng(i)
            a,d=r.binomial(1,.5,(2,600))
            r.normal(size=600)
            u=r.uniform(0,2,600)
            r.binomial(1,.5,600)
            r.binomial(1,.3,600)
            y=r.binomial(1,.05,600)*u
            z=4*(a+d-1)*(y-.05)
            crit=(hi-lo)/(2*e.std_error)
            counts['oracle']+=int(abs(z.mean())<=crit*np.sqrt(8*(.05*4/3-.05**2)/600))
            counts['known SE']+=int(abs(e.psi)<=crit*np.sqrt(8*(.05*4/3-.05**2)/600))
            if counts['added']==1: print(i,lo,hi,e.inference,e.support.label,crit)
        else: counts[e.inference]+=1
        if i%20==19: print(i+1,counts,time.process_time()-start,flush=True)

if __name__=='__main__': oracle(int(sys.argv[1]))
