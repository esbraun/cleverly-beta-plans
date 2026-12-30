"""Paired ordinary fits straddling the gate in resamples only."""
from stable import *
from tests.unit import test_projection_fold_rank as t
from cleverly.estimators.serialize import dumps,loads
def boot(d,columns):
    x=t.fit(d,columns=columns,cross_fit=False,n_bootstrap=60,**t.msm(additive=True)).single()
    name=list(x.estimates)[-1]
    e=x.estimates[name]
    print(name,e.psi,e.support.label,x.bootstrap.n_failed,x.bootstrap.n_unidentified,e.bootstrap.ci,
          x.contrast(lambda v:v[0],[name]).bootstrap.ci,flush=True)
def run():
    i=np.arange(t.N)%2
    d=t.frame([0,1,2,3]).assign(S=i)
    boot(d.assign(V=100+20*i+(1+.4*i)*d.V),dict(strata='S'))
    z=np.random.default_rng(388).normal(size=t.N)
    for m in [305,310,315]:
        boot(t.frame([0]).assign(V=m+z),{})
    v=5e3*np.random.default_rng(0).normal(size=t.N)
    v[t.FOLDS[0]]*=10
    x=t.fit(t.frame([0]).assign(V=v),targeting_scheme='fold',**t.msm(additive=True)).single()
    print('fold',bool(x.cv_targeting.fold_evaluated),list(x.estimates.values())[-1].psi,flush=True)
if __name__=='__main__':
    for which in ['base','trial']:
        print(which)
        if which=='trial': patch()
        try: run()
        except Exception as err: print(type(err).__name__,str(err)[:250])
