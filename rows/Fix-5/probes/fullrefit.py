"""Probe 2: full-refit SDR bootstrap (B = 199) BCa and percentile on chosen committed draws of pricing_sdr_tau5."""
import sys, warnings, numpy as np, pandas as pd
from multiprocessing import Pool
warnings.simplefilter("ignore")
from sklearn.base import clone
from sklearn.linear_model import LinearRegression
from cleverly.longitudinal import SDR
from tests.studies import canonical_mtp_pricing as P
from tests.studies import mtp_pricing_common as C
from tests.studies.fractional_glm import QuasiBinomialGLM
NAME="ate_regimen[price_down vs natural_prices]"
def job(args):
    r, kind = args
    frame,truth=P.draw_scenario("pricing_sdr_tau5",5000,r)
    model=SDR(C.regimens(P.LABELS,5),reference=P.REFERENCE,outcome_learner=QuasiBinomialGLM(),
              pseudo_learner=LinearRegression(),treatment_learner=C.OracleRatio(),n_folds=1,
              g_bounds=P.G_BOUNDS,ratio="classifier",simultaneous=False,random_state=r,
              n_bootstrap=199,bootstrap_interval=kind,n_jobs=1)
    res=model.fit(frame,outcome="Y",**P.roles(5))
    out=[]
    for name in (NAME,"ey_regimen[price_down]"):
        e=res[name]; b=e.bootstrap
        out.append(dict(rep=r,kind=kind,estimand=name,truth=truth[name],psi=float(e.psi),se=float(e.std_error),
                        lo=float(b.ci[0]),hi=float(b.ci[1]),bsd=float(b.std_error),z0=b.z0,acc=b.acceleration,failed=b.n_failed))
    return out
if __name__=="__main__":
    d=pd.read_parquet("primary.parquet"); g=d[(d.est=="sdr")&(d.estimand==NAME)]
    miss=g[(g.wald_lo>g.truth)|(g.wald_hi<g.truth)].rep.tolist()
    cov=g[(g.wald_lo<=g.truth)&(g.wald_hi>=g.truth)].rep.sample(30,random_state=1).tolist()
    reps=sorted(miss)+sorted(cov)
    print(len(miss),len(cov),flush=True)
    with Pool(4) as p:
        res=p.map(job,[(r,"bca") for r in reps],chunksize=2)
    pd.DataFrame([x for rs in res for x in rs]).to_parquet("fullrefit.parquet"); print("done")
