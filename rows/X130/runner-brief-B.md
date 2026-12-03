# X130 Part B runner brief: the `learner-assessment-dose` declared run

Runner: Sonnet, run only. The work is mechanical. Do not change code, thresholds, seeds, tests,
laws, pipelines, counts or artifacts. Never rerun to change a result, and never refill a lost
key. If anything here does not work as written, stop and report to the X130 thread
("Plan and build nuisance validation tools"). Do not improvise a fix.

## What and how long

- Repo `esbraun/cleverly-tmle`. Code commit **`b70036526f636da9ad55ccceded7622e7641a22f`**, the
  head of `claude/project-thread-vt4nh2-b` after implementation review B2.
- Budget: about **33 CPU-h**, measured on a 4-core cloud container:

  | phase | CPU-h |
  | --- | --- |
  | ladder | 22.7 |
  | drift | 4.6 |
  | direct simulation | 4.8 |
  | coverage, balance, oracle families and the primary phase | 0.7 |

  On 4 cores that is about 8 to 9 h of wall time. More cores scale it down, because keys are
  independent.
- The longest single key is a Q-ok ladder data set, about 3 minutes.
- **No sharding.** The regeneration driver has no shard option, so the whole run is one runner.
- Measured CPU-seconds per data set (smoke, `OMP_NUM_THREADS=1`), for the budget check:

  | family | pipeline | seconds per key |
  | --- | --- | --- |
  | ladder | Q-ok | 180 |
  | ladder | Q-ins | 36 |
  | ladder | Q-ok-C | 108 |
  | ladder | Q-ins-C | 28 |
  | ladder | Q-ok-M | 24 |
  | ladder | Q-ins-M | 33 |
  | drift | Q-ok | 64 |
  | drift | Q-slow | 18 |

  A direct draw of all ten status pipelines at n = 1,000 costs about 6.3 s; one Q-slow draw at
  n = 4,000 costs about 2.4 s. The smoke at the code commit is recorded under "Smoke at the code
  commit" below.

## Branches

- `claude/project-thread-vt4nh2-b-run-base`: points at the code commit and never moves. The run
  tree tracks it, because the run guard needs HEAD equal to its pushed upstream on a clean tree.
- `claude/project-thread-vt4nh2-b-run`: starts at the code commit. It receives the checkpoint
  pushes and the final artifact commit, pushed from a second worktree only. Never push to it
  from the run tree.

## Setup

```
git clone https://github.com/esbraun/cleverly-tmle.git ~/lad && cd ~/lad
git fetch origin claude/project-thread-vt4nh2-b
git checkout --detach b70036526f636da9ad55ccceded7622e7641a22f
git push origin HEAD:refs/heads/claude/project-thread-vt4nh2-b-run-base
git push origin HEAD:refs/heads/claude/project-thread-vt4nh2-b-run
git checkout -b run-base --track origin/claude/project-thread-vt4nh2-b-run-base
uv venv --python 3.13 && uv pip install -e ".[dev]"
git worktree add ~/lad-push origin/claude/project-thread-vt4nh2-b-run -b run-push
git status -s        # must print nothing
```

If either push is refused because the branch exists:

- Fetch it and check that it points at the code commit (`git rev-parse origin/<branch>`).
- If it does, use it as is.
- If it does not, stop and report.

Set every thread variable to 1 in every shell that runs Python. The run refuses to start
otherwise:

```
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

## The run

Start it in the background from `~/lad`, with the log outside the repository:

```
cd ~/lad
nohup .venv/bin/python -m tests.canonical.learner_assessment_dose.regenerate \
    --output /tmp/lad-run-1 --jobs $(nproc --all) > /tmp/lad-run-1.log 2>&1 &
```

- The command takes `--output` (an empty directory outside the repository), `--jobs` and
  `--fresh` only. **Never pass `--fresh`.**
- The run refuses to start in four cases. Report the refusal text and stop:
  - the tree is dirty;
  - HEAD is not equal to its upstream;
  - `cleverly` is imported from somewhere other than this tree's `src`;
  - any thread variable is not 1.
- The log prints `run scratch: <path>`. That path is under
  `~/.cache/cleverly/runs/learner-assessment-dose/`, and checkpoints go in its `checkpoints/`
  subdirectory. Record the path.
- The primary phase runs first (1,000 Q-ok fits). Then the property phase runs: 28,600 keys,
  family by family.

## Keep the session alive

Never end your turn while the run is alive. Poll in the foreground with sleep-and-check, a few
minutes at a time:

```
sleep 240; pgrep -f learner_assessment_dose.regenerate >/dev/null && echo alive || echo stopped; \
  ls <scratch>/checkpoints 2>/dev/null | wc -l; tail -n 2 /tmp/lad-run-1.log
```

Print one short status line per poll: alive or stopped, the checkpoint file count, and the last
log line.

**Budget check.** After about an hour, compare progress with the budget table. If the run is on
track for more than 1.5 times its estimate, post that to the X130 thread and keep running unless
the thread says stop.

## Push checkpoints and partial results as you go

At least every hour, and again after each phase finishes, copy the scratch into the push worktree
and push it. `git add -f` is needed because `.gz`, `.parquet` and cache files may be ignored:

```
rsync -a --delete <scratch>/ ~/lad-push/run-checkpoints/
cp /tmp/lad-run-1.log ~/lad-push/run-checkpoints/run-console.log
cd ~/lad-push && git add -f run-checkpoints && \
  git commit -q -m "learner-assessment-dose checkpoints $(date -u +%FT%TZ)" && \
  git push -q origin HEAD:claude/project-thread-vt4nh2-b-run
```

- Post each push's commit to the X130 thread.
- Never run git commands that change files in `~/lad` while the run is alive.
- If a push fails with "commit_refs", use the REST git data API.

## Resume after a stop or a restart

1. Do not pass `--fresh`.
2. On a new machine, rerun Setup with these changes:
   - check out `run-base` from the existing `-run-base` branch;
   - create the push worktree from the existing `-run` branch;
   - skip the two `git push origin HEAD:...` lines.

   Then restore the scratch by copying `~/lad-push/run-checkpoints/` back to the same
   `~/.cache/cleverly/runs/learner-assessment-dose/<digest>/` path the log printed. The path
   depends only on the run key, so it is the same on any machine.
3. Move any untracked files the run wrote in `tests/canonical/learner_assessment_dose/` out of
   the tree. Check that `git status -s` prints nothing.
4. Relaunch with a **new empty** `--output`, for example `/tmp/lad-run-2` with its own log. The
   log says how many checkpointed replicates it reused. Confirm that it reused them.

A key lost to a fit error is recorded in `property-failures.csv`, and its gated row turns red.
Leave it. The run is `reporting`, so a red verdict still publishes.

## When it finishes

The run copies its record into `~/lad/tests/canonical/learner_assessment_dose/`. The copied files
are:

- `replicates.parquet`
- `summary.csv`
- `equivalence.csv`
- `performance-tests.csv`
- `property-replicates.parquet`, or its parts
- `properties.csv`
- `manifest.json`
- `run.log`
- if any fit failed: `property-failures.csv`, `property-failure-accounting.csv` and
  `property-failure-witnesses.parquet`

A gated verdict that fails still copies the record, then exits non-zero. That is expected:
commit it anyway.

1. Copy exactly those files into `~/lad-push/tests/canonical/learner_assessment_dose/`. Do not
   touch any other path; the branch already has the directory's `__init__.py` and
   `regenerate.py`.
2. Push the final checkpoints and console log as above.
3. Commit:

   ```
   cd ~/lad-push && git add -f tests/canonical/learner_assessment_dose run-checkpoints
   git commit -m "learner-assessment-dose declared run" \
     -m "Co-Authored-By: <your model> <noreply@anthropic.com>" -m "Claude-Session: <your session URL>"
   git push origin HEAD:claude/project-thread-vt4nh2-b-run
   ```

4. Report to the X130 thread:
   - the commit;
   - the `properties.csv` rows (property, cell, role, passed);
   - the count of lost keys;
   - wall time and CPU-h;
   - the scratch path;
   - the last 30 lines of `run.log`.

Do not open a pull request, register the study, or edit docs. The X130 thread does that.

## Smoke at the code commit

`python -m tests.canonical.learner_assessment_dose.regenerate --property-smoke 0.01` exited 0
at `b70036526`. The run used the `smoke` stream, at least two data sets per pipeline, and one
injected failure.

- The injected failure on the first Q-ok coverage key was accounted. It appears in
  `property-failures.csv` and `property-failure-accounting.csv`, and it turned
  `Q-ok__coverage` and `Q-ok__balance` red, as `FAILURE_BOUND = 0` requires.
- Every failure file was written.
- The two primary smoke fits ran.

Seconds per fit, one process per key:

| family | fits | seconds per fit |
| --- | --- | --- |
| dose_coverage | 3 | 1.0 |
| dose_balance | 6 | 0.8 |
| dose_oracle | 40 | 0.02 |
| dose_ladder | 12 | 70.7 (mean over the six pipelines; per pipeline above) |
| dose_drift | 4 | 41.6 (mean of Q-ok and Q-slow) |
| dose_status | 220 | 0.75 |

These rates agree with the per-key table above. For example, the ladder mean of the six
pipelines' rates there is 68 s.
