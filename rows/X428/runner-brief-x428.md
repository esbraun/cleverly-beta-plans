PRIORITY: fix study

Place: Google. Blocked until implementation, independent review and declaration.
Use tests.studies.x428 and its guarded run and merge. Smoke includes design. Keep seeds and gates. Replace no result. Pin the clean
pushed x428-study declaration SHA D here before assignment. Require HEAD=D=upstream,
no hold, collision audit and successful smoke (including design) on D. No historical inputs.
One Spot VM, eight shards, two workers, 3 hour limit including setup and upload.
Local smoke took 8.908 CPU seconds for 68 fits. Estimate 2.48 CPU-hours, reserve 4. Check fleet and private ledger per guide/study-vm.md.
Preview python tools/study_vm.py x428-a --hours 3 then add --launch only on assignment.
Wait for ready.txt and use IAP. No private settings in artifacts.
Set ENVFILE to private env exporting PLANS, fresh O outside checkout, LOG beside O,
SNAP executable, supervisor PID and locked Python activation with PYTHONPATH=src:.
Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS,
NUMEXPR_NUM_THREADS to 1. Setup in the clean declaration worktree.

    source "$ENVFILE"
    git sparse-checkout add 'tests/canonical/x428/**'
    uv sync --python 3.13 --locked --extra dev --no-install-project
    nproc --all
    python -m tests.studies.x428 smoke

Supervisor to LOG, scope and readings in plan §5.

    source "$ENVFILE"
    set -e
    for s in 1 3 5 7; do
      mkdir -p "$O/$s" "$O/$((s+1))"
      python -m tests.studies.x428 run "$O/$s" "$s" & a=$!
      python -m tests.studies.x428 run "$O/$((s+1))" "$((s+1))" & b=$!
      wait "$a"
      "$SNAP"
      wait "$b"
      "$SNAP"
    done
    touch "$O.done"

    source "$ENVFILE"
    python "$PLANS/tools/wait_run.py" --pid "$PID" --log "$LOG" --done-file "$O.done" --progress-cmd 'find "$O" -name "*.csv" | wc -l' --checkpoint-cmd "$SNAP" --checkpoint-every 30 --max-minutes 50

Stay active. Repeat at timeout 3300000 ms, fallback 9 minutes at 600000 ms.
SNAP archives completed CSVs preserving shard numbers with SHA256 to unique
create-only cloud objects via attached identity. Snapshot before expiry too.
Operator verifies downloads and pushes via separate worktree to x428-study-ckpt
with git add -f --sparse. On preemption confirm deletion, restore verified CSVs
to fresh O under same D on new label, resume skipping completed blocks.
Expect 85 files per shard. Registration owner on clean D runs

    source "$ENVFILE"
    python -m tests.studies.x428 merge "$O"

Require 680 files, 136000 readings, all gates. Retain failures and stop on red.
Only declared outputs to x428-results PR, git data API fallback for commit_refs.
No code changes or retries for a better verdict. Delete VM and disk on receipt.
Scratch: O, LOG, env, done marker, staging and cloud copies. Delete after verified commit.

Require both targets at 3,724 or more hits in cells 0–3, 5, 6, 15 and below in 7–9, 11, 12.
Cells 4 and 10 use only zero focal responding clusters or at most one distinct outcome.
At each realised size the two-sided 99% exact lower limit must reach .92 in 4 and fall
below .92 in 10 for both targets. Publish all 4,000 and both-outcome coverage with exact
intervals in both cells on the evidence page. Cell 13 PAF must miss 3,724, PAR reports only.
Cell 14 reports only. Use small12 in 15 and 16, rows in fours. In 16 disable
only `_empty_squared`, require PAR below 3,724 and report PAF without a gate.
Check hook calls in both 13 and 16, tails and cautions. The conditional joint
power bound is .99506424 under the assumptions in tests/studies/x428.md.
Keep rows.parquet, agreement.csv, verdicts.csv and manifest.json. Confirm a miss separately
on at least 3,000 disjoint draws after review, never reclassify the original result.
