# Runner brief: X94 S-a `torch-mlp-learners`

This is a run-only task. Do not change code in cleverly-tmle, and do not change the declaration,
its readings, or the plan. Design review 3 (`rows/X94/design-review-sa-3.md`) cleared the study
for queueing after its fixes, which landed at the commit below.

## What to run

- Code: cleverly-tmle branch `claude/project-thread-uaoq5d` at `0e49aed29`. Run it on a branch of
  your own that points at exactly that commit and is pushed, because the run guard needs HEAD
  equal to a pushed upstream and a clean tree:

  ```bash
  git fetch origin claude/project-thread-uaoq5d
  git checkout -B <your-session-branch> 0e49aed29
  git push -u origin <your-session-branch>
  git status -s          # must print nothing
  ```

- Environment: `uv sync --extra dev --extra torch` (the study needs the `torch` extra).
- Set the thread variables to 1 for every command:

  ```bash
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
         VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
  ```

- Smoke first (about 20 s). Exit 1 from the primary gate is expected at 2 replicates:

  ```bash
  .venv/bin/python -m tests.canonical.torch_mlp_learners.regenerate --replicates 2 \
      --output /tmp/sa-smoke --jobs 1 --allow-failures
  ```

  It must print "wrote 6 artefacts and a manifest". Delete `/tmp/sa-smoke` afterwards.

- Declared run (one command, every phase):

  ```bash
  nohup .venv/bin/python -m tests.canonical.torch_mlp_learners.regenerate \
      --output /tmp/sa-run --jobs $(nproc --all) > /tmp/sa-run.log 2>&1 &
  ```

## Budget

About 21.1 CPU-h: 17.8 for the property phase and 3.3 for the primary. On 4 cores that is about
5.3 h of fitting and 6.5 h to a pushed result. Stop and report if it passes 8 h of wall time or
25 CPU-h.

## Keeping the session alive

Cloud runner machines restart when a session sits idle, and a restart kills background jobs.
Keep your session active for the whole run with foreground sleep-and-check polling every few
minutes, and never end your turn mid-run. Each check prints one short status line: whether the
process is alive, replicates done out of total, and the last log line. Do not print a log tail.

## Checkpoints and relaunch

- Checkpoints are under `~/.cache/cleverly/runs/torch-mlp-learners/<key>`. A relaunch with the
  same command resumes from them bitwise.
- Relaunch trap: a regenerate run writes primary artifacts into `tests/canonical/torch_mlp_learners/`
  before its property phase ends, and the run key hashes the tree. Before relaunching, move those
  untracked files out of the tree, check that `git status -s` is empty, and confirm the log says
  it reuses the cached phase.

## When it finishes

1. Copy the outputs into `tests/canonical/torch_mlp_learners/`: the six artifacts, the property
   files, `manifest.json` and `run.log`. Do not edit them.
2. Commit them on your session branch with the message "X94 S-a torch-mlp-learners: declared run"
   and push. If `git push` fails server-side ("commit_refs"), push the files with the GitHub
   `push_files` tool.
3. Report back to the thread "Deliver X94 PyTorch learners":
   - the branch and commit;
   - wall time, CPU time and any restarts;
   - the run's exit status;
   - the final summary lines the driver prints.

   Do not read the gates or the red-cell readings yourself; the owner thread reads them.
