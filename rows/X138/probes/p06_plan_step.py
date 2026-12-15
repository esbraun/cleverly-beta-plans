"""X138 p06: plan-step time and cost statement at R1 (100k x 100) on every engine the check covers.

Usage (from the plans repo root, cleverly-tmle's venv, BLAS at one thread):
    python rows/X138/probes/p06_plan_step.py [--repeats 2]

Review 2 (m2) asked for the plan step timed on every checked engine, not only p05's three
routes, and re-timed after the internal-folds read moved to once per member kind. Each case
builds R1 data with the audit harness, takes the default library (no learner given), calls
the engine's planned_fits only (no fit), and prints the median plan-step seconds over
``--repeats`` calls, the priced default core-hours and the fit counts. Pass: every plan step
under 2 s (plan.md, "Checks": the check must cost little next to an hour-long fit).
"""

from __future__ import annotations

import os

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import argparse
import json
import statistics
import sys
import time
import warnings
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "external-review" / "library-audit-2026-12-06"))

from harness import data as datamod  # noqa: E402

N, P = 100_000, 100


def _point() -> Callable[[], Any]:
    import cleverly

    frame, truth = datamod.make("point", n=N, p=P, categorical="codes")
    effect = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design)).identify(
        cleverly.ATE())
    return lambda: effect.planned_fits(random_state=0)


def _ep() -> Callable[[], Any]:
    import cleverly
    from cleverly.bases import Modifiers

    frame, truth = datamod.make("point", n=N, p=P, categorical="codes")
    study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design))
    lo, hi = float(frame["x001"].min()), float(frame["x001"].max())
    effect = study.identify(cleverly.ConditionalContrast(Modifiers(["x001"], domains={"x001": (lo, hi)})))
    return lambda: effect.planned_fits("ep", random_state=0)


def _mediation() -> Callable[[], Any]:
    import cleverly

    frame, truth = datamod.make("mediation", n=N, p=P, categorical="codes", n_truth=10_000)
    effect = cleverly.CausalStudy(frame, design=cleverly.MediatedTreatment(**truth.design)).identify(
        cleverly.NaturalMediation())
    bounds = (float(frame["Y"].min()) - 1.0, float(frame["Y"].max()) + 1.0)
    return lambda: effect.planned_fits(random_state=0, q_bounds=bounds)


def _dose() -> Callable[[], Any]:
    import cleverly
    from cleverly.dose_response import DoseResponse

    frame, truth = datamod.make("point", n=N, p=P, treatment="continuous", categorical="codes",
                                n_truth=10_000)
    design = dict(truth.design, treatment_kind="continuous")
    # X158's harness curve; its default density bins need 4.7 GiB of quadrature nodes at
    # 100k rows, above the curve's fixed 4 GiB budget (it takes no max_memory_bytes yet, X95),
    # so it refuses before any fit. Fewer density bins let the plan step finish.
    curve = DoseResponse(doses=(-1.0, 0.0, 1.0), bandwidths=(0.5, 1.0), support=(-2.0, 2.0))
    effect = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**design)).identify(
        cleverly.DoseResponseCurve(curve))
    return lambda: effect.planned_fits(random_state=0, density_bins=10)


def _longitudinal_frame() -> tuple[Any, dict[str, Any]]:
    frame, truth = datamod.make("longitudinal", n=N, p=P, categorical="codes", censoring=False,
                                n_truth=10_000)
    design = {k: v for k, v in truth.design.items() if k != "censoring"}
    return frame, design


def _blip() -> Callable[[], Any]:
    from cleverly.longitudinal import BlipProjection

    frame, design = _longitudinal_frame()
    last = len(design["treatment"]) - 1
    est = BlipProjection(features={last: [design["baseline"][0]]}, random_state=0)
    return lambda: est._planned_fits(frame, **design)


def _structural() -> Callable[[], Any]:
    from cleverly.longitudinal import StructuralNestedMean

    frame, design = _longitudinal_frame()
    est = StructuralNestedMean({"always": 1, "never": 0}, random_state=0)
    return lambda: est._planned_fits(frame, **design)


def _ltmle() -> Callable[[], Any]:
    import cleverly

    frame, truth = datamod.make("longitudinal", n=N, p=P, categorical="codes", n_truth=10_000)
    study = cleverly.CausalStudy(frame, design=cleverly.LongitudinalTreatment(**truth.design))
    effect = study.identify(cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never"))
    return lambda: effect.planned_fits(random_state=0)


def _survival() -> Callable[[], Any]:
    from harness import learners as learnmod
    from harness import routes as routemod

    frame, truth = datamod.make("discrete_survival", n=N, p=P, categorical="codes", n_truth=10_000)
    name = learnmod.register_truth("p06 survival", frame, truth)
    learners = learnmod.learner_set("default", truth=name, seed=0, instrumented=False)
    ctx = routemod.Context(frame=frame, truth=truth, learners=learners,
                           options={"model": "iterated_mean"})
    build = routemod.resolve("external-review/library-audit-2026-12-06/evidence/X168/probes/survival_route.py:build", str(ROOT))
    return build(ctx).plan


CASES: dict[str, Callable[[], Callable[[], Any]]] = {
    "point TMLE": _point, "EP (CATE)": _ep, "natural mediation": _mediation,
    "dose-response": _dose, "BlipProjection": _blip, "StructuralNestedMean": _structural,
    "LTMLE": _ltmle, "discrete survival": _survival,
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--only", nargs="*")
    args = parser.parse_args()
    for name, make in CASES.items():
        if args.only and name not in args.only:
            continue
        try:
            plan_call = make()
            times = []
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                for _ in range(args.repeats):
                    t0 = time.perf_counter()
                    plan = plan_call()
                    times.append(time.perf_counter() - t0)
            hours = plan.default_core_hours
            row = {
                "engine": name, "plan_seconds": round(statistics.median(times), 2),
                "under_2s": statistics.median(times) < 2.0,
                "priced_fits": plan.priced_fits, "unpriced_fits": plan.unpriced_fits,
                "core_hours": None if hours is None else [round(h, 1) for h in hours],
                "extrapolated": plan.extrapolated,
            }
        except Exception as exc:  # report and carry on: one engine's refusal is a finding
            row = {"engine": name, "error": f"{type(exc).__name__}: {exc}"[:300]}
        print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
