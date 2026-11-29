import numpy as np, itertools, pop, disc
P, b = disc.tables(20261129)
L = disc.law_from(P, b)
blocks = [(1, 1), (1, 0), (0, 0)]
th = [disc.theta_static(P, b, *k) for k in blocks]
nu = L.truth
print("static truth fit vs enumeration:", np.max(np.abs(pop.static_fit(L, nu, blocks) - th)))
deltas = [0.5, 2.0]
est = pop.ipsi_fit(L, nu, deltas)
ten = {"theta10": disc.theta_ipsi(P, b, 1.0, 1)}
for d in deltas:
    ten[f"theta1d[{d}]"] = disc.theta_ipsi(P, b, d, 1); ten[f"theta2d[{d}]"] = disc.theta_ipsi(P, b, d, 2)
print("ipsi truth fit vs enumeration:", max(abs(est[k] - ten[k]) for k in ten), "iters", est["_iter"])
# Gateaux
rng = np.random.default_rng(5)
s = rng.normal(size=P.shape); s -= np.sum(P * s); e = rng.normal(size=b.shape) * .1
D_s = pop.static_eif(L, nu, blocks, th)
D_i = pop.ipsi_eif(L, nu, deltas, ten)
w, A, Z, M = L.widx, L.A, L.Z, L.M
sc, ec = s[w, A, Z, M], e[w, A, Z, M]
t = 1e-6
Pp, Pm, bp, bm = P * (1 + t * s), P * (1 - t * s), b + t * e, b - t * e
worst = 0
for k, blk in enumerate(blocks):
    fd = (disc.theta_static(Pp, bp, *blk) - disc.theta_static(Pm, bm, *blk)) / (2 * t)
    an = np.sum(L.p * (D_s[k][0] * sc + D_s[k][1] * ec))
    worst = max(worst, abs(fd - an)); print("static", blk, f"{fd:+.8f} {an:+.8f}")
for key in ten:
    d = 1.0 if key == "theta10" else float(key.split("[")[1][:-1]); which = 2 if key.startswith("theta2") else 1
    fd = (disc.theta_ipsi(Pp, bp, d, which) - disc.theta_ipsi(Pm, bm, d, which)) / (2 * t)
    an = np.sum(L.p * (D_i[key][0] * sc + D_i[key][1] * ec))
    worst = max(worst, abs(fd - an)); print("ipsi", key, f"{fd:+.8f} {an:+.8f}")
print("max |Gateaux - EIF|:", worst)
print("mean of EIF at truth:", max(abs(np.sum(L.p * v[0])) for v in list(D_i.values()) + D_s))
