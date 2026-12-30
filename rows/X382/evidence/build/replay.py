"""Replay the masked working-model cells. Check real JKn column refits as well."""
import os,sys,pickle,json,warnings
from pathlib import Path
import numpy as np, cleverly
from cleverly.longitudinal.estimator import _refit_bound
from cleverly.longitudinal import LTMLE,SDR,LongitudinalData
from cleverly.data.replicates import ReplicateDesign
from cleverly.learners import GLM
from cleverly.msm import MSM
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd()/'src')
sys.path.insert(0,os.environ['PROBES'])
import trial as t
warnings.simplefilter('ignore')
here=Path(__file__).resolve().parent
tree=Path.cwd().name
answers={}
def record(r):
    return [[n,e.psi,e.inference,e.support.label,e.supplies_inference] for n,e in r.estimates.items()]
for seed in [7,11,18,26,47,67,73,80,95,102,115,138,144,188]:
    for cls in (LTMLE,SDR):
        for folds in (1,5):
            fit=t.fit(t.sample(seed),cls,True,n_folds=folds,g_bounds=(.01,1.))
            saved=pickle.loads(pickle.dumps(fit))
            replay=_refit_bound(saved,saved.repeats[0],(.01,1.))
            a=record(fit)
            assert a==record(saved)==record(replay)
            answers[f'{seed}/{cls.__name__}/{folds}']=a
print('working-model replays',len(answers),flush=True)
d=t.sample(7)
event=(d.A==1)&(d.Y1==0)&(d.Y2==1)
d.loc[event,'W']=[0,1]
d['group']=np.where(event,0,1+np.arange(len(d))%39)
d['st']=d.group//2
d.wt=1.
cols=tuple(f'r{i}' for i in range(40))
for j,col in enumerate(cols):
    d[col]=np.where(d.group==j,0.,np.where(d.st==j//2,2.,1.))
data=LongitudinalData.from_frame(d,outcome=['Y1','Y2'],treatment='A',baseline=['W'],weights='wt',id='group',replicates=ReplicateDesign(columns=cols,type='JKn',strata='st'))
original=LTMLE.refit
seen=[]
def record_column(self,data,*args,**kw):
    r=original(self,data,*args,**kw)
    answers['refit/'+str(len(seen))]=record(r)
    seen.append(r)
    return r
LTMLE.refit=record_column
try:
    est=LTMLE({'a':1,'b':0},msm=MSM(design=t.design,terms=('intercept','a'),design_kind='known'),random_state=0,n_folds=1,simultaneous=False,outcome_learner=GLM(family='binomial'),treatment_learner=GLM(family='binomial'),replicate_variance='refit',horizons=[2])
    r=est.fit(data)
    answers['outer']=record(r)
    print('working-model columns',len(seen),answers['outer'],flush=True)
    assert len(seen)==len(cols)
finally:
    LTMLE.refit=original
(here/(tree+'-replay.json')).write_text(json.dumps(answers)+'\n',newline='\n')
if tree=='tmle':
    old=json.loads((here/'base-replay.json').read_text())
    assert old.keys()==answers.keys()
    delta=0.
    for key,pairs in answers.items():
        for a,b in zip(pairs,old[key],strict=True):
            assert a[0]==b[0] and a[2:]==b[2:],(key,a,b)
            delta=max(delta,abs(a[1]-b[1]))
    print(len(answers),'status matches, max coefficient change',delta)
    assert delta<=1e-12
