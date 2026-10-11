"""X19 planning probe: candidate S1 law, exact truth, EIF SD, mechanism-term share, cell sparsity.

Not committed. Run with any numpy python.
Law (T = 3, H_1 = W):
  W ~ Bern(0.5)
  A1 | W            ~ Bern(pi1), logit pi1 = -0.4 - 0.6 W
  L2 | W, A1        ~ Bern(expit(-0.5 + 1.2 A1 + 0.3 W))
  A2 | W, A1, L2    ~ Bern(expit(-0.5 + 1.0 L2 + 0.8 A1 - 0.6 W))
  L3 | W,A1,L2,A2   ~ Bern(expit(-0.5 + 1.2 A2 + 0.5 L2 + 0.3 W))
  A3 | ..., L3      ~ Bern(expit(-0.5 + 1.0 L3 + 0.8 A2 - 0.6 W))
  Y = 1 + A1 + 1.5 A2 + 2 A3 + L3 + 0.5 W + A3*L3 + N(0, sd^2)
"""

import itertools

import numpy as np


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


SD = 1.0


def pi1(w):
    return expit(-0.4 - 0.6 * w)


def pl2(w, a1):
    return expit(-0.5 + 1.2 * a1 + 0.3 * w)


def pi2(w, a1, l2):
    return expit(-0.5 + 1.0 * l2 + 0.8 * a1 - 0.6 * w)


def pl3(w, a1, l2, a2):
    return expit(-0.5 + 1.2 * a2 + 0.5 * l2 + 0.3 * w)


def pi3(w, a1, l2, a2, l3):
    return expit(-0.5 + 1.0 * l3 + 0.8 * a2 - 0.6 * w)


def mu(w, a1, l2, a2, l3, a3):
    return 1 + a1 + 1.5 * a2 + 2 * a3 + l3 + 0.5 * w + a3 * l3


def bern(p, x):
    return p if x == 1 else 1 - p


def tilt(p, d):
    return d * p / (d * p + 1 - p)


def analyse(d):
    cells = list(itertools.product([0, 1], repeat=6))  # w a1 l2 a2 l3 a3
    prob = {}
    for w, a1, l2, a2, l3, a3 in cells:
        prob[(w, a1, l2, a2, l3, a3)] = (
            0.5
            * bern(pi1(w), a1)
            * bern(pl2(w, a1), l2)
            * bern(pi2(w, a1, l2), a2)
            * bern(pl3(w, a1, l2, a2), l3)
            * bern(pi3(w, a1, l2, a2, l3), a3)
        )

    # m3(h3, a3) = mu ; m2(h2,a2) = sum_l3 P(l3|..) * sum_a3 q3(a3) m3 ; etc
    def m3(w, a1, l2, a2, l3, a3):
        return mu(w, a1, l2, a2, l3, a3)

    def mbar3(w, a1, l2, a2, l3):
        p = pi3(w, a1, l2, a2, l3)
        q = tilt(p, d)
        return q * m3(w, a1, l2, a2, l3, 1) + (1 - q) * m3(w, a1, l2, a2, l3, 0)

    def m2(w, a1, l2, a2):
        p = pl3(w, a1, l2, a2)
        return p * mbar3(w, a1, l2, a2, 1) + (1 - p) * mbar3(w, a1, l2, a2, 0)

    def mbar2(w, a1, l2):
        q = tilt(pi2(w, a1, l2), d)
        return q * m2(w, a1, l2, 1) + (1 - q) * m2(w, a1, l2, 0)

    def m1(w, a1):
        p = pl2(w, a1)
        return p * mbar2(w, a1, 1) + (1 - p) * mbar2(w, a1, 0)

    def mbar1(w):
        q = tilt(pi1(w), d)
        return q * m1(w, 1) + (1 - q) * m1(w, 0)

    psi = 0.5 * mbar1(0) + 0.5 * mbar1(1)

    def ratio(p, a):
        return (d * a + 1 - a) / (d * p + 1 - p)

    def mech(p, a, mone, mzero):
        return d * (mone - mzero) * (a - p) / (d * p + 1 - p) ** 2

    phis, mechs, ps, w3s = [], [], [], []
    for c in cells:
        w, a1, l2, a2, l3, a3 = c
        p1, p2, p3 = pi1(w), pi2(w, a1, l2), pi3(w, a1, l2, a2, l3)
        r1, r2, r3 = ratio(p1, a1), ratio(p2, a2), ratio(p3, a3)
        W1, W2, W3 = r1, r1 * r2, r1 * r2 * r3
        # Lemma-2 part (known q fixed at q(pi)), mean of Y given cell = mu
        lemma2 = (
            mbar1(w)
            - psi
            + W1 * (m2(w, a1, l2, a2) * 0 + 0)  # placeholder removed below
        )
        lemma2 = (
            (mbar1(w) - psi)
            + W1 * (mbar2(w, a1, l2) - m1(w, a1))
            + W2 * (mbar3(w, a1, l2, a2, l3) - m2(w, a1, l2, a2))
            + W3 * (mu(*c) - m3(*c))
        )
        mterm = (
            mech(p1, a1, m1(w, 1), m1(w, 0))
            + W1 * mech(p2, a2, m2(w, a1, l2, 1), m2(w, a1, l2, 0))
            + W2 * mech(p3, a3, m3(w, a1, l2, a2, l3, 1), m3(w, a1, l2, a2, l3, 0))
        )
        phis.append(lemma2 + mterm)
        mechs.append(mterm)
        ps.append(prob[c])
        w3s.append(W3)
    ps, phis, mechs, w3s = map(np.array, (ps, phis, mechs, w3s))
    mean_phi = float(ps @ phis)
    var_phi = float(ps @ phis**2) + SD**2 * float(ps @ w3s**2)
    var_without = float(ps @ (phis - mechs) ** 2) + SD**2 * float(ps @ w3s**2)
    return psi, mean_phi, var_phi, var_without, float(ps @ mechs**2), prob, phis, mechs, ps, w3s


for d in (0.5, 1.0, 2.0, 0.25, 4.0):
    psi, mphi, v, vw, vm, *_ = analyse(d)
    print(f"delta={d}: psi={psi:.6f}  mean(phi)={mphi:.2e}  sd(EIF)={np.sqrt(v):.4f}  "
          f"sd without mech term={np.sqrt(vw):.4f}  sd(mech term)={np.sqrt(vm):.4f}")

# contrasts and their EIF sd
base = analyse(1.0)
for d in (0.5, 2.0):
    a = analyse(d)
    diff = a[6] - base[6]
    # noise part: (W3_d - W3_1) * eps
    vn = SD**2 * float(a[8] @ (a[9] - base[9]) ** 2)
    v = float(a[8] @ diff**2) + vn
    print(f"contrast {d} vs 1: {a[0]-base[0]:.4f}, sd {np.sqrt(v):.4f}, "
          f"z at n=2000 {(a[0]-base[0])/np.sqrt(v/2000):.2f}")

prob = base[5]
cells = sorted(prob.items(), key=lambda kv: kv[1])
print("min node-3 cell mass", cells[0])
for ntrain in (1000, 1600, 4000):
    expected_empty_mass = sum(p * (1 - p) ** ntrain for _, p in prob.items())
    p_any_empty = 1 - np.prod([1 - (1 - p) ** ntrain for p in prob.values()])
    print(f"ntrain={ntrain}: expected mass in empty node-3 cells {expected_empty_mass:.2e}, P(any empty) {p_any_empty:.3f}")
