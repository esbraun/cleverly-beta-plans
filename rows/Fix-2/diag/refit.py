"""Refit committed replicates of the three red band cells and record per-coordinate pieces."""
import sys, time, math, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
from cleverly.inference.multiplier import multiplier_critical_value
from tests.studies import default_band_properties as dbp
from tests.studies import stratified_tmle_properties as stp, stratified_law as law
from tests.studies.canonical_stratified_tmle import fit_cleverly as sfit

label, start, stop, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]

def fit(r):
    if label == 'strata':
        fr = law.sample(2000, stp._seed('interval_calibration', 'in_sample', r))
        res = sfit(fr, estimands=stp.CALIBRATION_ESTIMANDS, simultaneous=True)
        return res, {k: float(law.TRUTH[k]) for k in res.estimates}
    return dbp.fit_shape(label, 2000, dbp._seed(label, r))

rows = []; reps = []
t0 = time.time()
for r in range(start, stop):
    try:
        res, truth = fit(r)
    except Exception as exc:  # record and move on
        reps.append(dict(replicate=r, error=repr(exc))); continue
    names = list(res.estimates)
    ests = [res[n] for n in names]
    ic = np.column_stack([e.influence_curve for e in ests])
    se = np.array([e.std_error for e in ests])
    try:
        b = res.simultaneous
        c0 = float(b.critical_value) if b is not None else float('nan')
        covered = None if b is None else all(b.bands[n][0] <= truth[n] <= b.bands[n][1] for n in names)
    except Exception as exc:
        c0, covered = float('nan'), None
    c1 = multiplier_critical_value(ic, se, n=2000, n_replicates=10_000, kind='mammen', random_state=12345 + r)
    reps.append(dict(replicate=r, c0=c0, c1=c1, covered=covered, error=None))
    for j, (nm, e) in enumerate(zip(names, ests)):
        psi = float(e.psi); th = truth[nm]; s = float(e.std_error)
        if e.scale == 'ratio':
            sc, fpsi, fth, fse = 'log', float(e.inference_value), math.log(th), s
        elif e.bounds is not None and e.transform is None:
            lo, hi = map(float, e.bounds)
            sc = 'range_logit'
            ok = lo < psi < hi
            fpsi = math.log((psi - lo) / (hi - psi)) if ok else float('nan')
            fth = math.log((th - lo) / (hi - th))
            fse = s * (hi - lo) / ((psi - lo) * (hi - psi)) if ok else float('nan')
        else:
            sc, fpsi, fth, fse = 'identity', psi, th, s
        d = ic[:, j] - ic[:, j].mean(); sd = d.std()
        rows.append(dict(replicate=r, name=nm, j=j, psi=psi, truth=th, se=s, scale=sc,
                         lo=None if e.bounds is None else float(e.bounds[0]),
                         hi=None if e.bounds is None else float(e.bounds[1]),
                         fpsi=fpsi, ftruth=fth, fse=fse,
                         kish=float((d**2).sum()**2 / (d**4).sum()),
                         skew=float((d**3).mean() / sd**3), kurt=float((d**4).mean() / sd**4)))
    if (r - start) % 100 == 0:
        print(label, r, f"{time.time()-t0:.0f}s", flush=True)
pd.DataFrame(rows).to_parquet(out + '.coords.parquet')
pd.DataFrame(reps).to_parquet(out + '.reps.parquet')
print('done', time.time() - t0)
