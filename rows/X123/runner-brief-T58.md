# Runner brief: T58 `learned-rule-contrast-comparators`

Mechanical steps only. Stop and report at any STOP. Do not edit code, docs, the registry or any
declared number except where a step says so.

## 0. Commit and environment

- Repository: `cleverly-tmle`, branch `claude/x123-d`, commit `72ead793456149b6a96e96e8c2e0eb8396e20017` (the declaration commit, pushed; HEAD = upstream).
- The declared run's guard (RM18 rule R6) needs a clean tree and `HEAD` equal to its upstream, so
  the branch must be pushed before step 4. Check with `git rev-parse HEAD @{u}`; if there is no
  upstream or the two differ, STOP and ask the coordinator to push.
- Work in a worktree of that commit, written `$WT` below:

      cd /home/user/cleverly-tmle && git fetch -q origin
      git worktree add /home/user/wt-t58-run claude/x123-d   # or reuse an existing checkout of the branch
      export WT=/home/user/wt-t58-run
      export PY=/home/user/cleverly-tmle/.venv/bin/python
      export PYTHONPATH=$WT/src:$WT
      export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
          VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1   # the run's guard checks all five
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

- Poll as above. Progress is the number of valid draws, not lines:

      $PY -m tests.studies.learned_rule_contrast_comparators_pilot --raw $S/pilot --count

- Resume: run the same command again. It ends a line cut short by a stop with a newline, skips
  the valid draws already in the file and re-runs the cut draw.
- When the process has exited, run `--count`. If it prints less than 4000, run the pilot command
  again (in the foreground is fine; it only fills the missing draws) and repeat until `--count`
  prints 4000. Do not use `wc -l`: a cut line counts as a line but not as a draw. Then:

      $PY -m tests.studies.learned_rule_contrast_comparators_pilot --raw $S/pilot --summarize

  This writes `tests/studies/learned_rule_contrast_comparators_pilot.csv` (22 rows).
- Checkpoint: `replicates` is 4000 in every row; `solver_warnings` is 0 in every row; every
  `se_ratio` lies between 0.95 and 1.05. Otherwise STOP and report the CSV.

## 3. The calibration count, then the design test with the pilot

One rule sizes the calibration count: the per-arm rule (`per_arm_replicates`) on the pilot's
sixteen calibration SE ratios. Raise the count first, re-run, and only then require every test to
pass.

1. Run the count test alone:

       $PY -m pytest -q -p no:cacheprovider -s \
           tests/unit/test_learned_rule_contrast_comparators_design.py \
           -k test_the_calibration_count_meets_the_pilot_rule

   - It passes: the declared count (6,400) stands. Go to 3.3.
   - It fails with `STOP: the per-arm rule asks for <R> draws, above the budget cap 26400` (or
     `None`): STOP and report the output and the CSV. Do not raise the count.
   - It fails with `raise CALIBRATION_REPLICATES to <R> before the declared run`: go to 3.2.
   - Any other failure: STOP.
2. Raise the count to `<R>` (a multiple of 400, at most 26,400):
   1. In `tests/studies/learned_rule_contrast_comparators_properties.py` set
      `CALIBRATION_REPLICATES = <R>`. Keep the comment and add one sentence at its end: "Raised
      from 6,400 to <R> by the per-arm rule on the 4,000-draw pilot before any declared draw."
   2. In `tests/canonical/learned_rule_contrast_comparators/README.md`, row
      `interval_calibration`, replace "6,400 draws, the per-arm rule at ideal ratios, raised
      before the run if the rule on the pilot asks for more" with "<R> draws, the per-arm rule on
      the pilot (planned 6,400)".
   3. Do not edit the design test: its planning figures are pinned at `PLANNED_CALIBRATION`.
3. Run the whole design test file, then the seed tests of the sibling studies (a raised count
   changes T58's sample seeds, which they check):

       $PY -m pytest -q -p no:cacheprovider -s tests/unit/test_learned_rule_contrast_comparators_design.py
       $PY -m pytest -q -p no:cacheprovider -n 2 -k "seed" \
           tests/unit/test_fold_evaluated_strata_design.py tests/unit/test_learned_regimen_ltmle_design.py \
           tests/unit/test_learned_rule_arms_design.py tests/unit/test_learned_rule_contrast_design.py \
           tests/unit/test_learned_rule_in_sample_design.py tests/unit/test_learned_rule_intermediate_design.py \
           tests/unit/test_learned_rule_optimal_value_design.py tests/unit/test_learned_rule_stacked_design.py \
           tests/unit/test_learned_rule_strata_design.py

   Both must pass with no skip. Any failure: STOP and report the output and the CSV.
   `test_the_family_at_the_pilot_values` prints one line, `plug-in family pass <p> at <R> draws
   (reported, not gated)`. Copy it into the report. It gates nothing: it reads the raw pilot
   ratios as the truth, which biases it low.
4. Run `$PY -m ruff format tests && $PY -m ruff check tests` (or the venv's `ruff` binary).
5. Commit only the files changed in this step (the properties and README files only if 3.2
   changed them):

       git add tests/studies/learned_rule_contrast_comparators_pilot.csv \
               tests/studies/learned_rule_contrast_comparators_properties.py \
               tests/canonical/learned_rule_contrast_comparators/README.md
       git commit -m "Record the T58 sizing pilot and fix the calibration count" \
         -m "<one line: pilot SE ratio range, coverage range, R, plug-in family figure>" \
         -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
       Claude-Session: https://claude.ai/code/session_015s36CnLVJ6vNHBttQdzXJP"

6. Push to the upstream so the guard of step 4 holds (`git push`). If you may not push, STOP and
   ask the coordinator to push.

## 3b. Smoke run (a few minutes)

    $PY -m tests.canonical.learned_rule_contrast_comparators.regenerate \
        --replicates 8 --allow-failures --property-harness-check 4 \
        --output $S/smoke --jobs $J

Checkpoint: it ends without a traceback, prints "rule agreement 1 on every fitted row" with
`True` in every cell, and every cell's solver warnings are 0. Otherwise STOP.

## 4. Declared run

Declared budget: primary 1,600; calibration 6,400 or the step-3 count (at most 26,400, the 95th
percentile of the per-arm count over well-behaved pilots); coverage 4,000; necessity 1,200.
About 4,760 + 0.9 x (calibration count) CPU-s: about 10,500 CPU-s (2.9 CPU-h) at 6,400,
15,600 CPU-s (4.3 CPU-h) at 12,000 (the median pilot) and 28,500 CPU-s (7.9 CPU-h) at the cap,
inside the 8 CPU-h budget. The pilot's 1 CPU-h is outside that budget. On 4 idle cores that is
roughly 45 minutes at 6,400 and up to about 2 hours at the cap.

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

Commit SHAs of steps 3 and 5; `nproc --all`; the calibration count used and the plug-in family
line of step 3; wall time of steps 2 and
4; the scratch and checkpoint paths; from `properties.csv` every row whose `passed` is false;
from `performance-tests.csv` any failed test; the solver-warning total.
