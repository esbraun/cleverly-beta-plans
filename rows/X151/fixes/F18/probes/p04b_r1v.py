"""R1v (calibrated SE, raw estimate) against R1 on every P04 arm and P04b's a9: SE/SD, coverage, MSE.

R1v's interval is the shipped raw interval widened about the raw estimate by the replay ratio
(plug-in at α* over plug-in at the auto-bounded raw ĝ), per draw.
"""

import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def load(arm):
    for name in (f"{arm}.jsonl.gz", f"{arm}.jsonl"):
        path = os.path.join(HERE, "p04_out", name)
        if os.path.exists(path):
            op = gzip.open if name.endswith(".gz") else open
            with op(path, "rt") as f:
                return {int(r["rep"]): r for r in (json.loads(x) for x in f if x.strip())}
    raise FileNotFoundError(arm)


def main():
    from tests.studies import sparse_arm_support as s

    truth = s.inputs()["truths"]["scale_L0.0065_noid"]
    print("arm variant est | raw: SE/SD cov | R1: SE/SD cov MSE/raw | R1v: SE/SD cov MSE/raw")
    for arm, vs in (("a1", ("o1k1", "o1k5")), ("a3", ("o1k1",)), ("a5", ("o1k1", "o1k5")),
                    ("a6", ("o1k1",)), ("a7", ("o1k1", "o1k5")), ("a9", ("o1k1", "o1k5")),
                    ("a10", ("o1k1", "o1k5"))):
        R = load(arm)
        reps = sorted(R)
        for v in vs:
            for e in ("ey1", "ate"):
                t = truth[e]

                def get(var):
                    x = np.array([R[r]["variants"][var][e][:8] for r in reps], dtype=float)
                    return x[:, 0], x[:, 1] * np.sqrt(x[:, 3]), x[:, 6], x[:, 7]

                est, se, lo, hi = get("raw")
                ratio = np.array([R[r]["variants"][v]["cal"]["replay"][e] / R[r]["replay"]["raw_bounded"][e]
                                  for r in reps])
                c_est, c_se, c_lo, c_hi = get(v)
                v_lo, v_hi = est - (est - lo) * ratio, est + (hi - est) * ratio
                sd, csd = est.std(ddof=1), c_est.std(ddof=1)
                mse = np.mean((est - t) ** 2)
                print(f"{arm:3s} {v} {e:3s} | {se.mean() / sd:.3f} {np.mean((lo <= t) & (t <= hi)):.3f} | "
                      f"{c_se.mean() / csd:.3f} {np.mean((c_lo <= t) & (t <= c_hi)):.3f} "
                      f"{np.mean((c_est - t) ** 2) / mse:.3f} | "
                      f"{(se * ratio).mean() / sd:.3f} {np.mean((v_lo <= t) & (t <= v_hi)):.3f} 1.000")


if __name__ == "__main__":
    sys.exit(main())
