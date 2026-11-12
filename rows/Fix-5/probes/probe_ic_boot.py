"""Probe 1: linearized (influence-curve) bootstrap intervals on the committed draws of the five-node price study.

For each committed replicate of pricing_{ltmle,sdr}_tau5 (same seeds, so the same fits), compute the
Wald interval, and from the fit's influence curve D: kappa, skew, the warning flag, and four bootstrap
intervals of the linearized estimator psi + mean(D*) - mean(D): percentile, BCa, equal-tailed and symmetric
bootstrap-t (B = 1999).  Also probe 3: the same with the property learners (FinalOutcome + SplinePseudo)
on fresh draws.
"""
import sys, os, warnings, numpy as np, pandas as pd
from multiprocessing import Pool
from scipy.stats import norm
warnings.simplefilter("ignore")
from tests.studies import canonical_mtp_pricing as P
from tests.studies import mtp_pricing_common as C
NAMES=("ey_regimen[price_down]","ate_regimen[price_down vs natural_prices]")
B=1999; Z=norm.ppf(0.975)
def intervals(psi, D, rng):
    n=D.size; d=D-D.mean(); s=np.sqrt(np.mean(d**2)/n)
    idx=rng.integers(0,n,(B,n)); Ds=d[idx]
    m=Ds.mean(1); sd=np.sqrt(((Ds-m[:,None])**2).mean(1)/n)
    draws=psi+m
    out={"se_ic":s}
    out["pct"]=tuple(np.quantile(draws,[0.025,0.975]))
    z0=norm.ppf((np.sum(draws<psi)+0.5*np.sum(draws==psi))/B)
    a=np.sum(d**3)/(6*np.sum(d**2)**1.5)
    def adj(al):
        zz=z0+norm.ppf(al); return norm.cdf(z0+zz/(1-a*zz))
    out["bca"]=tuple(np.quantile(draws,[adj(0.025),adj(0.975)]))
    t=m/sd
    lo,hi=np.quantile(t,[0.025,0.975]); out["bt_eq"]=(psi-hi*s, psi-lo*s)
    c=np.quantile(np.abs(t),0.95); out["bt_sym"]=(psi-c*s, psi+c*s)
    g=np.mean(d**3)/np.mean(d**2)**1.5; k=np.mean(d**4)/np.mean(d**2)**2
    out.update(skew=g,kappa=k,rel_sd=np.sqrt(max(k-1,0)/n), a=a, z0=z0)
    return out
def job(args):
    mode, est, r = args
    rng=np.random.default_rng(10_000+r)
    if mode=="primary":
        frame,truth=P.draw_scenario(f"pricing_{est}_tau5",5000,r)
        res=P.fit(frame,5,estimator=est,alpha=P.PRIMARY_ALPHA if est=="ltmle" else None)
    else:
        frame=C.sample(5000, 7_000_000+r, 5); truth=P.truth_of(5)
        res=P.fit(frame,5,("natural_prices","price_down"),estimator=est,outcome_learner=C.FinalOutcome(),pseudo_learner=C.SplinePseudo())
    rows=[]
    for name in NAMES:
        e=res[name]; o=intervals(float(e.psi), np.asarray(e.influence_curve,float), rng)
        row=dict(mode=mode,est=est,rep=r,estimand=name,truth=truth[name],psi=float(e.psi),se=float(e.std_error),
                 se_ic=o["se_ic"],skew=o["skew"],kappa=o["kappa"],rel_sd=o["rel_sd"],a=o["a"],z0=o["z0"])
        lo,hi=e.ci; row["wald_lo"],row["wald_hi"]=float(lo),float(hi)
        for k in ("pct","bca","bt_eq","bt_sym"): row[k+"_lo"],row[k+"_hi"]=o[k]
        rows.append(row)
    return rows
if __name__=="__main__":
    mode=sys.argv[1]; R=int(sys.argv[2]); out=sys.argv[3]
    tasks=[(mode,est,r) for r in range(R) for est in ("ltmle","sdr")]
    with Pool(4) as p:
        res=p.map(job,tasks,chunksize=8)
    pd.DataFrame([x for rs in res for x in rs]).to_parquet(out)
    print("done",len(res))
