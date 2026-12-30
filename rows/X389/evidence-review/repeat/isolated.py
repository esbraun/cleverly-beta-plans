from pathlib import Path
exec(Path('scratch/mutants.py').read_text().split('for test,args')[0])
for key in ['part.name','part.support.label','part.support.evidence']:
 old='part.name, part.support.label, part.support.evidence'
 for h in [None,(2,)]:
  trial(key+str(h),hidden,('RegimeContrast',h),(E,'_fitted_replay_matches',old,old.replace(key,'None')))
trial('listing',offer,(),(I,'_design_methods','refusal = refusal or gformula_refusal','pass'))
trial('fit only',offer,(),(E.ParametricGFormula,'_refuse_design','_check_gformula_plans(data, plans)','pass'))
for tag,a in [('copy','for name in built:'),('restore','components[name, index] = original')]:
 trial(tag,levels,(1,),(E._SequentialEstimator,'_with_restricted',a,'for name in ():' if tag=='copy' else 'pass'))
for count in (1,2):
 with pytest.MonkeyPatch.context() as p:
  fn=levels
  src=inspect.getsource(fn).replace('57.5','58.0')
  ns={}
  exec('from __future__ import annotations\n'+src,vars(B),ns)
  ns[fn.__name__](count,p)
  print('floor 58',count,'pass')

