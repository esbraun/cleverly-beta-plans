# X158-F2 runner brief: the continuous-dose MSM cells

Study: `canonical-stratified-incremental-msm`, declaration `rows/X158/fixes/F2/study.md` (Rev 7,
declared after 5 design reviews). Runner: Sonnet 5.5, medium effort, run only. Do not change
code, thresholds, seeds, tests or the declaration, and do not rerun anything to change a result.

## Commit

cleverly-tmle `66c91ff627aaa43ffff4c8048b421d3836761667` on branch `claude/x158-f2`. The parts
runner refuses a dirty tree, a `HEAD` that differs from its pushed upstream, a `cleverly` imported
from elsewhere, or thread variables not set to 1. Never commit into this checkout during the run:
the resume key includes the git state, and the later local assembly must run at the same commit.

Setup: clone cleverly-tmle, `git checkout -B claude/x158-f2 origin/claude/x158-f2`, confirm
`git rev-parse HEAD` is the commit above (if the branch has moved, stop and ask the row thread),
create the venv per the repo README (`pip install -e ".[dev]" "scikit-learn<1.10"`).

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
M=tests.canonical.npcausal_stratified_incremental.parts
J=$(nproc --all)
```

## Cells (four parts, in this order)

| part | command | fits | core-hours (approx.) |
| --- | --- | --- | --- |
| part 1, `double_robustness/continuous_*` (n = 2,000) | `python -m $M --part continuous --output $HOME/f2/p1 --jobs $J` | 2 x 2,000 | 2 |
| wrong outcome, `double_robustness/dose_wrong_*` (n = 2,000, R = 1,200) | `python -m $M --part wrong_outcome --output $HOME/f2/p4 --jobs $J` | 2 x 1,200 | 1.5 |
| calibration n = 2,000 (`dose_*_n2000`, R = 2,000) | `python -m $M --part calibration_n2000 --output $HOME/f2/p2 --jobs $J` | 2 x 2,000 | 2.5 |
| calibration n = 8,000 (`dose_*_n8000`, R = 3,600) | `python -m $M --part calibration_n8000 --output $HOME/f2/p3 --jobs $J` | 2 x 3,600 | 27 |

Peak memory is about 1.6 GB per worker at n = 8,000: lower `--jobs` if the machine has less than
1.8 GB per core. Each part writes `part.json` (completeness and runtime) and `run.log` beside its
`checkpoints/`.

## Checkpoints, pushes and resume

- Push checkpoints from a **second worktree** of cleverly-tmle on branch `claude/x158-f2-ckpt`
  (create it from the commit above): copy `$HOME/f2/p<k>` into `f2-parts/p<k>` there, commit and
  `git push origin claude/x158-f2-ckpt`. Do this at least hourly and after each part finishes.
  Never push to `claude/x158-f2`.
- The cloud machine restarts when the session sits idle and kills background jobs. Keep the
  session active for the whole run with foreground check-and-wait polling every few minutes
  (never end the turn mid-run).
- After any restart: restore `$HOME/f2/p<k>` from `claude/x158-f2-ckpt` and rerun the same
  command; it prints "reusing N checkpointed replicates" and continues. Never pass `--fresh`.
- A part that exits non-zero or logs a failure: push what exists and report the `run.log` tail to
  the row thread; do not relaunch with other options.

## Report

When all four `part.json` files say complete, push them and report to the row thread "Audit
dose-response curves (X158)" with each part's runtime and the ckpt branch commit. The row thread
then routes the local assembly (`python -m $M --into-scratch ...` and the declared `regenerate`
run with its R phase) to the local queue at the same commit, and reads the result.
