from tests.unit import test_replicate_weights as p
from tests.unit.test_cluster_jackknife_fitted import *
from cleverly.msm import MSM
from cleverly.validation.refute import refute
warnings.simplefilter("ignore")
msm=MSM(design=lambda label,horizon,w: np.ones((len(w),1)),terms=("intercept",),design_kind="known")
try:
    fitted_policy_fit(scripted_regimens(),msm=msm,cluster_variance="influence_curve")
except CapabilityError as exc:
    print(str(exc)[:70])
f=p._point_frame(20,12,5)
d=p._data(f,replicates=p._jk1_design(20))
e=p._tmle(cross_fit=True,n_folds=5,repeats=2,simultaneous=False)
r=e.fit(d).single()
print("point repeats",len(r.repeats))
s=e.refit(d,frozen_folds=tuple(z.folds for z in r.repeats),frozen_seeds=tuple(z.seed for z in r.repeats))
print("replay",r.psi("ate"),s.psi("ate"))
rr=refute(r,estimand="ate",tests=("random_common_cause",),n_replicates=3,random_state=44)
print(type(rr).__name__)
