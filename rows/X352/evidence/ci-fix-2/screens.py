"""Run from tmle with the two repository entries on PYTHONPATH."""

import json
import tempfile
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from scipy.special import logit
from scipy.stats import binomtest, norm

from tests.studies.evidence import asymmetric_audit as asym
from tests.studies.evidence import interval_audit as audit

pa.set_cpu_count(1)
pa.set_io_thread_count(1)
slug = "mediation-incremental"
record = audit.record_for(slug)
root = record.artifacts
out = Path(tempfile.mkdtemp(dir="../scratch"))
actual = {}
for module in (asym, audit):
    src = module.SCREEN_FILE
    dest = out / src.name
    dest.write_bytes(src.read_bytes())
    with (
        patch.object(module, "SCREEN_FILE", dest),
        patch.object(module, "registered", lambda: [record]),
    ):
        assert module.write_screen({slug}) == dest
    header, row = dest.read_bytes().splitlines()
    assert [
        line for line in src.read_bytes().splitlines() if line.startswith(b"mediation-incremental,")
    ] == [row]
    actual[module] = row.decode()
    print(src.name, actual[module], flush=True)

subject = json.loads((root / "manifest.json").read_text())["generated_with"]["subject"]
assert subject["cleverly_worktree_clean"]
sha = subject["cleverly_commit"][:8]
assert sha == "5047b1ab"
assert (
    actual[asym] == f"{slug},current,0,0,0,0.0,,,0,,,0,,0,"
    f"run under the shipped intervals (X352 declared run at {sha})"
)

# No theta, de, ie or te name is a bounded level head. Count by cell in batches.
heads = (
    pq.read_table(root / "replicates.parquet", columns=["estimand"]).column(0).unique().to_pylist()
)
assert {x.split("_")[0] for x in heads} == {"theta", "ie", "te", "de"}
assert set(heads).isdisjoint(audit.bounded_heads())
m = record.margins
assert (m.alpha, m.confidence_level, m.coverage_floor, m.calibration_coverage) == (
    0.05,
    0.99,
    0.9,
    (0.92, 0.98),
)
z = norm.ppf(0.975)
counts, excluded, joint = {}, set(), set()
cols = ["property", "cell", "role", "estimate", "truth", "std_error", "covered"]
for batch in pq.ParquetFile(root / "property-replicates.parquet").iter_batches(
    columns=cols, use_threads=False
):
    rows = batch.to_pandas()
    joint.update(c for c in rows.cell.unique() if c.endswith("__pointwise_joint_control"))
    for key, g in rows[rows.role == "positive"].groupby(["property", "cell"], observed=True):
        x, y, se, old = g[cols[3:]].to_numpy(dtype=float).T
        valid = np.isfinite(x + y + se)
        x, y, se, old = (v[valid] for v in (x, y, se, old))
        if not len(x):
            continue
        if not ((x >= 0) & (x <= 1) & (y >= 0) & (y <= 1) & (se > 0)).all():
            excluded.add(key)
            continue
        assert np.isfinite(old).all()
        new = (x > 0) & (x < 1) & (abs(logit(y) - logit(x)) * x * (1 - x) <= z * se)
        counts.setdefault(key, np.zeros(4, dtype=int))[:] += [
            len(x),
            int(old.sum()),
            new.sum(),
            (old != new).sum(),
        ]


def sides(k, n):
    lo, hi = binomtest(int(k), int(n)).proportion_ci(0.99)
    return lo >= 0.90, lo >= 0.92, lo >= 0.92 and hi <= 0.98


moved = 0
changes = []
for key in sorted(counts.keys() - excluded):
    n, before, after, changed = counts[key]
    moved += int(changed > 0)
    assert sides(before, n) == sides(after, n), key
    changes.append((abs(after - before) / n, key, (int(n), int(before), int(after))))
delta, key, values = max(changes)
print("max", key, values, "ties", sum(c[0] == delta for c in changes))
assert actual[audit] == f"{slug},neutral,{len(changes)},{moved},{delta:.6f},,,{len(joint)},"
print("both exact", len(changes), moved, round(float(delta), 6), "crossings 0 flips 0")
