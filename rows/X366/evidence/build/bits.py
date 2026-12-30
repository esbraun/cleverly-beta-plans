"""Compare float64 representations and report metadata, including loaded fits and replays."""
from pathlib import Path
from itertools import product
import warnings,struct,json
import numpy as np
import cleverly
from cleverly.estimators import CTMLE,TMLE
from cleverly.estimators.serialize import dumps,loads
from cleverly.interventions.learned import LearnedRule
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression
from tests.unit.test_projection_fold_rank import frame,msm,FOLDS,N
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
warnings.simplefilter('ignore')
out={}
def bits(x):
    return struct.pack('>d',float(x)).hex()
def snapshot(est):
    return {k:[*[bits(x) for x in ((e.psi,e.std_error,*e.ci) if e.supplies_inference else (e.psi,e.variance))],e.inference,e.support.label] for k,e in est.items()}
def measure(tag,opts,design,weight,cv,scheme,cls=TMLE,targets=('ate',),sparse=False):
    d=frame(np.arange(40))
    columns={}
    if weight:
        d['wt']=np.ones(N) if design=='cluster' else np.random.default_rng(3).uniform(.5,2,N)
        d.loc[FOLDS[1] if sparse else [1,10,31],'wt']=0
        columns['weights']='wt'
    if design=='cluster':
        d['C']=np.arange(N)
        columns['id']='C'
    if design=='strata':
        d['S']=np.arange(N)%2
        columns['strata']='S'
    if design=='missing':
        d.loc[::7,'Y']=np.nan
        d['D']=d.Y.notna().astype(int)
        columns['delta']='D'
        opts=dict(opts,missingness_learner=DummyClassifier())
    key=f'{tag} {design} {weight} {cv} {scheme}'
    settings=dict(n_folds=5,random_state=0,simultaneous=False,n_jobs=1,q_bounds=(0.,20.),g_bounds=(.05,.95),
                  outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),
                  cv_evaluation=cv,targeting_scheme=scheme)
    if targets: settings['estimands']=targets
    try:
        result=cls(**(settings|opts)).fit(d,outcome='Y',treatment='A',covariates=['V','W']+(['S'] if design=='strata' else []),**columns)
        b=result.single() if hasattr(result,'single') else result
    except Exception as exc:
        out[key]=[type(exc).__name__,str(exc)[:65]]
        return
    row=out[key]={'estimate':snapshot(b.estimates)}
    if b.bootstrap is not None:
        row['boot']={k:[bits(x) for x in (*v,*b.bootstrap.interval(k).ci)] for k,v in b.bootstrap.draws.items()}
    if b.cv_targeting is not None and not sparse:
        row['side']=snapshot(b.cv_targeting.fold_evaluated)
    saved=loads(dumps(b))
    assert snapshot(saved.estimates)==row['estimate']
    if b.bootstrap is not None:
        assert saved.bootstrap.n_failed==b.bootstrap.n_failed
    if cls==TMLE and not opts.get('repeats'):
        for obj in (b,saved):
            for how in ('same','zero','arm','cell','one'):
                w=np.ones(N)
                ix=next(iter(obj.nuisance.folds))[1]
                if how!='same':
                    mask={'zero':np.zeros(len(ix)),'one':ix==ix[0],'arm':d.A.to_numpy()[ix],'cell':np.maximum(ix%2,d.A.to_numpy()[ix])}
                    w[ix]=mask[how]
                try:
                    values=obj.estimator.retarget(obj.data if how=='same' else obj.data.with_weights(w,estimated=False),obj.nuisance,estimands=tuple(obj.config.estimands))[0]
                    value=snapshot(values)
                except Exception as exc:
                    value=type(exc).__name__
                if obj is b: row[how]=value
                else: assert row[how]==value
for design,weight,cv,scheme in product(('plain','cluster','strata','missing'),(False,True),(False,True),('fold','pooled')):
    measure('ate',{},design,weight,cv,scheme)
    measure('boot',dict(n_bootstrap=4),design,weight,cv,scheme)
    measure('arms',{},design,weight,cv,scheme,targets=('att','atc'))
    measure('rule',dict(learned_rule=LearnedRule()),design,weight,cv,scheme,targets=('ey_learned_rule',))
    if not cv and scheme=='pooled':
        measure('selector',dict(selection_folds=4),design,weight,cv,scheme,CTMLE)
for target in ('ate','par','ey_obs','msm'):
    measure(target,msm(additive=True) if target=='msm' else {},'plain',True,False,'fold',targets=() if target=='msm' else (target,),sparse=True)
for cv,scheme in product((True,False),('pooled','fold')):
    measure('repeats',{'repeats':3},'plain',True,cv,scheme)
dest=Path(__file__).parent
(dest/(Path.cwd().name+'-bits.json')).write_text(json.dumps(out,indent=1)+'\n',newline='\n')
print(len(out),'cases',sum(isinstance(v,dict) for v in out.values()),'fits')
if Path.cwd().name=='tmle':
    base=json.loads((dest/'base-bits.json').read_text())
    from collections import Counter
    diff=Counter()
    for k,v in out.items():
        if v==base[k]:continue
        if not isinstance(v,dict) or not isinstance(base[k],dict):
            print('fit difference',k,base[k],v)
            continue
        for name in v:
            if v[name]!=base[k].get(name):
                diff[name,str(v[name])[:24]]+=1
                print('changed',k,name,str(base[k].get(name))[:36],str(v[name])[:36])
    print(diff)
