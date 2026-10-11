"""Count property draws of the X13 studies that hold a node with no event among an arm's risk set.

No fit runs: the fit function is replaced with a data check on the container the fit would
read.  A node at which every at-risk follower of an arm holds 0 (or 1) for some cause is the
only way a reported parameter can take the constant-node status.  The check is conservative:
it reads every node of every arm, reported or not.
"""

from __future__ import annotations

import importlib
import sys
import warnings

import numpy as np

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")

from joblib import Parallel, delayed  # noqa: E402


class Checked(Exception):
    def __init__(self, flagged: bool) -> None:
        self.flagged = flagged


def has_constant_node(data, pooled: bool) -> bool:  # type: ignore[no-untyped-def]
    if data.event is None:
        return False
    first = data.treatment[:, 0].astype(float)
    levels = [None] if pooled else sorted(set(first[np.isfinite(first)].tolist()))
    causes = data.cause_labels or (None,)
    for level in levels:
        arm = np.ones(data.n, dtype=bool) if level is None else first == level
        for time in range(1, data.n_times + 1):
            at_risk = arm & data.uncensored_through(time) & data.event_free_through(time - 1)
            if not at_risk.any():
                continue
            for cause in causes:
                events = data.event_by(time, cause)[at_risk]
                if events.max() == 0.0 or events.min() == 1.0:
                    return True
    return False


def one(module_name: str, base_name: str, pooled: bool, payload: tuple) -> int:
    module = importlib.import_module(module_name)
    owner = importlib.import_module(base_name)
    real = owner.fit_label

    def stub(label, frame, *args, **kwargs):  # type: ignore[no-untyped-def]
        if hasattr(owner, "LABELS"):
            scenario, _, _, _, weighted = owner.LABELS[label]
            if weighted:
                frame = frame.assign(w=owner.weight(frame["W1"], frame["W2"]))
            data = scenario.container(
                frame,
                weights="w" if weighted else None,
                id="id" if label == "clustered_t5" else None,
            )
        else:
            scenario = owner.SCENARIO_OF[label]
            data = owner.study.SCENARIOS[scenario].container(frame)
        raise Checked(has_constant_node(data, pooled))

    owner.fit_label = stub
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                module._fit_set_rows(*payload)
            except Checked as checked:
                return int(checked.flagged)
    finally:
        owner.fit_label = real
    return -1


if __name__ == "__main__":
    plan = [
        ("tests.studies.point_survival_properties", "tests.studies.point_survival_properties", False),
        (
            "tests.studies.point_survival_crossfit_properties",
            "tests.studies.point_survival_properties",
            False,
        ),
        (
            "tests.studies.point_survival_policies_properties",
            "tests.studies.point_survival_policies_properties",
            True,
        ),
    ]
    for name, base_name, pooled in plan:
        module = importlib.import_module(name)
        payloads = module._payloads(None)
        out = Parallel(n_jobs=2, batch_size=64)(
            delayed(one)(name, base_name, pooled, p) for p in payloads
        )
        print(
            f"{name}: {len(payloads)} payloads, {sum(o == 1 for o in out)} with a constant node, "
            f"{sum(o == -1 for o in out)} not checked",
            flush=True,
        )
