# X158-F6 runner brief: regenerate the continuous-dose MSM cells (F2 study) on part A

PRIORITY: fix study.

**Placement (guide "Where a study runs"): one cloud runner.** Work: about 36 core-hours (table
below). Cloud estimate: at 4 workers on a 4-core, 15 GB runner (measured 15 to 16 s per n = 8,000
logit fit with four workers), about 10 hours of fitting plus about an hour of setup and pushes, so
about 11 hours to a pushed result. Local estimate: the local Study queue holds the Fix-21 and X141
items ahead of it, and the n = 8,000 part needs about 3.4 GB per worker, so about the same fitting
time after a wait of a day or more. Cloud wins. The R phase runs locally, as always, in the later
assembly. Runner's own share is under 24 hours, so no sharding.

Scratch: `$HOME/f6msm` (part outputs, logs, pid and done files), `$HOME/ckpt` (checkpoint worktree),
`$HOME/ckpt.sh`, `~/.cache/cleverly/runs`.

Study: `canonical-stratified-incremental-msm`, declaration `external-review/library-audit-2026-12-06/evidence/X158/fixes/F2/study.md` (Rev 9,
declared after 7 design reviews), regenerated unchanged in design at the X158-F6 commit: part A
moves the continuous MSM's influence curve to the initial-`Q` residual (`../plan.md` Rev 5, "Part A
scope, tests and regeneration"). Same cells, seeds and replicate counts as F2. Runner: Sonnet 5.5, medium effort, run only. Do not change
code, thresholds, seeds, tests or the declaration, and do not rerun anything to change a result.

## Commit

cleverly-tmle `dd485959139d3e001104aa11ccadea9274032db8` on the pinned run branch `claude/x158-f6-run`
(it stays at this commit; the row's working branch moves on with docs). The parts
runner refuses a dirty tree, a `HEAD` that differs from its pushed upstream, a `cleverly` imported
from elsewhere, or thread variables not set to 1. Never commit into this checkout during the run:
the resume key includes the git state, and the later local assembly must run at the same commit.

Setup: clone cleverly-tmle, `git fetch origin claude/x158-f6-run && git checkout -B claude/x158-f6-run origin/claude/x158-f6-run`, confirm
`git rev-parse HEAD` is the commit above (if not, stop and ask the row thread),
create the venv per the repo README (`pip install -e ".[dev]"`; this commit carries the scikit-learn 1.10 port, so no cap). Then record the versions the
resume key reads, and put them in the report:

```bash
python -c "import platform,numpy,scipy,pandas,sklearn; print(platform.python_version(), numpy.__version__, scipy.__version__, pandas.__version__, sklearn.__version__)"
```

The local assembly's `--into-scratch` refuses parts whose `run_key` differs from its own, Python
and library versions included, so the row thread builds the local assembly environment with
exactly these versions.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
M=tests.canonical.npcausal_stratified_incremental.parts
J=$(python -c "import os; from cleverly.utils.memory import available_memory; print(min(os.cpu_count(), int(available_memory() / 1e9 // 3.4)))"); echo "J=$J"
```

`J` is `min(nproc, floor(available GB / 3.4))`, read through the library's own
`available_memory()` (the value the guard reads, capped by the container's memory limit).
**If `J` is below 3, stop and report to the row thread before launching anything**: with so
little memory the guard can refuse a fit even with one worker. Every fit's memory guard reads
the memory free when the fit starts and asks for up to about 3.6 GB at n = 8,000 (its estimate,
2.84 to 3.27 GiB by draw),
while a running worker peaks at about 2.4 GB. At 3.4 GB per worker a new fit always finds its
estimate free; at 2.7 GB it can fail with `MethodConfigurationError`. Compute `J` once, before
part 1, with nothing else running.

## Cells (four parts, in this order)

| part | command | fits | core-hours (approx.) |
| --- | --- | --- | --- |
| part 1, `double_robustness/continuous_*` (n = 2,000) | `python -m $M --part continuous --output $HOME/f6msm/p1 --jobs $J` | 2 x 2,000 | 2 |
| wrong outcome, `double_robustness/dose_wrong_*` (n = 2,000, R = 1,600) | `python -m $M --part wrong_outcome --output $HOME/f6msm/p4 --jobs $J` | 2 x 1,600 | 2 |
| calibration n = 2,000 (`dose_*_n2000`, R = 2,000) | `python -m $M --part calibration_n2000 --output $HOME/f6msm/p2 --jobs $J` | 2 x 2,000 | 2.5 |
| calibration n = 8,000 (`dose_*_n8000`, R = 4,000) | `python -m $M --part calibration_n8000 --output $HOME/f6msm/p3 --jobs $J` | 2 x 4,000 | 30 |

Each part writes `part.json` (completeness and runtime) and `run.log` beside its
`checkpoints/`.

## Launch, checks, checkpoints and resume

Run the parts one at a time, in the order above. For part k with command `CMD` (output
`$HOME/f6msm/p<k>`). The output folder may hold only `part.json`, `checkpoints/` and `run.log`
(the part refuses to resume otherwise), so every other file (stdout, the checker's logs, the pid
and the done marker) goes beside it in `$HOME/f6msm`, never into it. `part.json` exists from the
part's first second with `complete: false`, so it is not a done marker: the marker is written only
when the part exits 0 and its `part.json` says complete.

```bash
mkdir -p $HOME/f6msm
nohup sh -c "$CMD && python -c \"import json,sys; sys.exit(0 if json.load(open('$HOME/f6msm/p<k>/part.json'))['complete'] else 1)\" && touch $HOME/f6msm/p<k>.done" > $HOME/f6msm/p<k>.stdout.log 2>&1 &
echo $! > $HOME/f6msm/p<k>.pid
```

Checkpoint worktree: `git worktree add $HOME/ckpt -B claude/x158-f6-msm-ckpt <commit above>`, then
push it once with `git push -u origin claude/x158-f6-msm-ckpt`. Never push to
`claude/project-thread-gkxxdp`. Save this as
`$HOME/ckpt.sh`:

```bash
#!/bin/bash
set -e
for d in $HOME/f6msm/p*/; do k=$(basename $d); mkdir -p $HOME/ckpt/f6msm-parts/$k; cp -r $d. $HOME/ckpt/f6msm-parts/$k/; find $HOME/ckpt/f6msm-parts/$k -name '.*.tmp' -delete; done
cd $HOME/ckpt && git add -f f6msm-parts && (git diff --cached --quiet || git commit -qm "X158-F6 MSM checkpoints") && git push -q origin claude/x158-f6-msm-ckpt
```

Each check is one call, with the Bash tool's timeout at `3300000`:

```bash
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $HOME/f6msm/p<k>.pid) \
  --log $HOME/f6msm/p<k>.stdout.log --done-file $HOME/f6msm/p<k>.done \
  --progress-cmd "find $HOME/f6msm/p<k>/checkpoints -type f | wc -l" \
  --checkpoint-cmd "bash $HOME/ckpt.sh" --checkpoint-every 60 --max-minutes 50
```

- `running`: call it again. `finished`: run `bash $HOME/ckpt.sh` and launch the next part.
  `ckpt-failed`: run `bash $HOME/ckpt.sh` by hand and fix the push (a `commit_refs` failure: push
  the files with the GitHub API).
- The cloud machine restarts when the session sits idle and kills background jobs. Keep the
  session active for the whole run: call `wait_run.py` again each time it returns, never end the
  turn mid-run. If the long timeout is refused, use `--max-minutes 9` with timeout `600000` and
  say so in the report.
- `stopped`, or after any restart: restore `$HOME/f6msm/p<k>` from `claude/x158-f6-msm-ckpt`
  (`$HOME/ckpt/f6msm-parts/p<k>/` holds exactly `part.json`, `checkpoints/` and `run.log`), delete
  any `$HOME/f6msm/p<k>.done`, and relaunch with the same `nohup sh -c ...` line; it prints "reusing N checkpointed replicates" and continues. Never pass `--fresh`.
- A part that exits non-zero or logs a failure twice: push what exists and report the `run.log`
  tail to the row thread; do not relaunch with other options.

## Report

When all four `part.json` files say complete, push them and send one report (no progress
reports before then) to the row thread "Implement X158-F6 dose-curve fix" with each
part's runtime, the ckpt branch commit, `J`, and the five versions recorded at setup (they must
equal the `run_key.versions` in each `part.json`; say so if they differ).

Cleanup, after the final push and the row thread's receipt: delete every `Scratch:` folder above
(`rm -rf $HOME/f6msm $HOME/ckpt.sh ~/.cache/cleverly/runs`, `git worktree remove --force $HOME/ckpt`). The row thread
then routes the local assembly (`python -m $M --into-scratch ...` and the declared `regenerate`
run with its R phase) to the local queue at the same commit, in an environment with the recorded versions, and
reads the result.
