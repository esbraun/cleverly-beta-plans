# X132 Part B pilot P0-B runner brief (2026-12-04, rev 2)

Pilot P0-B of plan B section 5.2 (rev B5), through
`tests/studies/inverse_weight_calibration_longitudinal_pilot.py`. Mechanical; no design judgment.
The study design review (`study-review-p0b.md`) found the LB4 learner wrong and the gates
undersized; the repeat review (`study-review-p0b-2.md`) found the LB4 spline overfitting, LB4's
top rung short of power, LB5 undetectable and this brief's wait unrunnable. All are fixed at the
commit below.

**Commit:** `89e38f72beaaafa6980efb46cb67a62a0a24f58c` (on `claude/project-thread-nzzhpp`).
**Branches:** the run creates `claude/x132-partb-p0` (the run and its results) and
`claude/x132-partb-p0-ckpt` (checkpoint tarballs only). Do not touch Part A's `claude/x132-p0b`
or `claude/x132-p0b-ckpt`. Never force-push or reset an existing remote branch. Runners may
commit and push results to `claude/x132-partb-p0` and checkpoints to
`claude/x132-partb-p0-ckpt`; open no PR. If the container has no `.venv`, create it with
`uv sync --extra dev --extra study` (changes no repo file).

**Report to:** the row thread "Deliver roadmap row X132". **Never** change code, thresholds,
seeds, laws or tests, and never rerun anything to change a result. A traceback or a refusal:
report it to the row thread with the log tail; do not patch, do not rerun.

**Scratch:** `/tmp/x132-partb-p0` and `/tmp/x132-partb-ckpt` on each runner; delete both after the
final push has landed and been reported.

## Placement and work

Cloud, Python only (no R, no container). **Four runners, 4 vCPU each**, in parallel:

| runner | part | chunks | CPU-hours | wall on 4 cores |
| --- | --- | --- | --- | --- |
| A | `--part oracle --shard 1/3` | 398 | about 24 (holds every full-reading key) | 6 to 8 h |
| B | `--part oracle --shard 2/3` | 398 | about 18 | 4 to 6 h |
| C | `--part oracle --shard 3/3` | 394 | about 18 | 4 to 6 h |
| D | `--part balance`, then `--part fits`, then the merge and summary | 220, then 780 | about 15 | 4 to 5 h, then the wait for A to C |

Timing measured on a 4-vCPU cloud machine at this commit with 4 workers: oracle about 1.6 s a
key (fit plus the cumulative members at the learned family) and 1.0 s more on a full-reading key;
balance 10 to 50 s a key by `n`; fits 1.3, 2.4 and 4.6 s a key at `n` 1000, 2000, 4000. Total
about 75 CPU-hours. If a runner is on track for more than 1.5 times its estimate, post that to
the row thread and keep running.

## Shell variables

Environment variables do not survive from one Bash call to the next (`cd` does). Every block
starts with its own variables line; run each block in one call. Set `W` to the runner's letter
and `PART` and `SHARD` as in the table (runner D: `PART=balance`, `SHARD=` empty, then
`PART=fits`).

## Setup (each runner)

The first runner to start creates `claude/x132-partb-p0`; the others check it out.

```bash
cd /home/user/cleverly-tmle
git fetch origin
if git ls-remote --exit-code origin claude/x132-partb-p0 >/dev/null; then
  git fetch origin claude/x132-partb-p0
  git checkout -B claude/x132-partb-p0 origin/claude/x132-partb-p0
else
  git checkout -B claude/x132-partb-p0 89e38f72beaaafa6980efb46cb67a62a0a24f58c
  git push -u origin claude/x132-partb-p0
fi
git branch --set-upstream-to=origin/claude/x132-partb-p0
test "$(git rev-parse HEAD)" = "89e38f72beaaafa6980efb46cb67a62a0a24f58c" || { echo "wrong commit: stop"; exit 1; }
test -z "$(git status --porcelain)" || { echo "tree dirty: stop"; exit 1; }
mkdir -p /tmp/x132-partb-p0
```

## Run

```bash
cd /home/user/cleverly-tmle
W=A; PART=oracle; SHARD=1/3
O=/tmp/x132-partb-p0/runner-$W; P=tests.studies.inverse_weight_calibration_longitudinal_pilot; J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
nohup .venv/bin/python -m $P run --output $O --jobs $J --part $PART ${SHARD:+--shard $SHARD} >> $O.stdout.log 2>&1 &
echo $! > $O.pid
```

`run.log` lines read `done <k>/<total> <group> <first>-<stop> <seconds>s`; a part is finished
when the process has exited and `run.log`'s last line reads `finished part=<part> <total>/<total>`
(A and B: 398/398, C: 394/394, D: balance 220/220 and then fits 780/780). Runner D starts `fits`
only after `balance` has finished, into the same `$O`.

**Keepalive.** Cloud machines restart when a session sits idle, killing background jobs. Keep
the session active for the whole run with foreground sleep-and-check polling every 3 to 5
minutes; never end the turn mid-run. A bare foreground `sleep` is blocked; wait with
`timeout 240 tail -f /dev/null || true` (one Bash call, about 4 minutes), then run the check,
which prints one line:

```bash
W=A; O=/tmp/x132-partb-p0/runner-$W
kill -0 $(cat $O.pid) 2>/dev/null && echo alive || echo stopped; ls $O/chunks | wc -l; tail -1 $O/run.log
```

## Checkpoints, pushes and resume

- Each finished chunk is `$O/chunks/<group>__<first>-<stop>.parquet`, written atomically.
- At least every 30 minutes and after each finished part, push one tarball of the runner's
  output to `claude/x132-partb-p0-ckpt` from a second worktree (never commit into the running
  tree). The first push creates the branch from the run branch; every later push and restore
  builds on `origin/claude/x132-partb-p0-ckpt` and never resets it. Runners push their own file,
  so concurrent pushes only need a rebase:

  ```bash
  cd /home/user/cleverly-tmle
  W=A; O=/tmp/x132-partb-p0/runner-$W; C=/tmp/x132-partb-ckpt
  if [ ! -d $C ]; then
    git worktree prune
    if git ls-remote --exit-code origin claude/x132-partb-p0-ckpt >/dev/null; then
      git fetch origin claude/x132-partb-p0-ckpt
      git worktree add $C -B claude/x132-partb-p0-ckpt origin/claude/x132-partb-p0-ckpt
    else
      git worktree add --no-track $C -B claude/x132-partb-p0-ckpt origin/claude/x132-partb-p0
    fi
  fi
  mkdir -p $C/p0b
  tar czf $C/p0b/runner-$W.tgz --exclude='*.partial' --warning=no-file-changed --warning=no-file-removed -C /tmp/x132-partb-p0 runner-$W runner-$W.stdout.log
  echo "tar exit $?"    # 1 is expected while the run writes; 2 is an error: report it
  cd $C && git add -f p0b/runner-$W.tgz && git commit -qm "X132 P0-B runner $W checkpoint $(ls $O/chunks | wc -l) chunks" \
    && { git push -q origin claude/x132-partb-p0-ckpt || { git pull -q --rebase origin claude/x132-partb-p0-ckpt && git push -q origin claude/x132-partb-p0-ckpt; }; }
  ```

  Post each push's commit to the row thread. If `git push` fails server-side ("commit_refs"),
  push the tarball through the REST git data API (guide `environment.md`, cloud sessions).
- After a restart, restore and resume:

  ```bash
  cd /home/user/cleverly-tmle
  W=A; O=/tmp/x132-partb-p0/runner-$W; C=/tmp/x132-partb-ckpt
  git worktree prune
  git fetch origin claude/x132-partb-p0-ckpt
  [ -d $C ] || git worktree add $C -B claude/x132-partb-p0-ckpt origin/claude/x132-partb-p0-ckpt
  mkdir -p /tmp/x132-partb-p0
  [ -d $O/chunks ] || tar xzf $C/p0b/runner-$W.tgz -C /tmp/x132-partb-p0
  ls $O/chunks | wc -l
  ```

  If `/tmp` survived the restart, `$O/chunks` is newer than the tarball and is kept. Then check
  `git status -s` prints nothing and `HEAD` is the commit above, and run the Run
  block of the unfinished part into the same `$O`. It skips every finished chunk (its log line
  reads `start part=<part> ... todo=<remaining> of <total>`).

## Merge and summary (runner D, after A, B and C have pushed their final tarballs)

Wait until A, B and C have each posted a final push (A and B: `398 chunks`, C: `394 chunks`) and
their processes have exited. Then:

```bash
cd /home/user/cleverly-tmle
C=/tmp/x132-partb-ckpt; P=tests.studies.inverse_weight_calibration_longitudinal_pilot; export PYTHONPATH=.
cd $C && git pull -q origin claude/x132-partb-p0-ckpt && cd /home/user/cleverly-tmle
for w in A B C; do tar xzf $C/p0b/runner-$w.tgz -C /tmp/x132-partb-p0; done
.venv/bin/python -m $P merge --output /tmp/x132-partb-p0/merged \
  /tmp/x132-partb-p0/runner-A /tmp/x132-partb-p0/runner-B /tmp/x132-partb-p0/runner-C /tmp/x132-partb-p0/runner-D
.venv/bin/python -m $P summary --output /tmp/x132-partb-p0/merged
```

`merge` refuses a missing or doubled chunk (2,190 in all) and writes `p0b-records.parquet`;
`summary` writes `p0b-summary.json` (every gate read by code) and prints one line with the
decisions and the stop list.

**Finish in the main tree** (on `claude/x132-partb-p0`; nothing is running): copy
`p0b-summary.json` to `tests/studies/inverse_weight_calibration_longitudinal_p0b.json`, and
`p0b-records.parquet` and every runner's `run.log` (as `run-<W>.log`) and stdout log to `p0b/`;
commit, push, and report the commit and the printed line to the row thread. Do not edit any
other file, do not open a PR; the row thread reads the gates and writes the declaration.
