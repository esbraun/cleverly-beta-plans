"""B6: does the primary separable walk (accepted on the score norm alone) end above its initial loss? Tree hazards, two causes, rare first visit. Also the exact binomial figures of m1. Usage: sepwalk.py evidence_dir n first last."""
import sys, numpy as np
from scipy.stats import beta, binom
print("m1: upper 99% limits, 10 and 3 of 2,100:", [round(beta.ppf(.99, k + 1, 2100 - k), 5) for k in (10, 3)], "pass at .002 and .00025:", [round(binom.cdf(k, 2100, p), 5) for k, p in ((10, .002), (3, .00025))], "five laws, union bound:", round(1 - 5 * sum(1 - binom.cdf(k, 2100, p) for k, p in ((10, .002), (3, .00025))), 4))
sys.path.insert(0, sys.argv[1]); a = sys.argv[2:5]
import cleverly.longitudinal.separable as sm, io, contextlib
OLD = sm.walk_separable; rec = []
def walk(*k, **q):
    s, f = OLD(*k, **q); l = np.array(f.walk_loss_trace); rec.append((l.max() - l[0], l[-1] - l[0], l[0], f.phase, f.converged)); return s, f
sm.walk_separable = walk
sys.argv = ["seph1", "sep"] + a + [".1"]
with contextlib.redirect_stdout(io.StringIO()): exec(open(__import__("os").path.join(sys.path[0], "seph1.py")).read())
r = np.array([x[:3] for x in rec]); print("separable walks", len(r), "with a reported loss above the start:", int((r[:, 1] > 1e-11 * abs(r[:, 2])).sum()), "largest relative rise", (r[:, 1] / abs(r[:, 2])).max(), "phases", {p: sum(x[3] == p for x in rec) for p in ("walk", "iterative", "jacobian")}, "converged", sum(x[4] for x in rec))
