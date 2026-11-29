"""Review 3: range of the perturbed propensities of plan 5.3/5.4 on law S, the variance factor
E_W[g/g1 + (1-g)/(1-g1)], and the largest t of g_t = expit(logit g - t 2 W1 W2) inside 5/(sqrt(n) log n)."""
import numpy as np
x = np.linspace(-1, 1, 2001); W1, W2 = np.meshgrid(x, x)
ex = lambda v: 1 / (1 + np.exp(-v))
def g(W3): return -0.2 + 0.8 * W1 - 0.6 * W2 + 0.4 * W3
for t in (1.0, 0.85, 1.35):
    lo, hi, vf = 1, 0, 0
    for W3 in (0, 1):
        g0 = ex(g(W3)); g1 = ex(g(W3) - t * 2 * W1 * W2)
        lo, hi = min(lo, g1.min()), max(hi, g1.max()); vf += 0.5 * np.mean(g0 / g1 + (1 - g0) / (1 - g1))
    print(f"t={t}: g_t in [{lo:.4f}, {hi:.4f}], min(g,1-g) {min(lo, 1 - hi):.4f}, E_W[g/g_t+(1-g)/(1-g_t)] {vf:.3f}")
for n in (500, 2000):
    b = 5 / (np.sqrt(n) * np.log(n))
    ts = [t for t in np.arange(0.01, 3, 0.01) if min(min(ex(g(W3) - t * 2 * W1 * W2).min(), 1 - ex(g(W3) - t * 2 * W1 * W2).max()) for W3 in (0, 1)) >= b]
    print(f"n={n}: bound {b:.4f}, largest t inside {max(ts):.2f}")
