"""Independent harness: one fit per matrix rule on the same draw. Rules: base (main), blend (the plan),
ipw (total Y/g over received pair arm, never negative), truth (true conditional totals)."""
import os
for v in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):os.environ[v]="1"
import inspect,warnings,sys,numpy as np,pandas as pd
warnings.simplefilter("ignore")
from scipy.special import expit
from scipy.linalg import eigvalsh
from sklearn.linear_model import LogisticRegression,LinearRegression
from cleverly import CausalStudy,PointTreatment,ConditionalContrast
from cleverly.bases import Modifiers,Linear
import cleverly.effect_curves as ec, cleverly.inference.influence as inf, cleverly.targets.base as tb
S=dict(mode="base",ginv=None,y=None,q=None,log=[])
def rule(B,X,e,w,plug,resid):
    w=w/w.sum();k=w>0;mode=S["mode"]
    if mode=="base":return B
    tot={"blend":plug+resid*S["ginv"],"raw":plug+resid*S["ginv"],"cont":plug+resid*S["ginv"],"shrink":plug+resid*S["ginv"],"ipw":S["y"]*S["ginv"],"truth":S["q"]}[mode]
    A=X[k].T@((w*tot*e*(1-e))[k][:,None]*X[k]);A=(A+A.T)/2;B=(B+B.T)/2
    sc=np.sqrt(np.diag(B));N=np.outer(sc,sc);ev=eigvalsh(A/N,B/N);m=ev[0];f=np.linalg.norm(w);t=1.
    if mode=="shrink":t=1-np.sqrt((np.bincount(S["c"],w)**2).sum())
    if mode in("shrink","blend","ipw","truth"):
        if f>=1 and m<f:t=0.
        while t>0 and 1-t+t*m<f:t/=2
    if mode=="cont" and m<f:t=(1-f)/(1-m)
    J=t*A+(1-t)*B
    S["log"].append((mode,m,ev[-1],t,f));return J
if sys.argv[1]!="build":
    src=inspect.getsource(ec.score_assessment)
    s2=src.replace("            calibration = -np.linalg.solve","            jacobian=rule(jacobian,phi,e,w,q_t+q_r,(d_t+d_r-q_t-q_r)/np.where(S_['ginv']==0,1,S_['ginv']))\n            calibration = -np.linalg.solve")
    assert s2!=src
    exec("from __future__ import annotations\n"+s2,ec.__dict__|dict(rule=rule,S_=S),ns:={});ec.score_assessment=ns["score_assessment"]
    src=inspect.getsource(inf.effect_modification_coefficients);i=src.index("    lu, pivots")
    s2=src[:i]+"    J_=fit.jacobian\n    if not difference:J_=rule(J_,phi,e,w,predictions[:,t]+predictions[:,r],residual)\n"+src[i:].replace("fit.jacobian","J_")
    exec("from __future__ import annotations\n"+s2,inf.__dict__|dict(rule=rule),ns:={});tb.effect_modification_coefficients=ns["effect_modification_coefficients"]
def fit(d,proj,learner=None,opts={},**roles):
    if "w" in d:roles|=dict(weights="w",mechanism_law="target")
    if "C" in d:roles|=dict(cluster="C")
    adj=tuple(c for c in d if c[0] in "SV")
    st=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=adj,treatment_probabilities={0:"p0",1:"p1"},**roles))
    o=dict(outcome_learner=learner or LogisticRegression(),cross_fit=False,random_state=1)|opts
    if proj:return list(st.identify(ConditionalContrast(Modifiers(["S"]),scale="log_ratio",model=Linear(["S"]))).estimate(**o).estimates.values())
    return [b for _,_,b in st.identify(ConditionalContrast(Modifiers(["S"]))).assess_score("S",computed_from=["S"],score_kind="external",scale="log_ratio",**o).rows()][-2:]
def modes(d,q,proj,which=("base","blend","ipw","truth"),**kw):
    S["ginv"]=1/np.where(d.A==1,d.p1,d.p0);S["y"]=d.Y.to_numpy(float);S["q"]=q
    out={}
    for m in which:
        S["mode"]=m;S["log"].clear()
        try:out[m]=[(b.psi,b.std_error if b.supplies_inference else np.nan,*(b.ci if b.supplies_inference else(np.nan,np.nan))) for b in fit(d,proj,**kw)]+[S["log"][-1] if S["log"] else None]
        except Exception as x:out[m]=type(x).__name__+str(x)[:80]
    return out
