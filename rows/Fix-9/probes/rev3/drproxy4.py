"""Reading: rev 3 reading (rread.rpoly, floor 1e-10); rev 3 grid (grids4, relative gap rule); same draws as the rev 2 version.
Remainder proxy sqrt(n) E_n[(r_n - r0)(Q0 - Q_ols)] / SD(D0), exact masses.  argv: law"""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, grids3, grids4, recon
import rread
from cleverly.learners.density import bin_edges, default_density_bins
TR = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))
law = sys.argv[1]; bound = TR[law][1]
for n in (2000, 8000, 32000):
    K = default_density_bins(n); out = {"shipped": [], "rev3": []}
    for d in range(8 if n < 32000 else 4):
        f = laws.draw(law, n, 4242 * n + d)
        w1, w2, a, y = (f[c].to_numpy(float) for c in ("W1", "W2", "A", "Y"))
        X = np.column_stack([np.ones(n), a, w1, w2]); beta = np.linalg.lstsq(X, y, rcond=None)[0]
        qerr = laws.q0(a, w1, w2) - X @ beta
        rt = laws.r0(law, a, w1, w2); c = laws.c_of(w1, w2)
        for k, (g, rd) in {"shipped": (lambda z: bin_edges(z, K), lambda p, e, v, o: recon.step(p, e, v)),
                           "rev3": (lambda z: grids4.gap_edges(z, K), lambda p, e, v, o: rread.rpoly(p, e, v, o))}.items():
            e = g(a); occ = np.histogram(a, e)[0] > 0; p = laws.bin_probs(law, e, c)
            rn = laws.ratio_from(law, lambda v: rd(p, e, v, occ), a)
            out[k].append(float(np.sqrt(n) * np.mean((rn - rt) * qerr) / bound))
    print(json.dumps({"law": law, "n": n, **{k: [round(float(np.mean(v)), 3), round(float(np.std(v)), 3)] for k, v in out.items()}}), flush=True)
