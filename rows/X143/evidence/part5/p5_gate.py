"""X143 part 5 probe (plan-part3.md section 7, "Part 5 cells (C11, C12), fixed now").

Run from the audit folder (external-review/library-audit-2026-12-06), with PYTHONPATH set to the
pinned cleverly-tmle checkout's src, the audit folder and this folder.  Default threads (the
plan's "4 cores"): no thread variable is set.

  p5_gate.py fit <ate|mtp|vec> <n> <warm repeats> <out pickle>
      Draws the harness `point` law at n x 100 (binary outcome; a binary treatment for `ate`, a
      continuous dose for `mtp`), fits with L0 learners one cold and <warm repeats> warm times,
      and pickles {"result", "W", "design_bytes", "fit_s"} from the cold fit.  For `ate`, W is
      the pre-treatment control 0.5 x001 - 0.3 x003 + N(0, 1) (seed 7).  For `mtp`, the design
      declares the support band of p5_law.py and the estimand is ModifiedTreatmentPolicyEffect
      with Shift(0.5) and Shift(1.0), so the fit reports `ate_policy[...]`.
  p5_gate.py count <pickle> <cell>
      The counting probe: one call with every named site wrapped, printing how often each ran,
      how many policy frames lazy_frame built, and the refits.
  p5_gate.py call <pickle> <cell> <warm repeats>
      One cold call and <warm repeats> warm calls, each on a fresh load of the pickle (the
      result's assessment cache answers a repeated call on one object without running it).  Per call: wall time, the refits (count and
      time inside TMLE.refit), the psutil peak above the pre-call RSS (0.05 s sampler) and
      VmHWM above the pre-call RSS after a clear_refs reset.  VmHWM is also read and reset around
      every refit: `refit_hwm_MB` is each refit's own high-water mark above the pre-call RSS, in
      refit order, and `growth_MB` is the largest over the last third of the refits less the
      largest over the first third (the no-accumulation check).  P5_WARMUP=<small pickle>: one
      call of the same cell on it first (the memory reading: P5_WARMUP set, 0 warm repeats).

Cells: c11 (negative_control_outcome, pre-treatment), c12a (dummy_outcome + simulated_outcome),
c12b (placebo), c12c (simulated_confounding on the ate_policy key), c12d (placebo on the point vector fit
`vec`: the law's binary treatment as a flag F and a banded dose D, joint shifts of D).
"""

import functools
import gc
import json
import os
import pickle
import statistics
import sys
import threading
import time
import warnings

import numpy as np
import psutil

warnings.simplefilter("ignore")
mode = sys.argv[1]

#: c12c's grid: simulated_confounding has no default grid on main, so the cell declares the
#: user guide's shift-surface grid (docs/user-guide/sensitivity.md), written before the run.
GRID = {"treatment": (-0.25, 0.0, 0.25), "outcome": (0.0, 0.25, 0.5)}


def fit(kind, n, reps, out):
    import cleverly
    from harness import data
    from harness.learners import l0

    treatment = "continuous" if kind == "mtp" else "binary"
    frame, truth = data.make("point", n=n, p=100, outcome="binary", treatment=treatment)
    design_bytes = data.design_bytes(frame, truth)
    w = None
    if kind == "ate":
        rng = np.random.default_rng(7)
        w = (
            0.5 * frame["x001"].to_numpy()
            - 0.3 * frame["x003"].to_numpy()
            + rng.standard_normal(len(frame))
        )
        study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design))
        target = cleverly.ATE()
    elif kind == "vec":
        import p5_law
        from cleverly.interventions import JointPolicy, Shift, Support

        rng = np.random.default_rng(11)
        frame = frame.rename(columns={truth.design["treatment"]: "F"})
        frame["F"] = frame["F"].astype(float)
        # The noise is clipped at +-4 so that D + 1 stays inside the +-6 band at every n.
        noise = np.clip(rng.standard_normal(len(frame)), -4.0, 4.0)
        frame["D"] = p5_law.dose_mean(frame) + 0.5 * frame["F"] + noise
        declared = dict(truth.design)
        declared.update(treatment=["F", "D"], continuous_treatment=["D"],
                        treatment_support={"D": Support(p5_law.lower, p5_law.upper)})
        declared.pop("treatment_kind", None)
        study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**declared))
        target = cleverly.ModifiedTreatmentPolicyEffect(
            policies=(
                JointPolicy("half", components={"D": Shift(0.5, cap=None)}, policy_kind="known"),
                JointPolicy("one", components={"D": Shift(1.0, cap=None)}, policy_kind="known"),
            )
        )
    else:
        import p5_law
        from cleverly.interventions import Shift, Support

        declared = dict(truth.design)
        declared["treatment_support"] = Support(p5_law.lower, p5_law.upper)
        study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**declared))
        target = cleverly.ModifiedTreatmentPolicyEffect(
            policies=(Shift(0.5, cap=None, name="half"), Shift(1.0, cap=None, name="one"))
        )
    times, first = [], None
    for rep in range(reps + 1):
        t0 = time.perf_counter()
        res = study.estimate(
            target,
            outcome_learner=l0("classification"),
            treatment_learner=l0("classification"),
            random_state=0,
        )
        times.append(time.perf_counter() - t0)
        first = first or res
        print(json.dumps({"rep": rep, "fit_s": round(times[-1], 3)}), flush=True)
    keys = [str(k) for k in first.estimates] if hasattr(first, "estimates") else None
    with open(out, "wb") as fh:
        pickle.dump(
            {"result": first, "W": w, "design_bytes": design_bytes, "fit_s": times},
            fh,
            protocol=pickle.HIGHEST_PROTOCOL,
        )
    print(
        "FIT "
        + json.dumps(
            {
                "kind": kind,
                "n": n,
                "design_MB": round(design_bytes / 1e6, 1),
                "cold_s": round(times[0], 3),
                "warm_s": [round(t, 3) for t in times[1:]],
                "warm_median_s": round(statistics.median(times[1:]), 3) if reps else None,
                "keys": keys,
            }
        ),
        flush=True,
    )


def policy_key(res):
    keys = [str(k) for k in res.estimates]
    return next(k for k in keys if k.startswith("ate_policy"))


def run_cell(cell, payload):
    res = payload["result"]
    if cell == "c11":
        from harness.learners import l0

        return res.diagnostics.refute(
            tests=("negative_control_outcome",),
            negative_control_outcome=payload["W"],
            negative_control_kind="pre_treatment",
            negative_control_learner=l0("regression"),
        )
    if cell == "c12a":
        from cleverly.validation.outcome_processes import BernoulliAdjustmentOutcome

        # The fit's outcome is binary, so both generated outcomes declare a Bernoulli process:
        # the dummy reads nothing, the simulated one keeps the default covariate and arm terms.
        return res.diagnostics.refute(
            estimand=policy_key(res),
            tests=("dummy_outcome", "simulated_outcome"),
            n_replicates=20,
            dummy_outcome=BernoulliAdjustmentOutcome(effect=0.0, adjustment_scale=0.0),
            simulated_outcome=BernoulliAdjustmentOutcome(),
        )
    if cell in ("c12b", "c12d"):
        return res.diagnostics.refute(estimand=policy_key(res), tests=("placebo",))
    if cell == "c12c":
        from cleverly.sensitivity import ConfounderStrengthGrid, simulated_confounding

        return simulated_confounding(
            res, policy_key(res), grid=ConfounderStrengthGrid(**GRID), random_state=0
        )
    raise ValueError(cell)


# ------------------------------------------------------------------------------- the wrappers

REFITS = {"count": 0, "seconds": 0.0, "each": [], "gaps": [], "refit_hwm": []}
SITES: dict[str, int] = {}


def _install_refit_timer():
    from cleverly.estimators.tmle import TMLE

    original = TMLE.refit

    @functools.wraps(original)
    def timed(self, *args, **kwargs):
        # The no-accumulation record: VmHWM over each refit alone (read and reset around it; the
        # readings between refits go to REFITS["gaps"], so the call's high-water mark is the
        # largest of all of them).
        REFITS["gaps"].append(hwm())
        reset_hwm()
        t0 = time.perf_counter()
        try:
            return original(self, *args, **kwargs)
        finally:
            dt = time.perf_counter() - t0
            REFITS["refit_hwm"].append(hwm())
            reset_hwm()
            REFITS["count"] += 1
            REFITS["seconds"] += dt
            REFITS["each"].append(round(dt, 3))

    TMLE.refit = timed


def _count(module, name):
    original = getattr(module, name)

    @functools.wraps(original)
    def counted(*args, **kwargs):
        SITES[name] = SITES.get(name, 0) + 1
        return original(*args, **kwargs)

    setattr(module, name, counted)


def _count_method(cls, name, label):
    raw = cls.__dict__[name]
    is_class = isinstance(raw, classmethod)
    function = raw.__func__ if is_class else raw

    @functools.wraps(function)
    def counted(*args, **kwargs):
        SITES[label] = SITES.get(label, 0) + 1
        return function(*args, **kwargs)

    setattr(cls, name, classmethod(counted) if is_class else counted)


def _install_site_counters():
    import importlib

    # importlib: the package attribute `cleverly.validation.refute` is the function, which
    # shadows the module of the same name for a plain `import ... as`.
    policy = importlib.import_module("cleverly.interventions.policy")
    request = importlib.import_module("cleverly.sensitivity._simulated_confounding_request")
    band = importlib.import_module("cleverly.validation._band_placebo")
    refute = importlib.import_module("cleverly.validation.refute")

    # _refuse_negative_control_design is held by reference in refute's table of design
    # refusers (refute.py:2280), so it is counted through that table's entry.
    table = next(
        (v for v in vars(refute).values()
         if isinstance(v, tuple) and any(
             isinstance(e, tuple) and len(e) == 2 and e[0] == "negative_control_design"
             for e in v)),
        None,
    )
    if table is not None:
        _count(refute, "_refuse_negative_control_design")
        wrapped = refute._refuse_negative_control_design
        name = next(k for k, v in vars(refute).items() if v is table)
        setattr(refute, name, tuple(
            (e[0], wrapped) if isinstance(e, tuple) and e and e[0] == "negative_control_design"
            else e for e in table))
    for name in (
        "_matching_column",
        "_control_residual_reason",
        "_validate_generated_eligibility",
        "_policy_laws",
        "_band_placebo_states",
        "_band_extremes_check",
    ):
        _count(refute, name)
    _count(band, "placebo_bands")
    refute.placebo_bands = band.placebo_bands  # refute imports it by name (refute.py:119)
    _count_method(band.PointBands, "prepare", "PointBands.prepare")
    _count_method(band.PointBands, "_prepare_vector", "PointBands._prepare_vector")
    _count_method(band.PointBands, "_draw_vector", "PointBands._draw_vector")
    for name in ("_validate_continuous_policy_state", "_validated_parameter"):
        _count(request, name)
    original = policy.lazy_frame

    @functools.wraps(original)
    def lazy(build):
        @functools.wraps(build)
        def counted_build(*args, **kwargs):
            SITES["lazy_frame builds"] = SITES.get("lazy_frame builds", 0) + 1
            return build(*args, **kwargs)

        SITES["lazy_frame sources"] = SITES.get("lazy_frame sources", 0) + 1
        return original(counted_build)

    policy.lazy_frame = lazy
    for module in (refute, band, request):
        if getattr(module, "lazy_frame", None) is original:
            module.lazy_frame = lazy


def hwm():
    with open("/proc/self/status") as fh:
        return next(int(line.split()[1]) * 1024 for line in fh if line.startswith("VmHWM:"))


def reset_hwm():
    with open("/proc/self/clear_refs", "w") as fh:
        fh.write("5")


def measured(cell, payload):
    proc = psutil.Process()
    gc.collect()
    REFITS.update(count=0, seconds=0.0, each=[], gaps=[], refit_hwm=[])
    base = proc.memory_info().rss
    peak, stop = [base], [False]

    def sample():
        while not stop[0]:
            peak[0] = max(peak[0], proc.memory_info().rss)
            time.sleep(0.05)

    th = threading.Thread(target=sample, daemon=True)
    th.start()
    reset_hwm()
    t0 = time.perf_counter()
    error = None
    try:
        out = run_cell(cell, payload)
    except Exception as exc:  # recorded, not hidden
        out, error = None, f"{type(exc).__name__}: {str(exc)[:400]}"
    wall = time.perf_counter() - t0
    stop[0] = True
    th.join()
    high = max([hwm(), *REFITS["gaps"], *REFITS["refit_hwm"]])
    per_refit = [round((h - base) / 1e6) for h in REFITS["refit_hwm"]]
    third = max(1, len(per_refit) // 3)
    growth = (max(per_refit[-third:]) - max(per_refit[:third])) if per_refit else None
    return {
        "refit_hwm_MB": per_refit,
        "growth_MB": growth,
        "call_s": round(wall, 3),
        "refits": REFITS["count"],
        "refit_s": round(REFITS["seconds"], 3),
        "refit_each_s": REFITS["each"],
        "outside_refits_s": round(wall - REFITS["seconds"], 3),
        "peak_MB": round((peak[0] - base) / 1e6),
        "hwm_MB": round((high - base) / 1e6),
        "pre_MB": round(base / 1e6),
        "error": error,
        "result": None if out is None else type(out).__name__,
    }


if mode == "fit":
    fit(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    sys.exit(0)

with open(sys.argv[2], "rb") as fh:
    payload = pickle.load(fh)
cell = sys.argv[3]
_install_refit_timer()

if mode == "count":
    _install_site_counters()
    record = measured(cell, payload)
    print("COUNT " + json.dumps({"cell": cell, "pickle": os.path.basename(sys.argv[2]),
                                 "sites": SITES, **record}), flush=True)
    sys.exit(0)

assert mode == "call", mode
reps = int(sys.argv[4])
if os.environ.get("P5_WARMUP"):
    with open(os.environ["P5_WARMUP"], "rb") as fh:
        small = pickle.load(fh)
    measured(cell, small)
    del small
records = []
for rep in range(reps + 1):
    # A fresh copy of the fit for every call: the result's assessment cache would otherwise
    # answer a repeated call without running it.
    if rep:
        del payload
        gc.collect()
        with open(sys.argv[2], "rb") as fh:
            payload = pickle.load(fh)
    record = measured(cell, payload)
    record["rep"] = rep
    records.append(record)
    print(json.dumps(record), flush=True)
warm = records[1:] or records
design_mb = payload["design_bytes"] / 1e6
fit_warm = statistics.median(payload["fit_s"][1:]) if len(payload["fit_s"]) > 1 else None
print(
    "SUMMARY "
    + json.dumps(
        {
            "cell": cell,
            "pickle": os.path.basename(sys.argv[2]),
            "n": payload["result"].data.n,
            "design_MB": round(design_mb, 1),
            "fit_warm_median_s": fit_warm,
            "cold_s": records[0]["call_s"],
            "warm_s": [r["call_s"] for r in warm],
            "warm_median_s": statistics.median(r["call_s"] for r in warm),
            "refits": [r["refits"] for r in records],
            "warm_median_refit_s": statistics.median(r["refit_s"] for r in warm),
            "warm_median_outside_s": statistics.median(r["outside_refits_s"] for r in warm),
            "peak_max_MB": max(r["peak_MB"] for r in records),
            "hwm_max_MB": max(r["hwm_MB"] for r in records),
            "growth_max_MB": max((r["growth_MB"] for r in records if r["growth_MB"] is not None),
                                 default=None),
            "peak_designs": round(max(r["peak_MB"] for r in records) / design_mb, 3),
            "errors": sorted({str(r["error"]) for r in records}),
        }
    ),
    flush=True,
)
