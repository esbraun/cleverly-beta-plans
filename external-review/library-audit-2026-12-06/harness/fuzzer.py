"""The composition fuzzer (plan C4): every design, estimand, method and option either fits or
refuses cleanly.

    $PY -m harness fuzz --out $SCRATCH/fuzz [--n 600] [--only point-bin-bin,...] [--timeout 120]

For each **case** (a law and its design), each **estimand** the case can state, each method
``available_methods()`` names (available or not), and each **option set** of :data:`OPTIONS`,
it records one line of ``fuzz.jsonl``:

- ``identify``: the identification outcome (``ok``, or the exception);
- ``available``: what ``available_methods()`` says of the method (and its refusal text);
- ``plan``: ``planned_fits`` outcome: ``ok`` with the count, or the exception;
- ``fit``: ``estimate`` outcome: ``fit``, ``refused`` (a ``CleverlyError``, with its class, its
  ``Refusal`` reason and message), ``crash`` (any other exception, with the innermost cleverly
  frame), or ``timeout``;
- ``learner_calls`` and ``learner_fits``: learner calls and fits the attempt made, read from the
  instrumentation's logs (worker processes included), so a refusal after learner work shows;
- ``first_attempt``: when the harness's own learner set made the method refuse (a learner the
  method would ignore, or two keywords naming one fit), that refusal, and the attempt is
  retried with the learners the method takes;
- ``estimates``: each estimate's name, value, standard error and support label;
- ``support_records``: the library's own support classification of the fit (row id, nearest
  row, conditions, classifier errors), from its ``CLEVERLY_SUPPORT_RECORD`` record;
- ``surfaces``: whether ``summary()``, ``to_frame()`` and ``plot()`` ran on the result, and
  the ``capabilities`` of its ``diagnostics`` and ``sensitivity`` facades.

``fuzz.md`` lists, for the rows to read on their surfaces (it judges nothing):

- crashes (a non-``CleverlyError`` exception from identify, plan or fit);
- fits of a method ``available_methods()`` marks unavailable;
- methods ``available_methods()`` marks available that refuse under the default options;
- plan and fit disagreeing (one refuses, the other does not, or they refuse differently);
- refusals after learner work (C4: refuse before any expensive work);
- results with no estimates, a non-finite estimate, or no standard error; a surface
  (``summary``, ``to_frame``, ``plot``) that raised; support classifier failures;
- timeouts, and methods that never fitted in any case;
- and, unlisted but tabulated, every refusal by case, method and message.

The learners are L0 (least squares or logistic on five columns), instrumented. Each attempt has
a wall limit (SIGALRM, raising a ``BaseException`` so the library's ``except Exception`` sites
cannot swallow it); a timeout is recorded, not retried.

The grid is partial, and rows extend it: ``CASES``, the estimand table in :func:`_estimand` and
:data:`OPTIONS` are plain tables. Not covered yet: ``MSMProjection``, ``BackdoorMeanContrast``
built by hand, repeated outcomes, two-phase samples, competing risks, and the method-specific
engine settings beyond those in :data:`OPTIONS`.
"""

from __future__ import annotations

import json
import os
import signal
import time
import traceback
import warnings
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import numpy as np

# --------------------------------------------------------------------------------------------
# The grid
# --------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Case:
    name: str
    family: str
    data: dict[str, Any]
    design: str
    estimands: tuple[str, ...]
    binary_outcome: bool = True
    roles: tuple[str, ...] = ("outcome_learner", "treatment_learner")
    design_extra: dict[str, Any] = field(default_factory=dict)
    frame_hook: Callable[[Any], dict[str, Any]] | None = None  # adds columns, returns design keys
    design_drop: tuple[str, ...] = ()  # law design keys the case's design does not take


def _weights(frame: Any) -> dict[str, Any]:
    rng = np.random.default_rng(11)
    frame["w"] = rng.uniform(0.5, 2.0, len(frame))
    return {"weights": "w"}


def _trial_source(frame: Any) -> dict[str, Any]:
    rng = np.random.default_rng(13)
    frame["S"] = (rng.uniform(size=len(frame)) < 0.5).astype(int)
    return {"source": "S"}


def _case_control(frame: Any) -> dict[str, Any]:
    import cleverly

    return {"case_control": cleverly.CaseControl(prevalence=float(frame["Y"].mean()))}


POINT_BIN = ("ate", "att", "atc", "rr", "or", "mean1", "natural", "par", "paf", "cate", "incremental",
             "learned_rule", "optimal_rule", "learned_rule_contrast", "optimal_rule_contrast",
             "shift_mean")
POINT_CONT_Y = ("ate", "att", "mean1", "natural", "par", "cate", "learned_rule")
MULTI = ("ate_ref0", "mean2", "rr_ref0", "natural", "att_ref0")
DOSE = ("shift_mean", "shift_effect", "dose_curve", "ate", "natural")
LONG = ("regime_mean", "regime_contrast", "incremental_mean", "ate")
SURV = ("surv_contrast", "surv_mean", "ate")
CSURV = ("csurv_contrast", "csurv_mean", "ate")
MED = ("med_interventional", "med_natural", "med_incremental", "cde", "ate")
TRIAL = ("trial_ate_trial", "trial_ate_pooled", "ate")

CASES: tuple[Case, ...] = (
    Case("point-bin-bin", "point", {"p": 10}, "PointTreatment", POINT_BIN),
    Case("point-bin-cont", "point", {"p": 10, "outcome": "continuous"}, "PointTreatment",
         POINT_CONT_Y, binary_outcome=False),
    Case("point-bin-bounded", "point", {"p": 10, "outcome": "bounded"}, "PointTreatment",
         POINT_CONT_Y, binary_outcome=False),
    Case("point-multi-bin", "point", {"p": 10, "treatment": "multi"}, "PointTreatment", MULTI),
    Case("point-dose-bin", "point", {"p": 10, "treatment": "continuous"}, "PointTreatment", DOSE),
    Case("point-missing-y", "point", {"p": 10, "missing_outcome": True}, "PointTreatment",
         POINT_BIN[:9], roles=("outcome_learner", "treatment_learner", "missingness_learner")),
    Case("point-cluster", "point", {"p": 10, "clusters": 60}, "PointTreatment", POINT_BIN[:9]),
    Case("point-weights", "point", {"p": 10}, "PointTreatment", POINT_BIN[:9], frame_hook=_weights),
    Case("point-weak-overlap", "point", {"p": 10, "overlap": "weak"}, "PointTreatment", ("ate", "att")),
    Case("point-big-category", "point", {"p": 10, "big_category": True}, "PointTreatment", ("ate",)),
    Case("point-case-control", "point", {"p": 10}, "PointTreatment", ("ate", "rr", "or", "mean1"),
         frame_hook=_case_control),
    Case("point-trial-external", "point", {"p": 10}, "TrialWithExternalData", TRIAL,
         frame_hook=_trial_source, design_drop=("treatment_kind",)),
    Case("long-codes", "longitudinal", {"p": 10, "nodes": 3, "time_varying": 2, "categorical": "codes"},
         "LongitudinalTreatment", LONG,
         roles=("outcome_learner", "treatment_learner", "censoring_learner", "pseudo_learner")),
    Case("long-category", "longitudinal", {"p": 10, "nodes": 3, "time_varying": 2},
         "LongitudinalTreatment", ("regime_contrast",),
         roles=("outcome_learner", "treatment_learner", "censoring_learner", "pseudo_learner")),
    Case("surv-codes", "discrete_survival", {"p": 10, "intervals": 8, "categorical": "codes"},
         "TimeToEvent", SURV, roles=("outcome_learner", "treatment_learner", "pseudo_learner",
                                      "censoring_learner"),
         design_extra={"grid": tuple(range(1, 9))}),
    Case("surv-category", "discrete_survival", {"p": 10, "intervals": 8}, "TimeToEvent",
         ("surv_contrast",), roles=("outcome_learner", "treatment_learner", "pseudo_learner"),
         design_extra={"grid": tuple(range(1, 9))}),
    Case("csurv-codes", "continuous_survival", {"p": 10, "categorical": "codes"}, "TimeToEvent", CSURV,
         roles=("outcome_learner", "treatment_learner", "censoring_learner")),
    Case("med-binary", "mediation", {"p": 10}, "MediatedTreatment", MED, binary_outcome=False,
         roles=("outcome_learner", "treatment_learner", "intermediate_learner", "pseudo_learner")),
    Case("med-multi", "mediation", {"p": 10, "mediator": "multi"}, "MediatedTreatment",
         MED[:2], binary_outcome=False,
         roles=("outcome_learner", "treatment_learner", "intermediate_learner", "pseudo_learner")),
)


def _estimand(name: str) -> Any:
    import cleverly
    from cleverly.bases import Linear, Modifiers
    from cleverly.dose_response import DoseResponse
    from cleverly.interventions import Incremental, Shift

    table: dict[str, Callable[[], Any]] = {
        "ate": lambda: cleverly.ATE(),
        "att": lambda: cleverly.ATT(),
        "atc": lambda: cleverly.ATC(),
        "rr": lambda: cleverly.RiskRatio(),
        "or": lambda: cleverly.OddsRatio(),
        "mean1": lambda: cleverly.CounterfactualMean(1),
        "mean2": lambda: cleverly.CounterfactualMean(2),
        "natural": lambda: cleverly.NaturalCourseMean(),
        "par": lambda: cleverly.PopulationAttributableRisk(),
        "paf": lambda: cleverly.PopulationAttributableFraction(),
        "ate_ref0": lambda: cleverly.ATE(reference=0),
        "rr_ref0": lambda: cleverly.RiskRatio(reference=0),
        "att_ref0": lambda: cleverly.ATT(reference=0),
        "incremental": lambda: cleverly.IncrementalEffect([Incremental(2.0)]),
        "learned_rule": lambda: cleverly.LearnedRuleValue(),
        "optimal_rule": lambda: cleverly.OptimalRuleValue(),
        "learned_rule_contrast": lambda: cleverly.LearnedRuleContrast(against=0),
        "shift_mean": lambda: cleverly.ModifiedTreatmentPolicy([Shift(0.5, cap=None)]),
        "shift_effect": lambda: cleverly.ModifiedTreatmentPolicyEffect([Shift(0.5, cap=None)]),
        "regime_mean": lambda: cleverly.RegimeMean({"always": 1, "never": 0}),
        "regime_contrast": lambda: cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never"),
        "incremental_mean": lambda: cleverly.IncrementalMean([Incremental(2.0)]),
        "surv_contrast": lambda: cleverly.RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0",
                                                         horizons=(3, 6)),
        "surv_mean": lambda: cleverly.RegimeMean({"arm1": 1, "arm0": 0}, horizons=(3, 6)),
        "csurv_contrast": lambda: cleverly.RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0",
                                                          horizons=(1.0, 2.0)),
        "csurv_mean": lambda: cleverly.RegimeMean({"arm1": 1, "arm0": 0}, horizons=(1.0, 2.0)),
        "med_interventional": lambda: cleverly.InterventionalMediation(),
        "med_natural": lambda: cleverly.NaturalMediation(),
        "med_incremental": lambda: cleverly.IncrementalMediation([Incremental(2.0)]),
        "cate": lambda: cleverly.ConditionalContrast(Modifiers(["x002"]), model=Linear(["x002"])),
        "optimal_rule_contrast": lambda: cleverly.OptimalRuleContrast(against=0),
        "dose_curve": lambda: cleverly.DoseResponseCurve(
            DoseResponse(doses=(-0.5, 0.5), bandwidths=(0.8,), support=(-2.0, 2.0))),
        "cde": lambda: cleverly.ControlledDirectEffect(intermediate=0.0, contrast=cleverly.ATE()),
        "trial_ate_trial": lambda: cleverly.TrialATE(population="trial"),
        "trial_ate_pooled": lambda: cleverly.TrialATE(population="pooled"),
    }
    return table[name]()


#: Option sets tried on every method. ``q_bounds`` is filled from the observed outcome range of a
#: non-binary outcome (the declared-support refusal is itself recorded in the default set).
OPTIONS: dict[str, dict[str, Any]] = {
    "default": {},
    "in_sample": {"cross_fit": False},
    "simultaneous": {"simultaneous": True},
    "q_bounds": {"q_bounds": "observed"},
    "bootstrap": {"n_bootstrap": 20},
    "linear_fluctuation": {"fluctuation": "linear"},
    "repeated_splits": {"repeats": 2},
    "two_jobs": {"n_jobs": 2},
}

#: Learner keywords each method takes no learner for: the harness drops them up front (a method
#: refuses a learner it would ignore). A refusal naming another such keyword is retried once
#: without it (see :func:`_retry_without`).
METHOD_DROPS: dict[str, tuple[str, ...]] = {
    "adaptive_iptw": ("outcome_learner",),  # its reduced regression is the method object's
}

ROLE_TASKS = {
    "outcome_learner": "outcome",
    "treatment_learner": "classification",
    "pseudo_learner": "regression",
    "censoring_learner": "classification",
    "missingness_learner": "classification",
    "intermediate_learner": "classification",
}


# --------------------------------------------------------------------------------------------
# Running
# --------------------------------------------------------------------------------------------


class _Timeout(BaseException):  # noqa: N818 - not an Exception, so no library handler eats it
    pass


def _alarm(signum: int, frame: Any) -> None:
    raise _Timeout()


def _innermost_cleverly_frame(exc: BaseException) -> str | None:
    frames = traceback.extract_tb(exc.__traceback__)
    for fr in reversed(frames):
        if "/cleverly/" in fr.filename and "/harness/" not in fr.filename:
            return f"{fr.filename.split('/src/')[-1]}:{fr.lineno} {fr.name}"
    return None


def _harness_frame(exc: BaseException) -> bool:
    """Whether the innermost frame is the harness's own code (a harness crash, not the library's)."""
    frames = traceback.extract_tb(exc.__traceback__)
    return bool(frames) and "/harness/" in frames[-1].filename


def _misuse_templates() -> dict[str, tuple[str, ...]]:
    """The library's own refusal texts that blame the harness's learner set, mapped to the
    keywords to drop. Only these exact texts trigger a retry, so a genuine composition refusal
    that happens to share words is never retried."""
    from cleverly.estimators.iptw import LEARNER_PAIR_REFUSAL
    from cleverly.riesz._refusals import mechanism_learner_refusal

    mechanisms = ("treatment_learner", "censoring_learner", "missingness_learner")
    out = {LEARNER_PAIR_REFUSAL.condition: ("outcome_learner",)}
    for strategy in ("direct", "provided"):
        out[mechanism_learner_refusal(strategy).condition] = mechanisms
    return out


def _retry_without(detail: dict[str, Any] | None, kwargs: dict[str, Any]) -> list[str]:
    """The learner keywords to drop after a refusal that blames the learner set."""
    detail = detail or {}
    if detail.get("reason") != "invalid_declaration":
        return []
    message = detail.get("message") or ""
    for template, roles in _misuse_templates().items():
        if message.startswith(template):
            return [k for k in roles if k in kwargs]
    return []


def _outcome(fn: Callable[[], Any], timeout: int) -> tuple[str, Any, dict[str, Any] | None]:
    from cleverly.exceptions import CleverlyError

    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(timeout)
    try:
        value = fn()
        return "ok", value, None
    except _Timeout:
        return "timeout", None, {"type": "timeout"}
    except CleverlyError as exc:
        refusal = getattr(exc, "refusal", None)
        return "refused", None, {
            "type": type(exc).__name__, "message": str(exc)[:1500],
            "reason": getattr(getattr(refusal, "reason", None), "value", None),
            "roadmap": getattr(refusal, "roadmap", None),
            "where": _innermost_cleverly_frame(exc)}
    except Exception as exc:  # noqa: BLE001 - the point of the fuzzer
        return "crash", None, {"type": type(exc).__name__, "message": str(exc)[:1500],
                               "where": _innermost_cleverly_frame(exc),
                               "harness_frame": _harness_frame(exc),
                               "traceback": traceback.format_exc()[-3000:]}
    finally:
        signal.alarm(0)


def _learners(case: Case, frame: Any) -> dict[str, Any]:
    from harness import learners as L

    out = {}
    for role in case.roles:
        task = ROLE_TASKS[role]
        if task == "outcome":
            task = "classification" if case.binary_outcome else "regression"
        out[role] = L.instrument(L.l0(task))
    return out


def _method(name: str, learners: dict[str, Any]) -> Any:
    """A method object where the name alone takes a learner the case cannot fill well; the name
    otherwise."""
    from harness import learners as L

    if name == "drtmle":
        from cleverly.methods import DRTMLEMethod

        return DRTMLEMethod(reduced_outcome_learner=L.instrument(L.l0("regression")),
                            reduced_mechanism_residual_learner=L.instrument(L.l0("regression")))
    if name == "adaptive_iptw":
        from cleverly.methods import AdaptiveIPTWMethod

        return AdaptiveIPTWMethod(reduced_outcome_learner=L.instrument(L.l0("regression")))
    return name


def _estimates(result: Any) -> list[dict[str, Any]]:
    try:
        frame = result.to_frame()
    except Exception:  # noqa: BLE001
        return []
    # Result types name the columns differently (mediation: name, estimate, std_error).
    frame = frame.rename(columns={k: v for k, v in (("name", "estimand"), ("estimate", "psi"),
                                                    ("std_error", "std_err")) if v not in frame.columns})
    keep = [c for c in ("estimand", "psi", "std_err", "support", "inference") if c in frame.columns]
    return json.loads(frame[keep].head(50).to_json(orient="records", default_handler=str))


def _surfaces(result: Any, timeout: int) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for name, fn in (("summary", lambda: str(result.summary())),
                     ("to_frame", lambda: result.to_frame()),
                     ("plot", lambda: _plot(result))):
        if not hasattr(result, name):
            out[name] = "absent"
            continue
        kind, _, detail = _outcome(fn, timeout)
        out[name] = kind if detail is None else {"outcome": kind, **{k: v for k, v in detail.items() if k != "traceback"}}
    for facade in ("diagnostics", "sensitivity"):
        kind, value, detail = _outcome(lambda f=facade: [(c.operation, bool(c.available), str(c.status), c.execution, c.cost) for c in getattr(result, f).capabilities], timeout)
        out[f"{facade}_capabilities"] = value if kind == "ok" else {"outcome": kind, **(detail or {})}
    return out


def _plot(result: Any) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    result.plot()
    plt.close("all")


def run_case(case: Case, n: int, timeout: int, handle: Any, seed: int = 0,
             current: str | None = None) -> list[dict[str, Any]]:
    import cleverly
    from harness import data

    records = []

    def build() -> Any:
        frame, truth = data.make(case.family, **{**case.data, "n": n, "seed": seed, "n_truth": 5_000})
        design_keys = {k: v for k, v in truth.design.items() if k not in case.design_drop}
        if case.frame_hook:
            design_keys.update(case.frame_hook(frame))
        design_keys.update(case.design_extra)
        design = getattr(cleverly, case.design)(**design_keys)
        return frame, truth, cleverly.CausalStudy(frame, design=design)

    kind, built, detail = _outcome(build, timeout)
    if kind != "ok":  # a refusal or crash at data or study construction is a record, not an abort
        rec = {"case": case.name, "estimand": None, "n": n, "stage": "study",
               "identify": kind, "detail": detail}
        handle.write(json.dumps(rec, default=str) + "\n")
        return [rec]
    frame, truth, study = built
    y = frame[truth.design["outcome"]] if "outcome" in truth.design else None
    observed = None if y is None else (float(np.nanmin(y)), float(np.nanmax(y)))
    for est_name in case.estimands:
        base = {"case": case.name, "estimand": est_name, "n": n}
        kind, effect, detail = _outcome(lambda e=est_name: study.identify(_estimand(e)), timeout)
        if kind != "ok":
            rec = {**base, "stage": "identify", "identify": kind, "detail": detail}
            records.append(rec)
            handle.write(json.dumps(rec, default=str) + "\n")
            continue
        kind, methods, detail = _outcome(effect.available_methods, timeout)
        if kind != "ok":
            rec = {**base, "stage": "available_methods", "available_methods": kind, "detail": detail}
            records.append(rec)
            handle.write(json.dumps(rec, default=str) + "\n")
            continue
        for m in methods:
            memory_error = False
            for opt_name, opts in OPTIONS.items():
                if opt_name == "q_bounds" and (case.binary_outcome or observed is None):
                    continue
                if memory_error:  # the method exhausted memory on this estimand: record, don't retry
                    rec = {**base, "method": m.name, "options": opt_name, "available": bool(m.available),
                           "fit": "skipped", "fit_detail": {"type": "skipped",
                                                            "message": "an earlier option set raised MemoryError"}}
                    records.append(rec)
                    handle.write(json.dumps(rec, default=str) + "\n")
                    continue
                if current:
                    with open(current, "w", encoding="utf-8") as mark:
                        json.dump({**base, "method": m.name, "options": opt_name,
                                   "available": bool(m.available)}, mark)
                opts = dict(opts)
                if opts.get("q_bounds") == "observed":
                    opts["q_bounds"] = observed
                learners = _learners(case, frame)
                for role in METHOD_DROPS.get(m.name, ()):
                    learners.pop(role, None)
                method = _method(m.name, learners)
                kwargs = {**learners, **opts, "random_state": seed}
                first_attempt = None
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    for _attempt in range(2):
                        p_kind, planned, p_detail = _outcome(lambda: effect.planned_fits(method, **kwargs), timeout)
                        support_mark = _support_offsets()
                        log_mark = _log_offsets()
                        t0 = time.perf_counter()
                        f_kind, result, f_detail = _outcome(lambda: effect.estimate(method, **kwargs), timeout)
                        seconds = time.perf_counter() - t0
                        calls = _new_log_lines(log_mark)
                        support = _new_support_lines(support_mark)
                        drop = _retry_without(f_detail, kwargs) if f_kind == "refused" and first_attempt is None else []
                        if not drop:
                            break
                        first_attempt = {"dropped": drop, "refusal": {k: v for k, v in f_detail.items() if k != "traceback"},
                                         "learner_fits": sum(c["call"] == "fit" for c in calls)}
                        for role in drop:
                            kwargs.pop(role, None)
                    surfaces = _surfaces(result, timeout) if f_kind == "ok" else None
                rec = {
                    **base, "method": m.name, "options": opt_name,
                    "available": bool(m.available),
                    "available_refusal": None if m.refusal is None else str(m.refusal)[:600],
                    "plan": p_kind if p_detail is None else {"outcome": p_kind, **{k: v for k, v in p_detail.items() if k != "traceback"}},
                    "planned_fits": getattr(planned, "total_fits", None),
                    "fit": "fit" if f_kind == "ok" else f_kind,
                    "fit_detail": f_detail,
                    "seconds": round(seconds, 3),
                    "learner_calls": len(calls),
                    "learner_fits": sum(c["call"] == "fit" for c in calls),
                    "first_attempt": first_attempt,
                    "estimates": _estimates(result) if f_kind == "ok" else None,
                    "support_records": [_support_brief(x) for x in support][-20:],
                    "surfaces": surfaces,
                }
                records.append(rec)
                handle.write(json.dumps(rec, default=str) + "\n")
                handle.flush()
                memory_error = f_kind == "crash" and (f_detail or {}).get("type") == "MemoryError"
                del result
    return records


def _offsets(directory: str | None, prefix: str) -> dict[str, int]:
    if not directory or not os.path.isdir(directory):
        return {}
    return {name: os.path.getsize(os.path.join(directory, name)) for name in os.listdir(directory)
            if name.startswith(prefix) and name.endswith(".jsonl")}


def _new_lines(directory: str | None, prefix: str, mark: dict[str, int]) -> list[dict[str, Any]]:
    """The JSON lines appended to ``directory``'s logs since ``mark`` (worker processes included)."""
    out: list[dict[str, Any]] = []
    for name, size in _offsets(directory, prefix).items():
        start = mark.get(name, 0)
        if size > start:
            with open(os.path.join(directory, name), encoding="utf-8") as handle:  # type: ignore[arg-type]
                handle.seek(start)
                text = handle.read()
            complete = text[: text.rfind("\n") + 1]  # a line still being written is read next time
            for line in complete.splitlines():
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    _SKIPPED["log"] += 1
    return out


#: Lines that did not parse (a run killed mid-write); reported in fuzz.md.
_SKIPPED: Counter = Counter()


def _load_lines(path: str) -> list[dict[str, Any]]:
    rows = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    _SKIPPED["fuzz.jsonl"] += 1
    return rows


def _log_offsets() -> dict[str, int]:
    from harness.learners import LOG_ENV

    return _offsets(os.environ.get(LOG_ENV), "learner-")


def _new_log_lines(mark: dict[str, int]) -> list[dict[str, Any]]:
    from harness.learners import LOG_ENV

    return _new_lines(os.environ.get(LOG_ENV), "learner-", mark)


def _support_offsets() -> dict[str, int]:
    return _offsets(os.environ.get("CLEVERLY_SUPPORT_RECORD"), "")


def _new_support_lines(mark: dict[str, int]) -> list[dict[str, Any]]:
    return _new_lines(os.environ.get("CLEVERLY_SUPPORT_RECORD"), "", mark)


def _support_brief(x: dict[str, Any]) -> dict[str, Any]:
    return {k: x.get(k) for k in ("record", "source", "label", "row", "nearest", "conditions",
                                  "statuses", "n_estimates", "error") if x.get(k) is not None}


# --------------------------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------------------------


def _same_refusal(a: Any, b: Any) -> bool:
    if not isinstance(a, dict) or not isinstance(b, dict):
        return False
    return a.get("type") == b.get("type") and a.get("message") == b.get("message")


def listing(records: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    out: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in records:
        key = {k: r.get(k) for k in ("case", "estimand", "method", "options")}
        if r.get("identify") == "crash" or r.get("available_methods") == "crash":
            out["crash in identify or available_methods"].append({**key, **(r.get("detail") or {})})
            continue
        if "fit" not in r:
            continue
        if r["fit"] == "skipped":
            out["skipped after a MemoryError on an earlier option set"].append(key)
            continue
        if "plan" not in r:  # the parent's record of a case process that died
            d = r["fit_detail"]
            out["case process died (native crash or OOM kill)"].append(
                {**key, "type": d["type"], "where": None, "message": d["message"][:300]})
            continue
        plan = r["plan"] if isinstance(r["plan"], dict) else {"outcome": r["plan"]}
        if r["fit"] == "crash" and r["fit_detail"].get("harness_frame"):
            d = r["fit_detail"]
            out["crash in the harness's own code (not the library's)"].append(
                {**key, "type": d["type"], "where": d.get("where"), "message": d["message"][:300]})
        elif r["fit"] == "crash":
            d = r["fit_detail"]
            out["crash in estimate"].append({**key, "type": d["type"], "where": d.get("where"),
                                             "message": d["message"][:300]})
        if plan.get("outcome") == "crash":
            out["crash in planned_fits"].append({**key, "type": plan.get("type"), "where": plan.get("where"),
                                                 "message": str(plan.get("message"))[:300]})
        if r["fit"] == "timeout":
            out["timeout"].append(key)
        if r["fit"] == "fit" and not r["available"]:
            out["fit although available_methods says unavailable"].append({**key, "refusal": r["available_refusal"]})
        if r["fit"] == "refused" and r["available"] and r.get("options") == "default":
            d = r["fit_detail"] or {}
            out["refused under default options although available_methods says available"].append(
                {**key, "type": d.get("type"), "where": d.get("where"), "message": str(d.get("message"))[:300]})
        for x in r.get("support_records") or []:
            if x.get("record") == "classification_error":
                out["support classifier failed (label falls back to experimental)"].append(
                    {**key, "type": "classification_error", "where": x.get("source"),
                     "message": str(x.get("error"))[:300]})
        plan_refused = plan.get("outcome") == "refused"
        fit_refused = r["fit"] == "refused"
        if plan_refused != fit_refused and r["fit"] != "crash" and plan.get("outcome") != "crash":
            out["planned_fits and estimate disagree"].append(
                {**key, "plan": plan.get("outcome"), "fit": r["fit"],
                 "message": str((r["fit_detail"] or plan).get("message"))[:300]})
        elif plan_refused and fit_refused and not _same_refusal(plan, r["fit_detail"]):
            out["planned_fits and estimate refuse differently"].append(
                {**key, "plan": str(plan.get("message"))[:200], "fit": str(r["fit_detail"].get("message"))[:200]})
        first = r.get("first_attempt")
        if first:
            ref = first.get("refusal") or {}
            out["retried without learners the method refused (harness's learner set)"].append(
                {**key, "type": ref.get("type"), "where": ", ".join(first.get("dropped") or []),
                 "message": str(ref.get("message"))[:200]})
            if first.get("learner_fits"):
                out["refused after learner work"].append({**key, "learner_fits": first["learner_fits"],
                                                          "type": ref.get("type"), "where": ref.get("where"),
                                                          "message": "(first attempt) " + str(ref.get("message"))[:180]})
        if fit_refused and r.get("learner_fits", r["learner_calls"]):
            out["refused after learner work"].append({**key, "learner_fits": r.get("learner_fits"),
                                                      "where": r["fit_detail"].get("where"),
                                                      "message": r["fit_detail"]["message"][:200]})
        if r["fit"] == "fit":
            if not r["estimates"]:
                out["result with no estimates"].append(key)
            for e in r["estimates"] or []:
                psi, se = e.get("psi"), e.get("std_err")
                if not _finite(psi):
                    out["estimate not finite or missing"].append({**key, "estimate": e.get("estimand"), "psi": psi})
                elif not _finite(se) and _supplies_inference(e.get("inference")):
                    out["estimate with no finite standard error"].append(
                        {**key, "estimate": e.get("estimand"), "std_err": se, "inference": e.get("inference"),
                         "support": e.get("support")})
            for surface, value in (r["surfaces"] or {}).items():
                if isinstance(value, dict) and value.get("outcome") in ("crash", "timeout"):
                    out[f"{surface} raised on a fitted result"].append({**key, "type": value.get("type"),
                                                                       "where": value.get("where"),
                                                                       "message": str(value.get("message"))[:200]})
    fitted = {r.get("method") for r in records if r.get("fit") == "fit"}
    tried = {r.get("method") for r in records if r.get("method")}
    for method in sorted(tried - fitted):
        out["method never fitted in any case or option set"].append({"method": method})
    return dict(out)


def _supplies_inference(status: Any) -> bool:
    from cleverly._inference_status import supplies_inference

    try:
        return status is not None and bool(supplies_inference(str(status)))
    except Exception:  # noqa: BLE001 - an unknown status is listed, not dropped
        return True


def _finite(value: Any) -> bool:
    try:
        return value is not None and bool(np.isfinite(float(value)))
    except (TypeError, ValueError):
        return False


def refusal_table(records: list[dict[str, Any]]) -> list[str]:
    """Every refusal, grouped by case, method, reason and message (a refusal is not a finding, but
    a row reading "nothing listed" should see how much of its surface refused)."""
    groups = Counter()
    for r in records:
        if r.get("fit") == "refused":
            d = r["fit_detail"] or {}
            groups[(r["case"], r["method"], d.get("reason"), (d.get("message") or "")[:140])] += 1
    lines = ["| case | method | reason | message | attempts |", "| --- | --- | --- | --- | --- |"]
    for (case, method, reason, message), count in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1], -kv[1])):
        lines.append(f"| {case} | {method} | {reason} | {message.replace('|', '/')} | {count} |")
    return lines


def render(records: list[dict[str, Any]]) -> str:
    fits = [r for r in records if "fit" in r]
    counts = Counter(r["fit"] for r in fits)
    labels = Counter(e.get("support") for r in fits if r.get("estimates") for e in r["estimates"])
    lines = ["# Composition fuzzer", "",
             f"{len(records)} records, {len(fits)} attempted fits: "
             + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())),
             "", "Labels of fitted estimates: " + ", ".join(f"{k} {v}" for k, v in sorted(labels.items(), key=str)),
             "", "## Listed for the rows (the fuzzer judges nothing)", ""]
    listed = listing(records)
    if not listed:
        lines.append("Nothing listed.")
    for title, items in listed.items():
        lines += [f"### {title} ({len(items)})", ""]
        groups = Counter((i.get("type"), i.get("where"), (i.get("message") or "")[:120]) for i in items) \
            if items and "message" in items[0] else None
        if groups:
            for (typ, where, msg), count in groups.most_common(60):
                example = next(i for i in items if (i.get("type"), i.get("where"), (i.get("message") or "")[:120]) == (typ, where, msg))
                lines.append(f"- {count} x `{typ}` at `{where}`: {msg} (e.g. {example.get('case')} / "
                             f"{example.get('estimand')} / {example.get('method')} / {example.get('options')})")
        else:
            lines += [f"- `{i}`" for i in items[:200]]
        lines.append("")
    if _SKIPPED:
        lines += [f"Lines that did not parse and were skipped: {dict(_SKIPPED)}", ""]
    lines += ["## Refusals (not findings; how much of each surface refused)", "", *refusal_table(records), ""]
    return "\n".join(lines) + "\n"


def main(out: str, n: int = 600, only: list[str] | None = None, timeout: int = 120,
         memory_gb: float = 10.0, child: bool = False) -> int:
    """Run the grid, one child process per case, then write ``fuzz.md``.

    Each case runs in its own process (``child=True``), so a native crash (a segmentation fault
    in compiled code) or the kernel's OOM killer loses only that case's remaining attempts: the
    parent records the attempt in flight (``current.json``) as a crash naming the exit status,
    and moves on. ``memory_gb`` caps a child's address space (``RLIMIT_AS``), so an attempt that
    would exhaust the machine raises ``MemoryError``, recorded as a crash; the case then skips
    that method's remaining option sets for the estimand (recorded as ``skipped``)."""
    import subprocess
    import sys

    if child:
        return _run_cases(out, n, only, timeout, memory_gb)
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "fuzz.jsonl")
    marker = os.path.join(out, "done.txt")
    finished = set(open(marker).read().split()) if os.path.exists(marker) else set()
    for case in CASES:
        if (only and case.name not in only) or case.name in finished:
            continue
        current = os.path.join(out, "current.json")
        if os.path.exists(current):
            os.remove(current)
        cmd = [sys.executable, "-m", "harness", "fuzz", "--out", out, "--only", case.name, "--n", str(n),
               "--timeout", str(timeout), "--memory-gb", str(memory_gb), "--child"]
        code = subprocess.run(cmd, check=False).returncode
        if code != 0:
            attempt = json.load(open(current, encoding="utf-8")) if os.path.exists(current) else {"case": case.name}
            rec = {**attempt, "fit": "crash",
                   "fit_detail": {"type": f"process died (exit status {code})",
                                  "message": "the case's process ended without a Python exception (a native "
                                             "crash, or the OOM killer); the attempt named here was in flight, "
                                             "and the case's later attempts did not run",
                                  "where": None}}
            with open(path, "a", encoding="utf-8") as handle:
                handle.write(json.dumps(rec, default=str) + "\n")
            with open(marker, "a", encoding="utf-8") as handle:
                handle.write(case.name + "\n")
            print(f"{case.name}: process died (exit {code}) during {attempt}", flush=True)
    records = _load_lines(path) if os.path.exists(path) else []
    text = render(records)
    with open(os.path.join(out, "fuzz.md"), "w", encoding="utf-8") as handle:
        handle.write(text)
    print(text[:8000])
    return 0


def _run_cases(out: str, n: int, only: list[str] | None, timeout: int, memory_gb: float) -> int:
    import resource

    from harness.learners import LOG_ENV

    if memory_gb:
        cap = int(memory_gb * 2**30)
        resource.setrlimit(resource.RLIMIT_AS, (cap, cap))
    os.makedirs(out, exist_ok=True)
    os.environ.setdefault("MPLBACKEND", "Agg")
    # Set before any worker pool starts, so process workers log and record too.
    os.environ[LOG_ENV] = os.path.join(out, "learner-logs")
    os.makedirs(os.environ[LOG_ENV], exist_ok=True)
    os.environ["CLEVERLY_SUPPORT_RECORD"] = os.path.join(out, "support-record")
    path = os.path.join(out, "fuzz.jsonl")
    marker = os.path.join(out, "done.txt")
    finished = set(open(marker).read().split()) if os.path.exists(marker) else set()
    if os.path.exists(path):  # drop partial records of unfinished cases (and lines cut mid-write)
        old = _load_lines(path)
        with open(path, "w", encoding="utf-8") as handle:
            handle.writelines(json.dumps(r, default=str) + "\n" for r in old if r["case"] in finished)
    cases = [c for c in CASES if (not only or c.name in only) and c.name not in finished]
    with open(path, "a", encoding="utf-8") as handle:
        for case in cases:
            t0 = time.perf_counter()
            recs = run_case(case, n, timeout, handle, current=os.path.join(out, "current.json"))
            with open(marker, "a", encoding="utf-8") as done:
                done.write(case.name + "\n")
            tally = Counter(r.get("fit", r.get("identify")) for r in recs)
            print(f"{case.name}: {len(recs)} records {dict(tally)} [{time.perf_counter() - t0:.0f}s]", flush=True)
    return 0
