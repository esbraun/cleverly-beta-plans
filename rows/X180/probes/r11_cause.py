"""X180 review: cause= on a single-cause longitudinal fit is not checked and labels the figure."""
import sys, warnings, traceback; sys.path.insert(0,"."); warnings.simplefilter("ignore")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from tests.unit import test_plotting_result_matrix as M
import cleverly.plotting as P
r = M.FAMILIES["time_to_event_ltmle"]()
for kw in [dict(cause="relapse"), dict(cause="relapse", scale="survival"), dict(cause="relapse", measure="rmtl"), dict(labels={"nope": "X"})]:
    try:
        fig = P.curve(r, **kw)
        print(kw, "draws:", [t.get_text() for ax in fig.axes for t in ax.texts if len(t.get_text())>3][:3], "| notes mention cause:", any("relapse" in n for n in P.notes(fig)))
    except Exception as e: print(kw, type(e).__name__, str(e)[:200])
    plt.close("all")
try: r.curve(scale="risk", cause="relapse"); print("result.curve accepts cause")
except Exception as e: print("result.curve:", type(e).__name__, str(e)[:200])
