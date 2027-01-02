PRIORITY: fix study

Place: Google. Wait for X424, X399 code and design reviews. Port probes/study.py
to tests/studies/x399.py under the run guard. Remove BASE comparisons and `four`
imports after verifying on paired fixtures. Keep legacy and smoke stream.
Run design and smoke. Pin pushed x399-study SHA D in this ticket first.
Require clean LF HEAD = upstream = D, no hold or seed collision. No historical inputs.
Run ordinary, few, ref_p2, slope, rev3, multi_tree, multi_logit, extrap,
extrap_slope per plan §5. 12000 each few/ref_p2/extrap, 4000 each other.
Both targets, including restored. Rev3 PAF must fail overall and restored.

One Spot VM, two workers, eight shards. Smoke projects 2.726 CPU-hours,
82 compute minutes. Reserve three hours including setup and verification.
Check fleet, ledger and cap. Preview on current plans main with
`python tools/study_vm.py x399-c --hours 3`. Only after authorization and
assignment repeat with --launch. Wait for ready.txt. Use IAP and private
storage per guide/study-vm.md. Never publish settings, identifiers or logs.

Use lean checkout at D plus `git sparse-checkout add 'tests/canonical/x399/**'`.
Run `uv sync --python 3.13 --locked --extra dev --no-install-project`.
Private ENVFILE activates locked environment, PYTHONPATH=src:., fresh
external output O, LOG beside O, executable snapshot command SNAP and plans
checkout PLANS. Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS,
VECLIB_MAXIMUM_THREADS and NUMEXPR_NUM_THREADS to 1. Under supervisor PID,
redirect both streams to LOG.

    source "$ENVFILE"
    set -e
    nproc --all
    for a in 1 3 5 7; do
      b=$((a+1))
      mkdir -p "$O/$a" "$O/$b"
      python -m tests.studies.x399 run "$O/$a" "$a" & x=$!
      python -m tests.studies.x399 run "$O/$b" "$b" & y=$!
      wait "$x"
      "$SNAP"
      wait "$y"
      "$SNAP"
    done
    touch "$O.done"

Stay active. Repeat with timeout 3300000 ms until done, or 9 minutes with
timeout 600000 ms if refused.

    source "$ENVFILE"
    python "$PLANS/tools/wait_run.py" --pid "$PID" --log "$LOG" --done-file "$O.done" --max-minutes 50 --progress-cmd 'find "$O" -name "*.csv" | wc -l' --checkpoint-every 30 --checkpoint-cmd "$SNAP"

SNAP archives completed CSVs with shard paths and SHA256 to unique create-only
storage via attached identity. Snapshot before expiry. Verify downloads and
push from second worktree to x399-study-ckpt with git add -f --sparse.
After preemption verify deletion, use fresh label, same D and shards.
Restore verified files into empty O, clear done marker and repeat. Existing
blocks skip. Stop on errors. Require 75 files of 200 rows per shard.
Registration owner merges once in fresh external scratch at D with
`source "$ENVFILE" && python -m tests.studies.x399 merge "$O"`.
Require 120000 unique rows. Preserve rows.parquet, states.csv, agreement.csv,
verdicts.csv and manifest even on red. Apply §5. Never change draws or gates.
Push declared results only to x399-results PR, use git data API on commit_refs.
Delete VM and disk upon verified receipt. Clear O, done marker, logs, merge
and snapshot scratch, private environment and storage after results commit.
