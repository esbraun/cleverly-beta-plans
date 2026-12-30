"""Same timing pairs as timing.py, checking all cells of the ordinary fits."""
from pathlib import Path
from time import process_time
import csv
import warnings
import numpy as np
from tests.studies import few_cluster_longitudinal_designs as D
from cleverly.longitudinal import estimator as E

here = Path(__file__).parent
warnings.filterwarnings("ignore")
original = E._estimates
def capture(data,fits,*args,**kwargs):
    global panel,records
    panel,records = data,fits
    return original(data,fits,*args,**kwargs)
E._estimates = capture


def probe():
    for fit in records.values():
        t = fit.horizon
        step = next(s for s in fit.steps if s.time==t)
        y = panel.event_by(t,fit.cause) if panel.is_survival else panel.outcome_at(t)
        rows = step.trained_on & (step.clever!=0) & np.isfinite(y)
        for a in np.asarray(panel.treatment)[:,:t].T:
            for level in np.unique(a[rows]):
                np.ptp(y[rows & (a==level)])


with (here/"timing-designs.csv").open("w",newline="") as out:
    writer = csv.writer(out,lineterminator="\n")
    writer.writerow("name count fit i old extra error".split())
    for name in ("k1_l2_none_end","k2_l2_censored_end","k2_l2_none_survival","k2_l2_censored_competing"):
        d = D.law.DESIGNS_BY_NAME[name]
        for j in (10,30):
            for i in range(3):
                frame = D.law.draw(d,j,"equal40",3857100+i)
                for fit in ("ltmle_in_sample_known","ltmle_cross_fitted_estimated"):
                    start = process_time()
                    try: D.fit_draw(d,frame,j,*fit.rsplit("_",1))
                    except Exception as e:
                        writer.writerow([name,j,fit,i,process_time()-start,0,type(e).__name__])
                    else:
                        mid = process_time()
                        # Amortize the CPU clock resolution.
                        for _ in range(50): probe()
                        writer.writerow([name,j,fit,i,mid-start,(process_time()-mid)/50,""])
                    out.flush()
