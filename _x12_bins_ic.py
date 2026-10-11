"""IC inflation vs bins and n (single draws). Not committed."""
import sys, warnings
WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT, WT + "/src"]
warnings.simplefilter("ignore")
import numpy as np
from tests.studies import longitudinal_mtp_common as c, longitudinal_mtp_properties as p, canonical_longitudinal_mtp as s
for n in (int(x) for x in sys.argv[1].split(",")):
    f = c.sample_continuous(n, 777)
    eif = c.continuous_eif("up", f) - c.continuous_eif("natural", f)
    w, a1, l2, a2 = (f[k].to_numpy(dtype=float) for k in ("W", "A1", "L2", "A2"))
    t2 = c._node_ratio("up", 2, a2, c.mean2(w, a1, l2), a1)
    for K in (int(x) for x in sys.argv[2].split(",")):
        s.DENSITY_BINS = K
        r = p.continuous_fit(f, "both_correct")
        ic = np.asarray(r.influence_curves[p.UP], dtype=float)
        b2 = np.asarray(r.fits["up"].node_ratio, dtype=float)[:, 1]
        err = np.abs(b2 - t2)
        tail = (a2 < np.quantile(a2, 0.02)) | (a2 > np.quantile(a2, 0.98))
        print(n, K, "sd ratio", round(ic.std() / eif.std(), 4), "mean|err|", round(err.mean(), 4), "tail mean|err|", round(err[tail].mean(), 4), "max", round(err.max(), 3), flush=True)
