# X17 implementation review: per-arm outcome-adaptive C-TMLE intervals

Reviewer scope: branch `agent/beta-x17` at `168f0515` (commits `0a58dc99`, `6f5a7049`, `168f0515`),
worktree `cleverly-tmle-beta-x17`. The review diffs against the merge base `f42c42d1`. That commit is
the local `agent/beta-x15`, which is **not on origin**, so `origin/agent/beta-x15...HEAD` does not
resolve. Inputs: `X17-plan.md` (rev 2 with the orchestrator decisions), `X17-plan-review.md`,
`X17-progress.md`, `AGENT-BRIEF.md`, the repo `CLAUDE.md`, `docs/architecture-invariants.md`, the
preprint extract `_x17_bcvdl.txt`, and the `drtmle` extracts `_x18_*.R`.

## What I ran (all read-only against the repo; nothing edited, committed or pushed)

| probe | result |
| --- | --- |
| `_x17_bitid.py ... compare` (the implementer's 44-subject bit-identity script) | reproduced: 5 differences, all `oat_bootstrap est:*:boot_inferential` (True to False). Every array, point, curve, plug-in SE and status of every shared OAT subject, selector path, TMLE bootstrap and canonical-study replicate is equal |
| the implementer's 9 in-sample mutations (`_x17_mutation_plugin.py`, driven by hand so `_x17_mutations.json` was not overwritten), `-n 0`, per-arm + status + fold-nesting tests | reproduced: all 9 caught (1 to 17 failures each); unmutated 109 passed |
| my 3 mutations of the **cross-fitted** per-arm branch (`_x17r_probe_plugin.py`, monkeypatch only) | **all 3 survive**: 116 passed for each; `cv_swap` also survives every `oat`-selected test in `test_ctmle.py`, `tests/e2e/test_ctmle.py`, `test_multi_arm_collaborative.py`, `test_post_fit_assessment_battery.py`, `test_simulated_confounding.py` (30 passed) |
| provenance import walk (`tests.unit.test_study_provenance._required`) for `ctmle-oat-per-arm` | six required modules missing from `StudyRecord.modules` (finding B1) |
| `test_ctmle_oat_per_arm_study_design.py` | 14 passed |
| `test_documentation_prose.py` | 18 passed |
| `ruff check` / `ruff format --check` on the changed files; `git ls-files --eol` on added files | clean; all `i/lf w/lf` |
| arXiv abs page and Europe PMC (anonymous) | arXiv:1901.05056 has v1 only; Europe PMC has no record of the published article, so no open published text was found |

The worktree was clean (`git status --short` empty) before and after every probe.

---

## Findings

### B1. BLOCKER (pre-run): the study's module list is incomplete, so the post-run fast suite fails

- **Where:** `tests/studies/canonical_ctmle_oat_per_arm.py:153-171` (`modules=`).
- **Evidence:** the static walk that `test_the_manifest_names_every_study_specific_module` uses
  reports these modules as imported, transitively, by the runner and the properties module, and
  absent from `modules`: `tests/conftest.py`, `tests/studies/bounded_cv_laws.py`
  (`GENERATED_DESIGN_REPLICATES`, imported at `ctmle_oat_per_arm_properties.py:47`),
  `tests/studies/canonical_cvtmle.py`, `tests/studies/canonical_properties.py`,
  `tests/studies/canonical_tmle.py`, `tests/studies/fractional_glm.py` (the last four through
  `cvtmle_properties`). Siblings such as `canonical_ctmle_oat.py` and `canonical_cvtmle.py` list
  `tests/conftest.py`. The manifest is written from `modules`, so the first run would publish a
  manifest that fails the fast tier. Once that happens, the only clean exits are a regeneration or a
  ledger row for unchanged bytes.
- **Remediation:** add the six paths to `modules` now, before the run. This changes no result.
  Re-run the walk (`_required(STUDY) - set(STUDY.modules)` must be empty), then push again so the run
  guard sees `HEAD == origin/agent/beta-x17`. The extra entries (`default_band_properties.py`, the
  `evidence/` framework files) are harmless.

### M1. MAJOR: the cross-fitted per-arm construction has no content test, and every cross-fitted study cell rests on it

- **Where:** `src/cleverly/estimators/ctmle.py:1329-1352` (the `if per_arm:` branch of
  `_cross_fit_outcome_adaptive.run_fold`). The tests cover it only through
  `tests/unit/test_ctmle.py::TestOutcomeAdaptiveCrossFitting` (parametrized over designs), the
  status cases `cross_fitted` and `repeats`, and the e2e learner-table test.
- **Evidence:** three monkeypatch mutations of that branch pass every OAT test:
  - `cv_swap`: arm `a`'s binary mechanism fits and predicts on arm `a+1`'s column;
  - `cv_drop_weights`: per-arm `fit_on_rows` gets unit weights;
  - `cv_all_columns`: arm `j` fits on column `j` and predicts on column 0.

  The fold-nesting test compares the fit with a fit on altered validation outcomes, so both sides
  carry the same defect. The status tests read statuses, not values. The nine committed-claim
  mutations all hit the in-sample `cross_fit_predictions` path (`swap_columns`, `drop_weights`,
  `complement_simplex`, `observed_design` and `eif_curve` anchor on
  `_outcome_adaptive_nuisances`). The registered study's `drtmle` pairing is in sample only. So the
  cross-fitted design has no longhand and no comparator. Ten of the study's fitted property families
  are cross-fitted: calibration on both laws, weighted, repeats, generated design, null, power,
  ladder, robustness and the joint band. A swapped-column defect leaves the point consistent through
  double robustness and makes R23 first order. It might show only as a calibration shift, or not at
  all. The plan's mutation table (3.2) lists "feed arm j+1's column to arm j's design" against #1 and
  #3, which are in-sample tests only.
- **Remediation, before the run:**
  - Add a cross-fitted longhand to `test_outcome_adaptive_per_arm.py`. Use a fixed `split_plan`
    with 3 folds on `BINARY_ACTIVE` and `THREE_ARM_ACTIVE`, with weights `0.5 + 1{W1 > 0}`. For
    each fold, refit the `A x W` GLM on the training rows. Build `Qbar_v(a, ·)` on all rows. Fit
    `_irls(logit_basis(Qbar_v(a, train)), 1{A = a}[train])` with the weights; `_irls` needs a weight
    argument. Predict on the validation rows, and assert `nuisance.propensity.values` to `1e-8`.
    Then assert `psi`, the curve and the SE as the in-sample longhand does.
  - Keep the cross-fitted column-swap and weight-drop mutations as in-test controls. A
    `monkeypatch` of `ctmle_module.fit_on_rows` is enough for the weights.

### M2. MAJOR: estimated weights publish an interval on a curve that is not the EIF (deviation 3)

- **Where:** `ctmle.py:833` (`per_arm_design_admits(...) -> super()._inference_status(data)`);
  `tests/unit/test_outcome_adaptive_status.py:223`
  (`test_estimated_weights_take_the_ordinary_tmle_status`);
  `docs/technical-reference/collaborative-tmle.md:296` (row (e)) and `:301` ("any weights").
- **Evidence:**
  - The repo's stated doctrine for estimated weights is in `_inference_status.py:224-235`,
    `drtmle.py:551-583`, `scope-and-refusals.md` (the DRTMLE row) and `weighting.py:650-667`. It says
    that "the argument that an interval conditions on the weights concerns the efficient influence
    curve". The conservativeness claim in `estimand_lines` uses the projection argument for weights
    fitted by maximum likelihood. That argument relies on a regular estimator whose curve is
    `D*(P_w)`.
  - The per-arm curve is Theorem 1's `D(Q_0, G_0(·|Q_0))`. That is not the EIF, and the estimator is
    superefficient, so it is irregular. Under a fitted tilt, the projection `G^w(·|Qbar)` is itself
    taken under a random law. No source read here covers that, which mirrors exactly the "reduced
    regressions of an estimated weight" gap that withholds `DRTMLE`.
  - The plan intended `estimated_weight_plugin` (plan 2.3 and the 2.5 table row 2) and the plan
    review agreed. The implementer found that `super()` cannot return it, because `TMLE` never
    stamps that status. The implementer then kept the plan's code and dropped the plan's intent.
  - No study cell covers estimated weights. The `weighted` cell uses a known `w(W)`.
- **Remediation:**
  - In `CTMLE._inference_status`, when `per_arm_design_admits` is true and
    `data.declares_estimated_weights`, return
    `precedent_status(["estimated_weight_plugin", super()._inference_status(data)])`, as
    `DRTMLE._inference_status` does.
  - Generalize the `estimated_weight_plugin` reason, which today begins "A DR-TMLE fit with a
    guard". It should name both fits: a guarded `DRTMLE` fit and a per-arm `oat` fit. For the
    second, give the reason "the conditioning argument concerns the efficient curve, and the
    per-arm curve is Theorem 1's". Its `reopened_by` stays F5, whose title already covers "other
    refused C-TMLE and DR-TMLE compositions". Update the `weighting.py` `estimand_lines` sentence
    that names only DRTMLE.
  - Replace the test with a withholding test plus a mutation control. Change row (e) and the
    "admitted ... any weights" cell to "fixed weights", and add the case to the `inference.md`
    status-table row.
  - If the orchestrator instead keeps `influence_curve`, the contract must say why the D\*
    objection does not apply to an irregular estimator. It must also say that no cell measures this
    case. The current wording "which conditions on the weights" does neither.

### M3. MAJOR (known open step): the roadmap edit is not done, and "X29" is correct only after merging main

- **Where:** `docs/roadmap.md` (unchanged on the branch). `_inference_status.py:207-209`, `ctmle.py:112,
  732, 810`, `collaborative-tmle.md:302`, `scope-and-refusals.md:63` and
  `test_outcome_adaptive_status.py:15` all name X29.
- **Evidence:**
  - On this branch, `docs/roadmap.md:703` is **"X29. Vector treatments with a continuous
    component"**, and `longitudinal/data.py:399` and `longitudinal-tmle.md:362` cite it. So today the
    user-facing `generated_design_plugin` reason points at the wrong row.
  - `origin/main` renumbered that row to X31 (`roadmap.md:665`) and has no X29. `TRACKER.md:69`
    reserves X29 for this work. `origin/main` is not an ancestor of HEAD.
  - The two `[X29](../roadmap.md)` links have no anchor. The X17 grid row (`roadmap.md:73`) and
    section (`:340`) are still present. F19 (`:1185`, with "X17 builds" at `:1206`) is not narrowed.
- **Remediation:** this is the implementer's recorded remaining step 2. Merge `origin/main` first,
  and confirm that X29 is free and that the verdict letter is (o). Then:
  - add X29;
  - delete the X17 row and section;
  - narrow F19 and its grid row;
  - anchor both links;
  - re-run `grep -rn "x17-outcome-adaptive\|X29" docs src tests`.

  Do this before the run, because the reason text is a status string that the run does not read,
  but the PR must not ship with it pointing elsewhere.

### m1. MINOR: the nine mutation proofs live outside the repo, while two docs claim them as evidence

- **Where:** `evidence.md:311` ("Each of these nine mutations, applied by monkeypatch, fails one of
  these tests") and `collaborative-tmle.md:345`.
- **Evidence:** the runner and the plugin are `cleverly-beta-plans/_x17_mutate.py` and
  `_x17_mutation_plugin.py`, which are never committed. The repo's pattern keeps mutation controls
  in the test files. Examples are `test_clustered_cross_fitted_ltmle.py` ("Each check has a mutation
  control that fails it") and the in-test controls this branch itself adds in
  `test_outcome_adaptive_status.py`. CLAUDE.md asks for each material claim to name its test or
  artifact.
- **Remediation:** commit the cheap ones as in-test controls with `monkeypatch`. The column swap,
  the complement, the shared coefficient, the block-diagonal covariance and the dropped weights each
  fit in a few lines (see the `_x17_mutation_plugin.py` bodies). Alternatively, reword both docs to
  name only the controls that are in the repo.

### m2. MINOR: the shared-design bit-identity is proven locally and gated by nothing in the repo

- **Evidence:** I reproduced the claim (finding table above). But the study artifacts are verified
  from committed CSVs, never refitted, so a later edit to the shared branch would pass the fast
  tier.
- **Remediation:** add a fast test that refits replicate 0 of each `canonical-ctmle-oat` and
  `canonical-multi-arm-ctmle-oat` scenario through the study's own `fit_cleverly`. It should compare
  `estimate`, `std_error` (plug-in) and the interval with the committed rows, at `rtol=1e-10`. Read
  with `float_precision="round_trip"`, and keep the bit-exact form local only, as the CI trap
  requires.

### m3. MINOR: the power cell is sized on the superefficient SD, with no margin if the gain is not realized

- **Where:** `ctmle_oat_per_arm_properties.py` (`POWER_CURVE_SD = 0.9493`, `NULL_N = 1_000`);
  `test_ctmle_oat_per_arm_study_design.py:126`.
- **Evidence:**
  - `design_power(0.1187, 0.9493, 1000) = 0.977`, which passes.
  - At the EIF SD (`0.9493 / sqrt(0.428) = 1.451`) it is **0.735**, below `MINIMUM_POWER = 0.80`.
  - At `n = 2,000` the EIF-SD power is 0.955.
  - The `design_power` docstring says "the efficiency bound's standard error". The study passes a
    smaller, superefficient SD. That is the right asymptotic number. But whether the cell is green
    then depends on cross-fitted superefficiency being realized at `n = 1,000`, which is the very
    quantity the source warns about (Section 4.1).
  - The design test also never ties `POWER_CURVE_SD` or `CURVE_SD` to `design_numbers()`. They are
    bare constants.
- **Remediation (pre-run, allowed because no result has been seen):** either raise the power cell
  to `n = 2,000` so that it clears 0.80 under both SDs, or record in the declaration why the
  superefficient SD is the sizing SD. Either way, assert in the design test that
  `design_numbers(law, 2_000, seed)` reproduces the curve SDs to Monte Carlo tolerance.

### m4. MINOR: a weighted per-arm fit reaches text that calls its curve efficient

- **Where:** `src/cleverly/data/weighting.py:650`.
- **Evidence:** a weighted fit's `summary()` ends with "see result.data.weight_report()" (`base.py:1521`). That
  report prints "Standard errors: influence curve (w / E[w]) * D*(P_w), i.e. the efficient influence
  function". For an admitted weighted per-arm fit this is false (plan 1.3, finding 1.3). Test #15
  (`test_outcome_adaptive_per_arm.py:474`) checks an unweighted fit only.
- **Remediation:** qualify the sentence so that it states the efficient curve for `TMLE` and
  `DRTMLE`, and Theorem 1's curve for a per-arm `oat` fit. Extend #15 to a weighted fit and
  include `result.data.weight_report().summary()`.

### m5. MINOR: the per-arm diagnostics test is a smoke test, despite its docstring

- **Where:** `test_outcome_adaptive_per_arm.py:493`.
- **Evidence:** the docstring says "a consumer that took arm 0 as the complement of arm 1 would
  fail". The body asserts only a finite Brier score, `support.n`, a non-empty truncation curve and a
  non-empty assessment. A consumer that read `1 - g1` for arm 0 passes all four.
- **Remediation:** assert `report.metrics["brier"]` against a hand-computed weighted Brier score
  of `propensity.arm(a)` against `1{A = a}`. Also assert one truncation-curve row against
  `propensity.bounded(bound)` on column `a`.

### m6. MINOR: the R phase has no failure probe, and one R error aborts the whole phase

- **Evidence:** a `stop()` in `fit_arm` becomes a `study_error`, and `study_collect` then refuses
  the phase. That is correct refusal behavior. The Python failure probe covered 2,000 draws per
  cell. The R side was exercised on 1 probe sample per law plus a 2-replicate smoke. The rebuild
  check (`abs(rebuilt / se - 1) > 1e-8`) and `uniroot` on `(-20, 20)` are new failure points.
  `drtmle`'s own non-convergence fallback (`eps = 0`, `_x18_fluctuate.R:49-51`) is consistent with
  the rebuild.
- **Remediation:** before the run, run the R runner on about 100 replicates per law, using 1 to 2
  cores while the other study runs. Record the failure count in `CONFIGURATION["failure_probe"]`.

### m7. MINOR: documentation details

- `docs/references.md:1073` (RM5 audit: "The published article and supplement are open, and this
  audit checked Theorem 1") contradicts `:1091` (X17: "The published article was not reachable").
  Reword the X17 sentence: "was not reachable from this environment during X17; the RM5 audit read
  it, but recorded no page locators". The anonymous checks found arXiv v1 only and no Europe PMC
  record. So citing the published DOI with preprint locators flagged as such
  (`collaborative-tmle.md`, the "source" paragraph) is the right handling of deviation 5.
- `docs/technical-reference/validation-methods.md:1356`:
  - The new per-arm sentence is spliced into a paragraph whose next sentences ("Each mutation moves
    a manual refit ...", "Neither control reads a surface cell") describe the two surface controls
    only. "Neither" is now wrong.
  - The source line runs to about 160 characters.

  Move the per-arm sentence after the surface-control sentences, or into its own paragraph.
- `tests/studies/ctmle_oat_per_arm_properties.py:22`: the module table still says the control is
  "the main-terms GLM". It is the main-terms GLM **without W1**
  (`oat_per_arm_laws.confounder_omitted_outcome`).
- `docs/examples/collaborative-tmle.ipynb`, the evidence table, and
  `tests/canonical/ctmle3_oat/README.md:4`: both cite the outcome-adaptive study as
  `CTMLE(strategy="oat")` or "the outcome-adaptive path". That study now fits
  `oat_design="shared"`. Add "the shared design". The notebook edit is a markdown cell; check the
  execution-stamp test.
- An unlisted deviation: the plan's `root_n_and_efficiency` reported the SE ratio to ordinary
  `TMLE` on the same draws. The implementation drops that fit and compares with the law-level EIF
  SD instead (`X17-progress.md`). That is acceptable as a reported-only quantity. Record it in the
  PR body's deviation list.

### m8. NOTE (no action): the missing-treatment check in the key is unreachable

`per_arm_design_admits` reads `data.has_missing_treatment`, but `missing_treatment_refusal`
(`composite.py:463-467`) refuses every `collaborative_tmle` fit first. The check is harmless and
future-proof. No test or mutation covers it, which is fine while it is unreachable.

---

## Answers to the review questions

### 1. Science

**The per-arm curve is correct (confirm).**

- *Construction.* Theorem 1 (preprint p. 9, steps 1-7 pp. 8-9) regresses `A` on the scalar
  `Qbar_n(W)`, plugs `G_n(·|Qbar_n)` into the ordinary TMLE, and gives the curve
  `D(O | Qbar_0, Q_0W, G_0(·|Qbar_0))`. The per-arm design is exactly that construction for
  `1{A = a}`. The Remark (p. 10) states the ATE route by relabelling. `mean_submodel`'s disjoint
  columns make the `K`-column MLE equal to the `K` scalar MLEs at convergence.
  `test_each_arm_coefficient_is_a_scalar_fluctuation` checks this to 1e-9. The stacked covariance
  is a fixed-dimension stack on the same rows.
- *Exact-law check.* `TestTheCurveIsTheoremOnes` checks the curve row by row on an exact law, with a
  nonzero EIF witness. Both checks fail under the `eif_curve` mutation (reproduced).
- *Selection concern.* "Data-adaptive selection of the covariate sequence per arm" does not arise.
  `oat` has no candidate path, no stopping index and no selector loss. `_selector_only_overrides`
  refuses `selection_folds=`, `candidates=`, `penalty=` and the like under `oat`. The design is
  fixed: each arm's own `Qbar_n(a, W)`. The treatment learner's internal tuning is nuisance
  estimation, which condition (iii) governs.
- *Conditions.*
  - (iii) the learner is consistent for the projection; the study checks the law-level learner
    distance, under 1e-3 everywhere.
  - Positivity of the projection inside `g_bounds`.
  - (v) and (vi): `g` is fitted on the initial `Qbar_n`, as in the paper.
  - The measurability step: `Q*(a, ·)` reads column `a` only.
  - Pointwise, not uniform, validity.
  - The source's own anti-conservative SE warnings, which are quoted.

  The contract states every one, and the declared revert flag is the right guard for the last.
- *Variance.* The in-sample variance is the empirical variance of the reported curve. That is
  consistent under (iv), but it is not the paper's Section 3.1 cross-validated variance. The
  primary in-sample coverage cells are in the revert list, so this is measured.
- *Cross-fitted form.* Appendix D only sketches it ("completely analogous"). Under the generous
  natural-extension policy, the sample-splitting step and the pooled coefficient qualify, and there
  is no fold-local update.
- *Shared design.* Withholding it is right. Appendix D's direct-ATE C-TMLE uses
  `(Qbar_1, Qbar_0)` with one signed coefficient. The package's `K`-column joint fluctuation on a
  multinomial vector design is not that construction, and no read source gives its curve.

**Deviation 3 is not right by the repo's own doctrine.** See M2.

**The `delta=` and `strata=` refusals.** Both have stated reasons (`generated_design_plugin` text,
`scope-and-refusals.md:63`), and both are genuinely unsupported by the current code:

- `delta=`: the per-arm mechanism is fitted on `1{A = a}`, not on the composite `1{A = a, Δ = 1}`,
  so the curve's denominator would be wrong. Withholding is required, not just cautious.
- `strata=`: the stratum estimands need `1{S = s}` measurable in the design. One status per fit
  (`architecture-invariants.md:144`) then withholds the marginal rows too.

Both are natural extensions, and X29 owns them as the orchestrator decided. The refusals are
correct.

### 2. Changed default

- *Callers.* I checked every `strategy="oat"` / `"oat"` site in `src`, `tests`, `docs` and the
  notebooks:
  - the four registered study modules pin `"shared"`;
  - the tests that assert a withholding now pin `"shared"` or were moved to per-arm assertions
    (`test_ctmle_logistic_plugin`, `test_fold_policy_rules`, `test_natural_course_boundary`,
    `test_summary_and_message_accuracy` and the simulated-confounding files still run the default
    and pass, by the implementer's group run);
  - `test_influence_gateaux_multi_collaborative` pins `"shared"` for its IC = EIF assertion.
- *No compatibility code.* There is no alias, no shim and no `__setstate__` work, as the policy
  requires.
- *Docs.* The reader-facing docs that described "every `oat` fit withholds" are updated:
  `collaborative-tmle.md`, `inference.md` (status and band tables), `scope-and-refusals.md`,
  `methods-learners.md`, `index.md`, `validation-grid.md`, both OAT evidence pages, and the
  `ctmle.py` and `methods.py` docstrings. Only the notebook table and the `ctmle3_oat` README
  remain (m7). There is no changelog in the repo, so the docs are where the change is recorded.
- *The `inferential` flip.* It is confined to the stored `BootstrapSummary.inferential` of a shared
  fit. Every published name goes through `bootstrap_column` and `bootstrap_is_diagnostic`
  (`inference/influence.py:215-272`), which require the status to supply inference first, and the
  shared status never does. The bit-identity rerun confirms that nothing else moved. A saved shared
  bootstrap result written before X17 loads with `True`. That is not compatibility work, and it
  publishes nothing different. No doc change is needed beyond the existing "a diagnostic on every
  `oat` fit".

### 3. Study design

- **The control redesign (deviation 1) is legitimate, and it was made before declaration.**
  - With the main-terms GLM, the per-arm design is a function of `W1` only. `W3` is independent of
    `(W1, W2)`, so `E[g_0 | W1, W2] = E[A | W1] = g_n`, and the TMLE bias term
    `E[(g_0 - g_n)/g_n (Q_0 - Q_n)]` vanishes. The plan's control was therefore unbiased by
    construction (`_x17_control_bias.log`: 0.0005).
  - Dropping the confounder `W1` makes `Q_0 - Q_n` read `W1` while the design does not, which
    gives a genuine first-order bias (0.0738 and 0.0773, about 9.5 margins).
  - It does not ease any positive cell. It makes the control meaningful, and the docstring of
    `confounder_omitted_outcome` records why.
  - Small caveat: `CONTROL_BIAS` comes from two `n = 200k` fits, not from a law-level integral.
    That is adequate at this distance from the margin.
- **Power was sized on the exact law in a design test** (`test_the_power_cell_is_sized_from_the_exact_law`).
  But it rests on the superefficient SD; see m3.
- **n = 1,500 is sufficient for the declared cells.** The primary cells have MC SD 0.0077 at
  R = 800. The failure probe (2,000 draws per cell) had 0 failures. The projection range of both
  laws stays inside `(0.01, 0.99)`. The `n_500` ladder rung is the most exposed cell, and it is not
  in the revert list.
- **The witnesses are real.**
  - The design witness #1 is deterministic on the exact law: the per-arm and shared columns differ
    by 0.15, against a 0.05 floor.
  - The point witness #2 (deviation 4) gives `|Δ ate| = 0.0036` against a 1e-3 floor, on a
    deterministic exact law, away from the truth (shift −0.1). It is nonzero. It shows that the two
    code paths give different points under a non-saturated mechanism. The design difference itself
    is carried by #1 and #13, which is the right split.
  - The other witnesses: the curve and EIF differ by more than 1e-3 on the tied rows; the initial
    arm scores have opposite signs; the cross-arm covariance is nonzero; the weights move the ATE by
    more than 1e-4.
- **The R runner's rebuild is sound.**
  - `fluctuateQ1` (`_x18_fluctuate.R:22-66`) moves `logit Qn` along the single covariate `1/g`.
    Iterated fluctuations stay on that 1-D submodel, whose mean is strictly increasing in `eps`. So
    `uniroot` on `mean(Q*) = psi` recovers the TMLE's `Q*` uniquely.
  - Matching `tmle$cov[1,1]` to 1e-8 then validates the family, including `trimLogit`'s 1e-5 trim,
    which is inactive on these laws.
  - The contrasts and `par`/`paf` from the rebuilt curves are the shipped delta-method forms.
  - The refusal path is correct: any `stop()` becomes a `study_error`, and `study_collect` refuses
    the phase.
  - `drtmle`'s lower-only `tolg` against `cleverly`'s two-sided bound is recorded per replicate
    (`rows_at_bound`, `gn_max_abs_diff`), not dropped.
- **The module list is incomplete.** See B1.

### 4. Tests

- The in-sample masks, guards and signs are covered, and all 9 recorded mutations reproduce. The
  status hook, the strata and delta keys and the revert flag have in-test mutation controls.
- The cross-fitted per-arm branch is uncovered (M1).
- The mutation proofs are not in the repo (m1).
- The bit-identity claim is true. I reproduced it, but it is only asserted in the repo (m2).
- The simplex-audit test is a smoke test (m5).

### 5. Docs

- *STE.* The new contract is mostly tables, with short sentences. The prose ledger passes
  (`test_documentation_prose.py`: 18 passed). There is one spliced paragraph (m7).
- *numpydoc.* The new docstrings use `name : type` and document the dataclass fields under
  `Parameters` (`CTMLEOutcomeAdaptiveFit`).
- *Citation.* The published DOI (`10.1214/19-STS735`, *Stat. Sci.* 35(3) 484-495) is cited, with
  preprint locators flagged as such. Given the anonymous checks, that is the correct handling. The
  references entry needs the contradiction fixed (m7).
- *Wording.* No reachable string calls the per-arm curve "efficient", except through the weight
  report (m4).

---

## Verdict

**Approve after fixes; do not start the registered run yet.**

| severity | count | items |
| --- | --- | --- |
| blocker | 1 | B1 |
| major | 3 | M1, M2, M3 |
| minor | 7 | m1 to m7 |
| note | 1 | m8 |

- **Before the run:** fix B1 and M1. Ideally also settle m3 (power sizing) and m6 (R failure
  probe). These are pre-result design changes, so they are allowed, and none of them moves a
  declared margin after a result. Then push again for the run guard.
- **Before the PR:** fix M2 and M3. M3 needs the merge of `origin/main` first, then the roadmap and
  X29 edit. Fix m1, m2, m4, m5 and m7 as well.

The core science is sound. The per-arm design is Theorem 1 applied arm by arm through the paper's
own relabelling Remark, and no selection step is involved. The shared design is correctly withheld,
and the declared revert flag is a proper guard against the source's own SE warnings.
