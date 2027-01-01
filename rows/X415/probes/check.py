"""Run from a lean checkout with src and repository on the import path."""
import sys, time, warnings
from unittest.mock import patch
import numpy as np
import pandas as pd
import cleverly as c
import cleverly.estimators as p
import cleverly.longitudinal as l
import cleverly.survival as t
from tests.unit import _capability_sweep_support as s, _riesz_kinds as r
from tests.unit import test_drtmle_projection_coding as dr
from tests.discrete_law_longitudinal import CellMeans

routes = """ordinary ctmle_ordered drtmle iptw analytic_ate
ltmle sdr ipsi gcomp ipw gformula analytic_regimen survival_drtmle survival_ctmle
snmm blip_projection atmle mediation_interventional dose_response
continuous_survival continuous_longitudinal curve_projection curve_projection_drtmle
curve_projection_ctmle_oat curve_ep exposure_ranking exposure_ranking_drtmle
exposure_ranking_ctmle""".split()
seams = dict(ordinary=p.TMLE, ctmle_ordered=p.CTMLE, drtmle=p.DRTMLE,
             iptw=p.AdaptiveIPTW, snmm=l.StructuralNestedMean, clustered=p.TMLE, multi_arm=p.TMLE,
             blip_projection=l.BlipProjection, dose_response=p.DoseResponseTMLE,
             continuous_survival=t.ContinuousSurvivalTMLE,
             continuous_longitudinal=t.ContinuousLongitudinalTMLE,
             curve_projection_drtmle=p.DRTMLE,
             curve_projection_ctmle_oat=p.CTMLE)

def run(name, change):
    owner = seams.get(name, c.CausalStudy)
    attr = '__init__' if owner is c.CausalStudy else 'fit'
    if name.startswith('exposure'):
        owner, attr = c, 'rank_exposures'
    original = getattr(owner, attr)
    touched = []
    def wrap(*args, **kw):
        i = int(owner is not c)
        d = args[i].copy()
        if change=='rename':
            d.A=d.A.map(dict(zip(sorted(d.A.unique()),'abc')))
        if change=='units': d.W1=3+8*d.W1
        if change == 'B':
            k = next(k for k in ['A','A1','Y','X1','W','event'] if k in d
                     and set(d[k].dropna()) == {0,1})
            assert not pd.api.types.is_bool_dtype(d[k])
            d[k] = d[k].astype('boolean' if d[k].isna().any() else bool)
            touched.append(k)
        if change == 'S':
            d = d.sample(frac=1,random_state=23).reset_index(drop=True)
        if change == 'C':
            d = d.sort_values('cluster',ascending=False,kind='stable').reset_index(drop=True)
        if change == 'T':
            d.time *= 8
        return original(*args[:i], d, *args[i+1:], **kw)
    with patch.object(owner,attr,wrap):
        if name == 'sdr':
            d,_ = s.make_longitudinal(n=400,seed=12)
            if change == 'B':
                d.A1 = d.A1.astype(bool)
                touched.append('A1')
            result = l.SDR({'always':1,'never':0},reference='never',
                           **s._longitudinal_settings(n_folds=5)).fit(d,**s.LONGITUDINAL_COLUMNS)
        else:
            build = getattr(r if name.startswith('analytic') else s,'fit_'+name)
            if name=="curve_projection":
                build=lambda:s._conditional_contrast().estimate(**(s._logistic_two_fold()|dict(n_folds=5))).effect_curve()
            if name=='continuous_survival':
                u=8. if change=='T' else 1.
                result=build(horizons=(.5*u,u),restricted_horizons=(u,))
            else: result=build()
    assert change != 'B' or touched, name
    return result

def read(a):
    if hasattr(a,'entries'):
        return {e.candidate:e.estimate for e in a.entries}
    if hasattr(a,'in_sample'):
        return {}
    return a.estimates

def fit(fn):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        start=time.perf_counter()
        try:
            a=fn()
        except Exception as err:
            a=err
        dt=time.perf_counter()-start
    return a, (sorted(x.category.__name__ for x in w),
               sorted((x.category,x.count) for x in getattr(a,'fit_warnings',()))),dt

def pair(name,change,fn,back=1.,key=None):
    a,w,x=fit(lambda:fn(False))
    b,v,y=fit(lambda:fn(True))
    print(name,change,'%.3f %.3f'%(x,y),end=' ')
    if isinstance(a,Exception) or isinstance(b,Exception):
        print(*[type(z).__name__+(' '+str(z)[:130] if isinstance(z,Exception) else '') for z in (a,b)])
        if name=='X381' and change in ('ulp16','floor'):
            from cleverly.exceptions import DataError
            assert isinstance(b,DataError) and isinstance(a,DataError)==(change=='ulp16')
            return
        raise AssertionError((name,change,'refusal'))
    assert change not in ('ulp16','floor')
    flags=[]
    if w!=v: flags.append((w[:4],v[:4]))
    def status(z):
        return (getattr(z,'status',None),getattr(z,'inference_status',None),
                getattr(z,'inference',None),getattr(getattr(z,'support',None),'label',None))
    if status(a)!=status(b): flags.append('status')
    if hasattr(a,'in_sample'):
        gap=np.max(abs(a.in_sample-b.in_sample))
    else:
        u,h=read(a),read(b)
        gap=0
        assert len(u)==len(h)>0
        for k,j in zip(u,h):
            if key is not None and k!=list(u)[key]: continue
            e,f=u[k],h[j]
            if status(e)!=status(f): flags.append((k,status(e),status(f)))
            def vec(z):
                if not z.supplies_inference: return np.array([z.psi,np.nan,np.nan,np.nan])
                return np.array([z.psi,z.std_error,*(z.ci or (None,None))],float)
            m,n=vec(e),vec(f)*back
            if change=='T' and k.startswith(('rmtl','rmst')): n/=8
            if name=='X382':
                from scipy.special import expit,logit,ndtri
                psi,se,lo,hi=m
                vf=e.node.influence_variance
                v=e.node.node_variance+vf*(584/585)*(468/467)
                z=ndtri(.975)/(psi*(1-psi))
                assert np.allclose([lo,hi],expit(logit(psi)+np.array([-1,1])*z*se),rtol=0,atol=1e-11)
                m[1]=np.sqrt(v)
                m[2:]=expit(logit(psi)+np.array([-1,1])*z*m[1])
            if back<0: n[1:]=[-n[1],n[3],n[2]]
            if not np.array_equal(np.isfinite(m),np.isfinite(n)): flags.append(k)
            g=np.nanmax(abs(m-n))/(m[1] if m[1]>0 else 1)
            if g>1e-6: print(k,m,n,end=' ')
            gap=max(gap,g)
    print('%.3g'%gap,flags)
    if name not in ('control','X410'):
        assert gap<=1e-6 and not flags,(name,change,gap,flags)

def main():
    for name in routes+['clustered','multi_arm']:
        changes=['rename'] if name=='multi_arm' else ['B']
        if name in 'ordinary ltmle gcomp ipw ipsi clustered'.split(): changes+=['S']
        if name=='clustered': changes+=['C']
        if name=='continuous_survival': changes+=['T']
        for ch in changes:
            if sys.argv[1:] and name not in sys.argv: continue
            pair(name,ch,lambda b:run(name,ch if b else 'base'))


from tests.unit import test_projection_units as pu, test_score_silent_cells as sc
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
import pytest

def node(groups,h,extra=0,order=None,model='iterated_mean',scale=1):
    rows=[(g%2,a,j%2 if j else np.nan,float(j==0),float(j==0 or (a==0 and j==1)),
           scale*(h if j in (2,4) else 1.))
          for g in range(groups) for a in (0,1) for j in range(6)]
    rows += [(i%2,1,1,0.,1.,0.) for i in range(extra)]
    d=pd.DataFrame(rows,columns='W A B Y1 Y2 wt'.split())
    if order: d=d.sample(frac=1,random_state=order).reset_index(drop=True)
    kw=dict(pseudo_learner=CellMeans()) if model=='iterated_mean' else {}
    return l.LTMLE({'a':1,'b':0},reference='b',horizons=[2],n_folds=1,random_state=31,
        simultaneous=False,survival_model=model,outcome_learner=CellMeans(),
        treatment_learner=CellMeans(),**kw).fit(d,outcome=['Y1','Y2'],treatment=['A','B'],
                                              baseline=['W'],weights='wt')

def point(ch,b):
    d=s._linear_frame()
    d['wt']=1.+np.arange(len(d))%3
    opts=s.linear_in_sample(estimands=('ate',),treatment_learner=make_pipeline(
        StandardScaler(),LogisticRegression(tol=1e-11,max_iter=500)))
    if b:
        if ch=='U': d.W1=3+8*d.W1
        if ch=='Y': d.Y=7+4*d.Y
        if ch=='A': d.A=1-d.A
        if ch=='W': d.wt*=7
    kw=dict(weights='wt') if ch=='W' else {}
    return p.TMLE(**opts).fit(d,outcome='Y',treatment='A',covariates=['W1','W2'],**kw).single()

def edges():
    pair('control','units',lambda b:run('ordinary','units' if b else 'base'))
    for ch,f in [('U',1),('Y',.25),('A',-1),('W',1)]:
        pair('point',ch,lambda b:point(ch,b),f)
    pair('X356','basis',lambda b:dr.fit(dr.score_sample(5),origin=98.2*b,unit=.9 if b else 1),.9,1)
    pair('X388','term',lambda b:pu._point(0,1e-6 if b else 1),1e-6,2)
    for m in ['iterated_mean','hazard']:
        pair('X382','delete'+m,lambda b:node(39,1.000000001,0 if b else 117,model=m),1,0)
        for o in range(1,5):
            pair('X410',m+str(o),lambda b:node(32,1.000000000468753,order=o if b else None,model=m),1,0)
    d=sc.frame(sc.pattern(600,0.,1.))
    call,q,_=sc.held(d,'difference',pytest.MonkeyPatch())
    for j in (16,17):
        z=1+j*np.spacing(1.)*q
        pair('X381','ulp'+str(j),lambda b:call(z*(8 if b else 1)),8,2)
    pair('X381','floor',lambda b:call(q*(1.99999e-30 if b else 2.00001e-30)),1.99999/2.00001,2)
    pair('point','fold',lambda b:fold(b,True))
    pair('control','unmatched',lambda b:fold(b,False))

def fold(b,matched):
    from cleverly.learners import random_partition
    d,_=s.make_binary_outcome(n=400,seed=17)
    f=random_partition(len(d),5,seed=23)
    plan=c.SplitPlan.from_folds([f])
    if b:
        a=np.asarray(f.assignment)
        ix=np.argsort(a,kind='stable')
        perm=np.arange(len(d))
        for g in range(5):
            k=np.where(a==g)[0]
            perm[k]=k[::-1]
        d=d.iloc[perm if matched else ix].reset_index(drop=True)
    return p.TMLE(**s.linear_in_sample(cross_fit=True,n_folds=5,split_plan=plan,
        estimands=('ate',),outcome_learner=LogisticRegression())).fit(d,outcome='Y',treatment='A').single()

if __name__=='__main__':
    main()
    if not sys.argv[1:] or 'edges' in sys.argv: edges()
