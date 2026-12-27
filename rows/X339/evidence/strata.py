import warnings; warnings.simplefilter("ignore")
import hard, numpy as np
from hard import *
d=make(np.random.default_rng(1),32,"row"); d["S"]=(np.arange(len(d))%2)
for nm,kw in [("cate",dict(effect_modification=EffectModification(Linear(["V"]),Modifiers(["V"]),"difference"))),("crr",dict(effect_modification=EffectModification(Linear(["V"]),Modifiers(["V"]),"log_ratio"))),("msm",dict(msm=MSM(design=X,terms=("1","a","V","aV"),design_kind="known",link="logit")))]:
    try:
        f=TMLE(outcome_learner=GLM(),treatment_learner=GLM(),estimands=None,cross_fit=False,simultaneous=False,random_state=1,**kw).fit(d,outcome="Y",treatment="A",covariates=["W","V","S"],id="id",strata=["S"]).single()
        print(nm,[(k,f.estimand_floors.get(k),f.estimand_floor_reasons.get(k)) for k in f.estimates])
    except Exception as e: print(nm,type(e).__name__,str(e)[:200])
