"""L0 two-node survival / longitudinal pilot. Run exactly one n,p per process with native threads fixed at 1."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
os.environ['MPLBACKEND']='Agg'
import sys, json, time, threading
from statistics import median
import psutil
import numpy as np
import pandas as pd
import cleverly as cl
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.base import BaseEstimator,ClassifierMixin,RegressorMixin
from cleverly.plotting import forest
from matplotlib import pyplot as plt

n,p = map(int,sys.argv[1:3])
family=sys.argv[3]
proc = psutil.Process()
def rss():
    return sum(x.memory_info().rss for x in [proc]+proc.children(recursive=True) if x.is_running())
def track():
    while not stop.wait(.02):
        samples.append(rss())
def score(f):
    def wrapper(*a,**kw):
        global learner
        start=time.perf_counter()
        z=f(*a,**kw)
        learner += time.perf_counter()-start
        return z
    return wrapper
# Both learners use the first five columns only.
class Q(RegressorMixin, BaseEstimator):
    @score
    def fit(self,x,y,sample_weight=None):
        self.model=LinearRegression().fit(np.asarray(x)[:,:5],y,sample_weight=sample_weight)
        counts.append(len(y))
        return self
    @score
    def predict(self,x):return self.model.predict(np.asarray(x)[:,:5])
class G(ClassifierMixin, BaseEstimator):
    @score
    def fit(self,x,y,sample_weight=None):
        self.model=LogisticRegression().fit(np.asarray(x)[:,:5],y,sample_weight=sample_weight)
        self.classes_=self.model.classes_
        counts.append(len(y))
        return self
    @score
    def predict_proba(self,x):return self.model.predict_proba(np.asarray(x)[:,:5])

rng=np.random.default_rng(402)
cols=[f'x{i}' for i in range(p)]
f=pd.DataFrame(rng.normal(size=(n,p)),columns=cols)
f['a']=rng.integers(2,size=n)
f['b']=rng.integers(2,size=n)
f['y']=rng.integers(2,size=n)
f['time']=rng.integers(1,3,size=n)
f['event']=np.where(f.time==1,1,rng.integers(2,size=n))
f['xpost']=rng.normal(size=n)
if family=='long':
    design=cl.LongitudinalTreatment(outcome='y',baseline=tuple(cols), treatment=('a','b'),
                time_varying=((),('xpost',)))
    target=cl.RegimeContrast({'always':1,'never':0},reference='never')
else:
    assert family=='surv'
    design=cl.TimeToEvent(time='time',event='event',treatment='a',baseline=tuple(cols),grid=(1,2))
    target=cl.RegimeContrast({'always':1,'never':0},reference='never',horizons=(2,))
params=dict(outcome_learner=G(),pseudo_learner=Q(),treatment_learner=G(),
            censoring_learner=G(),n_folds=2,n_jobs=1,random_state=402)
rows=[]
for i in range(4):
    samples=[rss()]
    stop=threading.Event()
    th=threading.Thread(target=track,daemon=True)
    th.start()
    counts=[]
    learner=0
    start=time.perf_counter()
    s=cl.CausalStudy(f,design=design)
    t=target
    q=s.identify(t)
    r=q.estimate(**params)
    wall=time.perf_counter()-start
    stop.set()
    th.join()
    samples.append(rss())
    row=dict(n=n,p=p,i=i,wall=wall,learner=learner,overhead=wall-learner,
             peak=max(samples),base=samples[0],fits=len(counts),family=family,truth=0.,ate=float(r.to_frame()['psi'].iloc[0]))
    try: row['plan']=str(s.planned_fits(t,**params))[:240]
    except Exception as e: row['plan']=str(e)[:160]
    for label,fn in [('assess',r.assess),('support',r.diagnostics.support),
                     ('forest',lambda:plt.close(forest(r)))]:
        start=time.perf_counter()
        try:
            fn()
            row[label]=time.perf_counter()-start
        except Exception as e: row[label]=str(e)[:100]
    print(json.dumps(row),flush=True)
    rows.append(row)
    del r,s,q
assert len({row['ate'] for row in rows})==1
