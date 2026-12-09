"""T15: assess_score against closed forms. tau(W1) = 1 + W1, W1 ~ U(-1, 1).

score          risk difference E[s^2] - 2E[s tau] + ATE^2   intercept  slope
T = 1 + W1     -1/3                                          0          1
H = 2(1 + W1)  E[4t^2] - 4E[t^2] + 1 = 1                    0          0.5
R ~ U(0,1)     1/3 - 1 + 1 = 1/3                             1          0
Replications report mean z and coverage of the 0.95 interval (k=3 limits printed).

Usage: python p18_assess_score.py [R]   (default 60)
"""
import sys
import warnings
from multiprocessing import Pool

import numpy as np

R = int(sys.argv[1]) if len(sys.argv) > 1 else 60
TRUTH = {"T": (-1 / 3, 0.0, 1.0), "H": (1.0, 0.0, 0.5), "R": (1 / 3, 1.0, 0.0)}


def one(rep):
    warnings.filterwarnings("ignore")
    from _tc import FIT, effect_of, tc_frame
    f = tc_frame(2000, 500 + rep)
    f["T"] = 1 + f.W1
    f["H"] = 2 * (1 + f.W1)
    out = []
    for col, cf in (("T", ["W1"]), ("H", ["W1"]), ("R", ["R"])):
        t = effect_of(f).assess_score(col, computed_from=cf, score_kind="external", **FIT).to_frame()
        for i, truth in enumerate(TRUTH[col]):
            row = t.iloc[i]
            se = row["std_err"]
            out.append((col, row["estimand"], row["psi"], (row["psi"] - truth) / se,
                        row["ci_lower"] <= truth <= row["ci_upper"], row["support"]))
    return out


if __name__ == "__main__":
    with Pool(3) as pool:
        res = [x for rep in pool.map(one, range(R)) for x in rep]
    import pandas as pd
    d = pd.DataFrame(res, columns=["score", "estimand", "estimate", "z", "covered", "status"])
    g = d.groupby(["score", "estimand"], sort=False).agg(mean=("estimate", "mean"), z_mean=("z", "mean"),
                                                         z_sd=("z", "std"), coverage=("covered", "mean"))
    print(f"R={R}; k=3 limits: z_mean +-{3/np.sqrt(R):.2f}, coverage 0.95 +-{3*np.sqrt(.0475/R):.3f}")
    print(g.round(3).to_string())
    print("columns:", d.columns.tolist())
