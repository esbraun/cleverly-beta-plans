"""Real default learners on a balanced fixture, explicit ATE and fixed random seed.
Run from probes with one argument per invocation: main, amended, declared, or declared_amended.
Add a second argument sample for the same fixture without cross-fitting.
"""
import sys,time,warnings
from pathlib import Path
import numpy as np
import pandas as pd
from cleverly.data import CausalData
from cleverly.estimators import DRTMLE
from cleverly.learners import SuperLearner
from routing2 import install

mode=sys.argv[1]
known=mode.startswith('declared')
new=mode.endswith('amended')
sample='sample' in sys.argv
prefix='default_sample_' if sample else 'default_'
path=Path(prefix+mode+'.csv')
warnings.simplefilter('ignore')
if new: install()
np.random.seed(361)
s=DRTMLE(estimands=('ate',),random_state=0)
n=800
def frame(index):
    return pd.DataFrame(dict(A=index%2,Y=(index//2)%2,W=(index//4)%2,p0=.5,p1=.5))
def prepare(f):
    return CausalData.from_frame(f,outcome='Y',treatment='A',covariates=['W'],
                                 treatment_probabilities={0:'p0',1:'p1'} if known else None)
d=prepare(frame(np.arange(n)))
folds=s._folds(d,next(iter(s.crossfit_plan(d).seeds())))
idx=np.empty(n,dtype=int)
for _,test in folds:
    assert len(test)==80
    idx[test]=np.arange(len(test))
d=prepare(frame(idx))
if sample: s=DRTMLE(estimands=('ate',),cross_fit=False,random_state=0)
t=time.time()
calls=0
original=SuperLearner.fit
from functools import wraps
@wraps(original)
def clock(self,*a,**kw):
    global calls
    calls+=1
    if calls%25==1:
        print(mode,calls,round(time.time()-t),flush=True)
    if time.time()-t>1200:
        raise TimeoutError('single fit budget')
    return original(self,*a,**kw)
SuperLearner.fit=clock
result=s.fit(d).single()
e=result.estimates['ate']
extra=result.extra['drtmle']
print(mode,calls,extra.guard_in_force,e.psi,e.ci,e.inference,e.support.label,e.support.row,flush=True)
a=np.column_stack((result.nuisance.outcome.arms[0],result.nuisance.outcome.arms[1],e.influence_curve))
with path.open('w',newline='\n') as h:
    np.savetxt(h,a,delimiter=',',header=str((calls,extra.guard_in_force,e.psi,e.ci,e.inference,e.support.label,e.support.row)))
if new and not sample:
    assert path.read_bytes()==Path(prefix+('declared' if known else 'main')+'.csv').read_bytes()
if sample and new:
    if known: assert not extra.guard_in_force
    else: assert path.read_bytes()==Path(prefix+'main.csv').read_bytes()
