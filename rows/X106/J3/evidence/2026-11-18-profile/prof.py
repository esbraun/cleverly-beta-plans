import argparse, cProfile, pstats, time, resource, tracemalloc, sys, io, os
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.learners import GLM
from cleverly.datasets import make_longitudinal, make_point_survival
from cleverly.longitudinal import LTMLE, LongitudinalData, SurvivalDRTMLE, LearnedRegimen
from cleverly.msm import MSM
p=argparse.ArgumentParser();p.add_argument('--case');p.add_argument('--n',type=int);p.add_argument('--times',type=int,default=2)
p.add_argument('--mode',default='time');p.add_argument('--regimens',type=int,default=2);p.add_argument('--top',type=int,default=35)
a=p.parse_args();n=a.n
cheap=dict(outcome_learner=GLM(family='binomial'),treatment_learner=LogisticRegression(max_iter=1000),n_folds=int(os.environ.get('FOLDS','3')),random_state=20261114)
def build():
    if a.case=='sdrtmle':
        grid=list(range(1,a.times+1))
        frame,_=make_point_survival(n=n,seed=20261114,n_times=a.times)
        data=LongitudinalData.from_time_to_event(frame,time='time',event='event',treatment='A',baseline=['W1','W2'],grid=grid)
        kw=dict(cheap,simultaneous=False,horizons=grid,survival_model='hazard',censoring_learner=LogisticRegression(max_iter=1000))
        eng=SurvivalDRTMLE({'always':1,'never':0},**kw)
        return lambda: eng.fit(data)
    T=a.times
    if T==2:
        frame,_=make_longitudinal(n=n,seed=20261114,censoring=False)
        fk=dict(outcome='Y',treatment=['A1','A2'],baseline=['W1','W2'],time_varying=[[],['L2']])
    else:
        rng=np.random.default_rng(20261114); cols={}
        w1=rng.normal(size=n); w2=rng.normal(size=n); cols['W1']=w1; cols['W2']=w2
        aprev=np.zeros(n); lin=0.3*w1
        tv=[]
        for t in range(1,T+1):
            if t>1:
                l=0.5*w1+0.4*aprev+rng.normal(size=n); cols[f'L{t}']=l; tv.append([f'L{t}']); lin=lin+0.2*l
            else: tv.append([])
            at=rng.binomial(1,expit(0.3*w1-0.2*w2+0.3*aprev)).astype(float); cols[f'A{t}']=at; lin=lin+0.25*at; aprev=at
        cols['Y']=rng.binomial(1,expit(-0.5+lin)).astype(float)
        frame=pd.DataFrame(cols)
        fk=dict(outcome='Y',treatment=[f'A{t}' for t in range(1,T+1)],baseline=['W1','W2'],time_varying=tv)
    kw=dict(cheap,simultaneous=False,pseudo_learner=LinearRegression())
    regs={'always':1,'never':0}
    if a.regimens>2:
        regs={f'start{k}':tuple([0]*k+[1]*(T-k)) for k in range(T+1)}
    if a.case=='learned': regs=LearnedRegimen()
    if a.case=='msm':
        dur={k:float(sum(v)) if isinstance(v,tuple) else {'always':2.,'never':0.}[k] for k,v in regs.items()}
        if os.environ.get('MSMP')=='6':
            def design(label,horizon,frame):
                d=np.full(len(frame),dur[label]); w1=np.asarray(frame['W1']); w2=np.asarray(frame['W2'])
                return np.column_stack((np.ones(len(frame)),d,w1,w2,d*w1,d*w2))
            kw['msm']=MSM(design=design,terms=('intercept','duration','W1','W2','dW1','dW2'),design_kind='known')
        else:
            def design(label,horizon,frame):return np.column_stack((np.ones(len(frame)),np.full(len(frame),dur[label])))
            kw['msm']=MSM(design=design,terms=('intercept','duration'),design_kind='known')
    if a.case=='weights':
        eng=LTMLE(regs,**kw); res=eng.fit(frame,**fk)
        if os.environ.get('SAVE_RESULT'):
            import pickle; pickle.dump(res,open(os.environ['SAVE_RESULT'],'wb')); raise SystemExit
        import matplotlib; matplotlib.use('Agg')
        from cleverly import plotting
        return lambda: plotting.weights(res, regimens=list(regs)[:3])
    eng=LTMLE(regs,**kw)
    return lambda: eng.fit(frame,**fk)
run=build()
import gc; gc.collect()
rss0=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
if a.mode=='time':
    pr=cProfile.Profile(); t=time.perf_counter(); pr.enable(); r=run(); pr.disable(); el=time.perf_counter()-t
    print('elapsed',el); s=io.StringIO(); pstats.Stats(pr,stream=s).sort_stats('cumulative').print_stats(a.top); print(s.getvalue())
    s=io.StringIO(); pstats.Stats(pr,stream=s).sort_stats('tottime').print_stats(25); print(s.getvalue())
elif a.mode=='plain':
    t=time.perf_counter(); r=run(); print('elapsed',time.perf_counter()-t)
else:
    tracemalloc.start(25); t=time.perf_counter(); r=run(); el=time.perf_counter()-t
    import pickle
    def walk(o,seen,depth=0,acc=None):
        import numpy as np, dataclasses
        if id(o) in seen: return 0
        seen.add(id(o))
        if isinstance(o,np.ndarray): return o.nbytes if o.base is None else 0
        tot=0
        if isinstance(o,dict): items=list(o.values())
        elif isinstance(o,(list,tuple)): items=list(o)
        elif hasattr(o,'__dict__'): items=list(vars(o).values())
        elif hasattr(o,'__slots__'): items=[getattr(o,x,None) for x in o.__slots__]
        else: items=[]
        for it in items: tot+=walk(it,seen,depth+1)
        return tot
    for k,v in (vars(r).items() if hasattr(r,'__dict__') else []):
        b=walk(v,set())
        if b>2**20: print('retained',k,round(b/2**20,1),'MiB')
    cur,peak=tracemalloc.get_traced_memory(); print('elapsed',el,'traced peak MiB',peak/2**20,'retained MiB',cur/2**20)
    snap=tracemalloc.take_snapshot()
    for st in snap.statistics('traceback')[:8]:
        print(st.size/2**20,'MiB'); print('\n'.join(st.traceback.format()[-6:]))
print('maxrss MiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,'before',rss0/1024)
