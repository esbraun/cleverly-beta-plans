import warnings; warnings.simplefilter('ignore')
import numpy as np
from tests.unit import _capability_sweep_support as s
d=s._linear_frame()
def f(y): x=d.copy(); x.Y=y; return s._iptw().fit(x,outcome='Y',treatment='A').single()
a=f(d.Y); e=a.estimates['ate']; print('ate',e.psi, e.inference)
sd=float(np.std(a.estimates['ate'].influence_curve))/20 if getattr(a.estimates['ate'],'influence_curve',None) is not None else None
print('approx SE',sd)
for c,k in((7,1),(0,4),(7,4),(100,1),(0,.01)):
    b=f(c+k*d.Y); print('Y -> %g + %g Y'%(c,k),'ate mapped back',b.estimates['ate'].psi/k,'ey1',(b.estimates['ey1'].psi-c)/k, 'base ey1',a.estimates['ey1'].psi)
