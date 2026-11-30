"""Rev 2 check (M7): risks and cause incidences of the proposed panel hazards at every horizon and regimen."""
import numpy as np
from scipy.special import expit
rng = np.random.default_rng(7); n = 2_000_000
W1, W2 = rng.normal(size=n), rng.normal(size=n)
B = {1: 0.2, 2: -1.5, 3: -1.5}
def run(levels, plan):
    top = levels - 1; alive = np.ones(n); prev = np.zeros(n); out = []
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
plans = {
    "never": lambda k, L, t: np.zeros(n),
    "always": lambda k, L, t: np.full(n, float(t)),
    "first": lambda k, L, t: np.full(n, float(t) if k == 1 else 0.0),
    "middle": lambda k, L, t: np.full(n, float(t) / 2),
    "rule": lambda k, L, t: np.full(n, float(t)) if k == 1 else t * L,
    "stochastic": lambda k, L, t: t * (rng.uniform(size=n) < 0.7),
}
lo, hi = 1, 0
for levels in (2, 3):
    for name, p in plans.items():
        if name == "middle" and levels == 2: continue
        o = run(levels, p)
        vals = [v for t in o for v in t]; lo = min(lo, min(vals)); hi = max(hi, max(vals))
        print(levels, f"{name:10s}", " | ".join(f"h{h+1} risk {r:.3f} c1 {a:.3f} c2 {b:.3f}" for h, (r, a, b) in enumerate(o)))
print("min", round(lo, 3), "max", round(hi, 3))
