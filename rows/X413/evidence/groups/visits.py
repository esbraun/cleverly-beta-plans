"""Fits of several visits, independent rows; laws written before their run. Counts from the true chances. python visits.py <draws> <seed> [laws]"""
import os,sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
import warnings,numpy as np,pandas as pd; from multiprocessing import Pool
warnings.filterwarnings("ignore")
from cleverly.longitudinal import LTMLE
from sklearn.linear_model import LogisticRegression
from reach import scan
ex=lambda x:1/(1+np.exp(-x)); LR=lambda:LogisticRegression(C=1e6)
def law(n,K,b,grp=None,wrong=False,base=-1.):
    "b: strength of confounding; grp=(share,visit,chance,effect): a baseline group that rarely takes treatment at that visit"
    def draw(r,n=n,plan=None):
        x=r.normal(size=n); s=r.binomial(1,grp[0],n) if grp else np.zeros(n,int); d={"X":x,"S":s}; G=[]; A=[]; prev=np.zeros(n)
        for t in range(1,K+1):
            l=r.binomial(1,ex(-.3+.5*x+.5*prev)) if t>1 else np.zeros(n,int)
            if t>1: d[f"L{t}"]=l
            g=ex(b*(.8*x+.6*l-.3*(t>1))); 
            if grp and t==grp[1]: g=np.where(s==1,grp[2],g)
            a=r.binomial(1,g) if plan is None else np.full(n,plan); d[f"A{t}"]=a; G.append(g); A.append(a); prev=a
        A=np.array(A); m=base+.4*x+.3*A.sum(0)+(.4*d.get(f"L{K}",0)); 
        if wrong: m=m+.8*(np.abs(x)-.8)+.8*A[0]*(x>1)
        p=ex(m); 
        if grp: p=np.where((s==1)&(A.min(0)==1),np.clip(p+grp[3],0,1),p)
        d["Y"]=r.binomial(1,p) if plan is None else p
        return pd.DataFrame(d),np.array(G)
    t={k:draw(np.random.default_rng(5),1_000_000,k)[0].Y.mean() for k in (0,1)}
    return dict(draw=draw,K=K,t=t,grp=bool(grp))
LAWS={"V1 good n300 k2":lambda:law(300,2,.4),"V2 good n1000 k3":lambda:law(1000,3,.4),"V3 fair n500 k2":lambda:law(500,2,.9),"V4 poor n1000 k2":lambda:law(1000,2,1.8),
 "V5 group at visit 2 n2000":lambda:law(2000,2,.4,(.06,2,.02,.6),base=-2.),"V6 group at visit 1 n2000":lambda:law(2000,2,.4,(.04,1,.03,.6),base=-2.),"V7 fair n600 k3":lambda:law(600,3,.9),
 "V8 wrong fair n1000 k2":lambda:law(1000,2,.9,wrong=True),"V9 fair n3000 k3":lambda:law(3000,3,.9),"W1 group visit 1 n3000 k3":lambda:law(3000,3,.3,(.05,1,.06,.5),base=-2.),"W2 group visit 2 n4000 k3":lambda:law(4000,3,.3,(.02,2,.04,.7),base=-2.),
 "W3 fair n1500 k2":lambda:law(1500,2,.8),"W4 good n600 k4":lambda:law(600,4,.3),"W5 group weak n1000 k2":lambda:law(1000,2,.3,(.15,1,.08,.4),base=-1.5),"W6 wrong good n1500 k3":lambda:law(1500,3,.5,wrong=True),
 "V10 group .1 weak n3000 k3":lambda:law(3000,3,.3,(.1,3,.05,.4),base=-1.5)}
HOLD={"Y1 group visit 1 n1000 k2":lambda:law(1000,2,.4,(.08,1,.05,.5),base=-1.8),"Y2 group visit 3 n2000 k3":lambda:law(2000,3,.3,(.07,3,.04,.5),base=-1.6),"Y3 group drop n1500 k2":lambda:law(1500,2,.5,(.1,2,.07,-.35),base=.6),
 "Y4 good n800 k2 rare":lambda:law(800,2,.4,base=-2.),"Y5 fair n2000 k3":lambda:law(2000,3,.6),"Y6 wrong n2500 k2":lambda:law(2500,2,.8,wrong=True),"Y7 group visit 1 n6000 k2":lambda:law(6000,2,.5,(.015,1,.03,.6),base=-1.5),"Y8 good n400 k3":lambda:law(400,3,.25)}
HOLD2={"Z1 group visit 1 n1500 k2":lambda:law(1500,2,.4,(.07,1,.06,-.4),base=.8),"Z2 group visit 2 n1200 k2":lambda:law(1200,2,.3,(.12,2,.07,.45),base=-1.4),"Z3 group visit 2 n3000 k4":lambda:law(3000,4,.2,(.06,2,.06,.5),base=-2.2),
 "Z4 group visit 1 n8000 k2":lambda:law(8000,2,.4,(.02,1,.02,.5),base=-2.5),"Z5 group drop visit 3 n2500 k3":lambda:law(2500,3,.3,(.08,3,.08,-.4),base=.2),"Z6 good n1500 k2":lambda:law(1500,2,.5),"Z7 good n3000 k3 rare":lambda:law(3000,3,.4,base=-2.5),"Z8 fair n4000 k2":lambda:law(4000,2,1.),
 "Z9 wrong fair n2000 k3":lambda:law(2000,3,.6,wrong=True),"Z10 good n1000 k4":lambda:law(1000,4,.2)}
LAWS.update(HOLD); LAWS.update(HOLD2); C={}; NEW=bool(os.environ.get("MEANS"))  # a contrast carries the caution of each mean it compares
def dec(c,g): v=c*c/g; i=np.argsort(-v); s=v[i].cumsum(); return g[i][:s.searchsorted(s[-1]/2)+1].sum()
def one(z):
    k,i,seed=z
    if k not in C: C[k]=LAWS[k]()
    L=C[k]; d,G=L["draw"](np.random.default_rng([413,seed,i])); K=L["K"]; n=len(d)
    base=["X"]+(["S"] if L["grp"] else [])
    if not L["grp"]: d=d.drop(columns="S")
    try:
        f=LTMLE({"always":1,"never":0},reference="never",n_folds=1,outcome_learner=LR(),pseudo_learner=None or __import__("cleverly.learners",fromlist=["GLM"]).GLM(),treatment_learner=LR(),simultaneous=False,random_state=1).fit(d,outcome="Y",baseline=base,treatment=[f"A{t}" for t in range(1,K+1)],time_varying=[[]]+[[f"L{t}"] for t in range(2,K+1)])
        E=f.estimates
    except Exception as e: return [(k,"lost",np.nan,np.nan,np.nan,repr(e)[:90])]
    out={}
    for nm,a in (("always",1),("never",0)):
        out[nm]=(np.inf,0.)
    rows=[]; Dn={}
    for key,e in E.items(): Dn[key]=np.asarray(e.influence_curve)
    def cnt(a,D):
        c=np.ones(n); on=np.ones(n,bool); m=np.inf; R=0.; ag=[g if a else 1-g for g in G]
        # rho[t]: the chance to stay on the plan after visit t, a weighted harmonic mean over the rows still on it
        st=[np.ones(n,bool)]; cw=[np.ones(n)]
        for t in range(K): st.append(st[-1]&(d[f"A{t+1}"].values==a)); cw.append(np.where(st[-1],cw[-1]/ag[t],0))
        rho=[1.]*K
        for t in range(K-2,-1,-1):
            z=st[t+1]; rho[t]=rho[t+1]*(cw[t+1][z].sum()/(cw[t+1][z]/ag[t+1][z]).sum() if z.any() else 0.)
        for t in range(K):
            g=G[t] if a else 1-G[t]; z=on
            if not z.any(): return 0.,99.
            q=np.full(z.sum(),d.Y[on].mean() if t else d.Y.mean()); full=np.zeros(z.sum())
            m=min(m,dec(c[z],g[z])); 
            # curve of the rows still at risk; rows off the plan keep their part in the rest
            Dz=D[z]; s,_,_=scan_sub(c[z],g[z],q,Dz,D,n,rho[t]); R=max(R,s)
            on=on&(d[f"A{t+1}"].values==a); c=np.where(on,c/g,0)
        return m,R
    for key,e in E.items():
        ci=e.ci if e.supplies_inference else None; nm=key
        if key.startswith("ey"): a=1 if "always" in key else 0; T=L["t"][a]; v=cnt(a,Dn[key])
        elif key.startswith("ate"): T=L["t"][1]-L["t"][0]; u,w=((cnt(1,Dn[next(k for k in Dn if k.startswith("ey") and "always" in k)]),cnt(0,Dn[next(k for k in Dn if k.startswith("ey") and "never" in k)])) if NEW else (cnt(1,Dn[key]),cnt(0,Dn[key]))); v=(min(u[0],w[0]),max(u[1],w[1]))
        else: continue
        rows.append((k,key.split("_")[0]+(":"+("always" if "always" in key and "vs" not in key else "never") if key.startswith("ey") else ""),float(ci[0]<=T<=ci[1]) if ci is not None and np.isfinite(ci[0]) else np.nan,v[0],v[1],""))
    return rows
from reach import I
def scan_sub(c,g,q,Dz,D,n,rho=1.):
    w=c/g; k=np.argsort(-w,kind="stable"); h,w,g2,q=c[k],w[k],g[k],q[k]; D2=Dz[k]**2; tot=(D**2).sum()
    a=h.cumsum(); m=rho*a*a/np.maximum((w*w*g2).cumsum(),1e-300); s=a/n; rest=np.sqrt(np.maximum(tot-D2.cumsum(),1e-12*tot))/n
    qb=(q*h).cumsum()/a; qb=np.clip(np.minimum(qb,1-qb),.01,.5); ok=m<=25
    if not ok.any(): return 0.,0,0
    return float((s[ok]/rest[ok]/np.exp(I(np.c_[m[ok],qb[ok]]))).max()),0,0
if __name__=="__main__":
    n,seed=int(sys.argv[1]),int(sys.argv[2]); keys=[k for k in LAWS if len(sys.argv)<4 or k.split()[0] in sys.argv[3].split(",")]
    with Pool(4) as p: o=pd.DataFrame([r for x in p.map(one,[(k,i,seed) for k in keys for i in range(n)],chunksize=5) for r in x],columns="law est cover half reach msg".split())
    o.to_csv(f"visits-{seed}.csv.gz",index=False)
    def s(d):
        x=dict(n=len(d),withheld=d.cover.isna().mean(),cover=d.cover.mean(),half=d.half.median(),reach=d.reach.median())
        for nm,z in (("reach",d.reach>1),("half10|reach",(d.half<10)|(d.reach>1)),("half20|reach",(d.half<20)|(d.reach>1))): x["fire "+nm]=z.mean(); x["n "+nm]=(~z).sum(); x["silent "+nm]=d.cover[~z].mean()
        return pd.Series(x)
    pd.set_option("display.width",250,"display.max_columns",40); print(o.groupby(["law","est"],sort=False).apply(s,include_groups=False).round(3).to_string()); print(o.msg[o.msg!=""].value_counts().head(5).to_string())
