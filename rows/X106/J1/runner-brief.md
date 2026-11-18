# X106 part J1 runner brief: SurvivalCTMLE retention acceptance runs

A mechanical brief for a run-only runner thread (Sonnet medium). Do not change code, thresholds,
scripts, seeds or tests, and do not rerun to change a result. Report back to the J1 thread "Cut
survival C-TMLE candidate retention" (cmsg_01SGEzGjUnRawkmyRzYxJfL9GF25WBhFmF9qPKfdkCwEQm).

## What and why

Paired wall-time and memory comparison of `SurvivalCTMLE.fit` between baseline cleverly-tmle
`5d34744c` (main, the branch point) and candidate `1da5f7dc` (branch
`claude/project-thread-csqt70`), under `rows/X106/J1/comparison-plan.md` sections "Cells, counts
and limits", "Stress cells", "Semantics" and "Study impact". Estimated time: about 2 h 40 min.

## Setup (once)

```bash
nproc --all                      # record it in your report
free -g                          # record total memory
cd /home/user/cleverly-beta-plans && git fetch -q origin && git checkout -q origin/main
cd /home/user/cleverly-tmle && git fetch -q origin claude/project-thread-csqt70 main
uv venv -q --python 3.13 && uv sync --locked --extra all --extra dev
git worktree add /home/user/wt-base 5d34744c
git worktree add /home/user/wt-cand 1da5f7dc
mkdir -p /home/user/x106j1-results
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
E=/home/user/cleverly-beta-plans/rows/X106/J1/evidence/2026-11-15
PY=/home/user/cleverly-tmle/.venv/bin/python
R=/home/user/x106j1-results/results.jsonl
cd $E && $PY sentinels.py /home/user/wt-base /home/user/wt-cand $PY | diff - sentinels.json
```

Then write the machine record:

```bash
$PY - <<'PY' > /home/user/x106j1-results/environment.json
import json, os, platform, subprocess, importlib.metadata as md
pkgs = {p: md.version(p) for p in ("numpy", "scipy", "pandas", "scikit-learn", "psutil")}
print(json.dumps({"nproc_all": int(subprocess.check_output(["nproc", "--all"])),
  "mem_total_kib": int(open("/proc/meminfo").readline().split()[1]), "python": platform.python_version(),
  "packages": pkgs, "threads": {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
  "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")},
  "sentinels": json.load(open("sentinels.json"))}, indent=1))
PY
```

The `diff` line must print nothing. If it prints a difference, stop and report it: the worktrees
are not the commits the plan names. The worktree paths must be exactly `/home/user/wt-base` and
`/home/user/wt-cand` (`drive.py` reads them). Nothing else may run on the machine during the
runs (no tests, no builds, no other study). Re-export the variables above in every new shell.

## Commands, in order

Every command is run from `$E`. Each completed run is appended to `$R` and each pair is printed
as one line. A `stats.py` call prints one JSON object; save every one by appending
`| tee -a /home/user/x106j1-results/stats.txt`.

### 1. 100k pilot, then pairs (primary memory cell and time cell)

```bash
$PY drive.py timing 100000 5 pilot --out $R
$PY stats.py timing 100000 pilot fit 1.5 --metric peak_rss --out $R | tee -a /home/user/x106j1-results/stats.txt
$PY stats.py timing 100000 pilot fit 1.15 --candidate-over-baseline --out $R | tee -a /home/user/x106j1-results/stats.txt
```

Let N be the larger of the two `pairs_needed` values. If either is `REVISE ...` or above 30,
skip the 100k acceptance pairs, finish every other step, and report it. Otherwise:

```bash
$PY drive.py timing 100000 N accept --out $R
$PY stats.py timing 100000 accept fit 1.5 --metric peak_rss --out $R | tee -a /home/user/x106j1-results/stats.txt
$PY stats.py timing 100000 accept fit 1.15 --candidate-over-baseline --out $R | tee -a /home/user/x106j1-results/stats.txt
```

### 2. 10k pilot, then pairs (small-data cells)

```bash
$PY drive.py timing 10000 5 pilot --out $R
$PY stats.py timing 10000 pilot fit 1.10 --candidate-over-baseline --out $R | tee -a /home/user/x106j1-results/stats.txt
$PY stats.py timing 10000 pilot fit 1.05 --metric incremental_rss --candidate-over-baseline --out $R | tee -a /home/user/x106j1-results/stats.txt
```

N is again the larger `pairs_needed` (same REVISE and above-30 rule). Then:

```bash
$PY drive.py timing 10000 N accept --out $R
$PY stats.py timing 10000 accept fit 1.10 --candidate-over-baseline --out $R | tee -a /home/user/x106j1-results/stats.txt
$PY stats.py timing 10000 accept fit 1.05 --metric incremental_rss --candidate-over-baseline --out $R | tee -a /home/user/x106j1-results/stats.txt
```

### 3. Capacity cells, 300k and 1m

```bash
$PY drive.py timing 300000 3 desc --out $R
$PY stats.py timing 300000 desc fit --metric peak_rss --out $R | tee -a /home/user/x106j1-results/stats.txt
$PY drive.py timing 1000000 1 desc --arms base --out $R
$PY drive.py timing 1000000 2 desc --arms cand --out $R
```

The 1m baseline is expected to end `memory-guarded`. That is the expected result, not a failure.

### 4. Wide cell, 50k, p = 6, T = 4

```bash
$PY drive.py s1 50000 1 wide --budget 3600 --out $R
```

### 5. Growth with covariates (p = 6 against p = 2), then the gate

```bash
$PY drive.py s1p2 10000 3 pscale --budget 600 --out $R
$PY drive.py s1 10000 3 pscale --budget 600 --out $R
$PY pscale.py $R | tee -a /home/user/x106j1-results/stats.txt
```

Run `pscale.py` only after step 4 too has finished, since it also reads the wide cell.

### 6. Stress cells

```bash
$PY drive.py s2 10000 1 stress --budget 600 --out $R
$PY drive.py s1 10000 1 trace --trace --budget 1800 --out $R
$PY drive.py s2 10000 1 trace --trace --budget 1800 --out $R
$PY drive.py timing 100000 1 trace --trace --budget 1800 --out $R
```

### 7. Witnesses and spot replay

```bash
for c in w1 w2 w3c w4 w5 w6 w7 w8 w9; do $PY drive.py $c 3000 1 wit --out $R; done
for a in wt-base wt-cand; do
  PYTHONPATH=/home/user/$a/src:/home/user/$a $PY replay.py /home/user/$a \
    > /home/user/x106j1-results/replay-$a.jsonl
done
```

## Keepalive, checkpoints and relaunch

The cloud machine restarts when the session sits idle, which kills background jobs. Start each
`drive.py` command in the background with its output redirected to a log under
`/home/user/x106j1-results/`, then keep the session active with foreground sleep-and-check
polling every few minutes (`tail -n 3` of that log, `wc -l $R`) until it ends. Never end your
turn mid-run. After any restart, redo the setup steps whose results are missing and rerun the
same command: `drive.py` skips the pairs and arms already in `$R` for that case, n and label, and
resumes at the next one. A run killed mid-pair loses only that run.

A run whose reason is not `completed` (`timed out`, `memory-guarded`, `failed`, `refused`) is a
result, not something to retry: let the command finish and report it. A `refused` run means the
isolation or sentinel check failed; stop and report it.

## Where results go

Write outputs only under `/home/user/x106j1-results/`, never inside a git checkout, and run no git
command in the plans clone while a run is going.

1. Copy `results.jsonl`, `stats.txt`, `environment.json`, `replay-wt-base.jsonl`, `replay-wt-cand.jsonl` and the
   drive logs into `rows/X106/J1/evidence/2026-11-15/results/` of the plans clone, on a new branch
   `claude/x106-j1-runner` from `origin/main`, commit, and push that branch (no PR). If the push
   fails with a `commit_refs` error, push the files with the GitHub `push_files` tool instead.
2. Message the J1 thread with the branch SHA, `nproc --all`, total memory, every run's reason,
   for each `stats.py` call its `ratio`, `ratio_geomean`, `lower95`, `upper95`, `pairs_needed`
   and `bitwise_all`, the whole `pscale.py` output, the `warning_texts` of the W7 and W9 runs,
   and whether the two replay files have equal digests on every line.
