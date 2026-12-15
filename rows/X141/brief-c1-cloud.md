# X141 C1 runner brief (cloud, sharded): adaptive TMLE primary replicates with the dense hook

Status: DRAFT (2026-12-15), waiting on C1 design review 6. Smokes on `dbe86679`'s code (2026-12-15): selective shard 1/1200 (4 replicates) and trial shard 1/1400 (34 replicates) both complete and matching; a relaunch reused all 4 selective checkpoints in 4 s; the trial rows equal main's committed `replicates.parquet` to 3e-14 relative. Replaces `brief-c1-2.md` for the rest
of C1. The laptop is offline, and the selective study stopped there at 1,186 of 4,800 replicates
(all matching), with its records and checkpoints on the laptop. The trial study passed on the
laptop at `874e935c` (47,600 of 47,600 replicates match, `claude/x141-c1-results`), but the code
branch has since merged main, so plan section 5's rule ("any later change of library code reruns
C1") reruns it on the final code here.

## Placement

| study | primary core-seconds | shards (4 cores each) | hours per shard |
| --- | --- | --- | --- |
| selective | 2,400 replicate pairs x about 235 s (s6_cv about 170 s, s6_pooled about 60 s, reference about 4 s; smoke 2026-12-15) = about 156 core-hours | 4 | about 10 |
| trial | 47,600 replicates x about 4.4 s (34 replicates in 40 s wall on 4 cores, reference included; smoke 2026-12-15) = about 58 core-hours | 2 | about 7.5 |

Choice: **cloud**, six run-only Sonnet medium runners in parallel, one per shard. Each shard
fits under the 24 h runner limit with room for setup, checkpoint pushes and a restart.

## What runs

`python -m tests.canonical.atmle_equivalence shard <study> --record $R --shard i/k --output $O
--jobs $(nproc --all)`. It fits the study's declared primary replicates whose replicate number
is `i - 1` modulo `k` (every scenario of each such replicate), with the hook comparing every
`select_working_model` and `WorkingDictionary.fit` call against the dense `bcf54f01` code. It
runs no declared run, no properties and no controls, and writes nothing into the repository.

- Repository: cleverly-tmle, **frozen run branch `claude/x141-c1-run-4`** at commit `dbe86679`. The row
  thread never moves this branch. Never fetch, pull or reset the code clone during the run.
- Shards: selective `1/4`, `2/4`, `3/4`, `4/4`; trial `1/2`, `2/2`. One runner per shard. Never
  start the same shard twice at the same time.

## Sequence (bash, in the runner's container)

**1. Setup, once per container.**

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/x141-c1-run-4
git checkout --detach dbe86679
git status --porcelain          # must print nothing
uv venv --python 3.13 /tmp/x141/venv && VIRTUAL_ENV=/tmp/x141/venv uv pip install -e ".[dev]" "scikit-learn<1.10"
PY=/tmp/x141/venv/bin/python
$PY -c "import sklearn,sys; v=tuple(map(int,sklearn.__version__.split('.')[:2])); sys.exit(0 if v<(1,10) else 'STOP: scikit-learn>=1.10')"
$PY -c "import cleverly; print(cleverly.__file__)"   # must be /home/user/cleverly-tmle/src/cleverly/__init__.py
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nproc --all                     # report the count
```

Set the shard's names (example: selective shard 2 of 4):

```bash
S=selective; I=2; K=4; N=1200   # trial: S=trial; K=2; N=23800
D=/tmp/x141/c1-$S-$I; R=$D/records; O=$D/out; mkdir -p $D
B=claude/x141-c1-$S-s$I          # this shard's checkpoint branch on cleverly-beta-plans
```

**2. Checkpoint worktree, once per container.** The shard's branch holds its records and
checkpoints; a successor restores from it.

```bash
cd /home/user/cleverly-beta-plans
git fetch origin $B 2>/dev/null && git worktree add /tmp/x141/ckpt-$S-$I origin/$B -B $B \
  || git worktree add /tmp/x141/ckpt-$S-$I -B $B origin/main
cd /home/user/cleverly-tmle
```

**3. Restore after a restart or in a successor's container** (skip on the first launch): if
`/tmp/x141/ckpt-$S-$I/x141-c1/$S/s$I/` exists and `$D` does not, copy its `records/` to `$R` and
its `checkpoints/` to `$O/checkpoints/`. Never delete `$R` or `$O/checkpoints` before the results
are pushed.

**4. Launch (and relaunch: the same command).**

```bash
nohup $PY -m tests.canonical.atmle_equivalence shard $S --record $R --shard $I/$K --output $O \
  --jobs $(nproc --all) > $D/stdout.log 2>&1 &
echo $! > $D/pid
```

A relaunch logs `reusing N checkpointed replicates` with N about the last count.

**5. Wait and push checkpoints**, one call per check (Bash timeout `3300000`), never ending the
turn while the run is alive:

```bash
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $D/pid) --log $D/stdout.log \
  --done-file $O/shard.json --max-minutes 50 \
  --progress-cmd "cat $R/*.jsonl 2>/dev/null | grep -c written_ns" \
  --checkpoint-cmd "bash /tmp/x141/push-$S-$I.sh"
```

with `/tmp/x141/push-$S-$I.sh` written once at setup:

```bash
cat > /tmp/x141/push-$S-$I.sh <<EOF
set -e
W=/tmp/x141/ckpt-$S-$I/x141-c1/$S/s$I
mkdir -p \$W
rm -rf \$W/records \$W/checkpoints
cp -a $R \$W/records
cp -a $O/checkpoints \$W/checkpoints
cd /tmp/x141/ckpt-$S-$I
git add -A x141-c1
git diff --cached --quiet || git commit -qm "X141 C1 $S shard $I/$K checkpoint"
git push -q origin HEAD:$B
EOF
```

`stopped` means the process ended without `shard.json`: read the stdout tail, then relaunch with
step 4 (no other change). `ckpt-failed`: run the push script by hand; if `git push` fails
server-side, use the REST fallback in plans `guide/environment.md`.

**6. On `finished`.** Run the push script once more, then summarize the shard and push its
outputs beside its records:

```bash
W=/tmp/x141/ckpt-$S-$I/x141-c1/$S/s$I
$PY -m tests.canonical.atmle_equivalence summarize $S $R --expected $N > $W/summary.json
cp $O/shard.json $O/rows.parquet $W/; [ -f $O/failures.csv ] && cp $O/failures.csv $W/
tail -50 $D/stdout.log > $W/stdout-tail.txt
cd /tmp/x141/ckpt-$S-$I && git add -A x141-c1 && git commit -qm "X141 C1 $S shard $I/$K results" && git push -q origin HEAD:$B
```

`$N` is the shard's replicate count: selective 1,200 per shard (600 replicates x 2
scenarios), trial 23,800 per shard (1,400 x 17). Report to the X141 thread in one message: the
summary's `complete`, `match`, `replicates_failed`, `replicates_mismatched`, the stdout's last
line, and the branch and commit. Do not interpret, rerun or change anything.

## Scratch

`/tmp/x141/` (venv, `$D`, the push script, the checkpoint worktree). After the results push,
remove the worktree (`git -C /home/user/cleverly-beta-plans worktree remove --force
/tmp/x141/ckpt-$S-$I`) and delete `/tmp/x141/`. The shard branches stay until the code PR merges.

## What the row thread does with the results

`summarize <study> DIR1 ... DIRk` over every shard's records gives the study's verdict under plan
section 5's rule (complete at 4,800 and 47,600, no failure, every call matches).
`compare <committed replicates.parquet> rows...` diffs the shards' replicate rows against main's
committed artifacts (regenerated by X148-F11 at `65a9ed7f` on a cloud Linux stack) as end-to-end
evidence.
