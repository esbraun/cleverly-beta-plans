"""X181 p01: every X181 plot and result.plot() on every result family of the plot-result matrix.

Per cell: outcome (draws / refusal type / crash), open-figure delta (a refusal must leave none,
a draw exactly one), rcParams and NumPy global RNG unchanged, warnings raised while plotting,
learner fit/predict calls made while plotting (a silent refit), and wall time.
Run from the cleverly-tmle root: .venv/bin/python <this file> > out.jsonl
"""
import json, sys, time, warnings, traceback
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

sys.path.insert(0, ".")
from tests.unit import test_plotting_result_matrix as M
import cleverly.plotting as P

CALLS = {"fit": 0}
for cls in (LinearRegression, LogisticRegression):
    orig = cls.fit
    def fit(self, *a, _orig=orig, **k):
        CALLS["fit"] += 1
        return _orig(self, *a, **k)
    cls.fit = fit

PLOTS = ["overlap", "weights", "balance", "learners", "calibration", "repeats", "bootstrap", "influence", "result.plot"]
only = sys.argv[1:]
for fam, make in M.FAMILIES.items():
    if only and fam not in only:
        continue
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res = make()
    except Exception as ex:
        print(json.dumps({"family": fam, "fit_error": f"{type(ex).__name__}: {ex}"[:300]}), flush=True)
        continue
    for plot in PLOTS:
        plt.close("all")
        rc = dict(matplotlib.rcParams)
        np.random.seed(7); st = np.random.get_state()
        before = set(plt.get_fignums()); CALLS["fit"] = 0
        rec = {"family": fam, "plot": plot}
        t0 = time.perf_counter()
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            try:
                fig = res.plot() if plot == "result.plot" else getattr(P, plot)(res)
                rec["outcome"] = "draws"
                rec["returns_figure"] = type(fig).__name__
            except Exception as ex:
                rec["outcome"] = type(ex).__name__
                rec["msg"] = str(ex)[:200]
                tb = traceback.extract_tb(ex.__traceback__)[-1]
                rec["where"] = f"{tb.filename.split('src/')[-1]}:{tb.lineno}"
        rec["secs"] = round(time.perf_counter() - t0, 3)
        rec["fits_during_plot"] = CALLS["fit"]
        rec["new_figs"] = len(set(plt.get_fignums()) - before)
        rec["rc_changed"] = [k for k, v in matplotlib.rcParams.items() if k in rc and rc[k] != v and k != "backend"][:5]
        s2 = np.random.get_state()
        rec["rng_moved"] = not (np.array_equal(st[1], s2[1]) and st[2] == s2[2])
        rec["warnings"] = sorted({f"{x.category.__name__}: {str(x.message)[:120]}" for x in w})
        print(json.dumps(rec), flush=True)
    plt.close("all")
