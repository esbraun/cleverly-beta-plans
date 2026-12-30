"""Tables of sw2.py's files: python tab2.py PREFIX [cap,share ...]; a loss over 1% that a unit sets alone always withholds."""
import sys,os,glob,pickle; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),'.']
import numpy as np
from scipy.stats import t as T
from tests.studies import few_cluster_longitudinal_msm as msm
def truth(fit,name,point):
    if not point: return np.concatenate(list(msm.coefficient_truths(name,msm.FITS[fit][2]).values()))
    from tests.studies import few_cluster_point_estimands as S; return np.array(list(S.truths(fit.split(":")[2],S.law(name)).values()))
def one(f,rules):
    fit,name,sizes,J=os.path.basename(f)[:-4].split("~")[1:5]; o=pickle.load(open(f,"rb")); point=fit.startswith("point:")
    ok=[r for r in o if len(r)>3 and r[3]]; cat=lambda k,i:np.array([np.concatenate([z[k][i] for z in r[3]]) for r in ok]); ddf=np.array([np.concatenate([z["df"] for z in r[3]]) for r in ok])
    main,L0=cat("main",0),cat("main",1); sh=(ddf>=2)&(L0<=.01)
    if True:
        est=np.array([r[1] for r in ok]); df=np.array([r[2] for r in ok]); sh&=np.isfinite(df); tr=truth(fit,name,point); h=T.ppf(.975,np.where(np.isfinite(df),df,1e6))
    print(f"\n{fit} {name} {sizes} {J}: {len(ok)} of {len(o)} fits"); base=None; n0=cat('none',0); q0=n0/np.median(n0,0)
    for lab in ["main","none"]+rules:
        if lab in("main","none"): se,s=cat(lab,0),sh
        else:
            c,l=lab; cap=cat(c,2); se=cat(c,0)/np.sqrt(1-np.minimum(cap,l)); s=sh&(cat(c,1)<=.01)&(cap<=l); new=(ddf>=2)&(L0>.01)&(cat(c,1)<=.01)&(cap<=l)
        q=np.where(s,se/np.median(se,0),0); txt=f"{str(lab):14s} max {q.max():6.1f} jumps {(q>5).sum()}/{(q>10).sum()}/{(q>30).sum()} (over 10 where the first-order one is not: {((q>10)&(q0<=10)).sum()}) withheld {100*(1-s.sum()/sh.sum()):.2f}%"
        if True:
            p=range(est.shape[1]); cov=np.array([(np.abs(est-tr)<=h*se)[s[:,j],j].mean() for j in p]); ra=[np.sqrt(np.mean(se[s[:,j],j]**2))/est[s[:,j],j].std() for j in p]; base=cov if base is None else base
            txt+=f" coverage {cov.min():.3f}-{cov.max():.3f} largest fall {(cov-base).min():+.4f} ratio {min(ra):.2f}-{max(ra):.2f}"
        if lab not in("main","none"): txt+=f" newly shown {new.sum()}"
        print(txt)
if __name__=="__main__":
    for f in sorted(glob.glob(f"/tmp/x380/{sys.argv[1]}~*.pkl")): one(f,[tuple(float(v) for v in a.split(",")) for a in sys.argv[2:]])
