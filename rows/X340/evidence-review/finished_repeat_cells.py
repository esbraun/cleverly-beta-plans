"""Real fits of every gated cell on a stream of the check, read by the gates of the tried patch.
python finished_repeat_cells.py JOBS cell:draws ...   (run in the patched checkout)"""
import os, sys, warnings
for k in ("OMP","OPENBLAS","MKL"): os.environ.setdefault(f"{k}_NUM_THREADS","1")
sys.path[:0] = ["src", "."]; warnings.simplefilter("ignore")
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from tests.studies import cumulative_bound_omission as s
def one(key):
    c = s.CELLS[key[0]]; return s.key_records(c, key[1], "x340-repeat-check", s.draw(c, key[1], "x340-repeat-check"))
if __name__ == "__main__":
    keys = [(a.split(":")[0], i) for a in sys.argv[2:] for i in range(int(a.split(":")[1]))]
    with ProcessPoolExecutor(int(sys.argv[1])) as p: rows = pd.DataFrame([r for rs in p.map(one, keys, chunksize=4) for r in rs])
    b = rows[rows.arm == "bounded"]
    for n, f in b.groupby("cell"):
        t = s.gate_table(rows, [n]).set_index("gate"); past = s.past_cuts(f)
        print(n, len(f), "decision", t.loc["decision", "verdict"], "| finite", bool(np.isfinite(f[["ratio", "reach"]]).all().all()), "| withheld %.3f past both %.3f" % (f.withheld.mean(), past.mean()),
              "| min reach %.2f | levels under the cut %.3f" % (f.reach.min(), (f.level_ratio < s.CUT).mean()), t.reading.get("derived", ""), flush=True)
