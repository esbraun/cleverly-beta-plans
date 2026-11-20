import sys
sys.path[:0]=['.']
import numpy as np, pandas as pd
from tests.studies import mtp_density_tails_pilot as p, mtp_density_tails_fits as fits, mtp_density_tails_properties as prop
rows=p.load()
for label in sys.argv[1].split(','):
    cur=rows.loc[rows.label==label]
    reps=sorted(cur.replicate.unique())[: int(sys.argv[2])]
    flips=0; lo=[]; hi=[]; newc=0; oldc=0
    for r in reps:
        kind, case, n, _ = p.PILOTS[label]
        frame = fits.law.draw(fits.law_of(case), n, p.seed(label, r))
        f = fits.fit_density(case, frame) if kind=="density" else fits.fit_density(case, frame, outcome="wrong")
        truth=fits.truth(case)
        h=prop.CRITICAL*f.std_error
        lo.append((f.estimate-f.ci[0])/h); hi.append((f.ci[1]-f.estimate)/h)
        nc=int(f.ci[0]<=truth<=f.ci[1]); oc=int(cur.loc[cur.replicate==r,'covered'].iloc[0])
        newc+=nc; oldc+=oc; flips+= nc!=oc
    print(label,len(reps),"cov old",oldc/len(reps),"new",newc/len(reps),"flips",flips,
          "low ratio",np.round(np.quantile(lo,[0,.5,1]),5),"high ratio",np.round(np.quantile(hi,[0,.5,1]),5),flush=True)
