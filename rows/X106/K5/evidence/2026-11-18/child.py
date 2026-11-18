"""One X106 K5 case in a fresh process. Usage: child.py ARM_ROOT CASE N.

Writes JSON lines: identity (imported path, HEAD, sentinel), stage markers with the child's RSS,
and a digest of the case's outputs. Run with PYTHONPATH=ARM_ROOT/src. Stage ``fit`` is the public
call; stage ``ep_own`` is ``fit`` minus the time inside ``EPEstimator._nuisances`` (wrapped by
an accumulating timer, identically in both arms).
"""
import hashlib, json, os, subprocess, sys, time, warnings

arm_root, case, n = sys.argv[1], sys.argv[2], int(sys.argv[3])


def emit(**record):
    print(json.dumps(record), flush=True)


def rss():
    import psutil
    return psutil.Process().memory_info().rss


emit(event="stage_start", stage="import", rss=rss(), t=time.perf_counter())
import numpy as np, pandas as pd  # noqa: E402
import cleverly  # noqa: E402
from cleverly.estimators import ep  # noqa: E402
emit(event="stage_end", stage="import", rss=rss(), t=time.perf_counter())
head = subprocess.run(["git", "-C", arm_root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
imported = os.path.realpath(cleverly.__file__)
emit(event="identity", imported=imported, head=head, arm_root=os.path.realpath(arm_root),
     sentinels={"K5": hasattr(ep, "SieveDesigns")}, numpy=np.__version__)
if not imported.startswith(os.path.realpath(arm_root) + os.sep):
    emit(event="refused", reason="imported path outside the arm worktree")
    sys.exit(3)


def stage(name, call):
    emit(event="stage_start", stage=name, rss=rss(), t=time.perf_counter())
    start = time.perf_counter()
    out = call()
    seconds = time.perf_counter() - start
    emit(event="stage_end", stage=name, seconds=seconds, rss=rss(), t=time.perf_counter())
    return out, seconds


def fixture(n):
    rng = np.random.default_rng(7)
    W = rng.uniform(-1, 1, size=(n, 4))
    C = rng.integers(0, 3, n)
    p = 1 / (1 + np.exp(-(0.4 * W[:, 0] - 0.3 * W[:, 1])))
    A = (rng.uniform(size=n) < p).astype(int)
    eta = W[:, 0] + A * (0.5 + np.sin(2 * W[:, 0]) + W[:, 1] ** 2) - 0.5
    Y = (rng.uniform(size=n) < 1 / (1 + np.exp(-eta))).astype(float)
    return pd.DataFrame({"W1": W[:, 0], "W2": W[:, 1], "W3": W[:, 2], "W4": W[:, 3], "C": C, "A": A, "Y": Y})


COVARIATES = ("W1", "W2", "W3", "W4", "C")
DOM = {c: (-1.0, 1.0) for c in ("W1", "W2", "W3", "W4")}


def modifiers(names):
    from cleverly.bases import Modifiers
    levels = {"C": (0, 1, 2)} if "C" in names else None
    kw = {"domains": {k: DOM[k] for k in names if k in DOM}}
    if levels:
        kw["levels"] = levels
    return Modifiers(list(names), **kw)


def h(*values):
    d = hashlib.sha256()
    for v in values:
        if v is None:
            d.update(b"None")
        elif isinstance(v, np.ndarray) or isinstance(v, (list, tuple)) and v and isinstance(v[0], float):
            d.update(np.ascontiguousarray(np.asarray(v, dtype=float)).tobytes())
        else:
            d.update(repr(v).encode())
    return d.hexdigest()


def install_counts():
    """Count top-level basis evaluations and nuisance_pieces reads (rev 2.2, N3 and N4)."""
    from cleverly import bases
    counts = {"evaluate": 0, "pieces": 0}
    depth = [0]
    for cls in (bases._ShippedBasis, bases.Additive, bases.Tensor, bases.Interactions):
        original = cls.__dict__["evaluate"]

        def wrapper(self, *a, _original=original, **k):
            if depth[0] == 0:
                counts["evaluate"] += 1
            depth[0] += 1
            try:
                return _original(self, *a, **k)
            finally:
                depth[0] -= 1

        cls.evaluate = wrapper
    pieces = ep.nuisance_pieces

    def counted(*a, **k):
        counts["pieces"] += 1
        return pieces(*a, **k)

    ep.nuisance_pieces = counted
    return counts


def ep_case(n, case):
    counts = None
    if case.endswith("+count"):
        case = case[: -len("+count")]
        counts = install_counts()
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.linear_model import LogisticRegression
    from cleverly import CausalStudy, ConditionalContrast, PointTreatment
    from cleverly.bases import Additive, BSpline, Cosine, Interactions, Modifiers, Sieve, Tensor
    frame, _ = stage("fixture", lambda: fixture(n))
    design = {}
    if case == "weights":
        frame["w"] = np.random.default_rng(3).uniform(0.2, 3.0, n)
        design["weights"] = "w"
    elif case == "clusters":
        frame["cid"] = np.random.default_rng(5).integers(0, max(n // 20, 2), n)
        design["cluster"] = "cid"
    elif case == "missing":
        rng = np.random.default_rng(9)
        frame.loc[rng.uniform(size=n) < 0.05 + 0.1 * (frame["W1"] > 0), "Y"] = np.nan
        frame["obs"] = frame["Y"].notna().astype(int)
        design["missingness"] = "obs"
    study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=COVARIATES, **design))
    kw = dict(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), n_folds=5, random_state=0)
    scale, names = "difference", ("W1", "W2")
    if case == "default5":
        names = COVARIATES
    elif case == "bspline":
        names = ("W1",)
        kw["sieve"] = Sieve(BSpline(["W1"], 4))
    mods = modifiers(names)
    pair = Additive(Cosine(["W1"], 6), Cosine(["W2"], 6))
    if case == "wide":
        kw["sieve"] = Sieve.default(mods, max_size=10)
    elif case == "logratio":
        scale = "log_ratio"
    elif case == "tensor":
        kw["sieve"] = Sieve(Tensor(Cosine(["W1"], 3), Cosine(["W2"], 2)))
    elif case == "widetensor":
        kw["sieve"] = Sieve(Tensor(Cosine(["W1"], 15), Cosine(["W2"], 15)), size=2)
    elif case == "fixed":
        kw["sieve"] = Sieve(pair, size=4)
    elif case == "size0":
        kw["sieve"] = Sieve(pair, size=0)
    elif case == "schedule":
        kw["sieve"] = Sieve(pair, size=lambda m: 3)
    elif case == "interactions":
        kw["sieve"] = Sieve(Interactions(Additive(Cosine(["W1"], 4), Cosine(["W2"], 4)), 2))
    elif case == "clip":
        mods = Modifiers(["W1", "W2"], domains={"W1": (-0.9, 0.9), "W2": (-1.0, 1.0)}, outside="clip")
    elif case == "learner":
        kw["final_learner"] = HistGradientBoostingRegressor(max_iter=50, random_state=0)
    elif case in ("folds3", "folds10"):
        kw["n_folds"] = int(case[5:])
    effect = study.identify(ConditionalContrast(mods, scale=scale))
    spent = [0.0]
    original = ep.EPEstimator._nuisances

    def timed(self, data, **changes):
        start = time.perf_counter()
        try:
            return original(self, data, **changes)
        finally:
            spent[0] += time.perf_counter() - start

    ep.EPEstimator._nuisances = timed
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            fit, seconds = stage("fit", lambda: effect.estimate("ep", **kw))
    except Exception as error:  # a refusal both arms must share (size0 may refuse)
        emit(event="result", digest=h(type(error).__name__, str(error)), refused=type(error).__name__)
        return
    emit(event="stage_start", stage="ep_own", rss=rss(), t=time.perf_counter())
    emit(event="stage_end", stage="ep_own", seconds=seconds - spent[0], rss=rss(), t=time.perf_counter())
    rows = frame.iloc[:2000]
    record = fit.fit.sieve
    beta = fit.model.beta
    deb = fit.fit.debiasing
    warned = sorted((w.category.__name__, str(w.message)) for w in caught)
    emit(event="result", digest=h(None if beta is None else np.asarray(beta), np.asarray(deb.coefficients),
                                  np.asarray(deb.score_before), np.asarray(deb.score_after),
                                  np.asarray(deb.targeted_t), np.asarray(deb.targeted_r),
                                  list(map(float, record.cv_risks)) or None, record.chosen, record.inner_seeds,
                                  record.inner_warnings, np.asarray(fit.predict(rows)), float(fit.clipped_share),
                                  fit.status, fit.status_reason, warned),
         chosen=int(record.chosen), nuisance_seconds=spent[0], counts=counts)


def ep_cate_case():
    sys.path.insert(0, arm_root)
    from tests.studies import ep_cate
    law = ep_cate.LAWS[0]
    frame, _ = stage("fixture", lambda: ep_cate.sample(law, 1000, np.random.default_rng(ep_cate.SEED)))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        cv, _ = stage("fit", lambda: ep_cate.fit_cv_replicate(law, frame, 0))
        scheduled = ep_cate.fit_replicate(law, 1000, frame, 0)
    emit(event="result", digest=h(repr(cv), repr(scheduled)))


def rule_case(n):
    from sklearn.linear_model import LogisticRegression
    from cleverly.estimators import TMLE
    from cleverly.interventions import LearnedRule
    from cleverly.interventions import _rule_learners as rule_learners
    records = []
    fold_curve = rule_learners.ep_fold_curve

    def recording(*args, **kwargs):
        out = fold_curve(*args, **kwargs)
        records.append(out[1])
        return out

    rule_learners.ep_fold_curve = recording
    frame, _ = stage("fixture", lambda: fixture(n))
    engine = TMLE(learned_rule=LearnedRule(loss="ep", modifiers=modifiers(("W1", "W2"))),
                  outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
                  n_folds=5, simultaneous=False, random_state=0, cross_fit=True, cv_evaluation=True)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res, _ = stage("fit", lambda: engine.fit(frame, outcome="Y", treatment="A", covariates=list(COVARIATES)).single())
    d = hashlib.sha256()
    for name, est in res.estimates.items():
        d.update(name.encode() + np.float64(est.psi).tobytes() + np.float64(est.variance).tobytes())
        d.update(repr(est).encode())
        d.update(np.ascontiguousarray(est.influence_curve, dtype=float).tobytes())
    d.update(repr(getattr(res, "status", None)).encode())
    d.update(repr(records).encode())
    emit(event="result", digest=d.hexdigest())


if case == "rule":
    rule_case(n)
elif case == "ep_cate":
    ep_cate_case()
else:
    ep_case(n, case)
emit(event="done")
