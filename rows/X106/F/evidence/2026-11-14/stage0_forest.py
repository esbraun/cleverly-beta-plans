"""X106 F4d stage 0: summary() against forest() construction, 3 runs each, baseline only.

Usage: ARM_WORKTREE=<wt> PYTHONPATH=<wt>/src:<wt> python stage0_forest.py <cell> <n>
cells: point, longitudinal, effect_curve, result_set. Prints one JSON line.
"""
import json, os, statistics, sys, time
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly import plotting
cell, n, seed = sys.argv[1], int(sys.argv[2]), 721
assert os.path.realpath(cleverly.__file__).startswith(os.path.realpath(os.environ['ARM_WORKTREE'])+os.sep)

def point_frame():
    rng=np.random.default_rng(seed)
    w=rng.normal(size=(n,2)); a=rng.binomial(1,1/(1+np.exp(-.5*w[:,0])))
    y=rng.binomial(1,1/(1+np.exp(-(-.5+.8*a+.3*w[:,0]+.2*w[:,1]))))
    return pd.DataFrame({'Y':y,'A':a,'W1':w[:,0],'W2':w[:,1]})

if cell=='point':
    from cleverly import ATE,CausalStudy,PointTreatment
    result=CausalStudy(point_frame(),design=PointTreatment(outcome='Y',treatment='A',adjustment=('W1','W2'))).identify(ATE()).estimate(outcome_learner=LogisticRegression(max_iter=1000),treatment_learner=LogisticRegression(max_iter=1000),cross_fit=False,random_state=seed)
elif cell=='result_set':
    from cleverly.estimators import TMLE
    result=TMLE(outcome_learner=LogisticRegression(max_iter=1000),treatment_learner=LogisticRegression(max_iter=1000),cross_fit=False,random_state=seed).fit(point_frame(),outcome='Y',treatment='A')
elif cell=='longitudinal':
    from cleverly.datasets import make_longitudinal_survival
    from cleverly.longitudinal import LTMLE
    frame,_=make_longitudinal_survival(n=n,seed=seed)
    result=LTMLE({'always':1,'never':0},n_folds=1,random_state=seed,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),censoring_learner=LogisticRegression(max_iter=1000),simultaneous=False).fit(frame,outcome=['Y1','Y2'],treatment=['A1','A2'],baseline=['W1','W2'],time_varying=[[],['L2']],censoring=['C1','C2'])
elif cell=='effect_curve':
    from cleverly import CausalStudy,PointTreatment,ConditionalContrast
    from cleverly.bases import Modifiers,Linear
    rng=np.random.default_rng(seed); w=rng.uniform(-1,1,(n,2)); a=rng.binomial(1,.5,n)
    y=rng.binomial(1,.25+.05*w[:,1]+a*(.15+.05*w[:,0]))
    frame=pd.DataFrame({'Y':y,'A':a,'W1':w[:,0],'W2':w[:,1]})
    result=CausalStudy(frame,design=PointTreatment(outcome='Y',treatment='A',adjustment=('W1','W2'))).identify(ConditionalContrast(Modifiers(['W1'],domains={'W1':(-1,1)}),model=Linear(['W1']))).estimate(outcome_learner=LogisticRegression(max_iter=1000),treatment_learner=LogisticRegression(max_iter=1000),cross_fit=False,random_state=seed)
else:
    raise SystemExit(cell)
plt.close(plotting.forest(result))  # warm fonts and any first-call cost once
summary_times, forest_times = [], []
for _ in range(3):
    start=time.perf_counter(); result.summary(); summary_times.append(time.perf_counter()-start)
    start=time.perf_counter(); fig=plotting.forest(result); forest_times.append(time.perf_counter()-start); plt.close(fig)
print(json.dumps({'cell':cell,'n':n,'type':type(result).__name__,'head':os.popen(f"git -C {os.environ['ARM_WORKTREE']} rev-parse HEAD").read().strip(),
  'summary_s':summary_times,'forest_s':forest_times,'summary_median':statistics.median(summary_times),'forest_median':statistics.median(forest_times)}),flush=True)
