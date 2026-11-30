# Runner brief: X2 S1 `replicate-weight-tmle` declared run (two shards, then the merge)

You only run this study. Do not change any code, script, threshold, seed, test or declared reading,
and do not rerun anything to change a result. Do not run the pilot. Do not run the test suite.
Do not read, summarize or interpret any result, and do not open a pull request. Never pass
`--fresh` or `--replicates`.

**Placement: cloud, two runners, then one merge.** The run is 49.2 CPU-h of work: the property
phase, measured in the pilot at the sized counts (`pilot-timing.csv`), plus the 0.17 CPU-h primary.
The pilot sustained about 3.6 CPU-h per hour of wall time on 4 cores, including one relaunch.

| plan | work | wall time on 4 vCPU |
| --- | --- | --- |
| one runner | 49.2 CPU-h | about 13.5 h of run, plus 1 h of setup |
| two shards | 24.6 and 24.4 CPU-h | about 6.75 h of run each, about 7.75 h with setup |

Two shards, each run in parallel, give a pushed pair of shards in about 8 hours. The merge then
fits only the primary, in about 30 minutes plus setup. The local Study queue is busy (item 63, about
446 CPU-h), so the cloud is sooner.

| shard | cells | keys | work (CPU-h) | run branch | data branch |
| --- | --- | --- | --- | --- | --- |
| 1/2 | A63, B63, U, R0 | 36,800 | 24.6 | `claude/x2-s1-run-shard-1` | `claude/x2-s1-shard-1-data` |
| 2/2 | A15, A31, B15, B31, A31m, S3, P, UW | 150,800 | 24.4 | `claude/x2-s1-run-shard-2` | `claude/x2-s1-shard-2-data` |

Each run branch is a fixed copy of the code commit and never moves. The driver's guard needs `HEAD`
equal to a pushed upstream, and the resume key holds the commit. Each data branch carries only that
shard's tarball, so it never touches the checkout the shard runs from.

Commit: cleverly-tmle `9e1de8e96a1dbe5cb4aea1ea4a414abefc8d50cc` (branch `claude/project-thread-xe2yph`). Every runner, and the merge,
uses exactly this commit and the locked environment below. The resume key holds the commit and the
Python, numpy, scipy, pandas and scikit-learn versions, and the merge refuses shards whose keys
differ.

---

## Shard K (runner 1 runs K = 1, runner 2 runs K = 2)

Each runner follows this section with its own `K`. Nothing else differs between the two.

### 1. Set up

```bash
K=1   # or 2
cd /home/user
[ -d cleverly-tmle ] || git clone https://github.com/esbraun/cleverly-tmle
cd /home/user/cleverly-tmle
git fetch origin claude/project-thread-xe2yph
git checkout -b claude/x2-s1-run-shard-$K 9e1de8e96a1dbe5cb4aea1ea4a414abefc8d50cc
git push -u origin claude/x2-s1-run-shard-$K
git rev-parse HEAD @{u}   # both must print 9e1de8e96a1dbe5cb4aea1ea4a414abefc8d50cc
git status -s             # must print nothing
uv sync --locked --extra dev --python 3.13.14
.venv/bin/python -c "import platform, numpy, scipy, pandas, sklearn, cleverly; print(platform.python_version(), numpy.__version__, scipy.__version__, pandas.__version__, sklearn.__version__, cleverly.__file__)"
nproc --all               # note it; it is J below
```

- The version line must start `3.13.14 2.5.4 1.18.1 3.1.1 1.9.1`.
- `cleverly.__file__` must lie under `/home/user/cleverly-tmle/src/`.
- Use only `.venv/bin/python`.

If `claude/x2-s1-run-shard-$K` already exists on the remote, fetch it instead and check it out
tracking the remote. It must point at `9e1de8e96a1dbe5cb4aea1ea4a414abefc8d50cc`.

Set up a separate push clone for the data branch, outside the checkout:

```bash
K=1   # or 2
cd /home/user
git clone -q --depth 1 https://github.com/esbraun/cleverly-tmle x2-push-$K
cd /home/user/x2-push-$K
git switch --orphan claude/x2-s1-shard-$K-data
git rm -rqf . 2>/dev/null; true
```

### 2. Run

`O` is the shard's output, outside the checkout and outside `/tmp`.

```bash
K=1   # or 2
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
O=/home/user/x2-s1-shard-$K; J=$(nproc --all)
nohup .venv/bin/python -m tests.canonical.replicate_weight_tmle.regenerate --shard $K/2 --output $O --jobs $J >> /home/user/x2-s1-shard-$K.log 2>&1 &
echo $! > /home/user/x2-s1-shard-$K.pid; date -u +%FT%TZ >> /home/user/x2-s1-shard-$K.starts
```

Pass exactly these flags and no others.

- **The guard.** The driver refuses unless the tree is clean, `HEAD` equals its upstream, and every
  thread variable is 1. If it refuses, report the refusal.
- **What it writes.** The shard writes only into `$O`: `checkpoints/`, `shard.json`, `run.log`, and
  at the end `rows.csv.gz` (and `failures.csv` only if a fit failed).
- **Its first line.** The log's first line reads `shard K/2: N keys into $O`, with N = 36800 for
  shard 1 and 150800 for shard 2. If N differs, stop and report.

### 3. Keep the session active, and check progress

A cloud runner restarts when its session sits idle, and the restart kills background jobs. Never
end your turn while the shard runs. Poll in the foreground: each poll is one command under 10
minutes, and each check prints one short status line, never a log tail.

```bash
K=1   # or 2
for i in 1 2 3; do
  sleep 170
  alive=$(kill -0 $(cat /home/user/x2-s1-shard-$K.pid) 2>/dev/null && echo alive || echo stopped)
  keys=$(find /home/user/x2-s1-shard-$K/checkpoints -name '*.pkl.gz' 2>/dev/null | wc -l)
  echo "$(date -u +%H:%M) $alive keys $keys | $(grep -v '^\s*$' /home/user/x2-s1-shard-$K.log | tail -n 1 | cut -c1-120)"
done
```

**First check at 1 hour.** About 5,400 keys an hour are expected for shard 1 and about 22,000 an
hour for shard 2, though cells differ in cost. If after the first hour of run shard 1 shows fewer
than 2,500 keys, or shard 2 fewer than 10,000, report the count and `nproc --all` to the row thread
(X2). Keep running unless it says otherwise.

**Partial push at half.** At the first check that shows half the shard's keys or more (18,400 for
shard 1, 75,400 for shard 2), push a partial copy. A lost container then loses at most half the
work. Running `tar` against a live shard is safe: each checkpoint is written to a temporary file and
renamed into place, and the driver ignores a missing key on resume.

```bash
K=1   # or 2
cd /home/user/x2-push-$K
rm -f shard-$K.tgz.part-*
tar czf - -C /home/user x2-s1-shard-$K | split -b 40m -d - shard-$K.tgz.part-
git add -A .
git commit -q -m "replicate-weight-tmle shard $K of 2, partial" -m "<COMMIT TRAILERS: the coordinator supplies these lines>"
git push -q -u origin claude/x2-s1-shard-$K-data
```

The tarball is about 20 MB for shard 1 and about 75 MB for shard 2. It is split into 40 MB parts,
so no part nears GitHub's 100 MB file limit. If `git push` fails, report it at the next check and
keep the run going. The `push_files` tool cannot carry a binary tarball, so do not use it.

### 4. Relaunch after a restart or a stop

The shard stopped early when the status reads `stopped` and the log's last line does not read
`shard K/2 wrote ...; complete: True`. Then:

- Check that no shard is still running: `pgrep -fa 'replicate_weight_tmle.regenerate'` must print
  nothing. Do not `pkill -f` a pattern that matches your own command line.
- In `/home/user/cleverly-tmle`, `git rev-parse HEAD @{u}` must print `9e1de8e96a1dbe5cb4aea1ea4a414abefc8d50cc` twice, and
  `git status -s` must be empty. The shard writes nothing into the tree. If a file appears there,
  move it out of the tree before relaunching.
- If `.venv` is gone, rebuild it as in section 1.
- Rerun **the same section-2 block, unchanged, into the same `$O`**.
  - The shard reuses every finished checkpoint, and its log prints
    `cleverly/properties: reusing N checkpointed replicates`.
  - A key that was mid-fit is fitted again on the same seed.
  - `$O/shard.json` adds a run for each relaunch.
- **The container was replaced and `$O` is gone.**
  1. Redo section 1.
  2. If the data branch has a partial commit, restore it:
     `git -C /home/user/x2-push-$K fetch --depth 1 origin claude/x2-s1-shard-$K-data`, then
     `git -C /home/user/x2-push-$K reset --hard FETCH_HEAD`, then
     `cat /home/user/x2-push-$K/shard-$K.tgz.part-* | tar xzf - -C /home/user`.
     If the branch holds no commit, start from nothing.
  3. Rerun section 2.
  4. Report that the machine changed. The merge warns when the shards ran on different machines;
     that warning is expected then.

Count each relaunch.

### 5. When the shard finishes

1. Check that it finished:
   - the log's last line reads `shard K/2 wrote /home/user/x2-s1-shard-K; complete: True`;
   - `.venv/bin/python -c "import json; print(json.load(open('/home/user/x2-s1-shard-$K/shard.json'))['complete'])"`
     prints `True`;
   - `git status -s` in the checkout prints nothing.

   If any of these fails, stop and report.
2. Push the complete shard to its data branch:

```bash
K=1   # or 2
cd /home/user/x2-push-$K
rm -f shard-$K.tgz.part-*
tar czf - -C /home/user x2-s1-shard-$K | split -b 40m -d - shard-$K.tgz.part-
git add -A .
git commit -q -m "replicate-weight-tmle shard $K of 2, complete" -m "<wall time>, <relaunches> relaunches, nproc <J>" -m "<COMMIT TRAILERS: the coordinator supplies these lines>"
git push -q -u origin claude/x2-s1-shard-$K-data
```

   If `git push` fails, stop and report. Push no other branch.
3. Report to the row thread (X2), with no comment on any number:
   - `K`, the data branch and its head commit;
   - `nproc --all` and the version line from section 1;
   - the key count at the first hour;
   - the wall time from the first start to `complete: True`;
   - the number of relaunches, and what each reused;
   - whether `failures.csv` exists.

   Then stop, and keep `$O` until the merge has run.

### 6. Stop and report; do not improvise

Stop and report to the row thread (X2), without changing anything, when any of these happens:

- **Setup fails:**
  - `HEAD` or `@{u}` is not `9e1de8e96a1dbe5cb4aea1ea4a414abefc8d50cc`;
  - the tree is dirty;
  - `uv sync --locked` fails;
  - the version line differs.
- **The driver refuses** (any line starting `refused`). This includes
  `holds shard ... under another resume key`. Never pass `--fresh`.
- **The shard exits without `complete: True`, twice in a row** after relaunches that reused
  checkpoints. This covers a traceback, a `SystematicFailure`, or a `failed` line. Report the last
  20 lines of the log.
- **The run takes too long:**
  - the run, counted from the first start and excluding restart downtime, passes 10 hours on 4
    cores (1.5 times its priced work);
  - or the shard needs more than 3 relaunches.
- **The disk fills.** `$O` holds about 30 MB for shard 1 and 120 MB for shard 2.

---

## The merge (the coordinator runs this after both data branches read `complete`)

Run the merge on one machine, at the same commit and with the same locked environment. It fits only
the 1,000-replication primary (about 0.17 CPU-h) and writes the declared artifacts.

1. **Set up** as in section 1, with branch `claude/x2-s1-results` in place of
   `claude/x2-s1-run-shard-$K`: create it at `9e1de8e96a1dbe5cb4aea1ea4a414abefc8d50cc`, push it, and check `HEAD` and `@{u}`. Run
   `uv sync --locked --extra dev --python 3.13.14` and check the same version line.
2. **Restore both shards**, unless this machine already holds them under `/home/user`:

```bash
for K in 1 2; do
  rm -rf /home/user/x2-pull-$K
  git clone -q --depth 1 --branch claude/x2-s1-shard-$K-data https://github.com/esbraun/cleverly-tmle /home/user/x2-pull-$K
  git -C /home/user/x2-pull-$K log -1 --format=%s   # must read: replicate-weight-tmle shard K of 2, complete
  rm -rf /home/user/x2-s1-shard-$K
  cat /home/user/x2-pull-$K/shard-$K.tgz.part-* | tar xzf - -C /home/user
done
```

3. **Merge**, with `M` a new empty directory outside the checkout:

```bash
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
M=/home/user/x2-s1-merge; mkdir -p $M
nohup .venv/bin/python -m tests.canonical.replicate_weight_tmle.regenerate --merge /home/user/x2-s1-shard-1 /home/user/x2-s1-shard-2 --output $M --jobs $(nproc --all) >> /home/user/x2-s1-merge.log 2>&1 &
```

   - **Refusals.** The merge refuses unless both shards are complete, at `9e1de8e96a1dbe5cb4aea1ea4a414abefc8d50cc` and the same
     resume key, and hold every key once. A refusal is a stop and report.
   - **A different machine.** A `warning: the shards ran on different machines` line is expected
     when the machines differ.
   - **Progress.** Poll as in section 3, on `/home/user/x2-s1-merge.log`. The log reports reusing
     every property checkpoint and then fits the primary.
4. **Commit the declared artifacts.**
   - The run copies them into `tests/canonical/replicate_weight_tmle/`. Check that
     `git status -s` lists only paths there.
   - Commit them on `claude/x2-s1-results` with the attribution placeholder line, and push.
   - Report the branch, its head commit, the merge log's last line, and the files committed.
   - The row thread reads the result.
