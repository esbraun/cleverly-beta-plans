"""Finding 5.  The reading over the followers with a raw 0, on the modified `groups` law of the
report: what the rule and the rule without that reading show, and what the difference covers.
python zero_reading.py DRAWS JOBS"""
import os, sys, warnings
for k in ("OMP","OPENBLAS","MKL"): os.environ.setdefault(f"{k}_NUM_THREADS","1")
sys.path[:0] = ["src", "."]; warnings.simplefilter("ignore")
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
from cleverly.longitudinal import _omission as o
from tests.unit import test_cumulative_bound_omission_reach as t
full, less = o.residual_size, t._without("zero")
TRUTH = .006 * 2 + .004 * 3
def one(seed):
    x = t._groups(seed); x.loc[(x.W == 1) & (x.A == 1), "Y"] -= 2; x.loc[(x.W >= 2) & (x.A == 1), "Y"] = 3
    out = {"seed": seed}
    for k, f in (("full", full), ("less", less)):
        o.residual_size = f
        r = t._one_node(x, .1, folds=5, q_bounds=(-11., 11.))
        a = r[t.ALWAYS]; lo, hi = a.plugin_interval
        out |= {k: a.supplies_inference, k + "_reach": a.omission_reach, "ratio": a.bound_ratio, "cov": lo <= TRUTH <= hi}
    a = t._one_node(x, 1e-6, folds=1, q_bounds=(-11., 11.))[t.ALWAYS]; lo, hi = a.plugin_interval
    return out | {"open": lo <= TRUTH <= hi}
if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[2])) as p: d = pd.DataFrame(p.map(one, range(4, 4 + int(sys.argv[1])), chunksize=5))
    print(d.head(1).T); print(d[["full", "less", "cov", "open"]].mean())
    for n, m in (("shown by the rule", d.full), ("shown only without the reading", d.less & ~d.full)):
        print(n, int(m.sum()), "cover %.3f, unclipped in sample %.3f" % (d[m]["cov"].mean(), d[m].open.mean()))
