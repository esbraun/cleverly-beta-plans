"""Rev 3 (finding B2): exact design quantities of the held-out laws, with no sampling and no fit.

Part 1 checks the analytic df on the diagnosis laws: the population moment df
nu_pop = 2 m / (kappa - 1), with kappa the kurtosis of the true influence curve over the rows
that carry it and m = n P(V = s), against the median df the fits recorded (parquets of rev 1
and rev 2; reading them fits nothing).  Part 2 computes, for each held-out law declared in plan
rev 3 section 5.2, the truths, nu_pop, the exact constant-cell probability of every arm an
estimand reads, and the truth's distance to the nearer bound in efficiency-bound SDs.  All
expectations are exact finite sums (discrete W) or Gauss-Hermite quadrature (normal W, 80
nodes); the MSM curve is the complex-step Gateaux derivative of the analytic functional.
Usage (from cleverly-tmle): PYTHONPATH=. python heldout_design.py [<parquet dir>]"""
import sys, numpy as np, pandas as pd
from scipy.special import expit, gammaln
from tests import discrete_law
from tests.studies import stratified_law as L1
from tests.studies import stratified_alternating_law as ALT

# ---------- moments ----------
def binary_moments(q):
    return q * (1 - q), q * (1 - q) * (1 - 2 * q), q * (1 - q) * (1 - 3 * q + 3 * q * q)

def central_from_raw(r1, r2, r3, r4):
    m2 = r2 - r1 ** 2
    m3 = r3 - 3 * r1 * r2 + 2 * r1 ** 3
    m4 = r4 - 4 * r1 * r3 + 6 * r1 ** 2 * r2 - 3 * r1 ** 4
    return m2, m3, m4

def lognormal_moments(s, shape):
    m1 = np.exp(s * s / 2); raw = [np.exp(j * j * s * s / 2) for j in (1, 2, 3, 4)]
    m2, m3, m4 = central_from_raw(*raw)
    return tuple(np.full(shape, x) for x in (m2, m3, m4)), m1

def hurdle_gamma_raw(pi, theta, k):
    return [pi * theta ** j * np.exp(gammaln(k + j) - gammaln(k)) for j in (1, 2, 3, 4)]

# ---------- kurtosis of a point-treatment curve over the carrying rows ----------
def kappa_pt(pw, g, q1, q0, mom1, mom0, estimand):
    """pw: cell weights given the stratum; mom*: (mu2, mu3, mu4) of Y - Q in each arm."""
    pw = pw / pw.sum()
    if estimand == "ey1":
        psi = np.sum(pw * q1); c = q1 - psi
        terms = [(g, 1 / g, mom1), (1 - g, 0.0, (0, 0, 0))]
    elif estimand == "ey0":
        psi = np.sum(pw * q0); c = q0 - psi
        terms = [(1 - g, 1 / (1 - g), mom0), (g, 0.0, (0, 0, 0))]
    else:
        psi = np.sum(pw * (q1 - q0)); c = q1 - q0 - psi
        terms = [(g, 1 / g, mom1), (1 - g, -1 / (1 - g), mom0)]
    e2 = np.sum(pw * c * c); e4 = np.sum(pw * c ** 4)
    for pa, b, (m2, m3, m4) in terms:
        e2 = e2 + np.sum(pw * pa * b * b * m2)
        e4 = e4 + np.sum(pw * pa * (6 * c * c * b * b * m2 + 4 * c * b ** 3 * m3 + b ** 4 * m4))
    return psi, e4 / e2 ** 2, np.sqrt(e2)

def nu_pop(kappa, m):
    return np.inf if kappa <= 1 else 2 * m / (kappa - 1)

def const_prob(n, q_a, q_a1):
    """P(an arm holds rows and all of them share one outcome value), binary outcome, iid rows.
    q_a = P(V = s, A = a), q_a1 = P(V = s, A = a, Y = 1)."""
    q_a0 = q_a - q_a1
    return (1 - q_a0) ** n + (1 - q_a1) ** n - 2 * (1 - q_a) ** n

GH_X, GH_W = np.polynomial.hermite_e.hermegauss(80); GH_W = GH_W / GH_W.sum()

# ---------- diagnosis laws ----------
def l1_cells(v, g_fn=L1.propensity, q_fn=L1.outcome, pwv=L1.P_W_GIVEN_V):
    w = np.arange(3.0); return pwv[v], g_fn(w, v), q_fn(1, w, v), q_fn(0, w, v)

def l1_pt(v, est):
    pw, g, q1, q0 = l1_cells(v)
    return kappa_pt(pw, g, q1, q0, binary_moments(q1), binary_moments(q0), est)

def msm_kappa(probs, v, term, link="logit"):
    idx = ALT.MSM_TERMS.index(term)
    fn = lambda p: ALT.msm_beta(p, link, v)[idx]
    d = np.asarray(discrete_law.contamination_eif(fn, probs, [(i,) for i in range(len(ALT.SUPPORT))]), float)
    sv = np.array([pt[0] for pt in ALT.SUPPORT]) == v
    p = probs[sv] / probs[sv].sum(); u = d[sv]
    u = u - np.sum(p * u)
    return float(np.real(fn(probs))), np.sum(p * u ** 4) / np.sum(p * u * u) ** 2, probs[sv].sum(), np.sqrt(np.sum(probs * d * d))

def fresh_cont(law, est):
    w = GH_X; pw = GH_W; v = 2
    g = expit(-0.2 + 0.6 * w - 0.3 * v)
    if law == "student":
        return np.nan, np.inf, np.nan
    s = {"lognormal": 1.2, "lognormal06": 0.6}[law]
    mom, m1 = lognormal_moments(s, w.shape)
    q0 = 1.0 + 0.5 * w + 0.3 * v + m1; q1 = q0 + 1.0
    return kappa_pt(pw, g, q1, q0, mom, mom, est)

def rare_cells():
    w = GH_X; pw = GH_W; v = 2
    g = expit(0.1 + 0.5 * w - 0.2 * v)
    q1 = expit(-2.2 - 0.8 + 0.7 * w - 0.4 * v); q0 = expit(-2.2 + 0.7 * w - 0.4 * v)
    return pw, g, q1, q0

def rare_pt(est):
    pw, g, q1, q0 = rare_cells()
    return kappa_pt(pw, g, q1, q0, binary_moments(q1), binary_moments(q0), est)

def rare_const(n, arm):
    pw, g, q1, q0 = rare_cells(); ps = 0.15
    qa = ps * np.sum(pw * (g if arm == 1 else 1 - g)); qa1 = ps * np.sum(pw * (g * q1 if arm == 1 else (1 - g) * q0))
    return const_prob(n, qa, qa1)

def l1_const(n, v, arm, probs=L1.PROBS, support=L1.SUPPORT):
    sup = np.asarray(support)
    sel = (sup[:, 0] == v) & (sup[:, 2] == arm)
    return const_prob(n, probs[sel].sum(), probs[sel & (sup[:, 3] == 1)].sum())

def observed(D):
    out = {}
    def nu_rev1(g, n, nnz):
        m = g.nnz.values if nnz else np.full(len(g), n); k = g.kappa.values * m / n
        return np.where(k > 1, 2 * m / np.maximum(k - 1, 1e-12), np.inf)
    for f, n, nnz in [("strat_in", 2000, True), ("l1000", 1000, True), ("l500", 500, True), ("logitmsm", 2000, False)]:
        d = pd.read_parquet(f"{D}/{f}.parquet")
        for nm, g in d.groupby("name"):
            out[(f, nm)] = np.median(nu_rev1(g, n, nnz))
    for f in ("fresh_rare", "fresh_lognormal06", "fresh_lognormal", "fresh_student"):
        d = pd.read_parquet(f"{D}/{f}.parquet")
        for nm, g in d.groupby("name"):
            k = g.kappa_m.values; m = g.m.values
            out[(f, nm)] = np.median(np.where(k > 1, 2 * m / (k - 1), np.inf))
    return out

def part1(D):
    obs = observed(D) if D else {}
    print("PART 1: analytic population df against the median fitted df, diagnosis laws")
    print(f"{'law':18s}{'estimand':24s}{'n':>6s}{'kappa':>9s}{'nu_pop':>9s}{'median nu':>11s}{'ratio':>8s}")
    rows = []
    for f, n in (("strat_in", 2000), ("l1000", 1000), ("l500", 500)):
        for est, nm in (("ey1", "ey[1][V=2]"), ("ey0", "ey[0][V=2]"), ("ate", "ate[V=2]")):
            _, k, _ = l1_pt(2, est); rows.append((f, nm, n, k, nu_pop(k, n * 0.2)))
    for term in ("a", "W", "(intercept)"):
        _, k, ps, _ = msm_kappa(ALT.PROBS, 2, term); rows.append(("logitmsm", f"msm[{term}][V=2]", 2000, k, nu_pop(k, 2000 * ps)))
    for est, nm in (("ey1", "ey[1][V=2]"), ("ey0", "ey[0][V=2]"), ("ate", "ate[V=2]")):
        _, k, _ = rare_pt(est); rows.append(("fresh_rare", nm, 2000, k, nu_pop(k, 300)))
    for law in ("lognormal06", "lognormal", "student"):
        for est, nm in (("ey1", "ey[1][V=2]"), ("ate", "ate[V=2]")):
            _, k, _ = fresh_cont(law, est); rows.append(("fresh_" + law, nm, 2000, k, nu_pop(k, 200)))
    for f, nm, n, k, nu in rows:
        o = obs.get((f, nm), np.nan)
        print(f"{f:18s}{nm:24s}{n:6d}{k:9.1f}{nu:9.1f}{o:11.1f}{(o / nu if np.isfinite(nu) and nu > 0 else np.nan):8.2f}")
    print("exact constant-cell probability, arm 1 / arm 0: boundary n=2000 %.5f / %.2e; rare n=2000 %.5f / %.5f"
          % (l1_const(2000, 2, 1), l1_const(2000, 2, 0), rare_const(2000, 1), rare_const(2000, 0)))

# ---------- held-out laws (plan rev 3, 5.2) ----------
def h1_cells():
    w = np.arange(4.0); pw = np.array([0.4, 0.3, 0.2, 0.1])
    g = expit(-3.4 + 0.25 * w); q1 = expit(-0.6 + 2.4 + 0.35 * w); q0 = expit(-0.6 + 0.35 * w)
    return pw, g, q1, q0

def h2_cells(v=2, k=1.5):
    w = np.arange(3.0); pw = L1.P_W_GIVEN_V[v]
    g = expit(-0.2 + 0.5 * w - 0.4 * v)
    out = {}
    for a in (0, 1):
        pi = expit(0.4 + 0.5 * a - 0.3 * w + 0.2 * v); th = np.exp(0.3 + 0.4 * a + 0.25 * w + 0.1 * v)
        r = hurdle_gamma_raw(pi, th, k); out[a] = (r[0], central_from_raw(*r), pi)
    return pw, g, out

H2_PV = np.array([0.60, 0.34, 0.06])
H3_PV = np.array([0.45, 0.40, 0.15])
def h3_g(w, v): return expit(-1.2 + 0.6 * np.asarray(w, float) - 0.5 * np.asarray(v, float))
def h3_q(a, w, v): return expit(-0.4 + 0.9 * np.asarray(a, float) - 0.4 * np.asarray(w, float) + 0.5 * np.asarray(v, float))
def h3_probs():
    sup = np.asarray(ALT.SUPPORT, float); v, w, a, y = sup.T
    g = h3_g(w, v); q = h3_q(a, w, v)
    pvw = H3_PV[v.astype(int)] * L1.P_W_GIVEN_V[v.astype(int), w.astype(int)]
    return pvw * np.where(a == 1, g, 1 - g) * np.where(y == 1, q, 1 - q)

def part2():
    n = 2000
    print("\nPART 2: held-out laws (declared in plan rev 3 before any simulation on them)")
    pw, g, q1, q0 = h1_cells()
    print("H1 ho_sparse_treat: P(A=1) = %.4f, expected treated rows at n=2000: %.1f, min g %.4f" % (np.sum(pw * g), n * np.sum(pw * g), g.min()))
    qa = np.sum(pw * g); qa1 = np.sum(pw * g * q1); qb = np.sum(pw * (1 - g)); qb1 = np.sum(pw * (1 - g) * q0)
    c1, c0 = const_prob(n, qa, qa1), const_prob(n, qb, qb1)
    for est in ("ey1", "ey0", "ate"):
        psi, k, sd = kappa_pt(pw, g, q1, q0, binary_moments(q1), binary_moments(q0), est)
        lo, hi = (-1, 1) if est == "ate" else (0, 1)
        se = sd / np.sqrt(n)
        print(f"   {est}: truth {psi:.6f}  kappa {k:.1f}  nu_pop {nu_pop(k, n):.1f}  eff. SE {se:.4f}  distance to nearer bound {min(psi - lo, hi - psi) / se:.2f} SE")
    print(f"   constant-cell probability arm 1 {c1:.2e}, arm 0 {c0:.2e}; ate reads both: {c1 + c0 - c1 * c0:.2e}")
    pw, g, arms = h2_cells()
    q1, mom1, pi1 = arms[1]; q0, mom0, pi0 = arms[0]
    ps = H2_PV[2]
    print("H2 ho_hurdle (stratum V=2, P(V=2) = %.2f, m = %d): P(Y=0) arm1 %s arm0 %s" % (ps, n * ps, np.round(1 - pi1, 3), np.round(1 - pi0, 3)))
    for est in ("ey1", "ey0", "ate"):
        psi, k, sd = kappa_pt(pw, g, q1, q0, mom1, mom0, est)
        print(f"   {est}: truth {psi:.6f}  kappa {k:.1f}  nu_pop {nu_pop(k, n * ps):.1f}")
    skew = mom1[1] / mom1[0] ** 1.5; kur = mom1[2] / mom1[0] ** 2
    print("   error skewness by W (arm 1):", np.round(skew, 2), " kurtosis:", np.round(kur, 2))
    # constant cell needs every row of an arm at Y = 0
    qa = ps * np.sum(pw * g); qa_zero = ps * np.sum(pw * g * (1 - pi1))
    print(f"   constant-cell probability arm 1 (all zero) {(1 - (qa - qa_zero)) ** n - (1 - qa) ** n:.2e}")
    probs = h3_probs()
    print("H3 ho_logit_msm (L1 support, P_V = %s): sum probs %.6f" % (H3_PV, probs.sum()))
    for term in ALT.MSM_TERMS:
        psi, k, ps3, sd = msm_kappa(probs, 2, term)
        print(f"   msm[{term}][V=2]: truth {psi:.6f}  kappa {k:.1f}  nu_pop {nu_pop(k, n * ps3):.1f}  eff. SD {sd:.3f}")
    sup = np.asarray(ALT.SUPPORT)
    for arm in (1, 0):
        sel = (sup[:, 0] == 2) & (sup[:, 2] == arm)
        print(f"   arm {arm} in V=2: P = {probs[sel].sum():.4f}, constant-cell probability {const_prob(n, probs[sel].sum(), probs[sel & (sup[:, 3] == 1)].sum()):.2e}")
    w = np.arange(3.0)
    print("   Q(1,w,2) =", np.round(h3_q(1, w, 2), 3), " Q(0,w,2) =", np.round(h3_q(0, w, 2), 3), " g(w,2) =", np.round(h3_g(w, 2), 3))

if __name__ == "__main__":
    part1(sys.argv[1] if len(sys.argv) > 1 else None)
    part2()
