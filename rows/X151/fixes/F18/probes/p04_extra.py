"""P04 follow-up readings (no new fits): P8 at k_min = 5 and the rigid-Q check behind P3(i).

Reads `p04_out/*.jsonl.gz`. Prints, per arm and estimand, the raw estimator's bias and SD, and
for each calibrated variant its SD and MSE over raw; then, on a6 and a1, the mean plug-in SE at
the true g (the probe's replay, with the arm's own Q residuals) over the arm's Monte Carlo SD.
Run from a cleverly-tmle checkout on PYTHONPATH (for the scale cell's truth).
"""

import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def load(arm):
    out = {}
    with gzip.open(os.path.join(HERE, "p04_out", f"{arm}.jsonl.gz"), "rt") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                out[int(r["rep"])] = r
    return out


def main():
    from tests.studies import sparse_arm_support as s

    truth = s.inputs()["truths"]["scale_L0.0065_noid"]
    R = {a: load(a) for a in ("a1", "a3", "a5", "a6", "a7", "a8", "a10")}

    def col(a, v, e, reps, k=0):
        return np.array([R[a][r]["variants"][v][e][k] for r in reps])

    print("P8 by variant (SD and MSE over raw, same draws)")
    for a in ("a1", "a3", "a5", "a6", "a7", "a10"):
        reps = sorted(R[a])
        for e in ("ey1", "ate"):
            raw = col(a, "raw", e, reps)
            out = [f"{a} {e} raw bias {raw.mean() - truth[e]:+.4f} sd {raw.std(ddof=1):.4f}"]
            for v in ("o1k1", "o1k5", "unc", "o2k1"):
                if v in R[a][reps[0]]["variants"]:
                    x = col(a, v, e, reps)
                    sd = x.std(ddof=1) / raw.std(ddof=1)
                    mse = np.mean((x - truth[e]) ** 2) / np.mean((raw - truth[e]) ** 2)
                    out.append(f"{v} sd {sd:.3f} mse {mse:.3f}")
            print("; ".join(out))
    print()
    print("Rigid-Q check: plug-in SE at the true g (own Q residuals) over the arm's SD")
    for a in ("a6", "a1"):
        reps = sorted(R[a])
        for e in ("ey1", "ate"):
            est = col(a, "raw", e, reps)
            true_se = np.array([R[a][r]["replay"]["true"][e] for r in reps])
            raw_se = col(a, "raw", e, reps, k=1)
            sd = est.std(ddof=1)
            print(f"{a} {e}: SD {sd:.4f}; true-g plug-in SE/SD {true_se.mean() / sd:.3f}; "
                  f"raw IC SE/SD {raw_se.mean() / sd:.3f}")


if __name__ == "__main__":
    sys.exit(main())
