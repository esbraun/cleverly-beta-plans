"""Run from the library root with src and the root on PYTHONPATH. No fits."""

from pathlib import Path
from importlib import import_module
from dataclasses import replace
import sys
import time
import gc
import hashlib
import io

import cleverly
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from tests.studies.evidence import performance, comparison, schema, manifest

assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
pa.set_cpu_count(1)
pa.set_io_thread_count(1)
names = """learned_regimen_ltmle learned_rule_compositions learned_rule_cvtmle
learned_rule_cvtmle_boundary learned_rule_ep learned_rule_optimal_compositions
learned_rule_optimal_regret canonical_ltmle_repeated learned_rule_fold_covariance""".split()
bad = []
base = "--base" in sys.argv
expected_diffs = {}
if base:
    for line in Path(__file__).with_suffix(".out").read_text(encoding="utf8").splitlines():
        if " DIFF " in line:
            slug, table, _, _, _, digest = line.split()
            expected_diffs[slug, table] = digest


def compare(record, name, frame):
    path = record.artifact(name + ".csv")
    expected = path.read_bytes()
    got = manifest.csv_text(frame)
    if base:
        assert hashlib.sha256(got).hexdigest() == expected_diffs.pop((record.slug, name))
        print(
            record.slug,
            name,
            hashlib.sha256(got).hexdigest(),
            "base and change byte identical",
            flush=True,
        )
        return
    print(record.slug, name, len(frame), hashlib.sha256(expected).hexdigest(), end=" ")
    if expected == got:
        print("identical", flush=True)
        return
    bad.append((record.slug, name))
    print("DIFF", hashlib.sha256(got).hexdigest(), flush=True)
    for i, (a, b) in enumerate(zip(expected.splitlines(), got.splitlines())):
        if a != b:
            print(
                i,
                [(j, x, y) for j, (x, y) in enumerate(zip(a.split(b","), b.split(b","))) if x != y][
                    :3
                ],
            )
            break
    pd.testing.assert_frame_equal(
        pd.read_csv(path), pd.read_csv(io.BytesIO(got)), rtol=1e-10, atol=1e-12
    )


def check(name):
    study = import_module("tests.studies." + name)
    record = study.STUDY
    if base:
        if (record.slug, "properties") not in expected_diffs:
            return
        record = replace(record, artifacts=Path("../tmle/tests/canonical") / record.artifacts.name)
        if (record.slug, "performance-tests") in expected_diffs:
            rows = manifest.read_rows(record.artifact("replicates.parquet"))
            compare(
                record,
                "performance-tests",
                performance.independent_performance_tests(rows, record=record, n_jobs=1),
            )
    else:
        rows = manifest.read_rows(record.artifact("replicates.parquet"))
        schema.validate_replicates(rows, record=record)
        summary = performance.summarize(rows, truth_varies=record.truth_varies_by_replicate)
        compare(record, "summary", summary)
        tests = performance.independent_performance_tests(rows, record=record, n_jobs=1)
        compare(record, "performance-tests", tests)
        paired = (
            comparison.empty_equivalence()
            if len(record.implementations) == 1
            else comparison.equivalence(rows, summary, tests, record=record, n_jobs=1)
        )
        compare(record, "equivalence", paired)
        if name.endswith("_boundary"):
            compare(record, "reading", study.reading(rows))
        del rows
    path = record.artifact("property-replicates.parquet")
    summarize = record.properties().summarize_properties
    if name.endswith("_fold_covariance"):
        # Cell-local verdicts. Bound memory and restore published order.
        cells = sorted(set(pd.read_csv(record.artifact("properties.csv")).cell))
        parts = []
        for i in range(0, len(cells), 5):
            block = pq.read_table(
                path, filters=[("cell", "in", cells[i : i + 5])], use_threads=False
            )
            parts.append(summarize(manifest.read_rows_table(block)))
            del block
            pa.default_memory_pool().release_unused()
        props = pd.concat(parts).sort_values(["property", "cell"], ignore_index=True)
        assert props.replicates.sum() == manifest.row_count(path)
    else:
        props = summarize(manifest.read_rows(path))
    compare(record, "properties", props)


for name in names if base else sys.argv[1:] or names:
    check(name)
    gc.collect()
    pa.default_memory_pool().release_unused()
    print("CPU seconds", round(time.process_time(), 2), flush=True)
assert not expected_diffs
print("Byte mismatches", bad)
sys.exit(bool(bad))
