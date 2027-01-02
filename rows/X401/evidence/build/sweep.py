"""Run from the parent of both worktrees with either tree on PYTHONPATH."""
import hashlib,json,runpy,sys,warnings
from pathlib import Path
import numpy as np
import cleverly
from cleverly.longitudinal import IPSI,SDR,LTMLE,Repeated
from cleverly.inference.delta import reference_quantile
assert Path(cleverly.__file__).resolve().is_relative_to(Path(sys.argv[1]).resolve())
globals().update({k:v for k,v in runpy.run_path('tmle/tests/unit/test_msm_event_visits.py').items() if not k.startswith('_')})
def cases():
    for engine in (SDR,IPSI):
        for link in ('identity','log','logit'):
            for i in (0,6,10):
                yield str((engine.__name__,link,i)),sample(i,first=i==10),engine,dict(link=link,tilt=True)
        for n in (20,120,600):
            for weight in (0,1):
                d=sample(6)
                d['g']=np.arange(len(d))%n
                d.wt=1+weight*d.W
                yield f'{engine.__name__}-{n}-{weight}',d,engine,dict(tilt=True,options={} if n==600 else {'id':'g'})
        for i in (0,6):
            yield f'{engine.__name__}-repeat-{i}',sample(i),engine,dict(folds=5,repeats=3,tilt=True)
            yield f'{engine.__name__}-direct-{i}',sample(i),engine,dict(msm=False,tilt=True)
        yield engine.__name__+'-weights',sample(1,weighted=True),engine,{}
        yield engine.__name__+'-horizons',sample(6),engine,dict(horizons=[1,2])
    yield 'hard',panel(205),SDR,{}
    yield 'hard-five',panel(205),SDR,dict(folds=5)
    yield 'terminal',sample(0),SDR,dict(outcome='Y2',horizons=None)
    yield 'repeated outcome',sample(0),SDR,dict(outcome=Repeated(['Y1','Y2']))
    yield 'pooled',sample(0),LTMLE,{}
    yield 'pooled weights',sample(1,weighted=True),LTMLE,{}
    yield 'hazard',sample(0),LTMLE,dict(survival_model='hazard',targeting='one_step')
def digest(x):
    return hashlib.sha256(np.asarray(x,dtype=float).tobytes()).hexdigest()
def describe(item):
    df=getattr(item,'_event_df',None)
    if df is None: df=item._test_df()
    return dict(numeric=digest([item.psi,item.variance,item.plugin_std_error,*item.plugin_interval,reference_quantile(item.alpha,df)]),
                curve=digest(item.influence_curve),report=item.to_dict(),status=item.inference,support=str(item.support),
                shown=item.supplies_inference,hit=bool(getattr(item,'_event_hits',())))
for label,d,engine,options in cases():
    with warnings.catch_warnings(record=True) as log:
        warnings.simplefilter('always')
        r=fit(d,engine,**options)
    print(json.dumps(dict(label=label,items={k:describe(v) for k,v in r.estimates.items()},
         warnings=[(w.category.__name__,str(w.message)) for w in log],cov=digest(r.covariance())),default=str),flush=True)
