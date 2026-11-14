"""Denby-Mallows bin family (Diaz & van der Laan 2011, Section 2.2) with exact masses.

Cut points where u(x) = x + c' F_n(x) crosses equally spaced levels (k bins), c' = c * range:
c = 0 equal width, c -> inf equal mass.  For each draw, report the best candidate over the library
(an oracle selector: a lower bound on what cross-validated selection over this library can reach)
for the histogram and the rev-2 reading, beside the rev-2 design.  argv: law n draws
"""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, grids2, recon
from cleverly.learners.density import bin_edges, default_density_bins

TR = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))
law, n, draws = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
bound = TR[law][1]
K0 = default_density_bins(n)
KS = sorted({5, 9, 13, max(5, K0 // 2), K0, 2 * K0, 4 * K0})
CS = [0.0, 0.01, 0.1, 0.5, 1.0, 3.0, 10.0, np.inf]


def dm_edges(a, k, c):
    s = np.sort(a)
    if np.isinf(c):
        return bin_edges(a, k)
    rng = s[-1] - s[0]
    F = (np.arange(1, s.size + 1) - 0.5) / s.size
    u = s + c * rng * F
    levels = np.linspace(u[0], u[-1], k + 1)
    e = np.interp(levels, u, s)
    e[0], e[-1] = s[0] - 1e-9 * max(rng, 1), s[-1] + 1e-9 * max(rng, 1)
    return np.unique(e)


for d in range(draws):
    f = laws.draw(law, n, 5150 * n + d + {"G": 0, "T": 1, "C": 2, "S": 3}[law] * 100000)
    w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
    c = laws.c_of(w1, w2)
    rt = laws.r0(law, a, w1, w2)
    def err(e, rd):
        p = laws.bin_probs(law, e, c)
        rn = laws.ratio_from(law, lambda v: rd(p, e, v), a)
        return float(np.sqrt(np.mean((rn - rt) ** 2)) / bound)
    best = {"step": (9.9, None), "v2": (9.9, None)}
    for k in KS:
        for cc in CS:
            e = dm_edges(a, k, cc)
            if e.size < 4:
                continue
            for name, rd in (("step", recon.step), ("v2", recon.v2)):
                x = err(e, rd)
                if x < best[name][0]:
                    best[name] = (x, (k, cc))
    e2 = grids2.robust_edges(a, K0, 20, 1.0)
    print(json.dumps(dict(law=law, n=n, draw=d,
                          dm_best_step=round(best["step"][0], 5), dm_step_arg=str(best["step"][1]),
                          dm_best_v2=round(best["v2"][0], 5), dm_v2_arg=str(best["v2"][1]),
                          rev2=round(err(e2, recon.v2), 5))), flush=True)
