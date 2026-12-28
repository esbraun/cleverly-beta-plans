# every count against the rank of the design beyond the arms or atoms
import itertools, numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures as PF, SplineTransformer as ST, StandardScaler as SS
from sklearn.linear_model import LinearRegression as LR
from types import SimpleNamespace as NS
from cleverly._design_width import _countable, fitted_columns
from cleverly.learners import GLM
from cleverly.data.causal_data import CausalData
from cleverly.estimators import TMLE
import pandas as pd
rng=np.random.default_rng(0); n=4000
steps={}
for d,io in itertools.product([2,3,(2,2),(3,3),(2,3)],[True,False]): steps[f"PF{d}{'io' if io else ''}"]=[PF(d,interaction_only=io,include_bias=False)]
for k in ["PF(2, 2)io","PF(3, 3)io","PF(2, 2)","PF(2, 3)io"]:
    steps["SS+"+k]=[SS(),*steps[k]]; steps[k+"+SS"]=[*steps[k],SS()]
steps["bias(2,2)io"]=[PF((2,2),interaction_only=True)]
steps["PF(0,2)io"]=[PF((0,2),interaction_only=True)]
steps["ST"]=[ST(n_knots=4)]; steps["ST+PF2io"]=[ST(n_knots=3),PF(2,interaction_only=True,include_bias=False)]
steps["PF2io+PF22io"]=[PF(2,interaction_only=True,include_bias=False),PF((2,2),interaction_only=True,include_bias=False)]
steps["main"]=[SS()]
def rk(Z): 
    Z=Z/np.maximum(np.linalg.norm(Z,axis=0),1e-300); return np.linalg.matrix_rank(Z,tol=1e-8*len(Z)**.5)
bad=0
for kind,K,q in [("arms",1,2),("arms",3,2),("arms",3,3),("dose",4,2),("dose",7,2),("dose",5,3)]:
    W=rng.normal(size=(n,q))
    if kind=="arms":
        a=rng.integers(K+1,size=n); A=np.stack([a==j for j in range(1,K+1)],1).astype(float); g=rk(np.c_[np.ones(n),A])
    else:
        a=np.linspace(0,3,K)[rng.integers(K,size=n)]
        f=pd.DataFrame(W,columns=[f"W{i}" for i in range(q)]).assign(A=a,Y=rng.integers(2,size=n).astype(float))
        data=CausalData.from_frame(f,outcome="Y",treatment="A",covariates=[f"W{i}" for i in range(q)],treatment_kind="continuous").with_dose_declarations(dose_atoms=tuple(np.linspace(0,3,K)))
        A=np.asarray(data.treatment_block(a)); I=(a[:,None]==np.linspace(0,3,K)).astype(float); g=K
    X=np.c_[A,W]
    for name,st in steps.items():
        Z=make_pipeline(*st).fit_transform(X)
        if Z.shape[1]>1200: continue
        B=np.c_[np.ones(n),A]; true=rk(np.c_[B,Z])-rk(B)
        m=make_pipeline(*st,LR())
        c=_countable(m,K+q,K,indicators=True) if kind=="arms" else fitted_columns(TMLE(outcome_learner=m,treatment_learner=LR()),data)
        c=max(c,0)
        if c<true: bad+=1
        if c!=true: print(kind,K,"q",q,name,"count",c,"true",true,"UNDER" if c<true else "over")
print("undercounts",bad)
