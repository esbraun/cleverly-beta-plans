PRIORITY: fix study

Place: Google. Only X433. Before assignment pin clean pushed x433-study
declaration D here. Require HEAD=D=upstream, no hold, reviewed code,
declaration and streams. Use the port in plan §5. One Spot VM, three
hours, two workers, eight shards, budget 3 CPU-h. Check fleet and ledger.
Preview python tools/study_vm.py x433-a --hours 3 then add --launch only
on assignment. Wait for ready.txt, use IAP. Private ENVFILE sets PLANS,
fresh O outside checkout, LOG beside O, supervisor PID, SNAP executable,
locked Python and PYTHONPATH=src:. Set OMP_NUM_THREADS, MKL_NUM_THREADS,
OPENBLAS_NUM_THREADS, NUMEXPR_NUM_THREADS and VECLIB_MAXIMUM_THREADS to 1.

    source "$ENVFILE"
    git sparse-checkout add 'tests/canonical/x433/**'
    uv sync --python 3.13 --locked --extra dev --no-install-project
    nproc --all
    python -m tests.studies.x433 smoke

After green smoke log supervisor to LOG outside O.

    source "$ENVFILE"
    set -e
    for s in 1 3 5 7; do
      mkdir -p "$O/$s" "$O/$((s+1))"
      python -m tests.studies.x433 run "$O/$s" "$s" & a=$!
      python -m tests.studies.x433 run "$O/$((s+1))" "$((s+1))" & b=$!
      wait "$a"
      "$SNAP"
      wait "$b"
      "$SNAP"
    done
    touch "$O.done"

    source "$ENVFILE"
    python "$PLANS/tools/wait_run.py" --pid "$PID" --log "$LOG" --done-file "$O.done" --progress-cmd 'find "$O" -name "*.csv" | wc -l' --checkpoint-cmd "$SNAP" --checkpoint-every 30 --max-minutes 50

Stay active, repeat at timeout 3300000 ms, fallback 9 minutes at 600000 ms.
SNAP archives closed CSVs by shard with hashes to unique create-only objects
via attached identity, also before expiry. Operator verifies and pushes each
snapshot from a separate worktree to x433-study-ckpt. After preemption confirm
deletion, restore verified blocks under D in fresh O on a new VM and resume.
Registration owner checks 42 files per shard then on clean D runs

    source "$ENVFILE"
    python -m tests.studies.x433 merge "$O"

Require 336 blocks, 67200 readings and all 18 gates. Save failures, stop
on red. Every row ends with the column reason, empty for a shown interval.
A draw without an interval is no error and does not stop the run. It keeps
both rows and the reason, and counts against the gate: a miss in a
production cell, a hit in a control. Denominators do not change. Report
the column missing of summary.csv. Start in an empty O: blocks of an
earlier driver have one column less. Register only declared outputs. Delete VM and disk on receipt,
scratch and cloud copies after verified commit.

## Decision and handoff

Independent review of build and declaration precedes assignment. The
smoke uses 433970124 alone and never authorizes registration. The
tilted empty PAF covered 302/323 there. A further 2,948 smoke fits of cell
2, drawn before registration, covered .959, pooled .956, against a line of
.931. Keep 4,800 per cell. Preflight used 554.3 CPU seconds for 2,800 fits,
projecting 1.85 CPU hours before overhead.

Require all 16 production lower bounds to reach .92 overall and with
no focal response. Require the empty PAF in cell 4 and empty PAR in
cell 5 to fall below .92. Empty denominators fail. Cell 6 reports only.
Check activity across each whole cell by target. An idle fit contributes
its readings. Save manifest.json, rows.parquet, summary.csv and run log.
Report tails and widths by response group and silent subsets. Unknown
cautions never count as silent.

Red production stops the claim. A red control stops discrimination.
Diagnose before interpretation and confirm suspected shortfalls with
at least 3,000 fresh disjoint draws under separate authorization.
Repair defects and redeclare. No top-ups or tuning.
