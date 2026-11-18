"""Law S (A = c + 1.5 t_5): the exact SD(D0) by quadrature, and the SE-ratio clause's pass
probability under perfect calibration, from an oracle one-step (estimate mean(D0), SE
sd(D0)/sqrt(n)) at n = 2,000 and R = 3,200, against law G as the normal-tailed reference.
Pass = the 99% percentile-bootstrap interval of mean(SE)/SD(estimate) inside [0.93, 1.07]."""
import sys
import numpy as np
from scipy import integrate, stats

def q0(a, w1, w2):
    return 0.5 * a - 0.1 * a**2 + w1 + 0.5 * w2 + 0.3 * a * w1

x, wt = np.polynomial.hermite_e.hermegauss(60); wt = wt / wt.sum()
def moments(name):
    m1 = m2 = er2 = 0.0
    for w2 in (0.0, 1.0):
        for w1, ww in zip(x, wt):
            c = 1 + 0.5 * w1 + 0.5 * w2
            pdf = (lambda a: stats.t.pdf((a - c) / 1.5, 5) / 1.5) if name == "S" else (lambda a: stats.norm.pdf(a, c, 1.5))
            f1 = integrate.quad(lambda a: q0(a + 1, w1, w2) * pdf(a), -np.inf, np.inf, limit=400)[0]
            f2 = integrate.quad(lambda a: q0(a + 1, w1, w2) ** 2 * pdf(a), -np.inf, np.inf, limit=400)[0]
            fr = integrate.quad(lambda a: pdf(a - 1) ** 2 / pdf(a), -np.inf, np.inf, limit=400)[0]
            m1 += 0.5 * ww * f1; m2 += 0.5 * ww * f2; er2 += 0.5 * ww * fr
    return m1, np.sqrt(er2 + m2 - m1**2)

for name in ("G", "S"):
    psi, sd = moments(name)
    print(f"{name}: psi0 (quadrature) {psi:.6f}; SD(D0) (quadrature) {sd:.4f}")

STUDIES = int(sys.argv[1]) if len(sys.argv) > 1 else 100
R, N, B = 3200, 2000, 400
rng = np.random.default_rng(11)
for name in ("G", "S"):
    passes, ratios, widths = 0, [], []
    for s in range(STUDIES):
        est = np.empty(R); se = np.empty(R)
        for r in range(R):
            w1 = rng.standard_normal(N); w2 = rng.integers(0, 2, N).astype(float)
            c = 1 + 0.5 * w1 + 0.5 * w2
            if name == "S":
                a = c + 1.5 * rng.standard_t(5, N)
                ratio = stats.t.pdf((a - 1 - c) / 1.5, 5) / stats.t.pdf((a - c) / 1.5, 5)
            else:
                a = c + 1.5 * rng.standard_normal(N)
                ratio = np.exp((-(a - 1 - c) ** 2 + (a - c) ** 2) / (2 * 2.25))
            y = q0(a, w1, w2) + rng.standard_normal(N)
            d = ratio * (y - q0(a, w1, w2)) + q0(a + 1, w1, w2)
            est[r] = d.mean(); se[r] = d.std(ddof=1) / np.sqrt(N)
        idx = rng.integers(0, R, (B, R))
        boot = se[idx].mean(axis=1) / est[idx].std(axis=1, ddof=1)
        lo, hi = np.quantile(boot, [0.005, 0.995])
        ratios.append(se.mean() / est.std(ddof=1)); widths.append(hi - lo)
        passes += (lo >= 0.93) and (hi <= 1.07)
    ratios = np.array(ratios); widths = np.array(widths)
    print(f"{name}: {STUDIES} studies of R={R}: pass {passes}/{STUDIES}; SE ratio mean {ratios.mean():.4f} SD {ratios.std(ddof=1):.4f} "
          f"(normal theory {1/np.sqrt(2*R):.4f}); 99% interval width median {np.median(widths):.4f} max {widths.max():.4f}")
    sys.stdout.flush()
