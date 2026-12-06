"""C2/T1 exact: each target's estimand vs oracle-nuisance hand computation (in-sample)."""
import numpy as np, warnings
warnings.filterwarnings("ignore")
from scipy.optimize import root
from cleverly import CausalStudy, PointTreatment, ATE, CounterfactualMean, RiskRatio, OddsRatio, ATT, ATC
from _law import *
df=draw(3000,2,"binary")
W=df[list(COV)].to_numpy(); A=df.A.to_numpy(); Y=df.Y.to_numpy(); n=len(Y)
st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV))
def fit(est,**kw):
    kw.setdefault("cross_fit",False)
    return st.identify(est).estimate(outcome_learner=OracleQ(),treatment_learner=OracleG(),random_state=3,**kw)
g=g_true(W); Q1,Q0=Q_bin(1,W),Q_bin(0,W); QA=np.where(A==1,Q1,Q0)
H=np.column_stack([A/g,(1-A)/(1-g)])
eps=root(lambda e: H.T@(Y-expit(logit(QA)+H@e))/n,np.zeros(2),tol=1e-14).x
q1=expit(logit(Q1)+eps[0]/g); q0=expit(logit(Q0)+eps[1]/(1-g)); m1,m0=q1.mean(),q0.mean()
hand={"ate":m1-m0,"rr":m1/m0,"or":(m1/(1-m1))/(m0/(1-m0)),"mean1":m1,"mean0":m0}
out=[]
def chk(name,got,want,tol=1e-9):
    ok=abs(got-want)<=tol*max(1,abs(want)); out.append(ok); print(f"{'PASS' if ok else 'FAIL'} {name}: got {got:.12g} want {want:.12g}")
for est in [ATE(reference=0),RiskRatio(reference=0),OddsRatio(reference=0),CounterfactualMean()]:
    r=fit(est); fr=r.to_frame()
    for _,row in fr.iterrows(): print("  ",row.estimand,row.psi,row.ci_lower,row.ci_upper,row.interval_scale)
    for _,row in fr.iterrows():
        e=row.estimand
        key={"ate":"ate","rr":"rr","risk_ratio":"rr","or":"or","odds_ratio":"or"}.get(e)
        if key: chk(f"{type(est).__name__}:{e}",row.psi,hand[key])
        if "mean" in e or e.startswith("psi") or e.startswith("E["):
            pass
        assert row.ci_lower<=row.psi<=row.ci_upper, (e,row)
# ATE(reference=1) symmetry
r1=fit(ATE(reference=1)); chk("ATE ref=1 = -ATE", r1.to_frame().psi.iloc[0], -hand["ate"])
# ATT / ATC
for est,arm,nm in [(ATT(reference=0),1,"att"),(ATC(reference=0),0,"atc")]:
    r=fit(est); fl=r.fluctuations[nm].targeted.arms
    qs1,qs0=fl[1.0],fl[0.0]; mask=A==arm
    psi=r.to_frame().psi.iloc[0]
    chk(f"{nm} plug-in over arm {arm}", psi, (qs1-qs0)[mask].mean())
    p=mask.mean()
    if nm=="att": h=A/p-(1-A)*g/(p*(1-g))
    else: h=A*(1-g)/(g*p)-(1-A)/p
    QsA=np.where(A==1,qs1,qs0)
    chk(f"{nm} efficient score solved", (h*(Y-QsA)).mean(), 0.0, 1e-8)
    # independent hand TMLE with one clever covariate
    e1=root(lambda e: np.array([np.mean(h*(Y-expit(logit(QA)+e[0]*h)))]),[0.0],tol=1e-14).x[0]
    hs1=1/p if nm=="att" else (1-g)/(g*p); hs0=-g/(p*(1-g)) if nm=="att" else -1/p
    t1=expit(logit(Q1)+e1*hs1); t0=expit(logit(Q0)+e1*hs0)
    chk(f"{nm} vs hand one-column TMLE", psi, (t1-t0)[mask].mean(),1e-7)
print("ALL PASS" if all(out) else f"{out.count(False)} FAIL")
