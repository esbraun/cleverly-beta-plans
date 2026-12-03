# X130 Part A3 runner brief: the `learner-assessment-reassignment` primary phase (declared run)

Runner: Sonnet, run only. The work is mechanical. Do not change code, thresholds, seeds, tests,
laws, pipelines, counts, constraints or artifacts. Never rerun to change a result, and never
refill a lost key. If anything here does not work as written, stop and report to the X130 thread
("Continue X130 after part A"). Do not improvise a fix.

## What and how long

- Repo `esbraun/cleverly-tmle`. Code commit **`d8ec2236cec8ad3350d4f20aa0f9c735525ae671`**, the
  head of `claude/project-thread-vt4nh2-a3` after implementation review A3-3's fixes. Run only
  the commit this file names.
- The record declares the expected primary readings before the run. The L2 coverage row is red
  with probability about 0.4 to 0.6, and that red is already diagnosed and routed. A red row of
  any kind is not a reason to stop or rerun: report it.
- The run is the framework's declared form of the reassignment study:
  - **Primary phase:** 1,000 draws of P-ok2 on L1 at n = 1,000, and 1,000 draws of P-ok3 on L2 at
    n = 4,000, from the record's seed stream (`SEED` 20271308, `RESAMPLING_SEED` 20271309).
  - **Property phase:** fits nothing. It maps the committed rows of the declared reassignment run
    (`tests/canonical/learner_assessment_reassignment/run/`, commit `59462249`) onto the
    framework's property rows. It refuses rows that do not hash to the record's
    `RUN_ROWS_SHA256`.
- Budget: about **1.4 CPU-h**, measured by the smoke at `ad666333d` (the review fixes change no
  fitting code):

  | scenario | pipeline | n | seconds per fit |
  | --- | --- | --- | --- |
  | L1 | P-ok2 | 1,000 | 2.07 |
  | L2 | P-ok3 | 4,000 | 2.80 |

  On 4 cores that is about 20 to 25 minutes of wall time. Draws are independent, so more cores
  scale it down.
- The study has no comparator, so the run starts no container.
- **No sharding.** One runner does the whole run.

## Branches

- `claude/project-thread-vt4nh2-a3-primary-base`: points at the code commit and never moves. The
  run tree tracks it, because the run guard needs HEAD equal to its pushed upstream on a clean
  tree.
- `claude/project-thread-vt4nh2-a3-primary-run`: starts at the code commit. It receives the
  checkpoint pushes and the final artifact commit, pushed from a second worktree only. Never push
  to it from the run tree.

## Setup

```
git clone https://github.com/esbraun/cleverly-tmle.git ~/a3p && cd ~/a3p
git fetch origin claude/project-thread-vt4nh2-a3
git checkout --detach d8ec2236cec8ad3350d4f20aa0f9c735525ae671
git push origin HEAD:refs/heads/claude/project-thread-vt4nh2-a3-primary-base
git push origin HEAD:refs/heads/claude/project-thread-vt4nh2-a3-primary-run
git checkout -b primary-base --track origin/claude/project-thread-vt4nh2-a3-primary-base
git rev-parse HEAD     # must print d8ec2236cec8ad3350d4f20aa0f9c735525ae671
```

If either push is refused because the branch exists:

- Fetch it and check that it points at the code commit (`git rev-parse origin/<branch>`).
- If it does, use it as is.
- If it does not, stop and report.

Install the exact package versions the reassignment run used. Copy
`rows/X130/a3-run/constraints.txt` from `esbraun/cleverly-beta-plans` main to
`/tmp/a3p-constraints.txt`, outside the repository:

```
gh api repos/esbraun/cleverly-beta-plans/contents/rows/X130/a3-run/constraints.txt \
  -H "Accept: application/vnd.github.raw" > /tmp/a3p-constraints.txt
cat /tmp/a3p-constraints.txt   # numpy 2.5.5, pandas 3.1.2, scikit-learn 1.9.1, scipy 1.18.1, threadpoolctl 3.8.0
uv venv --python 3.13.18 && uv pip install -e ".[dev]" -c /tmp/a3p-constraints.txt
.venv/bin/python -V    # must print Python 3.13.18
git worktree add ~/a3p-push origin/claude/project-thread-vt4nh2-a3-primary-run -b primary-push
git status -s          # must print nothing
```

- Use `.venv/bin/python` for every command below. Do not use `uv run`, which can re-resolve the
  environment without the constraints.
- If Python 3.13.18 is not available, stop and report. Do not substitute another patch version.

Set every thread variable to 1 in every shell that runs Python. The run refuses to start
otherwise:

```
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

## Smoke first

Run both smokes from `~/a3p`, each into its own empty directory outside the repository. Each
takes a minute or two.

```
cd ~/a3p
.venv/bin/python -m tests.canonical.learner_assessment_reassignment.regenerate \
    --smoke 3 --output /tmp/a3p-smoke > /tmp/a3p-smoke.log 2>&1; echo "exit $?"
.venv/bin/python -m tests.canonical.learner_assessment_reassignment.regenerate \
    --replicates 3 --output /tmp/a3p-smoke-driver > /tmp/a3p-smoke-driver.log 2>&1; echo "exit $?"
git status -s          # must still print nothing
```

- The first smoke runs the property step and fits 3 primary draws per scenario on the
  `smoke_primary` stream. It writes `primary-smoke.csv` and `timings.csv` into `/tmp/a3p-smoke`
  and prints a timing table.
- The second smoke runs the shared driver's primary phase with 3 replicates and skips the
  property phase.
- Both must exit 0.

Compare `timings.csv` with the budget table. If either scenario's mean is more than 1.5 times the
table, post the table to the X130 thread and continue unless the thread says stop. If either
smoke exits non-zero or the tree is dirty afterwards, stop and report the last 30 lines of its
log.

## The declared run

Start it in the background from `~/a3p`, with the log outside the repository:

```
cd ~/a3p
nohup .venv/bin/python -m tests.canonical.learner_assessment_reassignment.regenerate \
    --output /tmp/a3p-run-1 --jobs $(nproc --all) > /tmp/a3p-run-1.log 2>&1 &
```

- The command takes `--output` (an empty directory outside the repository), `--jobs` and
  `--fresh` only. **Never pass `--fresh`, `--replicates` or `--smoke`.**
- The run refuses to start in these cases. Report the refusal text and stop:
  - the tree is dirty;
  - HEAD is not equal to its upstream;
  - `cleverly` is imported from somewhere other than this tree's `src`;
  - any thread variable is not 1;
  - the `--output` is inside the repository or not empty.
- The log prints `run scratch: <path>`. That path is under
  `~/.cache/cleverly/runs/learner-assessment-reassignment/`, and checkpoints go in its
  `checkpoints/` subdirectory, one `.pkl.gz` per finished draw. Record the path.
- The primary phase writes about 2,000 checkpoints, then the property phase runs in seconds.

## Keep the session alive

Cloud runner machines restart when a session sits idle, which kills background jobs. Never end
your turn while the run is alive. Poll in the foreground with sleep-and-check, a few minutes at a
time:

```
sleep 180; pgrep -f "learner_assessment_reassignment.regenerate" >/dev/null && echo alive || echo stopped; \
  find <scratch>/checkpoints -name '*.pkl.gz' 2>/dev/null | wc -l; tail -n 2 /tmp/a3p-run-1.log
```

Print one short status line per poll: alive or stopped, the checkpoint count (of about 2,000),
and the last log line.

If a foreground `sleep` is refused, wait with the Monitor tool instead. Give it this until-loop,
which ends when the run exits, with a timeout of 30 minutes, and re-arm it on each expiry:

```
until ! pgrep -f "learner_assessment_reassignment.regenerate" >/dev/null; do
  echo "checkpoints $(find <scratch>/checkpoints -name '*.pkl.gz' | wc -l)"; sleep 120; done
echo "run exited"; tail -n 5 /tmp/a3p-run-1.log
```

**Budget check.** If the run is still going after 35 minutes on 4 cores (1.5 times its estimate;
scale by `4 / $(nproc --all)` on another core count), post that to the X130 thread with the
checkpoint count. Keep running unless the thread says stop.

## Push a checkpoint mid-run

When the checkpoint count first passes 1,000, copy the scratch into the push worktree and push
it. Push again when the run ends. `git add -f` is needed because `.gz`, `.parquet` and cache
files may be ignored:

```
rsync -a --delete <scratch>/ ~/a3p-push/run-checkpoints/
cp /tmp/a3p-run-1.log ~/a3p-push/run-checkpoints/run-console.log
cd ~/a3p-push && git add -f run-checkpoints && \
  git commit -q -m "learner-assessment-reassignment primary checkpoints $(date -u +%FT%TZ)" && \
  git push -q origin HEAD:claude/project-thread-vt4nh2-a3-primary-run
```

- Post each push's commit to the X130 thread.
- Never run git commands that change files in `~/a3p` while the run is alive.
- If a push fails with "commit_refs", use the REST git data API.

## Resume after a stop or a restart

1. Do not pass `--fresh`.
2. On a new machine, redo Setup exactly (same Python, same constraints file), with these
   changes:
   - skip the two `git push origin HEAD:...` lines;
   - check out `primary-base` from the existing `-primary-base` branch;
   - create the push worktree from the existing `-primary-run` branch.

   Then restore the scratch: copy `~/a3p-push/run-checkpoints/` back to the same
   `~/.cache/cleverly/runs/learner-assessment-reassignment/<digest>/` path the log printed, and
   delete `run-console.log` from the copy. The path depends only on the run key, so it is the
   same on any machine.
3. Move any untracked files the run wrote in `tests/canonical/learner_assessment_reassignment/`
   out of the tree. Check that `git status -s` prints nothing.
4. Relaunch the declared run with a **new empty** `--output`, for example `/tmp/a3p-run-2`, with
   its own log. `--jobs` may change. The log and `run.log` say how many checkpointed draws it
   reused. Confirm that it reused them.
5. If the relaunch refuses because the scratch belongs to a different run key, stop and report.
   Do not delete or edit any file.

If the run stops on a fit error (a traceback in the log, no `copied` line), do not relaunch:
the same seed raises again. Push the checkpoints and report the traceback and the last 30 lines
of the log. The primary rows gate nothing, so a bias or coverage outside its margin is read on the
evidence page and changes no verdict; it is not a reason to stop.

## When it finishes

The run copies its record into `~/a3p/tests/canonical/learner_assessment_reassignment/` and prints
`copied N files from /tmp/a3p-run-1 to ...`. The copied files are:

- `replicates.parquet`, or its parts
- `summary.csv`
- `equivalence.csv`
- `performance-tests.csv`
- `property-replicates.parquet`, or its parts
- `properties.csv`
- `manifest.json`
- `run.log`
- only if a comparator failure is recorded (this study has no comparator, so expect none):
  `failures.csv` and `failure-accounting.csv`
- if any property row failed: `property-failures.csv`, `property-failure-accounting.csv` and
  `property-failure-witnesses.parquet`

If the run exits non-zero after printing the `copied` line, commit the record anyway and report
the error. If it exits non-zero without that line, nothing was copied: stop and report.

1. Copy exactly those files into `~/a3p-push/tests/canonical/learner_assessment_reassignment/`.
   Do not touch any other path. The branch already has the directory's `README.md`,
   `__init__.py`, `regenerate.py`, `run/`, `properties.csv` and `property-replicates.parquet`.
2. Check whether the two property files changed. They are regenerated from the same committed
   rows, so they are expected to be unchanged:

   ```
   cd ~/a3p-push && git status -s tests/canonical/learner_assessment_reassignment
   ```

   Record whether `properties.csv` or `property-replicates.parquet` shows as modified. Do not
   revert either one.
3. Push the final checkpoints and console log as above.
4. Commit:

   ```
   cd ~/a3p-push && git add -f tests/canonical/learner_assessment_reassignment run-checkpoints
   git commit -m "learner-assessment-reassignment primary declared run" \
     -m "Co-Authored-By: <your model> <noreply@anthropic.com>" -m "Claude-Session: <your session URL>"
   git push origin HEAD:claude/project-thread-vt4nh2-a3-primary-run
   ```

5. Report to the X130 thread:
   - the commit, and the code commit with `cleverly_worktree_clean` from `manifest.json`;
   - the exit code;
   - the scratch path and the checkpoint count;
   - `summary.csv` and `performance-tests.csv` in full, which hold each scenario's bias,
     coverage and SE ratio;
   - whether any failure file was written (expect none);
   - whether `properties.csv` or `property-replicates.parquet` changed (step 2);
   - the smoke timing table;
   - wall time and CPU-h;
   - the last 30 lines of `run.log`.

Do not open a pull request, register the study, or edit docs. The X130 thread does that.
