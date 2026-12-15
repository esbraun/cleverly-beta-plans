"""Read the MSM probe.  python read.py FILE.jsonl ...

Per interval and coefficient: coverage (95% Wald) of cur / wtd / os with MCSE, the paired
coverage differences wtd - cur and os - cur with paired MCSE (sd of the per-rep difference of
indicators / sqrt R), bias, sd / mean SE; then the decision rule (wtd - cur >= 0.02 anywhere).
"""
import json
import sys

import msm_core as C
import numpy as np

Z = 1.959963984540054
TERMS = ("intercept", "slope")
EST = ("cur", "wtd", "os")


def read(path):
    rows = [json.loads(x) for x in open(path)]
    R = len(rows)
    lines = [f"{path}: R = {R}"]
    gains = []
    for name, iv in C.INTERVALS.items():
        b0 = C.truth(iv)
        lines.append(f"  interval {name} {iv}: truth {b0[0]:.6f}, {b0[1]:.6f}")
        for t in range(2):
            cov, stat = {}, {}
            for e in EST:
                beta = np.array([r[name][e]["beta"][t] for r in rows])
                se = np.array([r[name][e]["se"][t] for r in rows])
                cov[e] = (np.abs(beta - b0[t]) <= Z * se).astype(float)
                stat[e] = (cov[e].mean(), np.sqrt(cov[e].mean() * (1 - cov[e].mean()) / R),
                           beta.mean() - b0[t], beta.std(ddof=1) / se.mean(), se.mean(), beta.std(ddof=1))
            s = " | ".join(f"{e} {stat[e][0]:.3f}({stat[e][1]:.3f}) bias {stat[e][2]:+.4f} sd/se {stat[e][3]:.2f}"
                           for e in EST)
            d = {}
            for e in ("wtd", "os"):
                x = cov[e] - cov["cur"]
                d[e] = (x.mean(), x.std(ddof=1) / np.sqrt(R))
            gains.append((name, TERMS[t], d["wtd"][0], d["wtd"][1]))
            lines.append(f"    {TERMS[t]:9s} {s}")
            lines.append(f"    {'':9s} paired wtd-cur {d['wtd'][0]:+.4f} ({d['wtd'][1]:.4f})  "
                         f"os-cur {d['os'][0]:+.4f} ({d['os'][1]:.4f})  "
                         f"[sd: cur {stat['cur'][5]:.4f} wtd {stat['wtd'][5]:.4f} os {stat['os'][5]:.4f}]")
        pin = np.array([r[name]["cur"]["pinned"] for r in rows])
        pm = np.array([r[name]["cur"]["pinned_mass"] for r in rows])
        sh = np.array([r[name]["cur"]["max_shift"] for r in rows])
        lines.append(f"    cur saturation: node cells pinned at the alpha bound: mean {pin.mean():.2e}, "
                     f"reps with any {np.mean(pin > 0):.3f}; mean quadrature mass per row at pinned nodes {pm.mean():.2e} (range length {iv[1]-iv[0]}); "
                     f"max |eps'H| at nodes: median {np.median(sh):.2f}, 90% {np.quantile(sh, .9):.2f}")
    best = max(gains, key=lambda g: g[2])
    lines.append(f"  largest wtd-cur gain: {best[0]} {best[1]} {best[2]:+.4f} ({best[3]:.4f}); "
                 f"decision threshold 0.02 -> {'MET' if best[2] >= 0.02 else 'not met'}")
    return "\n".join(lines)


if __name__ == "__main__":
    print("\n\n".join(read(p) for p in sys.argv[1:]))
