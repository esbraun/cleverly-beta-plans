import sys, hashlib, json, time, resource, numpy as np, cleverly, pickle
from sklearn.linear_model import LogisticRegression
from cleverly.learners import GLM
from cleverly.datasets import make_point_survival
from cleverly.longitudinal import LongitudinalData, SurvivalDRTMLE
n=int(sys.argv[1]); T=int(sys.argv[2]); seed=int(sys.argv[3]) if len(sys.argv)>3 else 20261114
grid=list(range(1,T+1))
frame,_=make_point_survival(n=n,seed=seed,n_times=T)
data=LongitudinalData.from_time_to_event(frame,time='time',event='event',treatment='A',baseline=['W1','W2'],grid=grid)
eng=SurvivalDRTMLE({'always':1,'never':0},outcome_learner=GLM(family='binomial'),treatment_learner=LogisticRegression(max_iter=1000),censoring_learner=LogisticRegression(max_iter=1000),n_folds=3,random_state=seed,simultaneous=False,horizons=grid,survival_model='hazard')
t=time.perf_counter(); r=eng.fit(data); el=time.perf_counter()-t
h=hashlib.sha256()
for k,e in r.estimates.items():
    h.update(k.encode()); h.update(np.float64(e.psi).tobytes()); h.update(np.float64(e.variance).tobytes()); h.update(np.asarray(e.influence_curve,dtype=float).tobytes())
for k,v in sorted(r.drift.items(),key=lambda kv:str(kv[0])):
    h.update(repr(k).encode()); h.update(np.asarray(v.epsilon).tobytes()); h.update(repr(v.reductions).encode()); h.update(repr((v.n_iter,v.converged,v.scores)).encode())
print(json.dumps(dict(file=cleverly.__file__,n=n,T=T,digest=h.hexdigest(),seconds=el,maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)))
