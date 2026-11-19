import sys
sys.path[:0]=['.']
from tests.studies import mtp_density_tails_pilot as p, mtp_density_tails_fits as fits, mtp_density_tails_properties as prop
rows=p.load()
for est in sys.argv[1].split(','):
  label=f"calibration_{est}"
  for r in [int(x) for x in sys.argv[2].split(',')]:
    frame=fits.draw_longitudinal(2000,p.seed(label,r))
    res=fits.fit_longitudinal(est,frame)
    for k in fits.LONGITUDINAL_ESTIMANDS:
        e=res[k]; lo,hi=e.ci; h=prop.CRITICAL*e.std_error
        t=fits.LONGITUDINAL_TRUTH[k]
        old=rows.loc[(rows.label==label)&(rows.replicate==r)&(rows.reading==k),'covered']
        print(est,r,k,e.interval_scale,f"low {(e.psi-lo)/h:.4f} high {(hi-e.psi)/h:.4f}","cov",int(lo<=t<=hi),"old",int(old.iloc[0]) if len(old) else None,flush=True)
