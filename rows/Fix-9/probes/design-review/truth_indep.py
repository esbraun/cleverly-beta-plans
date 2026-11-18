"""Independent Monte Carlo of psi0 and SD(D0) for laws G, T, C, S, B, U, written from the
plan's law table (plan.md 1.2) with scipy.stats distributions; imports nothing from tests/ or
src/ except the module's TRUTH table for the comparison at the end."""
import sys
import numpy as np
from scipy import stats

N = int(sys.argv[1]) if len(sys.argv) > 1 else 2_000_000
rng = np.random.default_rng(987654321)

def q0(a, w1, w2):
    return 0.5 * a - 0.1 * a**2 + w1 + 0.5 * w2 + 0.3 * a * w1

def law(name):
    if name in ("B", "U"):
        w1 = stats.truncnorm.rvs(-2.5, 2.5, size=N, random_state=rng)
    else:
        w1 = rng.standard_normal(N)
    w2 = rng.binomial(1, 0.5, N).astype(float)
    if name in ("B", "U"):
        u = 6 + 2 * w2 if name == "B" else 7 + 0.8 * w1
        mu = u - 1.6 + 0.4 * (w1 if name == "B" else w2)
        dist = stats.truncnorm((0 - mu) / 1.2, (u - mu) / 1.2, loc=mu, scale=1.2)
        a = dist.rvs(random_state=rng)
        d = np.where(a < u - 1, a + 1, a)
        g = dist.pdf
        r = g(a - 1) * (a >= 1) / g(a) + (a >= u - 1)
    else:
        c = 1 + 0.5 * w1 + 0.5 * w2
        if name == "G":
            dist = stats.norm(c, 1.5); a = dist.rvs(random_state=rng); d = a + 1
            r = dist.pdf(a - 1) / dist.pdf(a)
        elif name == "T":
            dist = stats.truncnorm((-2 - c) / 1.5, (4.5 - c) / 1.5, loc=c, scale=1.5)
            a = dist.rvs(random_state=rng); d = np.where(a + 1 <= 4.5, a + 1, a)
            r = dist.pdf(a - 1) / dist.pdf(a) + (a > 3.5)
        elif name == "C":
            far = rng.random(N) < 0.0015
            a = np.where(far, stats.norm.rvs(20, 1.5, size=N, random_state=rng), stats.norm.rvs(c, 1.5, random_state=rng))
            d = a + 1
            pdf = lambda x: 0.9985 * stats.norm.pdf(x, c, 1.5) + 0.0015 * stats.norm.pdf(x, 20, 1.5)
            r = pdf(a - 1) / pdf(a)
        else:
            dist = stats.t(5, loc=c, scale=1.5); a = dist.rvs(random_state=rng); d = a + 1
            r = dist.pdf(a - 1) / dist.pdf(a)
    y = q0(a, w1, w2) + rng.standard_normal(N)
    plug = q0(d, w1, w2)
    psi = plug.mean()
    eif = r * (y - q0(a, w1, w2)) + plug - psi
    return psi, plug.std() / np.sqrt(N), eif.std(), r.mean()

sys.path.insert(0, ".")
from tests.mtp_density_tails_law import TRUTH  # comparison only
for name in ("G", "T", "C", "S", "B", "U"):
    psi, se, sd, m = law(name)
    t_psi, t_sd = TRUTH[name]
    print(f"{name}: psi {psi:.5f} (MC se {se:.5f}) vs module {t_psi:.5f}: z = {(psi - t_psi) / se:+.2f};"
          f"  SD(D0) {sd:.4f} vs module {t_sd:.4f} ({100 * (sd / t_sd - 1):+.2f}%);  E[r0] = {m:.4f}")
