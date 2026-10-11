"""Rerun-2 check: the red set against the corrected EXPECTED_RED, and verdicts against prior runs."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

import cleverly
from tests.studies import canonical_ctmle_oat_per_arm as study
from tests.studies.evidence import red_cells

WT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17")
PLANS = Path(r"C:/Users/erics/Documents/Projects/cleverly-beta-plans")
ART = WT / "tests" / "canonical" / "drtmle_oat_per_arm"
PRIOR = {"gated": PLANS / "_x17_run_artifacts", "rerun1": PLANS / "_x17_rerun1_artifacts"}
HEAD = "acfaceb2be413d450538c9e03b78efd36dd86639"
TABLES = (
    "summary.csv",
    "performance-tests.csv",
    "equivalence.csv",
    "properties.csv",
    "design-gap.csv",
    "fit-diagnostics.csv",
    "replicates.csv.gz",
    "property-replicates.csv.gz",
)

print("cleverly from", cleverly.__file__)
assert str(Path(cleverly.__file__).resolve()).lower().startswith(str(WT.resolve()).lower())
head = subprocess.run(
    ["git", "-C", str(WT), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
).stdout.strip()
print("worktree HEAD:", head)
assert head == HEAD

ok = True

# 1. red set by the study's own verdict code, default and round-trip parsing
record = study.STUDY
tables = red_cells.frames(record)
rt = {
    name: pd.read_csv(record.artifact(filename), float_precision="round_trip")
    for name, filename in red_cells.FRAMES.items()
}
red_cells.check_verdict_columns(rt)
rows = red_cells.red_rows(record, tables)
rows_rt = red_cells.red_rows(record, rt)
same_parse = [r.key for r in rows] == [r.key for r in rows_rt]
print("red set independent of float parsing:", same_parse)
ok &= same_parse
red = {r.key.key for r in rows}
expected = set(study.EXPECTED_RED)
print(f"published red rows: {len(red)}; EXPECTED_RED: {len(expected)}")
print("missing from run:", sorted(expected - red))
print("extra in run:", sorted(red - expected))
match = red == expected and len(red) == len(rows)
print("RED SET MATCHES EXPECTED_RED:", match)
ok &= match
by_kind = {}
for r in rows:
    by_kind[r.key.kind] = by_kind.get(r.key.kind, 0) + 1
print("red rows by kind:", by_kind)
for r in rows:
    if r.key.kind == "property":
        print("  ", r.key.key, "|", r.role, "|", r.fails_by)
joint = {r.key.key for r in rows if r.fails_by == "the family's joint clause"}
print("joint-clause rows == EXPECTED_JOINT_CLAUSE_RED:", joint == set(study.EXPECTED_JOINT_CLAUSE_RED))
ok &= joint == set(study.EXPECTED_JOINT_CLAUSE_RED)
print(f"rows: performance {len(rt['performance'])}, equivalence {len(rt['equivalence'])}, "
      f"properties {len(rt['properties'])}")

# 2. manifest
m = json.loads((ART / "manifest.json").read_text(encoding="utf-8"))
gw = m["generated_with"]
print("publication_policy:", m["configuration"].get("publication_policy"))
print("subject cleverly_commit:", gw["subject"]["cleverly_commit"])
ok &= gw["subject"]["cleverly_commit"] == HEAD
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
exp_in_manifest = gw["reference"].get("expected_red") == list(study.EXPECTED_RED)
print("manifest expected_red == EXPECTED_RED:", exp_in_manifest)
ok &= not bad and not bad_ref and not bad_art and exp_in_manifest

# 3. every table against the gated run and rerun 1
for label, folder in PRIOR.items():
    print(f"--- against {label} ({folder.name})")
    for name in TABLES:
        new_bytes = (ART / name).read_bytes()
        old_bytes = (folder / name).read_bytes()
        if name.endswith(".gz"):
            import gzip

            identical = gzip.decompress(new_bytes) == gzip.decompress(old_bytes)
        else:
            identical = new_bytes == old_bytes
        a = pd.read_csv(ART / name, float_precision="round_trip")
        b = pd.read_csv(folder / name, float_precision="round_trip")
        if list(a.columns) != list(b.columns) or a.shape != b.shape:
            print(f"  {name}: SHAPE/COLUMNS DIFFER {a.shape} vs {b.shape}")
            ok = False
            continue
        nonnum = [c for c in a.columns if not pd.api.types.is_float_dtype(a[c])]
        text_diff = [c for c in nonnum if not a[c].equals(b[c])]
        num = [c for c in a.columns if pd.api.types.is_float_dtype(a[c])]
        max_abs = 0.0
        for c in num:
            x, y = a[c].to_numpy(), b[c].to_numpy()
            nan_same = np.array_equal(np.isnan(x), np.isnan(y))
            if not nan_same:
                text_diff.append(f"{c}(nan pattern)")
                continue
            d = np.abs(x - y)[~np.isnan(x)]
            if d.size:
                max_abs = max(max_abs, float(d.max()))
        verdict_cols = [c for c in a.columns if c in ("passed", "property_passed", "se_comparable",
                                                       "reference_valid", "comparison_conclusion")]
        print(f"  {name}: content identical={identical}; non-float columns differing={text_diff}; "
              f"max abs float diff={max_abs:.3g}; verdict columns {verdict_cols} equal="
              f"{all(a[c].equals(b[c]) for c in verdict_cols)}")
        ok &= not text_diff
    rows_old = red_cells.red_rows(
        record,
        {n: pd.read_csv(folder / f, float_precision="round_trip") for n, f in red_cells.FRAMES.items()},
    )
    same_red = {r.key.key for r in rows_old} == red
    print(f"  red set equals {label}'s red set: {same_red}")
    ok &= same_red

print("OVERALL MATCH:", bool(ok))
