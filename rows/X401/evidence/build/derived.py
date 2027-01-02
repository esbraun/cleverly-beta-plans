import warnings
from tests.unit.test_msm_event_visits import fit,sample,SDR,A,I, np
from cleverly.longitudinal import estimator
warnings.simplefilter("ignore")
normal=estimator._msm_event_hits
for groups in (20,120):
    d=sample(6)
    d["g"]=np.arange(len(d))%groups
    d.wt=1+d.W
    for gate in (normal,lambda *a:[]):
        estimator._msm_event_hits=gate
        r=fit(d,SDR,options={"id":"g"})
        x=r.contrast(lambda v:v.sum(),[I,A])
        print(groups,x.inference,x.psi,x.variance,x.plugin_interval)
