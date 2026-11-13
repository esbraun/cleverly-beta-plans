"""Probe 4: SDR under p4 at n = 4,000, the rich first-node basis projected onto [0, 1] or not (paired draws)."""
import warnings, numpy as np, pandas as pd
from multiprocessing import Pool
warnings.simplefilter("ignore")
from tests.studies import canonical_mtp_boundaries as S
from tests.studies import mtp_boundaries_common as B
NAME="ate_regimen[p4 vs natural]"; TRUTH=B.contrast("p4")
def job(r):
    frame=B.SAMPLERS["B"](4000, 5_000_000+r); out=[]
    for kind,pl in (("projected",B.UnitRangePseudo()),("unprojected",B.RichPseudo())):
        res=S.fit(frame,"B",(S.REFERENCE,"p4"),estimator="sdr",outcome="correct",pseudo_learner=pl)
        e=res[NAME]; out.append(dict(rep=r,kind=kind,psi=float(e.psi),se=float(e.std_error)))
    return out
if __name__=="__main__":
    with Pool(4) as p: res=p.map(job,range(240),chunksize=4)
    d=pd.DataFrame([x for rs in res for x in rs])
    for k,g in d.groupby("kind"):
        err=g.psi-TRUTH; cov=(np.abs(err)<=1.96*g.se).mean()
        print(k,"R",len(g),"bias/sd",round(err.mean()/err.std(),3),"SEratio",round(g.se.mean()/err.std(ddof=1),3),"RMS",round(np.sqrt((g.se**2).mean())/err.std(ddof=1),3),"cov",round(cov,3),"sd",round(err.std(),5))
    w=d.pivot(index="rep",columns="kind",values="psi"); print("corr projected/unprojected",round(w.corr().iloc[0,1],3), "sd of difference", round((w.projected-w.unprojected).std(),5))
