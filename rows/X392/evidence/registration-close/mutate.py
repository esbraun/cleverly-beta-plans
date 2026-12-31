"""Exercise the registration checks in memory from the library checkout."""

import json
from unittest.mock import patch

from tests.studies import few_cluster_point_estimands as study
from tests.unit import test_method_evidence as checks

test = checks.test_the_partial_rerun_tables_track_the_record
test()
print("published block accepted")
original = checks._published_block(study.STUDY, "replacement")
for old, new in (
    ("0.905 | 0.918", "0.906 | 0.918"),
    ("from its entry up passes", "from its entry up fails"),
    ("10 for the stacked fit", "10 for the fold-evaluated fit"),
):
    assert sum(line.count(old) for line in original) == 1
    edited = [line.replace(old, new) for line in original]
    with patch.object(checks, "_published_block", return_value=edited):
        try:
            test()
        except AssertionError:
            print(old, "->", new, "rejected")
        else:
            raise AssertionError(new)

raw = study.STUDY.artifact("manifest.json").read_bytes()
assert not study.replacement_findings(json.loads(raw))
for change in ("analysis revision", "replacement module", "both module copies"):
    manifest = json.loads(raw)
    c = manifest["composite"]
    stamp = c["replacement"]
    if change == "analysis revision":
        c["analysis"]["source"]["subject"]["cleverly_commit"] = "0" * 40
    else:
        stamp["modules"][next(iter(stamp["modules"]))] = "0" * 64
        if change == "both module copies":
            c["analysis"]["source"] = stamp
    errors = study.replacement_findings(manifest)
    assert errors
    print(change, "rejected", errors)
