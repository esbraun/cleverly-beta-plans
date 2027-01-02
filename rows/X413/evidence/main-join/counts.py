"""Zero-weight padding, no random draws."""
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import dumps, loads
for n,clusters in ((400,16),(40,10)):
    i = np.arange(n)
    df = pd.DataFrame(dict(A=i%2, X=i%3, Y=np.where(i%2==1,i//2>=9,i//2%2), W=1., J=i//(n//clusters)))
    padding = df.iloc[:18].assign(W=0., J=np.arange(18)+clusters)
    for group in [False,True]:
        def run(frame):
            model = TMLE(cross_fit=False, simultaneous=False, estimands=("ey0","ey1","ate"),
                outcome_learner=DummyClassifier(strategy="prior"),
                treatment_learner=DummyClassifier(strategy="prior"), random_state=176230)
            fit=model.fit(frame,outcome="Y",treatment="A",covariates=["X"],weights="W",id="J" if group else None).single()
            def read(es):
                return sorted((name,c.code,c.where,round(c.count,7)) for name,e in es.items()
                    for c in e.cautions if c.code in ("few_events","few_clusters","few_rows"))
            a=read(fit.estimates)
            assert read(loads(dumps(fit)).estimates)==a
            b=read(model.retarget(fit.data,fit.nuisance,estimands=("ey0","ey1","ate"))[0])
            return a,b
        ref=run(df)
        pad=run(pd.concat([df,padding],ignore_index=True))
        print(n,group,ref==pad,ref[0],flush=True)
        if ref!=pad: print("padded",pad,"reference",ref)
