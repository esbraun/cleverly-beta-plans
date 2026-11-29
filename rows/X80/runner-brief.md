# Runner brief: X80 `option-ratio-trim-hazard` pilot and declared run

This is a run-only task. Do not change code, thresholds, seeds, tests or artifacts in cleverly-tmle,
do not change the plan, and do not rerun anything to change a result. Do not read the results
against the plan: report the numbers and the owner thread reads them.

## Placement

Cloud. The work is about 4.3 CPU-h (pilot 1.9, declared run 2.4 at R = 1,200), measured by the
2026-11-29 smoke on a 4-vCPU cloud container with threads at 1 (`rows/X80/progress.md`). On 4 cores
that is about 70 minutes of wall clock plus about an hour to set up and push: about 2 to 2.5 hours
to a pushed result. The local Study queue holds items 62 to 66, which are hundreds of CPU-h, so a
local run would wait days.

## Setup

- Repository: cleverly-tmle, branch `claude/project-thread-0era73`, commit `f657097c2` (the
  declaration). Check out that branch, confirm `git rev-parse --short=9 HEAD` prints `f657097c2`,
  and that `git status -s` is empty. Nobody else pushes to this branch during the run.
- Build the venv if it is missing: `uv sync --extra dev`.
- In every shell:

```bash
cd <cleverly-tmle checkout>
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
L=$(nproc --all)
```

## Keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run with foreground sleep-and-check polling every 3 to 5 minutes
(a single `sleep 240; <check>` command per call), never end your turn mid-run, and resume from
checkpoints after a restart. Each check prints one short line: processes alive, blocks or cells
done out of the total, the last log line. Never print a log tail.

## Stage 1: the pilot (1,000 draws, about 1.9 CPU-h)

The pilot runs in 40 blocks of 25 draws. Each block writes one parquet file when it finishes, so a
finished block is its checkpoint. Outputs stay outside the repository.

```bash
P=$HOME/x80-pilot; mkdir -p $P
seq 0 25 975 | xargs -P $L -I{} sh -c \
  'test -f '$P'/block_{}.parquet || python -m tests.studies.option_ratio_trim_hazard_pilot run --start {} --draws 25 --out '$P'/block_{}.parquet > '$P'/block_{}.log 2>&1'
```

Run that in the background (`nohup ... &`) and poll it in the foreground. Status line:
`ls $P/*.parquet | wc -l` out of 40, plus `pgrep -fc option_ratio_trim_hazard_pilot`. After a
restart, run the same command again: it skips finished blocks. If a block's log shows a
traceback, stop and report it with the log path.

When all 40 files exist:

```bash
python -m tests.studies.option_ratio_trim_hazard_pilot summarize $P/block_*.parquet
git status -s     # exactly one new file: tests/studies/option_ratio_trim_hazard_pilot.csv
python -m pytest -q tests/unit/test_option_ratio_trim_hazard_design.py 2>&1 | tail -30
```

The design test reads the summary (class `TestThePreRead`). Then commit and push the summary,
whatever the test says:

```bash
git add tests/studies/option_ratio_trim_hazard_pilot.csv
git commit -m "Record the option-ratio-trim-hazard pilot summary (1,000 draws)" \
  -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -u origin claude/project-thread-0era73
```

**If any design test fails, stop here.** Do not start stage 2. Report the failing test names and
their assertion messages, the pushed commit, and the full summary CSV. A failing
`test_the_pilot_rule_keeps_the_declared_count` means the pilot asks for a larger R, which the
owner thread declares; it is not yours to change.

## Stage 2: the declared run (R = 1,200, about 2.4 CPU-h)

Only if every design test passed. HEAD is now the pilot commit and equals its upstream; the tree
must be clean.

```bash
O=$HOME/x80-run-1; test ! -e $O
nohup python tests/canonical/option_ratio_trim_hazard/regenerate.py --output $O --jobs $L \
  > $HOME/x80-run-1.log 2>&1 &
```

Do not pass `--replicates` (that makes it a smoke run). The driver refuses to start unless the tree
is clean, HEAD equals its upstream and every thread variable is 1; if it refuses, report the
refusal. It prints its scratch and checkpoint paths near the top of the log: record them. Poll in
the foreground; the status line is the process alive, the last log line, and the count of files
under `$O`.

Relaunch after a stop: the driver writes primary artifacts into
`tests/canonical/option_ratio_trim_hazard/` before its property phase ends, and its run key hashes
the tree. Before relaunching, move those untracked files out of the tree (for example into
`$HOME/x80-moved/`), check `git status -s` is empty, then run the same command with a new empty
output (`$HOME/x80-run-2`, and so on) and no `--fresh`. Confirm the log says it reused the cached
phases.

A gated verdict that fails still publishes the run: the driver copies its artifacts into the study
directory and then exits with its error. That is a result, not a crash. Do not rerun it.

## When it finishes

1. `git status -s` lists the new artifacts under `tests/canonical/option_ratio_trim_hazard/` (and
   nothing else). Commit them all on the branch, with the driver's exit status and error line, if
   any, in the commit body:

```bash
git add tests/canonical/option_ratio_trim_hazard/
git commit -m "Run option-ratio-trim-hazard at R = 1,200" -m "<exit status, error line if any>" \
  -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -u origin claude/project-thread-0era73
```

   If `git push` fails server-side ("commit_refs"), push the same files with the GitHub
   `push_files` tool to the same branch. Do not open a pull request: the owner thread opens the
   row's PR.
2. Report, in your final message: the pilot commit and the run commit; `nproc --all`; wall and
   CPU time for each stage; any restarts and what was reused; the scratch and checkpoint paths;
   the driver's exit status and error line; the pilot summary CSV; and the rows of
   `properties.csv` and the primary's truth rows with their verdicts, as printed. Stop if the
   pilot passes 4 CPU-h or the run passes 5 CPU-h, and report where it stands.
