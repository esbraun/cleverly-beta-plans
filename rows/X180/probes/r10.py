import sys, warnings, traceback; sys.path.insert(0,"."); warnings.simplefilter("ignore")
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from tests.unit import test_plotting_result_matrix as M
import cleverly.plotting as P
def tb(e):
    fr = traceback.extract_tb(e.__traceback__)[-1]; return f"{type(e).__name__}: {' '.join(str(e).split())[:200]} @{fr.filename.split('src/')[-1]}:{fr.lineno}"
for fam in ["time_to_event_ltmle","time_to_event_boundary_node_bootstrap","continuous_survival_bootstrap","dose_response","effect_curve","ltmle_repeats"]:
    r = M.FAMILIES[fam]()
    for kw in [dict(band="multiplier"), dict(band="bootstrap"), dict(band="none"), dict(band=False), dict(band="nonsense"), dict(regimens=["arm0"]), dict(regimens=["zzz"]), dict(labels={"arm0":"Control"}), dict(scale="mean"), dict(cause="x")]:
        before=set(plt.get_fignums())
        try:
            fig = P.curve(r, **kw)
            keys=[t.get_text() for ax in fig.axes if ax.get_legend() for t in ax.get_legend().texts]
            out = f"draws keys={keys} texts={[t.get_text() for t in fig.axes[0].texts][:6]} notes={[n[:70] for n in P.notes(fig)]}"
        except Exception as e: out = tb(e)
        left=len(set(plt.get_fignums())-before)
        print(f"{fam:38s} {str(kw):28s} {out[:330]} open={left}")
        plt.close("all")
