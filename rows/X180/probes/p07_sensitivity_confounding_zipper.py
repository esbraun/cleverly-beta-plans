"""T13 and C7 for sensitivity, confounding and zipper: state, refits, x order, degenerate grids.

Run from the cleverly-tmle clone."""
import warnings, traceback, time
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
from cleverly.datasets import make_linear_ate, make_missing_outcome
from cleverly.sensitivity import (marginal_sensitivity_bounds, contour_data, simulated_confounding,
                                  ConfounderStrengthGrid, missingness_tilt, robustness_value, benchmark)
from cleverly.estimators import TMLE
import cleverly.plotting as P
warnings.simplefilter("ignore")

FITS = {"n": 0}
for cls in (LinearRegression, LogisticRegression):
    orig = cls.fit
    def fit(self, X, y, sample_weight=None, _o=orig):
        FITS["n"] += 1
        return _o(self, X, y, sample_weight=sample_weight)
    cls.fit = fit

def ordered(fig):
    bad = []
    for ax in fig.axes:
        for ln in ax.get_lines():
            if ln.get_linestyle() in ("None", "", " ", "none"):
                continue
            x = np.asarray(ln.get_xdata(), float)
            if x.size >= 3 and np.all(np.isfinite(x)):
                d = np.diff(x)
                if not (np.all(d >= -1e-12) or np.all(d <= 1e-12)):
                    bad.append((ln.get_label()[:25], np.round(x, 3).tolist()[:8]))
    return bad

def run(label, fn):
    before = set(plt.get_fignums()); rc0 = {k: str(v) for k, v in plt.rcParams.items()}; FITS["n"] = 0
    t = time.perf_counter()
    try:
        fig = fn(); dt = time.perf_counter() - t
        extra = len(set(plt.get_fignums()) - before) - 1
        rc = [k for k, v in plt.rcParams.items() if rc0.get(k) != str(v) and k != "backend"]
        print(f"{label:48s} draws {dt:.2f}s fits={FITS['n']} extra_figs={extra} rc={rc[:3]} order={ordered(fig) or 'ok'}")
        print(f"{'':48s} notes: {[n[:90] for n in P.notes(fig)][:4]}")
    except Exception as ex:
        fr = traceback.extract_tb(ex.__traceback__)[-1]
        print(f"{label:48s} {type(ex).__name__}: {' '.join(str(ex).split())[:130]} @{fr.filename.split('src/')[-1].split('site-packages/')[-1]}:{fr.lineno} stray={len(set(plt.get_fignums()) - before)} fits={FITS['n']}")
    plt.close("all")

f, _ = make_linear_ate(n=400, seed=1)
d = PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4"))
L = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=0)
fit = CausalStudy(f, design=d).identify(ATE()).estimate(**L)

rng = np.random.default_rng(0); n = 600
import pandas as pd
w = rng.normal(size=n); a = rng.binomial(1, 1 / (1 + np.exp(-1.5 * w))); y = rng.binomial(1, 1 / (1 + np.exp(-(w + a - 0.5))))
bfit = TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), random_state=0).fit(
    pd.DataFrame({"W": w, "A": a, "Y": y}), outcome="Y", treatment="A", covariates=["W"]).single()

tc = bfit.diagnostics.truncation_curve()
run("truncation curve: sensitivity", lambda: P.sensitivity(tc))
run("truncation curve: .plot()", lambda: tc.plot())
run("MSB gamma unsorted (2,1,1.5): sensitivity", lambda: P.sensitivity(marginal_sensitivity_bounds(bfit, gamma=(2.0, 1.0, 1.5))))
run("MSB gamma single 1.0", lambda: P.sensitivity(marginal_sensitivity_bounds(bfit, gamma=(1.0,))))
run("MSB gamma huge 1e6", lambda: P.sensitivity(marginal_sensitivity_bounds(bfit, gamma=(1.0, 1e6))))
mf, _ = make_missing_outcome(n=400, seed=61)
mfit = CausalStudy(mf, design=PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2", "W3"], missingness="Delta")).identify(ATE()).estimate(**L)
run("missingness tilt default: sensitivity", lambda: P.sensitivity(missingness_tilt(mfit)))
run("missingness tilt gamma unsorted", lambda: P.sensitivity(missingness_tilt(mfit, gamma=(2.0, 0.5, 1.0, 0.25))))
run("missingness tilt gamma single", lambda: P.sensitivity(missingness_tilt(mfit, gamma=(1.0,))))
cd = contour_data(fit, "ate", grid_size=12, grid_bounds=(0.6, 0.6))
run("contour: confounding", lambda: P.confounding(cd))
run("contour + rv + benchmark", lambda: P.confounding(cd, robustness_value(fit, "ate"), benchmark(fit, ["W2"])))
run("contour grid_size=2", lambda: P.confounding(contour_data(fit, "ate", grid_size=2)))
run("contour grid_size=200", lambda: P.confounding(contour_data(fit, "ate", grid_size=200, grid_bounds=(0.6, 0.6))))
g = ConfounderStrengthGrid(treatment=(0.3, 0.0, 0.2, 0.1), outcome=(1.0, 0.0, 0.5))
sc = simulated_confounding(fit, "ate", grid=g, random_state=0)
run("simulated confounding unsorted grid", lambda: P.confounding(sc))
run("simulated confounding .plot()", lambda: sc.plot())
g1 = ConfounderStrengthGrid(treatment=(0.0,), outcome=(0.0, 0.5))
run("simulated confounding one treatment level", lambda: P.confounding(simulated_confounding(fit, "ate", grid=g1, random_state=0)))
ev = bfit.sensitivity.evalue()
run("evalue", lambda: P.confounding(ev))
run("evalue .plot()", lambda: ev.plot())
