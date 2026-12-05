"""Review B1 probe: the prototype's two references on a heavier-weight law and at a deeper tail.

Reuses prototype-B/cum.py unchanged (same law family, oracle scores, always regimen, no floor).
Usage: probe_heavy.py reps n b draws
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype-B"))
import cum  # noqa: E402


def main(reps: int, n: int, b: float, draws: int) -> None:
    rng = np.random.default_rng(20261205)
    out = []
    w99 = []
    for _ in range(reps):
        parts = cum.simulate(rng, n, 3, b)
        risk, s, A, M, S = parts[-1]
        follow3 = risk & (A == 1)
        w = (1 / S)[follow3]
        if w.size:
            w99.append(np.quantile(w, 0.99))
        out.append(cum.stat(parts, draws, rng))
    ps = np.array(out)
    print(f"b={b} n={n} reps={reps} draws={draws}; median 99th pct of cumulative weight {np.median(w99):.1f}")
    for a in (0.05, 0.0125, 0.0025):
        se = np.sqrt(a * (1 - a) / reps)
        print(
            f"alpha {a}: chi-square {np.mean(ps[:, 0] < a):.4f}  redraw {np.mean(ps[:, 1] <= a):.4f}"
            f"  (MC se {se:.4f})"
        )


if __name__ == "__main__":
    reps, n, b, draws = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
    main(reps, n, b, draws)
