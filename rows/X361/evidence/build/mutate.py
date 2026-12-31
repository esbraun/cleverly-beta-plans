"""One changed function body per check. Restore it even on error."""
import inspect, textwrap, warnings
from cleverly.estimators import drtmle,base
from cleverly.inference import influence
from cleverly.targets import builtin
from cleverly import _support
from tests.unit import test_drtmle_flexible as t
warnings.simplefilter('ignore')
def mutation(name,fn,old,new,test):
    source=textwrap.dedent(inspect.getsource(fn))
    assert old in source,old
    ns={}
    exec('from __future__ import annotations\n'+source.replace(old,new),fn.__globals__,ns)
    original=fn.__code__
    test()
    try:
        fn.__code__=ns[fn.__name__].__code__
        test()
    except AssertionError:
        print(name,'failed as required',flush=True)
    else:
        raise AssertionError(name+' survived')
    finally:
        fn.__code__=original
    test()
    print(name,'restored and passed',flush=True)

ic=influence.counterfactual_means
for label,expr in [
 ('sign','-submodel.column_for(arm) * residual'),
 ('swapped','submodel.column_for(1-arm) * residual'),
 ('indicator','np.max(submodel.column_for(arm)) * residual'),
 ('empirical','(submodel.column_for(arm)>0)*residual/np.mean(submodel.column_for(arm)>0)')]:
    mutation(label,ic,'submodel.column_for(arm) * residual',expr,t.test_exact)
mutation('reverse',builtin._difference_against_reference,'ctx.means[arm].influence_curve - reference.influence_curve','reference.influence_curve - ctx.means[arm].influence_curve',t.test_exact)
mutation('covariance',base.TMLEResult.covariance,'return estimate_covariance(self.estimates, names, cluster=self.data.cluster)','return np.diag(np.diag(estimate_covariance(self.estimates, names, cluster=self.data.cluster)))',t.test_exact)
dec=drtmle.DRTMLE._arm_decision
mutation('filter',dec,'for family in self._requested_families():','for family in self._requested_families():\n            if family=="qr" and "Q" not in self.guard: continue',lambda:t.test_diagnostics(('g',)))
mutation('inherit',dec,'self.reduced_mechanism_residual_learner, self.outcome_learner','self.reduced_mechanism_residual_learner, self.treatment_learner',t.test_reader)
mutation('bivariate',dec,'2 if self.reduction','1 if self.reduction',t.test_reader)
mutation('inactive',dec,'for family in self._requested_families():','for family in ("qr","gr1","gr2"):',t.test_reader)
mutation('support',_support.classify,'not decision.declared and decision.notice','False and decision.notice',t.test_all_slots_trial)
for label,test in [('declared',lambda:t.test_defaults(True,True,'ate')),('estimated',lambda:t.test_defaults(True,False,'ate')),('registered',t.test_registered)]:
    mutation('foldwise '+label,dec,'elif _uses_foldwise(', 'elif False and _uses_foldwise(',test)
