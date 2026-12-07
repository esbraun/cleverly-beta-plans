"""Learners of the audit (plan section 4, "Learners").

- **L1**: CatBoost (``iterations=500``, ``depth=6``, fixed seed, ``allow_writing_files=False``,
  ``verbose=0``), :func:`l1`. No family marker, so it reads adaptive.
- **L0**: :class:`L0Regressor` and :class:`L0Classifier`, least squares or logistic regression on
  the first five columns of the design. Near free, no marker (reads adaptive), so it takes the
  route CatBoost users take. :class:`L0DonskerRegressor` and :class:`L0DonskerClassifier`
  declare ``cleverly_learner_family = "donsker"`` and serve C5's label checks only.
- **Oracle**: :class:`OracleOutcome` and :class:`OraclePropensity` return the law's exact
  nuisance (``data.Truth.nuisances``) for each row they are given. They find the rows through the
  key column (``x001``, continuous with distinct values) and the treatment column by matching
  values at fit time, and raise :class:`OracleLayoutError` when the design does not hold them.
  Unmarked they read adaptive; the ``Known*`` subclasses declare ``"known"``.
- **Instrumentation**: :func:`instrument` wraps any learner in a class that times every ``fit``,
  ``predict`` and ``predict_proba`` call and appends one JSON line per call to
  ``$AUDIT_LEARNER_LOG_DIR/learner-<pid>.jsonl`` (and to the in-process :data:`CALLS`). The
  wrapper's class mirrors what the library reads off a learner: the fit keywords it names
  (``sample_weight``, ``groups``, ``units``), ``predict_proba`` and ``decision_function``,
  the estimator type, ``cleverly_learner_family`` and ``cleverly_density``. So the library
  routes a wrapped learner exactly as the bare one; ``check_wrappers.py`` asserts it.
"""

from __future__ import annotations

import inspect
import json
import os
import threading
import time
from collections.abc import Callable
from typing import Any

import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin, clone
from sklearn.linear_model import LinearRegression, LogisticRegression

L0_COLUMNS = 5
LOG_ENV = "AUDIT_LEARNER_LOG_DIR"
CALLS: list[dict[str, Any]] = []
_LOCK = threading.Lock()


# --------------------------------------------------------------------------------------------
# L1
# --------------------------------------------------------------------------------------------


def l1(task: str, *, seed: int = 0, thread_count: int = 4, iterations: int = 500, depth: int = 6) -> Any:
    """The CatBoost learner of the reference cells (``task`` is ``"regression"`` or
    ``"classification"``)."""
    from catboost import CatBoostClassifier, CatBoostRegressor

    cls = CatBoostClassifier if task == "classification" else CatBoostRegressor
    return cls(iterations=iterations, depth=depth, random_seed=seed, allow_writing_files=False,
               verbose=0, thread_count=thread_count)


# --------------------------------------------------------------------------------------------
# L0
# --------------------------------------------------------------------------------------------


class L0Regressor(RegressorMixin, BaseEstimator):
    """Least squares on the first five design columns."""

    def __init__(self, columns: int = L0_COLUMNS) -> None:
        self.columns = columns

    def fit(self, X: Any, y: Any, sample_weight: Any = None) -> L0Regressor:
        X = np.asarray(X, dtype=float)
        self.model_ = LinearRegression().fit(X[:, : self.columns], np.asarray(y, dtype=float),
                                              sample_weight=sample_weight)
        self.n_features_in_ = X.shape[1]
        return self

    def predict(self, X: Any) -> np.ndarray:
        return self.model_.predict(np.asarray(X, dtype=float)[:, : self.columns])


class L0Classifier(ClassifierMixin, BaseEstimator):
    """Logistic regression (lbfgs, unpenalized-ish C=1e4) on the first five design columns."""

    def __init__(self, columns: int = L0_COLUMNS) -> None:
        self.columns = columns

    def fit(self, X: Any, y: Any, sample_weight: Any = None) -> L0Classifier:
        X = np.asarray(X, dtype=float)
        self.model_ = LogisticRegression(C=1e4, max_iter=500).fit(
            X[:, : self.columns], np.asarray(y), sample_weight=sample_weight)
        self.classes_ = self.model_.classes_
        self.n_features_in_ = X.shape[1]
        return self

    def predict_proba(self, X: Any) -> np.ndarray:
        return self.model_.predict_proba(np.asarray(X, dtype=float)[:, : self.columns])

    def predict(self, X: Any) -> np.ndarray:
        return self.model_.predict(np.asarray(X, dtype=float)[:, : self.columns])


class L0DonskerRegressor(L0Regressor):
    """L0 declaring a Donsker family (C5 label checks only)."""

    cleverly_learner_family = "donsker"


class L0DonskerClassifier(L0Classifier):
    """L0 declaring a Donsker family (C5 label checks only)."""

    cleverly_learner_family = "donsker"


def l0(task: str, *, donsker: bool = False) -> Any:
    if task == "classification":
        return L0DonskerClassifier() if donsker else L0Classifier()
    return L0DonskerRegressor() if donsker else L0Regressor()


# --------------------------------------------------------------------------------------------
# Oracle
# --------------------------------------------------------------------------------------------


class OracleLayoutError(RuntimeError):
    """The design handed to an oracle learner does not hold the key or treatment column."""


_TRUTHS: dict[str, Any] = {}


def register_truth(name: str, frame: Any, truth: Any) -> str:
    """Make a law's frame and truth reachable by name, so oracle learners stay clonable and
    picklable (they hold the name, not the frame). Returns ``name``."""
    _TRUTHS[name] = (frame, truth)
    return name


def _lookup(name: str) -> tuple[Any, Any, dict[float, int]]:
    frame, truth = _TRUTHS[name]
    cache = getattr(truth, "_row_index", None)
    if cache is None:
        keys = frame[truth.key].to_numpy()
        cache = {float(v): i for i, v in enumerate(keys)}
        if len(cache) != len(keys):
            raise OracleLayoutError(f"key column {truth.key} has repeated values")
        truth._row_index = cache
    return frame, truth, cache


def _locate_rows(X: np.ndarray, name: str) -> tuple[np.ndarray, int]:
    frame, truth, index = _lookup(name)
    for j in range(X.shape[1]):
        col = X[:, j]
        first = index.get(float(col[0]))
        if first is None:
            continue
        rows = np.fromiter((index.get(float(v), -1) for v in col), dtype=np.int64, count=len(col))
        if (rows >= 0).all():
            return rows, j
    raise OracleLayoutError(
        f"no design column holds the key {truth.key}: the route builds a design the oracle "
        "cannot read (a transformed or reordered covariate block)")


def perturbation_q(frame: Any) -> np.ndarray:
    """The fixed smooth direction of the outcome perturbation, h_Q(x) = 1 + 0.5 x001."""
    return 1.0 + 0.5 * frame["x001"].to_numpy()


def perturbation_g(frame: Any) -> np.ndarray:
    """The fixed smooth direction of the propensity perturbation, h_g(x) = 0.3 + 0.5 x002."""
    return 0.3 + 0.5 * frame["x002"].to_numpy()


def _logit(p: np.ndarray) -> np.ndarray:
    return np.log(p) - np.log1p(-p)


def _expit(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def _affine_map(source: np.ndarray, target: np.ndarray, what: str) -> tuple[float, float]:
    """(c, d) with target = c + d * source exactly (to 1e-9 relative), or OracleLayoutError."""
    keep = np.isfinite(source) & np.isfinite(target)
    if keep.sum() < 2:
        raise OracleLayoutError(f"too few finite rows to read the {what} target")
    s, t = source[keep], target[keep]
    if np.array_equal(s, t):
        return 0.0, 1.0
    spread = float(np.ptp(s))
    if spread == 0:
        raise OracleLayoutError(f"a constant {what} cannot fix the target's scale")
    d, c = np.polyfit(s, t, 1)
    tol = 1e-9 * max(1.0, float(np.max(np.abs(t))))
    if float(np.max(np.abs(c + d * s - t))) > tol or d == 0:
        raise OracleLayoutError(
            f"the learner's target is not an affine map of the law's {what}; the oracle cannot "
            "predict it (a pseudo-outcome or a truncated or transformed target)")
    return float(c), float(d)


class _Oracle(BaseEstimator):
    """``perturb`` (default 0) moves the oracle off the truth on the link scale by a fixed
    smooth function (``perturbation_q`` and ``perturbation_g``) times ``perturb``: for a binary
    outcome the arms move in opposite directions (+ for a = 1, - for a = 0), so a skipped
    fluctuation leaves a first-order bias that cannot cancel in a contrast. Used only by the
    TMLE against one-step ladder (``onestep_ladder.py``)."""

    def __init__(self, truth: str = "", perturb: float = 0.0) -> None:
        self.truth = truth
        self.perturb = perturb

    def _frame_rows(self, X: Any) -> tuple[Any, Any, np.ndarray, int]:
        X = np.asarray(X, dtype=float)
        rows, key_col = _locate_rows(X, self.truth)
        frame, truth, _ = _lookup(self.truth)
        return frame, truth, rows, key_col


class OracleOutcome(RegressorMixin, _Oracle):
    """E[Y | A = a, X] of the law, with ``a`` read from the design's treatment column."""

    def fit(self, X: Any, y: Any, sample_weight: Any = None) -> OracleOutcome:
        X = np.asarray(X, dtype=float)
        frame, truth, rows, key_col = self._frame_rows(X)
        observed = frame[truth.design.get("treatment", "A")].to_numpy(dtype=float)[rows]
        candidates = [j for j in range(X.shape[1]) if j != key_col and np.array_equal(X[:, j], observed)]
        if not candidates:
            raise OracleLayoutError("no design column equals the treatment on the training rows")
        self.treatment_column_ = candidates[0]
        self.n_features_in_ = X.shape[1]
        # The target must be the law's outcome on these rows, up to the affine rescaling the
        # library applies to a continuous outcome (Y to [0, 1] by its bounds). Recover the map
        # exactly and apply it to every prediction; anything else is a target the oracle does
        # not know (a pseudo-outcome, an iterated regression) and refuses.
        target = np.asarray(y, dtype=float).reshape(-1)
        outcome = frame[truth.design["outcome"]].to_numpy(dtype=float)[rows]
        self.offset_, self.scale_ = _affine_map(outcome, target, "outcome")
        return self

    def predict(self, X: Any) -> np.ndarray:
        return self.offset_ + self.scale_ * self._law_q(X)

    def _law_q(self, X: Any) -> np.ndarray:
        X = np.asarray(X, dtype=float)
        frame, truth, rows, _ = self._frame_rows(X)
        a = X[:, self.treatment_column_]
        sub = frame.iloc[rows]
        q = np.asarray(truth.nuisances["Q"](sub, a), dtype=float)
        if self.perturb:
            sign = np.where(a > 0.5, 1.0, -1.0)
            if np.all((q > 0) & (q < 1)):
                q = _expit(_logit(q) + sign * self.perturb * perturbation_q(sub))
            else:
                q = q + sign * self.perturb * perturbation_q(sub)
        return q


class OracleOutcomeClassifier(ClassifierMixin, OracleOutcome):
    """E[Y | A = a, X] of a binary outcome, as ``predict_proba`` columns ``[1 - Q, Q]``."""

    def fit(self, X: Any, y: Any, sample_weight: Any = None) -> OracleOutcomeClassifier:
        super().fit(X, y, sample_weight)
        self.classes_ = np.unique(np.asarray(y))
        return self

    def predict_proba(self, X: Any) -> np.ndarray:
        q = OracleOutcome.predict(self, X)
        if not np.all((q >= 0) & (q <= 1)):
            raise OracleLayoutError("a classifier target that is not the binary outcome")
        full = np.column_stack([1 - q, q])
        return full[:, self.classes_.astype(int)]

    def predict(self, X: Any) -> np.ndarray:
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]


class OracleUnavailable(BaseEstimator):
    """Stands in for a nuisance the law has no oracle for; its fit raises, so an oracle cell
    never silently mixes in another learner."""

    def __init__(self, role: str = "") -> None:
        self.role = role

    def fit(self, X: Any, y: Any = None, sample_weight: Any = None) -> OracleUnavailable:
        raise OracleLayoutError(f"no oracle for the {self.role or 'requested'} nuisance")

    def predict(self, X: Any) -> np.ndarray:  # pragma: no cover - never fitted
        raise OracleLayoutError("not fitted")


class OraclePropensity(ClassifierMixin, _Oracle):
    """P(A = a | X) of the law (binary or multi-arm)."""

    def fit(self, X: Any, y: Any, sample_weight: Any = None) -> OraclePropensity:
        X = np.asarray(X, dtype=float)
        frame, truth, rows, _ = self._frame_rows(X)
        observed = frame[truth.design.get("treatment", "A")].to_numpy(dtype=float)[rows]
        target = np.asarray(y, dtype=float).reshape(-1)
        if not np.array_equal(target, observed):
            raise OracleLayoutError(
                "the propensity oracle was fitted to a target other than the treatment "
                "(a missingness, censoring or arm-indicator model has no oracle here)")
        self.classes_ = np.unique(np.asarray(y))
        self.n_features_in_ = X.shape[1]
        return self

    def predict_proba(self, X: Any) -> np.ndarray:
        frame, truth, rows, _ = self._frame_rows(X)
        g = np.asarray(truth.nuisances["g"](frame.iloc[rows]), dtype=float)
        if self.perturb:
            if g.ndim != 1:
                raise OracleLayoutError("the propensity perturbation is defined for a binary treatment")
            g = _expit(_logit(g) + self.perturb * perturbation_g(frame.iloc[rows]))
        full = np.column_stack([1 - g, g]) if g.ndim == 1 else g
        # Arms are labelled 0..K-1 in the generator; return the fitted classes' columns.
        return full[:, self.classes_.astype(int)]

    def predict(self, X: Any) -> np.ndarray:
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]


class KnownOracleOutcome(OracleOutcome):
    cleverly_learner_family = "known"


class KnownOraclePropensity(OraclePropensity):
    cleverly_learner_family = "known"


class KnownOracleOutcomeClassifier(OracleOutcomeClassifier):
    cleverly_learner_family = "known"


# --------------------------------------------------------------------------------------------
# Instrumentation
# --------------------------------------------------------------------------------------------

FIT_KEYWORDS = ("sample_weight", "groups", "units")


def _estimator_kind(learner: Any) -> str | None:
    try:
        from cleverly.learners._fitting import estimator_type
    except ImportError:  # pragma: no cover - harness used without cleverly
        return getattr(learner, "_estimator_type", None)
    return estimator_type(learner)


def _fit_names(learner: Any) -> tuple[str, ...]:
    target = learner.steps[-1][1] if hasattr(learner, "steps") else learner
    try:
        params = inspect.signature(target.fit).parameters
    except (TypeError, ValueError):
        return ()
    names = tuple(k for k in FIT_KEYWORDS if k in params)
    if any(p.kind is inspect.Parameter.VAR_KEYWORD for p in params.values()):
        names += ("**",)
    return names


def _spec(learner: Any) -> tuple:
    cls = type(learner)
    return (
        _estimator_kind(learner),
        hasattr(learner, "predict_proba"),
        hasattr(learner, "decision_function"),
        _fit_names(learner),
        _family(learner),
        getattr(cls, "cleverly_density", None),
    )


def _family(learner: Any) -> str | None:
    """The marker the wrapper declares: the class's own, else the library's reading of the bare
    learner when that rests on its exact class (``LinearRegression`` reads ``"parametric"``,
    ``LassoCV`` ``"donsker"``), which a generated wrapper class would otherwise lose."""
    own = getattr(type(learner), "cleverly_learner_family", None)
    if own is not None:
        return own
    from cleverly._support import nuisance_class

    reading = nuisance_class(learner)
    return None if reading == "adaptive" else reading


def _record(entry: dict[str, Any]) -> None:
    with _LOCK:
        CALLS.append(entry)
    directory = os.environ.get(LOG_ENV)
    if directory:
        key = (os.getpid(), directory)
        with _LOCK:
            handle = _HANDLES.get(key)
            if handle is None:  # one line-buffered handle per process (and per fork)
                path = os.path.join(directory, f"learner-{os.getpid()}.jsonl")
                handle = _HANDLES[key] = open(path, "a", encoding="utf-8", buffering=1)  # noqa: SIM115
            handle.write(json.dumps(entry) + "\n")


_HANDLES: dict[tuple[int, str], Any] = {}


def _timed(kind: str, self: Any, fn: Callable[[], Any], X: Any) -> Any:
    start_wall = time.time()
    start = time.perf_counter()
    out = fn()
    seconds = time.perf_counter() - start
    shape = getattr(X, "shape", (len(X), 0)) if X is not None else (0, 0)
    _record({
        "call": kind,
        "learner": type(self.estimator).__name__,
        "rows": int(shape[0]),
        "cols": int(shape[1]) if len(shape) > 1 else 1,
        "t0": start_wall,
        "seconds": seconds,
        "pid": os.getpid(),
        "thread": threading.get_ident(),
    })
    return out


class _InstrumentedBase(BaseEstimator):
    """Common body of the generated wrapper classes (see :func:`instrument`)."""

    _spec_key: tuple = ()

    def __init__(self, estimator: Any = None) -> None:
        self.estimator = estimator

    def _fit(self, X: Any, y: Any, **kwargs: Any) -> Any:
        self.estimator_ = clone(self.estimator)
        # The wrapper's signature copies a pipeline's final-step keywords, so the library passes
        # them unqualified (it qualifies only for a bare Pipeline); route them to that step here.
        steps = getattr(self.estimator_, "steps", None)
        if steps and kwargs:
            kwargs = {f"{steps[-1][0]}__{k}": v for k, v in kwargs.items()}
        _timed("fit", self, lambda: self.estimator_.fit(X, y, **kwargs), X)
        for attribute in ("classes_", "n_features_in_", "feature_names_in_"):
            if hasattr(self.estimator_, attribute):
                setattr(self, attribute, getattr(self.estimator_, attribute))
        return self

    def predict(self, X: Any) -> Any:
        return _timed("predict", self, lambda: self.estimator_.predict(X), X)

    def __reduce__(self) -> Any:
        return (_rebuild, (self._spec_key, self.__getstate__()))

    def __sklearn_tags__(self) -> Any:
        tags = super().__sklearn_tags__()
        kind = self._spec_key[0] if self._spec_key else None
        tags.estimator_type = kind
        return tags


def _predict_proba(self: Any, X: Any) -> Any:
    return _timed("predict_proba", self, lambda: self.estimator_.predict_proba(X), X)


def _decision_function(self: Any, X: Any) -> Any:
    return _timed("decision_function", self, lambda: self.estimator_.decision_function(X), X)


_CLASSES: dict[tuple, type] = {}


def _wrapper_class(spec: tuple) -> type:
    if spec in _CLASSES:
        return _CLASSES[spec]
    kind, proba, decision, fit_names, family, density = spec
    bases: tuple[type, ...] = (_InstrumentedBase,)
    if kind == "classifier":
        bases = (ClassifierMixin, _InstrumentedBase)
    elif kind == "regressor":
        bases = (RegressorMixin, _InstrumentedBase)
    namespace: dict[str, Any] = {"_spec_key": spec, "__module__": __name__}
    if kind in ("classifier", "regressor"):
        namespace["_estimator_type"] = kind
    if proba:
        namespace["predict_proba"] = _predict_proba
    if decision:
        namespace["decision_function"] = _decision_function
    if family is not None:
        namespace["cleverly_learner_family"] = family
    if density is not None:
        namespace["cleverly_density"] = density

    # A fit whose signature names exactly the keywords the wrapped fit names, so
    # supports_sample_weight, names_sample_weight, accepts_groups and accepts_units read the
    # same values on the wrapper.
    def fit(self: Any, X: Any, y: Any = None, **kwargs: Any) -> Any:
        return self._fit(X, y, **kwargs)

    params = [
        inspect.Parameter("self", inspect.Parameter.POSITIONAL_OR_KEYWORD),
        inspect.Parameter("X", inspect.Parameter.POSITIONAL_OR_KEYWORD),
        inspect.Parameter("y", inspect.Parameter.POSITIONAL_OR_KEYWORD, default=None),
    ]
    params += [inspect.Parameter(k, inspect.Parameter.KEYWORD_ONLY, default=None)
               for k in fit_names if k != "**"]
    if "**" in fit_names:
        params.append(inspect.Parameter("kwargs", inspect.Parameter.VAR_KEYWORD))
    fit.__signature__ = inspect.Signature(params)  # type: ignore[attr-defined]
    namespace["fit"] = fit
    name = "Instrumented_" + "_".join(str(x).replace("*", "kw") for x in (kind, int(proba), int(decision), *fit_names, family, density))
    cls = type(name, bases, namespace)
    _CLASSES[spec] = cls
    globals()[name] = cls
    return cls


def _rebuild(spec: tuple, state: dict[str, Any]) -> Any:
    obj = _wrapper_class(spec).__new__(_wrapper_class(spec))
    obj.__setstate__(state)
    return obj


def instrument(learner: Any) -> Any:
    """Wrap ``learner`` so each of its calls is timed and logged; the library routes the wrapper
    exactly as it routes ``learner``."""
    return _wrapper_class(_spec(learner))(estimator=learner)


def unwrap(learner: Any) -> Any:
    return learner.estimator if isinstance(learner, _InstrumentedBase) else learner


# --------------------------------------------------------------------------------------------
# Learner sets per cell
# --------------------------------------------------------------------------------------------


def learner_set(name: str, *, truth: str | None = None, seed: int = 0, catboost_threads: int = 4,
                instrumented: bool = True, catboost_iterations: int = 500) -> dict[str, Any]:
    """The learners of a cell: ``"L0"``, ``"L0-donsker"``, ``"L1"``, ``"oracle"``,
    ``"oracle-known"`` or ``"default"`` (``None``, the library's default library).

    Returns a dict by role: ``"outcome_regression"`` and ``"outcome_classification"`` (the
    outcome regression of a continuous or a binary outcome), ``"treatment"`` (the propensity),
    and ``"regression"`` and ``"classification"`` for every other nuisance (pseudo-outcomes,
    censoring, missingness). An oracle set has oracles for the outcome and treatment roles only;
    its other roles raise :class:`OracleLayoutError` when fitted.
    """
    if name == "default":
        return dict.fromkeys(ROLES)
    if name in ("L0", "L0-donsker"):
        reg, cls = (l0(t, donsker=name == "L0-donsker") for t in ("regression", "classification"))
        out = {"outcome_regression": reg, "outcome_classification": cls, "treatment": cls,
               "regression": reg, "classification": cls}
    elif name == "L1":
        reg, cls = (l1(t, seed=seed, thread_count=catboost_threads, iterations=catboost_iterations)
                    for t in ("regression", "classification"))
        out = {"outcome_regression": reg, "outcome_classification": cls, "treatment": cls,
               "regression": reg, "classification": cls}
    elif name in ("oracle", "oracle-known"):
        if truth is None:
            raise ValueError("oracle learners need the registered truth's name")
        known = name == "oracle-known"
        out = {
            "outcome_regression": (KnownOracleOutcome if known else OracleOutcome)(truth),
            "outcome_classification": (KnownOracleOutcomeClassifier if known else OracleOutcomeClassifier)(truth),
            "treatment": (KnownOraclePropensity if known else OraclePropensity)(truth),
            "regression": OracleUnavailable("regression"),
            "classification": OracleUnavailable("classification"),
        }
    else:
        raise ValueError(f"unknown learner set {name!r}")
    # Distinct objects per role, so instrumentation and fitting never share state.
    out = {k: clone(v) for k, v in out.items()}
    return {t: instrument(v) for t, v in out.items()} if instrumented else out


ROLES = ("outcome_regression", "outcome_classification", "treatment", "regression", "classification")


def summarize_calls(calls: list[dict[str, Any]], start: float | None = None,
                    end: float | None = None) -> dict[str, Any]:
    """Learner time inside a window: the summed call seconds, the wall time their union covers
    (equal for serial fits; smaller under ``n_jobs > 1``), and call and row counts."""
    window = [c for c in calls if (start is None or c["t0"] >= start) and (end is None or c["t0"] <= end)]
    intervals = sorted((c["t0"], c["t0"] + c["seconds"]) for c in window)
    union = 0.0
    cur_start = cur_end = None
    for a, b in intervals:
        if cur_end is None or a > cur_end:
            if cur_end is not None:
                union += cur_end - cur_start
            cur_start, cur_end = a, b
        else:
            cur_end = max(cur_end, b)
    if cur_end is not None:
        union += cur_end - cur_start
    out: dict[str, Any] = {
        "learner_seconds_sum": sum(c["seconds"] for c in window),
        "learner_seconds_union": union,
        "calls": len(window),
    }
    for kind in ("fit", "predict", "predict_proba"):
        sub = [c for c in window if c["call"] == kind]
        out[f"{kind}_calls"] = len(sub)
        out[f"{kind}_rows"] = sum(c["rows"] for c in sub)
        out[f"{kind}_seconds"] = sum(c["seconds"] for c in sub)
    return out


def read_logs(directory: str) -> list[dict[str, Any]]:
    calls: list[dict[str, Any]] = []
    if not directory or not os.path.isdir(directory):
        return calls
    for name in sorted(os.listdir(directory)):
        if name.startswith("learner-") and name.endswith(".jsonl"):
            with open(os.path.join(directory, name), encoding="utf-8") as handle:
                calls.extend(json.loads(line) for line in handle if line.strip())
    return calls
