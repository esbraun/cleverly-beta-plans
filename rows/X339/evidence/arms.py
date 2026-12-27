"""Which floor a working model reads on a treatment the study did not run: three arms, a dose."""
import warnings, numpy as np, pandas as pd; warnings.simplefilter("ignore")
from cleverly.estimators import TMLE; from cleverly.learners import GLM; from cleverly.msm import MSM
from cleverly.bases import Linear, Modifiers; from cleverly.effect_modification import EffectModification
g=np.random.default_rng(1); J=32; c=np.repeat(np.arange(J),20); n=c.size; W=g.normal(size=n)
def X(a,w):
    v=np.asarray(w["W"],float); a=np.broadcast_to(np.asarray(a,float),v.shape); return np.column_stack([np.ones_like(v),a,v,a*v])
M=MSM(design=X,terms=("1","a","W","aW"),design_kind="known",link="identity")
L=lambda k: MSM(design=X,terms=("1","a","W","aW"),design_kind="known",link=k)
for name,A,kw in [("three",g.integers(0,3,n).astype(float),dict(msm=L("logit"),treatment_learner=GLM(family="multinomial"))),
  ("three-proj",g.integers(0,3,n).astype(float),dict(effect_modification=EffectModification(Linear(["W"]),Modifiers(["W"]),"difference",treatment=1.0,reference=0.0),treatment_learner=GLM(family="multinomial"))),
  ("dose",W*.3+g.normal(size=n),dict(msm=MSM.linear(modifiers=["W"],interaction=True,link="logit",doses=(-2.,2.))))]:
    Y=(g.random(n)<.5).astype(int)
    d=pd.DataFrame(dict(Y=Y,A=A,W=W,id=c))
    try:
        f=TMLE(outcome_learner=GLM(),estimands=None,cross_fit=False,simultaneous=False,random_state=1,**kw).fit(d,outcome="Y",treatment="A",covariates=["W"],id="id", **({"treatment_kind":"continuous"} if name=="dose" else {})).single()
        print(name,[(k,f.estimand_floors.get(k),f.estimand_floor_reasons.get(k),e.inference) for k,e in f.estimates.items()][:3])
    except Exception as e: print(name,type(e).__name__,str(e)[:400])
