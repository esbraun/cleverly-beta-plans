"""Why P-ok2 fails entry on L2 at n = 4000 (rev A3-5 diagnosis).

On the entry draws of stage 0 (stream a3-entry, block e-B-ok2, the same seeds and fit seeds), refit
P-ok2 and swap one nuisance at a time. Each fit records its TMLE estimate and SE, and, against the
true law, the second-order remainder r2 = mean((g_hat - g)((Q1_hat - Q1)/g_hat + (Q0_hat - Q0)/(1 - g_hat)))
and the nuisance errors. Paired differences with P-ok2 on the same draw isolate each nuisance's part.

Usage: CLEVERLY_TMLE=... python3 probe_b.py START STOP OUT.jsonl [JOBS] [diagnosis|candidates|outcome]
("candidates" fits the three propensity candidates with P-ok's outcome Super Learner instead;
"outcome" fits outcome learners with a spline-and-pairs logistic member.)
"""
import json
import sys
import time
from multiprocessing import get_context

import os

import oracle as O

core, L, D = O.core, O.L, O.core.D
from sklearn.ensemble import HistGradientBoostingClassifier  # noqa: E402


def hgb2(seed):
    return HistGradientBoostingClassifier(max_depth=2, max_iter=100, learning_rate=0.1,
                                          min_samples_leaf=40, early_stopping=False, random_state=seed)


def sl_outcome(seed, n):
    return L._p_ok(True, n, seed)[0]


def sl_outcome_hgb(seed, n):
    """P-ok's binary outcome library plus a default HGB classifier."""
    from cleverly import SuperLearner
    from sklearn.ensemble import ExtraTreesClassifier
    from sklearn.linear_model import LogisticRegression
    library = [
        ("glm2", L._quadratic(LogisticRegression(C=100.0, max_iter=5000))),
        ("et", ExtraTreesClassifier(n_estimators=40, min_samples_leaf=10, random_state=seed)),
        ("hgb", HistGradientBoostingClassifier(random_state=seed)),
    ]
    return SuperLearner(library=library, n_folds=3, random_state=seed)


def l1_basis(seed, n):
    return core._p_qg(True, n, seed)[0]


def hgb2_500(seed):
    return HistGradientBoostingClassifier(max_depth=2, max_iter=500, learning_rate=0.1,
                                          min_samples_leaf=40, early_stopping=False, random_state=seed)


def hgb3_300(seed):
    return HistGradientBoostingClassifier(max_depth=3, max_iter=300, learning_rate=0.1,
                                          min_samples_leaf=20, early_stopping=False, random_state=seed)


def hgb2_es(seed):
    return HistGradientBoostingClassifier(max_depth=2, max_iter=1000, learning_rate=0.1, min_samples_leaf=40,
                                          early_stopping=True, validation_fraction=0.1, n_iter_no_change=20,
                                          random_state=seed)


def gam2():
    """Logistic regression on cubic splines of every column plus all pairwise products."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import FeatureUnion, make_pipeline
    from sklearn.preprocessing import PolynomialFeatures, SplineTransformer, StandardScaler
    feats = FeatureUnion([("spline", SplineTransformer(n_knots=6, degree=3)),
                          ("pairs", make_pipeline(StandardScaler(),
                                                  PolynomialFeatures(2, interaction_only=True, include_bias=False)))])
    return make_pipeline(feats, LogisticRegression(C=10.0, max_iter=5000))


def sl3_outcome(seed, n):
    """P-ok's binary outcome library plus gam2."""
    from cleverly import SuperLearner
    library = list(L._p_ok(True, n, seed)[0].library) + [("gam2", gam2())]
    return SuperLearner(library=library, n_folds=3, random_state=seed)


CANDIDATES_Q = {
    "sl3_hgb2": (sl3_outcome, lambda s, n: hgb2(s)),
    "sl3_hgb2_es": (sl3_outcome, lambda s, n: hgb2_es(s)),
    "gam2_hgb2_es": (lambda s, n: gam2(), lambda s, n: hgb2_es(s)),
}

CANDIDATES = {
    "sl_hgb2_500": (sl_outcome, lambda s, n: hgb2_500(s)),
    "sl_hgb3_300": (sl_outcome, lambda s, n: hgb3_300(s)),
    "sl_hgb2_es": (sl_outcome, lambda s, n: hgb2_es(s)),
}

DIAGNOSIS = {
    # name: (outcome, propensity)
    "ok2": (sl_outcome, lambda s, n: hgb2(s)),
    "sl_pair": (sl_outcome, lambda s, n: L._p_ok(True, n, s)[1]),
    "sl_oracleg": (sl_outcome, lambda s, n: O.OracleG()),
    "oracleq_hgb2": (lambda s, n: O.OracleQ(), lambda s, n: hgb2(s)),
    "basis_hgb2": (l1_basis, lambda s, n: hgb2(s)),
}


def fit_variant(frame, outcome, treatment, seed):
    from cleverly import ATE, CausalStudy, PointTreatment
    design = PointTreatment(outcome="Y", treatment="A", adjustment=L.COVARIATES)
    res = (CausalStudy(frame, design=design).identify(ATE())
           .estimate(outcome_learner=outcome, treatment_learner=treatment, cross_fit=True,
                     n_folds=L.N_FOLDS, random_state=seed))
    return res, res["ate"]


SET = os.environ.get("PROBE_SET", "diagnosis")


def one(j):
    stream, name = "a3-entry", "entry-B-P-ok2"
    seed = D.sample_seed(stream, "e-B-ok2", j)
    n = 4000
    frame = L.draw_law("L2", n, seed, slope=D.SLOPE)
    fs = core.fit_seed(stream, seed, name)
    out = dict(j=j, seed=seed)
    for v, (mo, mg) in {"candidates": CANDIDATES, "outcome": CANDIDATES_Q}.get(SET, DIAGNOSIS).items():
        t0 = time.time()
        res, est = fit_variant(frame, mo(fs, n), mg(fs, n), fs)
        d = O.diagnose(frame, res)
        d.update(psi=float(est.psi), se=float(est.std_error), secs=time.time() - t0,
                 g_bounds=list(res.config.g_bounds))
        out[v] = d
    return out


if __name__ == "__main__":
    start, stop, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    if len(sys.argv) > 5:
        os.environ["PROBE_SET"] = SET = sys.argv[5]  # inherited by the spawned workers
    done = set()
    try:
        done = {json.loads(x)["j"] for x in open(path)}
    except FileNotFoundError:
        pass
    todo = [j for j in range(start, stop) if j not in done]
    with get_context("spawn").Pool(jobs) as pool, open(path, "a") as fh:
        for rec in pool.imap_unordered(one, todo):
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
