"""X106 J2 untimed bitwise cells (J2g copy of 2026-11-19-j2e/bitcells.py, plus the path cells). Usage: bitcells.py ARM_ROOT OUT.jsonl [--n N] [config ...]

Run with PYTHONPATH=ARM_ROOT/src, thread variables at 1, cwd=/tmp. Appends one JSON line per
configuration: name, n, status (ok / refused), exception type and message on refusal, the full
digest (child.py's ``sha`` of the result, the printed summary, the recorded warning texts, and
for the post-fit cell the digests of the truncation curve, the diagnostics facade and report,
and one refuter), and psi per estimate for reading. With no config, runs all of them.
"""
import dataclasses, hashlib, json, os, sys, traceback, warnings

args = sys.argv[1:]
arm_root, out_path = args[0], args[1]
rest = args[2:]
N = 10_000
#: J2e descriptive cells: --retained records the traced bytes the result keeps (and the peak).
RETAINED = "--retained" in rest
if RETAINED:
    rest.remove("--retained")
if "--n" in rest:
    i = rest.index("--n"); N = int(rest[i + 1]); del rest[i:i + 2]

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.special import expit  # noqa: E402
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402
import subprocess  # noqa: E402
import cleverly  # noqa: E402

HEAD = subprocess.run(["git", "-C", arm_root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()

imported = os.path.realpath(cleverly.__file__)
if not imported.startswith(os.path.realpath(arm_root) + os.sep):
    sys.exit(f"cleverly imported from {imported}, outside {arm_root}")

from cleverly.learners import GLM  # noqa: E402
from cleverly.longitudinal import (  # noqa: E402
    IPSI, LTMLE, SDR, DynamicRegimen, LearnedRegimen, LongitudinalData, ParametricGFormula,
    Repeated, SequentialGComputation, SequentialIPW, StructuralNestedMean, SurvivalCTMLE,
    SurvivalDRTMLE,
)
from cleverly.interventions import Incremental, Shift, Stochastic  # noqa: E402
from cleverly.msm import MSM  # noqa: E402
from cleverly import datasets as ds  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tfix import make  # noqa: E402

# ----------------------------------------------------------------- digest (copied from child.py)
SKIP = {"provenance"}
#: J2c adds LTMLE.max_memory_bytes (None by default), absent at baseline; skipped only at None.
NEW_NONE = {"max_memory_bytes"}

#: J2e (rev 5): ``RegimenFit.hazard_clever`` is hashed as its first ``horizon`` columns. The
#: baseline must hold exact zeros from column ``horizon`` on; the candidate must hold exactly
#: ``horizon`` read-only columns. Either failure raises. NORMALISED counts the records.
NORMALISED = [0]
CANDIDATE = [None]


def clever_columns(fit, value):
    t = int(fit.horizon)
    if CANDIDATE[0] is None:
        from cleverly.longitudinal import hazard as _hazard
        CANDIDATE[0] = hasattr(_hazard, "frozen")
    if CANDIDATE[0]:
        if value.shape[1] != t or value.flags.writeable:
            raise AssertionError(f"candidate hazard_clever {value.shape} writeable={value.flags.writeable} at t={t}")
    elif value.shape[1] < t or np.any(value[:, t:] != 0.0):
        raise AssertionError(f"baseline hazard_clever {value.shape} has a nonzero tail from t={t}")
    NORMALISED[0] += 1
    return np.ascontiguousarray(value[:, :t])


def feed(h, v, seen):
    """Hash ``v`` by content with no depth cutoff; provenance (timestamps) is skipped."""
    if isinstance(v, np.ndarray):
        h.update(f"{v.dtype}{v.shape}".encode())
        h.update(np.ascontiguousarray(v).tobytes() if v.dtype != object else repr(v.tolist()).encode())
        return
    if isinstance(v, (int, float, str, bool, bytes, type(None), np.generic)):
        h.update(repr(v).encode()); return
    if id(v) in seen:
        h.update(b"<seen>"); return
    seen.add(id(v))
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        h.update(type(v).__name__.encode())
        for f in dataclasses.fields(v):
            if f.name in SKIP:
                continue
            try:
                value = getattr(v, f.name)
            except Exception as error:  # a field that raises is hashed by its error type
                value = f"<{type(error).__name__}>"
            if f.name == "hazard_clever" and isinstance(value, np.ndarray) and type(v).__name__ == "RegimenFit":
                value = clever_columns(v, value)
            h.update(f.name.encode()); feed(h, value, seen)
    elif isinstance(v, dict):
        for k in sorted(v, key=repr):
            h.update(repr(k).encode()); feed(h, v[k], seen)
    elif isinstance(v, (list, tuple, frozenset, set)):
        items = sorted(v, key=repr) if isinstance(v, (set, frozenset)) else v
        h.update(f"{type(v).__name__}{len(v)}".encode())
        for x in items:
            feed(h, x, seen)
    elif isinstance(v, pd.DataFrame):
        h.update(pd.util.hash_pandas_object(v, index=True).values.tobytes()); h.update(repr(list(v.columns)).encode())
    elif isinstance(v, (pd.Series, pd.Index)):
        h.update(pd.util.hash_pandas_object(v).values.tobytes()); h.update(repr(getattr(v, "name", None)).encode())
    elif not callable(v) and type(v).__module__.split(".")[0] in ("cleverly", "sklearn"):
        h.update(type(v).__name__.encode())
        state = dict(vars(v)) if hasattr(v, "__dict__") else {}
        for klass in type(v).__mro__:
            for name in getattr(klass, "__slots__", ()):
                if name not in ("__dict__", "__weakref__") and hasattr(v, name):
                    state[name] = getattr(v, name)
        feed(h, {k: x for k, x in state.items() if k not in SKIP and not (k in NEW_NONE and x is None)}, seen)
    else:
        h.update(type(v).__name__.encode())


def sha(v):
    sys.setrecursionlimit(20_000)
    h = hashlib.sha256(); feed(h, v, set()); return h.hexdigest()


def text_sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


# ----------------------------------------------------------------- learners and panels
SEED = 20261114
GLMB = lambda: GLM(family="binomial")  # noqa: E731
LOGIT = lambda: LogisticRegression(max_iter=1000)  # noqa: E731


def cheap(**extra):
    base = dict(outcome_learner=GLMB(), treatment_learner=LOGIT(), n_folds=3, random_state=SEED,
                simultaneous=False, pseudo_learner=LinearRegression())
    base.update(extra)
    return base


def tpanel(n, T, survival):
    frame, tv = make(n, T, survival=survival)
    out = [f"Y{t}" for t in range(1, T + 1)] if survival else "Y"
    return frame, dict(outcome=out, treatment=[f"A{t}" for t in range(1, T + 1)], baseline=["W1", "W2"],
                       time_varying=tv)


TWO = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])
STATIC = {"always": 1, "never": 0}


def two_node(n, censoring=False, **kw):
    frame, _ = ds.make_longitudinal(n=n, seed=SEED, censoring=censoring, **kw)
    return frame


def point_survival(n, times=4):
    frame, _ = ds.make_point_survival(n=n, seed=SEED, n_times=times)
    grid = list(range(1, times + 1))
    data = LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A",
                                               baseline=["W1", "W2"], grid=grid)
    return data, grid


def coin(node):
    def density(history):
        return np.full((len(history), 2), 0.5)
    return Stochastic(density, f"coin {node}", density_kind="known")


def coin_panel(n, T):
    """test_hazard_multinode._random_panel: switching binary treatment, rare event, no dropout."""
    rng = np.random.default_rng(0)
    data = {"W": rng.normal(size=n)}
    alive = np.ones(n, dtype=bool)
    arm = rng.integers(0, 2, n)
    for k in range(1, T + 1):
        arm = np.where(rng.random(n) < 0.1, 1 - arm, arm)
        data[f"A{k}"] = np.where(alive, arm, np.nan)
        data[f"C{k}"] = np.where(alive, 1.0, np.nan)
        event = rng.random(n) < 0.02
        data[f"Y{k}"] = np.where(alive, event, np.nan)
        alive &= ~event
    nodes = range(1, T + 1)
    cols = dict(treatment=[f"A{k}" for k in nodes], outcome=[f"Y{k}" for k in nodes],
                censoring=[f"C{k}" for k in nodes], baseline=["W"])
    return pd.DataFrame(data), cols


# ----------------------------------------------------------------- configurations
def c_ltmle_eos_f1(n):
    frame, cols = tpanel(n, 4, False)
    return LTMLE(STATIC, **cheap(n_folds=1)).fit(frame, **cols)


def c_ltmle_eos_f3(n):
    frame, cols = tpanel(n, 4, False)
    return LTMLE(STATIC, **cheap()).fit(frame, **cols)


def c_ltmle_surv_f1(n):
    frame, cols = tpanel(n, 4, True)
    return LTMLE(STATIC, **cheap(n_folds=1)).fit(frame, **cols)


def c_ltmle_surv_f3(n):
    frame, cols = tpanel(n, 4, True)
    return LTMLE(STATIC, **cheap()).fit(frame, **cols)


def c_ltmle_competing(n):
    frame, _ = ds.make_longitudinal_competing(n=n, seed=SEED)
    return LTMLE(STATIC, **cheap(censoring_learner=LOGIT(), competing_learner=LOGIT())).fit(
        frame, outcome={"relapse": ["R1", "R2"], "death": ["D1", "D2"]}, treatment=["A1", "A2"],
        baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])


def c_ltmle_repeated(n):
    frame, _ = ds.make_longitudinal_repeated(n=n, seed=SEED)
    return LTMLE(STATIC, **cheap(censoring_learner=LOGIT())).fit(
        frame, outcome=Repeated(["Y1", "Y2", "Y3"]), treatment=["A1", "A2", "A3"], baseline=["W"],
        time_varying=[[], ["L2"], ["L3"]], censoring=["C1", "C2", "C3"])


def c_reg_rule(n):
    frame = two_node(n)
    rule = DynamicRegimen("rule", (1, lambda h: (np.asarray(h["L2"]) > 0).astype(int)), rule_kind="known")
    return LTMLE({"never": 0, "rule": rule}, **cheap()).fit(frame, **TWO)


def c_reg_stochastic(n):
    frame = two_node(n)

    def q1(h):
        p = expit(0.5 * np.asarray(h["W1"], dtype=float))
        return np.column_stack([1.0 - p, p])
    mix = DynamicRegimen("mix", (Stochastic(q1, "q1", density_kind="known"), 1))
    return LTMLE({"never": 0, "mix": mix}, **cheap()).fit(frame, **TWO)


def _probe(case, n):
    sys.path.insert(0, os.path.join(HERE, "assessment"))
    import probe_cases
    return probe_cases.build(case, n)()


def c_reg_mtp_bins(n):
    return _probe("mtp", n)  # Shift(0.0)/Shift(0.2), continuous A1, A2, density_bins=10


def c_reg_incremental_ipsi(n):
    frame, cols = tpanel(n, 4, False)
    return IPSI({"double": Incremental(2.0), "half": Incremental(0.5)}, **cheap()).fit(frame, **cols)


def c_reg_incremental_ltmle(n):
    frame, cols = tpanel(n, 4, False)
    return LTMLE({"double": Incremental(2.0), "half": Incremental(0.5)}, **cheap()).fit(frame, **cols)


def c_reg_learned(n):
    return _probe("learned", n)


def c_weights(n):
    frame, _ = ds.make_longitudinal_weighted(n=n, seed=SEED)
    return LTMLE(STATIC, **cheap(censoring_learner=LOGIT())).fit(
        frame, weights="w", censoring=["C1", "C2"], **TWO)


def c_clusters(n):
    frame = two_node(n, cluster_size=10)
    return LTMLE(STATIC, **cheap()).fit(frame, id="id", **TWO)


def c_markov1(n):
    frame, cols = tpanel(n, 4, False)
    data = LongitudinalData.from_frame(frame, **cols).with_markov_order(1)
    return LTMLE(STATIC, **cheap()).fit(data)


def c_msm(n):
    return _probe("msm", n)


def c_repeats2(n):
    frame, cols = tpanel(n, 4, False)
    return LTMLE(STATIC, **cheap(repeats=2)).fit(frame, **cols)


def c_sdr(n):
    frame, cols = tpanel(n, 4, False)
    return SDR(STATIC, **cheap()).fit(frame, **cols)


def c_ipsi(n):
    frame, cols = tpanel(n, 4, True)
    return IPSI({"double": Incremental(2.0), "half": Incremental(0.5)}, **cheap()).fit(frame, **cols)


def _hazard_kwargs(grid, **extra):
    kw = dict(outcome_learner=GLMB(), treatment_learner=LOGIT(), censoring_learner=LOGIT(), n_folds=3,
              random_state=SEED, simultaneous=False, horizons=grid, survival_model="hazard")
    kw.update(extra)
    return kw


def c_hazard_held_iter(n):
    data, grid = point_survival(n)
    return LTMLE(STATIC, **_hazard_kwargs(grid)).fit(data)


def c_hazard_held_onestep(n):
    data, grid = point_survival(n)
    return LTMLE(STATIC, **_hazard_kwargs(grid, targeting="one_step")).fit(data)


def c_hazard_multi_coin_iter(n):
    frame, cols = coin_panel(n, 4)
    regimens = {"always": (1,) * 4, "coin": DynamicRegimen("coin", tuple(coin(k) for k in range(1, 5)))}
    return LTMLE(regimens, **_hazard_kwargs([1, 2, 3, 4])).fit(frame, **cols)


def c_hazard_multi_coin_onestep(n):
    frame, cols = coin_panel(n, 4)
    regimens = {"always": (1,) * 4, "coin": DynamicRegimen("coin", tuple(coin(k) for k in range(1, 5)))}
    return LTMLE(regimens, **_hazard_kwargs([1, 2, 3, 4], targeting="one_step")).fit(frame, **cols)


def c_survival_ctmle(n):
    data, grid = point_survival(n)
    return SurvivalCTMLE({"a1": 1, "a0": 0}, reference="a0", outcome_learner=LOGIT(), random_state=SEED,
                         horizons=grid).fit(data)


def c_survival_drtmle(n):
    data, grid = point_survival(n)
    return SurvivalDRTMLE({"a1": 1, "a0": 0}, reference="a0", outcome_learner=LOGIT(), treatment_learner=LOGIT(),
                          censoring_learner=LOGIT(), n_folds=3, random_state=SEED, horizons=grid).fit(data)


def c_base_gcomp(n):
    frame = two_node(n)
    return SequentialGComputation(STATIC, outcome_learner=GLMB(), random_state=SEED, simultaneous=False).fit(frame, **TWO)


def c_base_ipw(n):
    frame = two_node(n)
    return SequentialIPW(STATIC, treatment_learner=GLMB(), random_state=SEED, simultaneous=False).fit(frame, **TWO)


def c_base_gformula(n):
    frame = two_node(n)
    return ParametricGFormula(STATIC, outcome_learner=GLM(), treatment_learner=GLM(), covariate_learner=GLM(), random_state=SEED,
                              simultaneous=False, covariate_types={"L2": "normal"}).fit(frame, **TWO)


def c_base_snmm(n):
    frame = two_node(n)
    return StructuralNestedMean(STATIC, outcome_learner=GLMB(), treatment_learner=GLMB(), n_folds=3,
                                random_state=SEED).fit(frame, **TWO)


def c_ltmle_surv_jobs2(n):
    frame, cols = tpanel(n, 4, True)
    return LTMLE(STATIC, **cheap(n_jobs=2)).fit(frame, **cols)


def c_postfit(n):
    """One LTMLE survival fit, then truncation_curve, diagnostics and the placebo refuter."""
    frame, cols = tpanel(n, 4, True)
    result = LTMLE(STATIC, **cheap()).fit(frame, **cols)
    facade = result.diagnostics
    extra = {}
    for key, call in (
        ("truncation_curve", lambda: facade.truncation_curve(bounds=[0.01, 0.05])),
        ("diagnostics_facade", lambda: facade),
        ("diagnostics_report", lambda: facade.run_all()),
        ("refute_placebo", lambda: facade.refute(estimand=contrast(result), tests=("placebo",),
                                                 n_replicates=2, random_state=1)),
    ):
        try:
            value = call()
            extra[key] = {"status": "ok", "digest": sha(value), "str": text_sha(str(value))}
        except Exception as error:
            extra[key] = {"status": "refused", "error": type(error).__name__, "message": str(error)[:600]}
    return result, extra


def _point_hazard(n, times=4, **draw):
    frame, _ = ds.make_point_survival(n=n, seed=SEED, n_times=times, **draw)
    return frame, list(range(1, times + 1))


def c_hazard_msm(n):
    data, grid = point_survival(n)

    def design(label, horizon, frame):
        ones = np.ones(len(frame))
        return np.column_stack([ones, np.full(len(frame), {"always": 1.0, "never": 0.0}[str(label)]),
                                np.full(len(frame), float(horizon))])
    model = MSM(design=design, terms=("1", "a", "t"), design_kind="known")
    return LTMLE(STATIC, **_hazard_kwargs(grid, msm=model, targeting="one_step")).fit(data)


def c_hazard_mtp(n):
    """A continuous baseline dose (no atoms), a discrete-time event on 4 nodes, dropout."""
    rng = np.random.default_rng(SEED)
    w1, w2 = rng.normal(size=n), rng.normal(size=n)
    dose = 0.5 * w1 + rng.normal(size=n)
    time, event, alive = np.full(n, 4.0), np.zeros(n, dtype=int), np.ones(n, dtype=bool)
    for k in range(1, 5):
        hit = alive & (rng.random(n) < expit(-2.5 + 0.3 * dose + 0.4 * w1 - 0.2 * w2 + 0.1 * k))
        time[hit], event[hit] = k, 1
        alive &= ~hit
        if k < 4:
            gone = alive & (rng.random(n) < expit(-3.0 + 0.3 * w2))
            time[gone] = k
            alive &= ~gone
    frame = pd.DataFrame({"W1": w1, "W2": w2, "D": dose, "time": time, "event": event})
    grid = [1, 2, 3, 4]
    data = LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="D",
                                               baseline=["W1", "W2"], grid=grid, continuous_treatment=True)
    regimens = {"natural": Shift(0.0, cap=None), "up": Shift(0.5, cap=None)}
    return LTMLE(regimens, **_hazard_kwargs(grid, treatment_learner=LinearRegression(), density_bins=10)).fit(data)


def c_hazard_competing(n):
    frame, grid = _point_hazard(n, causes=2)
    data = LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A",
                                               baseline=["W1", "W2"], grid=grid, causes={1: "relapse", 2: "death"})
    return LTMLE(STATIC, **_hazard_kwargs(grid, competing_learner=LOGIT())).fit(data)


def c_hazard_step_bound(n):
    data, grid = point_survival(n)
    return LTMLE(STATIC, **_hazard_kwargs(grid, step_bound=0.5)).fit(data)


def c_hazard_postfit(n):
    """One hazard fit, then truncation_curve, diagnostics.run_all() and the placebo refuter."""
    data, grid = point_survival(n)
    result = LTMLE(STATIC, **_hazard_kwargs(grid)).fit(data)
    return result, _after(result)


def c_hazard_multi_postfit(n):
    """A multi-node coin-policy hazard fit, then the post-fit replays (the capped=False route)."""
    frame, cols = coin_panel(n, 4)
    regimens = {"always": (1,) * 4, "coin": DynamicRegimen("coin", tuple(coin(k) for k in range(1, 5)))}
    result = LTMLE(regimens, **_hazard_kwargs([1, 2, 3, 4])).fit(frame, **cols)
    return result, _after(result)


# ----------------------------------------------------------------- J2e (rev 5) cells
def c_hazard_separable(n):
    """Two cause-specific arms of a separable intervention beside the static arms."""
    from cleverly.longitudinal import Separable
    frame, grid = _point_hazard(n, causes=2)
    data = LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A",
                                               baseline=["W1", "W2"], grid=grid, causes={1: "relapse", 2: "death"})
    regimens = {"a0": 0, "a1": 1,
                "sep": Separable(arms={"death": 0, "relapse": 1}, first="death"),
                "pes": Separable(arms={"death": 1, "relapse": 0}, first="death")}
    return LTMLE(regimens, **_hazard_kwargs(grid, competing_learner=LOGIT(), targeting="one_step")).fit(data)


def c_hazard_backward(n):
    """A hazard fit with a covariate measured after baseline (the backward pass)."""
    frame, cols = tpanel(n, 4, True)
    return LTMLE(STATIC, **_hazard_kwargs([1, 2, 3, 4], targeting="one_step",
                                          pseudo_learner=LinearRegression())).fit(frame, **cols)


def c_hazard_jobs2(n):
    data, grid = point_survival(n)
    return LTMLE(STATIC, **_hazard_kwargs(grid, n_jobs=2)).fit(data)


def c_hazard_node_bounds(n):
    data, grid = point_survival(n)
    return LTMLE(STATIC, **_hazard_kwargs(grid, node_bounds={1: (0.0, 0.5), 3: (0.001, 0.6)})).fit(data)


def c_hazard_repeats2(n):
    data, grid = point_survival(n)
    return LTMLE(STATIC, **_hazard_kwargs(grid, repeats=2)).fit(data)


def c_hazard_weights(n):
    frame, grid = _point_hazard(n)
    frame["w"] = 0.5 + np.random.default_rng(SEED + 1).random(len(frame))
    data = LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A",
                                               baseline=["W1", "W2"], grid=grid, weights="w")
    return LTMLE(STATIC, **_hazard_kwargs(grid)).fit(data)


def selftest(n=2000):
    """The normaliser trips on a nonzero baseline tail, on a candidate field of the wrong width
    or writable, and sees a change in the last kept column."""
    data, grid = point_survival(n)
    result = LTMLE(STATIC, **_hazard_kwargs(grid)).fit(data)
    fit = next(f for f in result.fits.values() if 1 < f.horizon < max(grid))
    width, t = len(grid), fit.horizon
    kept = np.array(fit.hazard_clever[:, :t])

    def trips(candidate, value):
        CANDIDATE[0] = candidate
        try:
            sha(dataclasses.replace(fit, hazard_clever=value)); return False
        except AssertionError:
            return True
        finally:
            CANDIDATE[0] = None

    padded = np.zeros((kept.shape[0], width)); padded[:, :t] = kept
    tail = padded.copy(); tail[0, width - 1] = 1.0
    wide = padded[:, : t + 1].copy(); wide.flags.writeable = False
    writable = kept.copy()
    frozen_kept = kept.copy(); frozen_kept.flags.writeable = False
    changed = padded.copy(); changed[0, t - 1] += 1.0
    CANDIDATE[0] = False
    seen = sha(dataclasses.replace(fit, hazard_clever=changed)) != sha(dataclasses.replace(fit, hazard_clever=padded))
    CANDIDATE[0] = None
    return {"base_clean_passes": not trips(False, padded), "base_tail_tripped": trips(False, tail),
            "cand_clean_passes": not trips(True, frozen_kept), "cand_wide_tripped": trips(True, wide),
            "cand_writable_tripped": trips(True, writable), "last_kept_change_seen": seen}


def _after(result):
    facade = result.diagnostics
    extra = {}
    for key, call in (
        ("truncation_curve", lambda: facade.truncation_curve(bounds=[0.01, 0.05])),
        ("diagnostics_facade", lambda: facade),
        ("diagnostics_report", lambda: facade.run_all()),
        ("refute_placebo", lambda: facade.refute(estimand=contrast(result), tests=("placebo",),
                                                 n_replicates=2, random_state=1)),
    ):
        try:
            value = call()
            extra[key] = {"status": "ok", "digest": sha(value), "str": text_sha(str(value))}
        except Exception as error:
            extra[key] = {"status": "refused", "error": type(error).__name__, "message": str(error)[:600]}
    return extra


def contrast(result):
    return next(k for k in result.estimates if k.startswith("ate_regimen") or k.startswith("rd_regimen")
                or "vs" in k)

# ----------------------------------------------------------------- J2g cells: path fits (hazard._held_cells)
def _paths(n, T, policy):
    frame, cols = coin_panel(n, T)
    regimens = {"always": 1, "never": 0}
    if policy:
        regimens["coin"] = DynamicRegimen("coin", tuple(coin(k) for k in range(1, T + 1)))
    return LTMLE(regimens, **_hazard_kwargs(list(range(1, T + 1)))).fit(frame, **cols)


def c_hazard_paths_t4(n):
    return _paths(n, 4, False)


def c_hazard_paths_t8(n):
    return _paths(n, 8, False)


def c_hazard_paths_t12(n):
    return _paths(n, 12, False)


def c_hazard_policy_paths_t8(n):
    return _paths(n, 8, True)


def _first_coins(T, k):
    def make(node):
        def density(history):
            out = np.zeros((len(history), 2))
            out[:, :] = 0.5 if node <= k else (0.0, 1.0)
            return out
        return Stochastic(density, f"coin {node}", density_kind="known")
    return DynamicRegimen("coin", tuple(make(t) for t in range(1, T + 1)))


def c_hazard_policy_paths_t8_k3(n):
    """Added after hazard_policy_paths_t8 met the path cap (H17) on both arms: coins at nodes 1-3."""
    frame, cols = coin_panel(n, 8)
    regimens = {"always": 1, "never": 0, "coin": _first_coins(8, 3)}
    return LTMLE(regimens, **_hazard_kwargs(list(range(1, 9)))).fit(frame, **cols)


CONFIGS = {name.removeprefix("c_"): fn for name, fn in list(globals().items()) if name.startswith("c_")}


def run(name):
    NORMALISED[0] = 0
    record = {"name": name, "n": N, "imported": imported, "head": HEAD}
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            if RETAINED:
                import gc, tracemalloc
                gc.collect(); tracemalloc.start(); before = tracemalloc.get_traced_memory()[0]
                value = CONFIGS[name](N)
                gc.collect(); record["retained_bytes"] = tracemalloc.get_traced_memory()[0] - before
                record["traced_peak_bytes"] = tracemalloc.get_traced_memory()[1] - before
                tracemalloc.stop()
            else:
                value = CONFIGS[name](N)
        except Exception as error:
            record.update(status="refused", error=type(error).__name__, message=str(error)[:1500],
                          where=traceback.format_exc().splitlines()[-3:-1])
            return record
    result, extra = value if isinstance(value, tuple) else (value, {})
    warning_texts = sorted(f"{w.category.__name__}: {w.message}" for w in caught)
    parts = {"result": sha(result)}
    try:
        parts["summary"] = text_sha(str(result.summary())) if hasattr(result, "summary") else None
    except Exception as error:
        parts["summary"] = f"<{type(error).__name__}: {error}>"
    parts["warnings"] = text_sha(repr(warning_texts))
    for key, sub in extra.items():
        parts[key] = sub.get("digest", "") + "/" + sub.get("str", "") if sub["status"] == "ok" else f"refused:{sub['error']}"
    parts["normalised"] = str(NORMALISED[0])
    record.update(status="ok", parts=parts, extra=extra, warning_texts=warning_texts,
                  digest=text_sha(json.dumps(parts, sort_keys=True)))
    try:
        record["psi"] = {k: float(e.psi) for k, e in result.estimates.items()}
    except Exception:
        pass
    return record


if rest == ["selftest"]:
    print(json.dumps(selftest())); sys.exit(0)
names = rest or list(CONFIGS)
for name in names:
    rec = run(name)
    with open(out_path, "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    print(name, rec["status"], rec.get("digest", rec.get("error")), flush=True)
