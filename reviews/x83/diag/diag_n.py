"""X83 diag: paired arms on fresh draws (label x83_diag)."""
import argparse, time, warnings, sys
from multiprocessing import Pool
import numpy as np, pandas as pd

def learners(kind):
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import SplineTransformer
    from tests.studies import canonical_drtmle as canonical
    def sq(k): return make_pipeline(SplineTransformer(n_knots=k, degree=3), LinearRegression())
    def sg(k): return make_pipeline(SplineTransformer(n_knots=k, degree=3), LogisticRegression(C=1e4, max_iter=2000))
    glm = (LinearRegression(), canonical.ColumnLogistic())
    if kind == "glm": return glm
    if kind.startswith("spline"):
        k = int(kind[6:]); return sq(k), sg(k)
    if kind.startswith("sqglm"):   # spline qr, glm gr
        k = int(kind[5:]); return sq(k), glm[1]
    if kind.startswith("glmsg"):   # glm qr, spline gr
        k = int(kind[5:]); return glm[0], sg(k)
    raise KeyError(kind)

ARMS = {
    "a_spline5_fw": ("spline5", "foldwise"),
    "b_spline5_pool": ("spline5", "pooled"),
    "c_glm_fw": ("glm", "foldwise"),
    "d_spline12_fw": ("spline12", "foldwise"),
    "e_sqglm5_fw": ("sqglm5", "foldwise"),
    "f_glmsg5_fw": ("glmsg5", "foldwise"),
    "g_glm_pool": ("glm", "pooled"),
}

def fit(frame, kind, rc):
    from tests.studies import canonical_drtmle as canonical
    from tests.studies import drtmle_foldwise as s
    outcome, treatment = canonical._learners("treatment_correct")
    ro, rt = learners(kind)
    assignment = frame["fold"].to_numpy(dtype=np.int64)
    est = canonical.FixedFoldDRTMLE(assignment, outcome_learner=outcome, treatment_learner=treatment,
        reduced_outcome_learner=ro, reduced_treatment_learner=rt, cross_fit=True, n_folds=10,
        stratify_folds=canonical.STRATIFY_FOLDS, estimands=s.ESTIMANDS, simultaneous=False,
        g_bounds=canonical.G_BOUNDS, max_outer=canonical.MAX_OUTER, max_iter=100, tol=1e-10,
        random_state=0, guard=tuple(canonical.CONFIGURATION["guard"]), reduction="univariate",
        reduced_crossfit=rc, update_order="drtmle")
    res = est.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2", "W12"]).single()
    raw = np.asarray(res.repeats[0].nuisance.propensity.values, dtype=float)
    if not np.array_equal(raw, res.repeats[0].nuisance.bounded_propensity(canonical.G_BOUNDS)):
        raise RuntimeError("bound active")
    return res

def job(key):
    warnings.simplefilter("ignore")
    from tests.studies import drtmle_foldwise as s
    from tests.studies.evidence.seeds import stream_seed
    label, r, arms, n = key
    seed = stream_seed(s.STUDY, label, "spline_reduced", n, r)
    frame, truth = s.draw_paper("treatment_correct", n, seed)
    out = []
    for arm in arms:
        kind, rc = ARMS[arm]
        t = time.time()
        try:
            res = fit(frame, kind, rc)
            x = res.estimates["ate"]
            init = res.repeats[0].nuisance.outcome.arms
            red = res.repeats[0].fluctuations["mean"].reduction
            out.append((arm, r, float(x.psi) - truth["ate"], float(x.std_error),
                        float(np.mean(init[1.0] - init[0.0])) - truth["ate"], time.time() - t, "",
                        red.exit_reason, red.rounds, bool(red.converged), str(red.failure)))
        except Exception as e:
            out.append((arm, r, np.nan, np.nan, np.nan, time.time() - t, repr(e)[:200], "", -1, False, ""))
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="x83_diag"); ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--reps", type=int, default=4); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--arms", default=",".join(ARMS)); ap.add_argument("--out", required=True); ap.add_argument("--n", type=int, default=1000)
    a = ap.parse_args()
    arms = tuple(a.arms.split(","))
    keys = [(a.label, r, arms, a.n) for r in range(a.start, a.start + a.reps)]
    done = []
    cols = ["arm", "r", "error", "se", "init_error", "seconds", "fail", "exit", "rounds", "converged", "failure"]
    with Pool(a.jobs) as pool:
        for rows in pool.imap_unordered(job, keys):
            done.extend(rows)
            pd.DataFrame(done, columns=cols).to_csv(a.out, index=False)
