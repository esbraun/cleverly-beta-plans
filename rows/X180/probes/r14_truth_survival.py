"""X180 review: truth= on the survival view of a longitudinal curve."""
import sys, warnings; sys.path.insert(0,"."); warnings.simplefilter("ignore")
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from tests.unit import test_plotting_result_matrix as M
import cleverly.plotting as P
r = M.FAMILIES["time_to_event_ltmle"]()
for truth in [{"risk_regimen[arm1 @ t=1]": 0.08}, {"survival_regimen[arm1 @ t=1]": 0.92}]:
    try:
        fig = P.curve(r, scale="survival", truth=truth)
        tr=[(l.get_xdata().tolist(), np.round(np.asarray(l.get_ydata(),float),3).tolist()) for ax in fig.axes for l in ax.get_lines() if l.get_gid() and "truth" in l.get_gid()]
        print(truth, "-> drawn truth marks (x, y):", tr, "| survival estimate at t=1:", round(float(r.curve(scale='survival').psi.iloc[0]),3))
    except Exception as e: print(truth, "->", type(e).__name__, str(e)[:300])
    plt.close("all")
