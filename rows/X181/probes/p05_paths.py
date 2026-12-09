"""X181 p05: path agreement for the diagnostic plots (C2, exact).

The same figure must come from: the fitted result; the result after save() then load(); a fit with
keep_learners=True against False; n_jobs=1 against n_jobs=2; the study API against the facade
(result.plot()). Figures are compared by a fingerprint of every drawn number and text.
"""
import sys, tempfile, os, warnings
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly, cleverly.plotting as P
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.learners import SuperLearner
from cleverly.datasets import make_binary_outcome

warnings.simplefilter("ignore")

def fingerprint(fig):
    out = []
    for ax in fig.axes:
        for l in ax.lines:
            out.append(("line", np.round(np.asarray(l.get_xydata(), float), 12).tobytes()))
        for c in ax.collections:
            out.append(("coll", np.round(np.asarray(c.get_offsets(), float), 12).tobytes()))
            for pth in c.get_paths()[:2000]:
                out.append(("path", np.round(pth.vertices, 12).tobytes()))
        for pch in ax.patches:
            out.append(("patch", np.round(np.asarray(pch.get_path().transformed(pch.get_patch_transform()).vertices), 12).tobytes()))
        out.append(("ticks", tuple(t.get_text() for t in ax.get_yticklabels()), tuple(t.get_text() for t in ax.get_xticklabels())))
        out.append(("texts", tuple(t.get_text() for t in ax.texts), ax.get_xlabel(), ax.get_ylabel(), ax.get_title(loc="left")))
    out.append(("ftexts", tuple(t.get_text() for t in fig.texts)))
    out.append(("notes", P.notes(fig)))
    return out

def diff(a, b):
    if len(a) != len(b):
        return f"lengths {len(a)} vs {len(b)}"
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return f"item {i} kind {x[0]}: {str(x)[:160]} | {str(y)[:160]}"
    return None

frame, _ = make_binary_outcome(n=1500, seed=4)
adj = [c for c in frame.columns if c.startswith("W")]
eff = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(adj))).identify(ATE())
sl = lambda: SuperLearner(library=[("lr", LogisticRegression(max_iter=1000)), ("lr_c", LogisticRegression(C=0.05, max_iter=1000))], task="classification", n_folds=3)
base = dict(outcome_learner=sl(), treatment_learner=sl(), n_folds=3, random_state=0)
PLOTS = ["overlap", "balance", "calibration", "influence", "learners", "repeats", "bootstrap", "result.plot"]

def figs(res):
    out = {}
    for p in PLOTS:
        plt.close("all")
        try:
            fig = res.plot() if p == "result.plot" else getattr(P, p)(res)
            out[p] = fingerprint(fig)
        except Exception as ex:
            out[p] = f"{type(ex).__name__}: {str(ex)[:100]}"
    return out

def compare(tag, A, B):
    for p in PLOTS:
        a, b = A[p], B[p]
        if isinstance(a, str) or isinstance(b, str):
            print(f"{tag:34s} {p:12s} {'same refusal' if a == b else f'DIFF: {a!s:.120} || {b!s:.120}'}")
            continue
        d = diff(a, b)
        print(f"{tag:34s} {p:12s} {'identical' if d is None else 'DIFF ' + d}")

r1 = eff.estimate(**base, repeats=2, n_bootstrap=30)
F1 = figs(r1)
with tempfile.TemporaryDirectory() as td:
    path = os.path.join(td, "r.cleverly")
    r1.save(path)
    r2 = cleverly.load(path)
    compare("save/load", F1, figs(r2))
compare("refit same seed", F1, figs(eff.estimate(**dict(base, outcome_learner=sl(), treatment_learner=sl()), repeats=2, n_bootstrap=30)))
compare("keep_learners=True", F1, figs(eff.estimate(**dict(base, outcome_learner=sl(), treatment_learner=sl()), repeats=2, n_bootstrap=30, keep_learners=True)))
compare("n_jobs=2", F1, figs(eff.estimate(**dict(base, outcome_learner=sl(), treatment_learner=sl()), repeats=2, n_bootstrap=30, n_jobs=2)))
