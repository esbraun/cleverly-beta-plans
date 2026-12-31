"""Several visits, the two plain counts of plan rev 3 on the library's own fitted chances and weights. The contrast carries the marks of its means.
python visits4.py <draws> <seed> <laws or part 0-3>"""
import os,sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
import numpy as np,pandas as pd,warnings
from multiprocessing import Pool
warnings.filterwarnings("ignore")
import visits as V
from visits import law,LR,LTMLE,ex
from cleverly.learners import GLM
from simple import half as HALF,unit
def rare2(n,s,p,b):
    "the second review's law: first chance .5, second p in the group and .5 outside, risk b throughout"
    def draw(r):
        S=r.binomial(1,s,n); a=r.binomial(1,.5,n); c=r.binomial(1,np.where(S,p,.5)); return pd.DataFrame(dict(X=r.normal(size=n),S=S,L2=r.binomial(1,.5,n),A1=a,A2=c,Y=r.binomial(1,b,n))),None
    return dict(draw=draw,K=2,t={0:b,1:b},grp=True)
LAWS=dict(V.LAWS)
LAWS.update({"N1 group visit 1 n2500 k3":lambda:law(2500,3,.3,(.06,1,.05,.5),base=-1.2),"N2 group visit 2 n1000 k2":lambda:law(1000,2,.4,(.10,2,.05,.5),base=-1.8),"N3 group drop visit 2 n2000 k2":lambda:law(2000,2,.3,(.09,2,.07,-.4),base=.5),
 "N4 group visit 4 n3000 k4":lambda:law(3000,4,.2,(.10,4,.07,.5),base=-1.8),"N5 good n1200 k3":lambda:law(1200,3,.35),"N6 good n2500 k2 rare":lambda:law(2500,2,.5,base=-2.8),"N7 fair n1500 k3":lambda:law(1500,3,.55),"N8 wrong n1200 k2":lambda:law(1200,2,.6,wrong=True),"R9217 rare":lambda:rare2(3000,.32,.08,.04)})
C={}
def counts(f,label,D,d,n):
    "half count and shift of one mean, from the fitted object"
    F=f.fits[label]; cum=np.asarray(F.cumulative_unbounded); lim=np.asarray(F.cumulative); K=cum.shape[1]; on=np.column_stack([d[f"A{t+1}"].values==(label=="always") for t in range(K)]); half=9e9; best=0.
    raw=[cum[:,0]]+[cum[:,t]/np.maximum(cum[:,t-1],1e-300) for t in range(1,K)]; stay=[np.ones(n,bool)]
    for t in range(K): stay.append(stay[-1]&on[:,t])
    W=[np.ones(n)]+[np.where(stay[t],1/lim[:,t-1],0) for t in range(1,K)]                 # weight of a row before visit t+1, as applied
    rho=[1.]*K
    for t in range(K-2,-1,-1):
        z=stay[t+1]; w=np.where(z,W[t+1],0); rho[t]=rho[t+1]*(w[z].sum()/(w[z]/raw[t+1][z]).sum() if z.any() else 0.)
    tot=(D**2).sum(); st=F.steps
    for t in range(K):
        z=stay[t]
        if not z.any(): return 0.,99.
        g=np.clip(raw[t][z],1e-9,1); h=W[t][z]; c=1/lim[z,t]; q=np.clip(np.asarray(st[t].initial)[z],0,1)
        if not np.isfinite(q).all(): q=np.where(np.isfinite(q),q,np.nanmean(q))
        half=min(half,HALF(c,g)); best=max(best,unit(c,g,h,1.,np.sqrt(tot),rho[t]))
    return half,best
def one(z):
    k,i,seed=z
    if k not in C: C[k]=LAWS[k]()
    L=C[k]; d,G=L["draw"](np.random.default_rng([416,seed,i])); K=L["K"]; n=len(d); base=["X"]+(["S"] if L["grp"] else [])
    if not L["grp"]: d=d.drop(columns="S")
    try: f=LTMLE({"always":1,"never":0},reference="never",n_folds=1,outcome_learner=LR(),pseudo_learner=GLM(),treatment_learner=LR(),simultaneous=False,random_state=1).fit(d,outcome="Y",baseline=base,treatment=[f"A{t}" for t in range(1,K+1)],time_varying=[[]]+[[f"L{t}"] for t in range(2,K+1)])
    except Exception as e: return [(k,i,"lost",np.nan,np.nan,np.nan,repr(e)[:80])]
    E=f.estimates; out=[]; m={}
    for key,e in E.items():
        a="always" if key.startswith("ey") and "always" in key else "never" if key.startswith("ey") else "ate"
        if a!="ate": m[a]=counts(f,a,np.asarray(e.influence_curve),d,n); T=L["t"][a=="always"]
        else: T=L["t"][1]-L["t"][0]
        ci=e.ci if e.supplies_inference else None; out.append([k,i,a,float(ci[0]<=T<=ci[1]) if ci is not None and np.isfinite(ci[0]) else np.nan,None,None,"supported" if e.support.label=="supported" else "x"])
    u=(min(v[0] for v in m.values()),max(v[1] for v in m.values()))
    for r in out: r[4],r[5]=m.get(r[2],u)
    return out
def table(o):
    o=o[o.est!="lost"]
    def s(d):
        w=d.cover.notna(); f=(d.half<12)|(d.reach>1); q=w&~f
        return pd.Series(dict(cover=d.cover[w].mean(),withheld=1-w.mean(),followers=(d.half<12)[w].mean(),shift=(d.reach>1)[w].mean(),fire=f[w].mean(),silent=q.sum(),cov_silent=d.cover[q].mean(),miss=((d.cover==0)&q).mean(),fire20=((d.half<20)|(d.reach>1))[w].mean()))
    return o.groupby(["law","est"],sort=False).apply(s,include_groups=False).round(3)
if __name__=="__main__":
    n,seed,part=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; ks=list(LAWS); ks=ks[int(part)::4] if part.isdigit() else [k for k in ks if k.split()[0] in part.split(",")]
    with Pool(4) as p: o=pd.DataFrame([r for x in p.map(one,[(k,i,seed) for k in ks for i in range(n)],chunksize=5) for r in x],columns="law draw est cover half reach msg".split())
    o.to_csv(f"plain2-{seed}-{part}.csv.gz",index=False); pd.set_option("display.width",220,"display.max_rows",500); print(table(o).to_string()); print(o[o.est=="lost"].msg.value_counts().head(3).to_string())
