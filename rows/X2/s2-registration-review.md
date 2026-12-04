# X2 PR 2: S2 registration review (83525c08 merge, cd3f81e5 registration)

Scope: the three conflict resolutions of the merge, `test_t25_the_refit_names_the_joint_learner`,
and the S2 registration commit. Checks run: `test_support_rows.py -k "G67 or TestRegistry"` (12
passed, the four G67 cases classify to their own rows, and no two longitudinal rows cover one
fit), `test_replicate_weight_ltmle_design.py` (19 passed), `test_method_evidence.py -k
replicate-weight-ltmle` (58 passed, **1 failed**), `test_study_provenance.py`, `test_registry.py`,
`test_documentation_links.py`, `test_evidence_framework.py` (all passed), and a script that fits
the joint learner with `replicate_variance="refit"`.

## Findings

- **blocker**: the fast suite fails on HEAD.
  `tests/unit/test_method_evidence.py::TestPropertyFailures::test_each_se_ratio_candidate_at_no_loss_reproduces_the_published_ratio[replicate-weight-ltmle]`
  (assert at `tests/unit/test_method_evidence.py:5279`) reports `L31__refit_brr` at 0.98895
  against the published 0.99078. The test passes the whole cell to
  `property_failures.se_ratio_sets(group, 0)`. For the 95 withheld draws that means a NaN SE,
  which the mean skips, and an estimate, which the SD keeps. The family's verdict and its
  `_shown_se_ratio_clause` (`tests/studies/replicate_weight_ltmle_properties.py:398-427`) read
  the shown draws only. S1 had no withheld draw, so the test never met this case. The test only
  became live when S2 was registered. Fix the test, not the artifacts: keep the
  `len(group) == replicates` check on the unfiltered cell, then, when the cell carries
  `withheld`, read `group.loc[property_failures.shown_mask(group)]` before `se_ratio_sets`.
  The SE-ratio clause of this family (and of S1's) is shown-only. Then rerun the whole
  `test_method_evidence.py -k replicate-weight` selection.

- **major**: the reader pages state G67's scope more broadly than the rows cover. Each row keys
  two binary treatment nodes (`_TWO`), a binary outcome (`BINARY`), an end-of-study outcome,
  static regimens only, no known-mechanism qualifiers, and the `replicate` tier (df at least
  15). `docs/technical-reference/replicate-weights.md:187-192` (the owning page) says the rows
  cover "the linearized and the refitted route on BRR and JKn, in sample, with fixed weights and
  no censoring". `docs/user-guide/data-design.md:631-632` says S2 "supports `LTMLE` over time in
  sample on BRR and JKn by either variance". `docs/user-guide/longitudinal.md:417-419` says the
  same. A three-node fit, a continuous outcome, or a dynamic or stochastic regimen reads
  experimental. Fix: on the owning page, state that the rows cover "two binary treatment times,
  a binary end-of-study outcome and static plans", and add "more nodes, other outcomes, dynamic
  and stochastic plans" to its list of experimental fits. In the two user-guide sentences, add
  "with two treatment times, a binary outcome at the end and fixed plans" (or "in the one
  layout the study measured").

- **minor**: G67 covers df 15 to 30, which S2 never measured, and says nothing about it. The
  rows use `dependence="replicate"`, which `_with_dependence` assigns at any design df of at
  least `REPLICATE_DF_FLOOR` (15). S2 measured df 31 only. The 15 floor comes from S1's point
  cells. `LTMLE` also has no refit floor refusal (`test_t24_no_floor_on_ltmle_at_six_psus`), so
  a refit below 15 returns an interval read `replicate_below_floor`. `_REPLICATE_LONG_LIMIT`
  (`src/cleverly/_support_rows.py:7392-7404`) leaves this out, while T59's limit states its
  floor. Fix: add to the limit and to the page's "One law and one layout" limitation: "Design df
  below REPLICATE_DF_FLOOR (15) reads replicate_below_floor and stays experimental; df 15 to 30
  rests on the point study's floor, not on this study."

- **minor**: `test_t25_the_refit_names_the_joint_learner`
  (`tests/unit/test_replicate_weights_longitudinal.py:1111-1133`) never reaches the branch it is
  named for. With `n_folds=2`, `_replicate_configuration_refusal` returns
  `CROSS_FIT_REFIT_REFUSAL` first, as its own docstring admits, so the merged refit path of
  `_jackknife_data_refusal` (`src/cleverly/longitudinal/estimator.py:6348-6357`) is never
  exercised. I checked that `n_folds=1` does reach it: it raises the refit-worded text "...
  would include the Deep LTMLE joint learner's ne[twork]". Fix: use `n_folds=1`, assert `"Deep
  LTMLE joint learner" in text`, `"replicate_variance='linearized'" in text` and
  `"cluster_variance" not in text`. Keep the `n_folds=2` case as a second assertion if wanted.

- **minor**: the law description on the evidence page is wrong.
  `docs/technical-reference/method-evidence/replicate-weight-ltmle.md:27-28` says "A PSU-level
  variable $V$ and a stratum-level variable $S$ enter every node". `S2Law.g2`
  (`tests/studies/replicate_weight_laws.py:288-292`, `del s`) leaves $S$ out of the second
  treatment node. Fix: "$V$ enters every node, and $S$ every node but the second treatment."
  The rest of the description checks out: 40 rows drawn with replacement per PSU with
  probability $\propto e^{0.8W}$, n = 2,480, df 31, effects that vary with $V$ and $S$, and no
  censoring.

- **minor**: the source of the withheld allowance is misattributed, and the page does not report
  how far the share overshot its expectation. 95 of 5,600 and the allowance of 106 are both
  true (`properties.csv` `withheld_draws=95`; `withheld_allowance(5600)=106`). But 106 is
  `binom.ppf(0.99, 5600, 0.015)`, from S1's `WITHHELD_RATE` of 1.5%. `RED_READING["withheld"]`
  (`tests/studies/replicate_weight_ltmle.py:842-843`) says it is "at the 1.25% expected share",
  which would give 90. The observed share, 1.70% (99% upper end 2.19%), is above both the
  declared 1.25% expectation and the 1.5% rate. `RED_READING` is frozen in the manifest, so
  leave it alone. Fix the page (`replicate-weight-ltmle.md:91-93`) and
  `replicate-weights.md:186-187` instead. Say the allowance is the 99% binomial quantile at
  S1's 1.5% rate, and the measured share was 1.70% against the 1.25% the declaration expected
  (the pilot read 9 of 800). Also note that `replicate_variance_verdicts` does not compute the
  allowance check, so "inside its declared allowance" is a manual reading.

- **minor**: the page has no "Reported readings" section, which S1's page has
  (`replicate-weight-tmle.md:157-165`). The study reports band coverage (0.941 / 0.941 / 0.928 /
  0.940), normal-reference coverage, and each (R) arm's paired SE ratio over (L) BRR: 1.0080
  [1.0074, 1.0086] for BRR and 1.0012 [1.0008, 1.0016] for JKn. That (R) and (L) agree to within
  1% matters. Unlike S1's A31m witness, S2 does not show that the refit refits the nuisances. That
  witness is `test_t24_jk1_refits_are_the_delete_one_psu_refits`. Fix: add a short Reported
  readings section with these numbers. State that band coverage was reported and not gated, and
  cite the t24 test as the evidence that the refit refits. Optionally explain that
  `mean_reference_df` reads `inf` for `refit_brr` because withheld draws carry no df.

- **nit**: `tests/studies/support_cases.py:3088` hardcodes `replicate_weight_ltmle.py:534`, but
  `def _fit(` is at line 532. Fix: compute the line as S1's case does (`text.startswith("def
  _fit(")`), or write 532.

- **nit**: in `docs/technical-reference/natural-extension-verdicts.md:85` the refusal column now
  reads "none". The sequential baselines, `StructuralNestedMean`, survival DR-TMLE and C-TMLE,
  the drift and continuous-grid paths still refuse a replicate design, and so do the SDR and
  IPSI refits. Fix: "none for `TMLE`, `LTMLE`, `SDR` and `IPSI` (linearized); other estimators
  refuse (replicate weights)".

- **nit**: the status docstring of `tests/studies/replicate_weight_ltmle.py:3-4` still says "The
  record is not registered". S1 left the same stale line. If you fix it, declare the edit as
  result-neutral in `tests/canonical/provenance-revisions.md`.

- **out of scope (from main)**: `tests/unit/test_test_tiers.py::test_a_module_that_imports_study_code_declares_its_tier`
  fails for `test_ep_hte3_comparator.py` and `test_ep_hte3_design.py`, because `tests/tiers.py`
  on main (`d816db67`) lists neither. It is not caused by this PR, but it will show in the
  fast-suite handoff. This PR's own tier entry, `replicate_weight_ltmle_design`, is present.

## What checks out

- **G67 rows.** They match the key a study fit produces: four rows (linearized or refit by BRR
  or JKn), engine `tmle`, `in_sample`, `missing=("complete",)`, `weighting="fixed"`, `replicate`
  dependence, two binary nodes, a binary end-of-study outcome, static regimens. They cannot
  cover SDR or IPSI (engine), cross-fitted fits (splitting, and the `unbalanced_psu_folds`
  qualifier), censored data (missing), another replicate type (option), a joint-learner fit
  (the extra `joint_learner` option), known mechanisms (qualifiers), or non-Donsker learners
  (adaptive qualifiers). The registry overlap test passes.
- **Kinds.** `_LONG_T` (point, wald_t) is correct. Bands were only reported, and no row
  licenses `band`.
- **Merge resolutions.** Both sides' behaviour is kept. `_support.py` keeps the replicate options
  and appends `joint_learner`, and the cases still classify. `_jackknife_data_refusal` keeps
  main's jackknife alternative for route `jackknife` and returns the refit-worded refusal for
  `refit`. The `REFIT_WITHOUT_REPLICATES_REFUSAL` check sits correctly before the learner
  checks. `provenance-revisions.md` keeps main's P1 section and both X2 sections.
- **Numbers.** Every number on the page, in the grid row, the G67 limit and the doc pointers
  matches `properties.csv`, `performance-tests.csv` and the manifest: SE-ratio intervals,
  coverage 0.9273 for (R) BRR, paired control ratios 0.6809 / 1.2386 / 1.4028, primary coverage
  and bias, 3/3 primary tests and 7/7 property rows. The red-reading summary matches
  `RED_READING`, and the manifest's `red_reading` equals the module's.
- **Page structure.** It follows S1's layout. All `test_method_evidence.py` checks for the page,
  generated blocks, measured values, limitations, grid row and family placement pass, except
  the blocker above.

## Verdict

**Fix first.** The blocker turns the fast suite red. The major finding overstates G67's scope on
the owning page and in two user-guide pages. Neither needs a rerun of the study.
