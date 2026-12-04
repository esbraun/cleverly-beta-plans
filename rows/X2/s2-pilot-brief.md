# Runner brief: X2 S2 `replicate-weight-ltmle` pilot

You only run this pilot. Do not change any code, script, threshold, seed, test or declared reading,
and do not rerun anything to change a result. Do not run the declared study, any `--shard`, or the
test suite. Do not read, summarize or interpret the pilot's tables, and do not open a pull request.

**Placement: cloud, one runner.** The pilot is 4,000 draws of the `linearized` part (about 0.16 s
each) and 400 draws of each of `refit_brr` (0.7 s) and `refit_jkn` (1.4 s): about 0.4 CPU-h,
declared budget `PILOT_CPU_HOURS` = 0.5. On 4 cores that is about 10 to 15 minutes of run plus
about 30 minutes to set up and push, so **under 1 hour to a pushed result**. The local queue has
no slot sooner than that.

## 1. Set up

Use cleverly-tmle branch `claude/project-thread-fx9gox` at commit
`ab5b8691d08614d759a87172719165e2dc61bbc9`, exactly.

```bash
cd /home/user
[ -d cleverly-tmle ] || git clone https://github.com/esbraun/cleverly-tmle
cd /home/user/cleverly-tmle
git fetch origin claude/project-thread-fx9gox
git checkout --detach ab5b8691d08614d759a87172719165e2dc61bbc9
git rev-parse HEAD      # must print ab5b8691d08614d759a87172719165e2dc61bbc9
git status -s           # must print nothing
uv venv --python 3.13 && uv pip install -e ".[dev]"
.venv/bin/python -c "import cleverly, sklearn; print(cleverly.__file__, sklearn.__version__)"
nproc --all             # note it; use it as J below
```

`cleverly.__file__` must lie under `/home/user/cleverly-tmle/src/`. Use only `.venv/bin/python`.

## 2. Run

`P` is outside the checkout and outside `/tmp`. The log goes beside the output, never into it.

```bash
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=/home/user/x2-s2-pilot; J=$(nproc --all); mkdir -p $P
nohup .venv/bin/python -m tests.studies.replicate_weight_ltmle --pilot $P/out --jobs $J >> $P/pilot.log 2>&1 &
echo $! > $P/pid; date -u +%FT%TZ >> $P/starts
```

Run exactly these arguments: no `--draws` or `--refit-draws`. They default to the declared plan
(4,000 `linearized` keys and 400 keys of each refit part, 4,800 keys). Finished keys are
checkpointed under `$P/out/checkpoints/`.

## 3. Keep the session active, and check progress

A cloud runner machine restarts when its session sits idle, and the restart kills background jobs.
Never end your turn while the pilot runs. Poll in the foreground, each poll one command under 10
minutes, each check one short status line:

```bash
P=/home/user/x2-s2-pilot
for i in 1 2 3; do
  sleep 120
  alive=$(kill -0 $(cat $P/pid) 2>/dev/null && echo alive || echo stopped)
  keys=$(find $P/out/checkpoints -type f 2>/dev/null | wc -l)
  echo "$(date -u +%H:%M) $alive files $keys | $(grep -v '^\s*$' $P/pilot.log | grep -v Warning | tail -n 1 | cut -c1-120)"
done
```

When the status reads `stopped`, it finished cleanly when `$P/out` holds `pilot-rows.csv.gz`,
`pilot-reading.csv`, `pilot-controls.csv` and `pilot-decision.csv`, and
`grep -c Traceback $P/pilot.log` prints 0. `pilot-failures.csv` may also be there; it is data.

**Checkpoint pushes.** The run should finish well inside an hour. If it is still running 1 hour
after the first start, push `$P/out/checkpoints/` to branch `claude/project-thread-fx9gox-s2-pilot-ckpt`
from a second worktree (`git worktree add /home/user/ckpt ab5b8691d08614d759a87172719165e2dc61bbc9`,
copy the directory to `/home/user/ckpt/pilot-checkpoints/`, commit, push), never into the running
tree, and post the commit to the row thread. A successor restores it by copying
`pilot-checkpoints/` back to `$P/out/checkpoints/` before relaunching.

## 4. Relaunch after a restart or a stop

- `pgrep -fa 'tests.studies.replicate_weight_ltmle'` must print nothing. Do not `pkill -f` a
  pattern that matches your own command line.
- `git rev-parse HEAD` must still be the commit above, and `git status -s` empty.
- Rebuild `.venv` if it is gone, then rerun the same section-2 block with the same `P`. Do not
  delete or move `$P/out`. The log should say it reuses the checkpointed replicates.

## 5. When it finishes: commit the pilot files

The files go into `tests/canonical/replicate_weight_ltmle/pilot/`, on a new branch
`claude/project-thread-fx9gox-s2-pilot` that starts at the pilot commit.

```bash
cd /home/user/cleverly-tmle
P=/home/user/x2-s2-pilot
git checkout -b claude/project-thread-fx9gox-s2-pilot ab5b8691d08614d759a87172719165e2dc61bbc9
D=tests/canonical/replicate_weight_ltmle/pilot; mkdir -p $D
cp $P/out/pilot-*.csv $P/out/pilot-rows.csv.gz $D/
git add -f $D
git status -s      # only files under tests/canonical/replicate_weight_ltmle/pilot/
git commit -F - <<'EOF'
Add the X2 S2 replicate-weight-ltmle pilot files

Pilot run at ab5b8691 on <nproc> cores: <wall time>, <restarts> restarts.

<the commit attribution lines your own session gives you>
EOF
git push -u origin claude/project-thread-fx9gox-s2-pilot
```

Never copy `checkpoints/` into the repository or into `/mnt/project-files`.

## 6. Stop and report; do not improvise

Stop and report to the row thread without changing anything when: setup fails (wrong HEAD, dirty
tree, install fails, `cleverly.__file__` outside the checkout); the pilot exits with a traceback
or without the four files; it needs more than 3 relaunches or runs past 2 hours on 4 cores; the
disk fills; or `git push` fails (if server-side `commit_refs`, push the same files with the GitHub
`push_files` tool, and report if that fails too).

## 7. Report

One report to the row thread: the branch and pushed commit sha, the files committed, `nproc --all`,
the wall time, the number of relaunches, and whether `pilot-failures.csv` exists. Do not interpret
any number.
