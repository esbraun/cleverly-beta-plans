from replay import *
from tests.unit._capability_sweep_support import KINDS
from tests.unit import test_projection_basis as t
from tests.unit._riesz_kinds import POINT
from cleverly.estimators.serialize import dumps, loads
import sys

def ci(e): return e.ci if e.supplies_inference else None
def compare(x,y):
    flags=''
    for key,f in [('V',lambda e:e.psi),('I',ci),('L',lambda e:e.support.label),
                  ('S',lambda e:e.inference),('C',lambda e:getattr(e,'cautions',()))]:
        if f(x)!=f(y): flags+=key
    return flags or '-'

def dose():
    return loads(dumps(t.fit(t.dosed(),columns=t.CONTINUOUS,step_bound=.05,
                             iterate='best',stopping='scaled_var',**t.dose_axis())))
def run(k,fn):
    r=None
    try:
        r,w=capture(fn)
        if hasattr(r,'single'): r=r.single()
        a,u,b=replay(r)
        print(k,type(r.estimator).__name__,len(r.repeats),w,u)
        for n,e in r.estimates.items():
            print(' ',n,compare(e,a[n]),compare(e,b[n]),e.psi,ci(e),ci(a[n]),ci(b[n]))
    except Exception as ex:
        print('ERR',k,'fit' if r is None else len(r.repeats),type(ex).__name__,str(ex)[:150])
if __name__=='__main__':
    for k in sys.argv[1:] or ['riesz:'+k for k in POINT]+'''ordinary binary known_score multi_arm att atc rr or natural_course
    par+missing joint+missing regime incremental shift rr_tilt cate_projection log_crr_projection
    msm dose learned_rule optimal_rule learned_rule_contrast_study learned_rule_natural_course
    optimal_rule_contrast_study optimal_rule_natural_course_study optimal_rule+known_regimes
    ctmle_ordered ctmle_derivative ctmle_greedy ctmle_discrete ctmle_lasso ctmle_learners
    ctmle_oat ctmle_oat_shared ctmle_oat_stack drtmle drtmle_companion iptw iptw_known
    iptw_regime iptw_natural_course iptw_stochastic replicate_brr replicate_brr_refit
    replicate_fay_crossfit replicate_jkn_missing replicate_drtmle_known
    clustered few_clusters weighted split_plan projection projection+strata+log_ratio stratified cde tmle_two_phase
    tmle_case_control constant_arm_cell constant_fold cv_evaluation+constant_fold
    tmle_stacked_jackknife missing_treatment projection+strata policy_means
    fold_targeted_repeated vector_policy projection+bootstrap'''.split():
        run(k,dose if k=='dose' else KINDS[k].fit)
