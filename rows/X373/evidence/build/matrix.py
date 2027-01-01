"""Run from each checkout. Compare the multiset of estimates, even across threads."""
import functools,hashlib,pytest,numpy as np
from cleverly.inference.influence import ParameterEstimate as E
original=E.__init__
records=[]
@functools.wraps(original)
def capture(self,*args,**kw):
    original(self,*args,**kw)
    row=np.r_[self.psi,self.variance,self.influence_curve]
    digest=hashlib.sha256(row.tobytes()).hexdigest()
    records.append((self.inference,self.support.label,digest))
E.__init__=capture
class Log:
    def pytest_runtest_logreport(self,report):
        if report.when=="call":
            print("ROW",report.nodeid,report.outcome,len(records),hashlib.sha256(repr(sorted(records)).encode()).hexdigest())
            records.clear()
names="""
threads_per_fit:the_ep_learners_final_stage_carries_the_count
threads_per_fit:a_trial_effect_and_its_refit_carry_the_count
threads_per_fit:a_mediation_fit_and_its_refit_carry_the_count
longitudinal_repeats:one_repeat_is_bit_for_bit_today
structural_repeats:repeats_with_five_folds_are_accepted
dose_response:round_trip_keeps_the_estimates
blip_node_fits:a_saved_result_rebuilds_its_node_fits
continuous_survival_refute:t2_the_stored_estimator_reproduces_the_fit
longitudinal_policy_plumbing:the_truncation_replay_reproduces_a_policy_fit_and_moves_under_a_bound
omitted_variable_fold_limits:known_regime_follows_its_own_headline
pooled_hazard:unreached_top_bins_extrapolate_through_the_index
marginal_parallel_sides:gamma_one_sides_stay_in_the_caller
"""
paths=["tests/unit/test_"+s.replace(":",".py::test_") for s in names.split()]
raise SystemExit(pytest.main(["-p","xdist.plugin","-q","-s",*paths],plugins=[Log()]))
