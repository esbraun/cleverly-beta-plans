from tests.unit.test_simulated_confounding_longitudinal import (
 _ltmle,_panel,COLUMNS,CONTRAST,ConfounderStrengthGrid,simulated_confounding)
from cleverly.learners import random_partition
g=ConfounderStrengthGrid(treatment=(0.,),outcome=(0.,1e-9))
for v,b in [(5,1),(2,3)]:
 r=_ltmle(n_folds=v,repeats=b,q_bounds=(-10.,10.)).fit(_panel(seed=0),**COLUMNS)
 f=tuple(random_partition(400,v,seed=i+17) for i in range(b))
 q=r.estimator.refit(r.data,frozen_folds=f)
 for a in (r,q):
  x=simulated_confounding(a,CONTRAST,grid=g,random_state=3)
  print(v,[d.seed for d in a.repeats],x.refit_folds,x.complete,
        x.cells[0].estimate,x.cells[1].estimate,x.cells[1].failure)
  try:
   t=a.diagnostics.refute(estimand=CONTRAST,tests=('random_common_cause',),n_replicates=3,random_state=3)
   print(t.tests[0])
  except Exception as e:print(str(e)[:250])
