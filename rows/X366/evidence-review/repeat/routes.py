from common import *
from cleverly.interventions.learned import LearnedRule
def ret(b,u,t,w):
 try:
  z=b.data.with_weights(w,estimated=False)
  v=b.estimator.retarget(z,u,estimands=(t,))[0]
  v=next(iter(v.values()))
  return (round(v.psi,10),round(v.std_error,10))
 except Exception as e: return type(e).__name__+' '+str(e)[:42]
for scheme in ('pooled','fold'):
 t='ey_learned_rule'
 b=fit(t=(t,),learned_rule=LearnedRule(),targeting_scheme=scheme)
 ix=next(iter(b.nuisance.folds))[1]
 w=np.ones(n);w[ix]=0
 for eps in [0,1e-10,1]:
  print(scheme,eps,ret(b,b.nuisance,t,w+(w==0)*eps))
for col in ('id','strata','plain','att'):
 s=np.arange(n)%2
 opts=dict(cv_evaluation=True,repeats=2,cols={col:'s'} if col in ('id','strata') else {})
 t='att' if col=='att' else 'ate'
 try: b=fit(d.assign(s=np.arange(n)//2 if col=='id' else s),(t,),**opts)
 except Exception as e: print(col,type(e).__name__,str(e)[:110]);continue
 print(col,len(b.repeats))
 for i,rr in enumerate(b.repeats):
  u=rr.nuisance
  ix=next(iter(u.folds))[1]
  w=np.ones(n)
  for how in ['orig','fold','one','arm','cell','onecell','back']:
   w[ix]={'fold':0,'one':(ix//2==ix[0]//2),'arm':a[ix],'cell':s[ix],'onecell':s[ix]|a[ix]}.get(how,1)
   print(col,i,how,ret(b,u,t,w))
class Bomb(LinearRegression):
 def fit(self,*args,**kwargs): raise RuntimeError('learner ran')
seed=int(np.random.SeedSequence(0).generate_state(2)[1])%(2**31-1)
f=random_partition(n,5,seed=seed)
z=d.copy(); z.loc[next(iter(f))[1],'w']=0
for kw in [dict(repeats=2),dict(selection_split=f.assignment)]:
 try: fit(z,cls=CTMLE,selection_folds=5,outcome_learner=Bomb(),**kw)
 except Exception as e: print(type(e).__name__,str(e)[:115])