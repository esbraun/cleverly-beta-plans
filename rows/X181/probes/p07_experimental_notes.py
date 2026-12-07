"""X181 p07: on a fit whose estimates read experimental, does notes(fig) say so for each plot?

The plotting reference says the figure does not mark an experimental fit and that notes(fig) say
whether the estimate or its band is experimental. For every matrix family with an experimental
estimate, each X181 plot that draws: does any note contain 'experimental'?
"""
import sys, warnings
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, ".")
warnings.simplefilter("ignore")
from tests.unit import test_plotting_result_matrix as M
import cleverly.plotting as P

PLOTS = ["overlap", "weights", "balance", "learners", "calibration", "repeats", "bootstrap", "influence", "result.plot"]
for fam, make in M.FAMILIES.items():
    try:
        res = make(); fr = res.to_frame()
    except Exception:
        continue
    if "support" not in fr or not (fr["support"] == "experimental").any():
        continue
    first_exp = (fr["support"].iloc[0] == "experimental")
    row = []
    for p in PLOTS:
        plt.close("all")
        try:
            fig = res.plot() if p == "result.plot" else getattr(P, p)(res)
        except Exception:
            row.append(f"{p}:-"); continue
        said = any("experimental" in s.lower() for s in P.notes(fig))
        row.append(f"{p}:{'Y' if said else 'NO'}")
    print(f"{fam:42s} first_exp={first_exp!s:5s} " + " ".join(row), flush=True)
