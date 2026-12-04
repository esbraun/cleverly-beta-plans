"""Review B2 probe: the two cumulative references on an LB3-type law (99th percentile of the
always regimen's cumulative weight about 80: beta_0 = -1.5, beta_1 = 1.2), else as
prototype-B/cum.py (its stat() unchanged; simulate() copied with beta_0 as a parameter).
Usage: probe_lb3.py reps draws seed out.npy
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype-B"))
import cum  # noqa: E402


def simulate(rng, n, T, b0, b1):
    L = rng.normal(size=n); Aprev = np.zeros(n)
    rows = []
    M = np.ones(n); S = np.ones(n); follow = np.ones(n, bool)
    for _ in range(T):
        s = cum.expit(b0 + b1 * L + 0.6 * Aprev)
        A = (rng.random(n) < s).astype(float)
        risk = follow.copy()
        rows.append((risk, s, A, M.copy(), S * s))
        follow = follow & (A == 1)
        M = np.where(follow, M / s, 0.0); S = S * s
        L = 0.5 * L + 0.7 * A + rng.normal(size=n); Aprev = A
    return rows


def main(reps, draws, seed, out):
    rng = np.random.default_rng(seed)
    ps = np.array([cum.stat(simulate(rng, 2000, 3, -1.5, 1.2), draws, rng) for _ in range(reps)])
    np.save(out, ps)
    for a in (0.05, 0.0125, 0.005, 0.0025):
        print(f"alpha {a}: chi {np.mean(ps[:, 0] < a):.5f} redraw {np.mean(ps[:, 1] <= a):.5f}"
              f" (se {np.sqrt(a * (1 - a) / reps):.5f})")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(int(a[0]), int(a[1]), int(a[2]), a[3])
