"""Finding 11: the t band on a clustered and an unclustered thin fit, and the curve of a withheld blip."""
from common import *
from f4_singletons import panel
d=panel(12,seed=3)
for k in ({}, {"id":"id"}):
    for b in ("normal","t"):
        r=fit(d.assign(id=np.arange(len(d))//4),simultaneous=True,n_multiplier=200,band_reference=b,**k); print(k,b,r.simultaneous is not None, show(r[CONTRAST]))
e=panel(12,binary=True); c=(e.A1==1)&(e.A2==1); e.loc[c,"Y"]=0.
r=fit(e,family="binomial"); w=r[MODIFIER]; print(w.inference, "curve is the first-order one:", np.allclose(w.influence_curve, r.repeats[0].psi_curve[:,2]) , "corrected-over-plain sd", np.std(w.influence_curve)/np.std(r.repeats[0].psi_curve[:,2]))
