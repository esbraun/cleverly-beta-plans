"""X170 p05: Monte Carlo smoke (C2 coverage alarm), 200 reps, n=1000, default cross-fit.

$PY p05_mc.py OUTDIR [REPS] [N]
Horizons 0.5,1,2 and restricted horizon 2 on law.py; truth by law.truth. Records per estimate:
bias, mean SE / empirical SD, Wald coverage, label counts. Alarm: coverage < 0.90 on a
supported estimate (200 reps: binomial SD about 0.015 at 0.95).
"""
import json
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from law import draw, truth

out = sys.argv[1]
REPS = int(sys.argv[2]) if len(sys.argv) > 2 else 200
N = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
H = (0.5, 1.0, 2.0)


def one(rep):
    from cleverly.survival import ContinuousSurvivalTMLE

    f = draw(N, seed=10_000 + rep)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = ContinuousSurvivalTMLE(H, restricted_horizons=(2.0,), random_state=rep).fit(
            f, time="time", event="event", treatment="A", baseline=["x1", "x2"])
    return {k: (v.psi, v.std_error, *v.ci, v.support.label) for k, v in r.items()}


def true_value(k, T):
    import re
    m = re.match(r"(cif|ate|rmtl|rmst|rr)_regimen\[(.*) @ t=([\d.]+)\]", k)
    kind, inner, t = m.group(1), m.group(2), float(m.group(3))
    parts = [p.strip() for p in inner.split(",")]
    if kind == "cif":
        return T[("risk", int(parts[0]), int(parts[1]), t)]
    if kind in ("ate", "rr"):
        j = int(parts[1])
        a, b = T[("risk", 1, j, t)], T[("risk", 0, j, t)]
        return a - b if kind == "ate" else a / b
    if kind == "rmtl":
        if "vs" in parts[0]:
            j = int(parts[1])
            return T[("rmtl", 1, j, t)] - T[("rmtl", 0, j, t)]
        return T[("rmtl", int(parts[0]), int(parts[1]), t)]
    if kind == "rmst":
        if "vs" in parts[0]:
            return -sum(T[("rmtl", 1, j, t)] - T[("rmtl", 0, j, t)] for j in (1, 2))
        a = int(parts[0])
        return t - sum(T[("rmtl", a, j, t)] for j in (1, 2))


if __name__ == "__main__":
    T = truth(H, (2.0,))
    with ProcessPoolExecutor(4) as ex:
        runs = list(ex.map(one, range(REPS)))
    summary = {}
    for k in runs[0]:
        psi = np.array([r[k][0] for r in runs]); se = np.array([r[k][1] for r in runs])
        lo = np.array([r[k][2] for r in runs]); hi = np.array([r[k][3] for r in runs])
        tv = true_value(k, T)
        labels = [r[k][4] for r in runs]
        summary[k] = {"truth": tv, "bias": float(psi.mean() - tv),
                      "bias_z": float((psi.mean() - tv) / (psi.std(ddof=1) / np.sqrt(REPS))),
                      "se_over_sd": float(se.mean() / psi.std(ddof=1)),
                      "coverage": float(np.mean((lo <= tv) & (tv <= hi))),
                      "supported_share": labels.count("supported") / REPS}
        print(k, {a: round(b, 4) for a, b in summary[k].items()}, flush=True)
    json.dump({"reps": REPS, "n": N, "summary": summary}, open(f"{out}/p05.json", "w"), indent=1)
