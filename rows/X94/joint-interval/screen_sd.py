"""S-d exploration screen (plan-d section 5): JI, JS, JS0 on a fresh exploration stream.

Not S-d's stream: draws use sample seed 7_740_000 + rep and fit seed 7_741_000 + rep.
Usage: python screen_sd.py REP   (prints one JSON line per arm)
"""
import sys, json, time, warnings
import numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
warnings.simplefilter("ignore")
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, PolynomialFeatures, StandardScaler
import cleverly.longitudinal.joint as joint_module
from cleverly.learners.torch import TDTransformer
from cleverly.longitudinal import LTMLE
from tests.studies import deep_ltmle_crossfit as study
from tests.studies.fractional_glm import QuasiBinomialGLM

rep = int(sys.argv[1])
frame = study.sample(study.PRIMARY_N, 7_740_000 + rep)
seed = 7_741_000 + rep
data = frame.drop(columns=[*study.TRUE_G, *study.WRONG_G, *study.RETENTION])
law, noise = study.law_q(frame)


def node_and_baseline(x):
    """The baseline W1..W3 and the node's own covariate L_t: the history's first three and last
    columns (`LongitudinalData.history_names`)."""
    return x[:, [0, 1, 2, -1]]


def poly2(select=True):
    steps = [FunctionTransformer(node_and_baseline)] if select else []
    return make_pipeline(*steps, PolynomialFeatures(2, include_bias=False), StandardScaler(), QuasiBinomialGLM())


LIBRARIES = {
    "poly2": lambda: poly2(True),          # S: degree 2 in (W, L_t), the declared library
    "poly2hist": lambda: poly2(False),     # degree 2 in the whole history (overfits late nodes)
    "main": lambda: QuasiBinomialGLM(),    # main terms in the whole history (JSm)
}


def fit(initial, grid=None, library="poly2"):
    make = LIBRARIES[library]
    kw = dict(outcome_learner=make(), pseudo_learner=make()) if initial == "stack" else {}
    est = LTMLE(study.REGIMENS, reference=study.REFERENCE, horizons=study.HORIZONS,
                n_folds=study.N_FOLDS, joint_learner=TDTransformer.full_path_ensemble(),
                joint_initial=initial, random_state=seed, **kw)
    old = joint_module.STACK_GRID
    if grid is not None:
        joint_module.STACK_GRID = grid
    try:
        return est.fit(data, **study.COLUMNS)
    finally:
        joint_module.STACK_GRID = old


def report(label, res, secs):
    labels = [r for r in study.REGIMENS]
    out = {"rep": rep, "arm": label, "secs": round(secs, 1)}
    for name, e in study.TARGETS.items():
        out[name] = [round(float(res.estimates[e].psi - study.TRUTH[e]), 5), round(float(res.estimates[e].std_error), 5)]
    j = res.repeats[0].joint
    rmse = {}
    for r, lab in enumerate(labels):
        for h, hor in enumerate(study.HORIZONS):
            init = j.stitched[(lab, hor)].initial
            row = []
            for t in range(1, hor + 1):
                d = (init[t] - law[r, h, :, t - 1]) ** 2 - noise[r, h, :, t - 1]
                row.append(round(float(np.sqrt(max(np.nanmean(d), 0))), 4) if np.isfinite(d).any() else None)
            rmse[f"{lab}_h{hor}"] = row
    out["q_rmse"] = rmse
    out["weights"] = {f"{k[0]}_h{k[1]}": v.weights for k, v in j.stacks.items()}
    print(json.dumps(out), flush=True)


with study.shared_networks():
    t0 = time.time()
    report("JI", fit("network"), time.time() - t0)
    for library in LIBRARIES:
        for label, grid in (("JS", None), ("JS0", np.array([0.0]))):
            t0 = time.time()
            report(f"{label}:{library}", fit("stack", grid, library), time.time() - t0)
