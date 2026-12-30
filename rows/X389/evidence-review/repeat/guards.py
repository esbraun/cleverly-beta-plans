from pathlib import Path
exec(Path('scratch/mutants.py').read_text().split('for test,args')[0])
import numpy as np,pandas as pd
from tests.longitudinal_mtp import MIXED_COLUMNS,mixed_regimens
from tests.unit.test_longitudinal_mixed_node_sites import test_every_level_set_read_sits_in_a_reviewed_function as sites
from dataclasses import replace
r=np.random.default_rng(31)
f=pd.DataFrame({k:r.integers(2,size=120) for k in ['Y','F1','F2','W','L2']})
for k in ['D1','D2']:f[k]=r.random(120)
study=cleverly.CausalStudy(f,design=cleverly.LongitudinalTreatment(**MIXED_COLUMNS))
effect=study.identify(cleverly.RegimeMean(mixed_regimens(('dose up',))))
for mode in ['control','mixed','advice']:
 with pytest.MonkeyPatch.context() as p:
  if mode=='mixed':
   edit(p,I,'_design_methods','if any(data.node_kind(time) == "mixed"','if False and any(data.node_kind(time) == "mixed"')
  if mode=='advice':
   x=S.RESTRICTED_IPSI_REFUSAL
   p.setattr(S,'RESTRICTED_IPSI_REFUSAL',replace(x,alternative=x.alternative.replace('horizons= or ','')))
   print(x.alternative==S.RESTRICTED_IPSI_REFUSAL.alternative)
   for t in [False,True]:trial(mode+str(t),restricted,(t,))
   continue
  trial(mode,offer)
  trial('sites',sites)
  m='parametric_gformula'
  print('offered',next(x.available for x in effect.available_methods() if x.name==m))
  for call in [effect.planned_fits,effect.estimate]:
   try:call(method=m)
   except Exception as x:print(call.__name__,type(x).__name__,str(x)[:85])

