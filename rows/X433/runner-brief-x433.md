PRIORITY: fix study

Place: Google. Two jobs in order on branch x433-study. Block until a clean
pushed declaration D is pinned here and equals HEAD and upstream, all holds
cleared, code and declaration independently reviewed, streams audited and
the X424 invalidation entered in reruns-pending. Stop if any condition fails.
No registration from the plans tree. Port probes/study.py to tests/studies/x433.py
with criteria, provenance and caution outputs per plan. Use tests.studies.x424
for the unchanged rerun at declared size with newly declared disjoint stream.
The registration owner must resolve the predicted red before assignment.
Never reuse screen draws or loosen a gate.

One Spot VM per job, eight shards, two workers, three hours each including setup.
Budget 2 CPU-h per job. Check fleet and private ledger, preview
python tools/study_vm.py x433-a --hours 3 then add --launch on assignment.
Use a fresh label for job two. Wait for ready.txt and use IAP. Private ENVFILE
sets PLANS, D, JOB (x424 then x433), fresh O outside checkout, LOG beside O,
PID of supervisor, SNAP executable and locked Python with PYTHONPATH=src:.
Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS,
VECLIB_MAXIMUM_THREADS and NUMEXPR_NUM_THREADS to 1 in it.

    source "$ENVFILE"
    git sparse-checkout add 'tests/canonical/x424/**' 'tests/canonical/x433/**'
    uv sync --python 3.13 --locked --extra dev --no-install-project
    nproc --all
    python -m tests.studies.$JOB smoke

Supervisor logs outside O to LOG. Run only after smoke passes.

    source "$ENVFILE"
    set -e
    for s in 1 3 5 7; do
      mkdir -p "$O/$s" "$O/$((s+1))"
      python -m tests.studies.$JOB run "$O/$s" "$s" & a=$!
      python -m tests.studies.$JOB run "$O/$((s+1))" "$((s+1))" & b=$!
      wait "$a"
      "$SNAP"
      wait "$b"
      "$SNAP"
    done
    touch "$O.done"

    source "$ENVFILE"
    python "$PLANS/tools/wait_run.py" --pid "$PID" --log "$LOG" --done-file "$O.done" --progress-cmd 'find "$O" -name "*.csv" | wc -l' --checkpoint-cmd "$SNAP" --checkpoint-every 30 --max-minutes 50

Stay active, repeat with timeout 3300000 ms, fallback 9 minutes at 600000 ms.
SNAP copies closed CSVs with hashes and shard numbers to unique create-only
objects via attached identity, also before expiry. Operator verifies and pushes
each snapshot from a separate worktree to x433-study-ckpt by job and D.
After preemption verify deletion, restore verified CSVs under the same D to
fresh O on a replacement VM and resume. Skip only verified complete blocks.
Expect 40 then 20 files per shard. Registration owner on clean D runs

    source "$ENVFILE"
    python -m tests.studies.$JOB merge "$O"

Require 320 then 160 blocks and 32000 then 16000 rows. Preserve failures.
Stop on red or missing data. No retries for better results. Register outputs
separately, keep D clean. Delete VM and disk on verified receipt. Remove
scratch, logs, staging and cloud copies after verified commit.
