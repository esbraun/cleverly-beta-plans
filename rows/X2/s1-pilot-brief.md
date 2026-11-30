# Runner brief: X2 S1 `replicate-weight-tmle` pilot (fits and oracle Monte Carlo)

You only run this pilot. Do not change any code, script, threshold, seed, test or declared reading,
and do not rerun anything to change a result. Do not run the declared study
(`tests/canonical/replicate_weight_tmle/regenerate.py`) or any `--shard`, `--merge` or `--extend`
command. Do not run the test suite. Do not read, summarize or interpret the pilot's tables, and do
not open a pull request.

**Placement: cloud, one runner.** The pilot is 13.8 CPU-h of work:

| part | CPU-h |
| --- | --- |
| fits | 10.2 |
| oracle Monte Carlo | 3.4 |
| the pilot rows' own oracle values | 0.2 |

The declared budget is `PILOT_CPU_HOURS` = 17.4. On 4 cores that is about 3.5 to 4 hours of run,
plus about 1 hour to set up, copy and push, so **about 5 hours to a pushed result**.

The local alternative is the Study queue. It is running item 63, about 446 CPU-h, with items 64 and
65 queued behind it, so the earliest local start is days away. The cloud is sooner. The pilot
cannot be sharded and does not need to be.

## 1. Set up

- **Code.** Use cleverly-tmle branch `claude/project-thread-xe2yph` at commit
  `283db93a382634bb55859f51d52c62639af6ba9c`, exactly. The pilot pins this commit in its output
  and refuses to resume at another.
- **Declaration.** cleverly-beta-plans `rows/X2/s1-declaration.md`. It is for reference only, and
  you need not read it.

```bash
cd /home/user
[ -d cleverly-tmle ] || git clone https://github.com/esbraun/cleverly-tmle
cd /home/user/cleverly-tmle
git fetch origin claude/project-thread-xe2yph
git checkout --detach 283db93a382634bb55859f51d52c62639af6ba9c
git rev-parse HEAD      # must print 283db93a382634bb55859f51d52c62639af6ba9c
git status -s           # must print nothing
uv venv --python 3.13 && uv pip install -e ".[dev]"
.venv/bin/python -c "import cleverly, sklearn; print(cleverly.__file__, sklearn.__version__)"
nproc --all             # note it; use it as J below
```

`cleverly.__file__` must lie under `/home/user/cleverly-tmle/src/`. Use only `.venv/bin/python`,
never a bare `python` or `pytest`: the system Python lacks scikit-learn.

## 2. Run

Set `P` to a directory outside the checkout and outside `/tmp`, so it survives a restart. Set `J`
to the `nproc --all` value.

```bash
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=/home/user/x2-s1-pilot; J=$(nproc --all); mkdir -p $P
nohup .venv/bin/python -m tests.studies.replicate_weight_tmle_pilot --output $P/out --jobs $J >> $P/pilot.log 2>&1 &
echo $! > $P/pid; date -u +%FT%TZ >> $P/starts
```

Run exactly these arguments: no `--draws`, `--cells`, `--stream` or `--oracle-draws`. They default
to the declared plan, which is 72,000 fit keys and then 480 oracle chunks on the `"pilot"` stream.
The command writes nothing inside the checkout. Each finished key goes to
`$P/out/checkpoints/cleverly/properties/`, and each finished oracle chunk to
`$P/out/oracle-chunks/`. `$P/out/pilot-run.json` pins the arguments and the commit.

## 3. Keep the session active, and check progress

A cloud runner machine restarts when its session sits idle, and the restart kills background jobs.
Never end your turn while the pilot runs. Poll in the foreground: each poll is one command under 10
minutes, and each check prints one short status line, never a log tail.

```bash
P=/home/user/x2-s1-pilot
for i in 1 2 3; do
  sleep 170
  alive=$(kill -0 $(cat $P/pid) 2>/dev/null && echo alive || echo stopped)
  keys=$(find $P/out/checkpoints -name '*.pkl.gz' 2>/dev/null | wc -l)
  chunks=$(find $P/out/oracle-chunks -name '*.pkl' 2>/dev/null | wc -l)
  echo "$(date -u +%H:%M) $alive keys $keys/72000 chunks $chunks/480 | $(grep -v '^\s*$' $P/pilot.log | tail -n 1 | cut -c1-120)"
done
```

The pilot fits every key first, then runs the oracle chunks, then writes the pilot files and prints
one final line starting `pilot written to`. When the status reads `stopped`, check how it ended:

```bash
P=/home/user/x2-s1-pilot
grep -c '^pilot written to' $P/pilot.log; grep -c -E 'Traceback|Error|refused' $P/pilot.log
ls $P/out
```

It finished cleanly when the first count is 1, the second is 0, and `$P/out` holds the ten files
`pilot-rows.csv.gz`, `pilot-summary.csv`, `pilot-levers.csv`, `pilot-withheld.csv`,
`pilot-oracle-moments.csv`, `pilot-oracle.csv`, `pilot-centres.csv`, `pilot-plan.csv`,
`pilot-sizing.csv` and `pilot-timing.csv`. It may also hold `pilot-failures.csv`, which records keys
that raised; it is data, so copy it like the others. Otherwise, see the stop conditions in section 6.

**First check at 1 hour.** About 28,000 keys an hour is expected on 4 cores, though cells differ in
cost. If fewer than 12,000 keys are checkpointed after the first hour of run, report the count and
the core count to the row thread, then keep running unless it says otherwise.

## 4. Relaunch after a restart or a stop

- Check that no pilot is still running: `pgrep -fa 'tests.studies.replicate_weight_tmle_pilot'`
  must print nothing. Do not `pkill -f` a pattern that matches your own command line.
- In `/home/user/cleverly-tmle`, check that `git rev-parse HEAD` is still
  `283db93a382634bb55859f51d52c62639af6ba9c` and that `git status -s` is empty. The pilot writes
  nothing into the tree, so the tree should be clean. Move out any file that is not.
- If `.venv` is gone, rebuild it as in section 1.
- Rerun **the same section-2 block, with the same `P` and the same arguments**. Do not delete or
  move `$P/out`.
  - The pilot reuses every finished key and oracle chunk. Its log prints
    `cleverly/properties: reusing N checkpointed replicates`, and N should be at least the last
    `keys` count you saw.
  - A key that was mid-fit when the run stopped is fitted again on the same seed, so a relaunch
    loses at most the work in flight.
  - The `>>` appends to `pilot.log`, and `$P/starts` gains a line for each relaunch.

## 5. When it finishes: commit the pilot files

Commit only the pilot's files. They go into `tests/canonical/replicate_weight_tmle/`, on a new
branch `claude/x2-s1-pilot` that starts at the pilot commit. The design test
`test_a_declared_run_refuses_until_the_pilot_is_read` fails on this branch by design, because the
files are present while `PILOT_READ` is still False. The row thread's reading commit resolves that.
Do not run the test, and do not try to fix it.

```bash
cd /home/user/cleverly-tmle
P=/home/user/x2-s1-pilot
git checkout -b claude/x2-s1-pilot 283db93a382634bb55859f51d52c62639af6ba9c
D=tests/canonical/replicate_weight_tmle
cp $P/out/pilot-*.csv $P/out/pilot-rows.csv.gz $P/out/pilot-run.json $D/
git add $D/pilot-*.csv $D/pilot-rows.csv.gz $D/pilot-run.json
git status -s      # only those files, all under tests/canonical/replicate_weight_tmle/
git commit -F - <<'EOF'
Add the X2 S1 replicate-weight-tmle pilot files

Pilot run at 283db93a3 on <nproc> cores: <wall time>, <restarts> restarts.

<the commit attribution lines your own session gives you>
EOF
git push -u origin claude/x2-s1-pilot
```

Never copy `checkpoints/` or `oracle-chunks/` into the repository or into `/mnt/project-files`.

## 6. Stop and report; do not improvise

Stop and report to the row thread (X2), without changing anything, when any of these happens:

- **Setup fails:**
  - `git rev-parse HEAD` differs from the commit above;
  - `git status -s` is not empty after checkout;
  - the venv install fails;
  - `cleverly.__file__` lies outside the checkout.
- **The pilot exits without its final line.** This covers a traceback, a `SystematicFailure`, a
  `refused:` message, or a nonzero exit. Report the last 20 lines of `pilot.log`.
- **The resume guard refuses a relaunch** (`refused: ... was started with ...`). Do not delete
  `pilot-run.json`, and do not start a new `--output`.
- **The run takes too long:**
  - the run, counted from the first start and excluding restart downtime, passes 5.5 hours on 4
    cores (about 22 CPU-h, above the 17.4 budget);
  - or the pilot needs more than 3 relaunches.
- **The disk fills.** The checkpoints take about 300 MB.
- **`git push` fails.** If it fails server-side (`commit_refs`), push the same files to the same
  branch with the GitHub `push_files` tool. If that also fails, report it.

## 7. Report

Send one report to the row thread (X2). It holds:

- the branch `claude/x2-s1-pilot` and its pushed commit sha;
- the list of files committed;
- `nproc --all`, the wall time and the number of relaunches;
- whether `pilot-failures.csv` exists;
- the final `pilot written to ...` line, copied verbatim, with no comment.

Do not interpret any number in it.
