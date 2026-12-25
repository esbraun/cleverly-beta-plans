"""Deterministic checks behind ../independent-plan-review.md. Needs numpy and scipy, draws nothing.

`python independent_plan_review.py` takes about ten seconds.
"""

import numpy as np
from scipy.special import expit
from scipy.stats import beta, binom, norm

Z = 2.5758


def cell_miss(r):
    """The plan's own section 5.3 approximation: SE-ratio miss plus exact coverage miss."""
    s = 1 / np.sqrt(2 * (r - 1))
    ratio = norm.cdf(np.log(0.93) / s + Z) + norm.cdf(-np.log(1.07) / s + Z)
    k = np.arange(r + 1)
    low = np.where(k > 0, beta.ppf(0.005, k, r - k + 1), 0)
    high = np.where(k < r, beta.ppf(0.995, k + 1, r - k), 1)
    kept = k[(low >= 0.92) & (high <= 0.98)]
    return ratio + binom.cdf(kept.min() - 1, r, 0.95) + binom.sf(kept.max(), r, 0.95)


def sizing():
    print("cells  R     joint pass  P(at most 3 misses in 256 trials)  summed misses")
    for cells in (400, 800):
        for r in (4400, 4800, 5200, 5600, 6000):
            miss = cell_miss(r)
            joint = (1 - miss) ** cells
            print(f"{cells:5d} {r:5d}  {joint:.4f}      {binom.cdf(3, 256, 1 - joint):.3f}"
                  f"                              {cells * miss:.4f}")


def clipping(points=1201, floor=0.01):
    """Law L-S: sum_t E[S0(t-1) (1 - p_t/b_t)] bounds the section 2 term for every hazard."""
    x = np.linspace(-9, 9, points)
    w1, w2 = np.meshgrid(x, x, indexing="ij")
    mass = norm.pdf(w1) * norm.pdf(w2) * (x[1] - x[0]) ** 2
    stay = 1 - expit(-2.5 + 0.4 * w1 + 0.6 * w2)
    print("law    arm visit  P(floor binds)  bound     bound / SE at 16,000")
    for law in ("trial", "observational"):
        for arm in (0, 1):
            g1 = np.full_like(w1, 0.5) if law == "trial" else expit(0.6 * w1 + 0.3 * w2)
            g = g1 if arm else 1 - g1
            hazard = [None] + [expit(-2 + 0.5 * arm - w1 + 2 * w2 + 0.1 * t) for t in range(1, 6)]
            alive = [np.ones_like(w1)]
            for t in range(1, 6):
                alive.append(alive[-1] * (1 - hazard[t]))
            for k in range(1, 6):
                bound = 0.0
                var = (mass * (alive[k] - (mass * alive[k]).sum()) ** 2).sum()
                for t in range(1, k + 1):
                    p = g * stay ** (t - 1)
                    b = np.maximum(p, floor)
                    bound += (mass * alive[t - 1] * (1 - p / b)).sum()
                    var += (mass * alive[t - 1] * (alive[k] / alive[t]) ** 2
                            * hazard[t] * (1 - hazard[t]) / b).sum()
                binds = (mass * (g * stay ** (k - 1) < floor)).sum()
                print(f"{law:13s} {arm}  {k}  {binds:.1e}  {bound:.1e}  "
                      f"{bound / np.sqrt(var / 16_000):.1e}")


def budget():
    """Core-hours of the section 5.1 table, one nuisance arm, before pilots and sizing."""
    waves = {
        "A": 3 * 10 + 2 * 10 + 2 * 40 + 10,
        "B": 7 * 15 + 3 * 2 * 20 + 2 * 20 + 2 * 20 + 4 * 25,
        "C": 2 * 20 + 2 * 60 + 180 + 2 * 90 + 3 * 50 + 7 * 40 + 4 * 20,
        "G51 configurations": 3 * 3 * 150,
        "G51 stress": 2 * 3 * 150,
        "G68": 1600,
    }
    rate = 29.59 / 1365.4  # section 5.4: USD per core-hour at six effective workers
    for name, hours in {**waves, "total": sum(waves.values())}.items():
        print(f"{name:20s} {hours:5d} h  USD {hours * rate:.0f}")


def controls():
    for shift in (1, 2):
        cover = norm.cdf(1.96 - shift) - norm.cdf(-1.96 - shift)
        hits = round(cover * 4800)
        print(f"endpoints moved {shift} SD: coverage {cover:.3f}, "
              f"99% upper end {beta.ppf(0.995, hits + 1, 4800 - hits):.3f}")


if __name__ == "__main__":
    for check in (sizing, clipping, budget, controls):
        print(f"\n== {check.__name__}")
        check()
