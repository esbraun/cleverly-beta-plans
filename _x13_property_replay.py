"""Replay the first replicate of every property spec of the longitudinal studies.

Counts every node where ``constant_target`` returns a value and every one-class fold that
``cross_fit_predictions`` replaced with a constant, then compares estimate and std_error with
the committed ``property-replicates.csv.gz`` (round-trip parse).
"""

from __future__ import annotations

import importlib
import sys
import warnings

import numpy as np
import pandas as pd

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")

from cleverly.estimators import _nuisance  # noqa: E402
from cleverly.longitudinal import msm as msm_module  # noqa: E402
from cleverly.longitudinal import sequential  # noqa: E402
from tests.studies.evidence.registry import registered  # noqa: E402

TRIGGERS = {"constant_target": 0, "constant_fold": 0}
_real = sequential.constant_target


OLD = bool(__import__("os").environ.get("X13_OLD"))


def counting(target, fitted_on):  # type: ignore[no-untyped-def]
    value = _real(target, fitted_on)
    if OLD and value is not None:
        TRIGGERS["constant_target"] += 1
        return None
    if value is not None:
        TRIGGERS["constant_target"] += 1
    return value


sequential.constant_target = counting
msm_module.constant_target = counting
_RealConstant = _nuisance._ConstantFit


class CountingConstant(_RealConstant):  # type: ignore[misc,valid-type]
    def __init__(self, value: float) -> None:
        TRIGGERS["constant_fold"] += 1
        super().__init__(value)


_nuisance._ConstantFit = CountingConstant

SLUGS = sys.argv[1:]
records = {r.slug: r for r in registered()}
worst_all = 0.0
for slug in SLUGS:
    record = records[slug]
    module = record.properties()
    if not (hasattr(module, "_payloads") and hasattr(module, "_fit_replication")):
        print(f"{slug}: no _payloads/_fit_replication, skipped", flush=True)
        continue
    seen: set[tuple] = set()
    chosen = []
    import inspect

    takes_study = "study" in inspect.signature(module._payloads).parameters
    payloads = module._payloads(record) if takes_study else module._payloads()
    for payload in payloads:
        args = payload[0] if isinstance(payload, tuple) and len(payload) == 1 else payload
        key = tuple(args[:2])
        if key in seen:
            continue
        seen.add(key)
        chosen.append(args)
    committed = pd.read_csv(
        record.artifacts / "property-replicates.csv.gz", float_precision="round_trip"
    )
    before = dict(TRIGGERS)
    rows = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for args in chosen:
            replicate_params = inspect.signature(module._fit_replication).parameters
            if "fit_fn" in replicate_params:
                out = module._fit_replication(
                    args,
                    study=record,
                    fit_fn=lambda frame, config, **options: module.fit(frame, config, **options),
                    joint_cells=True,
                )
            else:
                out = module._fit_replication(args)
            rows.extend(out if isinstance(out, list) else out[0] if isinstance(out, tuple) else out)
    now = pd.DataFrame(rows)
    keys = ["property", "cell", "replicate"]
    merged = now.merge(committed, on=keys, suffixes=("_now", "_committed"), how="left")
    gaps = []
    for column in ("estimate", "std_error"):
        a = merged[f"{column}_now"].to_numpy(dtype=float)
        b = merged[f"{column}_committed"].to_numpy(dtype=float)
        both = ~(np.isnan(a) & np.isnan(b))
        gaps.append(float(np.nanmax(np.abs(a[both] - b[both]))) if both.any() else 0.0)
    unmatched = int(merged["estimate_committed"].isna().sum())
    worst = max(gaps)
    worst_all = max(worst_all, worst)
    fired = {k: TRIGGERS[k] - before[k] for k in TRIGGERS}
    print(
        f"{slug}: {len(chosen)} specs, {len(merged)} rows, unmatched {unmatched}, "
        f"max abs diff estimate {gaps[0]!r} se {gaps[1]!r}, triggers {fired}",
        flush=True,
    )
print(f"worst over all: {worst_all!r}; triggers total {TRIGGERS}", flush=True)
