import numpy as np,pandas as pd,warnings
from sklearn.dummy import DummyRegressor
from cleverly.estimators import DRTMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
from cleverly.validation import score_check
warnings.simplefilter("ignore")
for tol in [1,20]:
    rows=[]
    for seed in range(10):
        rng=np.random.default_rng(seed)
        v,a,e=rng.normal(size=(3,600))
        a=(a>0)*1.
        y=a*(1+v)+e
        vals=[]
        for s in [1,.001,.0001]:
            x=DRTMLE(
                guard=(),outcome_learner=DummyRegressor(),
                cross_fit=False,simultaneous=False,
                random_state=0,max_iter=tol,step_bound=.5,
                effect_modification=EffectModification(
                    Linear(["V"]),Modifiers(["V"]),"difference")
            ).fit(
                pd.DataFrame(dict(Y=y,A=a,V=s*v)),
                outcome="Y",treatment="A",covariates=["V"],
                treatment_probabilities=np.full(600,.5)
            ).single()
            z=score_check(x).rows[0]
            vals.append(round(float(z.score/z.threshold),6))
        rows.append(vals)
    print(tol,rows[0],(np.array(rows)<=1).sum(0))
