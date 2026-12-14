"""X138 p09: dump the engine-design holdouts (plan-a1.md rev 5, item 5) without fitting the
default library.

Usage (from the plans repo root, cleverly-tmle's venv):
    python rows/X138/probes/p09_engine_designs.py --out rows/X138/probes/p02b-designs

Each acceptance witness (``witness_data.py``) runs its route with ``SuperLearner.fit`` patched to
record the design matrix and target it receives, then fit a one-member stand-in (logistic or
ridge) in place of the default library so the engine can go on. Only designs whose matrix and
target are observed data (they do not depend on an earlier fit's predictions) are dumped, each
from the first outer fold:

- ``ipsi_treatment_first``, ``ipsi_treatment_last``: the first and last node's treatment design;
- ``ipsi_outcome_last``: the last node's outcome design (target: the observed outcome);
- ``rare_survival_hazard``: the first event-hazard design of the rare-event witness;
- ``rare_survival_censoring``: its first censoring design;
- ``ate_outcome``: the ATE witness's outcome design (target scaled to the law's bounds).

The first node's IPSI outcome design (an iterated target) is dumped during the IPSI witness's
own run, as the plan says. Each ``.npz`` holds ``x``, ``y``, ``task`` and ``name``; the probe
prints only shapes and class counts.
"""

from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import argparse  # noqa: E402
import sys  # noqa: E402
import traceback  # noqa: E402
import warnings  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

import witness_data  # noqa: E402
from p02b_calibrate import class_counts  # noqa: E402
from sklearn.linear_model import LogisticRegression, Ridge  # noqa: E402

from cleverly.learners._fitting import infer_task  # noqa: E402
from cleverly.learners.super_learner import SuperLearner  # noqa: E402


def capture(name: str) -> list[dict]:
    caps: list[dict] = []
    original = SuperLearner.fit

    def fit(self, X, y, sample_weight=None, *, groups=None):
        x = np.asarray(X, dtype=float)
        target = np.asarray(y, dtype=float).reshape(-1)
        task = self.task or infer_task(target)
        frames = [f.name for f in traceback.extract_stack()[:-1] if "cleverly" in f.filename]
        caps.append({"x": x.copy(), "y": target.copy(), "task": task, "stack": frames})
        saved = self.library
        self.library = [("stand_in", LogisticRegression(max_iter=500)
                         if task == "classification" else Ridge())]
        try:
            return original(self, X, y, sample_weight, groups=groups)
        finally:
            self.library = saved

    SuperLearner.fit = fit
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            witness_data.workload(name, n_jobs=1).fit()
    finally:
        SuperLearner.fit = original
    return caps


def _cls(caps, width=None):
    return [c for c in caps if c["task"] == "classification"
            and (width is None or c["x"].shape[1] == width)]


def select(name: str, caps: list[dict]) -> dict[str, dict]:
    if name == "ipsi":
        # Treatment designs: binary targets near balance; censoring targets are mostly 1.
        # Each treatment design is fitted twice per fold with identical x; take any.
        # The widest classification design is the last-node outcome (y mean ~0.43), not treatment.
        widest = max(c["x"].shape[1] for c in _cls(caps))
        treat = [c for c in _cls(caps) if 0.1 < c["y"].mean() < 0.9
                 and c["x"].shape[1] < widest]
        widths = sorted({c["x"].shape[1] for c in treat})
        first = next(c for c in treat if c["x"].shape[1] == widths[0])
        last = next(c for c in treat if c["x"].shape[1] == widths[-1])
        outcome = next(c for c in _cls(caps, widest) if c["y"].mean() < 0.9)
        return {"ipsi_treatment_first": first, "ipsi_treatment_last": last,
                "ipsi_outcome_last": outcome}
    if name == "rare_survival":
        hazard = next(c for c in _cls(caps) if c["y"].mean() < 0.05)
        censoring = next(c for c in _cls(caps) if c["y"].mean() > 0.9)
        return {"rare_survival_hazard": hazard, "rare_survival_censoring": censoring}
    if name == "ate":
        return {"ate_outcome": next(c for c in caps if c["task"] == "regression")}
    raise ValueError(name)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    out = Path(parser.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)
    for name in ("ipsi", "rare_survival", "ate"):
        for label, c in select(name, capture(name)).items():
            np.savez_compressed(out / f"{label}.npz", x=c["x"], y=c["y"],
                                task=np.array(c["task"]), name=np.array(label))
            print(label, c["task"], c["x"].shape, "counts", class_counts(c["x"]), flush=True)


if __name__ == "__main__":
    main()
