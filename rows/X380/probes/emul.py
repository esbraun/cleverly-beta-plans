"""Exploratory, on draws already read: put the capped share back, se/sqrt(1-share), withhold above a limit."""
import sys,glob; sys.path[:0]=['/tmp/x380','.']
import numpy as np; from read import load,T,msm
G={}
for p in ('sw','cf'):
    for f in sorted(glob.glob(f'/tmp/x380/{p}_*.pkl')): G.setdefault(f.rsplit("_",1)[0],[]).append(f)
for k,v in G.items():
    ok=[]
    for f in v: ok+=load(f)[0]
    cfg,name=[(c,n) for c in msm.FITS for n in msm.DESIGNS if f"sw_{c}_{n}_" in v[0]][0]
    tr=np.concatenate(list(msm.coefficient_truths(name,msm.FITS[cfg][2]).values()))
    est=np.array([r[1] for r in ok]);df=np.array([r[2] for r in ok]);ddf=np.array([r[4] for r in ok]);h=T.ppf(.975,np.where(np.isfinite(df),df,1e6))
    keys=[m for m in ok[0][3] if m in("main","none") or m.endswith(("0.04","0.01","0.1",".04",".01",".1"))]
    Lm=np.array([r[5]["main"] for r in ok]); sh=np.isfinite(df)&(ddf>=2)&(Lm<=.01); print("\n",k.split('ltmle_')[-1],len(ok),keys)
    def row(lab,se,s):
        q=np.where(s,se/np.median(se,0),0);cov=np.array([(np.abs(est-tr)<=h*se)[s[:,j],j].mean() for j in range(est.shape[1])]);ra=[np.sqrt(np.mean(se[s[:,j],j]**2))/est[s[:,j],j].std() for j in range(est.shape[1])]
        print(f"{lab:18s} J {(q>5).sum()}/{(q>10).sum()}/{(q>30).sum()} dcov {(cov-row.b).min() if row.b is not None else 0:+.4f} {(cov-row.b).max() if row.b is not None else 0:+.4f} mincov {cov.min():.3f} ratio {min(ra):.2f}-{max(ra):.2f} wh {100*(1-s.sum()/sh.sum()):.2f}%"); return cov
    row.b=None; row.b=row("main",np.array([r[3]["main"] for r in ok]),sh)
    for m in keys[1:]:
        if m in("main","none"): continue
        if "f" in m: continue
        se=np.array([r[3][m] for r in ok]);L=np.array([r[5][m] for r in ok])
        for lim in (.01,.05,.1,.25,.5):
            row(f"{m} lim{lim}",se/np.sqrt(np.clip(1-L,1e-3,1)),sh&(L<=lim))
