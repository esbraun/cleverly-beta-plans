"""X146 probe 12 (from the findings review): two of three categorical levels on the g-formula fit rows.

A categorical time-varying covariate in {0,1,2}; level 0 only on rows of weight 0, so the fit rows
hold levels {1,2}. The GLM default, a LogisticRegression and a classification SuperLearner should
agree near the truth (about 0.69); an untasked SuperLearner should take the classification task
(nuisance-learners.md, "The default learner"). Findings X146-F8 and X146-F9.

Run: python -I p12_two_of_k_levels.py
"""

import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import ParametricGFormula
from cleverly import SuperLearner
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
rng=np.random.default_rng(1)
f,_=make_longitudinal(n=4000,seed=0); f=f.copy()
obs=f.L2.notna().to_numpy()
pr=1/(1+np.exp(-(1.5+1.5*f.W1.fillna(0).to_numpy())))
cat=np.where(rng.uniform(size=len(f))<pr,2,1)
cat[:40]=0
f["wt"]=np.where(np.arange(len(f))<40,0.0,1.0)
for k,c in enumerate(["La","Lb","Lc"]):
    f[c]=np.where(obs,(cat==k).astype(float),np.nan)
# make Y depend on L category strongly
f.loc[obs,"Y"]=np.where(f.loc[obs,"Y"].notna(), rng.binomial(1, np.where(cat[obs]==2,0.85,0.25)).astype(float), np.nan)
print("share Lc among observed:", f.Lc[obs].mean())
cols=dict(outcome="Y",treatment=["A1","A2"],baseline=["W1","W2"],time_varying=[[],["La","Lb","Lc"]],censoring=["C1","C2"],weights="wt")
lib=[("lr",LogisticRegression()),("rf",RandomForestClassifier(n_estimators=50,min_samples_leaf=20,random_state=0))]
def fit(learner,name):
    try:
        r=ParametricGFormula({"always":1,"never":0},reference="never",covariate_types={("La","Lb","Lc"):"categorical"},
           covariate_learner=learner,n_draws=50,random_state=0).fit(f,**cols)
        print(name,"OK",r.to_frame()[[c for c in r.to_frame().columns if c in ("psi","se","support","status")]].round(4).to_string().replace("\n"," | ") if False else "",{k:round(float(v.psi),4) for k,v in r.estimates.items()})
    except Exception as e:
        print(name,"FAIL",type(e).__name__,str(e)[:300])
fit(None,"GLM default")
fit(LogisticRegression(),"logistic")
fit(SuperLearner(library=lib,task="classification",n_folds=3,random_state=0),"SL clf")
fit(SuperLearner(library=lib,n_folds=3,random_state=0),"SL untasked")
# direct: what probability of Lc does SL put?
x=f.loc[obs,["W1","W2","A1"]].to_numpy(); y=cat[obs].astype(float)
sl=SuperLearner(library=lib,task="classification",n_folds=3,random_state=0).fit(x,y)
print("SL classes_",sl.classes_,"mean P col1",sl.predict_proba(x)[:,1].mean(),"true share label2",(y==2).mean())
