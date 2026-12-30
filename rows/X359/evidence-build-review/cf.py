import sys; sys.path.insert(0,"/home/user/runs/rev"); from own import *
import cleverly; tag=cleverly.__file__.split("/")[3]
for law in ("strong","tail"):
  for n in (1000,4000):
    c=[];m=[];k=0
    for s in range(12 if n==1000 else 5):
        f=draw(law,n,s); e=DRTMLE(outcome_learner=Logit(),treatment_learner=Logit(),reduced_outcome_learner=Cubic(),reduced_mechanism_residual_learner=Cubic(),reduced_treatment_learner=Logit(),cross_fit=True,n_folds=5,simultaneous=False,random_state=0,effect_modification=EffectModification(Linear(["V","W"]),Modifiers(["V","W"]),"difference"))
        r=e.fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single(); fl=r.fluctuations["effect_modification"]; c.append(fl.reduction.converged); m.append(abs(np.asarray(fl.mechanism.score)).max())
    print(tag,law,n,"five folds: converged",sum(c),"of",len(c),"tilt score max per fit",np.array2string(np.array(m),precision=0),flush=True)
