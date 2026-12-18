# X141 part 3: C1 runner brief (cloud): blip-projection keys on the kron and stacked paths

Status: READY (2026-12-18). C1 design reviews 1-3 (Opus medium, in the X141 thread): review 3
found no blocker; its major and minors are fixed at the run commit.

## Placement

About 1,900 keys (q_cf 200, d_pi 500, d_r 500, n_sl 200, l_1000 500), each fitted on both paths
with the comparison solves. Smoke 2026-12-18 on a 4-core cloud container with the `study` extra
(CatBoost), seconds per key, both paths together: n_sl about 92, l_1000 about 41, q_cf about 13,
d_pi about 3, d_r about 1.3. Total about 44,000 core-seconds (12 core-hours) for the run plus
about 1,500 for the controls: about 3.5 hours of wall time at 4 workers. Choice: **cloud**, one
run-only Sonnet medium runner, no shards (well under the runner's 24 h).

## What runs

`python -m tests.diagnostics.x141_p3_c1.run` (module docstring: the rules). It writes JSON
lines under `--out` only, nothing into the repository, and a relaunch skips the keys already
recorded there. Every record carries the hashes of the harness, of the code under test, numpy's
version and `OPENBLAS_NUM_THREADS`, and the summary refuses a run with mixed versions: never edit
anything in the code clone, and keep the thread variables below in every call.

- Repository: cleverly-tmle, **frozen run branch `claude/x141-p3-run`** at commit `727b72c5`.
  Step 1 fetches it once; after that never fetch, pull or reset the code clone.
- Results and checkpoints: cleverly-beta-plans branch `claude/x141-p3-c1-records`, folder
  `rows/X141/p3/c1/`.
- Scratch: `/tmp/x141p3` (env, venv, records, logs, the checkpoint worktree). The last step
  deletes it.

Every code block below is one Bash call, and each starts by sourcing the env file.

## Sequence

**1. Setup, once per container.**

```bash
mkdir -p /tmp/x141p3
cat > /tmp/x141p3/env.sh <<'EOF'
export D=/tmp/x141p3 O=/tmp/x141p3/out
export W=/tmp/x141p3/ckpt/rows/X141/p3/c1
export B=claude/x141-p3-c1-records
export PY=/tmp/x141p3/venv/bin/python
export PYTHONPATH=/home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
source /tmp/x141p3/env.sh && cd /home/user/cleverly-tmle
git fetch origin claude/x141-p3-run
git checkout --detach 727b72c529
git status --porcelain                     # must print nothing
UV_PROJECT_ENVIRONMENT=/tmp/x141p3/venv uv sync --locked --extra dev --extra study
$PY -c "import cleverly; print(cleverly.__file__)"   # must be /home/user/cleverly-tmle/src/cleverly/__init__.py
nproc --all
```

If `uv sync --locked` fails, stop and report; do not install anything else.

**2. Checkpoint worktree and push script, once per container.**

```bash
source /tmp/x141p3/env.sh && cd /home/user/cleverly-beta-plans
git worktree prune
if git -C /tmp/x141p3/ckpt rev-parse --is-inside-work-tree > /dev/null 2>&1; then
  echo "worktree already there"
else
  rm -rf /tmp/x141p3/ckpt
  git ls-remote --exit-code origin refs/heads/$B > /dev/null; code=$?
  if [ $code -eq 0 ]; then
    git fetch origin $B && git worktree add -B $B /tmp/x141p3/ckpt FETCH_HEAD || { echo "STOP: worktree failed"; exit 1; }
  elif [ $code -eq 2 ]; then
    git fetch origin main && git worktree add -B $B /tmp/x141p3/ckpt origin/main || { echo "STOP: worktree failed"; exit 1; }
  else
    echo "STOP: could not reach the remote; run this block again in a minute"; exit 1
  fi
fi
cat > /tmp/x141p3/push.sh <<'EOF'
set -eu
source /tmp/x141p3/env.sh
mkdir -p $W
for part in run ctl-score ctl-final-score ctl-weights; do
  if [ -d $O/$part ]; then
    mkdir -p $W/$part
    for f in $O/$part/*.jsonl $O/$part/*.json; do [ -e "$f" ] && gzip -1 -n < $f > $W/$part/$(basename $f).gz; done
  fi
done
cp $O/*.summary.json $W/ 2>/dev/null || true
cd /tmp/x141p3/ckpt
# -f: the plans .gitignore ignores *.gz.
git add -A -f rows/X141/p3/c1
git diff --cached --quiet || git commit -qm "X141 part 3 C1 records checkpoint"
git push -q origin HEAD:$B
[ "$(git rev-parse HEAD)" = "$(git ls-remote origin refs/heads/$B | cut -f1)" ] || { echo "branch tip is not the pushed commit"; exit 1; }
EOF
echo ok
```

A `STOP` line ends the block: run it again a minute later, and never go on before it prints `ok`.

**3. Restore, before every launch.** On a first launch this does nothing. In a successor
container it brings back the last pushed records, so the run skips the keys they hold.

```bash
source /tmp/x141p3/env.sh
for part in run ctl-score ctl-final-score ctl-weights; do
  if [ -d $W/$part ] && [ ! -e $O/$part ]; then
    mkdir -p $O/$part
    for f in $W/$part/*.gz; do gunzip -c $f > $O/$part/$(basename $f .gz); done
    echo restored $part
  fi
done
```

**4. Launch, and relaunch with the same command.** The script runs the three controls (two keys
a scene each), then the run, then the four summaries. Each `fit` skips recorded keys.

```bash
source /tmp/x141p3/env.sh && cd /home/user/cleverly-tmle && mkdir -p $O
cat > $D/all.sh <<'EOF'
source /tmp/x141p3/env.sh && cd /home/user/cleverly-tmle
J=$(nproc --all)
for c in score final-score weights; do
  $PY -m tests.diagnostics.x141_p3_c1.run fit --out $O/ctl-$c --replicates 2 --jobs $J --control $c || exit 1
done
$PY -m tests.diagnostics.x141_p3_c1.run fit --out $O/run --jobs $J || exit 1
for c in score final-score weights; do
  $PY -m tests.diagnostics.x141_p3_c1.run summarize $O/ctl-$c --replicates 2 --control $c > $O/ctl-$c.summary.json
done
$PY -m tests.diagnostics.x141_p3_c1.run summarize $O/run > $O/run.summary.json
echo ALL-DONE > $O/done
EOF
if [ -f $D/pid ] && ps -p $(cat $D/pid) -o args= 2>/dev/null | grep -q all.sh; then
  echo "already running as $(cat $D/pid): go to step 5"
else
  rm -f $O/done
  nohup bash $D/all.sh >> $D/stdout.log 2>&1 &
  echo $! > $D/pid; sleep 60; tail -3 $D/stdout.log
fi
```

**5. Wait and push checkpoints.** One call per check, Bash timeout `3300000`. Never end your
turn while the run is alive: the container restarts when the session sits idle.

```bash
source /tmp/x141p3/env.sh
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $D/pid) --log $D/stdout.log \
  --done-file $O/done --max-minutes 50 --checkpoint-every 30 \
  --progress-cmd "cat $O/run/records-*.jsonl 2>/dev/null | wc -l" \
  --checkpoint-cmd "bash /tmp/x141p3/push.sh"
```

- `running`: call again. If the long Bash timeout is refused, use `--max-minutes 9` with timeout
  `600000` and say so in the report.
- `stopped`: read `tail -30 $D/stdout.log`, then steps 3 to 5 again. If it stops twice with the
  same error, report the error to the X141 thread and stop.
- `ckpt-failed`: run `bash /tmp/x141p3/push.sh` by hand to see why; if `git push` fails
  server-side ("commit_refs"), use the REST fallback in plans `guide/environment.md`.
- After a container restart: steps 1 to 5 again.

**6. Finish.** Push once more, then read the four summaries.

```bash
source /tmp/x141p3/env.sh && bash /tmp/x141p3/push.sh
for f in $O/*.summary.json; do echo $f; python -c "import json,sys; d=json.load(open('$f')); print({k: d[k] for k in ('match','expected','recorded','missing','mismatched','errors','near_tie_keys','unparsed_lines','harness_versions') if k in d}, d.get('caught_keys'), d.get('blind_keys'))"; done
```

Report to the X141 thread in one message: each summary's `match`, `expected`, `recorded`,
`mismatched`, `errors`, `near_tie_keys`, `caught_keys` and `blind_keys`, the run's
`largest_gaps` and `seconds`, the core count, and the records branch commit. Do not interpret
or rerun anything. Expected: the run summary's `match` true; each control's `match` true (every
key caught). Any other outcome is reported as it is.

**7. Clean up.** `rm -rf /tmp/x141p3` after the final push is confirmed, and
`git -C /home/user/cleverly-beta-plans worktree prune`.
