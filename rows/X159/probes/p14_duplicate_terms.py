"""X159-F4 repro: a modifier named 'a:b' collides with the a x b interaction term; one coefficient is dropped."""
import sys, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Additive, Linear, Modifiers, interactions
rng=np.random.default_rng(0); n=1500
f=pd.DataFrame({"a":rng.uniform(-1,1,n),"b":rng.uniform(-1,1,n)}); f["a:b"]=rng.uniform(-1,1,n)
f["A"]=rng.binomial(1,0.5,n); f["Y"]=f.a+f.A*(1+f["a:b"])+rng.normal(size=n)
M=Modifiers(["a","b","a:b"], domains={c:(-1,1) for c in ["a","b","a:b"]})
try:
    b=interactions(Additive(Linear(["a"]),Linear(["b"]),Linear(["a:b"])),order=2)
except Exception as e:
    print("ctor", type(e).__name__, e); b=None
try:
    st=CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("a","b","a:b")))
    r=st.identify(ConditionalContrast(M, model=b or Linear(["a","b","a:b"]))).estimate(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), q_bounds=(-10,10), random_state=0)
    print(r.to_frame()[["estimand","psi"]].to_string())
except Exception as e: print("fit", type(e).__name__, str(e)[:300])
