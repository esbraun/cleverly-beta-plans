# X130 Part B runner brief: the `learner-assessment-dose` declared supplement

Runner: Sonnet, run only. The work is mechanical. Do not change code, thresholds, seeds, tests,
laws, pipelines, counts or artifacts. Never rerun to change a result, and never refill a lost
key. If anything here does not work as written, stop and report to the X130 thread
("Plan and build nuisance validation tools"). Do not improvise a fix.

## What and how long

- Repo `esbraun/cleverly-tmle`. Code commit **`a91d4f5ab371c60591746caa58da4faa705a0dc1`**, the head of
  `claude/project-thread-vt4nh2-b` after the review-B3 remediation.
- What the run does (review B3, finding B1):
  - It replays the 1,000 committed coverage and balance keys of `learner-assessment-dose` on
    their committed seeds and holds every row to the committed row.
  - It records the readings the declared run dropped: the tail-index warning, the local coverage
    tests and the PIT histogram.
  - It fits Q-ok's coverage cell at n = 4,000 on its own seed stream (200 data sets).
- Budget: about **0.4 CPU-h**, measured by the smoke with `OMP_NUM_THREADS=1` on a cloud container
  (Intel Xeon at 2.3 GHz):

  | keys | count | seconds per key | CPU-h |
  | --- | --- | --- | --- |
  | replayed, coverage (Q-ok, Q-drop) | 400 | 0.84 to 0.94 | 0.1 |
  | replayed, balance (Q-ratio-ok, Q-ratio-mis, Q-ratio-int) | 600 | 0.55 to 0.88 | 0.1 |
  | Q-ok at n = 4,000 | 200 | 3.6 to 3.9 | 0.2 |

  On 4 cores that is about 6 minutes of wall time, plus setup. More cores scale it down, because
  keys are independent. The longest single key is an n = 4,000 key, about 4 seconds.
- **No sharding.** The whole run is one runner.

The run is short, but follow the keep-alive and checkpoint steps below anyway.

## Branches

- `claude/project-thread-vt4nh2-b-supp-run-base`: points at the code commit and never moves. The
  run tree tracks it, because the run guard needs HEAD equal to its pushed upstream on a clean
  tree.
- `claude/project-thread-vt4nh2-b-supp-run`: starts at the code commit. It receives the
  checkpoint pushes and the final artifact commit, pushed from a second worktree only. Never push
  to it from the run tree.

## Setup

```
git clone https://github.com/esbraun/cleverly-tmle.git ~/lads && cd ~/lads
git fetch origin claude/project-thread-vt4nh2-b
git checkout --detach a91d4f5ab371c60591746caa58da4faa705a0dc1
git push origin HEAD:refs/heads/claude/project-thread-vt4nh2-b-supp-run-base
git push origin HEAD:refs/heads/claude/project-thread-vt4nh2-b-supp-run
git checkout -b supp-run-base --track origin/claude/project-thread-vt4nh2-b-supp-run-base
uv venv --python 3.13 && uv pip install -e ".[dev]"
git worktree add ~/lads-push origin/claude/project-thread-vt4nh2-b-supp-run -b supp-run-push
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

First run the smoke (about 20 s; it writes nothing into the tree) and check it reports 0 replay
misses. A miss here means this machine's package versions do not reproduce the declared run: stop
and report, do not launch the declared run.

```
cd ~/lads
.venv/bin/python -m tests.canonical.learner_assessment_dose.supplement --smoke --output /tmp/lads-smoke --jobs 1
git status -s        # must still print nothing
```

Then start the declared run in the background from `~/lads`, with the log outside the repository:

```
cd ~/lads
nohup .venv/bin/python -m tests.canonical.learner_assessment_dose.supplement \
    --output /tmp/lads-run-1 --jobs $(nproc --all) > /tmp/lads-run-1.log 2>&1 &
```

- The command takes `--output` (an empty directory outside the repository) and `--jobs` only.
  Never pass `--smoke`.
- The run refuses to start in four cases. Report the refusal text and stop:
  - the tree is dirty;
  - HEAD is not equal to its upstream;
  - `cleverly` is imported from somewhere other than this tree's `src`;
  - any thread variable is not 1.
- The log prints `run scratch: <path>`. That path is
  `~/.cache/cleverly/runs/learner-assessment-dose-supplement/<first 12 characters of the commit>/`,
  and checkpoints go in its `checkpoints/` subdirectory, one JSON file per finished key. Record
  the path.
- The log prints `keys done: <k> of 1200` every 50 keys.

## Keep the session alive

Never end your turn while the run is alive. Poll in the foreground with sleep-and-check, a minute
or two at a time:

```
sleep 90; pgrep -f learner_assessment_dose.supplement >/dev/null && echo alive || echo stopped; \
  ls <scratch>/checkpoints 2>/dev/null | wc -l; tail -n 2 /tmp/lads-run-1.log
```

Print one short status line per poll: alive or stopped, the checkpoint file count, and the last
log line. If your session refuses a foreground `sleep`, poll with the Monitor tool and an
until-loop on the same check instead (for example `until ! pgrep -f learner_assessment_dose.supplement; do sleep 60; done`),
still never ending your turn while the run is alive.

**Budget check.** If the run has not finished after 30 minutes on 4 cores, post that to the X130
thread and keep running unless the thread says stop.

## Push checkpoints as you go

At least once while the run is alive (for example when the log reaches `keys done: 600`), and
again when it finishes, copy the scratch into the push worktree and push it. `git add -f` is
needed because cache files may be ignored:

```
rsync -a --delete <scratch>/ ~/lads-push/run-checkpoints/
cp /tmp/lads-run-1.log ~/lads-push/run-checkpoints/run-console.log
cd ~/lads-push && git add -f run-checkpoints && \
  git commit -q -m "learner-assessment-dose supplement checkpoints $(date -u +%FT%TZ)" && \
  git push -q origin HEAD:claude/project-thread-vt4nh2-b-supp-run
```

- Post each push's commit to the X130 thread.
- Never run git commands that change files in `~/lads` while the run is alive.
- If a push fails with "commit_refs", use the REST git data API.

## Resume after a stop or a restart

1. On a new machine, rerun Setup with these changes:
   - check out `supp-run-base` from the existing `-supp-run-base` branch;
   - create the push worktree from the existing `-supp-run` branch;
   - skip the two `git push origin HEAD:...` lines.

   Then restore the scratch by copying `~/lads-push/run-checkpoints/` back to the same
   `~/.cache/cleverly/runs/learner-assessment-dose-supplement/<commit>/` path the log printed.
   The path depends only on the code commit, so it is the same on any machine.
2. Move any untracked files the run wrote in `tests/canonical/learner_assessment_dose/supplement/`
   out of the tree. Check that `git status -s` prints nothing.
3. Relaunch with a **new empty** `--output`, for example `/tmp/lads-run-2` with its own log. The
   log prints `reused <k> checkpointed keys`. Confirm that it reused them.

## When it finishes

**A clean run** prints `copied 6 files from <output> to .../tests/canonical/learner_assessment_dose/supplement`
and exits 0. The copied files are:

- `readings.parquet`
- `rows.parquet`
- `summary.csv`
- `replay.csv`
- `manifest.json`
- `run.log`

**A replay miss or a lost key** exits non-zero and copies nothing:

- On a replay miss, the run writes `replay-miss.json` into `--output`. It means the refitted rows
  differ from the committed ones, so this machine does not reproduce the declared run.
- On a lost key, the run writes `failures.json`.

Either way, do not rerun. Push the checkpoints and the console log, add the file to
`~/lads-push/run-checkpoints/`, push that too, and report to the X130 thread.

On a clean run:

1. Copy exactly those six files into
   `~/lads-push/tests/canonical/learner_assessment_dose/supplement/` (that directory does not
   exist yet: `mkdir -p ~/lads-push/tests/canonical/learner_assessment_dose/supplement` first). Do
   not touch any other path.
2. Push the final checkpoints and console log as above.
3. Commit:

   ```
   cd ~/lads-push && git add -f tests/canonical/learner_assessment_dose/supplement run-checkpoints
   git commit -m "learner-assessment-dose declared supplement" \
     -m "Co-Authored-By: <your model> <noreply@anthropic.com>" -m "Claude-Session: <your session URL>"
   git push origin HEAD:claude/project-thread-vt4nh2-b-supp-run
   ```

4. Report to the X130 thread:
   - the commit;
   - `replay_misses` and `replayed_rows` from `manifest.json`;
   - `wall_seconds` and `key_cpu_seconds` from `manifest.json`;
   - the scratch path;
   - the full `summary.csv`;
   - the last 20 lines of `run.log`.

Do not open a pull request, register anything, or edit docs. The X130 thread does that.

## Smoke at the code commit

`python -m tests.canonical.learner_assessment_dose.supplement --smoke --output <scratch> --jobs 1`
exited 0 at the code commit. It replayed two committed keys of each of the five pipelines on
their declared seeds, with 0 misses, and fitted two n = 4,000 keys on the `supplement_smoke`
stream. It took 16 s of wall time on one core. Seconds per key:

| keys | seconds per key |
| --- | --- |
| replayed Q-ok | 0.94 |
| replayed Q-drop | 0.88 |
| replayed Q-ratio-ok | 0.63 |
| replayed Q-ratio-mis | 0.88 |
| replayed Q-ratio-int | 0.72 |
| Q-ok at n = 4,000 | 3.85 |

The supplement modules were unchanged from the earlier smoke, which read 0.55 to 0.92 s for a
replayed key and 3.55 s for an n = 4,000 key. That spread is machine load. Budget from the
slower smoke: 400 x 0.91 + 600 x 0.75 + 200 x 3.85 = about 1,580 CPU-seconds, about 0.44 CPU-h.
