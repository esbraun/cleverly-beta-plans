"""Finding 2: percentile coverage, additive msm under fold targeting, 300 rows, 5 folds.
Same draws read three ways: every replicate (as rule R4 would keep them), the survivors, and by whether more than half were lost."""
from change_common import *
import sys, json
from cleverly.exceptions import _UnidentifiedProjectionError as U
part, reps, B, P = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
flags=[]; keep=[False]; hit=[False]
orig_fe=TMLE._fold_estimates
def fe(self,*a,**k):
    try: return orig_fe(self,*a,**k)
    except (U, np.linalg.LinAlgError):
        if not keep[0]: raise
        hit[0]=True; return {}
TMLE._fold_estimates=fe
orig=TMLE._bootstrap_point_estimates
def once(self,*a,**k):
    keep[0]=True; hit[0]=False
    try: out=orig(self,*a,**k); flags.append(hit[0]); return out
    finally: keep[0]=False
TMLE._bootstrap_point_estimates=once
rng=np.random.default_rng([333,part]); out=open(f"cov{part}_{P}.jsonl","w"); done=tried=0
truth=dict(zip(["msm[one]","msm[a]","msm[V]"],[5-P/2,1+P,1.0]))
while done<reps:
    tried+=1; v=rng.random(N)<P; a=rng.integers(0,2,N).astype(float); w=rng.normal(size=N)
    if any(v[f].sum()==0 for f in FOLDS): continue
    y=5+.5*w+a*(1.+v)+.5*v+rng.normal(size=N)
    flags.clear()
    try: r=fit(pd.DataFrame(dict(Y=y,A=a,V=v.astype(float),W=w)),targeting_scheme="fold",n_bootstrap=B,**msm(additive=True)).single()
    except Exception as e: print(type(e).__name__,str(e)[:90]); continue
    done+=1; fl=np.array(flags); b=r.bootstrap; row=dict(m=int(v.sum()),lost=int(fl.sum()),other=b.n_failed,nf=len(fl))
    for n,t in truth.items():
        d=b.draws[n]; e=r.estimates[n]
        for lab,x in (("all",d),("surv",d[~fl] if len(fl)==len(d) else d[:0])):
            lo,hi=np.quantile(x,[.025,.975]) if x.size>1 else (np.nan,np.nan)
            row[f"{n}|{lab}"]=[bool(lo<=t<=hi),float(hi-lo)]
        row[n+"|inf"]=str(e.inference); row[n+"|wald"]=bool(abs(e.psi-t)<=1.96*e.plugin_std_error)
    out.write(json.dumps(row)+"\n"); out.flush()
print("done",done,"tried",tried)
