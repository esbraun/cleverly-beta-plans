import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
from tests.unit.test_silent_outcome_routes import *
from sklearn.linear_model import LinearRegression
for law in ("flat","covariate"):
  for unconditional in (False, True):
    res=[]
    for seed in range(60):
        d=frame(300,events=False,seed=seed); cell=((d.V==1)&(d.A1==1)).to_numpy()
        rng=np.random.default_rng(seed+321); y=rng.uniform(.09,.11,600)
        if law=="covariate": y=.5+.1*d.X.to_numpy()+rng.normal(0,.01,600)
        d["Y"]=np.where(cell,0.,y)
        if unconditional: d.loc[cell,"Y"]=15*np.random.default_rng(seed+701).binomial(1,1/150,int(cell.sum()))
        terms=["V"] if law=="flat" else ["V"]
        f=point(d,outcome_learner=LinearRegression(),outcome_by_arm=True,q_bounds=(-1.,15.),effect_modification=EffectModification(Linear(["V"]),Modifiers(["V"]),"difference"))
        e=list(f.estimates.values())[1]; lo,hi=e.plugin_interval; t=0 if law=="flat" else -.4
        res.append((d.Y.max()<2,e.supplies_inference,lo<=t<=hi,e.deciding[0].silent_share))
    a=np.array(res,float); print(law,unconditional,"silent/shown/covered",a[:,:3].sum(0),"share q",np.quantile(a[:,3],[0,.1,.5,.9,1]).round(3), "shown among silent",a[a[:,0]>0,1].sum())
