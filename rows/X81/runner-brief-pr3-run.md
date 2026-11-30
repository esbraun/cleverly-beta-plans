# Runner brief: X81 PR 3, `adaptive-iptw-repeats` declared run, four cloud shards

This is a run-only task. Do not change code, seeds, replicate counts, thresholds, tests or
artifacts in cleverly-tmle, do not change the plan, and do not rerun anything to change a result.
Do not read the results against the plan: report the numbers, and the X81 thread reads them.

Four runners run this brief at once. Each one fits one shard, and runner 4 then merges the four
shards. Your runner number `k` is given in the task that launched you. If it is not, stop and
ask. Never take another runner's number.

| runner `k` | `--shard` | what the shard fits | branch to push |
| --- | --- | --- | --- |
| 1 | `1/4` | `pd_repeats` replicates 0 to 1,599 | `claude/x81-run-shard-1` |
| 2 | `2/4` | `pd_repeats` replicates 1,600 to 3,199 | `claude/x81-run-shard-2` |
| 3 | `3/4` | `pd_repeats` replicates 3,200 to 4,799 | `claude/x81-run-shard-3` |
| 4 | `4/4` | `pd_repeats` replicates 4,800 to 6,399; `p_correct_repeats` 0 to 799; `vl1_repeats` 0 to 799; `repeat_stability` trials 0 to 399; the primary's replicates 0 to 999. Then the merge | `claude/x81-run-shard-4`, then the run commit on `claude/x81-pr3` |

The shard flag fixes these ranges. Pass only `--shard k/4` and never a range of your own.

## Placement

The work is about 22.3 cloud CPU-h. That is the declared 15.9 CPU-h at the formula's per-draw
costs, scaled by the 1.4 that sizing stage 1 measured on the same 4-core cloud runners. The
declared budget is 54 CPU-h with the sizing included.

- Runners 1 to 3: about 4.5 CPU-h each, about 1.2 h of wall clock on 4 cores.
- Runner 4: about 8.7 CPU-h, about 2.2 h, then a merge of a few minutes.
- Add about an hour for setup and the push.

**Cloud estimate:** about 3.5 h to a pushed result. **Local estimate:** the Study queue's wait,
plus 22 CPU-h at the local rate. Plan 5.1 makes the cloud the default for this run, because a
gate study blocks a merge. **Choice: cloud, four runners.** No share comes near the guide's
24-hour limit.

## Setup

```bash
cd $HOME
git clone https://github.com/esbraun/cleverly-tmle cleverly-tmle
cd cleverly-tmle
git checkout claude/x81-pr3
git rev-parse --short=9 HEAD     # must print ee28b380e
git rev-parse --short=9 @{u}     # must print ee28b380e
git status -s                    # must print nothing
```

If HEAD is not `ee28b380e`, stop and report. Do not check out another commit. Nobody else pushes to
`claude/x81-pr3` until runner 4's run commit.

Clone into `$HOME/cleverly-tmle` exactly. Every runner uses the same path, so the four runs
share one resume key.

**Never fetch, pull or switch branches in this checkout until your shard is done.** The run guard
needs HEAD equal to its upstream as this clone recorded it. Every push in this brief goes through
a second clone, `$HOME/x81-push`, so this checkout never moves.

Build the venv from the lock file, so the four runners hold the same library versions. The
merge refuses shards whose versions differ.

```bash
uv sync --frozen --extra dev --python 3.13
uv pip freeze --exclude-editable > $HOME/freeze-<k>.txt
```

Run these lines in every shell:

```bash
cd $HOME/cleverly-tmle
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
K=<k>                                   # from the table
O=$HOME/x81-run-shard-$K                # the shard's output, outside the repository
nproc --all                             # record it; stop and report if below 4
```

Check the design, and stop and report if anything fails:

```bash
python -m pytest -q tests/unit/test_adaptive_iptw_repeats_design.py tests/unit/test_adaptive_iptw_repeats_shards.py 2>&1 | tail -2   # 47 passed
```

Smoke your shard at 8 replicates into a throwaway output, to check the install. It takes about
a minute (runner 4) or 15 seconds (runners 1 to 3):

```bash
python -m tests.canonical.adaptive_iptw_repeats.regenerate --shard $K/4 --replicates 8 \
  --output $HOME/x81-smoke-$K --jobs 4 2>&1 | tail -1
# shard K/4 wrote .../x81-smoke-K; complete: True
git status -s        # must print nothing
```

The smoke shard is not the run. Leave `$HOME/x81-smoke-$K` alone and never push it.

Make the push clone, and check that your branch does not exist yet:

```bash
git clone --no-checkout --depth 1 --branch claude/x81-pr3 https://github.com/esbraun/cleverly-tmle $HOME/x81-push
cd $HOME/x81-push
git ls-remote --heads origin claude/x81-run-shard-$K     # must print nothing
git switch --orphan claude/x81-run-shard-$K
cd -
```

**If `git ls-remote` prints a line, stop and report it.** Another runner has your branch, and the
numbering is wrong. Do not push, rename or delete anything.

## Keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run:

- Poll every 3 to 5 minutes with foreground sleep-and-check, a single `sleep 180; <check>`
  command per call.
- Never end your turn mid-run.
- After a restart, resume as described below.

Each check prints one short line: whether the process is alive, the last log line, and the
checkpoint count. Never print a log tail.

```bash
sleep 180; pgrep -f "adaptive_iptw_repeats.regenerate" >/dev/null && echo alive || echo stopped; \
  tail -n1 $HOME/x81-run-shard-$K.log; \
  echo "$(find $O/checkpoints -name '*.pkl.gz' 2>/dev/null | wc -l) checkpoints"
```

The shard's full key count is in its first log line, `shard K/4: N keys into ...`:

| runner `k` | keys `N` |
| --- | --- |
| 1 to 3 | 1,600 each |
| 4 | 4,600 |

## The run

```bash
nohup python -m tests.canonical.adaptive_iptw_repeats.regenerate --shard $K/4 --output $O --jobs 4 \
  > $HOME/x81-run-shard-$K.log 2>&1 &
date -u +%H:%M     # record the start
```

Pass no other flag. Never pass `--replicates`, `--fresh` or `--merge`.

The driver refuses to start unless the tree is clean, HEAD equals its upstream and every thread
variable is 1. If it refuses, report the refusal.

**Pilot: the first 15 minutes.** At the first check 15 minutes or more after the start, read the
checkpoint count. The expected rate on 4 cores is about 23 checkpoints a minute, so 15 minutes
should show about 330. **If it shows fewer than 200, the run is more than 1.5 times slower than
priced. Stop the run (`pkill -f adaptive_iptw_repeats.regenerate`) and report the count and
`nproc --all`.** Otherwise keep running, and report the count at the end.

**Atomic writes.** Each checkpoint is written to a temporary file and renamed into place, and
`shard.json` the same way. A kill never leaves a half-written checkpoint, and the driver clears a
killed key's markers when it resumes.

**Checkpoint push.** At the first check that shows half the shard's keys or more (800 for
runners 1 to 3, 2,300 for runner 4), push a partial copy. A lost container then loses at most
half the work:

```bash
tar czf $HOME/x81-push/shard-$K.tgz -C $HOME x81-run-shard-$K
cp $HOME/freeze-$K.txt $HOME/x81-push/
cd $HOME/x81-push
git add shard-$K.tgz freeze-$K.txt
git commit -q -m "adaptive-iptw-repeats shard $K of 4, partial" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -q -u origin claude/x81-run-shard-$K
cd -
```

The tarball is about 1 to 4 MB. If `git push` fails, report it at the next check and keep the
run going. The `push_files` tool cannot carry a binary tarball, so do not use it.

**Resume.** If the process stops before the log's last line reads `complete: True`, run the
run command again unchanged, into the same `$O`. It reuses every finished checkpoint (the log
says `reusing N checkpointed replicates`) and fits only the rest. Never pass `--fresh`.

- **The container was replaced and `$O` is gone.** Redo Setup, which checks out `ee28b380e`
  again. Then:
  - Fetch your partial copy into the push clone: `git -C $HOME/x81-push fetch --depth 1 origin
    claude/x81-run-shard-$K`, then `git -C $HOME/x81-push switch claude/x81-run-shard-$K`.
    If that branch has no commit, skip this step and start the shard from nothing.
  - Unpack it with `tar xzf $HOME/x81-push/shard-$K.tgz -C $HOME`.
  - Run the run command.
  - Report that the machine changed. The merge warns when shards ran on different machines;
    that warning is expected then.
- **The driver refuses `$O` as written under another resume key.** Stop and report. Do not pass
  `--fresh`.

Count each restart and record it.

**CPU limit.** Stop the run and report where it stands if it passes 1.5 times its priced
CPU:

| runner `k` | CPU limit | wall clock on 4 busy cores |
| --- | --- | --- |
| 1 to 3 | 6.8 CPU-h | about 1 h 45 min |
| 4 | 13.1 CPU-h | about 3 h 15 min |

## When the shard finishes

1. The log's last line reads `shard K/4 wrote <O>; complete: True`, and
   `python -c "import json; print(json.load(open('$O/shard.json'))['complete'])"` prints `True`.
   `git status -s` in the checkout prints nothing. If any of these fails, stop and report.
2. Push the complete shard:

```bash
tar czf $HOME/x81-push/shard-$K.tgz -C $HOME x81-run-shard-$K
cp $HOME/freeze-$K.txt $HOME/x81-push/
cd $HOME/x81-push
git add shard-$K.tgz freeze-$K.txt
git commit -q -m "adaptive-iptw-repeats shard $K of 4, complete" -m "<wall time, restarts>" \
  -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -q -u origin claude/x81-run-shard-$K
cd -
```

   If `git push` fails, stop and report. Do not open a pull request. Do not push any other
   branch.

3. **Runners 1 to 3** report to the X81 thread in their final message:
   - `k`, the branch and its head commit;
   - `nproc --all`;
   - the checkpoint count at 15 minutes;
   - the wall time from start to `complete: True`;
   - restarts, and what was reused.

   They then stop. **Runner 4** goes on to the merge.

## The merge (runner 4 only)

1. Wait for the other three shards, keeping the session alive with the same polling. A shard is
   ready when its branch head's subject reads `complete`:

```bash
sleep 300; for j in 1 2 3; do \
  git -C $HOME/x81-push fetch -q --depth 1 origin claude/x81-run-shard-$j 2>/dev/null \
  && echo "$j: $(git -C $HOME/x81-push log -1 --format=%s FETCH_HEAD)" || echo "$j: not pushed"; done
```

   If any of the three is not complete 3 hours after your own shard finished, stop and report
   which.

2. Unpack the three shards next to yours, and compare the freeze files:

```bash
for j in 1 2 3; do
  git -C $HOME/x81-push fetch -q --depth 1 origin claude/x81-run-shard-$j
  git -C $HOME/x81-push show FETCH_HEAD:shard-$j.tgz > $HOME/shard-$j.tgz
  git -C $HOME/x81-push show FETCH_HEAD:freeze-$j.txt > $HOME/freeze-$j.txt
  tar xzf $HOME/shard-$j.tgz -C $HOME
  diff -q $HOME/freeze-4.txt $HOME/freeze-$j.txt
done
```

   If a freeze file differs, stop and report the difference.

3. In the run checkout, still `ee28b380e`, clean, never fetched, run:

```bash
git status -s; git rev-parse --short=9 HEAD @{u}     # nothing; ee28b380e twice
nohup python -m tests.canonical.adaptive_iptw_repeats.regenerate \
  --merge $HOME/x81-run-shard-1 $HOME/x81-run-shard-2 $HOME/x81-run-shard-3 $HOME/x81-run-shard-4 \
  --output $HOME/x81-merged --jobs 4 > $HOME/x81-merge.log 2>&1 &
```

   It fits nothing, and it takes a few minutes. It refuses on a commit, key, overlap, gap or
   incompleteness mismatch: report the refusal and change nothing. It warns if the shards'
   machines differ: report the warning. It prints its scratch path near the top of the log:
   record it.

   A gated verdict that fails still publishes the run: the driver copies the artifacts into
   `tests/canonical/adaptive_iptw_repeats/`, then exits with its error. That is a result, not a
   crash. Do not rerun it.

4. `git status -s` lists the new files under `tests/canonical/adaptive_iptw_repeats/`
   (`manifest.json`, `run.log`, `replicates.parquet`, `property-replicates.parquet`,
   `summary.csv`, `properties.csv`, `performance-tests.csv`, `equivalence.csv`, and the
   failure files if any) and nothing else. Commit them all on `claude/x81-pr3`, with the
   driver's exit status and error line, if any, in the body. Check first that the branch has
   not moved:

```bash
git ls-remote --heads origin claude/x81-pr3     # must show ee28b380e...
git add tests/canonical/adaptive_iptw_repeats/
git commit -m "Run adaptive-iptw-repeats at the declared size, from four shards" \
  -m "<exit status, error line if any>" \
  -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push origin claude/x81-pr3
```

   If the branch has moved, or the push is refused as not a fast-forward, stop and report. Do
   not rebase, merge or force. `push_files` cannot carry the parquet files, so if git cannot
   push, stop and report, and do not push a subset.

5. Report to the X81 thread, in your final message:
   - the run commit;
   - for each of the four shards, its wall time, cores, restarts, and its checkpoint count at
     15 minutes;
   - the merge's scratch path, its exit status and error line, and any machine warning;
   - the rows of `properties.csv` with `property`, `cell` and `passed`, and the primary rows of
     `summary.csv` with their verdicts, as printed.

## Stops

- Never edit code, tests or the plan. Never change the shard number, `--jobs` semantics, seeds
  or replicate counts.
- Never fit another runner's shard, and never run `--merge` unless you are runner 4.
- Never pass `--replicates` to the run, `--fresh`, `--allow-failures` or `--skip-properties`.
- Never fetch, pull or switch branches in the run checkout before the merge commit.
- Never push without the `git ls-remote` check: before your first push to your shard branch,
  and before the run commit.
- Never use `git stash`, a force push, or a pull request.

## After the run (the X81 thread, not the runners)

The thread checks the four reports and the run commit, then registers the study on
`claude/x81-pr3`. It reads every red row by `RED_READING` before any change.

- **Registry and support.** Add the study's registry entry and its support rows (the key
  already carries `repeated`). Remove `adaptive_iptw_repeats_properties` from the synthetic and
  uncommitted lists of the property differential and `test_method_evidence.py`.
- **Tests.** Replace `test_the_study_is_declared_and_not_yet_registered`, which asserts that
  `manifest.json` is absent, with the registered checks. Run the design, shard, provenance and
  method-evidence tests.
- **Documents.** Generate the study's method-evidence page, and change the "declared and has not
  run" lines:
  - `docs/technical-reference/adaptive-iptw.md`;
  - `docs/technical-reference/evidence.md`;
  - `docs/technical-reference/index.md`;
  - `docs/technical-reference/natural-extension-verdicts.md`.
- **Progress.** Record the scratch path and the shard branches in `rows/X81/progress.md`.
- **Shard branches.** Keep them until the registration PR merges, for audit.
