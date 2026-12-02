# X130 Part B: implementation and study design review B1

Reviewer: independent implementation and study design review (Opus), 2026-12-02.
Subject: cleverly-tmle branch `claude/project-thread-vt4nh2-b`, 7 commits on main `d816db67`
(`80c2305ef` to `29cf4682c`), against `plan-B.md` rev B3 and `guide/studies.md`.

## Verdict

**Fix first.** The library code is sound: F1 and F2 are correct, Part A's draws are unchanged, the
coverage and balance statistics match the plan, and R-B1 to R-B10 match the plan's texts word for
word. But the branch turns the fast suite red (B1). One T6 mutation control was weakened without
being reported (M1). One shipped structure has no test (M2). The gated ladder rules were sized on
pilots of a different density learner (M3). The study is not registered, so its declared run
cannot start (M4). All of these are small fixes. After them, and after the minors below, the branch
is merge-ready once the study runs.

Counts: **1 B, 4 M, 10 m, 7 N.**

### What was run (about 30 CPU-minutes)

- `pytest -n 2 tests/unit/test_learner_assessment_dose.py tests/unit/test_learner_assessment_dose_design.py`:
  114 passed in 148 s (230 CPU-s; T6c alone takes 116 s, inside the 1,500 s group budget).
- `tests/unit/test_learner_assessment.py`, h1 (`test_point_vector_treatment.py::test_h1_...`),
  `test_method_evidence.py::TestDeclaredRules`, `test_docs_map.py`, `test_study_provenance.py`,
  `test_documentation_runtime.py -k "not notebook"`: 462 passed. Two failures came from the
  environment, not this branch. `methods-learners.md:666` imports torch, which is not installed;
  the new dose example at line 567 runs before it and passed. The second is the
  `discharge-to-readmission` notebook semantics.
- `test_method_evidence.py::TestPropertyDifferential::test_the_differential_lists_every_committed_study`:
  **fails, caused by this branch** (B1).
- `test_test_tiers.py::test_a_module_that_imports_study_code_declares_its_tier` fails on
  `test_ep_hte3_*`. Both modules are on main (`2d5b4b498`), so this failure predates the branch
  and this branch does not cause it.
- Probes in `/tmp/claude-0/b-impl-review/`:
  - `probe_seed.py`: main's `_TrainingShare._rows` and the branch's give the same pinned digest
    `574bf2e1...`, and are equal on 300 random arm-coded draws (continuous, binary, grouped,
    share 1). The root-seed split with 7 entries starts with the old 5-entry split.
  - `probe_g5.py`: G5' arithmetic on a real dose ladder gives scaled `rho` = top `rho` / 0.8 exactly.
  - `probe_order.py`: the order of the share fits inside `fit_mixed_density`.
  - `probe_time.py`: per-fit timings for the budget.

## Correctness checks that passed

- **F1, unit thinning.** `units` reaches only a fit that names it (`accepts_units`, through
  `_qualified` to a pipeline's final step; T4 witnesses this). Every dose fit passes global row
  indices: `fit_conditional_density` passes `rows[source]`, and `fit_mixed_density`,
  `evaluate_joint_density` and `_mixed_factor` each pass `np.arange(n)`. `fit_mask` keeps the
  global indices, so `keys[u]` depends only on `(seed, u)`, and the atom fit, the hazard fit, every
  fold and every factor keep the same global set K. Padding follows the declared rule. Arm-coded
  fits never pass `units`. On the classifier route and on clustered fits, `groups` takes
  precedence, which is the plan's rule (but see m5).
- **F2, forwarding.** `__getattr__` forwards only `FORWARDED_DECLARATIONS` and avoids recursion
  through `__dict__`. The wrapper sits inside the screen. The T2 mutations (an empty forwarding
  list) change the estimate.
- **Part A unchanged for arm-coded fits:** the draw digest and the seed split above. The one
  deliberate change is that drift movement gains `treatment_observation` and `intermediate`, as
  the plan says. There is one more: see m4 (`checks="all"`).
- **Coverage test.** It regresses on the full adjustment set, plus, on a vector, every categorical
  component and the earlier doses. The basis is an intercept, 4-column splines and indicators,
  with fallbacks at `n/20`. S is computed with an orthonormal projection. The null uses 199
  uniform draws. The tie-broken p-value is `(1 + #> + V #=)/(M+1)`. Local `T(x0)` is evaluated at
  the 10/50/90 PC1 rows, Bonferroni-adjusted, and never flags. Clustered fits use one row per
  cluster. Mixed densities use the randomized PIT at atoms. A vector is Bonferroni-adjusted over
  its factors. The restricted-fit sentence is present. `_density_checks.py:400-460`, plan 2.2.
- **Balance.** Tanh of the standardized dose and covariates, centred indicators, and over 10
  columns the PCs, with loadings from the left side. Treatment-component columns are read at
  `d_c` on the right (T5's `_balance_inputs` witness covers the wiring; T7(i) covers the pure
  function). Means are taken on `component_rows`. The sandwich uses rows or cluster sums with
  `k/(k-1)`. The critical value is `t_{k-1}(1 - 0.025/m)`. The Hill index uses `q = ceil(sqrt(k))`
  over cluster sums or component rows and warns below 2.5. The edge cases follow the plan.
- **Refusal texts R-B1 to R-B10** match plan 1.4 exactly. That includes R-B2's alternative and
  roadmap, R-B6's `{clusters}`, and R-B9's `the <mode> refit is refused by the estimator:
  <message>`. R-B9 is checked after the outcome-scale refusal, and `plan_only` reports it.
- **Laws and truths.** psi = 1.60025 and psi_C = 1.53875 recomputed by hand. The oracle CDF and
  ratio use variance 1.25 on D1-C, because `u` is not in W. The design test reproduces both truths.
- **Seeds.** `SEED 20271321`, `RESAMPLING_SEED 20271322` and `PASSPROB_SEED 20271323` appear
  nowhere else under `tests/`. Families and pipelines use labelled `stream_seed` streams. The smoke
  stream is disjoint (tested).
- **Rules.** G5/G6/G9 count two-sided rejections with `rho > 1` only. C1/C2/C4 are read as
  "fails `detects`". The level ranges are the binomial 99% ranges (tested). G5' arithmetic is
  exact (probe).
- **Budget.** The implementer's smoke (`/tmp/claude-0/lad-smoke/timings.csv`) and my per-fit
  timings agree. Q-ok and Q-ok-C take about 1.1 s per fit, Q-ins and Q-slow about 0.3 s, and
  Q-slow at n=4000 about 2.4 s. That puts the ladder at about 19 CPU-h, drift about 5.5,
  the direct simulations about 5, and the rest about 1: **about 30 to 35 CPU-h** on an unloaded
  core. The plan's 64 assumed the pre-study's contended 131 s per 120 refits.

## Judgement of the reported deviations

| # | deviation | judgement |
| --- | --- | --- |
| 1 | Q-ok's hazard uses covariate-only pairwise products | Accepted: plan 5.2 says "pairwise `W` terms". But the pilots did not use it (M3). |
| 2 | T6c uses a pairwise learner | Accepted in principle. T6c's `PolynomialFeatures(2)` over the whole `[W, bins]` design is not the study's `hazard_learner`; align them (folded into M1). |
| 3 | T6a's mutation at n = 2 | Accepted. The first assertion calls `dc.tie_broken_pvalue` and fails if the library falls back to `>=`, so the control can fail. |
| 4 | T7f with 300 data sets; T7g reads the `1` moment against the Monte Carlo spread | Accepted. T7g's comparison against the spread is stronger than the plan's ratio of sandwiches. |
| 5 | T8 declares `q_bounds` | Accepted. Without it the outcome-scale refusal fires first, and that is a different refusal. |
| 6 | h1 declares `diagnostics.learners` as differing | Accepted. The explicit comparison below it covers every value except `unit_thinned_share_fits`, which is bounded (`>=`). |
| 7 | pass-probability seed 20271323 | Accepted. 20261202 is `canonical_learned_weighted_tmle`'s resampling seed, and a change of about 1e-4 is immaterial. |
| 8 | Q-ok-M's drift refits are not in the budget | Accepted. About 16,000 refits at about 0.1 s each, roughly 0.5 CPU-h; add them to the brief (m6). |
| 9 | ladder label matching | Accepted. "0.201" against 0.2005 is within 1e-3; the 0.7 label is exact. |
| 10 | plotting-matrix entry unchanged | Accepted. The plot named `learners` is the Super Learner weights plot (`plotting/_diagnostics.py:963`), not `diagnostics.learners()`, so plan T1's expectation was wrong. |
| 11 | Zhao's reference marked as pending a first-hand read | **Not accepted.** `sources.md` [L11] (line 126) records a first-hand read. Fix the docs (m3). |
| 12 | Part A's `learner_assessment` raises IndexError on empty `estimates` | Accepted as out of scope (m10). |

## Findings

### B1. The branch turns the fast suite red: the property differential does not list the new uncommitted module

Evidence. `tests/unit/test_method_evidence.py` now lists
`tests.studies.learner_assessment_dose_properties` in `UNCOMMITTED_MODULES` (diff, line 5374).
`tests/canonical/property_differential.py:109-115` `SYNTHETIC_MODULES` does not list it. As a
result, `TestPropertyDifferential::test_the_differential_lists_every_committed_study` fails at
line 5507 with "Extra items in the left set: 'tests.studies.learner_assessment_dose_properties'".
The fast suite is the handoff gate (CLAUDE.md).

Fix. Add the module to `SYNTHETIC_MODULES`. Then run the differential for it
(`test_the_differential_runs_every_perturbation`) and give the module a `DIFFERENTIAL_BUDGET` /
`differential_cells()` if its 13,000-key synthetic rows exceed the differential's cost. Rerun
`test_method_evidence.py -k "Differential or DeclaredRules"`.

### M1. T6c's mutation (regression restricted to `W_g`) was weakened to a linear basis, which is not the study's C2 and was not reported

Evidence. `test_t6c_...` uses `restricted(x) = [1, x without W2]`, a linear basis. The study's
C2 (`_learner_assessment_dose_cells.restricted_basis`) uses the default spline basis on `W_g`.
The plan's mutation is "the regression restricted to the declared `W_g`". A linear basis on `W_g`
has less power than the spline basis on `W_g`, so the assertion `narrow <= _upper_99(60)` (7 of
60) is easier to pass than the plan's control. Review B1's `cov.py` probe measured the
`W_g`-only regression rejecting Q-drop in 5 of 40 (0.125) and a Q-ok-like density in 9 of 40.
At those rates a spline `W_g` basis would exceed 7 of 60 about half the time. So the mutation
appears to have been chosen so that it passes. T6c's learner (`PolynomialFeatures(2)` over
`[W, bins]`) is also not Q-drop's `hazard_learner`.

Fix. Make the Theorem 1 witness exact rather than learned. Build the true law given the reduction
(`A | W_g ~ N(mu_g, 1.25)` on D1 without W2) as the PIT, and feed it to `dc.coverage_test` over
60 seeds or more. Assert three things. The full-W default basis rejects in at least 0.9. The
default spline basis on `W_g` (the study's `restricted_basis`) and the intercept basis each lie
within their 99% binomial range of 5%. These hold exactly by Theorem 1 and the exact null, and
are not approximations. Keep one learned case through `learners()` with `laws.hazard_learner` on
`treatment_covariates`, asserting only the full basis's rate. If a learned mutation is wanted,
assert separation (the Clopper-Pearson intervals apart) rather than a 5% ceiling.

### M2. "Dose + intermediate, per level" ships with no test; the T2 and T8 intermediate cases are arm-coded

Evidence. Plan 1.3 ships "dose + intermediate, per level | all | yes | as the route", and T2
requires "a dose fit at each intermediate level". The T2 case "intermediate level" and the T8
movement case both use `kind("cde")`, which is `fit_cde`, an arm-coded `TMLE` with
`intermediate="Z"` read at `Z = 0` only (`_capability_sweep_support.py:237-248`). No test fits a
continuous dose with `intermediate=`. That leaves share-1 exactness, unit thinning, route
invariance and the coverage/balance readings unwitnessed on that structure.

Fix. Add a scalar-dose `Shift` fit with a binary intermediate, cross-fitted and in sample. Run T2's
share-1 exactness and route assertion at both levels (`result[0.0]`, `result[1.0]`). Add T8's
`intermediate` movement on it, and a T1 `learners(checks=None)` run on one level.

### M3. The pilots behind the G5/G6/G9 gate decision (and the G2/G4 probes) used a different treatment learner from the declared pipelines

Evidence.
- Every ladder pilot and the pre-study fitted `treatment_learner=LogisticRegression(max_iter=2000)`,
  a plain logistic hazard on `[W, bins]`:
  - `b-pilot/prestudy/prestudy.py:72`;
  - `b-pilot/review2/lp.py:59`;
  - `b-pilot/ladderpilot.py:55`.
- The G2 coverage probe used the same (`b-pilot/cov.py:37`, `LogisticRegression(max_iter=3000)`).
- The pre-study's Super Learner also differs: `ExtraTrees(random_state=0)`, and the polynomial
  without a scaler.
- The declared pipelines use `hazard_learner`: pairwise products of W, `StandardScaler`,
  `LogisticRegression(C=100)` (`_learner_assessment_dose_laws.py`).
- Plan 5.3 says the pre-study ran "the declared Super Learner Q-ok". It matched the outcome, not
  the density. The true D1 hazard depends on `W3 B1`, which the plain logistic cannot represent
  and the pairwise one can. So the density, the ratio and hence the TMLE SE differ between the
  pilot pipeline and the declared one.
- The 0.90 gate rule in plan 5.3, and the "pipeline not changed after the pre-study" promise,
  therefore rest on a pipeline that is not the one declared. The separation is large (Q-ins about
  0.5 against Q-ok about 0.04), so the gates very likely stand. They are still unmeasured on the
  declared pipelines.

Fix. Before the declaration commit, choose one of two options and record the choice in the plan.

- (a) Run a short confirmation on the declared pipelines and recompute `passprob.py` with the
  confirmation pooled or alone, keeping the 0.90 rule fixed. About 1 CPU-h at the measured rates.
  Use a seed stream disjoint from the declared one: about 40 data sets each of Q-ok and Q-ok-C,
  20 of Q-ins and Q-ins-C, and 20 of Q-ok-M and Q-ins-M at the 0.7 rung.
- (b) State in plan 5.5 and in the design test's `PILOTS` docstring that the pilots used a plain
  logistic hazard, and have the next design review accept the transfer explicitly.

Option (a) is cheap and removes the question.

### M4. Registration readiness: the study cannot start its declared run

Evidence. `tests/studies/evidence/registry.py` and `descriptions.py` have no entry for
`learner_assessment_dose`. Part A's study has one (`registry.py:837`, `:941`). `regenerate.py`'s
own docstring says to register STUDY before the declared run, and `declared_run.run` regenerates
"one registered study". The record's `document=` page does not exist yet. The record and the
plan disagree on the failure bound:

- the record has `failure_bound={"cleverly-learner-assessment": 0.01}`;
- the plan and the properties module have `FAILURE_BOUND = 0`.

The record copies Part A's primary bound, which is consistent with Part A, but the brief should
say which bound governs which phase.

Fix. Add the registry and descriptions entries, a stub evidence page in Part A's pattern with
"declared, not run", and the implementation-grid and technical-reference index rows that
registration requires, all in the declaration commit, before the smoke and the brief. Then rerun
the provenance and method-evidence tests. Update the budget in plan 5.4 and the brief to about
30 to 35 CPU-h, and say which machine measured it (see the budget check above). That moves the
cloud plan to two or three shards.

### m1. T4's mutation witness is vacuous, and its padding test checks only one fold's atom fit

Evidence. `probe_order.py` shows the share fits run in the order atom fold 0, atom fold 1,
hazard fold 0, hazard fold 1 (`[(2, 150), (2, 150), (2, 120), (2, 120)]`).

- `test_t4_atom_and_hazard_fits_keep_the_same_units` takes `seen[0]` and `seen[1]` as the atom
  and hazard fits. Both are atom fits, of disjoint 2-fold training sets, so
  `smallest(atom) & hazard_units` is empty, and the "mutation" `!= smallest(hazard_units)` always
  holds.
- In `test_t4_an_atom_fit_with_no_kept_atom_unit_is_padded`, `padded[::2]` selects atom fold 0
  and hazard fold 0, so atom fold 1 is never checked.

The exact-K assertion still guards the property.

Fix. Pair `seen[k]` with `seen[k + n_folds]`, or tag fits by target classes, so the mutation
compares an atom fit and the hazard fit of one fold. Select atom fits by `len(np.unique(y)) > 2`
or by position `< n_folds`.

### m2. The randomized-PIT test uses a hand-built MixedDensity; no test reads a fitted MixedDensity through `learners()`

Evidence. T6d builds `MixedDensity((0.0,), p, ConditionalDensity(...))` by hand, with the atom
outside the continuous support. The plan asks for "a real `MixedDensity` fitted with the true
law's oracle learner and a 30% atom". The `mixed_pit` path on a fitted object is not exercised
anywhere through `learners(checks=("density",))`. That path covers `atom_probabilities` when
every row can be an atom, `atom_of`, and an atom at the edge of the continuous support (a cap).
T1's `mtp/atoms/density` runs calibration only.

Fix. Add a cross-fitted scalar fit with `dose_atoms=[cap]` and `Shift(..., cap=cap)` on a law
whose atom mass is about 30%. Assert that the density check runs, and that the KS test of the
recorded PIT over pooled seeds, or of a large-n oracle-learner fit, is uniform. Keep the V = 1/2
and no-atom-mass mutations.

### m3. Doc statements that disagree with the code or the sources

1. `docs/references.md:2474` says "a first-hand read of arXiv 2102.10473v6 is pending". The read
   is recorded first-hand in `sources.md` [L11] (line 126). Delete the clause.
2. `validation-methods.md` ("The dose checks") says "The share refits of `drift`, `swaps` and the
   ladder draw whole units". Only drift uses `_TrainingShare`; the swaps refit on full data and the
   ladder subsamples through `refute`. Say "drift's share refits".
3. `nuisance-learners.md` says "the density, atom and cell-model fits draw whole units, each kept
   with probability f, so every fit of one refit keeps or drops a unit alike". On a clustered fit
   `groups` wins, and each fit draws `ceil(f G)` clusters independently. The classifier route also
   draws by group. Add the exception (see m5).
4. `user-guide/assessment.md` says the report "adds one yes/no model per observed level of the
   categorical column after the first". `nuisance._cell_reports` reports every cell. A probe on
   `vector_fit()` gives `['treatment_cell[F=0]', 'treatment_cell[F=1]', 'outcome']`. For a binary
   `F` the two reports are complementary and both enter the calibration Bonferroni family. Either
   drop the first cell when there are two cells, or fix the sentence.
5. `scope-and-refusals.md` says `tests/unit/test_learner_assessment.py` pins the refusal texts.
   R-B2's pin is in `test_learner_assessment_dose.py`. Name both.

### m4. `checks="all"` now adds refused dose rows to arm-coded and classifier-route assessments

Evidence. `ALL_CHECKS = (*DEFAULT_CHECKS, *DOSE_CHECKS, "subsample")`, so `checks="all"` on an
arm-coded fit returns two R-B8 rows, and on a classifier-route fit an R-B4 row. Plan R-B8 says
"requested by name"; the user guide says `"all"` "adds the expensive one". This changes Part A's
output for `"all"`.

Fix. Make `"all"` mean `DEFAULT_CHECKS + _dose_checks_apply(result) + ("subsample",)`, and keep
R-B8 and R-B4 for explicit names. Add a one-line test on `multi_arm`.

### m5. Clustered dose fits lose the cross-part consistency that the Bernoulli thinning was adopted for

Evidence. `_TrainingShare._rows` draws `groups` first, using Part A's `rng.choice(levels,
ceil(share G))` on each fit's own cluster set. So on a clustered mixed-density fit, the atom fit
and the hazard fit (which sees only off-atom clusters), and each fold, keep independently drawn
cluster sets. That is the inconsistency review B1 m3 removed for unclustered fits. It is
plan-sanctioned ("groups first"), but the docs claim consistency, and the drift detail line is
correctly suppressed on such fits, which shows the gap is known.

Fix. Preferred: when both `groups` and `units` reach the wrapper, thin by Bernoulli on the
cluster codes (`keys[cluster]`). This is consistent across parts and folds, and arm-coded fits
are unaffected because they never pass `units`. Otherwise, document the exception (m3.3).

### m6. Budget bookkeeping

Evidence. The design test pins fit counts (296,000) but no CPU-hours. Plan 5.4 still says 64 ± 32.
Q-ok-M's `observation_readings` refits the base fit a second time and runs drift (up to 80
refits) plus the overfit gap on each of 200 ladder data sets. That is about 0.5 CPU-h and is not
in the table.

Fix. Record the measured rates and the about 30 to 35 CPU-h total in the plan and the brief, with
the extra drift. Optionally reuse the ladder's base fit in `observation_readings`.

### m7. The ladder's resampling seed reuses the fit seed

Evidence. `_learner_assessment_dose_cells.ladder_sample` calls `refute(..., random_state=seed)`
with the same integer that seeded the draw and the fit (`laws.fit(..., seed)`, which drives the
folds). `guide/studies.md` asks for distinct named streams.

Fix. Pass `tool_seed(LADDER_FAMILY, pipeline, index)` as the ladder's `random_state`. It already
exists and is used for Q-ok-M's extras.

### m8. T6a's level test never runs the default spline basis

Evidence. With n = 120 and 3 continuous columns, the spline basis needs 13 columns, which exceeds
120/20 = 6. So every T6a seed runs the linear fallback. The exactness of the null does not depend
on the basis, but a construction error in the spline path, or in its `transform` at the local
points, has no level witness in the fast tier.

Fix. Use n ≥ 260 for T6a (13 × 20), or add a 500-seed block at n = 300 asserting the 99% range.

### m9. Two of the plan's derivations are not restated in `validation-methods.md`

Evidence. Plan section 0 says each derivation "is restated in `validation-methods.md` with its
conditions". The balance section omits two of them:

- the absolute-continuity condition `g^{d_c} << g`;
- the reduced-ratio analogue of Theorem 1, that a ratio fitted on `W_g` balances every function
  of `(A, W_g)` exactly. That analogue is why `X` is the full adjustment set.

The randomized-PIT uniformity is stated without its argument.

Fix. Add two sentences to the balance section and one to the PIT paragraph.

### m10. Part A bug (deviation 12): `learner_assessment` raises IndexError on a fit with empty `estimates`

Evidence. `aliases = list(result.estimates); estimand = aliases[0]` in
`_learner_assessment.learner_assessment`.

Fix. Not Part B's scope. Open a roadmap or fix item: raise a `ValueError` (or a refusal) that
names the empty fit. Do not fix it silently in this PR without a test.

### N1. docs_impact

`python -m tests.docs_impact --worktree` lists six MISSING pages:
`development/pull-requests.md`, `development/testing-strategy.md`, `technical-reference/cv-tmle.md`,
`technical-reference/point-treatment-tmle.md`, `user-guide/estimands.md` and
`user-guide/policies.md`. The PR body needs either an edit or a waiver for each.
`policies.md` could usefully point to the dose learner checks.

### N2. Duplicate cross moments with two continuous doses

With two continuous doses, `balance_columns` emits both `t(A1)*t(A2)` and `t(A2)*t(A1)`. They are
the same function, which inflates `m` and makes the test slightly conservative. Deduplicate by
the unordered pair.

### N3. R-B7's implementation_gap is text only

R-B7 is declared `IMPLEMENTATION_GAP`, roadmap X130, but `LearnerCheck` records only
`status="refused"` and the text. The docs table's "(`implementation_gap`)" is not
machine-readable. Either carry a reason on the check or drop the label from the docs.

### N4. The PIT picture and the test use different randomizations

`_density_check` calls `_pit_of` twice, once for the picture and once for the test. On a mixed
density, the histogram and the test therefore use different randomized PITs. Compute it once.

### N5. T1 runs only the calibration check

T1 runs `learners(checks=("calibration",))` on the five kinds. Running `plan_only=True` with
`checks=None` would also show which dose checks attach to each kind, at no cost.

### N6. T9's correct-model witness is weaker than the plan's

T9 asserts `|slope - 1| < 0.5` for the correct cell model, where the plan says "not flagged". The
assertion is acceptable as it stands; the reason the plan's form was not used should be noted in
the test.

### N7. The `k/(k-1)` factor is applied on unclustered rows

The `k/(k-1)` factor is applied on unclustered rows too. The effect is negligible, but the docs
say "with the `k/(k-1)` factor" generally, so code and docs agree. No change is needed beyond
noting it.

## Study design checklist (`guide/studies.md`)

| item | status |
| --- | --- |
| laws and truths | Correct; recomputed by hand and in the design test. |
| each control can show its failure | C1 to C6 are wired as gated-to-fail, and the design test's `test_each_rule_fails_on_its_defect` shows each rule can fail. In the fast tier, T6c's mutation is weakened (M1). |
| cell sizes and replications | As the plan: 200 per separation or ladder pipeline, 1,000 per oracle cell, 2,000 per direct simulation. |
| per-rule and family pass probabilities | Recomputed from the declared pilots (G1/G7 0.993, G8 0.9998, C6 0.993, G5/G6/G9 ≥ 0.999, product about 0.979), but the G5/G6/G9 pilots used a different hazard (M3). |
| seeds and streams | Distinct and labelled; the smoke stream is disjoint. The ladder seed reuses the fit seed (m7). |
| budget | About 30 to 35 CPU-h measured; the plan still says 64 (M4, m6). |
| registration readiness | Not registered (M4). The differential listing breaks the fast suite (B1). |
| tiers and docs_map | `learner_assessment_dose_design` is in `ONCE`. The dose unit module imports no study code. `_density_checks.py` is in the learner-assessment docs_map area. The `test_ep_hte3_*` tier failure is on main, not here. |
