from tests.studies import _msm_cumulative_bound_law as l, msm_cumulative_bound as s
import numpy as np
from unittest.mock import patch
for purpose in [2,3]:
 seen={}
 duplicate=0
 active=0
 for phase in [1,2]:
  for j,k in enumerate(l.STREAMS,1):
   for i in range(s.draws(k,phase)):
    seed=int(np.random.SeedSequence([338903,phase,j,i,purpose]).generate_state(1)[0])
    if seed in seen:
     old=seen[seed]
     if old[1]==phase:continue
     duplicate+=1
     folds=l.BLIP|{'C2','C3','S2','S3'}
     used=k in folds and old[0] in folds
     active+=int(used)
     if duplicate==1 or used:
      assert all(int(l.seeds(*idx)[purpose-1].generate_state(1)[0])==seed for idx in (old,(k,phase,i)))
      print(purpose,seed,old,(k,phase,i),'both multifold',used)
    elif phase==1:seen[seed]=(k,phase,i)
 print('purpose',purpose,'cross phase matches',duplicate,'both multifold',active)
with patch.object(l,'ROOT',9392171):
 d=s.pair('C4',13,99)
 rows=s.arm_rows(d)
 print('target',d['bounded']['target'],'truth',rows[0]['truth'],'terms',rows[0]['terms'])
 for a,row in zip(['bounded','reference'],rows):
  raw=d[a]['values'][d['bounded']['target']]
  print(a,'mean',raw['mean'],'dropped names',sorted(set(raw)-set(row)), 'stored fields',sorted(row))
 d['bounded']['target']='msm_regimen[first]'
 print('substituted target',s.arm_rows(d)[0]['truth'],'expected',l.truth('C4')['never'])
