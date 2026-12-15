# X141 C1 runner brief (cloud, sharded): adaptive TMLE primary replicates with the dense hook

Status: READY (2026-12-15). C1 design review 9: ready. Replaces `brief-c1-2.md` for the rest
of C1. The laptop is offline, and the selective study stopped there at 1,186 of 4,800
replicates (all matching), with its records and checkpoints on the laptop. The trial study
passed on the laptop at `874e935c` (47,600 of 47,600 match, plans branch
`claude/x141-c1-results`), but the code branch has since merged main, which changed the
nuisance code feeding every selection, so plan section 5's rule reruns it on the final code.

Smokes on the run commit's library (2026-12-15, 4-core cloud container): selective shard 1/1200
(4 replicates) and trial shard 1/1400 (34 replicates) both complete and matching; a relaunch
reused every checkpoint in 4 s; a deleted record line made the relaunch refit that replicate.

## Placement

| study | primary core-seconds | shards (4 cores each) | hours per shard |
| --- | --- | --- | --- |
| selective | 2,400 replicate pairs x about 235 s (s6_cv about 170 s, s6_pooled about 60 s, reference about 4 s) = about 156 core-hours | 4 | about 10 |
| trial | 47,600 replicates x about 4.4 s (34 in 40 s wall on 4 cores, reference included) = about 58 core-hours; main's own declared trial took 7.9 h on 4 cores | 2 | about 7.5 |

Choice: **cloud**, six run-only Sonnet medium runners in parallel, one per shard, each well
under the 24 h runner limit.

## What runs

`python -m tests.canonical.atmle_equivalence shard <study> --record $R --shard i/k --output $O
--jobs $(nproc --all)`. It fits the declared primary replicates whose replicate number is
`i - 1` modulo `k` (every scenario of each), with the hook comparing every `select_working_model`
and `WorkingDictionary.fit` call against the dense `bcf54f01` code. It runs no declared run and
writes nothing into the repository. A relaunch reuses the checkpoints, refits any checkpointed
replicate that has no record line, and refuses another commit or a dirty tree.

- Repository: cleverly-tmle, **frozen run branch `claude/x141-c1-run-6`** at commit
  `129134cb`. (`-run-4` and `-run-5` are unused earlier freezes.) The row thread never moves
  this branch. Step 1 fetches it once; after that never fetch, pull or reset the code clone.
- Shards, one runner each: selective `1/4`, `2/4`, `3/4`, `4/4`; trial `1/2`, `2/2`. Never run
  the same shard in two places at once.
- Checkpoint branch per shard on cleverly-beta-plans: `claude/x141-c1-<study>-s<i>` (one branch
  per shard instead of the guide's `<run branch>-ckpt`, so six runners never race on one branch).

Every code block below is one Bash call, and each starts by sourcing the env file, because
shell variables do not carry between calls.

## Sequence

**1. Setup, once per container.** Replace the first line's values with your shard's
(selective: `S=selective K=4 N=1200`; trial: `S=trial K=2 N=23800`; `I` is your shard number).

```bash
S=selective; I=2; K=4; N=1200
mkdir -p /tmp/x141
cat > /tmp/x141/env.sh <<EOF
export S=$S I=$I K=$K N=$N
export D=/tmp/x141/c1-$S-$I
export R=/tmp/x141/c1-$S-$I/records O=/tmp/x141/c1-$S-$I/out
export W=/tmp/x141/ckpt-$S-$I/x141-c1/$S/s$I
export B=claude/x141-c1-$S-s$I
export PY=/tmp/x141/venv/bin/python
export PYTHONPATH=/home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
source /tmp/x141/env.sh && cd /home/user/cleverly-tmle
git fetch origin claude/x141-c1-run-6
git checkout --detach 129134cb
git status --porcelain                     # must print nothing
UV_PROJECT_ENVIRONMENT=/tmp/x141/venv uv sync --locked --extra dev
$PY -c "import cleverly; print(cleverly.__file__)"   # must be /home/user/cleverly-tmle/src/cleverly/__init__.py
$PY -c "from tests.diagnostics.rm18_shared import _installed_digest; print(_installed_digest())"
nproc --all
```

Report the digest and core count in your final message. If `uv sync --locked` fails, stop and
report; do not install anything else.

**2. Checkpoint worktree and push script, once per container.**

```bash
source /tmp/x141/env.sh && cd /home/user/cleverly-beta-plans
git worktree prune
if git -C /tmp/x141/ckpt-$S-$I rev-parse --is-inside-work-tree > /dev/null 2>&1; then
  echo "worktree already there"
else
  rm -rf /tmp/x141/ckpt-$S-$I
  git ls-remote --exit-code origin refs/heads/$B > /dev/null; code=$?
  if [ $code -eq 0 ]; then
    git fetch origin $B && git worktree add -B $B /tmp/x141/ckpt-$S-$I FETCH_HEAD || { echo "STOP: worktree failed"; exit 1; }
  elif [ $code -eq 2 ]; then
    git fetch origin main && git worktree add -B $B /tmp/x141/ckpt-$S-$I origin/main || { echo "STOP: worktree failed"; exit 1; }
  else
    echo "STOP: could not reach the remote; run this block again in a minute"; exit 1
  fi
fi
cat > /tmp/x141/push.sh <<'EOF'
set -eu
source /tmp/x141/env.sh
: "${R:?}" "${O:?}" "${B:?}" "${W:?}"
git -C /tmp/x141/ckpt-$S-$I rev-parse --is-inside-work-tree > /dev/null
rm -rf $W.new && mkdir -p $W.new/checkpoints $W.new/records
# Checkpoints first, then records: every checkpoint in the snapshot then has its record.
(cd $O/checkpoints && find . -name '*.pkl.gz' -exec cp --parents -t $W.new/checkpoints/ {} +)
for f in $R/*.jsonl; do gzip -1 -n < $f > $W.new/records/$(basename $f).gz; done
if [ -d $R/mismatch ]; then cp -a $R/mismatch $W.new/records/mismatch; fi
cp $O/shard-start.json $W.new/
rm -rf $W && mv $W.new $W
cd /tmp/x141/ckpt-$S-$I
# -f: the plans .gitignore ignores *.gz, *.parquet and *.npz.
git add -A -f x141-c1
git diff --cached --quiet || git commit -qm "X141 C1 $S shard $I/$K checkpoint"
git push -q origin HEAD:$B
ondisk=$(find $W/checkpoints -name '*.pkl.gz' | wc -l)
[ "$(git rev-parse HEAD)" = "$(git ls-remote origin refs/heads/$B | cut -f1)" ] || { echo "branch tip is not the pushed commit"; exit 1; }
tracked=$(git ls-files x141-c1 | grep -c '\.pkl\.gz$' || true)
[ "$tracked" -eq "$ondisk" ] || { echo "checkpoints tracked $tracked, on disk $ondisk"; exit 1; }
EOF
echo ok
```

A `STOP` line ends the block with an error: run the block again a minute later, and never go
on to step 3 before it prints `ok`. Never create the branch from main by hand: an existing
branch would be overwritten by a fresh start.

**3. Restore, before every launch.** On a first launch nothing exists and this does nothing.
In a successor container (or after `/tmp` was cleared) it brings back the last snapshot.

```bash
source /tmp/x141/env.sh && cd /home/user/cleverly-tmle
if [ -d $W/checkpoints ] && [ ! -e $O/checkpoints ]; then
  mkdir -p $O $R && cp -a $W/checkpoints $O/checkpoints && cp $W/shard-start.json $O/
  for f in $W/records/*.jsonl.gz; do gunzip -c $f > $R/$(basename $f .gz); done
  if [ -d $W/records/mismatch ]; then cp -a $W/records/mismatch $R/mismatch; fi
  echo restored $(find $O/checkpoints -name '*.pkl.gz' | wc -l) checkpoints
fi
```

**4. Launch, and relaunch with the same command.** stdout goes beside `$O`, never into it.

```bash
source /tmp/x141/env.sh && cd /home/user/cleverly-tmle && mkdir -p $D
if [ -f $D/pid ] && ps -p $(cat $D/pid) -o args= 2>/dev/null | grep -q atmle_equivalence; then
  echo "already running as $(cat $D/pid): do not launch again, go to step 5"
else
  nohup $PY -m tests.canonical.atmle_equivalence shard $S --record $R --shard $I/$K --output $O \
    --jobs $(nproc --all) >> $D/stdout.log 2>&1 &
  echo $! > $D/pid; sleep 30; tail -3 $D/stdout.log
fi
```

A relaunch logs `reusing N checkpointed replicates` with N about the last progress count.

**5. Wait and push checkpoints.** One call per check, Bash timeout `3300000`. Never end your
turn while the run is alive (the container restarts when the session sits idle).

```bash
source /tmp/x141/env.sh && cd /home/user/cleverly-tmle
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $D/pid) --log $D/stdout.log \
  --done-file $O/shard.json --max-minutes 50 --checkpoint-every 45 \
  --progress-cmd "cat $R/*.jsonl 2>/dev/null | grep -c written_ns" \
  --checkpoint-cmd "bash /tmp/x141/push.sh"
```

- `running`: call again. If the long Bash timeout is refused, use `--max-minutes 9` with timeout
  `600000` and keep `--checkpoint-every 45` (pushes then come every 45 minutes across calls).
- **Rate check**: note each call's `progress`. Expected growth per 50-minute call is about 100
  (selective) or 2,600 (trial). If two calls in a row grow by less than half that, tell the X141
  thread once, with the two counts (and keep running).
- `stopped`: read `tail -30 $D/stdout.log`, then steps 4 and 5 again. If it stops twice with the
  same error, report the error to the X141 thread and stop.
- `ckpt-failed`: run `bash /tmp/x141/push.sh` by hand to see why; if `git push` fails
  server-side ("commit_refs"), use the REST fallback in plans `guide/environment.md`.
- After a container restart: steps 1 to 5 again (step 3 restores if needed).

**6. On `finished`.**

```bash
set -e
source /tmp/x141/env.sh && cd /home/user/cleverly-tmle
bash /tmp/x141/push.sh
$PY -m tests.canonical.atmle_equivalence summarize $S $R --shard $I/$K > $W/summary.json
cp $O/shard.json $O/shard-start.json $O/rows.parquet $W/
[ -f $O/failures.csv ] && cp $O/failures.csv $W/
tail -50 $D/stdout.log > $W/stdout-tail.txt
cd /tmp/x141/ckpt-$S-$I && git add -A -f x141-c1 && git commit -qm "X141 C1 $S shard $I/$K results" && git push -q origin HEAD:$B
git rev-parse HEAD
```

If any line of this block fails, it is safe to run the whole block again; report only once it
prints a commit.

Report to the X141 thread in one message: from `summary.json`, `complete`, `match`,
`replicates`, `expected`, `replicates_failed`, `replicates_mismatched` and the length of
`missing_keys`; whether `failures.csv` exists; the digest and core count from step 1; the branch
and commit. Do not interpret, rerun or change anything.

## Scratch

`/tmp/x141/` (venv, `$D`, env and push scripts, the checkpoint worktree). Once the X141 thread
confirms it has the results, remove the worktree (`git -C /home/user/cleverly-beta-plans worktree
remove --force /tmp/x141/ckpt-$S-$I`) and delete `/tmp/x141/`. The shard branches stay until
the code PR merges.

## What the row thread does with the results

Checks that every `shard.json` has the same `commit`, `installed_distributions` and `modules`;
runs `summarize <study> DIR1 ... DIRk` (gunzipped records of every shard) for plan section 5's
verdict; runs `compare` against main's committed `replicates.parquet` and attributes any key
over the tolerance as plan section 5 says. A record line torn by a snapshot shows in
`broken_lines` and is harmless: its replicate's checkpoint was not in that snapshot, so it was
refitted and recorded again.
