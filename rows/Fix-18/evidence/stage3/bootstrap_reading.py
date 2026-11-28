import json,numpy as np
rng=np.random.default_rng(0)
for arm in ("stage1b","stage2","stage3"):
    r=[json.loads(l) for l in open(f"rows/Fix-18/stage12/{arm}.jsonl")]
    n=r[0]["n"]; est=np.array([x["estimate"] for x in r]); se=np.array([x["se"] for x in r])
    pn=np.array([x["pn_d0"] for x in r]); cv=np.array([x["curve_var"] for x in r]); v0=np.array([x["var_d0"] for x in r]); t=r[0]["truth"]
    R=est-t-pn
    def stats(i):
        V=est[i].var(ddof=1)
        return dict(nV_over_v0=n*V/v0[i].mean(), nVarPn_over_v0=n*pn[i].var(ddof=1)/v0[i].mean(), nSE2_over_v0=np.mean(n*se[i]**2)/v0[i].mean(),
                    cv_v0=np.mean(cv[i]/v0[i]), SEratio=se[i].mean()/np.sqrt(V), sqrtn_meanR_over_sd0=np.sqrt(n)*R[i].mean()/np.sqrt(v0[i].mean()),
                    nVarR_over_v0=n*R[i].var(ddof=1)/v0[i].mean(), bias_sd=(est[i].mean()-t)/np.sqrt(V), cov=np.mean(np.abs(est[i]-t)<=1.96*se[i]),
                    covEIF=np.mean(np.abs(est[i]-t)<=1.96*np.sqrt(v0[i]/n)))
    base=stats(np.arange(len(r)))
    bs=[stats(rng.integers(0,len(r),len(r))) for _ in range(500)]
    print(arm,n,"truth",round(t,5),"mean v0",round(v0.mean(),4))
    for k,v in base.items(): print(f"  {k:22s} {v:8.4f}  bootSE {np.std([b[k] for b in bs]):.4f}")
