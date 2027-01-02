import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import Rule,Static
from cleverly.estimators.serialize import dumps,loads
from cleverly.inference.results import smooth_contrast,linear_functional
from cleverly.inference.multiplier import band_member
from cleverly.longitudinal.estimator import _refit_bound
from tests.unit.test_level_bound import _gain,spaced
from tests.unit.test_constant_level import _event_paths
def check(tag,es,keys,cluster=None):
    for d in (.5,1.,2.,7.):
        a,b=(linear_functional(es,dict(zip(keys,[w,-w])),cluster=cluster,n=es[keys[0]].n,name="gain",scale="difference",own_target=True) for w in [d,-d])
        assert a.supplies_inference==b.supplies_inference
        if a._restored:
            assert b._restored and not band_member(b)
            assert b.ci==(-a.ci[1],-a.ci[0]),(tag,d,a.ci,b.ci)
            assert not smooth_contrast({'x':b},lambda p:p[0]*2,['x'],n=b.n).supplies_inference
            v=smooth_contrast(es,lambda p:d*(p[1]-p[0]),keys,n=b.n,gradient=lambda p:np.array([-d,d]))
            assert np.allclose(v.ci,b.ci,rtol=1e-9,atol=1e-10)
    print(tag,a.inference,b.inference,b._restored,flush=True)
for tag in ('weighted','cluster','missing','strata','repeats'):
    i=np.arange(1200)
    w,a=i%2,i//2%2
    y=((i//4*37+w*7+a*5)%101<30+10*w+20*a).astype(float)
    y[(a==1)&(w==1)]=0
    data=pd.DataFrame(dict(W=w,A=a,V=i//4%7,Y=y,wt=1+i%3,cl=i//8,S=i//8%2,obs=(i%17!=0).astype(int)))
    if tag=='missing':data.loc[data.obs==0,'Y']=np.nan
    kwargs=dict(weighted={'weights':'wt'},cluster={'id':'cl'},missing={'delta':'obs'},strata={'strata':'S'},repeats={})[tag]
    est=TMLE(interventions=[Static(0),Rule(lambda h:h['W'],'r',rule_kind='known')],estimands=['ey_regime'],cross_fit=tag=='repeats',n_folds=5,repeats=3 if tag=='repeats' else 1,n_bootstrap=0 if tag=='repeats' else 5,outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),missingness_learner=LogisticRegression(),simultaneous=False,random_state=6137)
    r=est.fit(data,outcome='Y',treatment='A',covariates=['W','V','S'],**kwargs).single()
    saved=loads(dumps(r))
    items,_=est.retarget(saved.data,saved.repeats[0].nuisance,estimands=['ey_regime'])
    keys=['ey_regime[r]','ey_regime[always 0]']
    for stage,es in [('fit',r.estimates),('load',saved.estimates),('retarget',items)]:
        check(tag+' '+stage,es,keys,r.data.cluster)
        if tag=='strata':
            for s in (0,1):check(stage+str(s),es,[k+f'[S={s}]' for k in keys])
for tag,r,t in [('panel',spaced.__wrapped__()[0],1),('hazard',_event_paths(boot=5),3)]:
    saved=loads(dumps(r))
    names=['risk_regimen['+k+f' @ t={t}]' for k in (['mix','fixed'] if t==1 else ['two','one'])]
    for stage,x in [('fit',r),('load',saved),('replay',_refit_bound(saved,saved.repeats[0],(.01,1.)))]:
        check(tag+' '+stage,x.estimates,names)
    if t==1:
        assert r.rmst('mix',2,versus='fixed').ci==saved.rmst('mix',2,versus='fixed').ci
        print('bootstrap',saved.rmst('mix',2,versus='fixed').bootstrap.ci)
