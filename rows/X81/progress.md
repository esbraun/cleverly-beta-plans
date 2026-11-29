# X81 progress

One dated entry per step, newest last.

- 2026-11-29: row opened.
- 2026-11-29: PR 1 (fold-mechanism cache) implemented on cleverly-tmle branch
  `claude/project-thread-ej9y71` (base 3adb64f). `fit_fold_mechanisms` runs the pair loop of
  `fit_inner_designs` (one `cross_fit_companion` per k < K-1, `only=range(k+1, K)`, companion at
  fold k's `_design_rows` slice), each slab initialised as a copy of the production array.
  `_plan_extras` counts one fit per pair. Docs: `adaptive-iptw.md` cost paragraph and S5 cost
  line; roadmap X81 cost paragraph deleted. New test module
  `tests/unit/test_adaptive_iptw_fold_mechanism_cache.py` (52 tests, ~9 s): reference
  identity on 4 learners x 8 shapes, known-mechanism stack, NaN-diagonal unread on 8 shapes, two
  power controls (pooled entries; pair {0,1} slab-index swap), n_jobs 1 vs 2, spy count
  K(K-1)/2 at K = 3 and 10 equals the plan rows. Source mutations (swap; no fold-k removal; plan
  over ordered pairs) each fail their cells; files restored and sha256-checked.
  Decisions:
  - Plan 3.1 asked for `only=` on `FitCounter.cross` / `count_cross_fit`. Used instead
    `FitCounter.one` on each pair's complement, as DRTMLE `_plan_inner_designs` already does
    (review 1 finding 5 allowed counting by hand). No new counter API for one caller; same rows,
    order, routed groups and nominal behaviour.
  - Pre-existing bug found by plan 4.1 item 1's grid (Super Learner x `treatment_delta=`):
    `TMLE._super_learner_inner_split_roles` asked the treatment role's split question of every
    row, so the NaN treatment of unrecorded rows became a class with zero members and
    `arm_label(nan)` raised `ValueError`. Only cross-fitted AdaptiveIPTW reaches it (TMLE
    refuses cross-fitted missing treatment; in-sample skips the check). Fixed at the root: the
    treatment role reads the recorded rows, which the mechanism trains on. No fit that ran
    before changes. Witness (corrected after impl review 1, m1): only the
    `treatment_delta-super_learner` cell of the identity grid fails with the fix reverted; the
    `both-super_learner` cell passes. Named tests added in 48ca450
    (`TestSuperLearnerPreflightReadsRecordedTreatments` in `test_adaptive_iptw_refusals.py`).
  - Plan 4.1 item 3 names law MA for the swap control; used the module's own "both" shape
    (delta= and treatment_delta=, both factors cross-fitted), which is the same composition at
    unit-test cost. Data shapes added "both" and "cluster" (`id=`) beside the plan's six; the
    grouped learner of item 1 is covered by every learner on the cluster shape.
  - Plan 4.1 item 6: `test_counterfactual_row_designs.py:596` is a lower bound (>= 1) that still
    holds (2 RowDesign cross-fits at K = 3); no plan snapshot names the old text. No edit.
  - Plan 7 lists a release-notes line per part; `docs/development/releases.md` drafts the notes
    at release time and no next-release file exists, so none written.
  - The Super Learner fixture passes `task="classification"`: an untasked SuperLearner on a
    three-arm treatment crashes in `predict_proba` at base 3adb64f too (pre-existing). Fixed in
    81fe8da (impl review 1, M1).
  Commits 432070a (preflight rows), 9633cb2 (cache), pushed. Validation: ruff format/check clean
  over the tree; mypy clean (283 files); targeted pytest (all test_adaptive_iptw_*,
  counterfactual_row_designs, sweep_coverage, plotting_result_matrix, arm_indexed_stacked_mar,
  constant_target_in_fold) 1988 passed; planned_fits(-refit) -k iptw 29 passed; test_docs_map 14
  passed; tests.prose no new ledger finding; docs_impact PASS with two waivers (pr-body-1.md; one waiver after impl review 1);
  nox -s docs succeeded.
- Impl review 1 remediation: 81fe8da (M1, `resolve_learner` gives a classification role's task
  to an untasked SuperLearner; new `tests/unit/test_untasked_super_learner_roles.py`, 8 tests;
  docs `point-treatment-tmle.md`, `nuisance-learners.md`, and in a follow-up commit
  f055c89 `user-guide/methods-learners.md`), 48ca450 (m1, two named preflight
  tests). Pushed. Caller audit: static read of every `resolve_learner` caller (a classification
  role's target is 0/1 or class codes; pseudo-outcomes and blips resolve as regression; binomial
  outcomes are 0/1 by `resolve_family`), plus an instrumented run of the 34 SuperLearner test
  modules (1886 passed) logging each forced classification fit: all saw 0/1 or 3 integer codes.
  Mutation controls on hashed copies, restored and verified: removing the fix fails 4/8; reverting
  432070a fails both new tests. Validation: ruff format/check clean; mypy clean (283 files);
  pytest tests/unit -k "super_learner or resolve_learner or adaptive_iptw or SuperLearner or
  untasked" 743 passed; learner/preflight modules + sweep_coverage + plotting_result_matrix 1911
  passed; tests.prose no new finding; nox -s docs succeeded.
