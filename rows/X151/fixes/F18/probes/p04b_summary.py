"""Read P04b's a9 (misspecified Q) beside P04's a8: per variant bias, SD, coverage, SE/SD and MSE.

R1v (calibrated SE only) keeps the raw estimate and scales its shipped SE by the replay ratio
(plug-in at α* over plug-in at the auto-bounded raw ĝ), as P04's reader does.
"""

import gzip
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    path = os.path.join(HERE, "p04_out", name)
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt") as f:
        return {int(r["rep"]): r for r in (json.loads(x) for x in f if x.strip())}


def main():
    from tests.studies import sparse_arm_support as s

    truth = s.inputs()["truths"]["scale_L0.0065_noid"]
    a9, a8 = load("a9.jsonl.gz" if os.path.exists(os.path.join(HERE, "p04_out", "a9.jsonl.gz")) else "a9.jsonl"), load("a8.jsonl.gz")
    reps = sorted(set(a9) & set(a8))
    print(f"P04b a9 (rigid Q without W0, D2's g, cross-fitted): {len(reps)} draws")
    for e in ("ey1", "ate"):
        t = truth[e]
        base = np.array([a8[r]["variants"]["raw"][e][0] for r in reps])
        print(f"\n{e}: truth {t:.4f}; a8 SD {base.std(ddof=1):.4f}")
        rows = {}
        for v in ("raw", "known", "o1k1", "o1k5"):
            x = np.array([a9[r]["variants"][v][e][:8] for r in reps], dtype=float)
            # shipped SE: the raw IC SE times the leverage factor's square root
            rows[v] = (x[:, 0], x[:, 1] * np.sqrt(x[:, 3]), x[:, 6], x[:, 7])
        for v in ("o1k1", "o1k5"):
            ratio = np.array([a9[r]["variants"][v]["cal"]["replay"][e] / a9[r]["replay"]["raw_bounded"][e]
                              for r in reps])
            est, se, lo, hi = rows["raw"]
            # R1v widens the shipped interval about the raw estimate by the replay ratio
            rows["R1v@" + v[2:]] = (est, se * ratio, est - (est - lo) * ratio, est + (hi - est) * ratio)
        mse_raw = np.mean((rows["raw"][0] - t) ** 2)
        for v, (est, se, lo, hi) in rows.items():
            sd = est.std(ddof=1)
            cov = np.mean((lo <= t) & (t <= hi))
            slope = np.polyfit(base, est, 1)[0]
            print(f"  {v:9s} bias {est.mean() - t:+.4f}  SD {sd:.4f}  SE/SD {se.mean() / sd:.3f}  "
                  f"coverage {cov:.3f}  MSE/raw {np.mean((est - t) ** 2) / mse_raw:.3f}  slope on a8 {slope:.3f}")
    tr = np.array([a9[r]["replay"]["true"]["ey1"] for r in reps])
    print(f"\nEY1 plug-in at the true g (a9's Q residuals) over raw SD: "
          f"{tr.mean() / np.array([a9[r]['variants']['raw']['ey1'][0] for r in reps]).std(ddof=1):.3f}")


if __name__ == "__main__":
    sys.exit(main())
