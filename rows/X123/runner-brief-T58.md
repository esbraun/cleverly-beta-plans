# Runner brief: T58 `learned-rule-contrast-comparators`

Mechanical steps only. Stop and report at any STOP. Do not edit code, docs, the registry or any
declared number except where a step says so.

## 0. Commit and environment

- Repository: `cleverly-tmle`, branch `claude/x123-d`, commit `055242e4072bacd6376bddca47e620764723bb83` (the declaration commit).
- The declared run's guard (RM18 rule R6) needs a clean tree and `HEAD` equal to its upstream, so
  the branch must be pushed before step 4. Check with `git rev-parse HEAD @{u}`; if there is no
  upstream or the two differ, STOP and ask the coordinator to push.
- Work in a worktree of that commit, written `$WT` below:

      cd /home/user/cleverly-tmle && git fetch -q origin
      git worktree add /home/user/wt-t58-run claude/x123-d   # or reuse an existing checkout of the branch
      export WT=/home/user/wt-t58-run
      export PY=/home/user/cleverly-tmle/.venv/bin/python
      export PYTHONPATH=$WT/src:$WT
      export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
      export S=<a scratch directory outside the repository>
      cd $WT
      $PY -c "import cleverly; print(cleverly.__file__)"    # must print $WT/src/cleverly/__init__.py
      nproc --all                                           # write this down as $J
      export J=$(nproc --all)

- Do not run the fast test suite, other studies or other heavy jobs on this machine while a step
  below runs (method-benchmarking.md: a regeneration owns its cores).

## Long steps: keepalive polling

Steps 2 and 4 run for tens of minutes. Start each one in the background with `nohup`, writing to a
log, then poll in the foreground every 3 to 5 minutes for the whole run, each poll a short command
that returns (never one long blocking call). Example:

    nohup <command> > $S/<step>.log 2>&1 &
    echo $! > $S/<step>.pid
    # each poll, every 3 to 5 minutes, until the process is gone:
    kill -0 $(cat $S/<step>.pid) && echo running; tail -n 3 $S/<step>.log; date

Report progress at least every 15 minutes. If the session or the process dies, resume as the
step says.

## 1. Baseline design test (about 2 to 5 minutes)

    $PY -m pytest -q -p no:cacheprovider tests/unit/test_learned_rule_contrast_comparators_design.py

Checkpoint: all pass, with 4 skipped ("the sizing pilot has not been run"). Anything else: STOP.

## 2. Sizing pilot (4,000 draws; about 3,600 CPU-s, so roughly 15 minutes on 4 cores)

    nohup $PY -m tests.studies.learned_rule_contrast_comparators_pilot --raw $S/pilot --jobs $J \
        > $S/pilot.log 2>&1 &

- Poll as above; progress is `wc -l $S/pilot/non_exceptional.jsonl` (target 4,000 lines).
- Resume: run the same command again; it skips the draws already in the file and drops a line cut
  short by a stop.
- When the process has exited and the file holds 4,000 draws:

      $PY -m tests.studies.learned_rule_contrast_comparators_pilot --raw $S/pilot --summarize

  This writes `tests/studies/learned_rule_contrast_comparators_pilot.csv` (22 rows).
- Checkpoint: `solver_warnings` is 0 in every row; every `se_ratio` lies between 0.95 and 1.05.
  Otherwise STOP and report the CSV.

## 3. Design test with the pilot, and the calibration count

    $PY -m pytest -q -p no:cacheprovider tests/unit/test_learned_rule_contrast_comparators_design.py

- All pass with no skip: go to the commit below.
- Only `test_the_calibration_count_meets_the_pilot_rule` fails, with the message
  `raise CALIBRATION_REPLICATES to <R> before the declared run`: this is expected (the arm-pooled
  rule gives 4,800 at ideal ratios over sixteen cells). Then, and only then:
  1. In `tests/studies/learned_rule_contrast_comparators_properties.py` set
     `CALIBRATION_REPLICATES = <R>` (keep the comment; add one sentence: "Raised from 3,600 to
     <R> by the arm-pooled rule on the 4,000-draw pilot before any declared draw.").
  2. In `tests/canonical/learned_rule_contrast_comparators/README.md`, row `interval_calibration`,
     replace "3,600 draws, raised before the run if the pilot's arm-pooled rule asks for more" with
     "<R> draws, the arm-pooled rule on the pilot (planned 3,600)".
  3. In `tests/unit/test_learned_rule_contrast_comparators_design.py`, in
     `test_the_calibration_count`, replace the two lines that compare `family(...)` with
     `properties.CALIBRATION_REPLICATES` by `assert family(3_600) >= 0.95` and
     `assert family(3_200) < 0.95`, and in `test_the_family_wise_false_red_chance` replace
     `properties.CALIBRATION_REPLICATES` by `3_600` (both pin the planning figures).
  4. Re-run the whole design test file. It must pass with no skip.
- Any other failure, a seed test failing after the count changed, or
  `test_the_family_at_the_pilot_values` failing: STOP and report the output and the CSV.
- Run `$PY -m ruff format tests && $PY -m ruff check tests` (or the venv's `ruff` binary).
- Commit (only the files changed in this step):

      git add tests/studies/learned_rule_contrast_comparators_pilot.csv \
              tests/studies/learned_rule_contrast_comparators_properties.py \
              tests/canonical/learned_rule_contrast_comparators/README.md \
              tests/unit/test_learned_rule_contrast_comparators_design.py
      git commit -m "Record the T58 sizing pilot and fix the calibration count" \
        -m "<one line: pilot SE ratio range, coverage range, R>" \
        -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
      Claude-Session: https://claude.ai/code/session_015s36CnLVJ6vNHBttQdzXJP"

- Push to the upstream so the guard of step 4 holds (`git push`). If you may not push, STOP and
  ask the coordinator to push.

## 3b. Smoke run (a few minutes)

    $PY -m tests.canonical.learned_rule_contrast_comparators.regenerate \
        --replicates 8 --allow-failures --property-harness-check 4 \
        --output $S/smoke --jobs $J

Checkpoint: it ends without a traceback, prints "rule agreement 1 on every fitted row" with
`True` in every cell, and every cell's solver warnings are 0. Otherwise STOP.

## 4. Declared run

Declared budget: primary 1,600; calibration 3,600 or the step-3 count; coverage 4,000; necessity
1,200. About 8,000 to 9,100 CPU-s, so roughly 40 to 50 minutes on 4 idle cores.

    git status --short          # must print nothing
    git rev-parse HEAD @{u}     # the two must be equal
    nohup $PY -m tests.canonical.learned_rule_contrast_comparators.regenerate \
        --output $S/declared --jobs $J > $S/declared.log 2>&1 &

- `--output` must be a new, empty directory outside the repository. Pass no other flag.
- Poll every 3 to 5 minutes as above (`tail -n 5 $S/declared.log`). Write down the scratch and
  checkpoint paths the driver prints.
- Resume after a crash: run the same command with a NEW empty `--output` (for example
  `$S/declared-2`). Do not pass `--fresh`. `run.log` records what it reused.
- When it finishes, the driver copies the artifacts into
  `tests/canonical/learned_rule_contrast_comparators/`. A gated verdict that fails still copies
  the run, and the driver then exits with an error: record the error, do not re-run on new
  seeds, and go on to the commit.

## 5. What to commit

Only the files the driver wrote into `tests/canonical/learned_rule_contrast_comparators/`
(`manifest.json`, `run.log`, `replicates.parquet`, `property-replicates.parquet`, `summary.csv`,
`performance-tests.csv`, `equivalence.csv`, `properties.csv`, `harness.csv.gz`, and any
`failures.csv`, `failure-accounting.csv` or `property-failure*` files):

    git add tests/canonical/learned_rule_contrast_comparators/
    git commit -m "Run the declared learned-rule-contrast-comparators study (T58)" \
      -m "<one line: passed or failed, and which families>" \
      -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
    Claude-Session: https://claude.ai/code/session_015s36CnLVJ6vNHBttQdzXJP"

Do not register the study, add support rows, write its method-evidence page or edit the grid:
that is the implementer's next step and depends on the verdicts. Do not push this commit unless
the coordinator says so.

## 6. Report

Commit SHAs of steps 3 and 5; `nproc --all`; the calibration count used; wall time of steps 2 and
4; the scratch and checkpoint paths; from `properties.csv` every row whose `passed` is false;
from `performance-tests.csv` any failed test; the solver-warning total.
