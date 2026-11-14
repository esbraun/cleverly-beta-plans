"""W3b and mass checks for cpoly: exponential law on unequal widths; segment masses."""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import recon
S = -1.3
e = np.array([0, .3, .5, 1.2, 1.4, 2.5, 2.7, 4.0]); F = lambda x: np.exp(S * x)
p = (F(e[:-1]) - F(e[1:])); p /= p.sum(); occ = np.ones(e.size - 1, bool)
v = np.linspace(0, 4, 4001)[1:-1]
got = recon.cpoly(np.repeat(p[None], v.size, 0), e, v, occ)
true = abs(S) * np.exp(S * v) / (F(e[0]) - F(e[-1]))
out = {"cpoly_exp_maxrel": float(np.max(np.abs(got / true - 1)))}
got2 = recon.slfp(np.repeat(p[None], v.size, 0), e, v, occ, "outer")
out["uncorrected_polygon_exp_maxrel"] = float(np.max(np.abs(got2 / true - 1)))
# segment-mass preservation on random probabilities with an empty bin and a one-bin segment
rng = np.random.default_rng(0)
e2 = np.array([0, .5, 1.1, 1.4, 2.0, 2.2, 3.5, 3.9, 5.0]); q = rng.dirichlet(np.ones(8)); occ2 = np.array([1, 1, 1, 0, 1, 0, 1, 1], bool)
xs = np.linspace(0, 5, 200001); dens = recon.cpoly(np.repeat(q[None], xs.size, 0), e2, xs, occ2)
segs = [(0, 3), (3, 4), (4, 5), (5, 6), (6, 8)]
errs = []
for b0, b1 in segs:
    sel = (xs >= e2[b0]) & (xs <= e2[b1]); errs.append(abs(np.trapezoid(dens[sel], xs[sel]) - q[b0:b1].sum()))
out["segment_mass_maxabs"] = float(max(errs))
print(json.dumps(out))
# steep case: slope -16 on the W3b widths (|s w| up to 17.6); passes needed to 1e-12
S2 = -16.0
e3 = np.array([0, .3, .5, 1.2, 1.4, 2.5, 2.7, 4.0]) * 1.0
F2 = lambda x: np.exp(S2 * x)
p3 = (F2(e3[:-1]) - F2(e3[1:])); p3 /= p3.sum()
v3 = np.linspace(0, 4, 4001)[1:-1]
true3 = abs(S2) * np.exp(S2 * v3) / (F2(e3[0]) - F2(e3[-1]))
res = {}
for it in (20, 50, 100, 200):
    g3 = recon.cpoly(np.repeat(p3[None], v3.size, 0), e3, v3, occ, iters=it)
    res[f"steep_iters{it}"] = float(np.max(np.abs(g3 / true3 - 1)))
print(json.dumps(dict(max_abs_sw=float(abs(S2) * np.diff(e3).max()), **res)))
