# X97 progress

One dated entry per step, newest last.

- 2026-11-11: row opened.
- 2026-11-11: local research session read the 12 brief sources first-hand; findings in `sources.md` (verdict first).
- 2026-11-12: stage 1 (plan section 7 steps 0 to 3) implemented on cleverly-tmle
  `claude/project-thread-guuuq5`, pushed: `0dcce18` (refactor onto `_pooled_targeting`),
  `351e083` (TMLE `score_assessment`, `compare=`, refusals, both defect fixes, support tables,
  summary), `3f586f8` (tests T1 to T17). Plan anchors re-checked: `git diff f22208d8 3d16b52`
  is empty for every cited `src` and test file.
  - **T15 record.** Step 0: a scratch script (`t15.py`, deleted) run in a worktree at
    `f22208d8` (`PYTHONPATH=<worktree>/src:<worktree> OMP_NUM_THREADS=1
    OPENBLAS_NUM_THREADS=1 python t15.py capture pre.npz`) saved 96 arrays: on the
    `_misspecified()` fixture of `test_targeting_curves.py` (score `W1 + 0.1 W2`), `_target`'s
    `tau`, `targeted`, `one_step` and span record, the estimates, standard errors and 200
    half-sample draws; on `targeting-curves` cell H, replicate 0 of the property stream
    (`targeting_curves_properties._draw("H", 0)`) fitted through `study.fit_group` with the
    curve captured by a spy, the targeted and one-step scores, span, estimates, standard
    errors, band and 2,000 half-sample draws. A second capture at `f22208d8` compared equal
    (the capture is deterministic). At branch head `0dcce18`, `python t15.py compare pre.npz`:
    "compared 96 arrays; not bit-equal: []", exit 0 (`np.array_equal`, `equal_nan=True`).
    `tests/unit/test_targeting_curves.py`: 81 passed.
  - **Witness numbers reproduced** (six-cell law, computed through the code): TMLE error
    1.6e-14 (difference) and 8.1e-14 (log ratio); plug-in miss 0.963 and 2.115;
    psi12 -0.180, psiL12 -0.0189; mutation (a) 0.0316 and 0.0084; (b) 0.224; T2 separate-fit
    miss 0.00148 and 0.00241; T8 identity 4e-15 and 3e-14, initial one-step against TMLE
    0.060 and 0.894, untruncated-covariate break 0.211 and 0.137. Fitted span ranks 3, 8 and 5.
  - **Source mutations** (file copied outside the repo with its sha256, restored and the hash
    checked): the paired sign reversed fails T1, T2 and T3 on both scales (6 tests); the
    difference-scale paired curve built with tau in place of D-tilde fails T1 and T5.
  - **Decisions.**
    1. *Mutation (c) misses by 2.115, not the reviewer's 0.076/0.087.* The plan says the
       log-ratio loop reports the beta the last covariate used (2.4), so with the alternation
       frozen the reported calibration is the projection of Qbar^0, not of the frozen Qbar*.
       The risk rows are exact under freezing (their columns never read beta, oracle g), so
       only the calibration rows can see (c); the test reads the max over all rows. Mutation
       (c) is applied by setting `effect_curves.DEFAULT_MAX_OUTER` to 0 (no round runs).
    2. *T2's, T3's and T4's mutations are computed in the test, not monkeypatched.* T2 fits the
       two scores separately and asserts their difference misses the joint paired row; T3 and
       T4 assert the size of the term a wrong builder would drop or reverse. Each is the
       same quantity the monkeypatch would produce.
    3. *Summary wording.* The plan's METHOD line ("one pooled fluctuation ...") fails the
       summary contract, whose `INTERNAL_TERMS` bans "fluctuation" and "pooled". It reads
       "TMLE: an ATE fit's outcome model, updated once for all rows", and the full report's
       span section is titled "Model update". The paired row prints its parameter as
       `risk_difference` (the score column reads `S - SB`) so the table fits the width.
    4. *`to_frame()` status columns.* Each row's `support` and `support_reason` (filled on
       every row) are the status; no duplicate `status` column. `ScoreAssessment.status` and
       `status_reason` hold the worst label and its reasons, as `TargetingCurve` does.
    5. *`SCORE_PAIRED_MEASURED` is a mapping* in the form of `SCORE_ASSESSMENT_MEASURED`
       (plan: a frozenset with comments), so a supported paired row names its studies as
       evidence and T14's registry test reads its groups. Supported reasons say "Validation
       studies measure this configuration: ...".
    6. *`PooledFit` returns the AIPW weights and `y`*, not `D*`, so the targeting curve keeps
       its `gamma_star` expression byte for byte (T15); the span record is built by each caller.
       `TARGETING_SPAN_RTOL` moved to `_pooled_targeting` and is re-exported under its name by
       `targeting_curves`; `_clever_propensity` became `_pooled_targeting.clever_propensity`
       and the two targeting tests that patch it were updated.
    7. *T14 registry test* skips a study whose `properties.csv` is not committed, so the
       `score-assessment` groups skip until step 7 and the `conditional-projection`
       `assess_score_2k` cells are checked now (they pass, on the one-step run).
    8. *The paired point is computed by its own formula* (R(s1) - R(s2) from the augmented
       risks), not as the difference of the single rows, so T1 checks the formula and T2 the
       joint fit.
  - **Validation.** `ruff format .` (2146 unchanged) and `ruff check .` clean; `mypy` (231
    files) clean; targeted tests: the new module, `test_conditional_contrast`,
    `test_targeting_curves(_design)`, `test_plotting_targeting`, `test_band_scale`,
    `test_ep_contract`, `test_ep_assessment_design`, `test_fold_targeted_cvtmle_study`,
    `test_estimator_contract`, `tests/e2e/test_variants.py`: 489 passed, 7 skipped (T14
    registry, score-assessment); `test_summary_contract -k conditional`: 120 passed;
    `test_documentation_api`: 264 passed; doctests of `effect_curves`, `_pooled_targeting`,
    `targeting_curves` and `assess_score` pass; numpydoc checks of `docs/conf.py` clean on
    every new or changed public object. One `assess_score_2k` sample through
    `conditional_projection.fit_group` (not a study run): 0.17 s per fit.
  - **Still open for later steps.** `_support_rows.EXEMPT_STUDIES` gains `score-assessment`
    only when the study is registered (`test_support_rows.py:173` requires every exempt slug
    to be registered); it is an allow-list other rows edit. Open question 5 (refuse a fold
    scheme and `cv_evaluation` in `targeting_curve` too) is not built. Until both studies
    register, the support tables name `score-assessment` groups that have not run, and
    `assess_score_2k` reads `supported` on cells that measured the one-step.
- 2026-11-12: stage-1 review remediation (`impl-review.md`, verdict "merge after fixes"),
  cleverly-tmle `bf434dc` on `claude/project-thread-guuuq5`. Every finding adopted:
  - **F1 (open question 5), adopted.** `targeting_curves.check_targeting_settings` runs
    `check_targeting_spec`, then refuses `targeting_scheme="fold"` or `cv_evaluation=True`
    (`TARGETING_SCHEME_REFUSAL`) and `n_bootstrap > 0` (`TARGETING_BOOTSTRAP_REFUSAL`), both
    IMPLEMENTATION_GAP. It guards both routes (`study.targeting_curve` and the split route of
    `_curve_assessment`). `NeverFit` tests in `test_targeting_curves.py` show each refusal fires
    before any learner is fitted, on both routes. No estimate moves.
  - **F2, adopted.** T7 mutation (c) is the plan's variant: with `DEFAULT_MAX_OUTER = 0` the
    frozen pooled `q_t, q_r` are projected with `_log_ratio_projection` and compared with
    `six_calibration`. The miss reproduces the reviewer's 0.0760 (`("S", "SB")`) and 0.0870
    (`("S",)`), both above `MUTATION_FLOOR`; the exact fit misses by under 1e-8. Decision 1
    above is superseded by this.
  - **F3, adopted.** `score_assessment` builds one configuration dict and calls
    `score_assessment_codes` and `score_assessment_support` with it (one source of the key).
    Fitted tests: T10's missing-outcome fit reads `experimental` with "missing outcomes"; a
    trial-design (known mechanism) difference fit reads `supported` with evidence
    `score-assessment` and names `paired_trial_2k`; the log-ratio trial fit reads
    `experimental`. Both of the reviewer's mutations now fail these tests.
  - **F4, adopted (fixed, not withheld).** Theory: with a cluster-summed covariance from J
    clusters the Wald statistic is a Hotelling-type quadratic form whose covariance has about
    J degrees of freedom, so `stat / q` is referred to `F(q, J - 2)`, the multivariate
    counterpart of the `t(J - 2)` the coefficients' own intervals already read (at q = 1 it is
    exactly the square of that t). Stata's cluster Wald test uses `F(q, J - 1)`; `J - 2` keeps
    the test dual to the package's own intervals and is the more conservative of the two. `heterogeneity_test` takes `reference_df` as the smallest stamped
    `reference_df` of the tested coefficients (set from 3 to 39 clusters by
    `cluster_reference_df`, `None` at 40 and above, where chi-square stays), reports it on
    `HeterogeneityTest.reference_df`, and refuses (INFERENCE_GAP) when the q tested terms
    exceed the covariance's rank J - 1. Below 3 clusters the coefficients are withheld and
    `TMLEResult.heterogeneity_test` already refuses. Tests at 5 and 20 clusters (F reference),
    at many clusters (chi-square) and at the rank guard. Study check: the only registered
    reader of `heterogeneity_test` is `conditional-projection`'s `null_2k` / `power_4k`
    (`hetero_trial` law), whose design has no cluster role, so no registered artifact moves.
  - **Nits, all adopted.** (1) The T14 registry test skips only a pending `score-assessment`
    and fails on any other unknown slug. (2) A comment in `_alternate_log_ratio` records that
    its tolerance and cap exits behave as `solve_with_projection`'s. (3) `compare=["SB"]`
    raises `DataError` "compare= takes one column name; got ['SB']. Pass the column itself."
  - **Validation.** Targeted suites (12 modules, those changed and their importers, with
    `test_documentation_api` and the e2e variants): 765 passed, 7 skipped;
    `test_summary_contract -k "conditional or targeting"`: 156 passed; doctests 5 passed;
    `ruff format .`, `ruff check .`, mypy (231 files) and the numpydoc checks clean.

- **2026-11-12, plan section 7 step 4 (score-assessment declaration).** Commits 3c00484
  "Declare the score-assessment study" and 8fb90bd "Settle the log-ratio alternation at a
  collinear calibration slope", pushed; HEAD equals upstream, tree clean.
  - **Declaration.** `tests/studies/score_assessment.py` (laws, scores, quadrature truths, nine
    groups, 49 cells, primary phase, `STUDY` record, design numbers),
    `score_assessment_properties.py` (property phase, ungated `comparison.csv`),
    `score_assessment_pilot.py` with its two committed CSVs, `tests/canonical/score_assessment/`
    (regenerate with the red-cell reading in its docstring), and
    `tests/unit/test_score_assessment_design.py` (42 tests on computed numbers).
    `Study.assess_score` now goes through a private twin `_assess_score_with_fit` that also
    returns the fit and data; a test pins the twin equal to the public call.
  - **Pilot finding and fix.** The 800-draw pilot on stream `se_ratio_pilot` failed 4/800
    single_crr_2k and 8/800 paired_crr_2k fits: near the slope where e' = expit'(centre)/2
    (about 0.5) the log-ratio numerators are collinear to second order, a span direction is
    only third-order thin and flips as beta crosses it, and the alternation cycles. Rejected
    after measurement: a global 1e-4 span cut (broke six-cell exactness, 0.056 miss), a fixed
    rank after round one, Anderson acceleration and FD-Newton (3 draws each still unsettled).
    Adopted: after the full-span rounds fail, retry from the best round dropping the thinnest
    1, 2, ... directions (`span_basis(rank=)`), accepting shift <= `_UNSOLVED` and out-of-span
    <= `_REDUCED_SPAN_BOUND` = 1e-3. Fits that settle in the full span are unchanged. Rerun:
    0/800 failures in both groups. Witness test T7a on replicate 198 (fails with the bound
    set to -1).
  - **paired_2k SE ratio.** The pilot's 1.059 paired ratio was noise: replicates 800-2399 on
    the same stream read 1.000, all 2,400 read 1.019.
  - **Sizing and budget.** `repeated_sizing.calibration_replicates` gives R_CAL = 7,600
    (family pass 0.950; 0.62 at the plan's 4,000); power 0.904; R_POWER = R_BIAS = 1,000.
    Measured single-thread seconds per fit 0.06-0.167; total about 1.9 CPU-h, about 0.5 h
    wall on 4 cores, against the 8 CPU-h budget.
  - **Smoke.** Two replicates per group through `generate_property_artifacts` (49 cells) and
    through the driver (`--replicates 2 --output <scratch>`): artifacts and manifest written
    outside the repo, expected gate failure at R=2; run cache deleted. Declared study not run.
  - **Validation.** Targeted suites 714 passed, 7 skipped; `test_summary_contract -k
    "conditional or targeting or score"` 289 passed; doctests, ruff, mypy (231 files) clean.
  - **Still open.** Needs Eric's OK: register in `tests/studies/evidence/registry.py`, cell
    descriptions in `tests/studies/evidence/descriptions.py`, an entry in
    `_support_rows.EXEMPT_STUDIES` until the run lands. Also: design review (step 4), runner
    brief (step 5), method-evidence page (step 8), comparator absence artifact; the log-ratio
    risk-difference rows show standardized bias 0.13-0.20 at coverage 0.951-0.961 in the pilot.

- 2026-11-12 03:07Z: Eric typed OK ("OK to register score assessment", thread message cmsg_01SGEzGjUnRawkmyRzYxJfL9DYsTxJgKVdJwcDr7qojEBb) for the three shared-file edits: register score-assessment in tests/studies/evidence/registry.py, add its descriptions to tests/studies/evidence/descriptions.py, add it to _support_rows.EXEMPT_STUDIES. Made at registration.

- **2026-11-12, plan rev 2.2 applied (design-review remediation).** Declared commit **a0b8b3d**
  "Redeclare the score-assessment study under plan rev 2.2", pushed; HEAD equals upstream,
  tree clean. It supersedes 3c00484 as the declaration; its message and the `regenerate.py`
  docstring list every change since 3c00484 (S1).
  - **S2.** `_numerator_score_ratio` (scaled_var over every original numerator) joins the 1e-3
    span bound in the retry's acceptance; span record `reduced`; reason code `reduced_span`
    reads experimental. T18 added (witness draw meets scaled_var, ratio 1.5e-5; mutation that
    keeps one direction from the declared wrong Q is refused by the score test alone and
    accepted when it is skipped). The first 800 pilot draws of both log-ratio groups reproduce
    the committed summaries to CSV rounding: no pilot fit changed. Reduced-span fits in the
    2,400-draw pilots: 6 and 12 at n = 2,000; 4 and 3 at 4,000; all covered by the gates.
  - **S3.** Every calibration group piloted at 2,400 draws (0 failures). paired_2k paired now
    reads 1.019.
  - **Oracle.** `tests/studies/score_assessment_oracle.py/.csv`, 40,000 draws per group, no
    library estimator code. Log-ratio S rd SE ratio 1.023/1.026 at n = 2,000, 1.015/1.013 at
    4,000; analytic bias inside every row's 99% interval (DR rows: theory 0.120/0.113 vs oracle
    0.128/0.121).
  - **B2 n rule.** At 2,000 the pooled pilot S ratio 1.047 +- 0.010 exceeds the oracle 1.026 by
    0.021, inside the 99% interval 0.028, so no stop. With the log-ratio rd rows in their own
    pool (mean 1.044) the family-wise pass at the 50,000 cap is 0.920 (rows 0.951), so the
    calibration rule has no R: both groups moved to n = 4,000 (`single_crr_4k`,
    `paired_crr_4k`; the 2k groups kept as `N_RULE_GROUPS` with their pilot and oracle rows).
    At 4,000 the pilot (1.038 +- 0.011) agrees with the oracle (1.013), excess 0.024 < 0.030.
    Interpretation, flagged: rev 2.2 says "no R gives each row at least 0.90"; each row reaches
    0.90 near R = 30,000 but the family-wise 0.95 fails at every R up to the cap, so the rule's
    R_CAL does not exist and staying was not an option.
  - **Sizing.** R_CAL = 15,200 (family 0.952, each log-ratio rd row 0.978); R_BIAS = 1,600
    (log-ratio DR rows 0.9954 and 0.9983 at their theory bias); R_POWER = 1,000 (power 0.904).
    Cost about 4.1 CPU-h, 1.0 h wall on 4 cores (above rev 2.2's 2.3-3.8 estimate, under 8).
  - **S4.** Narrow finite-sample route declared in `regenerate.py`.
  - **Smoke.** 2 replicates per group through the verdict path (generate, stamp, summarize,
    accounting, correction): 49 cells in 4 families; comparison carries `reduced_fits` and
    `reduced_coverage`. Driver smoke `--replicates 2` wrote all artifacts outside the repo and
    stopped at the expected gate failure; run cache deleted. Declared study not run.
  - **Validation.** Score-assessment design and TMLE tests 112 passed, 7 skipped; importing
    modules plus provenance and targeting-curves 679 passed; support-rows/serialization subset
    460; summary contract subset 289; doctests; `ruff check .`, `ruff format --check .`, mypy
    (231 files) clean.
  - **Still open.** Registry, descriptions and `EXEMPT_STUDIES` edits need Eric's OK (unchanged
    list); short design review of the rev 2.2 changes before the runner brief; method-evidence
    page (now naming a0b8b3d, n = 4,000 on the log-ratio rows, reduced-span counts, N1).

- **2026-11-12, design re-review (`design-review-2.md`, "queue as is") follow-ups.** Declared
  commit is now **804cfea** "Redeclare the score-assessment study: price bias rows at the oracle
  too", pushed; HEAD equals upstream, tree clean. It supersedes a0b8b3d.
  - **Nit R2, adopted.** `priced_bias` = max(theory bias, oracle bias); `R_BIAS` = 2,000 (the
    log-ratio DR rows 0.998 and 0.999; at 1,600 the oracle S row read 0.9895). Design test and
    `regenerate.py` updated. Cost about 4.09 CPU-h, 1.02 h wall on 4 cores.
  - **R1, recorded.** On the log-ratio risk-difference rows the pilot SE ratio exceeds the
    oracle by about 0.024 at n = 2,000 and 0.021 at 4,000 (S single +0.028/+0.015, S paired
    +0.015/+0.034, SB +0.028/+0.014; SEs about 0.015). The oracle's own excess over 1 halves
    with n (S: 0.026 to 0.014); this gap does not, so it is not the best-constant term, perhaps
    a fitted-nuisance effect (about 0.009 of it is the general pilot level of 1.009). The sizing
    reads the pilot, so `R_CAL` prices it. Rev 2.2's "n = 4,000 roughly halves the predicted
    SE-ratio excess" holds for the oracle only. A calibration red on these rows needs a point
    above about 1.055, whose interval excludes the oracle's 1.013, so it reads as a defect
    suspect; `regenerate.py`'s red-cell reading says so. The evidence page must state it.
  - **Runner facts found.** `declared_run.publish_run` copies `ARTIFACT_NAMES`,
    `comparison.csv`, `manifest.json`, `run.log` and comparator failure files, but not the
    property failure files (`property-failures.csv`, `property-failure-accounting.csv`,
    `property-failure-witnesses.parquet`) that the manifest hashes when a property fit fails.
    The pilot had no failure, but the runner brief must check the scratch output for them.
  - **Validation.** Design test 56 passed (plus provenance 194 with it earlier); ruff check,
    ruff format --check, mypy (231 files) clean. Study not run.

- **2026-11-12, plan section 7 step 6: conditional-projection fresh declaration.** Declared
  commit **e958204** "Declare the conditional-projection rerun with the TMLE score assessment",
  pushed on `claude/project-thread-guuuq5`; HEAD equals upstream, tree clean.
  - **Pilot.** `assess_score_2k` (TMLE `assess_score`, no `compare=`) at 2,400 draws on
    `se_ratio_pilot`, 0 failures. Summary written to scratch, its three rows spliced over lines
    32-34 of `conditional_projection_pilot.csv`; `diff` shows only those three lines changed.
    TMLE SE ratios 1.00854, 1.00609, 1.00494 (one-step 1.00829, 1.00585, 1.00456).
  - **Design test.** Pooled family at R_GLM = 4,800: 0.9617 (was 0.962); row-by-row 0.7792
    (was 0.779); spline common ratio 1.00168; family at calibration 0.9964. Test pins 0.9617,
    0.7792 and the three ratios. R_GLM unchanged (pooled >= 0.95).
  - **Budget.** 50.7 CPU-h by the module's model, 3.2 h wall at 16 cores. The TMLE assess fit
    times 0.15 s single-thread here (declared 0.30; obs_4k times 0.19 against its declared
    0.31), so the declared seconds stay.
  - **Docstring.** `tests/canonical/conditional_projection/regenerate.py` names the change, its
    reason (plan 2.4) and the re-read pilot rows; the red-cell reading is unchanged.
  - **Smoke.** Verdict path at 2 replicates per group: 64 cells in 4 families, the three
    `assess_score_2k` cells included, no failure records. Driver `--replicates 2` into scratch
    wrote every artifact and stopped at the expected gate failure; run cache deleted.
  - **Validation.** Design test plus provenance 171 passed; ruff check, ruff format --check,
    mypy (231 files) clean. Study not run; no registry, descriptions or EXEMPT_STUDIES edit.
  - **Still open.** Design review of this declaration (5.2 step 4) before queueing; the
    TRACKER queue row only after every input-moving change has landed.

- **2026-11-12, score-assessment run merged, registered and documented.** Pushed on
  `claude/project-thread-guuuq5`; HEAD **2cc4bd8** equals upstream, tree clean.
  - **Merge.** `6f59118` merges b05e00a (the declared run at 804cfea, base 804cfea). Every
    manifest `sha256` and `study_module_sha256`, and every run.log hash, verifies on the merged
    tree. All 49 cells and the primary pass; 0 failed replicates.
  - **Register** (`41afebd`, Eric's typed OK 2026-11-12 03:07Z). `registered()`, descriptions
    for the primary and all 49 cells, `EXEMPT_STUDIES["score-assessment"]`, T14 reading every
    group's cells from properties.csv, and a design test pinning the described groups to the
    study's. The support tables name only registered, passing groups (T14, 9 groups).
  - **Reduced-span fits.** single_crr_4k 27/15,200 (coverage 1.000/0.963/1.000);
    paired_crr_4k 49/15,200 (S 0.918 each; SB 0.898/0.939/0.959; paired 0.857);
    paired_crr_dr_4k 155/2,000 (S 0.981/0.942/0.974; SB 0.981/0.968/0.974; paired 0.948);
    every other group 0.
  - **Docs** (`2cc4bd8`). New method-evidence/score-assessment.md with R1 and N1, toctree,
    grid row (nine declared limits); conditional-effects.md "What this solves", "Remainders",
    "External scores", "Weights, clusters and missing outcomes", "Refusals", "Status and
    evidence"; index.md, evidence.md, natural-extension (au), user guide compare= example (with
    an `age_score` prelude column), api/results-assessment.md, references.md, one roadmap
    sentence. Conditional-projection evidence page untouched. No roadmap X97 section: the
    roadmap holds open items only (`test_roadmap_layout.py`) and X97 has none.
  - **Checks.** prose: no new gated finding, ledger unchanged after --update. Targeted tests
    5,567 passed (support rows, registry, documentation api/links/prose/examples, roadmap,
    score-assessment design and TMLE, provenance, conditional contrast), summary contract -k
    score 181, method evidence -k "score or grid" 1,336, doc runtime -k conditional 7. ruff
    and mypy (231 files) clean. `nox -s docs` fails only on 361 intersphinx references
    (python, numpy, sklearn inventories blocked by the egress proxy); none from a page here.
  - **Note.** `ScoreAssessment`'s docstring lists the span record without `reduced`; a fix
    needs an effect_curves.py edit, held back under the no-input-change rule.

- **2026-11-12, implementation review 2 fixed** (impl-review-2.md): commits 2e88be5 (code) and c449be6 (docs), HEAD c449be6 equals upstream.
  - **B1.** score-assessment.md: the R1 paragraph now gives the run's 1.004/1.017/1.006 against
    the oracle's 1.015/1.013/1.004 "within about 0.01" (two are above), and says the sizing
    read the pilot so R_CAL prices the excess. The n = 4,000 rationale (page, Limitations row,
    conditional-effects.md Status) now rests on the pilot's 1.047 (oracle term 1.026 plus the
    R1 excess) predicting no R up to 50,000 passes (0.920 at the cap), and says no interval was
    measured at 2,000.
  - **M1.** `heterogeneity_test`'s clustered branch reads the Hotelling law with nu = J - 2:
    T (nu - q + 1)/(nu q) against F(q, nu - q + 1), the t(nu) square at q = 1; refuses q > nu
    (was q > nu + 1). `__str__` and docstrings updated. Tests: the F-reference test rewritten to
    the Hotelling form; refusal at nu = 0 and 1 with q = 2; q = 1 equals the two-sided t(3)
    p-value; size simulation at J = 5, q = 3 over 4,000 null normal-cluster-total draws: new
    reference rejects 0.003 (conservative, nu = J - 2 keeps duality with the t(J - 2)
    intervals; the exact J - 1 reading gives 0.059), the old F(q, J - 2) reading 0.187.
    conditional-effects.md (table row, curve section, new Refusals row) and the user guide no
    longer say chi-square alone.
  - **M2.** Read econml 0.16.0's sdist (`validate/drtester.py`, `score/rscorer.py`).
    `evaluate_blp` fits OLS of the DR pseudo-outcomes on one model's predictions and returns the
    slope, its SE and p-value: classical OLS SE for a binary treatment, HC1 per arm for a
    categorical one (the review's "HC1" holds only for the categorical case). `RScorer.score`
    is a point R-square analogue. The comparator sentence is corrected in score-assessment.md
    (intro and Limitations), validation-grid.md, index.md and evidence.md.
  - **Minors.** "six calibration groups" in three places; bias ranges 0.09-0.13 (calibration
    log-ratio rows), 0.08-0.10 (dr rows), 0.03-0.05 (difference scale), "consistent" for
    "correct"; reduced-span section gives 42/49 (99% CP 0.685-0.957, one-sided p 0.011),
    calls it consistent with under-coverage on a selected subset, and says the gated cells
    include these fits (0.18%, 0.32%, 7.8%) with removal moving a coverage by at most 0.003.
  - **Nits.** `assess_score(compare=5)` raises a `DataError` naming the value (test added);
    the Refusals row reads "a sequence of two or more columns".

- **2026-11-12, conditional-projection rerun registered.** Local run 44a4b6d (3 h 28 min, 16 cores, no relaunch): 3 of 3 primary, 64 of 64 property cells, no failed fit; equivalence.csv byte-identical. Only the assess_score_2k rows moved beyond rounding (coverage identical, SE-ratio endpoints within 0.0003), so these cells cannot tell the TMLE from the one-step. Evidence page regenerated and its score limitation row rewritten (c552e4b). Targeted pytest 7682 passed, 171 skipped; ruff, mypy clean; prose ledger unchanged. PR cleverly-tmle #627.
