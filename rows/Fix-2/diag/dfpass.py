"""Second pass: a model-assisted Satterthwaite df per coordinate (cell-averaged D^2 as s_i^2)."""
import sys, time, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
from tests.studies import default_band_properties as dbp
from tests.studies import stratified_tmle_properties as stp, stratified_law as law
from tests.studies.canonical_stratified_tmle import fit_cleverly as sfit
label, start, stop, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
rows = []; t0 = time.time()
for r in range(start, stop):
    if label == 'strata':
        fr = law.sample(2000, stp._seed('interval_calibration', 'in_sample', r))
        res = sfit(fr, estimands=stp.CALIBRATION_ESTIMANDS, simultaneous=False)
    else:
        fr, _ = dbp.SOURCES[label].draw(2000, dbp._seed(label, r))
        src = dbp.SOURCES[label]
        res = src.fit(fr)
    keys = [c for c in fr.columns if c != 'Y']
    cell = fr[keys].astype(str).agg('|'.join, axis=1).to_numpy()
    _, code = np.unique(cell, return_inverse=True)
    ncell = code.max() + 1
    for nm, e in res.estimates.items():
        d = e.influence_curve - e.influence_curve.mean(); d2 = d**2
        s2 = (np.bincount(code, d2, ncell) / np.bincount(code, None, ncell))[code]
        rows.append(dict(replicate=r, name=nm, nu_model=float(s2.sum()**2 / (s2**2).sum()), ncell=int(ncell)))
    if (r - start) % 200 == 0: print(label, r, f"{time.time()-t0:.0f}s", flush=True)
pd.DataFrame(rows).to_parquet(out + '.df.parquet'); print('done', time.time() - t0)
