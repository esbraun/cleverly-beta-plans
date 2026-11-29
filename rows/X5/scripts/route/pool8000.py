"""Pool the S n = 8000 study-arm rows of route_state.json (1,000 fresh draws, x5s-route-n8000)
with the earlier 1,000 n = 8000 draws of ../plan/s8000_state.json (weighted submodel, study
learners), by inverse variance for the SE ratio and by counts for coverage. Writes
route_state_pooled.json, in which S8000/study holds 2,000 draws and S8000/param the fresh 1,000."""
import json

import numpy as np

st = json.load(open("route_state.json"))
old = json.load(open("../plan/s8000_state.json"))
for row in st["study"]:
    if row[0] == "S8000" and row[1] in old:
        o = old[row[1]]
        so = o["bootstrap_sd"] * np.sqrt(o["draws"] / 4000)  # scaled to 4,000 draws
        w1, w2 = 1 / row[4] ** 2, 1 / so ** 2
        se = (w1 * row[2] + w2 * o["se_ratio"]) / (w1 + w2)
        n = row[5] + o["draws"]
        cov = (row[5] * row[3] + o["draws"] * o["coverage"]) / n
        print(f"{row[1]:8s} fresh {row[2]:.3f}/{row[3]:.3f}  earlier {o['se_ratio']:.3f}/{o['coverage']:.3f}"
              f"  pooled {se:.3f}/{cov:.3f}")
        row[2], row[3], row[5] = float(se), float(cov), n  # row[4] stays the 4,000-draw SD
json.dump(st, open("route_state_pooled.json", "w"), indent=1)
