"""W3a, W3d, W9c on the rev 3 reading (rread)."""
import json
import numpy as np
import rread
out = {}
rng = np.random.default_rng(5)
e = np.sort(np.concatenate([[0, 10], rng.uniform(0, 10, 14)])); B = e.size - 1
occ = np.ones(B, bool); occ[[4, 9]] = False           # empty bins
p = rng.dirichlet(np.ones(B), size=6)
p[0, 2] = 1e-12; p[1, 12] = 0.0                         # a floored bin on row 0, an exact zero on row 1
p = p / p.sum(1, keepdims=True)
K = rread.knots(p, e, occ)
seg_err = 0.0
for i in range(p.shape[0]):
    xs = np.linspace(0, 10, 400001)
    d = rread.evaluate({k: (v[[i] * xs.size] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in K.items()}, e, xs)
    # quadrature over every bin vs reading masses, and segment sums vs p sums
    for b in range(B):
        sel = (xs >= e[b]) & (xs <= e[b + 1])
        q = np.trapezoid(d[sel], xs[sel])
        seg_err = max(seg_err, abs(q - rread.bin_masses(K)[i, b]))
out["W3a_quadrature_vs_closed_form_bin_mass"] = float(seg_err)
bm = rread.bin_masses(K)
# segment sums
L = np.zeros_like(K["act"]); 
dev = 0.0
for i in range(p.shape[0]):
    act = K["act"][i]
    b = 0
    while b < B:
        if act[b]:
            b2 = b
            while b2 < B and act[b2]:
                b2 += 1
            dev = max(dev, abs(bm[i, b:b2].sum() - p[i, b:b2].sum())); b = b2
        else:
            dev = max(dev, abs(bm[i, b] - p[i, b])); b += 1
out["W3a_segment_mass_dev"] = float(dev)
out["W3d_floored_bin_row0_active"] = bool(K["act"][0, 2]); out["W3d_same_bin_row2_active"] = bool(K["act"][2, 2])
# W9c: exponential law with slope s that stops at u inside the last bin; support [0, u]
s, u = -0.8, 3.37
e2 = np.array([0.0, 0.5, 1.1, 1.6, 2.4, 3.0, 4.0])
F = lambda x: (np.exp(s * np.minimum(x, u)) - 1) / (np.exp(s * u) - 1)
p2 = np.diff(F(e2))[None, :]
xs = np.linspace(0, 4, 8001)
got = rread.rpoly(np.repeat(p2, xs.size, 0), e2, xs, np.ones(6, bool), lo=np.zeros(xs.size), hi=np.full(xs.size, u))
true = np.where(xs <= u, s * np.exp(s * xs) / (np.exp(s * u) - 1), 0.0)
on = xs <= u
out["W9c_maxrel_on_support"] = float(np.max(np.abs(got[on] / true[on] - 1)))
out["W9c_max_beyond"] = float(np.max(got[~on]))
got_full = rread.rpoly(np.repeat(p2, xs.size, 0), e2, xs, np.ones(6, bool))
out["W9c_mutation_full_width_maxrel"] = float(np.max(np.abs(got_full[on] / true[on] - 1)))
print(json.dumps(out))
