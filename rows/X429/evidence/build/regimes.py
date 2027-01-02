import numpy as np
import warnings
from tests.unit import _capability_sweep_support as s
from cleverly.estimators.serialize import dumps, loads
from tests.unit.test_adaptive_iptw_refute import _refute
warnings.simplefilter("ignore")
for kind in ("natural","regimes","missing","composite"):
    for c in (1,1e-4):
        d=s._missing_frame() if kind in ("natural","missing") else s._linear_frame()
        kw={"delta":"Delta"} if "Delta" in d else {}
        if kind=="composite":
            d=s.discrete_law_composite.TWO.frame()
            kw.update(delta="Delta",treatment_delta="DeltaA")
            d.Y=d.Y.astype(float)+d.W*.25
        d.Y*=c
        opts=dict(estimands=("ey_obs",)) if kind=="natural" else dict(interventions=s.regimes.interventions())
        if kind!="composite" and kind!="natural":
            d["W"]=(d.W1>0).astype(int)
        f=s._iptw(**opts,cross_fit=True,n_folds=3,random_state=42902).fit(
            d,outcome="Y",treatment="A",**kw).single()
        saved=loads(dumps(f))
        cached,_=saved.estimator.retarget(saved.data,saved.nuisance,estimands=tuple(saved.config.estimands),g_bounds=saved.config.g_bounds)
        vals={k:v.psi/c for k,v in f.estimates.items()}
        for k,v in f.estimates.items():
            assert saved.estimates[k].psi==v.psi==cached[k].psi
        print(kind,c,f.inference_status,f.extra["adaptive_iptw"].stop,vals)
        if c==1: ref=vals
        else:
            for k,v in vals.items(): assert abs(v-ref[k])<1e-8
            b=_refute(f,"bootstrap_stability",estimand=next(iter(vals)),n_replicates=3,random_state=42903)
            assert len(b.values)==3
