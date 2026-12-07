"""C7 and T13 across every family of the plot result matrix (run from the cleverly-tmle clone).

For each family: result.plot() when it has one, forest and curve. Records the outcome, the
figures left registered with pyplot beyond the one returned (0 expected when the call raises),
rcParams changes, learner fit calls made during the plot (a silent refit), and wall time.
"""
import sys, time, warnings, traceback, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import sklearn.base
sys.path.insert(0, ".")
from tests.unit import test_plotting_result_matrix as M
import cleverly.plotting as P

FITS = {"n": 0}
_orig = {}
def _count(cls):
    f = cls.fit
    def fit(self, *a, **k):
        FITS["n"] += 1
        return f(self, *a, **k)
    cls.fit = fit
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
for c in (LinearRegression, LogisticRegression, HistGradientBoostingClassifier, HistGradientBoostingRegressor):
    _count(c)
try:
    from cleverly.learners import GLM; _count(GLM)
except Exception: pass

def run(fn):
    figs0 = set(plt.get_fignums()); rc0 = dict(matplotlib.rcParams); FITS["n"] = 0
    t = time.perf_counter(); out = "draws"; fig = None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fig = fn()
        if not isinstance(fig, Figure): out = f"returned {type(fig).__name__}"
    except Exception as e:
        out = f"{type(e).__name__}: {' '.join(str(e).split()[:12])}"
        fr = traceback.extract_tb(e.__traceback__)[-1]; out += f" @{fr.filename.split('src/')[-1]}:{fr.lineno}"
    dt = time.perf_counter() - t
    new = set(plt.get_fignums()) - figs0
    extra = len(new) - (1 if (fig is not None and isinstance(fig, Figure) and fig.number in new) else 0)
    rc = [k for k, v in matplotlib.rcParams.items() if k in rc0 and str(rc0[k]) != str(v) and k != "backend"]
    fits = FITS["n"]; plt.close("all")
    return out, extra, rc, fits, dt

rows = []
for fam, make in M.FAMILIES.items():
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore"); r = make()
    except Exception as e:
        print(f"{fam}: FIT FAILED {type(e).__name__}: {str(e)[:100]}"); continue
    calls = {"forest": lambda: P.forest(r), "curve": lambda: P.curve(r)}
    if hasattr(r, "plot"): calls["result.plot"] = lambda: r.plot()
    for name, fn in calls.items():
        out, extra, rc, fits, dt = run(fn)
        flag = []
        if extra: flag.append(f"EXTRA_FIGS={extra}")
        if rc: flag.append(f"RC={rc[:4]}")
        if fits: flag.append(f"FITS={fits}")
        if dt > 5: flag.append(f"SLOW={dt:.1f}s")
        if "draws" != out and not out.startswith(("CapabilityError", "ValueError", "TypeError", "Refusal")): flag.append("CRASH?")
        rows.append(dict(family=fam, plot=name, outcome=out, extra=extra, rc=rc, fits=fits, secs=round(dt, 3)))
        print(f"{fam:45s} {name:12s} {out[:110]:110s} {' '.join(flag)}", flush=True)
json.dump(rows, open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/audit-X180/p01.json", "w"), indent=1)
