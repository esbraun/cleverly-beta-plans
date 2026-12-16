# X158-F2 local assembly brief: declared run with the cloud parts and the npcausal R phase

PRIORITY: fix study. Owner: the local Study queue on eudaimonia. Report to the row thread
"Land audit findings already on branches".

**Placement (guide "Where a study runs"): local.** The R `npcausal` reference runs only in local
Docker. The 36 core-hours of X158-F2 cells already ran in the cloud (four complete parts, no
failures). This run reuses those fits and fits only the rest: the primary run and the L1 property
cells. The last declared run of this study took 57 minutes at `--jobs 8` (2026-11-22,
`run.log`), so expect about an hour.

Scratch: `C:\Users\erics\x158f2` (worktrees, parts copy, output), the docker image built for the
run if it was not there before. Delete it all at the end.

Study: `canonical-stratified-incremental-msm`, declaration `external-review/library-audit-2026-12-06/evidence/X158/fixes/F2/study.md` (Rev 9).
Run only. Do not change code, thresholds, seeds, tests or the declaration, and do not rerun
anything to change a result.

## Commit and environment

- Code: cleverly-tmle `bdd6024ebc9b917bb77bd923e47668befbe294fb`, branch `claude/x158-f2`. Make a
  new worktree at `C:\Users\erics\x158f2\code`, `git checkout -B claude/x158-f2
  origin/claude/x158-f2`, and confirm `git rev-parse HEAD` is that commit (if the branch moved,
  stop and ask the row thread). The declared run refuses a dirty tree or a `HEAD` that differs
  from its pushed upstream.
- Parts: cleverly-tmle branch `claude/x158-f2-ckpt` at `33a56482`. Check it out in a second
  worktree at `C:\Users\erics\x158f2\ckpt`. It holds `f2-parts/p1` .. `f2-parts/p4`, each with
  `part.json`, `checkpoints/` and `run.log`.
- The venv must have **exactly** the versions the cloud parts recorded, because `--into-scratch`
  refuses parts whose run key differs from its own and the key includes them: Python 3.13.18,
  numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.9.1. In the code worktree:

  ```powershell
  uv venv --python 3.13.18 .venv
  uv pip install --python .venv -e ".[dev]" numpy==2.5.5 scipy==1.18.1 pandas==3.1.2 scikit-learn==1.9.1
  .venv\Scripts\python -c "import platform,numpy,scipy,pandas,sklearn; print(platform.python_version(), numpy.__version__, scipy.__version__, pandas.__version__, sklearn.__version__)"
  ```

  The printed line must read `3.13.18 2.5.5 1.18.1 3.1.2 1.9.1`. If uv cannot provide 3.13.18 or
  a pin will not install, stop and report to the row thread.
- Thread variables, in the same shell for every step:
  `$env:OMP_NUM_THREADS=1; $env:OPENBLAS_NUM_THREADS=1; $env:MKL_NUM_THREADS=1; $env:VECLIB_MAXIMUM_THREADS=1; $env:NUMEXPR_NUM_THREADS=1`.
- Docker running (the R phase uses image `cleverly-npcausal:0.1.0-56a5ac1`; the driver builds it
  if missing).

## Commands

From the code worktree, with its venv:

```powershell
.venv\Scripts\python -m tests.canonical.npcausal_stratified_incremental.parts --into-scratch C:\Users\erics\x158f2\ckpt\f2-parts\p1 C:\Users\erics\x158f2\ckpt\f2-parts\p2 C:\Users\erics\x158f2\ckpt\f2-parts\p3 C:\Users\erics\x158f2\ckpt\f2-parts\p4
.venv\Scripts\python -m tests.canonical.npcausal_stratified_incremental.regenerate --output C:\Users\erics\x158f2\out --jobs 8
```

The first command must succeed with no refusal. The second must print `properties: reusing N
checkpointed replicates` with N = 19,200 (4,000 + 3,200 + 4,000 + 8,000); if it prints a smaller
N, stop and report it with the log, without letting it fit the X158-F2 cells again. `--output`
must be an empty folder outside the repository. Pass nothing else.

Long run: keep the session active (foreground check every few minutes), and if the session or
machine restarts, run the same `regenerate` line again; it resumes from its checkpoints.

## Results

On success the declared run copies its outputs into
`tests/canonical/npcausal_stratified_incremental/` of the code worktree. Commit every changed or
new file there (`git add -f` for any ignored file) on a new branch `claude/x158-f2-results` made
from `bdd6024e`, with message "X158-F2: declared run with cloud parts (33a56482) and npcausal",
and push it. Do not open a PR.

On a failure (non-zero exit, a refusal, a failed R phase), push nothing, and report the
`run.log` tail and the command's last 40 lines to the row thread. Do not relaunch with other
options.

## Report and cleanup

One report to the row thread: the results branch commit, wall time, the reuse line, and the
versions line. Then delete `C:\Users\erics\x158f2` (remove both worktrees with
`git worktree remove --force` first) and run the usual docker cleanup.

## Rerun after the Windows cleanup failure (2026-12-10)

The first run failed at its last step (`write_spooled_rows`, `PermissionError` WinError 32 on
`.columns-*/14.arrow`): a column file stayed memory-mapped when its scratch directory closed. The
fix is on `claude/x158-f2-mapfix` (8cb5bae0), but it is **not** on `claude/x158-f2`, because the
run key holds `HEAD` and a new commit would refuse the cloud parts. The rerun stays at `bdd6024e`
and applies the fix in memory through `external-review/library-audit-2026-12-06/evidence/X158/fixes/F2/windows_map_release.py` (this plans
branch), which lives outside the code tree so the tree stays clean. It writes the same bytes.

1. Keep the existing worktrees, venv and run scratch (`b3ec8ad93c94`). In the code worktree,
   confirm `git rev-parse HEAD` is `bdd6024e…` and `git status --porcelain` prints nothing. If the
   failed run left files in `tests/canonical/npcausal_stratified_incremental/`, restore them with
   `git checkout -- tests/canonical/npcausal_stratified_incremental` and
   `git clean -fd tests/canonical/npcausal_stratified_incremental`, then check again.
2. Fetch this plans branch at the commit named in the rerun request and note the wrapper's path,
   `<plans>\rows\X158\fixes\F2\windows_map_release.py`.
3. Same shell, same thread variables, Docker running. From the code worktree, with an **empty**
   new output folder:

   ```powershell
   .venv\Scripts\python <plans>\rows\X158\fixes\F2\windows_map_release.py --output C:\Users\erics\x158f2\out2 --jobs 8
   ```

   Do not rerun `--into-scratch`; the checkpoints are already in the run scratch. The run must
   print the reuse line with N = 19,200 and should reuse the R phase's cached outputs too.
4. Results, failure handling, report and cleanup as above. In the report, say the rerun used the
   wrapper.
