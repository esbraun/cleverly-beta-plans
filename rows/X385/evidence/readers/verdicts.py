"""Read the six studies from the checkout. Intercept page writes in memory."""

from hashlib import sha256
from importlib import import_module
from pathlib import Path
from unittest.mock import patch
import sys

import cleverly
import pandas as pd

from tests.studies.evidence import document
from tests.studies.evidence.comparison import equivalence
from tests.studies.evidence.performance import independent_performance_tests, summarize

assert Path(cleverly.__file__).is_relative_to(Path.cwd() / "src")


def compare(table, expected, actual, keys):
    left = expected.set_index(keys).sort_index()
    right = actual.set_index(keys).sort_index()
    cols = [c for c in left if left[c].dtype == bool or c == "comparison_conclusion"]
    assert "passed" in cols
    pd.testing.assert_frame_equal(left[cols], right[cols], check_exact=True)
    print(
        table,
        len(left),
        len(cols),
        sha256(right[cols].to_csv(lineterminator="\n").encode()).hexdigest(),
    )


def verify(name):
    record = import_module("tests.studies." + name).STUDY
    print(record.slug)
    data = document.load(record)
    primary = pd.read_parquet(record.artifact("replicates.parquet"))
    summary = summarize(primary, truth_varies=record.truth_varies_by_replicate)
    perf = independent_performance_tests(primary, record=record, n_jobs=1)
    compare("primary", data["performance"], perf, ["implementation", "scenario", "estimand"])
    if record.reference is not None:
        paired = equivalence(primary, summary, perf, record=record, n_jobs=1)
        compare("paired", data["equivalence"], paired, ["scenario", "estimand"])
    rows = pd.read_parquet(record.artifact("property-replicates.parquet"))
    props = record.properties().summarize_properties(rows)
    compare("properties", data["properties"], props, ["property", "cell"])
    with patch.object(document, "write_lines") as write:
        moved = document.fill(record)
        content = write.call_args.args[1].encode()
        print("page", sha256(content).hexdigest(), "moved", moved)
        assert content == record.document_path.read_bytes()


for module in sys.argv[1:] or [
    "learned_rule_in_sample",
    "learned_rule_strata",
    "learned_rule_optimal_value",
    "learned_rule_ovb_limits",
    "canonical_sdr_repeated",
    "canonical_thin_node_supplement",
]:
    verify(module)
