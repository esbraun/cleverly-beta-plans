"""Paired IID/cluster SE ratio (ratio of means) with a 99% percentile bootstrap, from committed rows."""
import sys
import numpy as np, pandas as pd
rng = np.random.default_rng(1)
def paired(r, stem):
    pos = r[r.cell == f"{stem}__t_reference"][["replicate", "std_error", "estimate"]]
    ctl = r[r.cell == f"{stem}__iid_t_control"][["replicate", "std_error"]]
    m = pos.merge(ctl, on="replicate", suffixes=("_cl", "_iid"))
    a, b = m.std_error_iid.to_numpy(), m.std_error_cl.to_numpy()
    est = a.mean() / b.mean()
    idx = rng.integers(0, len(a), (2000, len(a)))
    boots = a[idx].mean(1) / b[idx].mean(1)
    old = a.mean() / m.estimate.std(ddof=1)
    return est, np.quantile(boots, [0.005, 0.995]), old
for path in sys.argv[1:]:
    r = pd.read_parquet(path)
    stems = sorted({c.rsplit("__", 1)[0] for c in r.cell.unique() if c.endswith("__iid_t_control")})
    for s in stems:
        est, (lo, hi), old = paired(r, s)
        print(f"{s:55s} paired {est:.3f} [{lo:.3f}, {hi:.3f}]  old IID/emp {old:.3f}  {'PASS' if hi < 0.80 else 'red'}")
