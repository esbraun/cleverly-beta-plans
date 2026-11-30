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

## 2026-11-29 — PR 2, part (b): cross-fitted regime with missing data (branch claude/x81-pr2)

- R17 deleted (`iptw.py` block and `_check_iptw` branch); the regime path already read fold-wise
  slabs. R21 unchanged. The `iptw.py:1013` comment concerns part (d) and is left for PR 5.
- Support row `AI.points_regime_missing` renamed `.in_sample` (owner map, row, support_cases,
  support_dispositions, method-evidence page). The two cross-fitted rows, the method-evidence page
  of the new study, `index.md` and the grid row are deferred to registration (P1 precedent: a
  declared, unrun study is a module plus a design test, not in `registered()`); until then the
  fit reads `experimental`.
- Witness W20 (W18/W19 were taken) uses CellClassifier saturated factor learners, not oracle
  learners: with oracle learners the pooled-design mutation M5 cannot move psi. Mutation sizes:
  M1 0.0169, M2 0.186, M3 1.1e-4 (small because targeting rebalances the mechanism; clears the
  plan's 1e-6), M4 0.00265, M5 9.2e-4. An oracle-law test shows M1-M4 at >= 1e-3.
- Study `adaptive-iptw-regime-missing-crossfit` declared, not run: primary 1,000 replications
  (the guide's floor) on law C at n = 3,000; scenes rm_crossfit (n = 3,000) and
  ma_regime_crossfit (n = 7,000, reusing the gate's `N_MA_CF` identifiability size), 800
  replications each (smallest multiple of 400 that the gate's sizing rule passes: at 400 the
  five verdict rows pass together with 0.926). Necessity pair on the rule-aligned perturbed fit:
  displacement 1.110 targeted SDs, SD ratio 1.235, control b 0.899. Cross-fitting does not move
  the population limits (the perturbation reads the declared n), so the design test reads the
  in-sample `rm` spec at the study's n. Budget 0.8 CPU-h (1.5x of 0.53 CPU-h measured). The
  study module reuses `canonical_adaptive_iptw` for laws, fits and readers.
- No release-notes line (as PR 1 decided).
- Source mutations on a hashed copy of `iptw.py`, restored and verified: production mechanism in
  place of the fold slab fails 10 tests; wrong mechanism column fails 6.
- Found by test_method_evidence (verdict writer not read): the declared property module joins
  `UNCOMMITTED_MODULES` and `property_differential.SYNTHETIC_MODULES`, with 4 clause-binding
  witnesses in clause-bindings.csv (searched on synthetic rows, 4 of 4 bound); the design test
  pins both lists. Registration removes it from both.
  Commits 54f5c79 (fit, tests, docs), 9ff8f1f (declared study), 61a2c0d (differential binding),
  pushed. Validation: ruff format/check clean; mypy clean (283 files); 21 named test files
  (all test_adaptive_iptw_*, method_evidence, registry, study_drivers, study_provenance,
  support_rows, support_dispositions, docs_map, sweep_coverage, plotting_result_matrix,
  inference_status_registry) 13989 passed / 1 failed (the binding, fixed: rerun of the affected
  classes 930 passed); capability_row_sweep -k iptw_regime_missing 45 passed; differential -k
  the new subject 69 passed; tests.prose no new finding (one unjudged finding on an untouched
  page, variable-importance.md:145); docs_impact PASS with two waivers (cv-tmle.md routed by
  PR 1's _nuisance.py; index.md); nox -s docs succeeded.

## 2026-11-29 — PR 2 review remediation (impl-review-pr2-1, design-review-pr2)

- Commits daef9e12e (record modules + design-test corrections) and 67c4b98df (verdict labels,
  driver budget, plan() variant), pushed to claude/x81-pr2.
- M1: `adaptive_iptw_properties.py` joins the record's `modules`; TestTheRecord checks the
  study-specific imports are a subset before the run (failed on 61a2c0d, passes now). m1, m2, n1
  fixed (`iptw_regime_missing_cross_fit` plan() variant).
- F1: measured cross-fitted displacement 1.073 recorded (P(floor) 0.997 at R = 800). Strict red
  reading kept: the 99% interval of any red ends below 1.065, so a "contains 1.07" clause could
  never fire. F2: model SD ratio 1.235 / paired V 0.473 stated as upper bounds; measured 0.947 /
  0.0037 cited and tested as bounded. F3 sign test, F4 wording, F5 plan budget 0.8 CPU-h.
- No R, n, threshold or cell changed. Validation: ruff format/check clean, mypy clean (283),
  design test 18 passed, study_provenance + design + planned_fits 411 passed, differential -k
  regime_missing_crossfit 69 passed, prose clean on the verdicts page, nox -s docs succeeded,
  docs_impact PASS.
- 2026-11-29 PR 2 design review 3 (`design-review-pr2-3.md`): queue after fixes, 0 blockers,
  1 should-fix, 3 nits. Remediated on `claude/x81-pr2` a65c5fac2: a design red with no defect
  reruns with only the law's perturbation changed, the floor and R fixed (study text and
  `RED_READING`, pinned in the test with "never an owner row" and the paired-arms clause);
  "at most 0.028"; the consistent control bound 0.869 checked beside the declared 0.899. No R,
  n, floor or cell moved. Design test 22 passed. Next: runner brief, then a cloud runner.
- 2026-11-29 PR 1 merged (cleverly-tmle #893, 9517ded). CI found the reference's diagonal refit
  (old construction) a last digit off the production array for the screened learner with a
  missing outcome, on 3.12 and 3.13 runners; the check now reads it to rounding (77e3eb12e). The
  shipped slabs were exact throughout.
- 2026-11-29 PR 2 study run by a cloud runner at 7b20379a3 (4 cores, 769 s): primary 3/3 and all
  six property rows passed; displacement 1.049 (floor 1.0, prediction 1.073 +/- 0.027). Registered
  (4acf3a86c, reviewed: merge; two doc fixes da69df8f6). Main merged in after Fix-7 part E re-ran
  the gate at family-wise sizes: only R_CAL, R_BIAS, R_LADDER, R_RAISED and texts moved, none read
  by this study's run; the design test now pins the gate in-sample R = 800 it read. Opened as
  cleverly-tmle #902.

## 2026-11-29 — plan rev 5.3: sizing stage 2 at 20,000 frames (PR 3)

- While implementing PR 3 (cleverly-tmle `claude/x81-pr3` @ b51c69c97), the sizing module
  reran the operating characteristics on the study's own seeds. At 4,000 then 8,000 frames the
  flat truth read P(no R | sizeable) 0.075 ± 0.0047 on 4,000 runs, against the declared 0.05
  (the plan's 500-run prototype stream read 0.039, which the same code reproduces on that
  stream). Criterion and window kept. Paired sweep: stage 2 of 12,000 → 0.057, 16,000 → 0.046,
  20,000 → 0.0345 ± 0.0033 (upper 95% 0.0399). Stage 2 is now 20,000 frames.
- At (4,000, 20,000): moment P(no R) 0.0185, sizeable 0.0072 (upper 0.0103), mean R 15,978,
  P95 33,200; τ80 0.067, 0.0133 (upper 0.0177); flat 0.175, 0.0345 (upper 0.0399). Planning R
  16,000; budget stage 1 15 CPU-h, stage 2 72 more; planning 68, P95 120, ceiling 212 CPU-h.
- Rev 5.3 folds these in (5.1, budget, "Where it runs", section 8) and records PR 3's
  deviations as plan text: the primary (known arms, 1,000 replications), the stability cells
  `repeat_stability/{ate,ey1}__{five_draws,one_draw}`, support rows at registration (the key
  already carries `repeated`), the gate input as the first 2,000 gate replicates (`GATE_PILOT`),
  eleven single-draw fits in the `repeats=1` record, no `tests/docs_map.py` area for the study
  modules. New Q8: `result.diagnostics.refute()` reads not_applicable on every AdaptiveIPTW fit
  while `cleverly.validation.refute` runs (a pre-X81 gap; recommend PR 5). New Q9: whether
  [0.95, 1.05] is the right sizeable window (criterion unchanged).
- Next: a narrow plan review of the sizing change, then sizing stage 1 on four cloud runners.
- 2026-11-29 PR 3 design review (`design-review-pr3.md`): no blockers. Plan items folded into
  rev 5.3: the prototype's 0.039 was a selected lucky draw (no modelling difference; fresh flat
  seeds 9100 to 9103 read 0.075 at 8,000 and 0.036 at 20,000); counts tried were 12,000, 16,000
  and 20,000 only; the stresses labelled as the prototype's; the duplicate check reworded; the
  P95 budget 120 at stage 1 alone and 192 with stage 2. Code fixes on `claude/x81-pr3`. Next:
  sizing stage 1 on four cloud runners.
- 2026-11-30 PR 3 sizing stage 1 done: four cloud runners at `afdf5ddfc` fitted frames 0 to
  3,999 (`runner-brief-pr3-sizing.md`). Frames 0 to 507 and 3,500 to 3,999 were each fitted by
  two runners and agree row for row. `declare()` gave stage 1, R = 6,400 (ok): `per_arm` 6,400,
  pooled 20-row 4,400, duplicate check 0.9936, no row diagnosed, family not diagnosed, so stage
  2 does not run. Measured cloud cost 11.2 to 12.75 CPU-s per frame (8.62 planned, about 1.4×),
  about 13.4 CPU-h for the stage, duplicate work not counted. Budget at R = 6,400: 39 CPU-h by
  the declared formula, 54 with every per-draw cost scaled by 1.4; the larger, 54, is declared.
  Next: the declaration commit on `claude/x81-pr3`, then the declared run on four cloud runners
  (`runner-brief-pr3-run.md`).
- 2026-11-30 01:1x: Path B (X129) check: the repeats study run and PR 4 need no change. Every AI support row reads `mechanism_learner` ("parametric" or "known") and `reduced_learner = "fixed_basis"`. The fixed basis is the library construction the interval theory needs. The parametric pin is a learner certificate on cross-fit rows and the Donsker condition on in-sample rows. X129's re-key covers all AI rows, including PR 2's two and PR 3's repeats rows, which are keyed like the existing ones until then.
