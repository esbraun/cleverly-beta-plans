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
- ``learner_calls``: learner calls the attempt made (from the instrumentation), so a refusal
  after learner work shows;
- ``estimates``: each estimate's name, value, support label, reason and evidence;
- ``surfaces``: whether ``summary()``, ``to_frame()`` and ``plot()`` ran on the result, and
  the ``capabilities`` of its ``diagnostics`` and ``sensitivity`` facades.

``fuzz.md`` lists, for the rows to read on their surfaces (it judges nothing):

- crashes (a non-``CleverlyError`` exception from identify, plan or fit);
- fits of a method ``available_methods()`` marks unavailable;
- plan and fit disagreeing (one refuses, the other does not, or they refuse differently);
- refusals after learner work (C4: refuse before any expensive work);
- results with no estimates; a surface (``summary``, ``to_frame``, ``plot``) that raised;
- timeouts.

The learners are L0 (least squares or logistic on five columns), instrumented. Each attempt has
a wall limit (SIGALRM); a timeout is recorded, not retried. The grid is a starting set that rows
extend: ``CASES`` and ``ESTIMANDS`` are plain tables.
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


def _weights(frame: Any) -> dict[str, Any]:
    rng = np.random.default_rng(11)
    frame["w"] = rng.uniform(0.5, 2.0, len(frame))
    return {"weights": "w"}


POINT_BIN = ("ate", "att", "atc", "rr", "or", "mean1", "natural", "par", "paf", "incremental",
             "learned_rule", "optimal_rule", "learned_rule_contrast", "shift_mean")
POINT_CONT_Y = ("ate", "att", "mean1", "natural", "par", "learned_rule")
MULTI = ("ate_ref0", "mean2", "rr_ref0", "natural", "att_ref0")
DOSE = ("shift_mean", "shift_effect", "ate", "natural")
LONG = ("regime_mean", "regime_contrast", "incremental_mean", "ate")
SURV = ("surv_contrast", "surv_mean", "ate")
CSURV = ("csurv_contrast", "csurv_mean", "ate")
MED = ("med_interventional", "med_natural", "med_incremental", "ate")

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
    }
    return table[name]()


#: Option sets tried on every method. ``q_bounds`` is filled from the observed outcome range of a
#: non-binary outcome (the declared-support refusal is itself recorded in the default set).
OPTIONS: dict[str, dict[str, Any]] = {
    "default": {},
    "in_sample": {"cross_fit": False},
    "simultaneous": {"simultaneous": True},
    "q_bounds": {"q_bounds": "observed"},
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


class _Timeout(Exception):
    pass


def _alarm(signum: int, frame: Any) -> None:
    raise _Timeout()


def _innermost_cleverly_frame(exc: BaseException) -> str | None:
    frames = traceback.extract_tb(exc.__traceback__)
    for fr in reversed(frames):
        if "/cleverly/" in fr.filename and "/harness/" not in fr.filename:
            return f"{fr.filename.split('/src/')[-1]}:{fr.lineno} {fr.name}"
    return None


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
    keep = [c for c in ("estimand", "psi", "std_err", "support", "support_reason", "support_evidence",
                        "support_row") if c in frame.columns]
    return json.loads(frame[keep].head(50).to_json(orient="records", default_handler=str))


def _surfaces(result: Any, timeout: int) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for name, fn in (("summary", lambda: str(result.summary())),
                     ("to_frame", lambda: result.to_frame()),
                     ("plot", lambda: _plot(result))):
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

    if not hasattr(result, "plot"):
        raise AttributeError("no plot()")
    result.plot()
    plt.close("all")


def run_case(case: Case, n: int, timeout: int, handle: Any, seed: int = 0) -> list[dict[str, Any]]:
    import cleverly
    from harness import data
    from harness import learners as L

    records = []
    frame, truth = data.make(case.family, **{**case.data, "n": n, "seed": seed, "n_truth": 5_000})
    design_keys = dict(truth.design)
    if case.frame_hook:
        design_keys.update(case.frame_hook(frame))
    design_keys.update(case.design_extra)
    design = getattr(cleverly, case.design)(**design_keys)
    study = cleverly.CausalStudy(frame, design=design)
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
            for opt_name, opts in OPTIONS.items():
                if opt_name == "q_bounds" and (case.binary_outcome or observed is None):
                    continue
                opts = dict(opts)
                if opts.get("q_bounds") == "observed":
                    opts["q_bounds"] = observed
                learners = _learners(case, frame)
                method = _method(m.name, learners)
                kwargs = {**learners, **opts, "random_state": seed}
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    p_kind, planned, p_detail = _outcome(lambda: effect.planned_fits(method, **kwargs), timeout)
                    before = len(L.CALLS)
                    t0 = time.perf_counter()
                    f_kind, result, f_detail = _outcome(lambda: effect.estimate(method, **kwargs), timeout)
                    seconds = time.perf_counter() - t0
                    calls = len(L.CALLS) - before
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
                    "learner_calls": calls,
                    "estimates": _estimates(result) if f_kind == "ok" else None,
                    "surfaces": surfaces,
                }
                records.append(rec)
                handle.write(json.dumps(rec, default=str) + "\n")
                handle.flush()
                del result
    return records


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
        plan = r["plan"] if isinstance(r["plan"], dict) else {"outcome": r["plan"]}
        if r["fit"] == "crash":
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
        plan_refused = plan.get("outcome") == "refused"
        fit_refused = r["fit"] == "refused"
        if plan_refused != fit_refused and r["fit"] != "crash" and plan.get("outcome") != "crash":
            out["planned_fits and estimate disagree"].append(
                {**key, "plan": plan.get("outcome"), "fit": r["fit"],
                 "message": str((r["fit_detail"] or plan).get("message"))[:300]})
        elif plan_refused and fit_refused and not _same_refusal(plan, r["fit_detail"]):
            out["planned_fits and estimate refuse differently"].append(
                {**key, "plan": str(plan.get("message"))[:200], "fit": str(r["fit_detail"].get("message"))[:200]})
        if fit_refused and r["learner_calls"]:
            out["refused after learner work"].append({**key, "learner_calls": r["learner_calls"],
                                                      "where": r["fit_detail"].get("where"),
                                                      "message": r["fit_detail"]["message"][:200]})
        if r["fit"] == "fit":
            if not r["estimates"]:
                out["result with no estimates"].append(key)
            for surface, value in (r["surfaces"] or {}).items():
                if isinstance(value, dict) and value.get("outcome") in ("crash", "timeout"):
                    out[f"{surface} raised on a fitted result"].append({**key, "type": value.get("type"),
                                                                       "where": value.get("where"),
                                                                       "message": str(value.get("message"))[:200]})
    return dict(out)


def render(records: list[dict[str, Any]]) -> str:
    fits = [r for r in records if "fit" in r]
    counts = Counter(r["fit"] for r in fits)
    labels = Counter(e.get("support") for r in fits if r["estimates"] for e in r["estimates"])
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
            if items and "type" in items[0] else None
        if groups:
            for (typ, where, msg), count in groups.most_common(60):
                example = next(i for i in items if (i.get("type"), i.get("where"), (i.get("message") or "")[:120]) == (typ, where, msg))
                lines.append(f"- {count} x `{typ}` at `{where}`: {msg} (e.g. {example['case']} / "
                             f"{example['estimand']} / {example.get('method')} / {example.get('options')})")
        else:
            lines += [f"- `{i}`" for i in items[:200]]
        lines.append("")
    return "\n".join(lines) + "\n"


def main(out: str, n: int = 600, only: list[str] | None = None, timeout: int = 120) -> int:
    os.makedirs(out, exist_ok=True)
    os.environ.setdefault("MPLBACKEND", "Agg")
    path = os.path.join(out, "fuzz.jsonl")
    done_cases = set()
    if os.path.exists(path):  # resume: skip cases already finished
        with open(path, encoding="utf-8") as handle:
            done_cases = {json.loads(line)["case"] for line in handle if line.strip()}
        marker = os.path.join(out, "done.txt")
        finished = set(open(marker).read().split()) if os.path.exists(marker) else set()
        done_cases &= finished
        # drop partial records of unfinished cases
        with open(path, encoding="utf-8") as handle:
            keep = [line for line in handle if json.loads(line)["case"] in done_cases]
        with open(path, "w", encoding="utf-8") as handle:
            handle.writelines(keep)
    cases = [c for c in CASES if (not only or c.name in only) and c.name not in done_cases]
    with open(path, "a", encoding="utf-8") as handle:
        for case in cases:
            t0 = time.perf_counter()
            recs = run_case(case, n, timeout, handle)
            with open(os.path.join(out, "done.txt"), "a") as marker:
                marker.write(case.name + "\n")
            tally = Counter(r.get("fit", r.get("identify")) for r in recs)
            print(f"{case.name}: {len(recs)} records {dict(tally)} [{time.perf_counter() - t0:.0f}s]", flush=True)
    with open(path, encoding="utf-8") as handle:
        records = [json.loads(line) for line in handle if line.strip()]
    text = render(records)
    with open(os.path.join(out, "fuzz.md"), "w", encoding="utf-8") as handle:
        handle.write(text)
    print(text[:8000])
    return 0
