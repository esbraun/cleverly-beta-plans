"""Rev 5: exact design quantities of the PR 3 held-out laws (plan rev 5, section 9.5).

NO SAMPLING AND NO FIT.  Every number is a finite sum over a discrete support or a Gauss-Legendre /
Gauss-Hermite quadrature over a continuous covariate, with closed-form conditional moments.

For each estimand: the truth; the population moment df nu_pop = 2 m / (kappa - 1) over the m
carrying rows (plan 2.5); the population acceleration a_pop = E[u^3] / (6 E[u^2]^{3/2} sqrt(m))
(DiCiccio-Efron (6.6) with the population curve: one sixth of the curve's skewness over sqrt(m))
[derivation]; the efficiency SE; for a bounded target the distance to the nearer bound in
efficiency SEs; for a difference the share of its variance carried by each arm's residual term;
the exact constant-cell probability of every arm read and the withheld share (finding B1 rule).

The curve of a stratum point-treatment parameter over the stratum's rows is
    ey1: A/g (Y - Q1) + Q1 - psi;  ey0: (1-A)/(1-g) (Y - Q0) + Q0 - psi;  ate: the difference,
as in tests.studies.small_sample_laws.kappa_pt, here with the third moment added:
    E[u^3 | W] = c^3 + sum_arm P(arm | W) (3 c b^2 m2 + b^3 m3).
Usage: python rev5_design.py      (needs scipy and numpy only)
"""
import numpy as np
from scipy.special import expit, gammaln
from scipy import stats

Z = stats.norm.ppf(0.975)


def moments_pt(pw, g, q1, q0, mom1, mom0, estimand):
    pw = np.asarray(pw, float); pw = pw / pw.sum()
    zero = (0.0, 0.0, 0.0)
    if estimand == "ey1":
        psi = np.sum(pw * q1); c = q1 - psi; terms = [("1", g, 1 / g, mom1), ("0", 1 - g, 0.0, zero)]
    elif estimand == "ey0":
        psi = np.sum(pw * q0); c = q0 - psi; terms = [("1", g, 0.0, zero), ("0", 1 - g, 1 / (1 - g), mom0)]
    else:
        psi = np.sum(pw * (q1 - q0)); c = q1 - q0 - psi
        terms = [("1", g, 1 / g, mom1), ("0", 1 - g, -1 / (1 - g), mom0)]
    e2 = np.sum(pw * c * c); e3 = np.sum(pw * c**3); e4 = np.sum(pw * c**4)
    share = {"c": float(np.sum(pw * c * c))}
    for name, pa, b, (m2, m3, m4) in terms:
        v = np.sum(pw * pa * b * b * m2)
        share[name] = float(v)
        e2 = e2 + v
        e3 = e3 + np.sum(pw * pa * (3 * c * b * b * m2 + b**3 * m3))
        e4 = e4 + np.sum(pw * pa * (6 * c * c * b * b * m2 + 4 * c * b**3 * m3 + b**4 * m4))
    tot = sum(share.values())
    return dict(psi=float(psi), e2=float(e2), e3=float(e3), kappa=float(e4 / e2**2),
                share={k: v / tot for k, v in share.items()})


def binary_moments(q):
    return q * (1 - q), q * (1 - q) * (1 - 2 * q), q * (1 - q) * (1 - 3 * q + 3 * q * q)


def gamma_moments(k, s):
    """Central moments 2-4 of s (G - k), G ~ Gamma(shape k, scale 1)."""
    return k * s**2, 2 * k * s**3, (3 * k * k + 6 * k) * s**4


def laplace_moments(b):
    return 2 * b**2, 0.0 * b, 24 * b**4


def beta_moments(mu, phi):
    a, b = mu * phi, (1 - mu) * phi
    raw = [np.exp(gammaln(a + j) - gammaln(a) + gammaln(a + b) - gammaln(a + b + j)) for j in (1, 2, 3, 4)]
    r1, r2, r3, r4 = raw
    m2 = r2 - r1**2; m3 = r3 - 3 * r1 * r2 + 2 * r1**3; m4 = r4 - 4 * r1 * r3 + 6 * r1**2 * r2 - 3 * r1**4
    return m2, m3, m4


def const_prob(n, q_a, q_a1):
    q_a0 = q_a - q_a1
    return float((1 - q_a0) ** n + (1 - q_a1) ** n - 2 * (1 - q_a) ** n)


def either(p, q):
    return p + q - p * q


def report(law, n, p_stratum, rows, bounded=False, const=None):
    m = n * p_stratum
    print(f"\n== {law}: n = {n}, carrying rows m = {m:.1f}")
    for nm, r in rows.items():
        se = np.sqrt(r["e2"] / m)
        nu = 2 * m / (r["kappa"] - 1) if r["kappa"] > 1 else np.inf
        a = r["e3"] / (6 * r["e2"] ** 1.5 * np.sqrt(m))
        gam = r["e3"] / r["e2"] ** 1.5
        line = (f"  {nm:12s} truth {r['psi']:.6f}  nu_pop {nu:8.1f}  kappa {r['kappa']:6.2f}  "
                f"curve skew {gam:+.3f}  a_pop {a:+.4f}  eff SE {se:.5f}")
        if bounded:
            lo, hi = (-1.0, 1.0) if nm.startswith("ate") else (0.0, 1.0)
            line += f"  dist {min(r['psi'] - lo, hi - r['psi']) / se:6.2f} SE"
        sh = r["share"]
        line += "  shares " + " ".join(f"{k}:{v:.3f}" for k, v in sh.items())
        if const and nm in const:
            line += f"  withheld {const[nm]:.2e}"
        print(line)


GL_X, GL_W = np.polynomial.legendre.leggauss(80)       # W ~ Uniform(-1, 1)
GL_W = GL_W / GL_W.sum()
GH_X, GH_W = np.polynomial.hermite_e.hermegauss(80)    # W ~ N(0, 1)
GH_W = GH_W / GH_W.sum()

# ------------------------------------------------------------------------------- D1
# Stratified, a sparse treated arm near 0 inside a small stratum.
D1_PV = np.array([0.50, 0.30, 0.20])
D1_PW = np.array([[0.5, 0.3, 0.2], [0.3, 0.4, 0.3], [0.2, 0.3, 0.5]])   # P(W | V), W in {0, 1, 2}
D1_N = 3000


def d1_cells(v):
    w = np.arange(3.0)
    g = expit(-1.4 + 0.3 * w - 0.6 * v)
    q1 = expit(-0.9 - 1.3 + 0.35 * w - 0.2 * v)
    q0 = expit(-0.9 + 0.35 * w - 0.2 * v)
    return D1_PW[v], g, q1, q0


def d1():
    out, const = {}, {}
    for v, tag in ((2, "[V=2]"), (0, "[V=0]")):
        pw, g, q1, q0 = d1_cells(v)
        c1 = const_prob(D1_N, D1_PV[v] * np.sum(pw * g), D1_PV[v] * np.sum(pw * g * q1))
        c0 = const_prob(D1_N, D1_PV[v] * np.sum(pw * (1 - g)), D1_PV[v] * np.sum(pw * (1 - g) * q0))
        for e in ("ey1", "ey0", "ate"):
            nm = {"ey1": "ey[1]", "ey0": "ey[0]", "ate": "ate"}[e] + tag
            out[nm] = moments_pt(pw, g, q1, q0, binary_moments(q1), binary_moments(q0), e)
            const[nm] = {"ey1": c1, "ey0": c0, "ate": either(c1, c0)}[e]
        report(f"D1 stratum V={v}", D1_N, D1_PV[v], {k: out[k] for k in out if k.endswith(tag)}, True, const)
        print(f"    P(V={v}) n = {D1_PV[v] * D1_N:.0f} rows; treated rows {D1_PV[v] * D1_N * np.sum(pw * g):.1f}; "
              f"treated events {D1_PV[v] * D1_N * np.sum(pw * g * q1):.2f}; constant cell arm1 {c1:.2e} arm0 {c0:.2e}")
    return out


# ------------------------------------------------------------------------------- D2
# Unstratified, a sparse control arm near 1, continuous W.
D2_N = 2000


def d2_cells():
    w = GH_X
    g = expit(2.9 + 0.35 * w)
    q1 = expit(0.6 + 0.5 * w)
    q0 = expit(2.6 + 0.5 * w)
    return GH_W, g, q1, q0


def d2():
    pw, g, q1, q0 = d2_cells()
    c1 = const_prob(D2_N, np.sum(pw * g), np.sum(pw * g * q1))
    c0 = const_prob(D2_N, np.sum(pw * (1 - g)), np.sum(pw * (1 - g) * q0))
    out = {nm: moments_pt(pw, g, q1, q0, binary_moments(q1), binary_moments(q0), e)
           for nm, e in (("ey[1]", "ey1"), ("ey[0]", "ey0"), ("ate", "ate"))}
    const = {"ey[1]": c1, "ey[0]": c0, "ate": either(c1, c0)}
    report("D2", D2_N, 1.0, out, True, const)
    bnd = 5 / (np.sqrt(D2_N) * np.log(D2_N))
    print(f"    control rows {D2_N * np.sum(pw * (1 - g)):.1f}; control non-events {D2_N * np.sum(pw * (1 - g) * (1 - q0)):.2f}; "
          f"constant cell arm1 {c1:.2e} arm0 {c0:.2e}; P(1 - g < default bound {bnd:.4f}) = "
          f"{stats.norm.sf((np.log((1 - bnd) / bnd) - 2.9) / 0.35):.2e}")
    return out


# ------------------------------------------------------------------------------- C1
# Stratified, right-skewed gamma(2) errors, heteroscedastic by arm, W ~ Uniform(-1, 1).
C1_PV = np.array([0.55, 0.33, 0.12]); C1_N = 2500; C1_S = {1: 1.6, 0: 1.0}


def c1():
    w, pw, v = GL_X, GL_W, 2
    g = expit(-0.3 + 0.8 * w - 0.3 * v)
    q0 = 0.5 + 0.6 * w + 0.4 * v; q1 = q0 + 0.8
    m1 = tuple(np.full(w.shape, x) for x in gamma_moments(2.0, C1_S[1]))
    m0 = tuple(np.full(w.shape, x) for x in gamma_moments(2.0, C1_S[0]))
    out = {nm: moments_pt(pw, g, q1, q0, m1, m0, e)
           for nm, e in (("ey[1][V=2]", "ey1"), ("ey[0][V=2]", "ey0"), ("ate[V=2]", "ate"))}
    report("C1", C1_N, C1_PV[2], out)
    print(f"    stratum rows {C1_N * C1_PV[2]:.0f}; treated rows {C1_N * C1_PV[2] * np.sum(pw * g):.1f}; error skewness {2 / np.sqrt(2):.3f}")
    return out


# ------------------------------------------------------------------------------- C2
# Stratified, left-skewed bounded continuous outcome (Beta), W in {0, 1, 2, 3}, linear mean.
C2_PV = np.array([0.50, 0.35, 0.15]); C2_N = 2000; C2_PHI = 5.0
C2_PW = np.array([[0.4, 0.3, 0.2, 0.1], [0.25, 0.25, 0.25, 0.25], [0.1, 0.2, 0.3, 0.4]])


def c2_mu(a, w, v):
    return 0.66 + 0.07 * a + 0.045 * w + 0.03 * v


def c2():
    w, v = np.arange(4.0), 2
    pw = C2_PW[v]
    g = expit(-0.4 + 0.5 * w - 0.6 * v)
    q1, q0 = c2_mu(1, w, v), c2_mu(0, w, v)
    out = {nm: moments_pt(pw, g, q1, q0, beta_moments(q1, C2_PHI), beta_moments(q0, C2_PHI), e)
           for nm, e in (("ey[1][V=2]", "ey1"), ("ey[0][V=2]", "ey0"), ("ate[V=2]", "ate"))}
    report("C2", C2_N, C2_PV[2], out)
    sk = [m3 / m2**1.5 for m2, m3, _ in [beta_moments(q, C2_PHI) for q in (q1, q0)]]
    print(f"    stratum rows {C2_N * C2_PV[2]:.0f}; treated rows {C2_N * C2_PV[2] * np.sum(pw * g):.1f}; "
          f"error skewness treated {np.round(sk[0], 2)} control {np.round(sk[1], 2)}; mu range "
          f"[{c2_mu(0, 0, 0):.3f}, {c2_mu(1, 3, 2):.3f}]")
    return out


# ------------------------------------------------------------------------------- C3
# Stratified, symmetric Laplace errors (the no-harm control), W ~ Uniform(-1, 1).
C3_PV = np.array([0.60, 0.28, 0.12]); C3_N = 2500; C3_B = {1: 1.2, 0: 0.8}


def c3():
    w, pw, v = GL_X, GL_W, 2
    g = expit(-0.3 + 0.8 * w - 0.3 * v)
    q0 = 1.0 + 0.5 * w + 0.3 * v; q1 = q0 + 0.7
    m1 = tuple(np.full(w.shape, x) for x in laplace_moments(C3_B[1]))
    m0 = tuple(np.full(w.shape, x) for x in laplace_moments(C3_B[0]))
    out = {nm: moments_pt(pw, g, q1, q0, m1, m0, e)
           for nm, e in (("ey[1][V=2]", "ey1"), ("ey[0][V=2]", "ey0"), ("ate[V=2]", "ate"))}
    report("C3", C3_N, C3_PV[2], out)
    print(f"    stratum rows {C3_N * C3_PV[2]:.0f}; treated rows {C3_N * C3_PV[2] * np.sum(pw * g):.1f}")
    return out


def diagnosis_reference():
    """The same quantities on laws already looked at (diagnosis laws), for scale only."""
    w, pw, v = GH_X, GH_W, 2
    g = expit(-0.2 + 0.6 * w - 0.3 * v)
    m1 = np.exp(0.18)
    raw = [np.exp(j * j * 0.36 / 2) for j in (1, 2, 3, 4)]
    m2 = raw[1] - raw[0] ** 2; m3 = raw[2] - 3 * raw[0] * raw[1] + 2 * raw[0] ** 3
    m4 = raw[3] - 4 * raw[0] * raw[2] + 6 * raw[0] ** 2 * raw[1] - 3 * raw[0] ** 4
    mom = tuple(np.full(w.shape, x) for x in (m2, m3, m4))
    q0 = 1.0 + 0.5 * w + 0.3 * v + m1; q1 = q0 + 1.0
    report("diagnosis lognormal06", 2000, 0.1, {nm: moments_pt(pw, g, q1, q0, mom, mom, e)
           for nm, e in (("ey[1][V=2]", "ey1"), ("ate[V=2]", "ate"))})
    w = np.arange(4.0); pw = np.array([0.4, 0.3, 0.2, 0.1])
    g = expit(-3.4 + 0.25 * w); q1 = expit(1.8 + 0.35 * w); q0 = expit(-0.6 + 0.35 * w)
    report("diagnosis H1 (ho_sparse_treat)", 2000, 1.0, {nm: moments_pt(pw, g, q1, q0, binary_moments(q1), binary_moments(q0), e)
           for nm, e in (("ey[1]", "ey1"), ("ate", "ate"))}, True)


if __name__ == "__main__":
    d1(); d2(); c1(); c2(); c3(); diagnosis_reference()
    print("\nReference (diagnosis laws, same formulas): the predicted one-sided excess of a symmetric"
          " interval is about phi(z)(2z^2+1) a_pop = 0.507 a_pop per tail [derivation]")
