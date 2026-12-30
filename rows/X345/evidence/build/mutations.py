"""Replace a single function body in memory. Restore it before the next case."""
import inspect, types, textwrap, sys, warnings
from importlib import import_module
from pathlib import Path
import cleverly, pytest
from tests.unit import test_constant_arm_any_outcome as t
warnings.filterwarnings("ignore")
print(Path(cleverly.__file__).relative_to(Path.cwd()))
def check(tag,fn,args,path,old,new):
    if len(sys.argv)>1 and tag not in sys.argv[1:]:return
    module,qual=path.split(':')
    obj=t if module=="tests" else import_module('cleverly.'+module)
    for name in qual.split('.'):obj=getattr(obj,name)
    original=obj.__code__
    src=textwrap.dedent(inspect.getsource(obj))
    assert old in src,(tag,old)
    modulecode=compile(src.replace(old,new,1),'<mutation>','exec')
    changed=next(c for c in modulecode.co_consts if isinstance(c,types.CodeType) and c.co_name==obj.__name__)
    def run():
        with pytest.MonkeyPatch.context() as m:
            getattr(t,'test_'+fn)(*[m if x=='patch' else x for x in args])
    try:
        run()
    except Exception as exc:
        print(tag,'CONTROL ERROR',type(exc).__name__,str(exc)[:90]);return
    try:
        obj.__code__=changed
        run()
    except (AssertionError,pytest.fail.Exception):print(tag,'FAIL as expected')
    except Exception as exc:print(tag,'ERROR',type(exc).__name__,str(exc)[:120])
    else:print(tag,'SURVIVED')
    finally:obj.__code__=original
tm='estimators.tmle:'
est=tm+'TMLE._estimates_for'
iv='inference.influence:'
last='longitudinal.sequential:constant_last_outcome'
curve='targeting_curves:targeting_fit'
def point(tag,old,new):check(tag,'t1_read_arms',(5.,('att',),'patch'),est,old,new)
point('T1_binary','checks_cells = cell_rows is not None','checks_cells = cell_rows is not None and data.family == "binomial"')
point('T1_guard','if checks_cells:\n                    assert cell_rows','if checks_cells and (bounds is not None or recorded is not None or coefficient):\n                    assert cell_rows')
for label,val in [('exact','0.0'),('wide','1e-8 * scale'),('own','8 * np.finfo(float).eps * np.max(np.abs(values),initial=0.)')]:
    check('T2_'+label,'t2_scale',(5.,),iv+'one_value','8 * np.finfo(float).eps * scale',val)
check('T3','t3_pairs',(True,0.),est,'context.outcome_arms.get(estimate.name, frozenset(codes))','frozenset(codes)')
check('T4','t4_treated',(5.,),est,'bool(cells & arms)','bool(cells & arms & {reference})')
check('T5','t5_fixed_level',(False,5.),est,'targeted_rows(data, intermediate_value)','data.observed')
for var in ('weights','observed'):
    check('T6_'+var,'t6_scored',(5.,),iv+'constant_outcome_cells',f'if {var} is not None:', 'if False:')
check('T7','t7_stratum',(5.,{'cv_evaluation':True}),tm+'_carry_cell_status','constant = source is not None','constant = False and source is not None')
check('T8','t8_regimes',(5.,),est,'checks_cells = cell_rows is not None','checks_cells = cell_rows is not None and data.family == "binomial"')
check('T10_guard','t10_declared_iptw',(5.,),'estimators.iptw:AdaptiveIPTW._targets','constant_cell=constant','constant_cell=False')
check('T10_rebuild','t10_declared_iptw',(5.,),'estimators.iptw:AdaptiveIPTW._assemble','inference=estimate.inference,','')
for label,expr in [('all','c'),('other','a if k==0 else c')]:
    check('T11_'+label,'t11_mediation',(5.,),'estimators.mediation:MediationTMLE._static_estimates','a if k < 2 else c',expr)
check('T12','t12_trial',(5.,),'estimators.atmle_result:_trial_status','data.source == 1','data.source >= 0')
check('T13','t13_score',(5.,),'effect_curves:_SilentScores.constant_arm','return bool(constant_outcome_cells','return self._binary and bool(constant_outcome_cells')
check('T14','t14_panel',(5.,'LTMLE'),last,'return one_value','return False and one_value')
check('T14_repeat','t14_repeated',(5.,'LTMLE'),last,'data.is_survival','data.is_repeated or data.is_survival')
check('T14a_clever','t14a_clever',(5.,),last,'& (step.clever != 0)','')
check('T14a_one','t14a_mixed',(5.,),last,'return one_value','return np.unique(data.treatment[scored]).size == 1 and one_value')
check('T14a_level','t14a_mixed',(5.,),last,'outcome[scored]','outcome[scored & (data.treatment[:,0]==0)]')
check('T14b','t14b_separation',(),'longitudinal.sequential:constant_nodes','if fit.hazard_clever is not None:', 'if fit.steps:return (fit.horizon,)\n    if fit.hazard_clever is not None:')
check('T15','t15_carried_prediction',(),last,'return one_value','return any(np.ptp(s.pseudo_outcome)==0 for s in fit.steps) or one_value')
for tag,old,new,j in [('whole','if not withheld:', 'if withheld: return replace(check,rows=())\n    if not withheld:',2.),('none','if not withheld:', 'if withheld:',.5),('bar','else float(part.thresholds[j])','else row.threshold',2.),('fold','if record is fit and record.folds','if False and record is fit and record.folds',.5)]:
    check('T16_'+tag,'t16_columns',(5.,'fold' if tag=='fold' else 'pooled',j,False),tm+'_score_equations',old,new)
check('T16_signed','t16_signed',(),'_support:score_reason','abs(float(row.score))','float(row.score)')
check('T17','t17_floor',(5.,),'estimators._outcome_floor:constant_arm_rows','if data.treatment_kind ==','if data.family!="binomial":return None\n    if data.treatment_kind ==')
check('T19','t19_patterns',(5.,),tm+'_coefficients_on_constant_cells','limit=terms','limit=terms-1')
for label,old,new in [('none','if not values.size or one_value(values, scale):','if False:'),('whole','arm & rows','arm'),('top','or constant(share < 1)','')]:
    check('T20_'+label,'t20_sets',(False,5.),curve,old,new)
check('T2_scaled','t2_original_units',(),last,'outcome = data.outcome_at(fit.horizon)','outcome = step.pseudo_outcome')
for kind in ('refit','jackknife'):
    check('T9_'+kind,'t9_design',(5.,kind),'inference.cluster_jackknife:refit_withheld','status in PARAMETER_STATUSES','False and status in PARAMETER_STATUSES')
for fast in (True,False):
    check('T9_boot_'+str(fast),'t9_bootstrap',(5.,fast,'patch'),'inference.bootstrap:_run_draws','return call(draw)','return None if draw is design.draws[0] else call(draw)')
check('T11_natural','t11_incremental',(5.,'V'),'estimators.mediation:MediationTMLE._incremental_estimates','k != 0 or data.has_confounder','k != 0')
check('T14_msm','t14_msm',(5.,),'longitudinal.estimator:_msm_estimates','if any(constant) and np.any','if False and np.any')
check('T14_pool','t14_pooled',(5.,),'longitudinal.gformula:_constant_nodes','if one_value(values,','if True or one_value(values,')
for consumer in ('saved','contrast','band','omitted_confounding','marginal_bounds','evalue'):
    check('T18_'+consumer,'t18_consumers',(5.,consumer),'tests:test_t18_consumers','if consumer == "saved":','fit=replace(fit,estimates={**fit.estimates,"att":replace(fit["att"],inference="influence_curve")})\n    if consumer == "saved":')
check('T14_hazard','t14_hazard_msm',(),'longitudinal.estimator:_msm_estimates','constant = [constant_last_outcome(data, fit)','constant = [data.is_survival or constant_last_outcome(data, fit)')
check('T14_terms','t14_msm',(5.,),'longitudinal.estimator:_msm_estimates','if any(constant) and np.any','if terms == measured_terms and any(constant) and np.any')
check('T14b_design','t14b_survey',(5.,),'longitudinal.estimator:_parameter_status','if any(constant_last_outcome','if data.replicates is None and any(constant_last_outcome')
check('T16_stratum','t16_stratum',(5.,),tm+'_score_equations','if arm in cells:', 'if arm==0 or arm in cells:')
check('T16_mechanism','t16_mechanism',(5.,),tm+'_score_equations','if row.kind == "influence curve"', 'if "(mechanism)" in row.name:continue\n        if row.kind == "influence curve"')
check('T17_separation','t17_separated',(5.,),tm+'_separated_outside_constant_arms','constant = constant_arm_rows(result.data, scored)','constant = None if result.data.family!="binomial" else constant_arm_rows(result.data, scored)')
check('T20_anchor','t20_draws_and_ties',(5.,),'targeting_curves:_TargetingRows.score_rows','withheld=WITHHELD["anchor"]','withheld=WITHHELD["constant"]')
check('T20_half','t20_draws_and_ties',(5.,),'targeting_curves:half_sample_draws','target[key][start:stop] = value','target[key][start:stop] = value\n                if start==0:target[key][0]=np.nan')
