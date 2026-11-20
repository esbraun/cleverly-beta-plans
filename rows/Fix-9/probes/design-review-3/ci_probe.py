import sys
sys.path[:0]=['.']
import numpy as np, pandas as pd
from tests.studies import mtp_density_tails_pilot as p, mtp_density_tails_fits as fits, mtp_density_tails_properties as prop
scales=[]
orig=fits._point_fit
def wrap(result, initial=float("nan")):
    single = result.single() if hasattr(result, "single") else result
    (key,) = single.estimates
    e=single.estimates[key]
    scales.append((e.interval_scale, getattr(e,'effective_df',None), getattr(e,'acceleration',None)))
    return orig(result, initial)
fits._point_fit=wrap
rows=p.load()
labels=sys.argv[1].split(',')
k=int(sys.argv[2])
for label in labels:
    for r in range(k):
        scales.clear()
        new=p._one(label,r)
        for row in new:
            old=rows.loc[(rows.label==label)&(rows.replicate==r)&(rows.reading.fillna('')==(row['reading'] or ''))]
            est,se=row['estimate'],row['std_error']
            print(label,r,row['reading'],scales[:1], "covered new",row['covered'],"old",int(old.covered.iloc[0]) if len(old) else None, flush=True)
