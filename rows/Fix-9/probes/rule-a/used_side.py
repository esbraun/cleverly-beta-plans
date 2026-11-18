"""The side rule (a) uses can zero a row: on law G under Shift(1), rows whose a - 1 lies below
their fold's training minimum read a zero column.  Their count, truth and share of the squared
ratio error, under rule (a) and the +-inf rule, on 20 draws at 2,000 and 5 at 20,000."""
import sys, warnings
sys.path.insert(0, "/home/user/cleverly-tmle"); sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/Fix-9/probes/rule-a")
warnings.simplefilter("ignore")
import numpy as np
from table import run, cd, law, Shift
for n, R in ((2000, 20), (20000, 3)):
    rows = []
    for d in range(R):
        frame = law.draw("G", n, 556000 + d); w1, w2, a, _ = law.columns(frame)
        r0 = law.pdf("G", a - 1, w1, w2) / law.pdf("G", a, w1, w2)
        ra, ri = run("a", cd(frame), Shift(1.0, cap=None)), run("inf", cd(frame), Shift(1.0, cap=None))
        low = a - 1 < np.sort(a)[0] + 1e-12 + 0  # approx: below the sample minimum
        low = a - 1 < a.min() + 0.0
        sa, si = (ra - r0) ** 2, (ri - r0) ** 2
        rows.append((low.sum(), r0[low].mean() if low.any() else np.nan, ra[low].mean() if low.any() else np.nan,
                     sa[low].sum() / sa.sum(), np.sqrt(sa.mean()), np.sqrt(si.mean()), np.sqrt(sa[~low].mean()), np.sqrt(si[~low].mean())))
    r = np.array(rows, dtype=float)
    print(f"n={n}: rows below min+1 median {np.median(r[:,0]):.0f}; their truth mean {np.nanmean(r[:,1]):.3f}, rule-(a) r_n mean {np.nanmean(r[:,2]):.3f}; "
          f"their share of rule-(a) squared error median {np.median(r[:,3]):.3f}; RMSE (a) med {np.median(r[:,4]):.4f} inf med {np.median(r[:,5]):.4f}; "
          f"RMSE on the other rows (a) {np.median(r[:,6]):.4f} inf {np.median(r[:,7]):.4f}", flush=True)
