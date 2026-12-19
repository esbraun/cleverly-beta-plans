"""Read P04c: raw, R1v (α*) and R1s (level-only) intervals on the raw estimate, per arm and k_min.

Each calibrated interval is the shipped raw interval widened about the raw estimate by the replay
ratio (plug-in at the calibrated weights over plug-in at the auto-bounded raw ĝ, initial Q). It
keeps the raw count c, multiplier and df, which calibration would move slightly (a1: mean c 34.4
raw, 30.3 at α*; the multiplier by under 1%). Also: SE/SD by tertile of the dispersion of 1/ĝ
over R's treated rows, and the true-g plug-in over the SD.
"""

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
Z = 1.959964


def load(arm):
    path = os.path.join(HERE, "p04_out", f"p04c_{arm}.jsonl")
    with open(path) as f:
        return [json.loads(x) for x in f if x.strip()]


def main():
    from tests.studies import sparse_arm_support as s

    truth = s.inputs()["truths"]["scale_L0.0065_noid"]
    print("arm est | true-g/SD | raw SE/SD cov | R1v k1 | R1v k5 | R1s(raw shape) k1 | k5 | R1s(bounded shape) k1 | k5   (SE/SD cov)")
    tert = []
    for arm in ("a1", "a3", "a5", "a6", "a7", "a9", "a10"):
        try:
            recs = load(arm)
        except FileNotFoundError:
            continue
        disp = np.array([r["disp"] for r in recs])
        for e in ("ey1", "ate"):
            t = truth[e]
            x = np.array([r["raw"][e][:8] for r in recs], dtype=float)
            est, se, lo, hi = x[:, 0], x[:, 1] * np.sqrt(x[:, 3]), x[:, 6], x[:, 7]
            sd = est.std(ddof=1)
            base = np.array([r["replay"]["raw_bounded"][e] for r in recs])
            tr = np.array([r["replay"]["true"][e] for r in recs])
            cells = [f"{tr.mean() / (x[:, 1].std() * 0 + sd):.3f}", f"{se.mean() / sd:.3f} {np.mean((lo <= t) & (t <= hi)):.3f}"]
            for key in ("a1", "a5", "s1", "s5", "b1", "b5"):
                ratio = np.array([r["replay"][key][e] for r in recs]) / base
                vlo, vhi = est - (est - lo) * ratio, est + (hi - est) * ratio
                cells.append(f"{(se * ratio).mean() / sd:.3f} {np.mean((vlo <= t) & (t <= vhi)):.3f}")
                if e == "ey1" and arm in ("a1", "a7", "a9"):
                    for q, sel in enumerate(np.array_split(np.argsort(disp), 3)):
                        tert.append(f"{arm} {key} disp tertile {q + 1} (mean {disp[sel].mean():.3f}): "
                                    f"SE/SD {(se[sel] * ratio[sel]).mean() / est[sel].std(ddof=1):.3f}")
            print(f"{arm} {e:3s} | " + " | ".join(cells))
    print()
    print("\n".join(tert))
    print()
    for arm in ("a1", "a7", "a10"):
        try:
            recs = load(arm)
        except FileNotFoundError:
            continue
        for e in ("ey1", "ate"):
            for k in ("1", "5"):
                r = np.array([x["replay"]["b" + k][e] / x["replay"]["a" + k][e] for x in recs])
                print(f"{arm} {e} k_min {k}: R1s over R1v replay, mean {r.mean():.4f} "
                      f"(SE {r.std(ddof=1) / np.sqrt(len(r)):.4f}, {len(r)} draws)")
    print()
    for arm in ("a1", "a5", "a7", "a9", "a10"):
        try:
            recs = load(arm)
        except FileNotFoundError:
            continue
        for key in ("a5", "s5", "b5"):
            v = np.array([r[f"max_w_x_auto_{key}"] for r in recs])
            q = np.percentile(v, [50, 90, 99])
            print(f"{arm} {key}: max arm-1 weight x auto bound, 50/90/99th {q[0]:.2f} / {q[1]:.2f} / {q[2]:.2f}")


if __name__ == "__main__":
    sys.exit(main())
