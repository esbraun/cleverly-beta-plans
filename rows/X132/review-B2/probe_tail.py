"""Review B2 probe: the independent-increment redraw and the chi-square at the family tail.

Reuses prototype-B/cum.py unchanged (oracle scores, always regimen, three nodes). Saves the
per-data-set p-values so rates can be read at any alpha.
Usage: probe_tail.py reps n b draws seed out.npy
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype-B"))
import cum  # noqa: E402


def main(reps: int, n: int, b: float, draws: int, seed: int, out: str) -> None:
    rng = np.random.default_rng(seed)
    ps = np.array([cum.stat(cum.simulate(rng, n, 3, b), draws, rng) for _ in range(reps)])
    np.save(out, ps)
    for a in (0.05, 0.0125, 0.005, 0.0025):
        print(f"alpha {a}: chi {np.mean(ps[:, 0] < a):.5f} redraw {np.mean(ps[:, 1] <= a):.5f}"
              f" (se {np.sqrt(a * (1 - a) / reps):.5f})")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(int(a[0]), int(a[1]), float(a[2]), int(a[3]), int(a[4]), a[5])
