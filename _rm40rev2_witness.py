"""Rev-2 delta review: independent check of the plan's 4.1 witness law and the 4.2 law-L floors.

numpy only, one process, under a second. Written from the plan's text, not from _rm40rev_finite.py.
"""
import numpy as np

p = np.full(4, 0.25)
g0 = np.array([0.4, 0.4, 0.6, 0.6])
Q0 = np.array([0.3, 0.7, 0.5, 0.2])
Qbar = np.full(4, 0.5)
h = np.array([1.0, -1.0, 0.5, -0.5])


def cond(f, key, weight):
    """E[f | key] under p * weight (weight = g0 gives the A = 1 tilt)."""
    out = np.empty_like(f)
    for k in np.unique(np.round(key, 12)):
        m = np.isclose(key, k, rtol=0, atol=1e-12)
        out[m] = (p[m] * weight[m] * f[m]).sum() / (p[m] * weight[m]).sum()
    return out


def parts(Q0, gh, Qr):
    resid = Q0 - Qbar
    R2 = (p * (g0 - gh) / gh * resid).sum()  # plain TMLE remainder, arm 1
    PDA = (p * Qr / gh * (g0 - gh)).sum()  # P0 D_A at (Qr, gh)
    leftover = R2 - PDA
    Qr0 = cond(resid, g0, g0)
    F = resid - Qr0
    R3 = (p * F / g0 * (g0 - gh)).sum()
    R4 = (p * F * (g0 - gh) ** 2 / (gh * g0)).sum() + (p * (Qr0 - Qr) / gh * (g0 - gh)).sum()
    return leftover, R3, R4


print("== witness, limit reduction E[Y - Qbar | A=1, g0]")
Qr_lim = cond(Q0 - Qbar, g0, g0)
for t in (1e-3, 1e-2, 5e-2):
    gh = g0 + t * h
    assert len(np.unique(np.round(gh, 12))) == 4
    L, R3, R4 = parts(Q0, gh, Qr_lim)
    print(f"t={t:g} leftover={L:.6e} R3={R3:.6e} R3/t={R3/t:.15f} R4={R4:.3e} "
          f"rel|L-(R3+R4)|={abs(L-(R3+R4))/abs(L):.1e} leftover/t={L/t:.10f}")

print("== controls")
Q0_h1 = np.array([0.3, 0.3, 0.4, 0.4])
L, R3, R4 = parts(Q0_h1, g0 + 1e-2 * h, cond(Q0_h1 - Qbar, g0, g0))
print(f"H1 (Q0-Qbar constant on ties): leftover={L:.3e} R3={R3:.3e}")
gphi = g0 + 1e-2 * (g0 - 0.5)
L, R3, R4 = parts(Q0, gphi, cond(Q0 - Qbar, gphi, g0))
print(f"H2 (ghat = phi(g0), exact E[.|ghat]): leftover={L:.3e}")
L, _, _ = parts(Q0, gphi, Qr_lim)
print(f"H2 (ghat = phi(g0), limit reduction):  leftover={L:.3e}")
for t in (1e-3, 1e-2):
    gh = g0 + t * h
    L, R3, R4 = parts(Q0, gh, cond(Q0 - Qbar, gh, g0))
    print(f"artifact exact E[.|ghat_t] t={t:g}: leftover={L:.3e} (R3={R3:.3e}, R4={R4:.3e})")
# a 'sign' mutation of D_A (the library block the witness should route through)
gh = g0 + 1e-2 * h
R2 = (p * (g0 - gh) / gh * (Q0 - Qbar)).sum()
PDA = (p * Qr_lim / gh * (g0 - gh)).sum()
_, R3, R4 = parts(Q0, gh, Qr_lim)
print(f"mutation D_A sign flipped: leftover={R2 + PDA:.6e} vs R3+R4={R3 + R4:.6e}")
print(f"mutation D_A divides by g0 not ghat: leftover={R2 - (p*Qr_lim/g0*(g0-gh)).sum():.6e}")

print("== mirror witness (arm 1): Q0 tied, Qn splits, g wrong, limit reductions")
gm0 = np.array([0.3, 0.6, 0.5, 0.7]); Qm0 = np.array([0.4, 0.4, 0.6, 0.6]); k = np.array([1, -1, .5, -.5])
for name, gbar in (("gbar = 0.5", np.full(4, 0.5)), ("H1-mirror gbar = g0/(1+0.5 g0)", gm0 / (1 + 0.5 * gm0))):
    r = (gm0 - gbar) / gbar
    one = np.ones(4)
    Er = cond(r, Qm0, one); Eg = cond(gm0, Qm0, one)
    hm = r - gm0 * Er / Eg
    for s in (1e-3, 1e-2):
        Qn = Qm0 + s * k
        R2 = (p * (gm0 - gbar) / gbar * (Qm0 - Qn)).sum()
        PDY = (p * gm0 * (Er / Eg) * (Qm0 - Qn)).sum()
        print(f"{name}: s={s:g} leftover={R2-PDY:.6e} leftover/s={(R2-PDY)/s:.12f} "
              f"P0[h(Q0-Qn)]/s={(p*hm*(Qm0-Qn)).sum()/s:.12f}")

print("== law L (4.2): L2(h) with W2-only GLM gbar, and with gbar = E[g0]")
x, w = np.polynomial.hermite_e.hermegauss(80); w = w / w.sum()
V, U = np.meshgrid(x, x, indexing="ij"); WV = np.outer(w, w)
v = np.sqrt(5.0) * V  # v = -W1 + 2 W2 ~ N(0, 5); e = (2, 1)/sqrt5 orthogonal unit
W1 = -v / 5 + U * 2 / np.sqrt(5); W2 = 2 * v / 5 + U / np.sqrt(5)
ex = lambda z: 1 / (1 + np.exp(-z))
G0 = ex(0.6 * W1 + 0.3 * W2)
c = np.zeros(2)
for _ in range(40):
    m = ex(c[0] + c[1] * W2); X = [np.ones_like(W2), W2]
    grad = np.array([(WV * (G0 - m) * a).sum() for a in X])
    H = np.array([[(WV * m * (1 - m) * a * b).sum() for b in X] for a in X])
    c = c + np.linalg.solve(H, grad)
print("W2-only GLM limit", c)


def L2h(gbar, arm):
    ga, gb = (G0, gbar) if arm == 1 else (1 - G0, 1 - gbar)
    r = (ga - gb) / gb
    Er = (r * w[None, :]).sum(1, keepdims=True); Eg = (ga * w[None, :]).sum(1, keepdims=True)
    hm = r - ga * Er / Eg
    return np.sqrt((WV * hm ** 2).sum())


gglm = ex(c[0] + c[1] * W2)
print("L2(h) W2-only GLM: arm1 %.4f arm0 %.4f" % (L2h(gglm, 1), L2h(gglm, 0)))
gconst = np.full_like(G0, (WV * G0).sum())
print("L2(h) gbar=E[g0]: arm1 %.4f arm0 %.4f" % (L2h(gconst, 1), L2h(gconst, 0)))
