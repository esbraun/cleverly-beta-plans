# Runner brief: X2 S2 `replicate-weight-ltmle` declared run

You only run this study. Do not change any code, script, threshold, seed, test or declared reading,
and do not rerun anything to change a result. Do not run the pilot. Do not run the test suite.
Do not read, summarize or interpret any result, and do not open a pull request. Never pass
`--fresh`, `--replicates` or `--shard`.

**Placement: cloud, one runner, unsharded.** The run is about 3.0 CPU-h for the property phase
(R = 5,600 draws per arm, measured in the pilot) plus about 1 minute for the primary (1,000
replications of `l31_linearized_brr`). On 4 cores with the thread variables at 1 that is about
50 to 60 minutes of run, plus about 30 minutes to set up and push: **under 2 hours to a pushed
result**. Declared budget `BUDGET_CPU_HOURS` = 6.0.

**Code.** cleverly-tmle branch `claude/project-thread-fx9gox-s2-run`, a fixed copy of commit
`5a7d66098bb5ed67041966f003d41d228ce41c1f`. It never moves until your results commit. The driver's
guard needs `HEAD` equal to its pushed upstream, a clean tree and every thread variable at 1, and
the resume key holds the commit.

## 1. Set up

```bash
cd /home/user
[ -d cleverly-tmle ] || git clone https://github.com/esbraun/cleverly-tmle
cd /home/user/cleverly-tmle
git fetch origin claude/project-thread-fx9gox-s2-run
git checkout -B claude/project-thread-fx9gox-s2-run --track origin/claude/project-thread-fx9gox-s2-run
git rev-parse HEAD @{u}   # both must print 5a7d66098bb5ed67041966f003d41d228ce41c1f
git status -s             # must print nothing
uv sync --locked --extra dev --python 3.13
.venv/bin/python -c "import platform, numpy, scipy, pandas, sklearn, cleverly; print(platform.python_version(), numpy.__version__, scipy.__version__, pandas.__version__, sklearn.__version__, cleverly.__file__)"
nproc --all               # note it; it is J below
```

`cleverly.__file__` must lie under `/home/user/cleverly-tmle/src/`. Use only `.venv/bin/python`.
Note the version line for the report.

Set up a separate push clone for checkpoints, outside the checkout:

```bash
cd /home/user
git clone -q --depth 1 https://github.com/esbraun/cleverly-tmle x2-s2-push
cd /home/user/x2-s2-push
git switch --orphan claude/project-thread-fx9gox-s2-run-ckpt
git rm -rqf . 2>/dev/null; true
```

## 2. Run

`O` is the run's scratch output: outside the checkout, outside `/tmp`, and empty. The log goes
beside it, never into it.

```bash
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
N=1; O=/home/user/x2-s2-run-$N; J=$(nproc --all)
nohup .venv/bin/python -m tests.canonical.replicate_weight_ltmle.regenerate --output $O --jobs $J >> /home/user/x2-s2-run.log 2>&1 &
echo $! > /home/user/x2-s2-run.pid; date -u +%FT%TZ >> /home/user/x2-s2-run.starts
```

Pass exactly these flags and no others.

- **The guard.** If the driver refuses (dirty tree, `HEAD` not its upstream, a thread variable not
  1, a non-empty `--output`), report the refusal and stop.
- **Checkpoints.** The driver keeps its checkpoints in a scratch directory under
  `~/.cache/cleverly/runs/`, and prints it near the start of the log as `run scratch: <path>`
  (`grep -m1 'run scratch:' /home/user/x2-s2-run.log`). Note that path as `C`.
- **At the end** the driver writes the artifacts, `manifest.json` and `run.log` into `$O` and copies
  them into `tests/canonical/replicate_weight_ltmle/`, printing `copied <k> files from ... to ...`.
  A gated verdict that fails still copies the files and then exits with the driver's error: that is
  a finished run, not a crash. Do not rerun it.

## 3. Keep the session active, and check progress

A cloud runner restarts when its session sits idle, and the restart kills background jobs. Never
end your turn while the run is going. Poll in the foreground: each poll is one command under 10
minutes, and each check prints one short status line, never a log tail beyond one line.

```bash
for i in 1 2 3; do
  sleep 170
  alive=$(kill -0 $(cat /home/user/x2-s2-run.pid) 2>/dev/null && echo alive || echo stopped)
  files=$(find $HOME/.cache/cleverly/runs -type f 2>/dev/null | wc -l)
  echo "$(date -u +%H:%M) $alive cache-files $files | $(grep -v '^\s*$' /home/user/x2-s2-run.log | grep -v Warning | tail -n 1 | cut -c1-120)"
done
```

**Checkpoint pushes, every 30 minutes of run.** At 30 minutes after the first start, and every
30 minutes after that while the run is alive, push a copy of the checkpoints:

```bash
C=<the checkpoint path from the log>
cd /home/user/x2-s2-push
tar -czf s2-checkpoints.tar.gz -C "$(dirname $C)" "$(basename $C)"
git add -f s2-checkpoints.tar.gz
git commit -q -m "replicate-weight-ltmle declared run checkpoints, partial" -m "<the commit attribution lines your own session gives you>"
git push -q -u origin claude/project-thread-fx9gox-s2-run-ckpt
```

Post nothing for these pushes; mention them in the final report.

## 4. Relaunch after a restart or a stop

A stop counts as a crash only when the log ends in a traceback and no `copied ... files` line.

- `pgrep -fa 'replicate_weight_ltmle.regenerate'` must print nothing. Do not `pkill -f` a pattern
  that matches your own command line.
- `git rev-parse HEAD @{u}` must still print the commit above, and `git status -s` must be empty.
- If the container is new: redo section 1, then restore the checkpoints if the `-ckpt` branch has a
  commit (`git fetch origin claude/project-thread-fx9gox-s2-run-ckpt`, check it out in the push
  clone, and untar `s2-checkpoints.tar.gz` into the directory that held `C`, recreating it with
  `mkdir -p` from the path recorded in your first log).
- Relaunch the section-2 block with `N` one higher (a new, empty `--output`). Keep the old `$O`.
  The new `run.log` records what it reused.

## 5. When it finishes: commit the results

```bash
cd /home/user/cleverly-tmle
git status -s      # only files under tests/canonical/replicate_weight_ltmle/
git add -A -f tests/canonical/replicate_weight_ltmle/
git commit -F - <<'EOF'
Add the X2 S2 replicate-weight-ltmle declared run

Declared run at 5a7d6609 on <nproc> cores: <wall time>, <relaunches> relaunches; driver exit <0 or the error line>.

<the commit attribution lines your own session gives you>
EOF
git push origin claude/project-thread-fx9gox-s2-run
```

If `git status -s` shows anything outside `tests/canonical/replicate_weight_ltmle/`, do not commit;
report it. Never commit the cache or `$O`. Keep `$O` and the cache until the row thread says the
PR merged.

## 6. Stop and report; do not improvise

Stop and report to the row thread without changing anything when: setup fails (wrong `HEAD`, dirty
tree, install fails, `cleverly.__file__` outside the checkout); the guard refuses; the run crashes
more than 3 times; it runs past 3 hours of wall time on 4 cores; the disk fills; or `git push`
fails (if server-side `commit_refs`, push the same files with the GitHub `push_files` tool, and
report if that fails too).

## 7. Report

One report to the row thread: the branch and pushed results commit, the files committed, the
version line, `nproc --all`, the wall time, the number of relaunches, the checkpoint commits pushed,
and the driver's last log line (its exit, including any gate error, quoted as is). Do not interpret
any number.
