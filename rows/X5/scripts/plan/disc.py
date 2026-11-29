"""A finite law over (W, A, Z, M, Y): W 3 levels, M 6 levels (M1 binary x M2 three levels), Z, A, Y binary.
Builds a pop.Law, the functionals by enumeration, and a Gateaux check of the EIFs coded in pop.py."""
import itertools
import numpy as np
import pop

NW, NM = 3, 6


def tables(seed):
    rng = np.random.default_rng(seed)
    pw = rng.dirichlet(np.ones(NW))
    g = rng.uniform(.2, .8, NW)
    q = rng.uniform(.15, .85, (NW, 2))           # P(Z=1|a,w)  [w,a]
    pm = rng.dirichlet(np.ones(NM), size=(NW, 2, 2))  # p(m|a,z,w) [w,a,z,m]
    b = rng.uniform(.05, .95, (NW, 2, 2, NM))     # E(Y|a,z,m,w) [w,a,z,m]
    P = np.einsum("w,wa,waz,wazm->wazm", pw, np.stack([1 - g, g], 1), np.stack([1 - q, q], 2), pm)
    return P, b


def law_from(P, b):
    cells = list(itertools.product(range(NW), (0, 1), (0, 1), range(NM)))
    w, A, Z, M = (np.array(x) for x in zip(*cells))
    L = pop.Law()
    L.nw, L.hasZ = NW, True
    L.widx, L.A, L.Z = w, A, Z
    L.p = P[w, A, Z, M]
    L.by = b[w, A, Z, M]
    L.vy = L.by * (1 - L.by)
    pw = P.sum((1, 2, 3)); L.pw = pw
    pwa = P.sum((2, 3)); G = pwa[:, 1] / pw
    Q = P.sum(3)[:, :, 1] / pwa
    pwam = P.sum(2)                    # p(w,a,m)
    h1 = pwam[:, 1, :] / pwam.sum(1)   # h(1|m,w) [w,m]
    r1 = P[:, :, 1, :] / pwam          # r(1|a,m,w) [w,a,m]
    L.Gtrue = G
    L.truth = dict(G=G, Q=Q,
                   B=np.stack([np.stack([b[w, a, z, M] for z in (0, 1)], 1) for a in (0, 1)], 1),
                   H=np.stack([1 - h1[w, M], h1[w, M]], 1),
                   R=np.stack([np.stack([1 - r1[w, a, M], r1[w, a, M]], 1) for a in (0, 1)], 1))
    L.M = M
    # pseudo-regression design for 'pseudo wrong': main effects of A and a W-level code
    one = np.ones(len(L.p)); wc = w / (NW - 1)
    L.Xwa = lambda AA: np.c_[one, AA, wc]
    L.Xc = lambda: np.c_[one, wc]
    L.Xw_a = lambda a: np.c_[np.ones(NW), a * np.ones(NW), np.arange(NW) / (NW - 1)]
    L.Xw = lambda: np.c_[np.ones(NW), np.arange(NW) / (NW - 1)]
    return L


def theta_static(P, b, ap, as_):
    pw = P.sum((1, 2, 3)); pwa = P.sum((2, 3)); q = P.sum(3) / pwa[:, :, None]  # q[w,a,z]
    pma = P.sum(2) / pwa[:, :, None]                                           # p(m|a,w)
    return np.sum(pw * np.einsum("wzm,wz,wm->w", b[:, ap], q[:, ap], pma[:, as_]))


def theta_ipsi(P, b, d, which):
    pw = P.sum((1, 2, 3)); pwa = P.sum((2, 3)); g = pwa / pw[:, None]
    q = P.sum(3) / pwa[:, :, None]
    pma = P.sum(2) / pwa[:, :, None]
    pmw = P.sum((1, 2)) / pw[:, None]
    gd1 = d * g[:, 1] / (d * g[:, 1] + 1 - g[:, 1]); gd = np.stack([1 - gd1, gd1], 1)
    tot = 0
    for a in (0, 1):
        pm = pma[:, a] if which == 1 else pmw
        tot = tot + gd[:, a] * np.einsum("wzm,wz,wm->w", b[:, a], q[:, a], pm)
    return np.sum(pw * tot)


def perturbed(L, seed, s=.15):
    """Arbitrary wrong nuisance tables of the right shapes, functions of (w,a,z,m) only."""
    rng = np.random.default_rng(seed)
    t = L.truth; w, M = L.widx, L.M
    clip = lambda x: np.clip(x, .03, .97)
    G = clip(t["G"] + rng.uniform(-s, s, NW))
    Q = clip(t["Q"] + rng.uniform(-s, s, (NW, 2)))
    db = rng.uniform(-s, s, (NW, 2, 2, NM))
    B = np.stack([np.stack([clip(t["B"][:, a, z] + db[w, a, z, M]) for z in (0, 1)], 1) for a in (0, 1)], 1)
    dh = rng.uniform(-s, s, (NW, NM))
    h1 = clip(t["H"][:, 1] + dh[w, M]); H = np.stack([1 - h1, h1], 1)
    dr = rng.uniform(-s, s, (NW, 2, NM))
    R = np.stack([np.stack([1 - clip(t["R"][:, a, 1] + dr[w, a, M]), clip(t["R"][:, a, 1] + dr[w, a, M])], 1)
                  for a in (0, 1)], 1)
    return dict(G=G, Q=Q, B=B, H=H, R=R)
