import sys; sys.path.insert(0,"/home/user/xb")
from tests.unit.test_msm_event_visits import *
warnings.simplefilter("ignore")
r=fit(sample(6),SDR)
for nm in ("joint_test","heterogeneity_test","wald_test","joint","simultaneous_band","covariance"):
    f=getattr(r,nm,None); print(nm,f is not None)
import cleverly.inference as ci; print([x for x in dir(ci) if "test" in x or "joint" in x or "wald" in x.lower()],[x for x in dir(r) if "test" in x or "joint" in x or "curve" in x])
# every follower has the event at the last visit: what the earlier-visit sentence says
d=sample(6); d.loc[(d.A==1),"Y2"]=1.
e=fit(d,SDR).estimates[A]; print(e.inference); print(*[h.sentence() for h in e._event_hits],sep="\n"); print("visit-1 events under a:",d.Y1[d.A==1].mean())
# replicate design
from cleverly import ReplicateDesign
d=sample(6); d["g"]=np.arange(600)%20; d["S"]=d.g//10; cols=tuple(f"jk{i}" for i in range(20))
for i,c in enumerate(cols): d[c]=np.where(i//10!=d.S,1.,(d.g!=i)*10/9)
from cleverly.longitudinal.estimator import _refit_bound
q=fit(d,SDR,options={"id":"g","replicates":ReplicateDesign(columns=cols,type="JKn",strata="S")})
print("replicates",{k:(v.inference,v.plugin_std_error) for k,v in q.estimates.items()},q.repeats[0].estimates[A].inference)
print("replay",_refit_bound(q,q.repeats[0],(.1,.9)).estimates[A].inference)
