"""Print exact values on either checkout. Use the same test witness in each."""
import hashlib,json,warnings
import numpy as np
import pandas as pd
from tests.unit.test_policy_ratio_interval import _mar_fit
from tests.unit.test_missingness_tilt_targeted import _fit,CONSTRUCTIONS,targeted_tilt_estimates,_tilt_targets
from cleverly.estimators.serialize import dumps,loads
from cleverly.inference import _hidden as h
from dataclasses import replace
from unittest.mock import patch

def witness():
    rng=np.random.default_rng([1741938627,15,0,38,17])
    w=rng.binomial(1,.012,2000)
    a=rng.binomial(1,.5,2000)
    r=rng.binomial(1,np.where(a*w,.02,.9))
    y=rng.binomial(1,np.where(a*w,.9,.05))
    return pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan),Z=np.arange(len(w))//4,weight=(np.arange(len(w))%23!=0).astype(float)))

def hexes(vals):return [float(x).hex() for x in vals]
def check(tag,es):
    for k,e in es.items():
        mar=e._mar
        level=k in ('ey1','ey0') and not tag.endswith('tilt')
        full=[e.std_error,*e.ci] if e.supplies_inference else []
        if level and mar and e.supplies_inference and hasattr(h,'_empty_radius'):
            with patch.object(h,'_empty_radius',lambda d,*args:np.zeros_like(d)):
                old=h._Mar.make(mar.first,None,'level',e.alpha,range_logit=e._range_scale() is not None)
                was=replace(e,_mar=old)
                assert not e.supplies_inference or e.ci[0]<=was.ci[0] and e.ci[1]>=was.ci[1]
                full=[was.std_error,*was.ci]
        if level and tag.startswith("repeat") and mar is None:full=[]
        print(json.dumps([tag,k,str(e.inference),repr(e.support),e.supplies_inference,hexes([e.psi,e.variance,*full]),hashlib.sha256(np.asarray(e.influence_curve).tobytes()).hexdigest()]))
d=witness().assign(stratum=np.arange(2000)//1000)
for tag,kw in [('plain',{}),('cluster',dict(id='Z')),('weighted',dict(weights='weight')),('repeat',dict(repeats=3)),('swap',{}),('constant0',{}),('constant1',{}),*[(k,None) for k in CONSTRUCTIONS]]:
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always')
        data=d.assign(A=1-d.A) if tag=='swap' else d
        if tag.startswith('constant'):data=d.assign(Y=d.Y.mask((d.A==1)&(d.R==1),int(tag[-1])))
        f=_mar_fit(data,("ey0","ey1","ey_obs","ate","rr","or","par","paf"),**kw) if kw is not None else _fit(**CONSTRUCTIONS[tag])
        check(tag if tag!='repeats' else 'repeat2',f.estimates)
        if kw is not None:
            check(tag+'save',loads(dumps(f)).estimates)
            check(tag,{'natural':f.ratio('ey0','ey_obs',kind='rr'),'later':f.ratio('ey1','ey0',kind='rr')})
            for i,r in enumerate(f._repeats):check(tag+str(i),r.estimates)
        if tag=='plain':
            for gamma in (0.,.4):
                tilted,_=targeted_tilt_estimates(f,f._repeats[0],list(_tilt_targets(f).values()),gamma,dict.fromkeys(f.data.arm_codes,1.))
                check('zero' if gamma==0 else 'tilt',tilted)
            ret,_=f.estimator.retarget(f.data,f.nuisance,estimands=f.config.estimands)
            check('retarget',ret)
        print(json.dumps([tag,[(x.category.__name__,str(x.message)) for x in ws]]))
from tests.unit.test_replicate_weights import _jk1_design,_jk1
from tests.unit.test_policy_ratio_interval import _ix,_lr,TMLE
from cleverly.data import CausalData
d['unit']=np.arange(len(d))//100
d['wt']=1.
for j,col in enumerate(_jk1(d.unit.values).T):d[f'jk{j}']=col
for tag,kw in [('strata',dict(strata='stratum',id='Z')),('replicate',dict(replicates=_jk1_design(20),weights='wt'))]:
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always')
        data=CausalData.from_frame(d,outcome='Y',treatment='A',covariates=['W','stratum'],delta='R',**kw)
        f=TMLE(outcome_learner=_ix(),treatment_learner=_lr(),missingness_learner=_ix(),cross_fit=False,simultaneous=False,random_state=1,estimands=('ey0','ey1','ate')).fit(data).single()
        check(tag,f.estimates)
        print(json.dumps([tag,[(x.category.__name__,str(x.message)) for x in ws]]))
