"""X138 p08: where the LTMLE and survival witnesses' CPU goes (diagnosis of p04's misses).

Usage (plans repo root, cleverly-tmle's venv):
    python rows/X138/probes/p08_fit_ledger.py NAME N THREADS

Runs p04's witness NAME at N rows, serially (n_jobs=1), with threads_per_fit=THREADS (0: unset),
and logs every default-library member fit (rows, width, CPU seconds of this process, wall seconds).
Prints one JSON line: the plan's point core-seconds, the whole fit's CPU, and per (member, task)
the fit count, mean rows and width, the measured CPU and the cost model's seconds for the logged
fits at their own rows and width. Measured over modelled on the logged fits tests the per-fit model;
logged fits against the plan's fits tests the plan's counts; whole CPU less member CPU is overhead.
"""

from __future__ import annotations

import os

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import json
import sys
import time
import warnings
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p04_witnesses as p04  # noqa: E402

from sklearn.ensemble import (  # noqa: E402
    HistGradientBoostingClassifier, HistGradientBoostingRegressor,
    RandomForestClassifier, RandomForestRegressor,
)
from sklearn.linear_model import LassoCV, LogisticRegressionCV  # noqa: E402

from cleverly.learners._cost import core_seconds  # noqa: E402

MEMBERS = {
    HistGradientBoostingClassifier: ("hist_gradient_boosting", "classification"),
    HistGradientBoostingRegressor: ("hist_gradient_boosting", "regression"),
    RandomForestClassifier: ("random_forest", "classification"),
    RandomForestRegressor: ("random_forest", "regression"),
    LogisticRegressionCV: ("lasso", "classification"),
    LassoCV: ("lasso", "regression"),
}
LOG: list[tuple[str, str, int, int, float, float]] = []
_depth = [0]


def _patch(cls, key):
    original = cls.fit

    def fit(self, X, y, *args, **kwargs):
        if _depth[0]:
            return original(self, X, y, *args, **kwargs)
        _depth[0] += 1
        c0, w0 = time.process_time(), time.perf_counter()
        try:
            return original(self, X, y, *args, **kwargs)
        finally:
            _depth[0] -= 1
            LOG.append((*key, X.shape[0], X.shape[1], time.process_time() - c0,
                        time.perf_counter() - w0))

    cls.fit = fit


for cls, key in MEMBERS.items():
    _patch(cls, key)


def main() -> None:
    name, n, threads = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    route, data_spec, options, _runtime = p04.WITNESSES[name]
    spec = dict(data_spec, n=n)
    family = spec.pop("family")
    frame, truth = p04.datamod.make(family, **spec)
    truth_name = p04.learnmod.register_truth(name, frame, truth)
    learners = p04.learnmod.learner_set("default", truth=truth_name, seed=0, instrumented=False)
    ctx = p04.routemod.Context(frame=frame, truth=truth, learners=learners, options=options, n_jobs=1)
    workload = p04.routemod.resolve(route, str(p04.ROOT))(ctx)

    def run(call):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return call() if threads == 0 else p04._with_threads(call, threads)

    plan = run(workload.plan)
    point = plan.default_core_hours[0] * 3600
    LOG.clear()
    c0, w0 = time.process_time(), time.perf_counter()
    run(workload.fit)
    cpu, wall = time.process_time() - c0, time.perf_counter() - w0
    groups = defaultdict(lambda: [0, 0, 0, 0.0, 0.0, 0.0])
    for member, task, rows, width, c, w in LOG:
        g = groups[f"{member}/{task}"]
        g[0] += 1; g[1] += rows; g[2] += width; g[3] += c; g[4] += w
        g[5] += core_seconds(member, task, rows, width) or 0.0
    out = {
        "witness": name, "n": n, "threads": threads, "plan_point_core_s": round(point, 1),
        "plan_priced_fits": plan.priced_fits,
        "plan_by_member": [(m, round(h * 3600, 1)) for m, h in plan.member_core_hours],
        "cpu_s": round(cpu, 1), "wall_s": round(wall, 1), "logged_fits": len(LOG),
        "member_cpu_s": round(sum(g[3] for g in groups.values()), 1),
        "members": {k: {"fits": g[0], "rows": round(g[1] / g[0]), "width": round(g[2] / g[0], 1),
                        "cpu_s": round(g[3], 1), "wall_s": round(g[4], 1), "model_s": round(g[5], 1)}
                    for k, g in sorted(groups.items())},
    }
    print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()
