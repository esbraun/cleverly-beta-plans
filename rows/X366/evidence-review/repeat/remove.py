from common import *
exec(open('scratch/mutate.py').read().split('class Bomb')[0])
import cleverly.inference.results as res
import importlib
bootmod=importlib.import_module('cleverly.inference.bootstrap')
for scheme in ('pooled','fold'):
 t='ey_learned_rule'
 b=fit(t=(t,),learned_rule=LearnedRule(),targeting_scheme=scheme)
 u=b.nuisance; w=np.ones(n);w[next(iter(u.folds))[1]]=0
 est,fl=b.estimator.retarget(b.data.with_weights(w,estimated=False),u,estimands=(t,))
 Q=next(iter(fl.values())).targeted
 P=np.column_stack([Q.arms[l] for l in Q.levels])
 val=np.average((P*u.regimes.values[:,:,0]).sum(1),weights=w)
 print('oracle',u.scaler.unscale_level(val),next(iter(est.values())).psi)
lab=random_partition(n,5,seed=0).assignment
z=d.assign(w=(np.arange(n)<24)*1.)
orig=TMLE._submodel
TMLE._submodel=edit(orig,'if not np.any(data.weights[test] > 0.0):','if False:')
b=fit(z,('att','atc'),targeting_scheme='fold',n_bootstrap=60)
for k,v in b.bootstrap.draws.items():print('T3 no rescue',k,len(v),np.max(abs(v-np.load('scratch/'+k+'.npy'))))
TMLE._submodel=orig
idx=np.array([t for _,t in random_partition(n,10,seed=0)])
w=np.zeros(n);w[idx[:,0]]=1
def allfail():
 return fit(d.assign(w=w),('ey_obs',),cv_evaluation=True,n_folds=10,n_bootstrap=10)
b=allfail();q=b.bootstrap
print(q.n_failed,q.n_weightless,q.withheld_reason)
fn=res.derived_bootstrap
for f in [fn,edit(fn,'n_weightless=bootstrap.n_weightless','n_weightless=0')]:
 print('derived',f(b.estimates,q,['ey_obs'],lambda x:x[0],alpha=.05).withheld_reason)
orig=bootmod._run_draws
bootmod._run_draws=edit(orig,'if not successes and not (n_weightless and targets):','if not successes:')
print('T3 no R5',call(allfail))
bootmod._run_draws=orig
TMLE._refuse_folds_without_a_value=lambda *args,**kw:None
script=open('scratch/mutate.py').read()
exec(script[script.index('for k in [15]'):].replace('got.append(True)','got.append(type(ex).__name__ in ("DataError","_WeightlessFoldError"))'))
