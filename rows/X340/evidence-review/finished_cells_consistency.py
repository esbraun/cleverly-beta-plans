"""Real fits of the study's cells on a stream of the check: who is shown, and do the recorded
ratio and reach explain it?  python cells_consistency.py OUT JOBS cell:draws ..."""
import os, sys, warnings
for k in ("OMP","OPENBLAS","MKL"): os.environ.setdefault(f"{k}_NUM_THREADS","1")
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
sys.path[:0] = ["src", "."]
warnings.simplefilter("ignore")
from tests.studies import cumulative_bound_omission as s
STREAM = "x340-review-check"
def one(key):
    name, i = key
    c = s.CELLS[name]
    return s.key_records(c, i, STREAM, s.draw(c, i, STREAM))
if __name__ == "__main__":
    out, jobs, *cells = sys.argv[1:]
    keys = [(c.split(":")[0], i) for c in cells for i in range(int(c.split(":")[1]))]
    with ProcessPoolExecutor(int(jobs)) as p:
        rows = pd.DataFrame([r for rs in p.map(one, keys, chunksize=10) for r in rs])
    rows.to_parquet(out)
    b = rows[rows.arm == "bounded"].copy()
    b["rule"] = ((b.ratio < .95) & (b.reach >= .65)).astype(int)
    for n, f in b.groupby("cell"):
        sh = f[f.withheld == 0]; ad = sh[sh.ratio < .95]
        print(n, len(f), "shown", len(sh), "added", len(ad), "shown cov %.4f" % sh.covered.mean(),
              "added cov %.4f" % ad.covered.mean(), "rule!=status", int((f.rule != f.withheld).sum()),
              "reach>=.65 %.4f" % (f.reach >= .65).mean(), "sec/key %.2f" % rows[rows.cell == n].groupby("replicate").seconds.sum().mean(),
              dict(f.status.value_counts()), flush=True)
