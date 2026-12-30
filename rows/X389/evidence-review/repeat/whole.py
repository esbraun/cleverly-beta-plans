from pathlib import Path
exec(Path('plans/rows/X389/evidence-review/change/dangling.py').read_text().split('from cleverly.estimators import')[0])
from cleverly.datasets import make_longitudinal_competing
from cleverly.estimators.serialize import dumps,loads
from dataclasses import fields
import joblib, numpy as np
def check(tag,design,question,method='tmle',**changes):
 try:
  with warnings.catch_warnings(record=True) as log:
   warnings.simplefilter('always')
   kw={**opts,**changes}
   if method in ['ipw','gcomp']:
    kw.update(cross_fit=False,n_folds=1)
    for k in (['outcome_learner','pseudo_learner'] if method=='ipw' else ['treatment_learner','censoring_learner']):kw.pop(k)
   r=c.CausalStudy(f,design=design).estimate(question,method=method,**kw)
  w=[(x.category.__name__,str(x.message)) for x in log]
  path=Path('scratch')/(tag+'.bin')
  import pickle
  if sys.argv[1]=='base':path.write_bytes(pickle.dumps((dumps(r),w)))
  else:
   blob,old=pickle.loads(path.read_bytes())
   b=loads(blob)
   print(tag,'warnings',w==old,'diff',[x.name for x in fields(r) if joblib.hash(getattr(b,x.name))!=joblib.hash(getattr(loads(dumps(r)),x.name))])
  for v in (r,loads(dumps(r))):
   for d in v.repeats:
    a=E._refit_bound(v,d,v.config.g_bounds)
    assert E._fitted_replay_matches(v,d,a),tag
  print(tag,'ok')
 except Exception as x: print(tag,type(x).__name__,str(x)[:150])
plans={'never':0,'always':1}
for comp in [False,True]:
 if comp:
  f,_=make_longitudinal_competing(n=220,seed=41)
  cols.update(outcome={'relapse':('R1','R2'),'death':('D1','D2')})
 design=c.LongitudinalTreatment(**cols)
 for i,(cls,h,rp,m) in enumerate([(c.RegimeMean,None,1,'tmle'),(c.RegimeContrast,(2,),1,'tmle'),(c.RegimeMean,(2,),2,'tmle'),(c.RegimeContrast,None,2,'tmle'),(c.RegimeMean,None,1,'sdr'),(c.RegimeMean,None,1,'ipsi'),(c.RegimeMean,None,1,'ipw'),(c.RegimeMean,None,1,'gcomp')]):
  q=cls(plans,reference='never',horizons=h,**({'restricted_horizons':(2,)} if i<5 else {}))
  check(('cr' if comp else 'surv')+str(i),design,q,m,**({'repeats':rp} if rp>1 else {}))

