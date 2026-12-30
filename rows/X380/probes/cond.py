import sys,numpy as np; sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'.']
from read import load,T,msm
# coverage and SE among shown estimates that a cap would withhold, pooled over coefficients
for f in sys.argv[1:]:
    ok,_=load(f); cfg,name=[(c,n) for c in msm.FITS for n in msm.DESIGNS if f"sw_{c}_{n}_" in f][0]
    tr=np.concatenate(list(msm.coefficient_truths(name,msm.FITS[cfg][2]).values()))
    est=np.array([r[1] for r in ok]); df=np.array([r[2] for r in ok]); ddf=np.array([r[4] for r in ok]); shown=np.isfinite(df)&(ddf>=2)
    sd=est.std(0); h=T.ppf(.975,np.where(np.isfinite(df),df,1e6))
    print(f.split("sw_")[1], "shown share",shown.mean().round(3))
    for k in ("T0.01","T0.04","T0.1"):
        lo=np.array([r[5][k] for r in ok]); 
        for a,b in ((.01,.05),(.05,.2),(.2,1.01)):
            s=shown&(lo>a)&(lo<=b)
            if s.sum()<5: continue
            out=[f"  {k} loss {a}-{b} n={s.sum()}"]
            for m in ("main","none","T0","T0.01","T0.04","T0.1"):
                se=np.array([r[3][m] for r in ok]); cov=np.abs(est-tr)<=h*se
                z=(est-tr)/sd
                out.append(f"{m}: cov {cov[s].mean():.3f} rms/rmse {np.sqrt(np.mean((se/sd)[s]**2)/np.mean(z[s]**2)):.2f}")
            print(" | ".join(out))
