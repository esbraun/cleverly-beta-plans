"""Most draws that a gate of learned-regimen-fold-covariance can lose in the worst way and still hold. usage: kmax.py CELL:GATE..."""
import sys, time, warnings
import pandas as pd
warnings.filterwarnings("ignore")
import other_readers as O
from tests.studies import learned_regimen_fold_covariance as m
P = pd.read_parquet("tests/canonical/learned_regimen_fold_covariance/property-replicates.parquet")
for a in sys.argv[1:]:
    c, gate = a.split(":"); gate = gate.replace("_", " "); x = P[P.cell == c].reset_index(drop=True); t = time.time()
    hold = lambda k: all(v is True for v in O.regimen(m, x, c, gate, k))
    lo, hi = 0, len(x) // 20
    if not hold(hi):
        while hi - lo > max(1, len(x) // 4000):
            k = (lo + hi) // 2; lo, hi = (k, hi) if hold(k) else (lo, k)
    else: lo = hi
    print(c, gate, "draws", len(x), "holds with the worst", lo, f"= {lo/len(x):.2%}", f"{time.time()-t:.0f}s", flush=True)
