# X138 build brief: fill the cost model in cleverly-tmle

Read first: `calibration-result.md`, then `src/cleverly/learners/_cost.py` on cleverly-tmle main. Not statistical: it
prices computing time and changes no estimate, interval, label or refusal.

## Change

1. `COSTS`: the entries of `probes/p03c-fit.txt` for boosting (both tasks) and lasso classification, digits unchanged.
   Keep only threaded prices that passed: boosting at 2 threads. Leave out boosting at 4 threads and every
   threaded factor of the lasso. Check how the code then reads a fit at 4 threads, and that it says so.
2. `UNPRICED`: one clause each for forest classification, forest regression and lasso regression, in plain words: the
   model missed a test design by more than 1.5x. No row numbers or internal names in text a user sees.
3. The module docstring: replace every "[p03c fills: ...]". Name the pairs that passed, lasso classification's range,
   the CPU model (AMD EPYC 9B14, one thread per core, one machine) and that no second session was measured, so the
   between-session factor is unknown.
4. Tests: the literals against `p03c-frozen.json`'s predictions on a few designs (numbers in the test, no plans
   file), a refusal for each unpriced pair, a fit at 4 threads, and a lasso below its range.
5. Docs: run the docs check, and update the learner-choice notebook and the longitudinal guide where they speak of cost.

## Check and report

- Between the run's library commit 45645f68 and main, `_fitting.py`, `_threads.py` and `crossfit.py` changed. Read whether
  the timed path of one default fit (`fit_learner`, default library) still does the same work. If not, stop and report.
- Print the cost statement for X163-F10's case (longitudinal, 100,000 rows, 100 columns) and for a 20,000-row ATE. Say
  whether a reader can see that the forest is missing from the figure, and whether the text names a cheaper option.
  If the figure reads as a total, fix the wording: it must read as a lower bound.
- The whole-fit witnesses (`brief-witnesses.md`) run on Google after the build, with the pin set to the build's commit.
- The pull request names X138 and does not close X163-F10.
