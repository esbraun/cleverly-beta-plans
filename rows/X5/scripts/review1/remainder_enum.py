# Independent enumeration of P D(eta1) - theta for [1] (5)-(7); W 3 levels, M = (M1 bin, M2 3-level) = 6 levels.
import itertools, numpy as np
rng = np.random.default_rng(20261129)
NW, NM = 3, 6; ap, as_ = 1, 0
def simplex(shape): x = rng.gamma(1.0, size=shape + (shape[-1] if False else 0,)) if False else None
pw = rng.dirichlet(np.ones(NW))
g = rng.uniform(.2, .8, NW); G = lambda a, w, gg: gg[w] if a == 1 else 1 - gg[w]
q = rng.uniform(.15, .85, (2, NW))                    # q(z=1|a,w)
pm = rng.dirichlet(np.ones(NM), size=(2, 2, NW))       # p(m|a,z,w) index [a,z,w,m]
b = rng.uniform(.05, .95, (2, 2, NM, NW))              # b(a,z,m,w)
Q = lambda z, a, w, qq: qq[a, w] if z == 1 else 1 - qq[a, w]
def derived(gg, qq, pmm):
    pma = np.array([[sum(Q(z, a, w, qq) * pmm[a, z, w] for z in (0, 1)) for w in range(NW)] for a in (0, 1)])  # p(m|a,w)
    h = np.array([[[G(a, w, gg) * pma[a, w, m] / sum(G(aa, w, gg) * pma[aa, w, m] for aa in (0, 1)) for m in range(NM)] for w in range(NW)] for a in (0, 1)])  # h[a,w,m]
    r = np.array([[[[Q(z, a, w, qq) * pmm[a, z, w, m] / pma[a, w, m] for m in range(NM)] for w in range(NW)] for a in (0, 1)] for z in (0, 1)])  # r[z,a,w,m]
    return pma, h, r
pma, h, r = derived(g, q, pm)
u = np.array([[sum(b[ap, z, m, w] * pma[as_, w, m] for m in range(NM)) for w in range(NW)] for z in (0, 1)])  # u[z,w]
v = np.array([[sum(b[ap, z, m, w] * Q(z, ap, w, q) * pma[a, w, m] for z in (0, 1) for m in range(NM)) for w in range(NW)] for a in (0, 1)])
theta = sum(pw[w] * v[as_, w] for w in range(NW))
def PD(e):
    gg, qq, hh, rr, bb, uu, vv = e
    tot = 0.0
    for w, a, z, m in itertools.product(range(NW), (0, 1), (0, 1), range(NM)):
        p = pw[w] * G(a, w, g) * Q(z, a, w, q) * pm[a, z, w, m]
        c = G(ap, w, gg) * Q(z, ap, w, qq) * hh[as_, w, m] / (G(as_, w, gg) * rr[z, ap, w, m] * hh[ap, w, m])
        t5 = (a == ap) / G(ap, w, gg) * c * (b[a, z, m, w] - bb[ap, z, m, w])   # E[Y|.] = true b
        t6 = (a == ap) / G(ap, w, gg) * (uu[z, w] - sum(uu[zz, w] * Q(zz, ap, w, qq) for zz in (0, 1)))
        t7 = (a == as_) / G(as_, w, gg) * (sum(bb[ap, zz, m, w] * Q(zz, ap, w, qq) for zz in (0, 1)) - vv[as_, w])
        tot += p * (t5 + t6 + t7 + vv[as_, w])
    return tot - theta
def remainders(e):
    gg, qq, hh, rr, bb, uu, vv = e
    typ = cor = 0.0
    for w in range(NW):
        gs, gp, g1s, g1p = G(as_, w, g), G(ap, w, g), G(as_, w, gg), G(ap, w, gg)
        T1 = (vv[as_, w] - v[as_, w]) * (1 - gs / g1s)
        T2 = sum(gp / g1s * (Q(z, ap, w, qq) * hh[as_, w, m] / (rr[z, ap, w, m] * hh[ap, w, m]) - Q(z, ap, w, q) * h[as_, w, m] / (r[z, ap, w, m] * h[ap, w, m]))
                 * (b[ap, z, m, w] - bb[ap, z, m, w]) * pm[ap, z, w, m] * Q(z, ap, w, q) for z in (0, 1) for m in range(NM))
        I3 = sum((u[z, w] - uu[z, w]) * (Q(z, ap, w, qq) - Q(z, ap, w, q)) for z in (0, 1))
        T4 = sum(gp / g1s * Q(z, ap, w, q) * h[as_, w, m] / (r[z, ap, w, m] * h[ap, w, m]) * (bb[ap, z, m, w] - b[ap, z, m, w])
                 * (Q(z, ap, w, qq) - Q(z, ap, w, q)) * pm[ap, z, w, m] for z in (0, 1) for m in range(NM))
        X = (gs / g1s - gp / g1p) * sum(uu[z, w] * (Q(z, ap, w, qq) - Q(z, ap, w, q)) for z in (0, 1))
        typ += pw[w] * (T1 + T2 + gp / g1s * I3 + T4)
        cor += pw[w] * (T1 + T2 + gs / g1s * I3 + T4 + X)
    return typ, cor
pert = lambda x, s=.15: np.clip(x + rng.uniform(-s, s, x.shape), .03, .97)
g1, q1, b1 = pert(g), pert(q), pert(b)
pm1 = np.clip(pm + rng.uniform(-.08, .08, pm.shape), .01, None); pm1 /= pm1.sum(-1, keepdims=True)
_, h1, r1 = derived(pert(g), pert(q), pm1)            # h1, r1 wrong (from a wrong joint)
u1, v1 = pert(u), pert(v)
truth = (g, q, h, r, b, u, v); wrong = dict(g=g1, q=q1, h=h1, r=r1, b=b1, u=u1, v=v1)
print("P D - theta at truth:            %.3e" % PD(truth))
e1 = (g1, q1, h1, r1, b1, u1, v1); R = PD(e1); t, c = remainders(e1)
print("all perturbed: enumeration %.10f  typeset Thm4 %.10f  corrected %.10f  |enum-corr| %.1e" % (R, t, c, abs(R - c)))
names = "gqhrbuv"
def eta(wr, ustyle="plan"):
    e = dict(zip(names, truth)); e.update({k: wrong[k] for k in wr if k in wrong})
    gg, qq, hh, rr, bb = e["g"], e["q"], e["h"], e["r"], e["b"]
    if "u" not in wr:   # u follows from b
        if ustyle == "plan":   # E[b1(a',z,M,W) | A=a*, W] under the true law
            e["u"] = np.array([[sum(bb[ap, z, m, w] * pma[as_, w, m] for m in range(NM)) for w in range(NW)] for z in (0, 1)])
        else:                  # Lemma 1: E[b1 c1 | Z=z, A=a', W] under the true law
            e["u"] = np.array([[sum(bb[ap, z, m, w] * G(ap, w, gg) * Q(z, ap, w, qq) * hh[as_, w, m] / (G(as_, w, gg) * rr[z, ap, w, m] * hh[ap, w, m]) * pm[ap, z, w, m] for m in range(NM)) for w in range(NW)] for z in (0, 1)])
    if "v" not in wr:   # v regression of the (targeted) Ytilde = sum_z b1 q1 on (A,W)
        e["v"] = np.array([[sum(bb[ap, z, m, w] * Q(z, ap, w, qq) * pma[a, w, m] for z in (0, 1) for m in range(NM)) for w in range(NW)] for a in (0, 1)])
    return tuple(e[k] for k in names)
print("\nrobustness, u and v following from b (plan 2.3 step 2) vs Lemma 1 u; 'p' = pseudo (u and v) wrong")
cells = [()] + [(k,) for k in "gqhrb"] + [("u", "v")] + [tuple(x) for x in itertools.combinations("gqhrb", 2)] + [(k, "u", "v") for k in "gqhrb"]
for wr in cells:
    lab = "+".join(wr).replace("u+v", "p") or "none"
    print("  wrong %-8s plan-u %+.5f   Lemma1-u %+.5f" % (lab, PD(eta(wr)), PD(eta(wr, "L1"))))
print("\nLemma 2(i) as typeset: v,b,u right; g,q,h,r wrong: %+.5f" % PD((g1, q1, h1, r1, b, u, v)))
