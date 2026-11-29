Fit each AdaptiveIPTW leave-two-folds-out mechanism once per unordered pair of folds (X81, cache)

**Claim.** A cross-fitted `AdaptiveIPTW` fit with an estimated mechanism now fits `K(K-1)/2`
leave-two-folds-out models per estimated mechanism, 45 at the default `n_folds=10` where it fitted
100. Every slab entry the fit reads, and so every estimate, curve, record field and score, is bit
for bit what it was for a learner whose fit is a deterministic function of its parameters and
training rows. No result moves, so no study regenerates.

**Read first:** `src/cleverly/estimators/_nuisance.py`, `fit_fold_mechanisms`.

**What changed.**

- `fit_fold_mechanisms` runs the pair loop of `fit_inner_designs`. For each `k < K-1`, one
  `cross_fit_companion` run with fold `k` removed from `fit_mask` and `only` naming the folds
  `m > k` predicts fold `m`'s rows for slab `k`, and evaluates the same fitted object at fold `k`'s
  rows for slab `m`. Pair `{k, m}`'s training rows reach the learner in the same order, with the
  same weights and cluster codes, whichever slab asks, so one fit stands for the two the old loop
  made. Every slab starts as a copy of the production array, so the diagonal (slab `k` at fold
  `k`'s rows) holds the production mechanism. `_solve_key` and `_tilt_fold_slab` overwrite those
  entries and nothing reads them. Before, they were refits of the production models.
- `AdaptiveIPTW._plan_extras` counts one fit per pair, with `FitCounter.one` on the pair's
  complement as DR-TMLE's `_plan_inner_designs` does. The rows read "per pair of outer folds".
- `TMLE._super_learner_inner_split_roles` asks the treatment role's inner-split question of the
  rows whose treatment is recorded, the rows the treatment mechanism trains on. It asked it of
  every row, so a cross-fitted `AdaptiveIPTW` fit with `treatment_delta=` and a package Super
  Learner for the treatment raised `ValueError: cannot convert float NaN to integer` while it
  labelled the NaN class. No other fit reaches that path (only this engine cross-fits a missing
  treatment), and no fit that ran before changes.

**Evidence** (`tests/unit/test_adaptive_iptw_fold_mechanism_cache.py`, new, 52 tests, about 9 s on
4 workers).

- The module keeps the replaced per-fold construction as `_reference_fold_mechanisms`. Off the
  diagonal, the shipped slabs equal it with `np.array_equal`, for each of the propensity, the
  treatment observation mechanism and the outcome observation mechanism. The grid crosses four
  learners (logistic, a seeded random forest, a seeded two-candidate Super Learner, a screened
  learner) with eight data shapes (complete, `delta=`, `treatment_delta=`, both, three arms,
  natural course, weights, `id=` clusters). On the diagonal, the shipped slab equals the
  production array, and so does the reference's refit. A declared mechanism is stacked unchanged.
- NaN on the diagonal leaves every estimate, plug-in standard error, influence curve and
  `extra["adaptive_iptw"]` field bit for bit the same, on every shape. Two controls show the check
  has power: every off-diagonal entry from the pooled model (the one that left out only the row's
  own fold), and pair `{0, 1}` written under each other's slab index. Each moves an estimate by
  more than `1e-8`.
- `n_jobs=1` and `n_jobs=2` give the same slabs.
- A counting learner fits `K(K-1)/2` models per estimated mechanism inside
  `fit_fold_mechanisms` (3 at `K = 3`, 45 at `K = 10`), and the `plan()` rows price exactly those
  fits.
- Source mutations, run and restored with a hash check: writing the companion of pair `{0, 1}`
  into the wrong slab fails all 32 identity cells; training the scattered model without removing
  fold `k` fails all 32; counting ordered pairs in the plan fails the 6 count cells.

**Studies.** None regenerates. The change is result-neutral: every slab entry a reader reads is
bit-identical, which the tests above prove. Every `adaptive-iptw*` study's results stay valid, and
its manifest's Python module hashes record the run, as `tests/canonical/provenance-revisions.md`
allows for a result-neutral edit. No container or R-runner hash moves.

**Docs.** `docs/technical-reference/adaptive-iptw.md` gives the new cost and names the test. The
roadmap's X81 cost paragraph is deleted.

**Checks run.** `ruff format` and `ruff check` over the tree, `mypy`, the new module, every
`tests/unit/test_adaptive_iptw_*.py`, `test_counterfactual_row_designs.py`,
`test_sweep_coverage.py`, `test_plotting_result_matrix.py`, the `AdaptiveIPTW` routes of
`test_planned_fits.py` and `test_planned_fits_refit.py`, `python -m tests.prose`,
`python -m tests.docs_impact --worktree`.

Docs-waiver: docs/technical-reference/cv-tmle.md: the page describes one nuisance fit per outer fold and never the AdaptiveIPTW leave-two-folds-out slabs, whose cost the AdaptiveIPTW page owns
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: the Super Learner preflight text names no row set for the treatment role, and the fix only stops a crash on unrecorded treatments

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4XdcYjeihFxvawytEx
