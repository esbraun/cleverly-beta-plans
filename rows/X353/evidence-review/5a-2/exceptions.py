import warnings
warnings.simplefilter('ignore')
from tests.studies import point_survival_properties as P
from splice import S,law,frame_of,E
import dataclasses
from sklearn.dummy import DummyClassifier
class Fixed(DummyClassifier):
 cleverly_learner_family='parametric'
f=P.draw('clustered_t5',2000,42)
print('J',f.id.nunique())
for how in ('original','zero'):
 if how=='zero':
  f.loc[f.A==0,['time','event']]=[5,0]
 r=P.fit_label('clustered_t5',f)
 x=r.estimates['risk_regimen[arm0 @ t=5]']
 print(how,x.psi,x.inference,x.support.label,x.estimand_floor,x.supplies_inference,x.support.reason[:450])
d=law.DESIGNS_BY_NAME['k2_l2_censored_end']
ship=E.boundary_loadings
def old(*a,**kw):
 x=ship(*a,**kw)
 return dataclasses.replace(x,loadings=x.decision) if x else x
for b in [old,ship]:
 E.boundary_loadings=b
 est=S.subject(d,20,'ltmle_cross_fitted','estimated',exclude=('first','adverse','stochastic'))
 est.outcome_learner=Fixed(strategy='constant',constant=0)
 r=est.fit(frame_of((d.name,'equal40',20),0),id=law.ID,**law.columns(d))
 for n,x in r.estimates.items():
  print(n,x.psi,x.inference,x.support.label,x.to_dict().get('ci_lower'),x.to_dict().get('ci_upper'),x.support.reason[:70])
