"""Few clusters, paired: the interval of each draw beside the counts of the same draw, from the fit's own chances, weights and predictions.
Laws, fits and truths of the committed study few_cluster_longitudinal_designs, new seeds. python paired.py <draws> <seed> <J,J,..>"""
import os,sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
sys.path.insert(0,"/home/user/cleverly-tmle")
import numpy as np,pandas as pd,warnings
from multiprocessing import Pool
warnings.filterwarnings("ignore")
from tests.studies import clustered_panel_laws as L, few_cluster_longitudinal_designs as S
from rule2 import scan,half_followers
DES=[d for d in L.DESIGNS if d.outcome=="end" and not d.continuous]
def counts(F,frame,D,se,n,design):
    cum=np.asarray(F.cumulative_unbounded); lim=np.asarray(F.cumulative); K=cum.shape[1]; plan=np.asarray(F.assignment); half=9e9; best=0.
    raw=[cum[:,0]]+[cum[:,t]/np.maximum(cum[:,t-1],1e-300) for t in range(1,K)]; stay=[np.ones(n,bool)]
    for t in range(K): stay.append(stay[-1]&(frame[f"A{t+1}"].values==plan[:,t])&((frame[f"C{t+1}"].values==1) if design.censoring=="censored" else True))
    W=[np.ones(n)]+[np.where(stay[t],1/lim[:,t-1],0) for t in range(1,K)]; rho=[1.]*K
    for t in range(K-2,-1,-1):
        z=stay[t+1]; rho[t]=rho[t+1]*(W[t+1][z].sum()/(W[t+1][z]/raw[t+1][z]).sum() if z.any() else 0.)
    tot=(n*se)**2; deff=tot/(D**2).sum()
    for t in range(K):
        z=stay[t]
        if not z.any(): return 0.,99.
        g=np.clip(raw[t][z],1e-9,1); c=1/lim[z,t]; q=np.asarray(F.steps[t].initial)[z]; q=np.clip(np.where(np.isfinite(q),q,.5),0,1)
        half=min(half,half_followers(c,g)); best=max(best,scan(c,g,W[t][z],q,D[z]**2*deff,tot,n,1.,rho[t])[0])
    return half,best
def one(z):
    dn,J,sz,i,seed=z; d=L.DESIGNS_BY_NAME[dn]
    try:
        f=L.draw(d,J,sz,np.random.SeedSequence([417,seed,J,i,DES.index(d)]).generate_state(1)[0].item()); r,_=S.fit_draw(d,f,J,"ltmle_in_sample","estimated",exclude=("stochastic",))
    except Exception as e: return [(dn,J,sz,i,"lost",repr(e)[:80],np.nan,np.nan,np.nan,np.nan)]
    T=S.estimand_truths(dn); n=len(f); fits={F.regimen.label:F for F in r.fits.values()}; m={}; out=[]
    for e in S.estimands(dn):
        x=r.estimates.get(e.name)
        if x is None or e.regimen=="stochastic": continue
        ci=x.ci if x.supplies_inference else None; cov=float(ci[0]<=T[e.name]<=ci[1]) if ci is not None and np.isfinite(ci[0]) else np.nan
        if e.versus is None: m[e.regimen]=counts(fits[e.regimen],f,np.asarray(x.influence_curve),float(x.plugin_std_error),n,d); h,b=m[e.regimen]
        else: h,b=min(m[e.regimen][0],m[e.versus][0]),max(m[e.regimen][1],m[e.versus][1])
        out.append((dn,J,sz,i,"mean" if e.versus is None else "contrast",e.name,cov,h,b,float(x.support.label=="supported")))
    return out
if __name__=="__main__":
    n,seed=int(sys.argv[1]),int(sys.argv[2]); Js=[int(x) for x in sys.argv[3].split(",")]
    with Pool(4) as p: o=pd.DataFrame([r for x in p.map(one,[(d.name,J,sz,i,seed) for J in Js for d in DES for sz in ("equal40","unequal40") for i in range(n)],chunksize=4) for r in x],columns="design J size draw kind est cover half reach today".split())
    o.to_csv(f"paired-{seed}-{sys.argv[3]}.csv.gz",index=False); print((o.kind=="lost").mean(),o[o.kind=="lost"].est.value_counts().head(3))
    o=o[o.kind!="lost"]; o["f"]=(o.half<12)|(o.reach>.6); w=o[o.cover.notna()]
    print(w.groupby(["J","size","kind"]).apply(lambda d:pd.Series(dict(n=len(d),cover=d.cover.mean(),fire=d.f.mean(),cov_silent=d.cover[~d.f].mean(),cov_fired=d.cover[d.f].mean(),miss=((d.cover==0)&~d.f).mean(),today_mark=1-d.today.mean())),include_groups=False).round(3).to_string())
