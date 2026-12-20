"""X158 prospective truths and exact binomial planning only. No fits or draws."""
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys

import numpy as np
import scipy
from scipy.special import expit, logsumexp, ndtr, roots_legendre
from scipy.stats import beta, binom


PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
R = 12_000
MINIMUM = 500
RHO = (.4, .5, .6, .8)
COVERAGE = (.925, .93, .935, .94, .95)
H = (.8, 1.2)
BASE = Path(__file__).resolve().parents[2]
TOL = 1e-10


def check(ok, message):
    if not ok:
        raise ValueError(message)


def emit(event, **values):
    print(json.dumps(dict(event=event, **values), allow_nan=False, sort_keys=True), flush=True)


def provenance(plans):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=BASE, text=True, timeout=10).strip()

    check(Path.cwd().resolve() == BASE and sys.flags.isolated, "use locked dispatcher")
    check(git("rev-parse", "HEAD") == plans, "unexpected plans revision")
    blobs = {}
    for name in ("probes/R/dose_support_plan.py", "briefs/R-dose-support-plan.md",
                 "R-dose-support.md", "briefs/short.sh"):
        blobs[name] = git("rev-parse", "HEAD:./" + name)
        check(blobs[name] == git("hash-object", "--no-filters", name), "changed " + name)
    threads = {k: os.environ[k] for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
               "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "POLARS_MAX_THREADS")}
    check(set(threads.values()) == {"1"}, "thread limits")
    check(sys.version_info[:2] == (3, 13), "Python version")
    emit("start", plans=plans, library_pin=PIN, blobs=blobs, python=platform.python_version(),
         numpy=np.__version__, scipy=scipy.__version__, threads=threads, fits=0, draws=0)


def moment(k, right):
    def primitive(z):
        return .75 * (z**(k+1)/(k+1) - z**(k+3)/(k+3))
    return primitive(right) - primitive(-1.)


def equivalent_kernel(h, degree, right):
    # Integrate in z, using closed-form moments of the truncated kernel.
    t, q = np.polynomial.legendre.leggauss(degree)
    x = 3.5*t
    wx = 3.5*q*np.exp(-x*x/2)/(math.sqrt(2*math.pi)*math.erf(3.5/math.sqrt(2)))
    check(abs(wx.sum()-1) < 1e-12, "truncated Gaussian normalization")
    z = (right+1)*(t+1)/2 - 1
    a = 4 + h*z
    eta = -.5 + .6*np.sin(a[:, None]) + .5*x
    theta = (.6*expit(eta) + .4*expit(eta-.4)) @ wx
    m0, m1, m2 = (moment(j, right) for j in range(3))
    det = m0*m2 - m1*m1
    check(det > 0, "singular moment matrix")
    k = .75*(1-z*z)*q*(right+1)/2
    mass = k*(m2-z*m1)/det
    # A normalized local constant drops the first-moment correction.
    raw_first = float(k @ z / k.sum())
    check(abs(mass.sum()-1) < 1e-12 and abs(mass @ z) < 1e-12, "kernel moments")
    return dict(target=float(mass @ theta), determinant=det, mass=float(mass.sum()),
                first=float(mass @ z), local_constant_first=raw_first)


def normal_equations(h, degree):
    # Independent quadrature in dose units and a separate implementation of E_W Q.
    t, q = roots_legendre(degree)
    a = (4-h) + (h+.5)*(t+1)/2
    d = a-4
    w = q*(h+.5)/2 * .75*(1-(d/h)**2)/h
    x = t*3.5
    prob = q*3.5*np.exp(-.5*x*x)/math.sqrt(2*math.pi)/(ndtr(3.5)-ndtr(-3.5))
    check(abs(prob.sum()-1) < 1e-12, "normal-equation W masses")
    y = np.zeros(degree)
    for w2, fraction in ((0., .6), (1., .4)):
        v = .5 - .6*np.sin(a) - .5*x[:, None] + .4*w2
        y += fraction * (prob @ (1/(1+np.exp(v))))
    design = np.column_stack((np.ones(degree), d))
    gram = (design.T*w) @ design
    check(np.linalg.det(gram) > 0, "singular normal equations")
    return float(np.linalg.solve(gram, (design.T*w) @ y)[0])


def truths():
    floor = math.exp(-.5*4.6**2)/math.sqrt(2*math.pi)
    check(floor > 1e-5, "density lower bound")
    targets = []
    for h in H:
        checks = []
        for degree in (80, 160):
            law = equivalent_kernel(h, degree, .5/h)
            independent = normal_equations(h, degree)
            full = equivalent_kernel(h, degree, 1.)["target"]
            check(abs(law["local_constant_first"]) > 1e-4, "first-moment control")
            check(abs(full-independent) > 1e-6, "untruncated window control")
            checks.append(dict(order=degree, **law, direct_intercept=independent,
                               full_window_target=full))
        estimates = [v[k] for v in checks for k in ("target", "direct_intercept")]
        gap = max(estimates)-min(estimates)
        check(gap < TOL, "truth disagreement")
        targets.append(checks[-1]["target"])
        emit("truth", h=h, dose=4., lower=4-h, upper=4.5, g0_floor=floor,
             checks=checks, max_difference=gap, freeze=targets[-1])
    return targets


def cutoffs(m):
    # At fixed m, U(k,m)<x iff F_x(k)<.005. Check both integer neighbours.
    def last(x, inclusive):
        candidate = binom.ppf(.005, m, x).astype(np.int64)
        f = binom.cdf(candidate, m, x)
        k = candidate - np.where(f <= .005 if inclusive else f < .005, 0, 1)
        check(np.all((0 <= k) & (k+1 < m)), "critical range")
        left, right = beta.ppf(.995, k+1, m-k), beta.ppf(.995, k+2, m-k-1)
        check(np.all((left <= x) & (right > x) if inclusive else
                     (left < x) & (right >= x)), "CP boundary disagreement")
        return k

    direct = last(.948, False)
    near = np.minimum(last(.952, True), (19*m-1)//20)
    check(np.all((direct < near) & (20*near < 19*m)), "near range")
    for n, a, b in ((500, 459, 462), (3000, 2811, 2824), (4000, 3754, 3771),
                    (12000, 11312, 11362), (16000, 15094, 15161)):
        j = n-MINIMUM
        check((direct[j], near[j]) == (a, b), "historical planning anchor")
    for n in (500, 6000, R, 2*R, 4*R):
        j = n-MINIMUM
        emit("cutoff", m=n, direct_last=int(direct[j]), near_first=int(direct[j])+1,
             near_last=int(near[j]))
    return direct, near


def mixture(trials, rho):
    m = np.arange(MINIMUM, trials+1)
    weights = binom.pmf(m, trials, rho)
    small = np.arange(MINIMUM)
    log_short = float(logsumexp(binom.logpmf(small, trials, rho)))
    short = float(binom.cdf(MINIMUM-1, trials, rho))
    check(math.isfinite(log_short) and abs(short-math.exp(log_short)) < 1e-14,
          "insufficiency mismatch")
    check(np.all(np.isfinite(weights) & (weights >= 0)), "invalid eligibility weights")
    # No truncation. Bound any weights rounded to zero by their largest log PMF
    # times their count, separately from floating-point summation residuals.
    zero = m[weights == 0]
    log_bound = None
    if zero.size:
        log_bound = float(np.max(binom.logpmf(zero, trials, rho)) + math.log(zero.size))
        check(math.isfinite(log_bound) and log_bound < math.log(1e-100), "lost eligibility mass")
    residual = abs(float(weights.sum())+short-1)
    check(residual < TOL, "eligibility mass")
    emit("eligibility", trials=trials, rho=rho, shortfall=short, log_shortfall=log_short,
         eligible=float(weights.sum()), normalization_error=residual,
         omitted_indices=0, zero_weight_count=int(zero.size),
         log_zero_weight_mass_bound=log_bound, zero_weight_mass_bound=1e-100 if zero.size else 0.)
    return weights, short, log_short


def conditional(m, direct, near, p):
    d = binom.cdf(direct, m, p)
    through = binom.cdf(near, m, p)
    quiet = binom.sf(near, m, p)
    # Difference on the smaller tail when both boundaries are on one side.
    middle = np.where(through <= .5, through-d, binom.sf(direct, m, p)-quiet)
    check(np.all((d >= 0) & (middle >= 0) & (quiet >= 0)) and
          np.max(np.abs(d+middle+quiet-1)) < TOL, "conditional partition")
    return np.column_stack((d, middle, quiet))


def stage(law, mixture_data):
    weights, short, log_short = mixture_data
    d, n, quiet = map(float, weights @ law[:len(weights)])
    check(abs(d+n+quiet+short-1) < TOL, "mixture partition")
    return dict(direct=d, near=n, no_alarm=quiet, shortfall=short, log_shortfall=log_short)


def design():
    m = np.arange(MINIMUM, 4*R+1)
    direct, near = cutoffs(m)
    mixes = {rho: (mixture(R, rho), mixture(4*R, rho)) for rho in RHO}
    gate = None
    count = 0
    for p in COVERAGE:
        law = conditional(m, direct, near, p)
        for rho, (initial, independent) in mixes.items():
            first = stage(law, initial)
            fresh = stage(law, independent)
            trigger = first["near"]
            confirmed = trigger*fresh["direct"]
            alarm = first["direct"] + confirmed
            second_near = trigger*fresh["near"]
            insufficient_fresh = trigger*fresh["shortfall"]
            log_insufficient_fresh = math.log(trigger) + fresh["log_shortfall"]
            unresolved = first["shortfall"] + insufficient_fresh + second_near
            quiet = first["no_alarm"] + trigger*fresh["no_alarm"]
            error = abs(alarm + unresolved + quiet - 1)
            check(error < TOL, "final partition")
            emit("scenario", p=p, rho=rho, first=first, fresh=fresh,
                 triggered_direct=confirmed, second_near=second_near,
                 triggered_insufficient=insufficient_fresh,
                 log_triggered_insufficient=log_insufficient_fresh, unresolved=unresolved,
                 no_alarm=quiet, final_alarm=alarm, residual_error=error,
                 two_stage_zero_weight_mass_bound=2e-100,
                 power=alarm if p < .95 else None, false_alarm=alarm if p == .95 else None,
                 controls_assumed_working=True)
            count += 1
            if (p, rho) == (.935, .5):
                gate = alarm
    check(count == 20 and gate is not None and gate >= .90, "power or scenario count")
    return gate


if __name__ == "__main__":
    check(len(sys.argv) == 2, "expected plans revision")
    provenance(sys.argv[1])
    values = truths()
    power = design()
    emit("complete", fits=0, draws=0, scenarios=20, bandwidths=list(H),
         truths=values, projected_detection_at_935_rho_50=power, passed=True)
