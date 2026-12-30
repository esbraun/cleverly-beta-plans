from pathlib import Path
exec(Path('plans/rows/X389/evidence-review/change/mutate.py').read_text().split('for mutate in')[0])
import traceback
hidden=B.test_a_replay_labels_the_levels_that_the_study_report_drops
held=A.test_a_held_treatment_has_no_later_decision
offer=A.test_the_gformula_is_offered_only_for_a_treatment_it_can_draw
def trial(tag,test,args=(),change=None):
 with pytest.MonkeyPatch.context() as p:
  if change:edit(p,*change)
  try:test(*args,*([p] if test in [levels,hidden] else []))
  except (Exception,pytest.fail.Exception) as x:
   t=traceback.extract_tb(x.__traceback__)[-1]
   print(tag,type(x).__name__,t.lineno,t.line[:80])
  else:print(tag,'pass')
for test,args in [(offer,()),(held,(True,None)),(hidden,('RegimeContrast',None)),(hidden,('RegimeMean',(2,)))]:
 trial('control',test,args)
trial('later',held,(True,None),(S.ExplicitAdjustmentProvider,'_identify_longitudinal','refuse_later_decisions(regimens, data.n_times)','pass'))
for tag,a,b in [('missing','    declared_natural(data, plans)','    pass'),('arms','if kind == "tilt"','if False')]:
 trial(tag,offer,(),(E,'_check_gformula_plans',a,b))
trial('mixed',offer,(),(I,'_design_methods','if any(data.node_kind(time) == "mixed"','if False and any(data.node_kind(time) == "mixed"'))
for tag,fn,a,b in [('held levels','_refit_bound','if part.name in held','if False'),('copies','_fitted_replay_matches','and copies(reported) == copies(replay.estimates)',''),('shown','_refit_bound','support=shown[name].support','support=result.estimates[name].support')]:
 trial(tag,hidden,('RegimeContrast',None),(E,fn,a,b))
for field in ['support','components']:
 for cls in ['RegimeMean','RegimeContrast']:
  trial(field+cls,hidden,(cls,(2,)),(I,'_estimate_longitudinal','draw.replaced_'+field+'.items()\n                if name in estimates','draw.replaced_'+field+'.items()'))
for tag,fn,a,b in [('rows','_refit_bound','(estimate, *(estimate.components or ()))','(estimate,)'),('main','_with_restricted','estimates = {**result.estimates, **built}','estimates = {**result.estimates, **{n: replace(v,components=None) for n,v in built.items()}}'),('lookup','_with_support_of','truncation[source.support.row]','truncation[fitted.support.row]')]:
 for count in [1,2]:
  trial(tag+str(count),levels,(count,),(E if tag!='main' else E._SequentialEstimator,fn,a,b))

