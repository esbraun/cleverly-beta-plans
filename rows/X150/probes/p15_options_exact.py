"""T1 exact with oracle nuisances: g_bounds, continuous outcome with q_bounds, weights, baseline strata."""
import warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from scipy.optimize import root
from cleverly import CausalStudy, PointTreatment, ATE, ATT, CounterfactualMean
from _law import *
res=[]
def chk(name,got,want,tol=1e-8):
    ok=abs(got-want)<=tol*max(1,abs(want)); res.append(ok); print(f"{'PASS' if ok else 'FAIL'} {name}: got {got:.12g} want {want:.12g}")
def tmle2(QA,Q1,Q0,g,A,Y,w=None,link="logit"):
    w=np.ones(len(Y)) if w is None else w
    H=np.column_stack([A/g,(1-A)/(1-g)])
    e=root(lambda e: H.T@(w*(Y-expit(logit(QA)+H@e)))/len(Y),np.zeros(2),tol=1e-14).x
    return expit(logit(Q1)+e[0]/g), expit(logit(Q0)+e[1]/(1-g))
df=draw(3000,41,"binary"); W=df[list(COV)].to_numpy(); A=df.A.to_numpy(); Y=df.Y.to_numpy()
Q1,Q0=Q_bin(1,W),Q_bin(0,W); QA=np.where(A==1,Q1,Q0); g=g_true(W)
def fit(d,est=ATE(reference=0),design_kw={},**kw):
    kw.setdefault("cross_fit",False)
    st=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV+tuple(design_kw.get("strata",())),**design_kw))
    return st.identify(est).estimate(outcome_learner=kw.pop("ql",OracleQ()),treatment_learner=OracleG(),random_state=3,**kw)
# 1. g_bounds tuple that binds
for gb in [(0.2,0.8),0.15]:
    r=fit(df,g_bounds=gb)
    lo,hi=(gb if isinstance(gb,tuple) else (gb,1-gb))
    gc=np.clip(g,lo,hi); q1,q0=tmle2(QA,Q1,Q0,gc,A,Y)
    chk(f"g_bounds={gb} ate",r.to_frame().psi.iloc[0],q1.mean()-q0.mean())
    print("    summary limits line:", [l for l in r.summary().splitlines() if "limits" in l.lower()][:1])
# 2. continuous outcome with q_bounds: scale to [0,1], logistic fluctuation, map back
dc=draw(3000,42,"continuous"); Wc=dc[list(COV)].to_numpy(); Ac=dc.A.to_numpy(); Yc=dc.Y.to_numpy()
a,b=Yc.min()-2,Yc.max()+2
s=lambda v:(v-a)/(b-a)
q1c,q0c=Q_cont(1,Wc),Q_cont(0,Wc)
# library bounds scaled predictions into (alpha? ) use nuisance_bound? Clip scaled Q to [1e-?]
Qs1,Qs0=s(q1c),s(q0c); QAs=np.where(Ac==1,Qs1,Qs0); gc_=g_true(Wc)
t1,t0=tmle2(QAs,Qs1,Qs0,gc_,Ac,s(Yc))
r=fit(dc,ql=OracleQReg(bounds=(a,b)),q_bounds=(a,b))
chk("continuous q_bounds ate (logistic on scaled outcome)",r.to_frame().psi.iloc[0],(t1.mean()-t0.mean())*(b-a))
# 3. weights (probability weights)
wts=np.random.default_rng(5).uniform(0.2,3.0,len(df)); dw=df.copy(); dw["wt"]=wts
r=fit(dw,design_kw=dict(weights="wt"))
q1,q0=tmle2(QA,Q1,Q0,g,A,Y,w=wts)
chk("weighted ate: weighted score, weighted plug-in mean",r.to_frame().psi.iloc[0],np.average(q1,weights=wts)-np.average(q0,weights=wts))
r=fit(dw,est=ATT(reference=0),design_kw=dict(weights="wt"))
fl=r.fluctuations["att"].targeted.arms; m=A==1
chk("weighted att: plug-in over treated, weighted",r.to_frame().psi.iloc[0],np.average((fl[1.0]-fl[0.0])[m],weights=wts[m]))
# 4. baseline strata (one coefficient block per stratum)
ds=df.copy(); ds["S"]=(W[:,1]>0.3).astype(int)+ (W[:,5]>0).astype(int)
r=fit(ds,est=ATE(reference=0),design_kw=dict(strata=("S",)))
fr=r.to_frame(); print(fr[["estimand","psi","std_err"]].to_string())
S=ds.S.to_numpy(); marg=0
for sv in np.unique(S):
    ix=S==sv; q1,q0=tmle2(QA[ix],Q1[ix],Q0[ix],g[ix],A[ix],Y[ix])
    est=q1.mean()-q0.mean(); marg+=ix.mean()*est
    rows=fr[fr.estimand.str.contains("ate") & fr.estimand.str.contains(f"S={sv}") ] if fr.estimand.str.contains("S=").any() else fr[fr.estimand.str.contains(str(sv))]
    print("   stratum",sv,"hand",est,"rows",rows[["estimand","psi"]].values.tolist())
    if len(rows)==1: chk(f"stratum {sv} ate",rows.psi.iloc[0],est)
chk("marginal ate = share-weighted strata",fr[fr.estimand=="ate"].psi.iloc[0],marg)
print("ALL PASS" if all(res) else f"{res.count(False)} FAIL")
