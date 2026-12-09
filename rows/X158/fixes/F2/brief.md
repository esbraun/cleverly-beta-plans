# X158-F2 runner brief: the continuous-dose MSM cells

PRIORITY: fix study.

Study: `canonical-stratified-incremental-msm`, declaration `rows/X158/fixes/F2/study.md` (Rev 8,
declared after 6 design reviews). Runner: Sonnet 5.5, medium effort, run only. Do not change
code, thresholds, seeds, tests or the declaration, and do not rerun anything to change a result.

## Commit

cleverly-tmle `fac4e6da61199711ea8bdd7d9455a05b0968e56a` on branch `claude/x158-f2`. The parts
runner refuses a dirty tree, a `HEAD` that differs from its pushed upstream, a `cleverly` imported
from elsewhere, or thread variables not set to 1. Never commit into this checkout during the run:
the resume key includes the git state, and the later local assembly must run at the same commit.

Setup: clone cleverly-tmle, `git checkout -B claude/x158-f2 origin/claude/x158-f2`, confirm
`git rev-parse HEAD` is the commit above (if the branch has moved, stop and ask the row thread),
create the venv per the repo README (`pip install -e ".[dev]"`).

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

Peak memory is about 2.7 GB per worker at n = 8,000: set `--jobs` to
`min(nproc, floor(free GB / 2.7))`. Each part writes `part.json` (completeness and runtime) and `run.log` beside its
`checkpoints/`.

## Launch, checks, checkpoints and resume

Run the parts one at a time, in the order above. For part k with command `CMD` (output
`$HOME/f2/p<k>`; stdout goes beside it, never into it):

```bash
nohup $CMD > $HOME/f2/p<k>.stdout.log 2>&1 &
echo $! > $HOME/f2/p<k>.pid
```

Checkpoint worktree: `git worktree add $HOME/ckpt -B claude/x158-f2-ckpt <commit above>`, then
push it once with `git push --force-with-lease origin claude/x158-f2-ckpt` (the branch's earlier
contents, written at `66c91ff627`, are void). Never push to `claude/x158-f2`. Save this as
`$HOME/ckpt.sh`:

```bash
#!/bin/bash
set -e
for d in $HOME/f2/p*/; do k=$(basename $d); mkdir -p $HOME/ckpt/f2-parts/$k; cp -r $d. $HOME/ckpt/f2-parts/$k/; done
cd $HOME/ckpt && git add -f f2-parts && (git diff --cached --quiet || git commit -qm "X158-F2 checkpoints") && git push -q origin claude/x158-f2-ckpt
```

Each check is one call, with the Bash tool's timeout at `3300000`:

```bash
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $HOME/f2/p<k>.pid) \
  --log $HOME/f2/p<k>/run.log --done-file $HOME/f2/p<k>/part.json \
  --progress-cmd "ls $HOME/f2/p<k>/checkpoints | wc -l" \
  --checkpoint-cmd "bash $HOME/ckpt.sh" --checkpoint-every 60 --max-minutes 50
```

- `running`: call it again. `finished`: run `bash $HOME/ckpt.sh` and launch the next part.
  `ckpt-failed`: run `bash $HOME/ckpt.sh` by hand and fix the push (a `commit_refs` failure: push
  the files with the GitHub API).
- The cloud machine restarts when the session sits idle and kills background jobs. Keep the
  session active for the whole run: call `wait_run.py` again each time it returns, never end the
  turn mid-run. If the long timeout is refused, use `--max-minutes 9` with timeout `600000` and
  say so in the report.
- `stopped`, or after any restart: restore `$HOME/f2/p<k>` from `claude/x158-f2-ckpt` and rerun the
  same command; it prints "reusing N checkpointed replicates" and continues. Never pass `--fresh`.
- A part that exits non-zero or logs a failure twice: push what exists and report the `run.log`
  tail to the row thread; do not relaunch with other options.

## Report

When all four `part.json` files say complete, push them and send one report (no progress
reports before then) to the row thread "Audit
dose-response curves (X158)" with each part's runtime and the ckpt branch commit. The row thread
then routes the local assembly (`python -m $M --into-scratch ...` and the declared `regenerate`
run with its R phase) to the local queue at the same commit, and reads the result.
