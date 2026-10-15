"""Reviewer probes on a repeated longitudinal fit (X46 impl review)."""

from __future__ import annotations

import warnings

import numpy as np

import cleverly

assert "/home/claude/x46-review/" in cleverly.__file__, cleverly.__file__
warnings.simplefilter("ignore")

from tests.unit import _longitudinal_repeats_support as support  # noqa: E402

rows = support.frame()
r3 = support.ltmle(rows, repeats=3)
r1 = support.ltmle(rows)

print("== capabilities (diagnostics, sensitivity) at R=1 vs R=3")
for facade in ("diagnostics", "sensitivity"):
    a = {c.operation: (c.available, c.status) for c in getattr(r1, facade).capabilities}
    b = {c.operation: (c.available, c.status) for c in getattr(r3, facade).capabilities}
    for op in a:
        print(f"  {facade}.{op}: R1={a[op]} R3={b[op]}")

print("== validate / assess items on R=3")
for item in r3.validate().items:
    print("  ", item.name, item.status, "|", item.detail[:300])
report = r3.assess()
for section in ("validation", "diagnostics", "sensitivity"):
    part = getattr(report, section, None)
    if part is None:
        continue
    for item in part.items:
        print("  ", section, item.name, item.status, "|", str(item.detail)[:300])

print("== summary tail R=3")
print(r3.summary())

print("== support frame columns", list(r3.diagnostics.support().to_frame().columns))
print("== nuisance frame columns", list(r3.diagnostics.nuisance_models().to_frame().columns))
