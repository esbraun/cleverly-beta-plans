import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly import CausalStudy, ConditionalContrast, PointTreatment, ReplicateDesign
from cleverly.bases import Modifiers, Linear
from cleverly.data import CausalData
from cleverly.estimators import TMLE
J=40
def frame(seed,n=2000,k=0,m=1000,Jk=True):
    """m rows at S=1, k of them untreated."""
    rng=np.random.default_rng(seed); s=np.zeros(n); s[rng.choice(n,m,replace=False)]=1
    w=rng.uniform(-1,1,n); a=np.where(s==1,1,rng.binomial(1,.5,n)); top=np.flatnonzero(s==1)
    a[top[:k]]=0
    y=rng.binomial(1,expit(-0.5+0.5*w+a*(0.3+0.6*s)))
    f=pd.DataFrame(dict(A=a,W=w,S=s,Y=y,psu=np.arange(n)%J)); f["wt"]=1.0
    if Jk: f=pd.concat([f,pd.DataFrame({f"jk{g}":np.where(f.psu==g,0.,J/(J-1)) for g in range(J)})],axis=1)
    return f
_g=np.linspace(-1,1,200001)
def cate(s): return float(np.mean(expit(-0.5+0.5*_g+0.3+0.6*s)-expit(-0.5+0.5*_g)))
T0,T1=cate(0),cate(1); TRUE={"(intercept)":T0,"S":T1-T0}
JK=ReplicateDesign(columns=tuple(f"jk{g}" for g in range(J)),type="JK1")
L=dict(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),random_state=0,cross_fit=False)
def effect(f,rep=None,cl=None,contrast=None):
    kw={}
    if rep: kw.update(weights="wt",replicates=JK)
    if cl: kw.update(cluster="psu")
    return CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=("W","S"),**kw)).identify(contrast or ConditionalContrast(Modifiers(["S"]),model=Linear(["S"])))
def assess(f,rep=None,cl=None,scale=None,**k):
    return effect(f,rep,cl).assess_score("S",computed_from=["S"],score_kind="external",scale=scale,**(L|k)).estimates
