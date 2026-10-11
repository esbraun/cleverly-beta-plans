"""Write or refresh the four RM39a1 rows of tests/canonical/provenance-revisions.md.

Re-runnable: each row is keyed by (source, recorded) and its current hash is recomputed.
"""

import hashlib
from pathlib import Path

REPO = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rrunner")
LEDGER = REPO / "tests" / "canonical" / "provenance-revisions.md"

COMMON = (
    "It assembles the table from those checkpoints in group order, which is the order its "
    "workers returned the groups before, and its refusals and its `write.csv` call are "
    "unchanged. Witness: `tests/canonical/harness_fixture/determinism.csv` records identical "
    "bytes from the runner at `572501b8` and from this file on 3 replicates in its image"
)
ROWS = [
    (
        "tests/canonical/study_harness.R",
        "63defdd896ff1c5535bb7ebfccc8599c8dd24b6658896945931299613e9a9878",
        "result-neutral: RM39 runs each group in a forked child that leaves a checkpoint, retries "
        "a killed group, and resumes a rerun from the checkpoints. With no kill and no resume, "
        "`study_collect` assembles the checkpoints in group order and writes the same table with "
        "the same `write.csv` call. Each fit now runs after `set.seed` with the driver's seed. "
        "`tests/canonical/harness_fixture/determinism.csv` records for each harness runner that "
        "its fits leave `.Random.seed` untouched, or that its old and new code wrote identical "
        "bytes on 3 replicates. The fixture smoke records identical bytes from the old and the "
        "new harness (`tests/canonical/harness_fixture/smoke/results.json`, `old_new`)",
    ),
    (
        "tests/canonical/ctmle3_oat/run_ctmle3_oat.R",
        "13621c4382f45c6b3fc6585fc3650164e07a779df220befe035f91c97cd2603a",
        "result-neutral: the runner keeps its fit, its re-signal wrapper and its published row. It "
        "gains a byte-identical copy of the harness's RM39 functions and fits each group in a "
        "forked child that leaves a checkpoint. " + COMMON,
    ),
    (
        "tests/canonical/ctmle_selector/run_ctmle.R",
        "d8567c5d8a3bdc5765f023729fa222d0b9452d2c6df4dc83b60f9b892e7ab486",
        "result-neutral: the runner keeps its fit, its re-signal wrapper and its published row. It "
        "gains a byte-identical copy of the harness's RM39 functions and fits each group in a "
        "forked child that leaves a checkpoint. Its own `set.seed` inside each fit overrides the "
        "harness seed, so each replication draws the stream it drew before. " + COMMON,
    ),
    (
        "tests/canonical/drtmle/run_drtmle.R",
        "d3e3814046e510e78a271ccb41a2492350a151ae3e1dccfe983b5343007ab885",
        "result-neutral: the runner keeps its fit and its published row. It gains a "
        "byte-identical copy of the harness's RM39 functions and fits each group in a forked "
        "child that leaves a checkpoint. Chunked scheduling replaces the prescheduled "
        "`mclapply`; each group is fit from its own frame, so the schedule cannot change a "
        "row. " + COMMON,
    ),
]

text = LEDGER.read_bytes().decode("utf-8")
marker = "\n\n## Study modules a manifest omits"
head, tail = text.split(marker, 1)
lines = head.split("\n")
for source, recorded, judgement in ROWS:
    current = hashlib.sha256((REPO / source).read_bytes()).hexdigest()
    row = f"| `{source}` | `{recorded}` | `{current}` | {judgement} |"
    prefix = f"| `{source}` | `{recorded}` |"
    found = [index for index, line in enumerate(lines) if line.startswith(prefix)]
    if found:
        lines[found[0]] = row
    else:
        lines.append(row)
LEDGER.write_bytes(("\n".join(lines) + marker + tail).encode("utf-8"))
print("ok")
