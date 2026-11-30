"""Rev 3 range check (review 2 m7, M4, M7, m8): the gated means of the declared regimens.

Panel law (plan 5.2): risks and cause incidences of every declared categorical regimen at every
horizon, with the declared stochastic regimen q_k(top | H_k) = expit(0.4 + 0.8 L_k); end-of-study
means of every declared regimen at 1 to 3 nodes; the two continuous designs under Shift(+0.5),
Shift(-0.5) and the natural course Shift(0.0). Point share law (plan 5.1, equal10_share with the
0.8 aV term) and its dose version: the arm means, the regime grid (rules and stochastic regimes at
treated shares 0.2, 0.5, 0.8), IPSI at 0.5, 1 and 2, the risk-ratio tilt at 0.5 and 2, and the
dose shifts. The cluster latents have mean zero and leave every population mean unchanged, except
in the point laws, where the latent enters the outcome logit and is integrated by Gauss-Hermite.
2e6 draws, numpy only. Prints one line per regimen and a min / max per block.
"""
import numpy as np
from scipy.special import expit

rng = np.random.default_rng(31)
n = 2_000_000
W1, W2 = rng.normal(size=n), rng.normal(size=n)
B = {1: 0.2, 2: -1.5, 3: -1.5}


def panel_curve(levels, plan):
    top = levels - 1
    alive = np.ones(n); prev = np.zeros(n); out = []
    c1 = np.zeros(n); c2 = np.zeros(n); risk = np.zeros(n)
    for k in (1, 2, 3):
        L = np.zeros(n) if k == 1 else (rng.uniform(size=n) < expit(-0.3 + 0.5 * W1 + 0.6 * prev / top)).astype(float)
        a = plan(k, L, top)
        h = expit(B[k] + 0.4 * W1 + 0.3 * W2 - 0.4 * a / top + 0.3 * L)
        pi = expit(0.15 + 0.3 * W1 - 0.3 * a / top)
        risk = risk + alive * h; c1 = c1 + alive * h * pi; c2 = c2 + alive * h * (1 - pi)
        alive = alive * (1 - h); prev = a
        out.append((risk.mean(), c1.mean(), c2.mean()))
    return out


def panel_end(K, levels, plan):
    top = 1 if levels == "continuous" else levels - 1
    prev = np.zeros(n); s = np.zeros(n); L = np.zeros(n)
    for k in range(1, K + 1):
        L = np.zeros(n) if k == 1 else (rng.uniform(size=n) < expit(-0.3 + 0.5 * W1 + 0.6 * prev / top)).astype(float)
        a = plan(k, L, top)
        s = s + 0.5 * a / top; prev = a
    return expit(-0.4 + 0.4 * W1 + 0.3 * W2 + s + 0.4 * L).mean()


def stoch(k, L, t):
    return t * (rng.uniform(size=n) < expit(0.4 + 0.8 * L))


categorical = {
    "never": lambda k, L, t: np.zeros(n),
    "always": lambda k, L, t: np.full(n, float(t)),
    "first": lambda k, L, t: np.full(n, float(t) if k == 1 else 0.0),
    "middle": lambda k, L, t: np.full(n, float(t) / 2),
    "rule": lambda k, L, t: np.full(n, float(t)) if k == 1 else t * L,
    "stochastic": stoch,
}
lo, hi = 1.0, 0.0
print("panel curves (risk, cause 1, cause 2 by horizon)")
for levels in (2, 3):
    for name, p in categorical.items():
        if name == "middle" and levels == 2:
            continue
        o = panel_curve(levels, p)
        vals = [v for t in o for v in t]; lo = min(lo, min(vals)); hi = max(hi, max(vals))
        print(levels, f"{name:10s}", " | ".join(f"h{h+1} {r:.3f} {a:.3f} {b:.3f}" for h, (r, a, b) in enumerate(o)))
print("curves min", round(lo, 3), "max", round(hi, 3))

lo, hi = 1.0, 0.0
print("panel end-of-study means")
for K in (1, 2, 3):
    for levels in (2, 3):
        for name, p in categorical.items():
            if (name == "middle" and levels == 2) or (name == "first" and K == 1):
                continue
            if name == "rule" and K == 1:
                p = lambda k, L, t: t * (W1 > 0)
            m = panel_end(K, levels, p); lo = min(lo, m); hi = max(hi, m)
            print(K, levels, f"{name:10s}", round(m, 3))


def dose(k, L, delta):
    return 0.4 * W2 + 0.5 * L + rng.normal(size=n) + delta


for K in (1, 2):
    for delta in (0.0, 0.5, -0.5):
        m = panel_end(K, "continuous", lambda k, L, t, d=delta: dose(k, L, d)); lo = min(lo, m); hi = max(hi, m)
        print(K, "cont", f"shift {delta:+.1f}", round(m, 3))
print("end min", round(lo, 3), "max", round(hi, 3))

# Point share laws: equal10_share (binary) and equal10_dose, latent integrated by Gauss-Hermite.
C, M, MD, SD_A = -4.0, 8.0, 4.0, float(np.sqrt(0.09 + 0.36 + 0.64 + 1.0))
V = rng.normal(size=n)
x, wt = np.polynomial.hermite_e.hermegauss(40); wt = wt / wt.sum()
g = expit(0.3 * W1 + 0.6 * W2 + 0.8 * V)


def qbar(a):
    base = -0.4 + 0.8 * a + 0.5 * W1 + 0.3 * W2 + 0.5 * V + 0.8 * a * V
    return sum(wi * expit(base + (C + M * a) * xi) for xi, wi in zip(x, wt))


q1, q0 = qbar(1.0), qbar(0.0)
lo, hi = 1.0, 0.0


def show(name, value):
    global lo, hi
    lo = min(lo, value); hi = max(hi, value)
    print(f"point {name:28s} {value:.3f}")


print("point share law")
show("ey0", q0.mean()); show("ey1", q1.mean())
for share, cut in ((0.2, 0.8416), (0.5, 0.0), (0.8, -0.8416)):
    d = (W1 > cut).astype(float)
    show(f"rule share {share}", (d * q1 + (1 - d) * q0).mean())
for share, b in ((0.2, -1.45), (0.5, 0.0), (0.8, 1.45)):
    q = expit(b + 0.5 * W1)
    show(f"stochastic share {q.mean():.3f}", (q * q1 + (1 - q) * q0).mean())
for delta in (0.5, 1.0, 2.0):
    q = delta * g / (delta * g + 1 - g)
    show(f"ipsi {delta}", (q * q1 + (1 - q) * q0).mean())
for delta in (0.5, 2.0):
    q = delta * g if delta < 1 else 1 - (1 - g) / delta
    show(f"rr tilt {delta}", (q * q1 + (1 - q) * q0).mean())
mu = 0.3 * W1 + 0.6 * W2 + 0.8 * V
A = mu + rng.normal(size=n)


def qdose(a):
    base = -0.4 + 0.8 * a + 0.3 * a * V + 0.5 * W1 + 0.3 * W2 + 0.5 * V
    return sum(wi * expit(base + (C + MD * a / SD_A) * xi) for xi, wi in zip(x, wt))


for delta in (0.0, 0.5, -0.5):
    show(f"dose shift {delta:+.1f}", qdose(A + delta).mean())
print("point min", round(lo, 3), "max", round(hi, 3), "dose SD", round(SD_A, 3), "shift / SD", round(0.5 / SD_A, 3))
