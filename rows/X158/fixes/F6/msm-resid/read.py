"""Read the MSM residual probe: Wald coverage of the weighted MSM with each residual.
python read.py FILE.jsonl [...]   (files of one mode and n)"""
import json
import sys

import msm_core_main as C
import numpy as np

Z = 1.959964
rows = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
R = len(rows)
print(f"{rows[0]['mode']} n = {rows[0]['n']}: R = {R}")
for iv_name, iv in C.INTERVALS.items():
    truth = C.truth(iv)
    print(f"  interval {iv_name} {iv}: truth {truth[0]:.6f}, {truth[1]:.6f}")
    for j, coef in enumerate(("intercept", "slope")):
        b = np.array([r[iv_name]["beta"][j] for r in rows])
        cov = {}
        for k in ("star", "init"):
            se = np.array([r[iv_name][k][j] for r in rows])
            cov[k] = (np.abs(b - truth[j]) <= Z * se).astype(float)
        bo = np.array([r[iv_name]["os_beta"][j] for r in rows]); so = np.array([r[iv_name]["os_se"][j] for r in rows])
        cov["os"] = (np.abs(bo - truth[j]) <= Z * so).astype(float)
        sd = b.std(ddof=1)
        mse = {k: np.mean([r[iv_name][k][j] for r in rows]) for k in ("star", "init")}
        d = cov["init"] - cov["star"]
        txt = " | ".join(f"{k} {v.mean():.3f}({v.std(ddof=1)/np.sqrt(R):.3f})" for k, v in cov.items())
        print(f"    {coef:9s} {txt} | paired init-star {d.mean():+.4f} ({d.std(ddof=1)/np.sqrt(R):.4f})"
              f" | bias {b.mean()-truth[j]:+.4f} sd/se star {sd/mse['star']:.3f} init {sd/mse['init']:.3f}")
