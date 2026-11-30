"""Question 1 of route.md: one row's chance of being confirmed (and so refused, on the
anti-conservative side) by the declared two-stage screen, against its chance of passing the run's
gate at R = 4,000, as a function of its true SE ratio (coverage at 2 Phi(1.96 r) - 1) and,
separately, of its true coverage with SE ratio 1. Single row, Monte Carlo over the two stages;
SE-ratio SD sqrt(0.572 / draws); coverage binomial. Stage 2 is entered when the row is in the
2.576-3.56 SD zone on either leg (in the family, another row can also send the law there, which
only raises the confirmation chance)."""
import numpy as np
from scipy.stats import norm

Z99, ZB, C = 2.5758, 3.5608, 0.572
rng = np.random.default_rng(1)
N = 400_000


def screen(r, p):
    s1, s2 = np.sqrt(C / 4000), np.sqrt(C / 16000)
    x = r + s1 * rng.standard_normal(N)
    q = rng.binomial(4000, p, N) / 4000
    cb1, cb2 = np.sqrt(.95 * .05 / 4000), np.sqrt(.95 * .05 / 16000)
    d1, c1 = np.abs(x - 1) / s1, np.abs(q - .95) / cb1
    conf1 = (d1 > ZB) | (c1 > ZB)
    zone = ~conf1 & ((d1 > Z99) | (c1 > Z99))
    x2 = (x + 3 * (r + s1 / np.sqrt(3) * rng.standard_normal(N))) / 4
    q2 = (q * 4000 + rng.binomial(12000, p, N)) / 16000
    conf2 = zone & ((np.abs(x2 - 1) / s2 > ZB) | (np.abs(q2 - .95) / cb2 > ZB))
    return np.mean(conf1 | conf2), np.mean(zone)


def gate(r, p, R=4000):
    sd = np.sqrt(C / R)
    p_se = norm.cdf((1.07 - Z99 * sd - r) / sd) - norm.cdf((0.93 + Z99 * sd - r) / sd)
    hw = Z99 * np.sqrt(p * (1 - p) / R)
    vq = np.sqrt(p * (1 - p) / R)
    p_cv = norm.cdf((p - 0.92 - hw) / vq) - norm.cdf((p - 0.98 + hw) / vq)
    return p_se * p_cv


print("true SE ratio, implied coverage: P(screen confirms) | P(run gate passes, R 4,000 / 8,000)")
for r in (1.0, 0.99, 0.985, 0.98, 0.975, 0.97, 0.965, 0.96, 0.95, 0.94):
    p = 2 * norm.cdf(1.96 * r) - 1
    c, z = screen(r, p)
    print(f"  {r:.3f}  {p:.4f}: confirms {c:.3f} (stage 2 entered {z:.3f}) | gate {gate(r, p):.3f} / "
          f"{gate(r, p, 8000):.3f}")
print("SE ratio 1, true coverage: P(screen confirms) | P(run gate passes, R 4,000)")
for p in (0.95, 0.947, 0.945, 0.943, 0.94, 0.935, 0.93):
    c, z = screen(1.0, p)
    print(f"  {p:.3f}: confirms {c:.3f} | gate {gate(1.0, p):.3f}")
