import numpy as np
from tests.unit import test_hazard_msm as t
from tests.unit import test_projection_basis_longitudinal as p
model = t._msm(True)
for law in (t.LAW,t.COMPETING):
    truth = np.stack([t._exact_beta(law,law.probs,model,c).real for c in ((1,2) if law is t.COMPETING else (1,))])
    for learner in (None,t.Additive()):
        r = t._fit(law,model,learner=learner)
        b = np.stack([m.beta for m in r.msm_fits])
        f = r.msm_fits[0].hazard
        error = np.max(abs(b-truth))
        print("exact",len(b),f.n_iter,f.converged,"%.4g"%error)
        assert error < 1e-8 and f.converged

def estimate(d):
    r=p.fit(d,**p.HAZARD,step_size=.02)
    f=r.msm_fits[0].hazard
    e=list(r.estimates.values())[-1]
    assert np.isfinite(e.ci).all() and f.converged
    return f.n_iter,e

for i in range(12):
    d=p.frame(300,seed=[372889013,89,i,11,7])
    d.W=(d.W>.7).astype(float)
    n,e=estimate(d)
    for variant,scale in [(d.assign(W=d.W+1),1)]+([] if i else [(d.iloc[::-1],1),(d.assign(W=d.W*.01),.01)]):
        m,v=estimate(variant)
        delta=abs(e.psi-v.psi*scale)/e.plugin_std_error
        print("pair",i,n,m,"%.3g"%delta)
        assert delta < 1e-6
