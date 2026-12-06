# X132 Part C pilot P0-C runner brief (2026-12-06)

Pilot P0-C of plan C section 5.2 (rev C7), through
`tests/studies/inverse_weight_calibration_families_pilot.py`. Mechanical; no design judgment.
The study design reviews (`study-review-p0c.md`, `-2.md`, `-3.md`; the third: queue as is) are
fixed at the commit below.

**Commit:** `0379bd28a8f2df03538de9745ac158df5166d86c` (on `claude/project-thread-ht43c5`).
**Branches:** the run creates `claude/x132-partc-p0` (the run and its results) and
`claude/x132-partc-p0-ckpt` (checkpoint tarballs only). Do not touch any other `x132` branch.
Never force-push or reset an existing remote branch. Runners may commit and push results to
`claude/x132-partc-p0` and checkpoints to `claude/x132-partc-p0-ckpt`; open no PR. If the
container has no `.venv`, create it with `uv sync --extra dev --extra study` (changes no repo
file).

**Report to:** the row thread "Finish X132 Part C". **Never** change code, thresholds, seeds,
laws or tests, and never rerun anything to change a result. A traceback or a refusal: report it
to the row thread with the log tail; do not patch, do not rerun.

**Scratch:** `/tmp/x132-partc-p0` and `/tmp/x132-partc-ckpt` on each runner; delete both after
the final push has landed and been reported.

## What the run decides (declared before it runs)

`summary` reads every gate by code (`summarize`). A *candidate* gate decides whether a form
ships, and its failure selects the declared fallback: the compatibility reference (else numbers
only), the survival above-cap endpoint redraw (else chi-square, else numbers only), the CL
above-cap form (endpoint, else chi-square, else numbers only), each band row kind (else that
kind's SE alone). A *stop* gate checks what ships whatever the decisions; the printed `stop`
list names the stop gates that failed. A non-empty `stop` list is a result to report, not a
reason to rerun: the row thread finds its cause before the declared study. The smoke at the
commit (censoring steps strictly before the last target time) shows the CL endpoint redraw's
size under the exact null at 0.0026-0.0041 against a level of 0.0031, so `longitudinal above the
cap: endpoint` is the expected CL decision.

## Placement and work

Cloud, Python only (no R, no container). **Four runners, 4 vCPU each**, in parallel:

| runner | parts, in order | chunks | CPU-hours | wall on 4 cores |
| --- | --- | --- | --- | --- |
| A | `survival --shard 1/2` | 225 | about 12.5 | 3.5 to 4.5 h |
| B | `survival --shard 2/2` | 225 | about 12.5 | 3.5 to 4.5 h |
| C | `bands --shard 1/2`, then `mediation` | 400, then 200 | about 13 | 3.5 to 4.5 h |
| D | `timing`, then `bands --shard 2/2`, then `longitudinal`, then the merge and summary | 6, then 400, then 200 | about 11.5 | 3.5 to 4 h, then the wait for A to C |

Timing measured on a 4-vCPU cloud machine with 3 workers: mediation 1.7 s a key, `cs-ties`
1.6 s, `cs-heavy` 5.9 s, bands about 3 s, `cl-ref` about 46 s, `time-10000` about 250 s (untied
times, above the cap), `time-2000` about 15 s. Total about 50 CPU-hours. If a runner is on track
for more than 1.5 times its estimate, post that to the row thread and keep running.

## Shell variables

Environment variables do not survive from one Bash call to the next (`cd` does). Every block
starts with its own variables line; run each block in one call. Set `W` to the runner's letter
and `PART` and `SHARD` as in the table (`SHARD=` empty for an unsharded part).

## Setup (each runner)

The first runner to start creates `claude/x132-partc-p0`; the others check it out.

```bash
cd /home/user/cleverly-tmle
git fetch origin
if git ls-remote --exit-code origin claude/x132-partc-p0 >/dev/null; then
  git fetch origin claude/x132-partc-p0
  git checkout -B claude/x132-partc-p0 origin/claude/x132-partc-p0
else
  git fetch origin claude/project-thread-ht43c5
  git checkout -B claude/x132-partc-p0 0379bd28a8f2df03538de9745ac158df5166d86c
  git push -u origin claude/x132-partc-p0
fi
git branch --set-upstream-to=origin/claude/x132-partc-p0
test "$(git rev-parse HEAD)" = "0379bd28a8f2df03538de9745ac158df5166d86c" || { echo "wrong commit: stop"; exit 1; }
test -z "$(git status --porcelain)" || { echo "tree dirty: stop"; exit 1; }
mkdir -p /tmp/x132-partc-p0
```

## Run

```bash
cd /home/user/cleverly-tmle
W=A; PART=survival; SHARD=1/2
O=/tmp/x132-partc-p0/runner-$W; P=tests.studies.inverse_weight_calibration_families_pilot; J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
nohup .venv/bin/python -m $P run --output $O --jobs $J --part $PART ${SHARD:+--shard $SHARD} >> $O.stdout.log 2>&1 &
echo $! > $O.pid
```

`run.log` lines read `done <k>/<total> <group> <first>-<stop> <seconds>s`; a part is finished
when the process has exited and `run.log`'s last line reads `finished part=<part> <total>/<total>`.
Runners C and D start their next part only after the previous one has finished, into the same
`$O`. Runner D runs `timing` first, with `J=2` set in the Run block after its `J=` (two
`n = 10,000` fits at once fit in memory; four may not), and posts its `run.log` tail to the row
thread.

**Keepalive.** Cloud machines restart when a session sits idle, killing background jobs. Keep
the session active for the whole run with foreground sleep-and-check polling every 3 to 5
minutes; never end the turn mid-run. A bare foreground `sleep` is blocked; wait with
`timeout 240 tail -f /dev/null || true` (one Bash call, about 4 minutes), then run the check,
which prints one line:

```bash
W=A; O=/tmp/x132-partc-p0/runner-$W
kill -0 $(cat $O.pid) 2>/dev/null && echo alive || echo stopped; ls $O/chunks | wc -l; tail -1 $O/run.log
```

## Checkpoints, pushes and resume

- Each finished chunk is `$O/chunks/<group>__<first>-<stop>.parquet`, written atomically.
- At least every 30 minutes and after each finished part, push one tarball of the runner's
  output to `claude/x132-partc-p0-ckpt` from a second worktree (never commit into the running
  tree). The first push creates the branch from the run branch; every later push and restore
  builds on `origin/claude/x132-partc-p0-ckpt` and never resets it. Runners push their own file,
  so concurrent pushes only need a rebase:

  ```bash
  cd /home/user/cleverly-tmle
  W=A; O=/tmp/x132-partc-p0/runner-$W; C=/tmp/x132-partc-ckpt
  if [ ! -d $C ]; then
    git worktree prune
    if git ls-remote --exit-code origin claude/x132-partc-p0-ckpt >/dev/null; then
      git fetch origin claude/x132-partc-p0-ckpt
      git worktree add $C -B claude/x132-partc-p0-ckpt origin/claude/x132-partc-p0-ckpt
    else
      git worktree add --no-track $C -B claude/x132-partc-p0-ckpt origin/claude/x132-partc-p0
    fi
  fi
  mkdir -p $C/p0c
  tar czf $C/p0c/runner-$W.tgz --exclude='*.partial' --warning=no-file-changed --warning=no-file-removed -C /tmp/x132-partc-p0 runner-$W runner-$W.stdout.log
  echo "tar exit $?"    # 1 is expected while the run writes; 2 is an error: report it
  cd $C && git add -f p0c/runner-$W.tgz && git commit -qm "X132 P0-C runner $W checkpoint $(ls $O/chunks | wc -l) chunks" \
    && { git push -q origin claude/x132-partc-p0-ckpt || { git pull -q --rebase origin claude/x132-partc-p0-ckpt && git push -q origin claude/x132-partc-p0-ckpt; }; }
  ```

  Post each push's commit to the row thread. If `git push` fails server-side ("commit_refs"),
  push the tarball through the REST git data API (guide `environment.md`, cloud sessions).
- After a restart, restore and resume:

  ```bash
  cd /home/user/cleverly-tmle
  W=A; O=/tmp/x132-partc-p0/runner-$W; C=/tmp/x132-partc-ckpt
  git worktree prune
  git fetch origin claude/x132-partc-p0-ckpt
  [ -d $C ] || git worktree add $C -B claude/x132-partc-p0-ckpt origin/claude/x132-partc-p0-ckpt
  mkdir -p /tmp/x132-partc-p0
  [ -d $O/chunks ] || tar xzf $C/p0c/runner-$W.tgz -C /tmp/x132-partc-p0
  ls $O/chunks | wc -l
  ```

  If `/tmp` survived the restart, `$O/chunks` is newer than the tarball and is kept. Then check
  `git status -s` prints nothing and `HEAD` is the commit above, and run the Run block of the
  unfinished part into the same `$O`. It skips every finished chunk (its log line reads
  `start part=<part> ... todo=<remaining> of <total>`).

## Merge and summary (runner D, after A, B and C have pushed their final tarballs)

Wait until A and B have each posted a final push of `225 chunks`, C of `600 chunks`, and their
processes have exited. Then:

```bash
cd /home/user/cleverly-tmle
C=/tmp/x132-partc-ckpt; P=tests.studies.inverse_weight_calibration_families_pilot; export PYTHONPATH=.
cd $C && git pull -q origin claude/x132-partc-p0-ckpt && cd /home/user/cleverly-tmle
for w in A B C; do tar xzf $C/p0c/runner-$w.tgz -C /tmp/x132-partc-p0; done
.venv/bin/python -m $P merge --output /tmp/x132-partc-p0/merged \
  /tmp/x132-partc-p0/runner-A /tmp/x132-partc-p0/runner-B /tmp/x132-partc-p0/runner-C /tmp/x132-partc-p0/runner-D
.venv/bin/python -m $P summary --output /tmp/x132-partc-p0/merged
```

`merge` refuses a missing or doubled chunk (1,656 in all) and writes `p0c-records.parquet`;
`summary` writes `p0c-summary.json` (every gate read by code) and prints one line with the
decisions and the stop list.

**Finish in the main tree** (on `claude/x132-partc-p0`; nothing is running): copy
`p0c-summary.json` to `tests/studies/inverse_weight_calibration_families_p0c.json`, and
`p0c-records.parquet` and every runner's `run.log` (as `run-<W>.log`) and stdout log to `p0c/`;
commit, push, and report the commit and the printed line to the row thread. Do not edit any
other file, do not open a PR; the row thread reads the gates and sets the decisions.
