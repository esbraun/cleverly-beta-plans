import sys,warnings
if 'patch' in sys.argv: import patched
import numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import FittedPolicy,ModifiedPolicy
from cleverly.learners.crossfit import Folds
import cleverly._support as S
sys.stdout=open('scratch/fits-'+sys.argv[1]+'.txt','w',newline='\n')
warnings.filterwarnings('ignore')
rows=S.registered_rows()
print(len(rows),'jack',sum('cluster_variance' in dict(r.key.options) for r in rows),'fitted',set(r.key.treatment for r in rows if dict(r.key.options).get('fitted_policy')))
def fit(f,v,mode='jackknife',pair=False):
 reg=[DynamicRegimen('q',(FittedPolicy('fit',fit=f,target='fold_average'),))]
 if pair:reg.append(DynamicRegimen('fixed',(0,)))
 return LTMLE(reg,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=v,q_bounds=(-10.,10.),random_state=0,simultaneous=False,cluster_variance=mode)
def apply(model):
 return model.fit(d,outcome='Y',treatment=['A'],baseline=['W'],id='id')
def check(r,x,v,held):
 a=r.repeats[0].folds.assignment[::2]
 def val(keep):
    return np.mean([x[(a==l)&keep,int(w[(a!=l)&(True if held else keep)].mean()>0)].mean() for l in range(v)])
 y=val(True);b=np.array([val(np.arange(J)!=i) for i in range(J)])
 e=next(iter(r.estimates.values()))
 print(y,e.psi,b.std()*np.sqrt(J-1),e.std_error,e.support.label,e.support.reason[:150],flush=True)
rng=np.random.default_rng(369);J=40
w=rng.choice([-1.,1.],J)
x=w[:,None]+np.array([-.1,.1])
d=pd.DataFrame(dict(id=np.repeat(np.arange(J),2),A=np.tile([0,1],J),W=w.repeat(2),Y=x.ravel()))
m=fit(lambda f:ModifiedPolicy('keep',apply=lambda a,h:a,policy_kind='known'),2)
f=np.ones(J,int)
for sign in [-1,1]:
 idx=np.where(w==sign)[0];f[idx[:round(len(idx)/4)]]=0
r=m.refit(apply(m).data,frozen_folds=(Folds(f.repeat(2),2),))
check(r,np.column_stack((w,w)),2,True)
w=rng.normal(size=J);x=w[:,None]*[-1,1]+.2*rng.normal(size=(J,1))
d.W=w.repeat(2);d.Y=x.ravel()
def pick(frame):
 k=int(frame.W.mean()>0)
 return ModifiedPolicy('to'+str(k),apply=lambda a,h:np.full(len(a),float(k)),policy_kind='known')
for mode in ('influence_curve','jackknife'):
 r=apply(fit(pick,5,mode,True))
 for name,e in r.estimates.items():print(mode,name,e.support.label,e.support.reason[:180],flush=True)
 if mode=='jackknife':check(r,x,5,'patch' in sys.argv)
