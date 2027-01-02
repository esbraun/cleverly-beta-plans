"""Single substitutions in memory, always restore the original function."""
import inspect, textwrap, warnings
import pytest
from cleverly.estimators import targeting as dr
from cleverly.fluctuation import _score as sc, iterative as it, mechanism as mech
from cleverly.riesz import dictionary as dic, diagnostics as diag, direct, targeting, _moments
from tests.unit import test_reduction_alternation as alt, test_stopping_rule as stop, test_drtmle_missing as mar, test_riesz_direct as r, test_riesz_persistence as persist
warnings.simplefilter("ignore")
def call(test,*args):
    with pytest.MonkeyPatch.context() as mp:
        if 'monkeypatch' in inspect.signature(test).parameters:
            test(mp,*args)
        else:
            test(*args)
def check(label,fn,a,b,test,*args):
    src=textwrap.dedent(inspect.getsource(fn))
    assert a in src, (label,a)
    env=dict(fn.__globals__)
    exec('from __future__ import annotations\n'+src.replace(a,b,1),env)
    saved=fn.__code__
    try:
        fn.__code__=env[fn.__name__].__code__
        call(test,*args)
    except (AssertionError,pytest.fail.Exception) as exc:
        print(label,test.__name__,type(exc).__name__,'detected')
    else:
        raise AssertionError("mutation survived: "+label)
    finally:
        fn.__code__=saved
    if fn.__code__ is not saved:
        raise AssertionError(label)
    call(test,*args)
    print(label,'restored')
bar='_negligible_bar(int(np.count_nonzero(weights)))'
for label,fn,old,test,args in [
    ('projection',dr.solve_projection_once,bar,alt.test_zero_mass_reduction_counts,['projection']),
    ('round',dr.solve_with_reduction,'_negligible_bar(k)',alt.test_zero_mass_reduction_counts,['benkeser']),
    ('closing',dr.solve_with_reduction,bar,alt.test_zero_mass_reduction_counts,['drtmle']),
    ('MAR',dr._solve_missing_outcome_reduction,bar,mar.test_zero_mass_missing_bar,[])]:
    check(label,fn,old,'_negligible_bar(data.n)',test,*args)
check('carry',mech.solve_bounded_mechanism,'outside[positive]','outside',alt.test_zero_mass_mechanism_carry)
check('pinned',mech.solve_bounded_mechanism,'at_bound[positive]','at_bound',alt.test_zero_mass_pinned_share)
check('arm loss',dr._solve_missing_observation_mechanism,'positive_rows(weights)','positive_rows(weights*(a==arm))',mar.test_zero_mass_missing_bar)
check('stall',dr._climbing,'if k != n:', 'if False:',alt.test_zero_mass_stall_scale)
units=stop.test_zero_mass_cluster_and_arm_centering
check('cluster',sc.rule_thresholds,'contributions, stop = stop.active(contributions)','pass',units)
check('joint',sc.joint_rule_ratio,'contributions, stop = stop.active(contributions)','pass',units)
check('arm',it._rule_state,'weights[keep] * (keep.sum() / len(keep))','weights[keep]',units)
check('pooled',direct.plan_dictionaries,'if positive is None else positive','if True else positive',r.test_zero_mass_dictionary_support)
check('levels',dic.fit_dictionary,'h[np.ix_(mask, categorical)]','h[:, categorical]',r.test_zero_mass_dictionary_support)
check('ties',dic._ecdf,'side="right"','side="left"',r.test_zero_mass_dictionary_support)
check('fifth',dic.terms_per_column,'int(n_train)','int(n_train)+1',r.test_zero_mass_capacity)
check('schedule',dic.fit_dictionary,'dictionary.at(n_train)','dictionary.at(n_train+1)',r.test_zero_mass_capacity)
check('digest',dic._Knots._check_rows,'_rows_digest(self.rows) != self.digest','False',persist.test_zero_mass_saved_support)
check('tail',diag.tails,'positive_rows(weights, np.asarray(rows, dtype=bool) & (omega != 0.0))','rows',r.test_zero_mass_tail)
check('direction',targeting.check_direction,'rows = positive_rows(weights, rows)','pass',r.test_zero_mass_direction)
check('clips',diag.clipping,'mask = mask & positive','pass',r.test_zero_mass_clips)
check('plug-in',diag.clipping,'targeted_plugin = targeted_plugin[positive]','pass',r.test_zero_mass_clips)
check('balance',diag.direct_diagnostics,'positive_rows(w, representer.folds == fold)','representer.folds == fold',r.test_zero_mass_validation_fold)
for tuning in ('theorem','appendix'):
    check(tuning,_moments.FoldMoments.training,'count += self.count[f]','count += self.count[f]+int(held is not None)',r.test_zero_mass_training,r.DirectRiesz(tuning=tuning))
