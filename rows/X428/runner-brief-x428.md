PRIORITY: fix study

Place: Google. Blocked until implementation, independent review and declaration.
Port probes/study.py with base.py and amend.py under the declared run guard as tests.studies.x428
with relative imports. Keep seeds and gates. Replace no result. Pin the clean
pushed x428-study declaration SHA D here before assignment. Require HEAD=D=upstream,
no hold, collision audit and successful design and smoke on D. No historical inputs.
One Spot VM, eight shards, two workers, 3 hour limit including setup and upload.
Estimate 2.30 CPU-hours, reserve 4. Check fleet and private ledger per guide/study-vm.md.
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
    python -m tests.studies.x428 design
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
Expect 75 files per shard. Registration owner on clean D runs

    source "$ENVFILE"
    python -m tests.studies.x428 merge "$O"

Require 600 files, 120000 readings, all gates. Retain failures and stop on red.
Only declared outputs to x428-results PR, git data API fallback for commit_refs.
No code changes or retries for a better verdict. Delete VM and disk on receipt.
Scratch: O, LOG, env, done marker, staging and cloud copies. Delete after verified commit.
