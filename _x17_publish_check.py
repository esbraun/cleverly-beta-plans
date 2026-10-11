"""P5 check: the re-run's red set against EXPECTED_RED, the manifest, and property replicates."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import pandas as pd

import cleverly
from tests.studies import canonical_ctmle_oat_per_arm as study
from tests.studies.evidence import red_cells

WT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17")
GATED = Path(r"C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x17_run_artifacts")
ART = WT / "tests" / "canonical" / "drtmle_oat_per_arm"
HEAD = "5f5e53379340ea21a3484c140eef54ab644fab2e"

print("cleverly from", cleverly.__file__)
assert str(Path(cleverly.__file__).resolve()).lower().startswith(str(WT.resolve()).lower())

record = study.STUDY
tables = red_cells.frames(record)
# the same tables with round-trip floats, to confirm the verdict columns do not depend on parsing
rt = {
    name: pd.read_csv(record.artifact(filename), float_precision="round_trip")
    for name, filename in red_cells.FRAMES.items()
}
red_cells.check_verdict_columns(rt)
rows = red_cells.red_rows(record, tables)
rows_rt = red_cells.red_rows(record, rt)
assert [r.key for r in rows] == [r.key for r in rows_rt], "parse-dependent red set"

truth = {r.key.key for r in rows if r.key.kind == "truth"}
paired = {r.key.key for r in rows if r.key.kind == "paired"}
prop = {r.key.key for r in rows if r.key.kind == "property"}
print(f"truth rows: {len(rt['performance'])}, red {len(truth)}")
print(f"paired rows: {len(rt['equivalence'])}, red {len(paired)}")
scored = rt["properties"].loc[rt["properties"]["role"] != "diagnostic"]
print(f"scored property rows: {len(scored)}, red {len(prop)}")

exp_truth = set(study.EXPECTED_RED_TRUTH)
exp_prop = set(study.EXPECTED_RED_PROPERTIES)
print("truth: missing", sorted(exp_truth - truth), "extra", sorted(truth - exp_truth))
print("paired red:", sorted(paired))
print("property: missing", sorted(exp_prop - prop), "extra", sorted(prop - exp_prop))
green_truth = sorted(
    f"{r.implementation}/{r.scenario}/{r.estimand}"
    for r in rt["performance"].itertuples()
    if bool(r.passed)
)
print("green truth rows:", green_truth)
match = truth == exp_truth and not paired and prop == exp_prop
match = match and len(rt["performance"]) == 32 and len(rt["equivalence"]) == 16
print("RED SET MATCHES EXPECTED_RED:", match)
for r in rows:
    if r.key.kind == "property":
        print("  ", r.key.key, "|", r.role, "|", r.fails_by)

# manifest
m = json.loads((ART / "manifest.json").read_text(encoding="utf-8"))
print("publication_policy:", m["configuration"].get("publication_policy"))
gw = m["generated_with"]
print("subject:", gw["subject"])
assert gw["subject"]["cleverly_commit"] == HEAD, gw["subject"]["cleverly_commit"]
bad = []
for module, digest in m["study_module_sha256"].items():
    blob = subprocess.run(
        ["git", "-C", str(WT), "show", f"{HEAD}:{module}"], capture_output=True, check=True
    ).stdout
    if hashlib.sha256(blob).hexdigest() != digest:
        bad.append(module)
print("module hashes vs HEAD blobs:", len(m["study_module_sha256"]), "checked, mismatches", bad)
bad_ref = []
for rel, digest in m["reference_sha256"].items():
    blob = subprocess.run(
        ["git", "-C", str(WT), "show", f"{HEAD}:{rel}"], capture_output=True, check=True
    ).stdout
    if hashlib.sha256(blob).hexdigest() != digest:
        bad_ref.append(rel)
print("reference hashes vs HEAD blobs:", len(m["reference_sha256"]), "checked, mismatches", bad_ref)
bad_art = [
    name
    for name, digest in m["sha256"].items()
    if hashlib.sha256((ART / name).read_bytes()).hexdigest() != digest
]
print("artifact hashes:", len(m["sha256"]), "checked, mismatches", bad_art)
print("expected_red in manifest == EXPECTED_RED:",
      gw["reference"].get("expected_red") == list(study.EXPECTED_RED))

# property replicates against the gated run
new = pd.read_csv(ART / "property-replicates.csv.gz", float_precision="round_trip")
old = pd.read_csv(GATED / "property-replicates.csv.gz", float_precision="round_trip")
print("property replicate columns equal:", list(new.columns) == list(old.columns))
keys = ["property", "cell"]
for (fam, cell), g_new in new.groupby(keys, sort=True):
    g_old = old[(old["property"] == fam) & (old["cell"] == cell)]
    a = g_new.reset_index(drop=True)
    b = g_old.reset_index(drop=True)
    same = a.shape == b.shape and a.equals(b)
    if not same:
        diffcols = (
            [c for c in a.columns if not a[c].equals(b[c])] if a.shape == b.shape else "shape"
        )
    print(f"  {fam}/{cell}: n={len(a)} identical={same}" + ("" if same else f" diff={diffcols}"))
print("gated-only cells:", sorted(set(map(tuple, old[keys].drop_duplicates().values))
      - set(map(tuple, new[keys].drop_duplicates().values))))
