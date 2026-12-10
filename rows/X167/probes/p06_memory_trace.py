"""X167 p06: where the Deep LTMLE fit's memory goes (attribution for X167-F1).

Fits the scale route's network (tiny, one epoch) on the harness longitudinal law and records,
for each wrapped step, the resident memory when it starts and the peak while it runs (an RSS
sampler every 10 ms, so torch's allocations count too). Run from the cleverly-tmle root:

    PYTHONPATH=<plans>/external-review/library-audit-2026-12-06 \
        .venv/bin/python <plans>/rows/X167/probes/p06_memory_trace.py [n] [category|codes]
"""
from __future__ import annotations

import functools
import sys
import threading
import time
import warnings

import psutil

warnings.simplefilter("ignore")

from harness.data import longitudinal  # noqa: E402

import cleverly.learners.torch.transformer as tr  # noqa: E402
import cleverly.longitudinal.joint as joint  # noqa: E402
from cleverly.learners.torch import TDTransformer  # noqa: E402
from cleverly.longitudinal import LTMLE  # noqa: E402

proc = psutil.Process()
state = {"peak": 0}


def sampler() -> None:
    while True:
        state["peak"] = max(state["peak"], proc.memory_info().rss)
        time.sleep(0.01)


threading.Thread(target=sampler, daemon=True).start()
rows: list[tuple[str, float, float]] = []


def wrap(owner, name, label):
    original = getattr(owner, name)

    @functools.wraps(original)
    def inner(*args, **kwargs):
        start = proc.memory_info().rss
        outer_peak = state["peak"]
        state["peak"] = start
        try:
            return original(*args, **kwargs)
        finally:
            peak = state["peak"]
            rows.append((label, start / 1e9, (peak - start) / 1e9))
            state["peak"] = max(outer_peak, peak)

    setattr(owner, name, inner)


wrap(joint, "panel_tokens", "joint.panel_tokens")
wrap(joint, "fit_networks", "joint.fit_networks (all folds)")
wrap(tr, "_token_scale", "transformer._token_scale")
wrap(tr, "regimen_values", "transformer.regimen_values")
wrap(TDTransformer, "_fit_tensors", "TDTransformer._fit_tensors")
wrap(TDTransformer, "_run_train_fn", "TDTransformer._run_train_fn (training loop)")
wrap(TDTransformer, "predict_heads", "TDTransformer.predict_heads")

n = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
categorical = sys.argv[2] if len(sys.argv) > 2 else "category"
frame, truth = longitudinal(n=n, p=100, categorical=categorical, n_truth=20_000)
before = proc.memory_info().rss
state["peak"] = before
net = TDTransformer(d_model=8, n_heads=2, n_layers=1, d_ff=16, max_epochs=1, random_state=0)
LTMLE({"always": 1, "never": 0}, joint_learner=net, random_state=0).fit(frame, **truth.design)
print(f"n={n} categorical={categorical} rss before fit {before / 1e9:.2f} GB, "
      f"peak above it {(state['peak'] - before) / 1e9:.2f} GB")
print("step | rss at start GB | peak above start GB")
for label, start, peak in rows:
    print(f"{label} | {start:.2f} | {peak:.2f}")
