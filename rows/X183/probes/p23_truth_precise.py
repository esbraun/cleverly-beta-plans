"""Group A precision check of the '~1e-5 accurate' claim.
Reference values from (i) closed forms / Gauss-Hermite where the law reduces to 1-2D Gaussian
integrals, and (ii) own randomised QMC: scipy Sobol with 16 independent scrambles (seeds 1..16,
none equal to the library's) of 2**19 points, SE from the spread across scrambles."""
import sys, numpy as np
from scipy import stats
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X183/probes")
from p20_structs import specs, call_generator, expit

def est_from(sp, w):
    zv = 0.0 if sp.inter is not None else None
    q1, q0, g = sp.q(w, 1.0, zv), sp.q(w, 0.0, zv), sp.g(w)
    t = q1 - q0
    o = {"ey1": q1.mean(), "ey0": q0.mean(), "ate": t.mean(), "att": (g * t).mean() / g.mean(),
         "atc": ((1 - g) * t).mean() / (1 - g).mean()}
    if sp.family == "binomial":
        o["rr"] = o["ey1"] / o["ey0"]; od = lambda p: p / (1 - p); o["or"] = od(o["ey1"]) / od(o["ey0"])
    return o

def rqmc(sp, reps=16, m=19):
    rows = []
    for s in range(1, reps + 1):
        u = stats.qmc.Sobol(d=sp.nlat, scramble=True, seed=s).random_base2(m)
        w = stats.norm.ppf(u)
        rows.append(est_from(sp, w))
    keys = rows[0]
    return {k: (np.mean([r[k] for r in rows]), np.std([r[k] for r in rows], ddof=1) / np.sqrt(reps)) for k in keys}

# Gauss-Hermite (probabilists') helpers for E[f(X)] with X ~ N(0, Sigma), 1D/2D
x, wts = np.polynomial.hermite_e.hermegauss(200); wts = wts / wts.sum()
from scipy import integrate
def gh2(f, cov):
    """E[f(S, T)], (S, T) ~ N(0, cov): GH over S (smooth expit(S) factor), adaptive quad over T | S
    (the outcome factor can be a near-step, e.g. the clustered binomial 8.0 a w2 term)."""
    cov = np.asarray(cov, float); vs, c, vt = cov[0, 0], cov[0, 1], cov[1, 1]
    tot = 0.0
    for xi, wi in zip(x, wts):
        sv = np.sqrt(vs) * xi; mu = c / vs * sv; sd = np.sqrt(max(vt - c * c / vs, 1e-300))
        h = lambda e: stats.norm.pdf(e) * f(sv, mu + sd * e)
        tot += wi * integrate.quad(h, -12, 12, epsabs=1e-14, epsrel=1e-12, limit=400)[0]
    return float(tot)

def exact_binary(cg, cq, aq, bq, cqa=None):
    """g = expit(cg.W), q_a = expit(aq + bq*a + cq.W [+ a*cqa.W]); returns all keys by 2D GH."""
    cg, cq = np.asarray(cg, float), np.asarray(cq, float)
    cq1 = cq + (0 if cqa is None else np.asarray(cqa, float))
    out = {}
    for name, c1 in (("1", cq1), ("0", cq)):
        pass
    # joint of (Lg, Lq0, Lq1) needed pairwise
    def pair(u, v):
        return [[u @ u, u @ v], [u @ v, v @ v]]
    ey1 = gh2(lambda s, t: expit(aq + bq + t), pair(cg, cq1))
    ey0 = gh2(lambda s, t: expit(aq + t), pair(cg, cq))
    Eg = gh2(lambda s, t: expit(s), pair(cg, cq))
    gq1 = gh2(lambda s, t: expit(s) * expit(aq + bq + t), pair(cg, cq1))
    gq0 = gh2(lambda s, t: expit(s) * expit(aq + t), pair(cg, cq))
    out = {"ey1": ey1, "ey0": ey0, "ate": ey1 - ey0, "att": (gq1 - gq0) / Eg,
           "atc": ((ey1 - gq1) - (ey0 - gq0)) / (1 - Eg), "rr": ey1 / ey0,
           "or": (ey1 / (1 - ey1)) / (ey0 / (1 - ey0))}
    return out

def exact_linear_het(cg, slope_vec):
    """tau = c0 + slope.W (here returns E[g W.slope]/E[g] by Stein: E[g W] = cg * E[g(1-g)])."""
    cg = np.asarray(cg, float); v = cg @ cg
    Eg = float((wts * expit(np.sqrt(v) * x)).sum())
    Egg = float((wts * expit(np.sqrt(v) * x) * (1 - expit(np.sqrt(v) * x))).sum())
    shift = (np.asarray(slope_vec, float) @ cg) * Egg
    return Eg, shift

exact = {}
exact["linear_ate"] = dict(ey1=3.5, ey0=2.0, ate=1.5, att=1.5, atc=1.5)
exact["linear_ate_e2"] = dict(ey1=4.0, ey0=2.0, ate=2.0, att=2.0, atc=2.0)
for k in ("weak_overlap_s3", "weak_overlap_s1.5", "instrument"):
    exact[k] = dict(ey1=2.0, ey0=1.0, ate=1.0, att=1.0, atc=1.0)
exact["missing_outcome_s1"] = dict(ey1=2.2, ey0=1.0, ate=1.2, att=1.2, atc=1.2)
exact["cde"] = dict(ey1=1.4, ey0=0.5, ate=0.9, att=0.9, atc=0.9)
exact["clustered_gaussian_k10"] = exact["clustered_gaussian_k4"] = dict(ey1=2.0, ey0=1.0, ate=1.0, att=1.0, atc=1.0)
nl_ey0 = 1 + 0.6 + 0.4 * np.sqrt(2 / np.pi)
exact["nonlinear_ate"] = dict(ey0=nl_ey0, ey1=nl_ey0 + 1.75, ate=1.75)
for sl in (1.5, 0.5):
    Eg, sh = exact_linear_het([1.2, -0.3], [sl, 0.0])
    exact[f"heterogeneous_s{sl:g}"] = dict(ey1=1.5, ey0=0.5, ate=1.0, att=1 + sh / Eg, atc=1 - sh / (1 - Eg))
Eg, sh = exact_linear_het([0.4, -0.3, 0], [-0.9, 0, 0])
exact["missing_outcome_s2"] = dict(ey1=3.0, ey0=1.8, ate=1.2, att=1.2 + sh / Eg, atc=1.2 - sh / (1 - Eg))
exact["binary_outcome"] = exact["missing_outcome_binary"] = exact_binary([0.4, -0.3, 0.2], [0.7, -0.5, 0.4], -0.6, 0.9)
exact["clustered_binomial_k10"] = exact["clustered_binomial_k4"] = exact_binary([0.3, 0.6, 0], [0.5, 0.3, 0.6], -0.4, 0.8, cqa=[0, 0, 8.0])

S = specs(); worst_exact = worst_rq = 0.0
for key, sp in S.items():
    if key == "biased_population":
        continue
    _, truth = call_generator(key, 50, 0)
    rq = rqmc(sp)
    print(f"[{key}]")
    for k, (m, se) in rq.items():
        lib = truth[k]
        ex = exact.get(key, {}).get(k)
        zr = (lib - m) / max(se, 1e-15)
        worst_rq = max(worst_rq, abs(lib - m))
        s = f"   {k}: lib={lib:.8f} rqmc={m:.8f}+-{se:.1e} |lib-rqmc|={abs(lib-m):.1e} z={zr:+.1f}"
        if ex is not None:
            worst_exact = max(worst_exact, abs(lib - ex))
            s += f"  exact={ex:.8f} |lib-exact|={abs(lib-ex):.1e}"
        if (ex is not None and abs(lib - ex) > 1e-5) or abs(lib - m) > 1e-5 and abs(zr) > 4:
            s += "  <-- >1e-5"
        print(s, flush=True)
print("max |lib-exact| =", worst_exact, " max |lib-rqmc| =", worst_rq)
