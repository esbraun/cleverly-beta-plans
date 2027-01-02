import warnings
from tests.studies.x428 import data,fit
from cleverly.estimators.serialize import loads,dumps
from cleverly.sensitivity.missingness import _tilt_targets
from cleverly.sensitivity._tilt_targeting import targeted_tilt_estimates
warnings.simplefilter('ignore')
keys=('ey0','ey_obs','par','paf')
def show(mode,m):
 for k in keys[2:]:
  x=m[k]
  print(mode,k,x.inference,x._level_loss,getattr(x._contrast,'grouped',None),x._added,x.ci if x.supplies_inference else '-',flush=True)
for arm in (0,1):
 for whole in (False,True):
  for empty in (False,True):
   d,_=data('ordinary','ids',[721199,53])
   mask=(d.A==arm)&(whole|(d.W==1))
   if empty:d.loc[mask,['Y','R']]=[float('nan'),0]
   else:d.loc[mask & d.R.eq(1),'Y']=0
   print('arm whole empty',arm,whole,empty)
   try:
    f=fit(d,keys,id='Z')
    show('fit',f)
    g=loads(dumps(f))
    show('load',g)
    for gamma in (0.,1.):
     try:
      t,_=targeted_tilt_estimates(g,g.repeats[0],list(_tilt_targets(g).values()),gamma,dict.fromkeys(g.data.arm_codes,1.))
      show('tilt'+str(gamma),t)
     except ValueError as ex:print('tilt',gamma,type(ex).__name__,ex)
    u,_=g.estimator.retarget(g.data,g.nuisance,estimands=keys)
    show('retarget',u)
    b=fit(d,keys,id='Z',opts={'n_bootstrap':4})
    show('boot',b)
    print('failed',b.bootstrap.n_failed)
   except ValueError as ex:print(type(ex).__name__,ex)
