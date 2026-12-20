"""L0 point TMLE pilot. Run exactly one n,p per process with native threads fixed at 1."""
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

n,p = map(int,sys.argv[1:])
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
# Treatment assigned independently. Q reads A and four covariates, g reads five covariates.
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
f['y']=.5*f.a+np.tanh(f.x1)+rng.uniform(-1,1,n)
params=dict(outcome_learner=Q(),treatment_learner=G(),random_state=402,n_folds=2,n_jobs=1,
            q_bounds=(-2.,2.5))
rows=[]
for i in range(4):
    samples=[rss()]
    stop=threading.Event()
    th=threading.Thread(target=track,daemon=True)
    th.start()
    counts=[]
    learner=0
    start=time.perf_counter()
    s=cl.CausalStudy(f,design=cl.PointTreatment(outcome='y',treatment='a',adjustment=tuple(cols)))
    t=cl.ATE(reference=0)
    q=s.identify(t)
    r=q.estimate(**params)
    wall=time.perf_counter()-start
    stop.set()
    th.join()
    samples.append(rss())
    row=dict(n=n,p=p,i=i,wall=wall,learner=learner,overhead=wall-learner,
             peak=max(samples),base=samples[0],fits=len(counts),truth=.5,ate=r['ate'].psi)
    try: row['plan']=str(s.planned_fits(t,**params))[:240]
    except Exception as e: row['plan']=str(e)[:160]
    for label,fn in [('assess',r.assess),('support',r.diagnostics.support),
                     ('evalue',r.sensitivity.evalue),('forest',lambda:plt.close(forest(r)))]:
        start=time.perf_counter()
        try:
            fn()
            row[label]=time.perf_counter()-start
        except Exception as e: row[label]=str(e)[:100]
    print(json.dumps(row),flush=True)
    rows.append(row)
    del r,s,q
assert len({row['ate'] for row in rows})==1
