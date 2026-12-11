# Runner brief: X131 bootstrap rerun (fit leg only)

Follow these steps exactly and make no design judgments. Do not change code, seeds, tests or
tolerances, and never rerun a fit to change its result. If any step stops with an error that
these steps do not cover, stop and report it to the X131 thread.

Plan: `rows/X131/plan-bootstrap-rerun.md` (rev 2). The X131 thread does the analysis, the install
and the PR. This runner only fits and merges.

## Machine and session

- Use a cloud machine with 16 or more cores (`nproc --all`) and memory to spare. Expect 2 to
  3 hours of wall time (about 12 CPU-hours).
- The session must stay active for the whole run. Poll in the foreground with sleep-and-check
  every few minutes, and never end your turn while the run is going. A cloud machine restarts
  when a session sits idle, and the restart kills background jobs. After any restart, rerun step
  3 with the same `DIR`: finished keys are kept and the run resumes.

## Steps

1. Clone with full history and check out the code:

   ```
   git clone https://github.com/esbraun/cleverly-tmle.git && cd cleverly-tmle
   git fetch origin claude/x131-bootstrap-rerun claude/x131-bootstrap-screen-ckpt
   git checkout 6e4c3ee061
   ```

   Set up the environment the way the repository's README says (`uv sync --extra dev` or the
   equivalent; an unlocked install adds `"scikit-learn<1.10"`, see guide/environment.md). Do not
   pin or upgrade anything else by hand. Record `python -c "import numpy, scipy,
   pandas, sklearn; print(numpy.__version__, scipy.__version__, pandas.__version__,
   sklearn.__version__)"`.

2. Set the environment and create the screen checkpoint worktree:

   ```
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=src:.
   git worktree add ../ckpt origin/claude/x131-bootstrap-screen-ckpt
   DIR=$HOME/x131-rerun   # outside the tree
   ```

3. Run the fit leg in the background, logging to a file, then poll it in the foreground:

   ```
   nohup python -m tests.studies.continuous_survival_underflow_rerun fit-bootstrap --write $DIR --jobs $(( $(nproc --all) - 2 )) > $DIR.log 2>&1 &
   ```

   The queue runs the drift witnesses first. If the log reports a drift-gate miss, stop and
   report it: that is a declared stop, not something to work around.

4. **Checkpoints.** Every 20 to 30 minutes, push `DIR` to the branch
   `claude/x131-bootstrap-rerun-ckpt`, as a separate orphan branch that holds only the run
   directory (use `git add -f` for any ignored files). Push again when step 3 finishes.

5. When step 3 exits, run:

   ```
   python -m tests.studies.continuous_survival_underflow_rerun merge-bootstrap $DIR --screen-fits ../ckpt
   ```

   If it names a memory refusal for some key, run
   `python -m tests.studies.continuous_survival_underflow_rerun fit-bootstrap --write $DIR --jobs 1 --alone <key>`
   for each key it names, then rerun the merge. If the merge reports any other control miss,
   do not retry. Push `DIR` and report the miss verbatim.

6. Push the final `DIR`, including the merge's output and the log, to
   `claude/x131-bootstrap-rerun-ckpt`. Report to the X131 thread with:
   - the commit you pushed;
   - the library versions;
   - the merge's summary (keys, witnesses, control results, any dispositions);
   - the total seconds.

Do not run `analyse`, `record` or `install`, and do not open a PR.
