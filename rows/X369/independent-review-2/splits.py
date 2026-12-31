from tests.unit import test_replicate_weights as p, test_replicate_weights_longitudinal as l
from tests.unit.test_cluster_jackknife_fitted import *
from cleverly.validation.refute import refute
warnings.simplefilter("ignore")
p.test_a_cross_fitting_split_given_to_refit_refuses_the_replicate_refit()
l.test_supplied_splits_refuse_the_refit()
print("new split tests passed")
f=p._point_frame(20,12,5)
d=p._data(f,replicates=p._jk1_design(20))
e=p._glm_refit()
print("point",e.fit(d).single().psi(), e.refit(d,frozen_folds=(Folds.single(d.n), )).psi())
f,design=l._jk1_frame(J=20,seed=3)
d=l.LongitudinalData.from_frame(f,replicates=design,**l.KW)
e=l._glm_ltmle(replicate_variance="refit")
r=e.fit(d)
print("long",len(r.repeats),len(e.refit(d,frozen_folds=(r.repeats[0].folds,)).repeats))
for mode in ('folds','seeds'):
    s={'frozen_folds':tuple(Folds(np.repeat(np.random.default_rng(i).permutation(np.arange(15)%5),20),5) for i in [1,2])} if mode=='folds' else {'frozen_seeds':(1,2)}
    t=TestSeveralSuppliedSplits()
    t.test_the_jackknife_of_a_fixed_plan_refuses(s)
    for v in ['influence_curve','jackknife']: t.test_a_fitted_policy_refuses_before_its_step(s,v)
    print(mode,"passed")
