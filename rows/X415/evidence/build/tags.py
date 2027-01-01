import inspect
import cleverly.estimators as p
import cleverly.longitudinal as l
import cleverly.survival as t
from tests.unit import _capability_sweep_support as s, _riesz_kinds as r
from tests.unit.test_sweep_coverage import covered
for mod in (p,l,t):
 print(sorted(k for k in mod.__all__ if inspect.isclass(getattr(mod,k)) and callable(getattr(getattr(mod,k),'fit',None))))
for line in open('plans/rows/X415/plan.md'):
 if ' | ' in line and line[0].islower():
  name=line.split()[0]
  build=getattr(r if name.startswith(('analytic','direct')) else s,'fit_'+name)
  if name=='sdr':
   build=lambda:l.SDR({'always':1,'never':0},reference='never',**s._longitudinal_settings(n_folds=5)).fit(s.make_longitudinal(n=400,seed=12)[0],**s.LONGITUDINAL_COLUMNS)
  if name=='curve_projection':
   build=lambda:s._conditional_contrast().estimate(**(s._logistic_two_fold()|dict(n_folds=5))).effect_curve()
  a=build()
  print(name,sorted(x for x in covered(a) if x.startswith(('method:', 'result:', 'engine:'))),list(getattr(a,'estimates',{})),list(vars(a)) if hasattr(a,'__dict__') and hasattr(a,'in_sample') else '')
