import numpy as np,pandas as pd,warnings
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import dumps,loads
from cleverly.interventions import Rule,Static
from sklearn.linear_model import LogisticRegression
from tests.unit.test_constant_level import _subtract,_slopes
def assign(h):return h["W"]
def read(e):
    m=getattr(e,'_mar',None)
    return (e.inference,e._restored,e.support.label,e.psi,getattr(e,'_before_mar',e._added),None if m is None else m.gross,e._added,tuple(e.ci) if e.supplies_inference else None)
def show(tag,items):
    for n,e in items.items():
        print(tag,n,*read(e),flush=True)
        if getattr(e,'_mar',None) is not None:
            assert e._added==(max(e._before_mar,e._mar.gross) if e.supplies_inference else e._before_mar)
def run(count,value):
    i=np.arange(1200)
    w,a=i%2,(i//2)%2
    y=((i//4*37+w*7+a*5)%101 < 30+10*w+20*a).astype(float)
    mask=(a==1)&(w==1)
    y[mask]=value
    obs=i%11!=0
    obs[mask]=False
    obs[np.flatnonzero(mask)[:count]]=True
    d=pd.DataFrame(dict(W=w,A=a,V=(i//4)%7,Y=np.where(obs,y,np.nan),R=obs.astype(int)))
    m=TMLE(interventions=[Static(0),Rule(assign,"r",rule_kind="known")],estimands=["ey_regime","ate_regime"],reference="always 0",cross_fit=False,outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),missingness_learner=LogisticRegression(),random_state=987643,simultaneous=False,n_bootstrap=3)
    print('responders',count,'value',value)
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always')
        f=m.fit(d,outcome='Y',treatment='A',delta='R',covariates=['W','V']).single()
        names=['ey_regime[r]','ey_regime[always 0]']
        def derive(f):
            return dict(diff=f.contrast(_subtract,names,gradient=_slopes),rr=f.ratio(*names,kind='rr'),odds=f.ratio(*names,kind='or'))
        public=f.estimates|derive(f)
        show('fit',public)
        saved=loads(dumps(f))
        loaded=saved.estimates|derive(saved)
        assert [read(x) for x in public.values()]==[read(x) for x in loaded.values()]
        replay,_=saved.estimator.retarget(saved.data,saved.nuisance,estimands=saved.config.estimands)
        show('retarget',replay)
        print('save equal, bootstrap failures',f.bootstrap.n_failed,'refit',m._bootstrap_point_estimates(f.data,None,f.config.estimands))
        print('warnings',sorted(set(x.category.__name__ for x in ws)))
for n,v in [(0,0),(1,0),(3,0),(3,1),(240,0)]:run(n,v)
