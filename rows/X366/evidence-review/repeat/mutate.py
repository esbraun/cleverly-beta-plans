from common import *
import inspect,textwrap
from cleverly.interventions.learned import LearnedRule
def edit(func,old,new):
 src=textwrap.dedent(inspect.getsource(func))
 assert old in src
 scope=func.__globals__.copy()
 exec('from __future__ import annotations\n'+src.replace(old,new),scope)
 return scope[func.__name__]
def call(fn):
 try: fn();return 'ok'
 except Exception as ex:return type(ex).__name__+' '+str(ex)[:42]
class Bomb(LinearRegression):
 def fit(self,*args,**kw):raise RuntimeError('learner')
seed=int(np.random.SeedSequence(0).generate_state(3)[2])%(2**31-1)
lab=random_partition(n,5,seed=seed).assignment
z=d.assign(w=(lab!=0)*1.)
orig=TMLE._refuse_folds_without_a_value
for check in [orig,lambda *args,**kw:None]:
 TMLE._refuse_folds_without_a_value=check
 print('T1',call(lambda: fit(z,cv_evaluation=True,repeats=3,outcome_learner=Bomb())))
 zz=d.assign(w=(random_partition(n,5,seed=0).assignment!=0)*1.)
 print('learned',call(lambda: fit(zz,('ey_learned_rule',),learned_rule=LearnedRule(),outcome_learner=Bomb())))
TMLE._refuse_folds_without_a_value=orig
bb=fit(d.assign(s=np.arange(n)%2),cv_evaluation=True,cols={'strata':'s'})
ix=next(iter(bb.nuisance.folds))[1]
w=np.ones(n);w[ix]=a[ix]|(ix%2)
fn=TMLE._retarget_detailed
for f in [fn,edit(fn,'refuse_empty_stratum_folds(data, (nuisance.folds,))','pass')]:
 TMLE._retarget_detailed=f
 print('T2',call(lambda: bb.estimator.retarget(bb.data.with_weights(w,estimated=False),bb.nuisance,estimands=('ate',))))
TMLE._retarget_detailed=fn
tiny=d.assign(w=np.where((random_partition(n,5,seed=0).assignment==0)&(a==1),1e-300,1.))
for check in [orig,edit(orig,'0.0 < share < 1.0','0.0 < share')]:
 TMLE._refuse_folds_without_a_value=check
 print('T4',call(lambda: fit(tiny,('att',),targeting_scheme='fold',outcome_learner=Bomb())))
TMLE._refuse_folds_without_a_value=orig
fn=CTMLE._repeat_draws
for f in [fn,TMLE._repeat_draws]:
 CTMLE._repeat_draws=f
 print('T6',call(lambda:fit(z,cls=CTMLE,repeats=3,selection_folds=5,outcome_learner=Bomb())))
CTMLE._repeat_draws=fn
part=CTMLE._selection_partition
seen=[]
def trace(self,data,seed):
 f=part(self,data,seed)
 seen.append((seed,tuple(f.assignment)))
 return f
CTMLE._selection_partition=trace
for kw in [dict(repeats=2),dict(random_state=None,patience=2),dict(selection_split=lab)]:
 seen.clear()
 print('trace',call(lambda:fit(d,cls=CTMLE,selection_folds=5,**kw)),len(seen),len(set(seen)),[seen.index(s) for s in seen])
for k in [15]:
 expected=[]; got=[]
 for seed in range(k):
  a1=np.random.default_rng(seed).integers(2,size=300)[:60]
  rng=np.random.default_rng(seed); xx=rng.integers(2,size=60)
  w=(rng.random(60)>=(.2 if seed%2 else .7))*rng.uniform(.5,2,60)
  frame=pd.DataFrame(dict(y=5+a1+rng.normal(size=60),x=xx,a=a1,w=w))
  cells=[len(set(a1[j[w[j]>0]])) for _,j in random_partition(60,8,seed=seed)]
  for scheme in ('fold','pooled'):
   for cv in [True,False]:
    for t in ('ate','att','ey_obs','par'):
     want=(cv and 0 in cells) or (t=='att' and (cv or scheme=='fold') and 1 in cells)
     expected.append(want)
     try:
      e=fit(frame,(t,),cv_evaluation=cv,targeting_scheme=scheme,random_state=seed,n_folds=8).estimates[t]
      assert np.isfinite([e.psi,e.variance]).all()
      got.append(False)
     except Exception as ex:
      got.append(True)
      if not want:print(seed,scheme,cv,t,str(ex)[:55])
  for t in ('ate','att','ey_obs','par'):
   assert np.isfinite(fit(frame,(t,),cross_fit=False).estimates[t].psi)
 print('T7',sum(expected),sum(got),sum(x!=y for x,y in zip(expected,got)))