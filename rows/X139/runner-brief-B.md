# X139 runner brief: PR B equivalence check and performance cells (plan 11.6)

Run-only. Do not change code, thresholds, seeds, tests or artifacts, and do not rerun to change a
result. Report back to the X139 thread (cmsg_01SGEzGjUnRawkmyRzYxJfL9FnsDQdXCWiidXRzGU7PBYv)
when done or blocked.

## Commits

- base: cleverly-tmle `564c2de8` (PR A head, branch `claude/project-thread-fq426a`). PR A changes
  nothing in the continuous-time longitudinal engine after it (ed99e875 to 564c2de8 is tests and
  docs), so PR A's 5.1 second-pass output for `continuous_time_longitudinal` (at ed99e875) is the
  equivalence base and is not rerun.
- candidate: cleverly-tmle `CAND` (PR B head, branch `claude/x139-pr-b`).
- scripts: cleverly-beta-plans `rows/X139/evidence/equivalence.py` and
  `rows/X139/evidence/pr-b/perf_b.py` on branch `claude/project-thread-fq426a`.

## Setup (cloud runner, 4 vCPU; check `free -g` shows at least 16 GiB, else report and stop)

```bash
cd ~/cleverly-tmle
git fetch origin claude/project-thread-fq426a claude/x139-pr-b
git worktree add --detach /tmp/x139b/base 564c2de8
git worktree add --detach /tmp/x139b/cand CAND
for arm in base cand; do cp src/cleverly/_version.py /tmp/x139b/$arm/src/cleverly/; done
PLANS=~/cleverly-beta-plans   # fetch and check out branch claude/project-thread-fq426a
git -C $PLANS fetch origin claude/x139-equivalence-run
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=~/cleverly-tmle/.venv/bin/python
mkdir -p /tmp/x139b/out/eq /tmp/x139b/out/perf
```

Check each arm imports its own tree:
`cd /tmp/x139b/cand && PYTHONPATH=/tmp/x139b/cand/src $PY -c "import cleverly; print(cleverly.__file__)"`
must print `/tmp/x139b/cand/src/cleverly/__init__.py` (likewise `base`).

## Part 1: equivalence (plan 5.1 rule), about 1 to 2 hours

```bash
cd /tmp/x139b/cand && PYTHONPATH=/tmp/x139b/cand/src nohup $PY $PLANS/rows/X139/evidence/equivalence.py \
  run --out /tmp/x139b/out/eq/candidate --jobs 2 --only continuous_time_longitudinal > /tmp/x139b/eq.log 2>&1 &
```

When it prints `done` (or `FAILED`), take the base from the results branch and compare:

```bash
mkdir -p /tmp/x139b/out/eq/base
git -C $PLANS show origin/claude/x139-equivalence-run:rows/X139/evidence/5.1/candidate-ed99e875/continuous_time_longitudinal.csv.gz \
  > /tmp/x139b/out/eq/base/continuous_time_longitudinal.csv.gz
$PY $PLANS/rows/X139/evidence/equivalence.py compare /tmp/x139b/out/eq/base /tmp/x139b/out/eq/candidate \
  > /tmp/x139b/out/eq/compare-B.json
```

If that base file is not on the branch yet (PR A's second pass still running), run Part 2 first
and come back; do not run the base yourself.

## Part 2: performance cells (2 processes at a time beside Part 1, one when Part 1 is done)

Each command writes `<name>.json` and `<name>.frame.csv`. Run them in this order; a finished
JSON is never rerun.

```bash
cd /tmp/x139b/out/perf
P=$PLANS/rows/X139/evidence/pr-b/perf_b.py
C="env PYTHONPATH=/tmp/x139b/cand/src:/tmp/x139b/cand"
B="env PYTHONPATH=/tmp/x139b/base/src:/tmp/x139b/base"
# L4: guard vs traced peak (8 runs, about 30 minutes)
for n in 300 2000; do for p in 2 50; do
  (cd /tmp/x139b/cand && $C $PY $P one L4 --n $n --p $p --trace --out /tmp/x139b/out/perf/L4-n$n-p$p-whole.json)
  (cd /tmp/x139b/cand && $C $PY $P one L4 --n $n --p $p --trace --force-stream --out /tmp/x139b/out/perf/L4-n$n-p$p-stream.json)
done; done
# L1: paired wall time, 3 runs per arm (about 30 minutes)
$PY $P pair L1 --runs 3 --base /tmp/x139b/base --cand /tmp/x139b/cand --dir /tmp/x139b/out/perf
# L2: base refuses before any learner; candidate completes under 13 GiB; L2s forced to stream by a 2 GiB budget
(cd /tmp/x139b/base && $B $PY $P one L2 --out /tmp/x139b/out/perf/L2-base.json)
(cd /tmp/x139b/cand && $C $PY $P one L2 --out /tmp/x139b/out/perf/L2-cand.json)
(cd /tmp/x139b/cand && $C $PY $P one L2s --trace --out /tmp/x139b/out/perf/L2s-cand.json)
# L3 and L5: rounded times (L5 may take several hours)
(cd /tmp/x139b/cand && $C $PY $P one L3 --out /tmp/x139b/out/perf/L3-cand.json)
(cd /tmp/x139b/cand && $C $PY $P one L5 --out /tmp/x139b/out/perf/L5-cand.json)
```

Run the Part 2 block in the foreground of a `nohup bash -c '...' > /tmp/x139b/perf.log 2>&1 &`
wrapper with each line guarded by `[ -f <json> ] ||` (so a relaunch skips finished cells), or
run the lines one at a time; either way keep polling.

## Keepalive, checkpoints, relaunch

- Keep the session active for the whole run with foreground sleep-and-check polling every few
  minutes (tail the logs, list the output JSONs); never end the turn mid-run. Cloud machines
  restart idle sessions and kill background jobs.
- After each finished cell or module, copy its outputs to `$PLANS/rows/X139/evidence/pr-b/runs/`
  (equivalence files under `runs/eq/`), `git add -f` (plans ignores `*.gz`), commit and push to
  the plans branch `claude/x139-pr-b-run` (create it from `origin/claude/project-thread-fq426a`).
  Push at least every 30 minutes.
- After a restart: recreate the worktrees if missing, restore finished outputs from that branch
  into `/tmp/x139b/out/`, and relaunch; `equivalence.py run` skips written modules and the perf
  lines skip existing JSONs.
- A cell that fails or is killed (out of memory) is recorded as such in its log; report it, do
  not fix it and do not rerun it with other settings.

## Where results go

Commit every output, `compare-B.json` and the logs under `rows/X139/evidence/pr-b/runs/` on
`claude/x139-pr-b-run` in cleverly-beta-plans. Do not open a PR. Report to the X139 thread: the
branch head; from `compare-B.json` regenerate true/false, flips and worst scaled difference; and
per perf JSON its `status`, `wall_s`, `traced_peak`, `predicted`, `memory`, `resident`, `walks`
and `frame_sha256`.
