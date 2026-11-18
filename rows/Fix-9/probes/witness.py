"""Tail-weight witness candidates at exact bin masses (law G, Shift +1): top-1% median r_n/r0, r_n/r0 at the max."""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import law, repr_h as R, grids, mm
from cleverly.learners.density import bin_edges, default_density_bins
C = {
    "S0_shipped": (lambda a, n: bin_edges(a, default_density_bins(n)), R.step_density),
    "MM_equalmass": (lambda a, n: bin_edges(a, default_density_bins(n)), mm.mm_density),
    "S_hybrid": (lambda a, n: grids.hybrid_edges(a, default_density_bins(n), 20), R.step_density),
    "MM_hybrid": (lambda a, n: grids.hybrid_edges(a, default_density_bins(n), 20), mm.mm_density),
}
for n in (2000, 20000):
    for d in range(5):
        f = law.draw(n, 1000 * n + d)
        w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
        c = law.c_of(w1, w2); rt = law.r0(a, w1, w2)
        top = np.argsort(a)[-max(n // 100, 1):]; mx = int(np.argmax(a))
        row = dict(n=n, draw=d)
        for k, (g, dens) in C.items():
            e = g(a, n); p = R.bin_probs(e, c, False)
            rn = R.ratio(lambda v: dens(p, e, v), "shift", a)
            row[k] = [round(float(np.median(rn[top] / rt[top])), 3), round(float(rn[mx] / rt[mx]), 3), round(float(rn[mx]), 2)]
        print(json.dumps(row), flush=True)
