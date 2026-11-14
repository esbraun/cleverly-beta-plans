"""W3a on the rev 3 reading: smooth random log levels (random walk, steps of at most 1 per bin) on random
widths, with an empty bin, a floored bin and a one-bin segment.  Segment masses, the agreement of the two end bins' mass ratios (each end bin keeps p_b times
the segment's rescale factor), and a
16-node Gauss-Legendre rule per piece (breaks at edges and centres) against the closed-form bin masses."""
import json, numpy as np, rread
rng = np.random.default_rng(5)
e = np.sort(np.concatenate([[0, 10], rng.uniform(0, 10, 14)])); B = e.size - 1
w = np.diff(e)
occ = np.ones(B, bool); occ[[4, 9]] = False
lev = np.cumsum(rng.uniform(-1, 1, size=(6, B)), axis=1)
p = np.exp(lev) * w; p[0, 2] = 1e-12; p[1, 12] = 0.0
p = p / p.sum(1, keepdims=True)
K = rread.knots(p, e, occ); bm = rread.bin_masses(K)
x16, w16 = np.polynomial.legendre.leggauss(16)
gl = 0.0
for i in range(p.shape[0]):
    for b in range(B):
        q = 0.0
        for a0, a1 in ((e[b], K["m"][i, b]), (K["m"][i, b], e[b + 1])):
            xs = 0.5 * (a1 - a0) * x16 + 0.5 * (a0 + a1)
            Kx = {k: (np.repeat(v[[i]], xs.size, 0) if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in K.items()}
            q += 0.5 * (a1 - a0) * np.sum(w16 * rread.evaluate(Kx, e, xs))
        if bm[i, b] > 1e-10:
            gl = max(gl, abs(q / bm[i, b] - 1))
act = K["act"]; seg = 0.0; endm = 0.0
for i in range(p.shape[0]):
    b = 0
    while b < B:
        if act[i, b]:
            b2 = b
            while b2 < B and act[i, b2]:
                b2 += 1
            seg = max(seg, abs(bm[i, b:b2].sum() - p[i, b:b2].sum()))
            if b2 - b >= 2:
                # the two end bins keep p_b times the same segment rescale factor
                r0, r1 = bm[i, b] / p[i, b], bm[i, b2 - 1] / p[i, b2 - 1]
                endm = max(endm, abs(r0 / r1 - 1))
            b = b2
        else:
            b += 1
# raw Dirichlet probabilities on widths that differ 50-fold: how many passes the fixed point needs
ed = np.concatenate([[0.0], np.cumsum(rng.choice([0.02, 1.0], size=16))])
pd = rng.dirichlet(np.ones(16), size=6)
Kd = rread.knots(pd, ed, np.ones(16, bool), iters=5000)
Kc = rread.knots(pd, ed, np.ones(16, bool))
dir_seg = max(abs(rread.bin_masses(Kc)[i].sum() - 1) for i in range(6))
# at the cap: the evaluated reading, integrated by 16-node Gauss-Legendre per half-bin, against the
# closed-form bin masses of the same capped knots (density_at against mass_between at the cap).
# These levels are steep (|s w| large on the wide bins), so a 200-node rule is used; 16 nodes err by 3e-3.
x16, w16 = np.polynomial.legendre.leggauss(200)
bmc = rread.bin_masses(Kc); glc = 0.0
for i in range(6):
    for b in range(16):
        q = 0.0
        for a0, a1 in ((ed[b], Kc["m"][i, b]), (Kc["m"][i, b], ed[b + 1])):
            xs = 0.5 * (a1 - a0) * x16 + 0.5 * (a0 + a1)
            Kx = {k: (np.repeat(v[[i]], xs.size, 0) if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in Kc.items()}
            q += 0.5 * (a1 - a0) * np.sum(w16 * rread.evaluate(Kx, ed, xs))
        glc = max(glc, abs(q / bmc[i, b] - 1))
print(json.dumps({"dirichlet_passes": int(Kd["passes"]), "dirichlet_capped_mass_dev": dir_seg, "dirichlet_capped_passes": int(Kc["passes"]), "dirichlet_capped_gl200_rel": glc,
                  "passes": int(K["passes"]), "segment_mass_dev": seg, "end_bin_ratio_agreement": endm, "gl16_rel": gl}))
