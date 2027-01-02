PRIORITY: fix study

Place: Google. Code and study design are cleared (independent-review.md, 2027-01-02).
Run D = 4a5594c1885f882a6dc4ad54f010a93c45fd0d3f, the head of cleverly-tmle branch
claude/project-thread-xc31t1. Nobody pushes to that branch during the run. Use a worktree that
tracks it. Stop on hold, dirty tree, seed collision or HEAD differing from D or upstream.
No historical inputs. One Spot VM, 8 logical shards,
0.57 CPU-hours by the smoke run of D. All eight shards at once (one thread each, every draw has
its own seed), about 15 minutes to verified upload after setup. Reserve two hours.
Run ordinary, few, reference, few_slope, extrap, extrap_slope, fold5 and initial at n=2000,
4000 draws each. Require >=3724 hits per production law, <3724 per control.
Last two use five stacked folds on extrap. Expect .962 vs .840 overall.
Initial substitutes rev 2 G and U via _ratio_inputs. Report empty groups
separately, expected near .92 on fold5, descriptive. Stop on
missing rows or red, retain evidence. The BASE adapter is absent. Keep
both control patches. Run `python -m tests.studies.x424 smoke` first. It includes the design check, there is no separate `design` mode.

From plans main check fleet and private monthly ledger. Preview
`python tools/study_vm.py x424-c --hours 2`, repeat with --launch only when assigned
and within cap. Wait for ready.txt, connect by IAP per guide/study-vm.md Operator steps.
No private settings in results. In the clean lean worktree with LF inputs run
`git sparse-checkout add 'tests/canonical/x424/**'` and
`uv sync --python 3.13 --locked --extra dev --no-install-project`.
Prepare private env with O fresh outside the tree, LOG beside O, PID of supervisor
for checks, PLANS pointing to tools checkout and SNAP the snapshot command below.
Activate locked environment and export PYTHONPATH=src:. in env with OMP_NUM_THREADS,
OPENBLAS_NUM_THREADS, VECLIB_MAXIMUM_THREADS, NUMEXPR_NUM_THREADS and MKL_NUM_THREADS all 1.
Supervisor redirects to LOG. Check each shard on completion.

    source "$ENVFILE"
    set -e
    nproc --all
    for s in 1 2 3 4 5 6 7 8; do
      mkdir -p "$O/$s"
      python -m tests.studies.x424 run "$O/$s" "$s" &
    done
    for p in $(jobs -p); do wait "$p"; done
    "$SNAP"
    touch "$O.done"

    source "$ENVFILE"
    python "$PLANS/tools/wait_run.py" --pid "$PID" --log "$LOG" --done-file "$O.done" --progress-cmd 'find "$O" -name "*.csv" | wc -l' --checkpoint-cmd "$SNAP" --checkpoint-every 30 --max-minutes 50

Keep session active, repeat check with timeout 3300000 ms (9 minutes and 600000 ms
if refused). SNAP archives completed CSVs only, preserving shard directories, with
SHA256 under a unique create-only object per call via attached identity as in
guide/study-vm.md. Snapshot before expiry too. Operator downloads and verifies each,
pushes from separate worktree to x424-study-ckpt with git add -f --sparse.
On preemption confirm deletion, use new label, restore verified CSVs to empty O
at same D and repeat supervisor. Existing files skip. Expect 40 files of 100 rows
per shard. Registration owner merges on clean D with
`source "$ENVFILE" && python -m tests.studies.x424 merge "$O"`.
Keep all 32000 rows and failures. Publish rows.parquet, agreement.csv, verdicts.csv,
and manifest.json as `tests/canonical/x424/` on branch x424-results, based on D. Open no PR: the
row's reviewer joins the branch to the row's own PR. Use the git data API if git refuses the push. Never change code or repeat for a better result.
Apply plan §5. Delete VM and disk on verified receipt.

Scratch: O, LOG, done marker, environment, snapshot staging and private cloud copies.
Delete after verified transfer and results commit.
