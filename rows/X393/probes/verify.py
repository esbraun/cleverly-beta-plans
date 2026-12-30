"""Apply whole-child failure inside production variance assembly. Compare fitting alone."""
from unittest.mock import patch
from cleverly.longitudinal import estimator as module
from cleverly.estimators.serialize import dumps,loads
from oracle import run,settled,se,one
import numpy as np
import time
original=module.refit_estimates
start=time.process_time()
for seed,key,value in [(39301,'zero',0),(39302,'one',1),(39313,'zero',0),
                       (39317,'zero',0),(39327,'one',1)]:
    opts=dict(route='L',seed=seed,J=18,p=.04)
    both=dict(regimens={'one':[1],'zero':[0]})
    x,c,w=run(**opts,**both)
    assert len(c)==18 and settled(x)
    ids=[i for i,a in enumerate(c) if not settled(a)]
    assert len(ids)==1
    name=f'ey_regimen[{key}]'
    e=x[name]
    alone,children,_=run(**opts,regimens={key:[value]})
    assert settled(alone) and all(map(settled,children))
    assert np.allclose([v[name].psi for v in c],[v[name].psi for v in children],atol=1e-13,rtol=0)
    assert abs(se('L',alone,children)-e.std_error)<1e-12
    assert np.allclose(alone[name].ci,e.ci,atol=1e-12,rtol=0)
    def trial(estimates,refits,*args,**kwargs):
        assert len(refits)==18
        assert all(i==j and np.isclose(items[name].psi,c[i][name].psi) for j,(i,items,_) in enumerate(refits))
        return original(estimates,[(i,None,'the targeting did not converge') if i in ids else
                                   (i,items,msg) for i,items,msg in refits],*args,**kwargs)
    with patch.object(module,'refit_estimates',trial):
        y,d,v=run(**opts,**both)
    assert ids==[i for i,a in enumerate(d) if not settled(a)]
    after=loads(dumps(y))[name]
    assert abs(after.psi-e.psi)<1e-13 and not after.supplies_inference
    assert after.inference=='replicate_refit_plugin'
    print(seed,key,ids,e.psi,e.std_error,e.ci,after.inference,after.replicate.failures,
          'covers',e.ci[0]<=.04<=e.ci[1],flush=True)
print('CPU seconds',time.process_time()-start)
