# X108 PR 1 implementation review

Branch `claude/project-thread-o1mq1s`, diff `95b494c8..HEAD` (3 commits: cf1dc9fa, 12d2f15a,
9d351ce6). Read-only review against plan section 2. TWINS re-execution is excluded as instructed.

Checks run: `pytest tests/unit/test_execute_notebook.py` (30 passed),
`pytest tests/unit/test_documentation_runtime.py -k narrated` (22 passed),
`pytest tests/unit/test_documentation_prose.py` (25 passed, ledger not stale). Every changed
Markdown cell was diffed by cell id; each new interval sentence was compared with the stored
summary of the code cell above it; every non-image, non-version, non-figure-repr output change
was listed with `comparable_outputs` (old vs new) and the readings next to it were read.

## What holds

- Executor env: `NotebookClient.execute(env=...)` goes to `km.start_kernel(**kwargs)`; in
  jupyter_client 8.10 `provisioner_base.pre_launch` does `env = kwargs.pop("env", os.environ).copy()`,
  so the passed dict *replaces* the base environment. The code passes `{**os.environ, ...}`, so
  nothing (PATH, VIRTUAL_ENV, proxy variables) is lost. `MATPLOTLIBRC` may name a file; the only
  rc source that beats it is a `matplotlibrc` in the kernel cwd (repository root), and there is none.
  Stored figure reprs are back to dpi 100 (e.g. `700x450`), so the env took effect.
- Figure-repr skip: only a `text/plain` payload starting with a figure/axes prefix and only when
  an `image/*` sits in the same output; the witness has the no-image control. It can hide only
  an axes-count change in a figure, whose image is already skipped. Acceptable.
- Kernel cell file mask: replaces the path only; the line number after it and the warning text
  stay compared (witness changes `Kish 42` to `41`, fails as it should).
- All 16 interval sentences name the right note number and the right scale: MOVER difference of
  two proportions (collaborative-tmle [1], randomized-pilot [1], sequential-offers [2],
  sequential-pricing [2], weekly-outcomes [1]); single proportion on the log-odds scale
  (discharge [1], longitudinal-survival [2], separable-effects [1], treatment-rules [1]);
  skew-widened t for a continuous outcome (cross-fitting [1], interventions [2],
  model-based-over-time [1], point-treatment [1], schedules [1], survey-nonresponse [1]); t with
  `df` column plus skew widening (msm-projections [2]). The anchor
  `../user-guide/results-assessment.md#reading-a-summary` exists (line 3, heading
  "Reading a summary"), and that section explains both the MOVER and skew-widened forms.
- Moved numbers: the only result-carrying output moves are plots `exact-curve` (0.054-0.098 to
  0.053-0.100, not narrated anywhere), point-treatment `sensitivity` (0.1099 to 0.1098,
  0.1342 to 0.1341) and `odds-bounds` (0.1559/0.0755/0.0308/-0.0032 to
  0.1557/0.0749/0.0298/-0.0044). The readings now say 0.1098 and -0.0044, the callback comment
  follows, and no other page, test or callback quotes the old values. plots `gamma-reading`
  (0.088, "about 0.09 to 2.3") matches the stored row `3.00 0.214 1.956 0.088 2.337`.
- All 21 offline stamps record 0.2.8 and `cleverly_worktree_clean: true`. No `Wald`,
  `symmetric` or `cleverly[plot]` remains in an offline notebook's Markdown. No em dashes added.

## Findings

1. **should-fix: TW-S1 is not fixed.** `twins-causal-inference.ipynb` `att-fit-reading` still says
   "The Wald interval comes from the influence curve ...". The plan's step 3 names TW-S1 as the
   pattern this PR discharges, and its stored output is still 0.2.3 (worktree not clean). Fix:
   after the TWINS re-execution lands, read the new `att-fit` summary notes and rewrite the
   sentence (and add the one link) the same way as the other five pages; check `check_stored()`
   pins against the new output per plan step 5. The PR must not merge with TWINS half done.

2. **should-fix: two readings now exceed six sentences.** `randomized-pilot` `estimate-reading`
   (first paragraph, 7 sentences) and `weekly-outcomes` `ltmle-reading` (first paragraph, 7
   sentences) break the writing-for-readers paragraph limit (CLAUDE.md "at most six sentences").
   `tests.prose` does not count sentences, so nothing caught it. Fix: start a new paragraph with
   the "Note [1] under the table ..." sentence, or move it into the existing Details dropdown.

3. **should-fix: `--check` is still not stable on `longitudinal-survival` `estimate`.** The
   base output stored stderr (the `SparseInfluenceWarning`) before stdout; the new one stores
   stdout first, then stderr. The order follows ipykernel's iopub flush timing, and
   `comparable_outputs` keeps output order and merges only adjacent same-name streams, so a rerun
   can report this cell as moved (R1-2 was meant to make this notebook pass every run). Fix: in
   `comparable_outputs`, compare each cell's streams per name (all stdout, then all stderr), with
   a witness that swaps the two; or record the remaining flake in progress.md if PR 2's stderr
   policy is meant to cover it. Side effect worth knowing: on the published page the warning now
   prints under the summary table rather than above it (the reading does not depend on position).

4. **should-fix (small): the kernel-file mask is Linux-only.** `KERNEL_CELL_FILE =
   r"/tmp/ipykernel_\d+/\d+\.py"` misses macOS (`/var/folders/.../T/ipykernel_<pid>/<n>.py`) and
   any `TMPDIR`, yet the commit says `--check` is platform-independent and contributors run it
   locally. Fix: `r"[^\s\"':]*ipykernel_\d+/\d+\.py"` (any directory prefix), and add a macOS-style
   path to the witness.

5. **nit: "under the table" is ambiguous on four pages.** In `interventions`, `weekly-outcomes`,
   `sequential-offers` and `sequential-pricing` the same cell prints a pandas table after the
   summary, so "Note [n] under the table" can point at the wrong table. Say "under the summary".

6. **nit: singular "the interval" where the summary has two or more rows** (`model-based-over-time`
   two rows, `schedules-and-intensity` two rows, `interventions` two rows): "each interval", as the
   proportion pages already say. Also the wording varies between "need not be centred" and "can
   sit slightly off-centre"; pick one.

7. **nit: the new sentences restate the printed note.** writing-for-readers lists restated
   output as a tell. The added value is the plain gloss ("the scale of a logistic regression",
   "stays between 0 and 1") and the link; a shorter form keeps that: "Note [1] explains why the
   interval can sit off-centre: [Reading a summary](...)." Not required, the plan asked for the
   sentence.

8. **nit: the added sentences are not wrapped** to the ~100-column width of the surrounding
   Markdown (e.g. collaborative-tmle, discharge, separable-effects). Cosmetic in the source only.

9. **nit: the install line covers only 11 pages.** The other 11 offline pages (interventions,
   longitudinal-survival, model-based-over-time, population-impact, randomized-pilot,
   schedules-and-intensity, separable-effects, sequential-offers, sequential-pricing,
   treatment-rules, trial-with-external-data) also use pandas, which is not a core dependency,
   and give no install line. Out of MP-S1's scope as written; consider one line each in a later
   PR. `cleverly[pandas,plot]` would also be the exact extra; `[all]` adds polars, which is fine
   and matches `installation.md`.

10. **nit: contributor paragraph overstates "one thread".** `example-notebooks.md` says "The kernel
    runs on one thread"; the env caps native BLAS/OpenMP pools only (not joblib `n_jobs`, not
    `VECLIB_MAXIMUM_THREADS`/`NUMEXPR_NUM_THREADS`). Say "native thread pools (OpenMP, BLAS) run one
    thread". Optionally add `VECLIB_MAXIMUM_THREADS` and `NUMEXPR_NUM_THREADS` to
    `SINGLE_THREAD_ENVIRONMENT`.

11. **nit: `kernel_environment()` imports matplotlib unguarded.** Running the executor without the
    `plot` extra now fails with ImportError before any cell runs. Every offline notebook needs
    matplotlib anyway, so this is only a clearer-error question; skip `MATPLOTLIBRC` when the
    import fails.

12. **note (not verifiable here): plan step 4 checks.** progress.md records the pre-change
    `--check` survey but no PR 1 entry for the post-execution `--check` of each notebook, the fast
    `-k <stem>` notebook tests, the slow refit cells for plots and point-treatment-tmle, or
    `nox -s docs`. Record them (or list them in the PR body) before handoff.

## Verdict

**merge after fixes** (1 and 2 required; 3 and 4 strongly recommended in this PR since they are
the purpose of the executor change; the rest optional).
