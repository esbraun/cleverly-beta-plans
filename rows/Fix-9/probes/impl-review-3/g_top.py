import itertools, numpy as np, pandas as pd
from cleverly.learners import density as d
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_pilot as pilot
p = pd.read_csv("/home/user/cleverly-tmle/tests/canonical/mtp_density_tails/pilot.csv.gz")
x = p[(p.label == "ic_gap_tail_G_n20000") & (p.reading == "ic_gap")].sort_values("ratio_error").tail(3)
for r, g in zip(x.replicate, x.ratio_error):
    a = law.draw("G", 20_000, pilot.seed("ic_gap_tail_G_n20000", int(r)))["A"].to_numpy()
    o = np.sort(a); e = d.bin_edges(a, d.default_density_bins(a.size))
    loc = o[-2] - o[-2 - d.TAIL_ROWS]
    print(f"G draw {r}: gap {g:.4f} top spacing/local {(o[-1]-o[-2])/loc:.2f}; low {(o[1]-o[0])/(o[1+d.TAIL_ROWS]-o[1]):.2f}")
    print("   top edges", np.round(e[-4:], 3).tolist(), "counts", np.histogram(a, e)[0][-3:].tolist(), "bottom counts", np.histogram(a, e)[0][:3].tolist())
