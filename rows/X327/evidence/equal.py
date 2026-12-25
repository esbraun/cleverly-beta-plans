"""How far the new root moves today's standard errors, and the interval width under the new reference. PYTHONPATH=the cleverly-tmle checkout."""
import laws, run3, numpy as np
from tests.studies import snmm_near_floor as nf
_d=laws.draw
def draw(rng,law=None,**k):
    if law is None: return _d(rng,**k)
    if law=='dense': f=nf._in_class(rng,None)
    elif law=='r04b': f=nf._r04b(rng)
    else: f=nf._in_class(rng,0)
    return f,dict(first=2.,second=.5,modifier=.7,contrast=3.2)
laws.draw=draw
w=lambda c:c[1]-c[0]
for name,kw in {'rare0':dict(law='rare0',kind='gau'),'r04b':dict(law='r04b',kind='gau'),'dense':dict(law='dense',kind='gau'),'binary K30':dict(K=30,rare=0,kind='bin'),'weights .75, K12':dict(K=12,rare=0,kind='gau',wsd=.75)}.items():
    O=[o for r in range(40) for o in [run3.one((name,kw,r))[1]] if o]
    for k in run3.KEYS:
        se=np.array([o[k]['se']/o[k]['se0']-1 for o in O]); wd=np.array([w(o[k]['rootmin'])/w(o[k]['today']) for o in O])
        print(f"{name:17} {k:9} SE new/today-1: median {np.median(se):+.2e} max {np.abs(se).max():.1e} | width ratio median {np.median(wd):.3f} max {wd.max():.3f}")
