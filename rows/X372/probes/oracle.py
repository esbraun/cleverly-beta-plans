from guard import *
from tests.unit import test_hazard_msm as t
model = t._msm(True)
for law in (t.LAW,t.COMPETING):
    truth = np.stack([t._exact_beta(law,law.probs,model,c).real for c in ((1,2) if law is t.COMPETING else (1,))])
    for name,walk,learner in [('oracle',fixed,None),('base',h.walk_curve,t.Additive()),('guard',fixed,t.Additive())]:
        with patch.object(h,'walk_curve',walk):
            r = t._fit(law,model,learner=learner)
        b = np.stack([m.beta for m in r.msm_fits])
        f = r.msm_fits[0].hazard
        print(name,len(b),f.n_iter,f.converged,'%.4g %.4g'%(np.max(abs(f.initial_levels-truth.ravel())),np.max(abs(b.ravel()-truth.ravel()))))
