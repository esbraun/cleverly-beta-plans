"""Cell b1, bounded arm only: the coverage that the gates `price` and `added` will read.  python b1_size.py OUT START STOP JOBS"""
import os, sys, warnings
for k in ("OMP","OPENBLAS","MKL"): os.environ.setdefault(f"{k}_NUM_THREADS","1")
sys.path[:0] = ["src", "."]; warnings.simplefilter("ignore")
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
from tests.studies import cumulative_bound_omission as s
C = s.CELLS["b1"]
def one(i): return s.key_records(C, i, "x340-review-check", s.draw(C, i, "x340-review-check"), ("bounded",))[0]
if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[4])) as p: d = pd.DataFrame(p.map(one, range(int(sys.argv[2]), int(sys.argv[3])), chunksize=50))
    d.to_parquet(sys.argv[1]); sh = d[d.withheld == 0]; ad = sh[sh.ratio < .95]
    print(len(d), len(sh), sh.covered.mean(), len(ad), ad.covered.mean())
