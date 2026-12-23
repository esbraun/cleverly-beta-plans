"""The wrong-arm resolver on fits without clusters, and in a refutation."""
import warnings, numpy as np, pandas as pd, cleverly as cl
from cleverly.validation.refute import _resolve_arm_code
from cleverly.data import CausalData
from sklearn.linear_model import LogisticRegression
warnings.simplefilter("ignore")
g=np.random.default_rng(5); n=2400; x=g.normal(size=n)
a=g.binomial(1,.4,n); y=g.binomial(1,1/(1+np.exp(-.9*x-.5*a)))
L=dict(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),cross_fit=False,random_state=1)
for enc in [(0,1),(-1,0)]:
    f=pd.DataFrame(dict(x=x,a=np.array(enc)[a],y=y)); d=cl.PointTreatment(outcome="y",treatment="a",adjustment=("x",))
    for ref in enc:
        for T in (cl.ATE,cl.ATT,cl.RiskRatio,cl.PopulationAttributableRisk):
            r=cl.CausalStudy(f,design=d).identify(T(reference=ref)).estimate(**L)
            k=next(iter(r.estimates)); print(enc,"requested ref",ref,k,round(r[k].psi,4),"key",r.parameter_keys[k].value,"vs",r.parameter_keys[k].reference)
    D=CausalData.from_frame(f,outcome="y",treatment="a",covariates=["x"])
    print("refute resolver",{l:_resolve_arm_code(D,l,"v","t") for l in D.treatment_levels})
