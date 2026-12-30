"""Paired CPU smoke for pricing sensitivity, not a registered run or an inference check."""
from pathlib import Path
from time import process_time
import csv
import warnings
import numpy as np
from tests.studies import few_cluster_longitudinal_msm as M, few_cluster_longitudinal_designs as D
from cleverly.longitudinal import estimator as E
from support import projection,checks

here = Path(__file__).parent
warnings.filterwarnings("ignore")
original = E._msm_estimates
def capture(data,fits,**kwargs):
    global panel, records
    panel,records = data,fits
    return original(data,fits,**kwargs)
E._msm_estimates = capture


def probe():
    for m in records:
        parts = projection(panel,m)
        arrays = []
        for fit in m.fits:
            t = fit.horizon
            step = next(s for s in fit.steps if s.time==t)
            y = panel.event_by(t,fit.cause) if panel.is_survival else panel.outcome_at(t)
            live = step.trained_on & (step.clever!=0) & np.isfinite(y)
            arrays.append((live,np.asarray(y),np.asarray(panel.treatment)[:,:t]))
        for j in range(len(m.model.terms)):
            for mask in checks(parts,j):
                for k,(live,y,A) in enumerate(arrays):
                    rows = live & mask[:,k]
                    if rows.any():
                        for a in A.T:
                            for level in np.unique(a[rows]):
                                np.ptp(y[rows & (a==level)])


with (here/"timing.csv").open("w",newline="") as out:
    writer = csv.writer(out,lineterminator="\n")
    writer.writerow("name count fit i old extra error".split())
    for name in ("k1_l2_none_end","k2_l2_censored_end","k2_l2_none_survival","k2_l2_censored_competing"):
        d = D.law.DESIGNS_BY_NAME[name]
        for j in (10,30):
            for i in range(3):
                frame = D.law.draw(d,j,"equal40",3857100+i)
                for fit in ("ltmle_in_sample_known_identity","ltmle_cross_fitted_estimated_logit"):
                    start = process_time()
                    try: M.fit_draw(fit,d,j,frame)
                    except Exception as e:
                        writer.writerow([name,j,fit,i,process_time()-start,0,type(e).__name__])
                    else:
                        mid = process_time()
                        probe()
                        writer.writerow([name,j,fit,i,mid-start,process_time()-mid,""])
                    out.flush()
