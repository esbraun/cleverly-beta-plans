import sys,os,glob; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),'.']
import numpy as np; from read import load,T,msm
def one(files,modes):
    ok=[];bad=[]
    for f in files: a,b=load(f); ok+=a; bad+=b
    cfg,name=[(c,n) for c in msm.FITS for n in msm.DESIGNS if f"sw_{c}_{n}_" in files[0]][0]; J=files[0].split("_")[-2]
    tr=np.concatenate(list(msm.coefficient_truths(name,msm.FITS[cfg][2]).values())); est=np.array([r[1] for r in ok]); df=np.array([r[2] for r in ok]); ddf=np.array([r[4] for r in ok])
    h=T.ppf(.975,np.where(np.isfinite(df),df,1e6)); base=None; m0=None
    for lab,k in modes:
        se=np.array([r[3][k] for r in ok]); lo=np.array([r[5][k] for r in ok]); main=np.array([r[5]["main"] for r in ok]); sh=np.isfinite(df)&(ddf>=2)&(main<=.01); s=sh&(lo<=.01)
        q=np.where(s,se/np.median(se,0),0); p=est.shape[1]; cov=np.array([(np.abs(est-tr)<=h*se)[s[:,j],j].mean() for j in range(p)]); ra=np.array([np.sqrt(np.mean(se[s[:,j],j]**2))/est[s[:,j],j].std() for j in range(p)])
        if lab=="main": base=cov; al=se
        print(f"| `{name}`, {J}, {cfg.replace('ltmle_','')} | {len(ok)} | {lab} | {(q>5).sum()} / {(q>10).sum()} / {(q>30).sum()} | {cov.min():.3f} to {cov.max():.3f} | {(cov-base).min() if base is not None else 0:+.4f} | {ra.min():.2f} to {ra.max():.2f} | {100*(1-s.sum()/sh.sum()):.2f}% | {np.abs(se/al-1).max():.3f} |")
if __name__=="__main__":
    pre=sys.argv[1]; G={}
    for f in sorted(glob.glob(f"/tmp/x380/{pre}*.pkl")): G.setdefault(f.rsplit("_",1)[0],[]).append(f)
    for v in G.values(): one(v,[("main","main"),("none","none")]+([("R1","T0"),("cap 10","T0.01"),("**cap 5**","T0.04"),("cap 3.2","T0.1")] if pre=="sw" else [("cap 10","P.01"),("**cap 5**","P.04"),("cap 3.2","P.1")]))
