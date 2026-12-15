"""The block prototype against main's engine on fitted results (the engine the package builds).

Spies on ``_mechanism_stack._engine`` during ``sensitivity_elements(..., nu2_estimator="plugin")``
and rebuilds the same stack as a ``BlockStack``.  Cases: the unit test's wiring fits (in sample
and 5-fold, ATE and ATT, C = inf) and harness ``point`` fits pickled by ``measure.py``.
"""
import pickle
import sys
import time

import numpy as np
import pytest

import cleverly.sensitivity._mechanism_stack as ms
import cleverly.sensitivity.omitted_variable as ov
import tests.unit.test_omitted_variable_plugin_second_order as t
from blockstack import BlockStack


def engine_of(result, estimand):
    engines = []
    original = ms._engine

    def spy(*a, **k):
        e = original(*a, **k)
        engines.append(e)
        return e

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(ms, "_engine", spy)
        elements = ov.sensitivity_elements(result, estimand, nu2_estimator="plugin")
    return elements, engines[-1]


def check(name, result, estimand):
    elements, eng = engine_of(result, estimand)
    t0 = time.perf_counter()
    ref = eng.bias()
    t_main = time.perf_counter() - t0
    var = eng.root_variance()
    t0 = time.perf_counter()
    new = BlockStack(eng.folds, eng.index, eng.k, eng.weights, eng.group, eng.arm, eng.versus,
                     eng.conditioning, known=eng.known, cluster=eng.cluster, block=1024)
    point, curve, root = new.bias()
    t_new = time.perf_counter() - t0
    dp = abs(point - ref.point) / abs(ref.point)
    dr = float(np.max(np.abs(root - ref.root)) / np.max(np.abs(ref.root)))
    dc = float(np.max(np.abs(curve - ref.curve)) / np.max(np.abs(ref.curve)))
    dv = max((float(np.max(np.abs(new.Vkk[k] - var[eng.layout.theta(k), eng.layout.theta(k)]))
                    / np.max(np.abs(var[eng.layout.theta(k), eng.layout.theta(k)])))
              for k in range(len(eng.folds))), default=0.0)
    shipped = float(np.max(np.abs(curve - elements.psi_nu2 + 0.0)) / np.max(np.abs(elements.psi_nu2))) \
        if elements.psi_nu2 is not None and estimand == "ate" else float("nan")
    print(f"{name:28s} P {eng.layout.size:5d}  B {ref.point:+.6e}  point {dp:.1e}  root {dr:.1e}  "
          f"curve {dc:.1e}  Vkk {dv:.1e}  main {t_main:6.2f}s  block {t_new:5.2f}s  "
          f"refusal {getattr(elements.limit_refusal, 'key', None)}", flush=True)


for cf in (False, True):
    for est in ("ate", "att"):
        check(f"wiring cf={int(cf)} {est}", t.wiring_fit(cf), est)
for path in sys.argv[1:]:
    with open(path, "rb") as fh:
        res = pickle.load(fh)
    key = "ate" if len(res.repeats[0].nuisance.arms) == 2 else "ate[1.0 vs 0.0]"
    check(path.rsplit("/", 1)[-1].replace(".pkl", ""), res, key)
