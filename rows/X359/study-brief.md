# X359 study brief: the third declared run of `projection-methods`

**Reason for the rerun**: the change replaces the estimator behind every DR-TMLE cell of the study (row X359, cleverly-tmle PR 1372). **Name**: `x359-projection-methods-run3`. **Follow this brief exactly.** Change no code, seed, size, threshold or test. Never run it again to change a result: a red cell is a result, and it is reported.

| | |
| --- | --- |
| repository | cleverly-tmle, commit `8b4df75fc547dd4ca97277f45ddb4dbea131de8d` on `claude/project-thread-xzw3bv` |
| your branch | the one your session may push, set to that commit exactly and pushed before the run, because the driver refuses a `HEAD` that is not its upstream |
| machine | a cloud container with 4 cores, 2 GB of memory a process, 5 GB of free disk |
| cost | about 0.7 CPU hours, 15 to 25 minutes on 4 cores, then 0.2 CPU hours for step 4 |
| comparator | none, so no Docker |

## Steps

1. **Checkout.** Make it full (`git sparse-checkout disable`), check out the commit, and push it to your branch with an upstream. If your branch holds other commits, use `git checkout -B <your branch> 8b4df75f`. Then fetch the commit of the study's first run, whose files the driver compares: `git fetch --depth 1 origin c566a4c27b2469f46699d5a54c58f54edec32429`. `git show c566a4c2:tests/canonical/projection_methods/manifest.json | head -2` must print.
2. **Environment.** `uv sync --locked --extra dev` into a venv outside the repository (`UV_PROJECT_ENVIRONMENT`), Python 3.13. Then
   ```bash
   export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
   export PYTHONPATH="$PWD/src:$PWD"
   python -m pytest -q tests/unit/test_projection_methods_design.py
   ```
   Expect 64 passed and nothing skipped. `git status --short` must be empty. If either fails, stop and report.
3. **The run.** `O` is a new empty folder outside the repository, and the log lies beside it:
   ```bash
   O=$HOME/x359-run3; mkdir "$O"
   python -m tests.canonical.projection_methods.regenerate --jobs 4 --output "$O" > "$O.stdout.log" 2>&1; echo "exit $?" >> "$O.stdout.log"
   ```
   Run it in the background and keep your turn open until it ends. The driver writes checkpoints and copies the artifacts into `tests/canonical/projection_methods/` itself. If the session dies, start it again with a new empty folder: it reads its checkpoints. Before that, move untracked files the first try left under `tests/canonical/projection_methods/` out of the tree, so that `git status --short` is empty. Do not pass `--fresh`.
   Commit what it wrote under `tests/canonical/projection_methods/` and nothing else, as `Record the third projection-methods run`, and push.
4. **Withheld intervals.** `python -m tests.studies.projection_methods_rerun --issued --jobs 4` writes `tests/studies/projection_methods_issued.csv`. Commit it alone and push.
5. **Report** to the thread that owns row X359, in one message: your branch and its two commits, the exit code, the last 30 lines of `$O.stdout.log`, every row of `properties.csv` whose `passed` is false with its numbers, the primary verdict, failed fits, and the wall time. Keep `$O` and the checkpoints until the pull request merges.

Scratch: `$O`, `$O.stdout.log` and the driver's checkpoint folder, which it prints. Delete them once the owner says that the pull request has merged.

Open no pull request. The owner reads and registers the result.

## How it is read (declared before the run)

A red calibration arm means that the interval is not shipped as supported, and the row stops. A red control withholds the claim of the cell it guards. Everything else is in the docstring of `regenerate.py`. All gates together pass with probability 0.955 if the method is right ([design review](design-review.md)).
