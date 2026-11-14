import numpy as np, sys, json, math
sys.path.insert(0, "/tmp/claude-0/fix9-review")
import law, grids, mm
from outlier import gap, step
from cleverly.learners.density import bin_edges, default_density_bins
ok = lambda n: math.ceil(320 * (n / 2000.0) ** (2.0 / 3.0))
for n in (2000, 20000):
    for d in range(2):
        f = law.draw(n, 777 * n + d); w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A")); c = law.c_of(w1, w2)
        m = np.ones(n, bool)
        eo = grids.hybrid_edges(a, ok(n)); ed = grids.hybrid_edges(a, default_density_bins(n))
        print(json.dumps(dict(n=n, d=d, K_oracle=ok(n), B_refined_at_oracleK=eo.size - 1,
            mm_refined_oracleK=round(gap(eo, mm.mm_density, a, c, w1, w2, m), 4),
            mm_refined_default=round(gap(ed, mm.mm_density, a, c, w1, w2, m), 4),
            step_equalmass_oracleK=round(gap(bin_edges(a, ok(n)), step, a, c, w1, w2, m), 4))))
