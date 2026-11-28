# Brief: rerun the continuous-survival-bootstrap pilot under the jump bound (400 + 50 draws)

Kind: **pilot run** (not a declared run), about 45 CPU-h; allow up to 60 before stopping to report.
Cloud, run-only thread. Nothing else in this brief changes code.

## Why a fresh pilot rather than `--resume`

The committed pilot (`tests/studies/continuous_survival_bootstrap_pilot.csv.gz`, 120 in-sample and
12 cross-fitted draws) was fitted before the jump bound merged (cleverly-tmle #732, main
7b4d0f08). Fifteen of its in-sample draws had refits that the old engine refused (draws 3, 8, 20,
24, 32, 38, 45, 47, 50, 56, 57, 74, 91, 100, 102), and every one of them changes under the bound.
Extending with `--resume` would mix two engines in one file. A fresh run of all 400 + 50 draws costs
about 9 CPU-h more and gives one engine throughout.

## Where and how to run

1. Check out the pushed head of **`claude/x6-bootstrap-pilot`** in esbraun/cleverly-tmle (it is
   main 7b4d0f08). Keep the tree clean.
2. Import `cleverly` from this tree's `src`: `pip install -e .` from the tree, or set
   `PYTHONPATH=<tree>/src:<tree>`. Check with
   `python -c "import cleverly, sys; print(cleverly.__file__)"`.
3. Set every thread variable to 1 and use all cores (`nproc --all`):

   ```bash
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
   python -m tests.studies.continuous_survival_bootstrap_pilot --jobs $(nproc --all)
   ```

   No `--resume` on the first start: without it the driver replaces the file and draws both kinds
   from draw 0 (in-sample 400, then cross-fitted 50). It rewrites the file after every block of 20
   draws and prints `<kind>: k of N`.
4. **Resuming after a crash or restart:** rerun the same command **with `--resume`**. The file then
   holds only draws of the new engine, so resuming is safe. Never resume onto the old committed
   file: if the file still holds the pre-bound rows (for example after `git checkout` of it), start
   again without `--resume`.
5. Timing from the old pilot on one thread: about 320 s per in-sample draw (a fit plus 200 refits)
   and about 735 s per cross-fitted draw. So 400 x 320 s = 36 CPU-h plus 50 x 735 s = 10 CPU-h.

## Expected outcome

- 400 in-sample draws (`kind == "in_sample"`) and 50 cross-fitted draws, 18 rows each (one row
  with an error class for a fit that raised).
- Withheld bootstraps (a `DataError` row) should be rare: the bound removes the combined-jump
  refusals; survival-underflow refusals can remain. Draws 38 and 45 refitted under the bound lose no
  refit. More than 4 withheld in-sample fits is not a stop, but say so in the report.

## After the run

1. Commit only `tests/studies/continuous_survival_bootstrap_pilot.csv.gz` on
   `claude/x6-bootstrap-pilot` and push it (message: "Rerun the continuous-survival-bootstrap pilot
   under the jump bound"). Open no PR.
2. Report to the X6 thread: the commit, wall time, cores, withheld fits per kind, and the output of

   ```bash
   python - <<'EOF'
   from tests.canonical.continuous_survival_bootstrap import regenerate as r
   print(r.pilot_refusals())
   from tests.studies import continuous_survival_bootstrap_pilot as p
   print(p.at_target_count())
   EOF
   ```

   Do not edit the regeneration scripts, the declared counts, or the docs. The X6 thread reads the
   pilot and decides the declaration.
