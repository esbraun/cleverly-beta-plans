"""Shared in-sample check on rows excluded from the assessment."""
import warnings
import numpy as np
from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Modifiers
from tests.unit.test_score_silent_cells import frame,pattern,LogisticRegression
warnings.simplefilter('ignore')
d=frame(pattern(500,0.,1.),seed=381)
d.loc[::5,'wt']=0
curve=.3*d.W.to_numpy()
effect=CausalStudy(d.assign(X=np.where(d.wt==0,9.,curve)),design=PointTreatment(outcome='Y',treatment='A',adjustment=('W','S'),weights='wt')).identify(ConditionalContrast(Modifiers(['S'])))
effect._register_curve(curve)
for call in (effect.assess_score,effect.targeting_curve):
 try:
  r=call('X',computed_from=['W'],score_kind='external',outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),cross_fit=False,random_state=0)
  print(call.__name__,type(r).__name__,r.status)
 except Exception as ex: print(call.__name__,type(ex).__name__,str(ex)[:100])
