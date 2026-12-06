"""C4 and C7 on the X151 surface.

C4: each refused composition must refuse before any learner fit, and planned_fits must raise the
same refusal. A counting learner records fits. C7: a fit, summary(), to_frame() and plot() on each
design must leave NumPy's global RNG, the warning filters, matplotlib rcParams and the open-figure
list as they were."""
import warnings
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.linalg import hadamard
from sklearn.base import BaseEstimator, ClassifierMixin, clone
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly import ATE, CausalStudy, PointTreatment, CaseControl, ReplicateDesign
from cleverly.datasets import make_binary_outcome

FITS = [0]
class Counting(BaseEstimator, ClassifierMixin):
    def __init__(self, max_iter=1000):
        self.max_iter = max_iter
    def fit(self, X, y, sample_weight=None):
        FITS[0] += 1
        self.m_ = LogisticRegression(max_iter=self.max_iter).fit(X, y, sample_weight=sample_weight)
        self.classes_ = self.m_.classes_
        return self
    def predict_proba(self, X):
        return self.m_.predict_proba(X)
    def predict(self, X):
        return self.m_.predict(X)

base, _ = make_binary_outcome(n=800, seed=3)
rng = np.random.default_rng(3)
ADJ = ("W1", "W2", "W3")

def two_phase():
    g = base.copy(); g["pi"] = np.where(g.Y == 1, 0.8, 0.3); g["C"] = (rng.random(len(g)) < g.pi).astype(float)
    g.loc[g.C == 0, "W3"] = np.nan
    return g, dict(phase_two="C", phase_one=("W1", "W2", "Y", "A"), sampling_probability="pi")

psu = np.arange(800) % 32
H = hadamard(32)[:, 1:17][:, psu // 2].T > 0
def replicate():
    g = base.copy(); g["w"] = 1.0; g["psu"] = psu; g["st"] = psu // 2; cols = []
    for r in range(32):
        g[f"r{r}"] = np.where((psu % 2 == 0) == H[:, r], 2.0, 0.0); cols.append(f"r{r}")
    return g, dict(weights="w", cluster="psu", replicates=ReplicateDesign(columns=tuple(cols), type="BRR", strata="st", degf=16))

def clustered():
    g = base.copy(); g["cl"] = np.arange(800) % 50; return g, dict(cluster="cl")
def weighted():
    g = base.copy(); g["w"] = rng.uniform(0.5, 2, 800); return g, dict(weights="w")
def case_control():
    return base.copy(), dict(case_control=CaseControl(prevalence=0.3))

REFUSED = [
    ("two-phase + replicates", lambda: (lambda g, d: (g.assign(w=1.0, psu=psu, st=psu // 2, **{f"r{r}": replicate()[0][f"r{r}"] for r in range(32)}), {**d, "weights": "w", "replicates": replicate()[1]["replicates"]}))(*two_phase()), {}),
    ("case-control + replicates", lambda: (lambda g, d: (g, {"weights": "w", "replicates": d["replicates"], "case_control": CaseControl(prevalence=0.3)}))(*replicate()), {}),
    ("case-control + cluster", lambda: (lambda g, d: (g, {**d, "case_control": CaseControl(prevalence=0.3)}))(*clustered()), {}),
    ("replicates + n_bootstrap", replicate, {"n_bootstrap": 20}),
    ("replicates + cv_evaluation", replicate, {"cv_evaluation": True, "cross_fit": True}),
    ("replicates refit + cross_fit", replicate, {"replicate_variance": "refit", "cross_fit": True}),
    ("cluster + jackknife below floor", lambda: (lambda g: (g.assign(cl=np.arange(800) % 8), {"cluster": "cl"}))(base.copy()), {"cluster_variance": "jackknife"}),
    ("case-control + ATT", case_control, {"_estimand": "att"}),
    ("two-phase + ATT", two_phase, {"_estimand": "att"}),
]

def call(frame, design, kw, plan):
    kw = dict(kw); est = {"att": cleverly.ATT()}.get(kw.pop("_estimand", None), ATE())
    if "replicate_variance" in kw or "cluster_variance" in kw:
        inf = {k: kw.pop(k) for k in ("replicate_variance", "cluster_variance") if k in kw}
        kw.update(inf)
    st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ, **design))
    args = dict(outcome_learner=Counting(), treatment_learner=Counting(), random_state=0, **kw)
    args.setdefault("cross_fit", False)
    if "phase_two" in design:
        args["sampling_learner"] = Counting()
    return st.planned_fits(est, **args) if plan else st.estimate(est, **args)

print("== C4 refusal timing and planned_fits agreement")
for name, make, kw in REFUSED:
    frame, design = make()
    out = []
    for plan in (True, False):
        FITS[0] = 0
        try:
            call(frame, design, kw, plan)
            out.append(("FIT", "", 0))
        except cleverly.CleverlyError as ex:
            out.append((type(ex).__name__, str(ex).splitlines()[0][:110], FITS[0]))
        except Exception as ex:
            out.append(("RAW " + type(ex).__name__, str(ex).splitlines()[0][:110], FITS[0]))
    (pt, pm, _), (et, em, ef) = out
    flag = "" if (pt == et and et != "FIT" and ef == 0) else "  <-- CHECK"
    print(f"{name:34s} plan={pt} estimate={et} fits_before_refusal={ef}{flag}\n    plan: {pm}\n    est:  {em}")

print("\n== C7 global state after fit, summary, to_frame, plot")
for name, make in (("weights", weighted), ("cluster", clustered), ("two-phase", two_phase), ("case-control", case_control), ("replicates", replicate)):
    frame, design = make()
    np.random.seed(123); before_rng = np.random.get_state()[1].copy(); pos = np.random.get_state()[2]
    filters = list(warnings.filters); rc = dict(matplotlib.rcParams); figs = plt.get_fignums()
    try:
        st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ, **design))
        args = dict(outcome_learner=Counting(), treatment_learner=Counting(), cross_fit=False, random_state=0)
        if "phase_two" in design:
            args["sampling_learner"] = Counting()
        r = st.estimate(ATE(), **args)
        r.summary(); r.to_frame()
        try:
            fig = r.plot(); plt.close("all") if False else None
        except Exception as ex:
            print(f"  {name}: plot raised {type(ex).__name__}: {str(ex)[:120]}")
        state = np.random.get_state()
        diffs = []
        if not (np.array_equal(state[1], before_rng) and state[2] == pos): diffs.append("numpy global RNG moved")
        if list(warnings.filters) != filters: diffs.append(f"warning filters changed ({len(filters)} -> {len(warnings.filters)})")
        changed = [k for k, v in matplotlib.rcParams.items() if k in rc and rc[k] != v and k != "backend"]
        if changed: diffs.append(f"rcParams changed {changed[:5]}")
        newfigs = set(plt.get_fignums()) - set(figs)
        if newfigs: diffs.append(f"{len(newfigs)} figure(s) left registered with pyplot")
        e = r["ate"]
        print(f"{name:14s} psi {e.psi:.4f} se {e.std_error:.4f} {e.support.label:13s} {'; '.join(diffs) or 'state unchanged'}")
    except Exception as ex:
        print(f"{name:14s} RAISED {type(ex).__name__}: {str(ex).splitlines()[0][:150]}")
    plt.close("all")
