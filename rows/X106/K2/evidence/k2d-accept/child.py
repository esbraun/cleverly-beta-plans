"""One X106 K2d case in a fresh process. Usage: child.py ARM_ROOT CASE N [--trace].

Copied from the K2c harness (evidence/k2c-accept/child.py), with the K2d sentinel (the new
solver's ``_newton``). CASE is STRATEGY[:p=P][:arms=K][:extra],
e.g. lasso_default, lasso_default:p=20, lasso_default:arms=3, lasso_default:weighted,
derivative_cv, and any of them with ``:glmstar`` (``l1_solver="glmstar"``). The ``import_l1``
stage imports and checks glmstar before the fit under ``:glmstar`` and is empty otherwise; the
fit stage is timed after it, since a user pays the import once per process. Writes JSON lines: identity (imported path, HEAD,
sentinel), stage markers with the child's RSS, and a digest of every estimate and the
CTMLESelection record. Run with PYTHONPATH=ARM_ROOT/src.
"""
import dataclasses, hashlib, json, os, subprocess, sys, time, tracemalloc, types, warnings

arm_root, case, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
trace = "--trace" in sys.argv


def emit(**record):
    print(json.dumps(record), flush=True)


def rss():
    import psutil
    return psutil.Process().memory_info().rss


def code_hash(code):
    h = hashlib.sha256(code.co_code)
    for const in code.co_consts:
        h.update(code_hash(const).encode() if isinstance(const, types.CodeType) else repr(const).encode())
    return h.hexdigest()


emit(event="stage_start", stage="import", rss=rss(), t=time.perf_counter())
import numpy as np, pandas as pd  # noqa: E402
from scipy.special import expit, softmax  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
import cleverly  # noqa: E402
from cleverly.learners import GLM  # noqa: E402
from cleverly.estimators import CTMLE  # noqa: E402
from cleverly.estimators import ctmle as ctmle_mod  # noqa: E402
from cleverly.learners import _l1_logistic as l1_mod  # noqa: E402
emit(event="stage_end", stage="import", rss=rss(), t=time.perf_counter())
head = subprocess.run(["git", "-C", arm_root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
imported = os.path.realpath(cleverly.__file__)
emit(event="identity", imported=imported, head=head, arm_root=os.path.realpath(arm_root),
     sentinels={"K2a": code_hash(ctmle_mod._Selector._fluctuate.__code__),
                "K2b": "candidate_fits" in ctmle_mod.CTMLESelection.__dataclass_fields__,
                "K2c": "l1_solver" in ctmle_mod.CTMLESelection.__dataclass_fields__,
                "K2d": hasattr(l1_mod, "_newton")},
     numpy=np.__version__)
if not imported.startswith(os.path.realpath(arm_root) + os.sep):
    emit(event="refused", reason="imported path outside the arm worktree")
    sys.exit(3)


def stage(name, call):
    emit(event="stage_start", stage=name, rss=rss(), t=time.perf_counter())
    if trace:
        tracemalloc.start()
    start = time.perf_counter()
    out = call()
    seconds = time.perf_counter() - start
    peak = None
    if trace:
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
    emit(event="stage_end", stage=name, seconds=seconds, rss=rss(), tracemalloc_peak=peak, t=time.perf_counter())
    return out


parts = case.split(":")
strategy = parts[0]
opts = dict(p.split("=") if "=" in p else (p, "1") for p in parts[1:])
p = int(opts.get("p", 4))
arms = int(opts.get("arms", 2))
rng = np.random.default_rng(20261114)
w = rng.normal(size=(n, 4))
if arms == 2:
    t = rng.binomial(1, expit(.2 * w[:, 0] - .2 * w[:, 1]))
else:
    logits = np.column_stack([np.zeros(n), .2 * w[:, 0] - .2 * w[:, 1], -.1 + .15 * w[:, 1]])
    prob = softmax(logits, axis=1)
    t = (rng.random(n)[:, None] > np.cumsum(prob, axis=1)).sum(axis=1)
y = rng.binomial(1, expit(-.4 + .5 * (t > 0) + .3 * w[:, 0] - .2 * w[:, 1]))
names = [f"W{j + 1}" for j in range(p)]
if p > 4:
    w = np.column_stack([w, rng.normal(size=(n, p - 4))])
frame = pd.DataFrame(w, columns=names)
frame["A"] = t
frame["Y"] = y.astype(float)
fit_kw = {}
if "weights_missing" in opts:
    # Selector strategies refuse cross-fitted missing outcomes (roadmap X51), so this cell
    # fits in sample (cross_fit=False below) with an observation indicator.
    frame["wt"] = rng.uniform(0.5, 2.0, n)
    frame["obs"] = (rng.random(n) >= 0.1).astype(int)
    frame.loc[frame["obs"] == 0, "Y"] = np.nan
    fit_kw.update(weights="wt", delta="obs")
kw = dict(outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000),
          n_folds=3, random_state=20261114)
estimands = ("ate",)
if strategy == "lasso_default":
    kw["strategy"] = "lasso"
elif strategy == "lasso":
    kw.update(strategy="lasso", lambdas=[.1, .01])
elif strategy == "ordered_pc":
    kw.update(strategy="ordered", preorder="partial_correlation")
elif strategy == "ordered":
    kw.update(strategy="ordered", preorder="logistic")
elif strategy == "discrete":
    kw.update(strategy="discrete", candidates=[[], ["W1"], ["W1", "W2", "W3", "W4"]])
elif strategy == "learners":
    kw.update(strategy="learners", treatment_candidates=[LogisticRegression(max_iter=1000)])
elif strategy == "derivative":
    kw.update(strategy="derivative", lambdas=[.1, .01])
elif strategy == "derivative_cv":
    kw.update(strategy="derivative")
elif strategy == "oat":
    kw.update(strategy="oat", oat_design="shared")
elif strategy == "oat_per_arm":
    kw.update(strategy="oat", oat_design="per_arm")
else:
    kw["strategy"] = "greedy"
if "patience" in opts:
    kw["patience"] = 1
if "nopenalty" in opts:
    kw["penalty"] = False
if "weights_missing" in opts:
    kw["cross_fit"] = False
if "weighted" in opts:
    frame["wt"] = rng.lognormal(0.0, 0.5, n)
    fit_kw.update(weights="wt")
if "glmstar" in opts:
    kw["l1_solver"] = "glmstar"


def import_l1():
    if "glmstar" in opts:
        from cleverly.learners import _glmstar
        _glmstar.load()


stage("import_l1", import_l1)
engine = CTMLE(estimands=estimands, **kw)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    result = stage("fit", lambda: engine.fit(frame, outcome="Y", treatment="A", covariates=names, **fit_kw))


def feed(h, v):
    if isinstance(v, np.ndarray):
        h.update(str(v.dtype).encode() + str(v.shape).encode()); h.update(np.ascontiguousarray(v).tobytes())
    elif isinstance(v, float):
        h.update(np.float64(v).tobytes())
    else:
        h.update(repr(v).encode())


h = hashlib.sha256()
singles = list(result.results.values()) if hasattr(result, "results") else [result]
psi = {}
selection = None
for single in singles:
    for name, est in single.estimates.items():
        h.update(name.encode())
        h.update(np.asarray([est.psi, est.variance], dtype=float).tobytes())
        h.update(np.ascontiguousarray(est.influence_curve, dtype=float).tobytes())
        h.update(repr(est.inference).encode())
        psi[name] = float(est.psi)
    selection = selection or (single.extra or {}).get("ctmle")
sel = {}
K2B = ("candidate_fits", "mechanism_fits", "target_solves")
selector_case = strategy not in ("derivative", "derivative_cv", "oat", "oat_per_arm")
L1_FIELDS = ("l1_solver", "l1_polished", "l1_fallbacks", "l1_fallback_reasons")
for single in singles:
    record = (single.extra or {}).get("ctmle")
    if record is not None and dataclasses.is_dataclass(record):
        for f in dataclasses.fields(record):
            if f.name in K2B or f.name in L1_FIELDS:
                continue
            value = getattr(record, f.name)
            h.update(f.name.encode())
            feed(h, value.assignment if f.name == "folds" else value)
    nuisance = getattr(single, "nuisance", None)
    if selector_case:
        assert record is not None and hasattr(record, "path"), "selector record missing"
        assert nuisance is not None and nuisance.targeting_outcome is not None, "nuisance missing"
    if nuisance is not None:
        feed(h, np.asarray(nuisance.propensity.values))
        target = getattr(nuisance, "targeting_outcome", None)
        if target is not None:
            feed(h, np.asarray(target.observed))
            for level in sorted(target.arms):
                feed(h, np.asarray(target.arms[level]))
if selection is not None and hasattr(selection, "path"):
    sel = {f: getattr(selection, f) for f in ("selected", "final", "stopped_at")}
    sel["counts"] = {f: getattr(selection, f, None) for f in K2B}
if selection is not None:
    sel["l1"] = {f: getattr(selection, f, None) for f in L1_FIELDS}
if selection is not None and hasattr(selection, "treatment_risk_selected"):
    feed(h, float(selection.treatment_risk_selected))
    sel["treatment_risk_selected"] = float(selection.treatment_risk_selected)
emit(event="result", digest=h.hexdigest(), has_selection=bool(sel), selection=sel, psi=psi)
