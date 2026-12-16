# X158-F6 local assembly brief: stratified incremental MSM study, cloud parts plus the npcausal R phase

PRIORITY: fix study. It gates release 0.2.11 (audit fix X158-F6).

- Owner: the local Study queue on eudaimonia.
- Report to: the row thread "Implement X158-F6 dose-curve fix".

**Placement: local.** The R `npcausal` reference runs only in local Docker. The cloud parts are
done: four complete parts, about 36 core-hours. This run reuses those fits and fits only the
rest, which is the primary run and the L1 property cells. The X158-F2 assembly of the same study
took about an hour at `--jobs 8`, so expect about an hour. It can go ahead of long queue items.

Scratch (delete at the end): `C:\Users\erics\x158f6msm` (worktrees, output), plus the run scratch
that `regenerate` names.

- Study: `canonical-stratified-incremental-msm`, X158-F2 declaration, regenerated unchanged in
  design at the X158-F6 commit.
- Run only. Do not change code, thresholds, seeds, tests or the declaration. Do not rerun anything
  to change a result.

## Commit and environment

**Code.** cleverly-tmle `dd485959139d3e001104aa11ccadea9274032db8`, branch `claude/x158-f6-run`.

1. Make a worktree at `C:\Users\erics\x158f6msm\code` and run
   `git checkout -B claude/x158-f6-run origin/claude/x158-f6-run`.
2. Confirm `git rev-parse HEAD` is the commit above. If it is not, stop and ask the row thread.
   It is not the dose-response pin `claude/x158-f6-regen`.

This commit already has the Windows map-release fix. The X158-F2 wrapper is not needed.

**Parts.** cleverly-tmle branch `claude/x158-f6-msm-ckpt` at `ce79b041`. Check it out in a second
worktree at `C:\Users\erics\x158f6msm\ckpt`. It holds `f6msm-parts/p1` to `p4`, each with
`part.json`, `checkpoints/` and `run.log`:

| folder | part |
| --- | --- |
| p1 | continuous |
| p2 | calibration_n2000 |
| p3 | calibration_n8000 |
| p4 | wrong_outcome |

**Venv.** It needs exactly the versions the cloud parts recorded. `--into-scratch` refuses parts
whose run key differs from its own, and the key includes these versions:

| package | version |
| --- | --- |
| Python | 3.13.18 |
| numpy | 2.5.5 |
| scipy | 1.18.1 |
| pandas | 3.1.2 |
| scikit-learn | 1.10.0 |

In the code worktree:

```powershell
uv venv --python 3.13.18 .venv
uv pip install --python .venv -e ".[dev]" numpy==2.5.5 scipy==1.18.1 pandas==3.1.2 scikit-learn==1.10.0
.venv\Scripts\python -c "import platform,numpy,scipy,pandas,sklearn; print(platform.python_version(), numpy.__version__, scipy.__version__, pandas.__version__, sklearn.__version__)"
```

The printed line must read `3.13.18 2.5.5 1.18.1 3.1.2 1.10.0`. If uv cannot provide 3.13.18, or
a pin will not install, stop and report to the row thread.

**Thread variables.** Set them in the same shell for every step:

```powershell
$env:OMP_NUM_THREADS=1; $env:OPENBLAS_NUM_THREADS=1; $env:MKL_NUM_THREADS=1; $env:VECLIB_MAXIMUM_THREADS=1; $env:NUMEXPR_NUM_THREADS=1
```

**Docker.** Docker must be running. The R phase uses image `cleverly-npcausal:0.1.0-56a5ac1`, and
the driver builds it if it is missing.

## Commands

From the code worktree, with its venv:

```powershell
.venv\Scripts\python -m tests.canonical.npcausal_stratified_incremental.parts --into-scratch C:\Users\erics\x158f6msm\ckpt\f6msm-parts\p1 C:\Users\erics\x158f6msm\ckpt\f6msm-parts\p2 C:\Users\erics\x158f6msm\ckpt\f6msm-parts\p3 C:\Users\erics\x158f6msm\ckpt\f6msm-parts\p4
.venv\Scripts\python -m tests.canonical.npcausal_stratified_incremental.regenerate --output C:\Users\erics\x158f6msm\out --jobs 8
```

- The first command must succeed with no refusal.
- The second must print `properties: reusing N checkpointed replicates` with N = 19,200
  (4,000 + 4,000 + 8,000 + 3,200). If it prints a smaller N, stop and report it with the log.
  Do not let it refit the cloud cells.
- `--output` must be an empty folder outside the repository. Pass nothing else.

This is a long run. Keep the session active with a foreground check every few minutes. If the
session or machine restarts, run the same `regenerate` line again into a new empty output folder.
It resumes from its checkpoints.

## Results

On success, the declared run copies its outputs into
`tests/canonical/npcausal_stratified_incremental/` of the code worktree.

1. Make a new branch `claude/x158-f6-msm-results` from `dd485959`.
2. Commit every changed or new file in that folder. Use `git add -f` for any ignored file. The
   message is "X158-F6: stratified MSM declared run with cloud parts (ce79b041) and npcausal".
3. Push it. Do not open a PR.

On a failure (a non-zero exit, a refusal, or a failed R phase), push nothing. Report the `run.log`
tail and the command's last 40 lines to the row thread. Do not relaunch with other options.

## Report and cleanup

Send one report to the row thread with:

- the results branch commit;
- the wall time;
- the reuse line;
- the versions line;
- the exit code.

Then remove both worktrees with `git worktree remove --force` and delete
`C:\Users\erics\x158f6msm`. Delete the run scratch named in the log, and run the usual Docker
cleanup.
