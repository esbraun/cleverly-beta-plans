import numpy as np
import pandas as pd
from cleverly.longitudinal.structural import StructuralNestedMean
from cleverly.longitudinal.blip import BlipProjection
from sklearn.linear_model import LinearRegression, LogisticRegression

rng=np.random.default_rng(394)
a,b=rng.integers(0,2,(2,500))
x=rng.normal(size=len(a))
df=pd.DataFrame({"X":x,"A":np.where(a,"b:c","a"),"A:b":np.where(b,"c","a"),
                 "Y":x+a+3*b+rng.normal(size=len(a))})
for key in ("B","A:b"):
    for cls in (StructuralNestedMean,BlipProjection):
        engine=cls(n_folds=10,learner_folds=2,random_state=17,simultaneous=False,
                   outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
                   **({"regression_learner":LinearRegression()} if cls==StructuralNestedMean else {"q_bounds":(-10.,14.)}))
        for run in (engine._planned_fits,engine.fit):
            try:
                out=run(df.rename(columns={"A:b":key}),treatment=("A",key),outcome="Y",baseline=("X",))
                print(cls.__name__,key,type(out).__name__,[(k,e.psi) for k,e in getattr(out,"estimates",{}).items()])
            except Exception as e:
                print(type(e).__name__,str(e)[:200])
