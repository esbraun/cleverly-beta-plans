"""X167 p07: does the LTMLE memory guard see the joint network's tensors?

The technical reference ("Memory") says the guard predicts the peak of the whole LTMLE call and
covers LTMLE "with every outcome form and every survival model". Read the guard's prediction for
a joint fit on the harness longitudinal law (p=100) at budgets of 200 and 500 MiB, and fit: an honest guard refuses or the fit stays under the budget. Run from the
cleverly-tmle root with PYTHONPATH=<plans>/external-review/library-audit-2026-12-06.
"""
from __future__ import annotations

import sys
import threading
import time
import warnings

import psutil

warnings.simplefilter("ignore")

from harness.data import longitudinal  # noqa: E402

from cleverly.learners.torch import TDTransformer  # noqa: E402
from cleverly.longitudinal import LTMLE  # noqa: E402

n = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
frame, truth = longitudinal(n=n, p=100, n_truth=20_000)


def make(budget=None):
    net = TDTransformer(d_model=8, n_heads=2, n_layers=1, d_ff=16, max_epochs=1, random_state=0)
    return LTMLE({"always": 1, "never": 0}, joint_learner=net, random_state=0,
                 max_memory_bytes=budget)



proc = psutil.Process()
peak = {"v": 0}


def sampler():
    while True:
        peak["v"] = max(peak["v"], proc.memory_info().rss)
        time.sleep(0.01)


threading.Thread(target=sampler, daemon=True).start()
for budget in (200 * 2**20, 500 * 2**20):
    before = proc.memory_info().rss
    peak["v"] = before
    try:
        make(budget).fit(frame, **truth.design)
        print(f"budget {budget / 2**20:.0f} MiB: ADMITTED, measured peak above start "
              f"{(peak['v'] - before) / 2**20:.0f} MiB")
    except Exception as err:  # noqa: BLE001
        print(f"budget {budget / 2**20:.0f} MiB: {type(err).__name__}: {str(err)[:300]}")

# Control: the same call at a 1 MiB budget, with and without the joint network. The shipped
# LTMLE must refuse (the guard runs); the joint fit shows whether the guard runs for it at all.
from cleverly.learners import GLM  # noqa: E402

for name, est in (
    ("shipped LTMLE (GLM)", LTMLE({"always": 1, "never": 0}, outcome_learner=GLM(),
                                  treatment_learner=GLM(), censoring_learner=GLM(),
                                  random_state=0, max_memory_bytes=2**20)),
    ("joint LTMLE", make(2**20)),
):
    try:
        est.fit(frame, **truth.design)
        print(f"{name} at 1 MiB: fit ADMITTED")
    except Exception as err:  # noqa: BLE001
        print(f"{name} at 1 MiB: {type(err).__name__}: {str(err)[:200]}")
