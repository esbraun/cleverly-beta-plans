import sys; import warnings; warnings.simplefilter('ignore')
import numpy as np, cleverly; print(cleverly.__file__.split('/')[-4])
from tests.unit.test_constant_level import *
from cleverly.learners import GLM
d=panel(); d['id']=d.index//12
plans={"r":DynamicRegimen("r",(lambda h:np.asarray(h["W"]),),rule_kind="known"),"never":0}
r=LTMLE(plans,n_folds=1,random_state=0,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(C=np.inf),q_bounds=(-1.,12.),cluster_variance='jackknife',reference='never').fit(d,treatment=['A'],baseline=['W','V'],outcome='Y',id='id')
print('jackknife',{k:(e.inference,round(e.plugin_std_error,5),e.jackknife is not None) for k,e in r.estimates.items()})
exposed=(d.A==1)&(d.W==1)
d.loc[exposed&(d.V==0),'Y']=d.index[exposed&(d.V==0)]%7
def design(label,time,h):
    v=np.asarray(h['V']); return np.c_[(1-v)*(label=='r'),v*(label=='r'),np.full(len(v),label!='r')]
m=MSM(design=design,terms=('low','high','other'),design_kind='known',link='identity')
r=fit(d,msm=m); print('msm fit',{k:e.inference for k,e in r.estimates.items()})
c=r.diagnostics.truncation_curve([r.config.g_bounds]).to_frame(); print(c.to_string()[:900])
