import numpy as np, warnings, dataclasses
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression
from splice import S,law,frame_of,E
warnings.simplefilter('ignore')
d=law.DESIGNS_BY_NAME['k2_l2_censored_end']
nodes=law.columns(d)
frame=frame_of((d.name,'equal40',20),0)
ship=E.boundary_loadings
def old(*a,**kw):
 x=ship(*a,**kw)
 return dataclasses.replace(x,loadings=x.decision) if x else x
for family in ('ltmle_cross_fitted','ltmle_in_sample'):
 for mode in ('zero','bound','limit','one','weighted'):
  f=frame.copy()
  if mode in ('bound','limit'): f.loc[(f.A1==1)&(f.A2==1)&f.Y.notna(),'Y']=0
  for b in (ship,old):
   E.boundary_loadings=b
   est=S.subject(d,20,family,'estimated',exclude=('first','rule','adverse','stochastic'))
   if mode in ('zero','one'): est.outcome_learner=DummyClassifier(strategy='constant',constant=int(mode=='one'))
   if mode=='bound':
    est.node_bounds={1:(.15,.85)}
    est.pseudo_learner=LinearRegression()
   kw={}
   if mode=='weighted':
    est.outcome_learner=DummyClassifier(strategy='constant',constant=0)
    est.regimens=S.subject(d,20,family,'estimated').regimens
    kw['weights']='mass'
    f['mass']=np.where(np.arange(len(f))%7,1.,0.)
   try:
    r=est.fit(f,id=law.ID,**nodes,**kw)
    for n,x in r.estimates.items():
     if x.node:
      if n=='ey_regimen[always]' and mode=='zero' and b==ship: print('reason',x.support.reason)
      print(family,mode,b.__name__,n,round(x.psi,7),x.inference,x.support.label,x.estimand_floor,round(x.node.node_variance,8),round(x.node.decision_variance,8),[(k,v) for k,v in x.to_dict().items() if k in ('ci_lower','ci_upper','lower','upper')])
    if mode in ('zero','limit'):
     try:
      x=r.ratio('ey_regimen[always]','ey_regimen[never]')
      print('ratio',x.psi,x.inference,x.node is not None,x.to_dict().get('ci_lower'),x.to_dict().get('ci_upper'))
     except Exception as e: print(type(e).__name__,str(e)[:100])
   except Exception as e: print(type(e).__name__,str(e)[:180])

