"""Review B2 probe: can raising beta_1 alone give LB3's 99th percentile of the always
regimen's cumulative weight above 50? The prototype's law (prototype-B/cum.py, beta_0 = -0.3),
median over 50 data sets at n = 2000 of the 99th percentile of 1/S on node-3 followers;
then the same with beta_0 lowered.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype-B"))
import cum  # noqa: E402


def p99(b0: float, b1: float, rng: np.random.Generator) -> float:
    out = []
    for _ in range(50):
        L = rng.normal(size=2000); Ap = np.zeros(2000); S = np.ones(2000); f = np.ones(2000, bool)
        for _t in range(3):
            s = cum.expit(b0 + b1 * L + 0.6 * Ap)
            A = rng.random(2000) < s
            S = S * s; f = f & A
            L = 0.5 * L + 0.7 * A + rng.normal(size=2000); Ap = A
        out.append(np.quantile((1 / S)[f], 0.99))
    return float(np.median(out))


rng = np.random.default_rng(3)
for b1 in (0.6, 1.2, 1.8, 2.5, 3.5, 5.0):
    print(f"beta_0 -0.3, beta_1 {b1}: {p99(-0.3, b1, rng):.1f}")
for b0 in (-1.0, -1.5, -2.0):
    print(f"beta_0 {b0}, beta_1 1.2: {p99(b0, 1.2, rng):.1f}")
