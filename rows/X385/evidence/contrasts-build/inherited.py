"""Read inherited decisions separately from supplementary gates to bound memory."""

import gc, sys, warnings
from pathlib import Path
import pandas as pd
import cleverly
from tests.studies import x334_driver as d, x334_gates as g
from tests.studies.evidence.manifest import read_rows
from tests.unit.test_x334_registration import compare

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
warnings.filterwarnings("ignore")
slug, mode = sys.argv[1:]
r = d.RECORDS[slug]
expected = pd.read_csv(r.artifact("gates.csv")).set_index("cell", drop=False)


def frame(name, cols=None):
    return read_rows(r.artifact(name + ".parquet"), columns=cols)


a = frame("replicates").assign(requested_replicates=r.replicates, failed_replicates=0)
b = frame("property-replicates")
out = []
if mode == "current":
    for spec in d.cells(slug):
        out.append(dict(cell=spec.key + "__failure_bound", value=0, passed=True))
    if slug == g.POLICY:
        for row in r.runner().coverage_controls(a).itertuples():
            out.append(
                dict(
                    cell=row.scenario + "/" + row.estimand + "__coverage_floor_control",
                    passed=bool(row.passed),
                )
            )
    perf = g.independent_performance_tests(a, record=r, n_jobs=1)
    summary = r.properties().summarize_properties(b)
    g.append_inherited(out, r, a, b, perf, summary)
else:
    details = frame(
        "details",
        ["cell", "rep", "shown", "reported", "flag", "group"]
        if slug == g.HAZARD
        else ["cell", "rep", "shown", "reported", "flag"],
    )
    for key in ("cell", "group"):
        if key in details:
            details[key] = details[key].astype("category")
    gc.collect()
    perf, summary = g.reported_tests(r, a, b, details)
    out = [dict(cell=key) for key in expected.index]
    g.append_comparison(out, perf, summary)
actual = pd.DataFrame(out)
if mode == "current":
    compare(actual, expected.loc[actual.cell].copy())
else:
    pd.testing.assert_series_equal(
        actual.old_reported_passed.astype("boolean"),
        expected.old_reported_passed.reset_index(drop=True).astype("boolean"),
    )
print(slug, mode, len(actual), "matched", actual.count().to_dict())
