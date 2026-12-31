# PRIORITY: fix study

## X392 · few_cluster_point_estimands

Hold for build review. The declaration owner must supply the full reviewed, pushed
`codex/x392` SHA in `REV` before launch. No such commit exists in the uncommitted build.
Never use BASE as the run revision. The reason is **invalidated**. The known log-ratio
Jacobian affects a gated variance, with slope coverage expected to fall 0.5 to 1 percentage
point at 9 and 10 clusters. A red raises the entry by the existing rule. No floor reduction.

Use a Linux runner with a separate worktree on the pushed branch. For a local run use
the bulk-data throwaway clone in guide/environment.md, since checkpoints exceed 100 MB.
Pin Python 3.13.14, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1 and
joblib 1.6.0. Work from the repo root. Create an env file outside the tree at
`$HOME/x392.env` with these contents, substituting the assigned shard I (0 through 6),
the reviewed SHA and paths. Use one output directory per runner. The merge owner uses
a fresh directory containing the collected keys at the same relative paths.

```bash
export REV='<reviewed SHA>' I='<assigned index>' REPO='<run worktree>' CK='<checkpoint worktree>'
export O='<absolute scratch directory outside checkout>' PLANS='<plans checkout>'
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd "$REPO"
export PYTHONPATH="$REPO/src:$REPO"
export MOD=tests.studies.few_cluster_point_estimands
export RUN="$O/$REV" LOG="$O.stdout.log"
```

```bash
source "$HOME/x392.env"
git sparse-checkout add 'tests/canonical/few_cluster_point_estimands/**'
test "$(git branch --show-current)" = codex/x392 && test "$(git rev-parse HEAD)" = "$REV" &&
test "$(git rev-parse '@{u}')" = "$REV" && test -z "$(git status -s)" || exit 1
python -c 'import cleverly; print(cleverly.__file__)'
nproc --all
mkdir -p "$O"
```

Run 63 complete property keys. Shards in order are equal10, equal10_arms, equal10_crd,
equal10_share, unequal_arms, unequal_informative, unequal_share. Ranks 0 through 8
are J=39,30,20,15,10,9,8,7,6. Each draw uses the existing `draw_seed` with root
20261130, stream property, option projection_log_ratio and replicates 0 through 7999.
In sample and stacked five-fold, known and estimated, share each draw. Total 2,016,000 fits.
Keep both terms and all five readings. No new primary, pilot or other option.

## Checkpoints and launch

Use a second plans worktree on `codex/x392-ckpt` for checkpoint pushes. Assign a
single writer for the branch or serialize pushes. Save the following as
`$HOME/x392-checkpoint` and run with Bash. Allow at least five minutes per push.
Use the git data REST fallback in guide/environment.md on server-side commit_refs errors.

```bash
source "$HOME/x392.env"
set -e
mkdir -p "$CK/shard-$I"
rsync -a --exclude='*.partial' "$O/" "$CK/shard-$I/"
cd "$CK"
git add -f --sparse "shard-$I"
git diff --cached --quiet || git commit -m "Checkpoint X392 shard $I"
git push origin HEAD:codex/x392-ckpt
```

Use this launch script as `$HOME/x392-run`. First run rank 0 alone on shard 0 with
`FIRST=1`. Check maximum RSS under 3 GB per worker, 2 GB parent allowance and
14 GB total. Stop and report before scaling if the budget fails. Expected CPU hours
4.43, 3.56, 3.39, 3.54, 3.73, 4.08, 3.96 by shard, reserve 57.37 including merge.
After that run without FIRST. Done keys resume without fitting. Push after each finished
key and at least hourly. The per-key chunk directory holds 200-draw parquet blocks and
their matching JSON. Only copy a complete pair. Keep the run tree clean.

```bash
source "$HOME/x392.env"
set -euo pipefail
export JOBS=$(( $(nproc --all) < 4 ? $(nproc --all) : 4 ))
worker() {
  /usr/bin/time -v python -m "$MOD" --replace-ratio worker --revision "$REV" \
    --stream property --replicates 8000 --shards 7 --shard "$I" --rank "$1" --output "$O" &&
  flock "$O.lock" bash "$HOME/x392-checkpoint"
}
export -f worker
seq 0 "$(( ${FIRST:-0} == 1 ? 0 : 8 ))" | xargs -n1 -P "$JOBS" bash -c 'worker "$1"' _
if [ "${FIRST:-0}" = 1 ]; then touch "$O.first.done"; else touch "$O.done"; fi
```

```bash
source "$HOME/x392.env"
FIRST=0 nohup bash "$HOME/x392-run" >"$LOG" 2>&1 &
echo $! > "$O.pid"
```

For the first key use `FIRST=1` and `$O.first.done` in place of `$O.done`.
Keep the session active until exit. Repeat with timeout 3300000 ms, or 600000 ms
and 9 minutes if refused or paused, recording the fallback. Check exit and completion.

```bash
source "$HOME/x392.env"
python "$PLANS/tools/wait_run.py" --pid "$(cat "$O.pid")" --log "$LOG" --done-file "$O.done" \
  --progress-cmd "find '$RUN/keys' -name done | wc -l" \
  --checkpoint-cmd "flock '$O.lock' bash '$HOME/x392-checkpoint'" --max-minutes 50
```

On restart recover `$CK/shard-$I/` into empty `$O/` with rsync -a, verify clean
status and repeat the identical command. No primary files belong in the run tree.
If interrupted during combination, keep the incomplete stage outside the new run
directory and combine from the finished keys again. Never rerun to change a result.

## Merge owner

Collect the seven completed outputs. One process, no new fits.

```bash
source "$HOME/x392.env"
set -e
mkdir -p "$RUN/keys"
for i in {0..6}; do rsync -a "$CK/shard-$i/$REV/keys/" "$RUN/keys/"; done
python -m "$MOD" --replace-ratio combine --revision "$REV" --stream property \
  --replicates 8000 --shards 7 --output "$O" >"$O.combine.log" 2>&1
tail "$O.combine.log"
```

Require exactly 63 done keys. Inherit f692d5fe2474410363e82ca6718dda70aaa77f76
manifest 7254b9abb44574107a1d44929cb75066aa7114195439355b4e4cc9ab1beafcaa.
Any mismatch blocks partial registration. Report for full rebudget. Retain primary bytes,
historical screens, pilot and first floors. Return `record/`, `entries.md`, logs,
timings, maximum RSS, manifest hash and every red to the registration owner. Apply plan
section 5 unchanged. Withholding counts as a miss. Diagnose all reds before registration,
including lost fits above 1 percent. No additional draws by the runner. A defect requires
repair and fresh declaration. Only the registration owner updates labels, tables, pages
and pending notes after review. The runner may commit and push only run outputs on
`codex/x392-results` and open or update its results PR. Never edit code, thresholds,
seeds, tests or artifacts. No checkpoint messages to the row thread.

Scratch: $O including keys, chunks, entries and record, $O.stdout.log, $O.combine.log,
$O.pid, $O.done, $O.first.done, $O.lock, the two scripts and env file, checkpoint worktree and any
runner snapshots. After verified registration and handoff remove these run-specific
copies and snapshots following guide/studies.md.
