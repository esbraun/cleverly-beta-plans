# X29 plan review (rev 3, points only)

Reviewer: plan reviewer (Opus, high effort), 2026-10-12. Subject: `X29-plan.md` rev 3.
Context read: `AGENT-BRIEF.md`, `HANDOFF.md` section 2, `X29-plan-review.md` (rev 1 review),
`_x29_plan_rev2.md`, `X17-plan.md` ("Orchestrator decision (study red)"), `X17-red-diagnosis.md`,
`LINEAR-REMAINDER-AUDIT.md`, `_x29_rev3_probe.py`/`.log`. Code at cleverly-tmle main `287a1fb`:
`estimators/ctmle.py`, `composite.py`, `tmle.py`, `_strata.py`, `_nuisance.py`,
`sensitivity/missingness.py`, `_inference_status.py`; `tests/studies/evidence/{registry,schema,
performance,comparison,pairing,properties,property_verdicts,inference,red_cells}.py`,
`tests/studies/canonical_ctmle_oat_per_arm.py`, `ctmle_oat_per_arm_properties.py`,
`tests/canonical/regenerate.py`, the X17 artifacts, `tests/unit/test_ctmle_oat_per_arm_study_design.py`,
`test_natural_course_boundary.py`, `test_arm_indexed_stacked_mar.py`,
`test_refusals_before_the_nuisance_fit.py`; `docs/roadmap.md` X29/F19/F21/F5 and the docs that
name them.

New probe: `_x29_rev3_review_probe.py`, log `_x29_rev3_review_probe.log` (n = 600, binary `Y`,
under a minute). It re-runs the 1.1 table with the status printed and a binary outcome, so the
cross-fitted strata case is not stopped by the continuous-scale rule. It also checks the TMLE
composite route with `strata=`.

## Verdict

The re-scope is right and the keep recommendation is sound: every step is a standard step, no
limit theorem is needed for a consistency claim, no wording promises an interval, and the code
claims of 1.1, 2.2 and 2.5b hold at `287a1fb` (findings 9, 10). The plan's weak part is the
registered study. As written, 3.4 cannot run on the shipped harness. The harness holds one `n` and
one `replicates` per study. It pairs every `(scenario, estimand)` and reads both implementations'
standard errors and coverage. A property cell measures one estimand. No `bias` property family
exists (finding 1, HIGH). The bias cells also lack a control that can fail (finding 2). Condition r
never binds as written (finding 3). Three more MEDIUM items need fixes: the reading rule (finding 4),
the 1.3 consistency argument, whose displayed identity is wrong though its conclusion holds
(finding 5), and the R3 placement, which cannot run before any learner where the plan puts it
(finding 7). Section 0 slightly overstates what X29 buys (finding 6). With the changes below,
rev 3.1 is ready to implement. No finding reopens the points-only decision.

---

## 1. HIGH: the 3.4 study does not fit the shipped harness

**Evidence.**

- **One `n` and one `replicates` per study.** `StudyRecord` has the scalar fields `replicates: int`
  and `n: int` (`tests/studies/evidence/registry.py:131-132`). X17 hit the same limit: its
  `CONFIGURATION["primary_n"]` reads "the plan named 1,000 for the binary law, and the harness holds
  one n per study" (`canonical_ctmle_oat_per_arm.py`). The four 3.4 primaries run at 2,250, 1,500,
  2,000 and 2,000, with R "from condition r" per cell.
- **Every primary estimand is paired.** `comparison.equivalence` groups the rows by
  `["scenario", "estimand"]`, and `_bounds` calls `paired_wide(group, PAIRED_COLUMNS, implementations=(subject, reference))`
  for each group (`comparison.py:268-300`, `:217`). `paired_wide` raises `KeyError("paired columns absent ...")`
  when one implementation has no rows (`pairing.py:54-62`). The `missing_outcome` primary lists
  `ey_obs, par, paf` as "natural course: truth only", and `drtmle` has no natural course (plan 1.5).
  The regeneration therefore stops at the pairing step.
- **The paired verdict and the comparator's truth rows read standard errors.** `PAIRED_COLUMNS = ("estimate", "covered", "inference_estimate", "std_error")`
  (`comparison.py:31`). The verdict needs coverage non-inferiority and calibration excess
  (`comparison_verdict`, `comparison.py:153-200`), and both read the reference's `std_error` and
  `covered`. `independent_performance_tests` also writes truth rows for the reference
  (`performance.py:236-261`). X17's 30 red truth rows include 15 `drtmle-r-oat-per-arm` rows
  (`red_cells.py`, `CLAIMS["F19"]`). Plan 1.5 ("`drtmle`'s SE is recorded as a diagnostic ... no
  verdict reads it") and 3.3 ("Read `tmle$est[1]`; record `tmle$cov[1, 1]` as a diagnostic") are
  therefore wrong for this harness. The R runner must supply a standard error for every paired
  estimand. That includes the contrasts, which X17 rebuilds from the per-arm curves in R, and the
  marginal of the `strata` primary, whose reference SE needs the embedded subset curves plus the mass
  term (rev 1 finding 14). Plan 3.3 computes that marginal "in Python from the R outputs", and no
  harness hook builds reference rows in Python.
- **A property cell measures one estimand.** `PropertyCell.estimand: str`, and `run_cells` passes
  `estimands=(cell.estimand,)` to `CoverageStudy` (`properties.py:186-208`, `:253-263`).
  `bias/missing_outcome_crossfit` lists 8 estimands, `bias/strata_missing` lists 16 (4 estimands at
  the marginal and 3 strata), and `bias/weighted_strata_missing` lists 4. With one cell per estimand
  that is 28 cells and about 28 x R cross-fitted fits, not "3 x R". The budget in 3.4 (2 to 4
  CPU-hours) holds only with a multi-estimand runner, such as X17's `joint_rows`.
- **No `bias` family has a verdict.** `apply_shared_verdicts` sets `summary["passed"] = False` and
  then writes verdicts for named families only (`property_verdicts.py:232-386`). A family named
  `bias` publishes `passed = False` for every cell. The shipped bias-only rule is
  `robustness_verdicts(summary, family=...)` for a `UNION_MODEL_FAMILIES` member: a positive cell
  passes on `bias_equivalent` and an SE ratio inside `UNION_MODEL_SE_BAND = (0.1, 10.0)`
  (`property_verdicts.py:136-229`). X17 uses `robustness_contract` this way. Its positive cell
  passed with standardized bias 0.053 (X17 `properties.csv`).

**Required plan change.**

1. Declare one primary `n` (at least 2,250, which condition g needs) and one primary R.
2. Move `ey_obs`, `par` and `paf` out of the paired primary into property cells. Add an
   in-sample natural-course cell on `missing_outcome`, so the in-sample natural course keeps a
   registered cell.
3. Rewrite 1.5 and 3.3. The pairing reads `std_error` and `covered`. The R runner returns a
   standard error for every paired estimand. That covers each arm mean (`tmle$cov[1, 1]`), each
   contrast (curves rebuilt with the composite design, checked against `tmle$cov` to 1e-8 as X17
   does) and the stratum marginal (embedded subset curves plus the mass term). Compute the marginal
   in the R runner. The smoke compares cleverly's `plugin_std_error` with `drtmle`'s SE to 1e-6.
4. Use `robustness_contract`, with `robustness_verdicts`, for every bias cell. Declare either one
   cell per estimand, with the budget recomputed, or a multi-estimand runner in the X17 `joint_rows`
   pattern. The runner must keep the `stream_seed(..., "property_sample", ...)` streams and the
   `requested_replicates`/`failed_replicates` accounting.
5. Make the design test assert the record's single `n` and `replicates`, the reference coverage of
   every primary estimand, and one estimand per property cell or the runner's row count.

## 2. MEDIUM: the bias cells have no control that can fail

**Evidence.** CLAUDE.md, "Scientific changes", requires a nonzero witness when a component can
vanish. A positive bias cell on a correctly specified outcome passes at any design, because the
point is consistent for every bounded design (1.3 (h)). So the cells cannot show that the rule
detects a broken construction. X17 paired `robustness_contract/outcome_correct` with an
`outcome_wrong` control (`role="control"`, `bias_discriminated`). That control measured
standardized bias 2.26 and passed in the required direction (X17 `properties.csv`). Section 1.3
also states that "with `Qbar_n` inconsistent, the estimator has neither leg", and no X29 cell
tests that statement for the extended construction.

**Required plan change.** Add one `robustness_contract` control on a missing-data law, for example
cross-fitted `strata_missing` with X17's "wrong" outcome learner and the `ate` estimand. Declare its
`bias_discriminated` reading. Compute its population bias in the design test and confirm that it
clears the margin at the declared n and R.

## 3. MEDIUM: condition r never binds as written

**Evidence.** The truth-row bias rule is a Student interval inside plus or minus 0.25 empirical SDs
(`standardized_bias_verdict`, `inference.py:168-194`; `Margins.standardized_bias = 0.25`). For a
cell with true standardized bias d, the pass probability is
`P(|T| <= 0.25 sqrt(R) - t_{0.995, R-1})` with `T ~ nct(R - 1, d sqrt(R))`. Computed here:

| R | d = 0 | d = 0.05 | d = 0.10 |
| --- | --- | --- | --- |
| 300 | 0.917 | 0.803 | 0.501 |
| 500 | 0.997 | 0.970 | 0.777 |
| 800 | 1.000 | 0.999 | 0.950 |
| 1,000 | 1.000 | 1.000 | 0.984 |

For "a bias-free cell" (d = 0), any R of 500 or more gives at least 0.997, so condition r cannot set
R. X17's largest measured |standardized bias| was 0.027 on the primaries and 0.083 on the n = 500
ladder rung (X17 `performance-tests.csv`, `properties.csv`).

**Required plan change.** Declare d before the run, for example d = 0.10, above the largest X17
reading. State r as "pass probability at least 0.90 at true standardized bias d, by the noncentral
t", and compute it in the design test. At d = 0.10, R = 800 gives 0.95. Condition r is computable
from the shipped rule (CONFIRM). It needs only the nonzero d.

## 4. MEDIUM: the reading rule needs a direction band, the comparator rows, and a mechanical check

**Evidence.** The rule routes every truth row that is red only on coverage or the SE ratio to F19
without a diagnosis. The brief's rule ("Reading a red calibration row") calls any red row other
than a finite-sample red a defect suspect. The rule's premise is the X17 term, which makes the
plug-in SE too small: SE ratios 0.76 to 0.92, flat in n (`X17-red-diagnosis.md`). X29 also adds new
curve code: observation factors in the clever covariate and the natural-course curve. A defect
there moves the SE ratio, in either direction, and the rule as written routes that defect to F19.
The paired rows catch it only on the in-sample primaries. The cross-fitted cells have no pairing.
Fast-tier #4 is in-sample, and #1 checks equivalence with a subset fit, not a longhand. The rule
also does not mention the comparator's truth rows, which are red by the same mechanism (finding 1).
Under `reporting`, nothing mechanical stops a red bias row from being published.

**Required plan change.**

- Route a coverage-only red to F19 only when its SE ratio is below 1 (for example, the 99% SE-ratio
  interval's upper end below 1.07 and the point ratio below 1). An SE ratio above 1 is not the X17
  term. It is a defect suspect: diagnose it and re-run under a fresh declaration.
- Name the `drtmle-r-...` truth rows in the rule, as X17's `EXPECTED_RED_TRUTH` does.
- Add a design-test assertion that runs once the artifacts exist. Every red truth row has
  `bias_equivalent` True and meets the direction band. No paired, property or control row is red.
  The test refuses the commit otherwise. This makes "gated in substance" a gate.
- Add a cross-fitted longhand to fast-tier #4: binary with `delta=`, the same fold labels, and the
  plug-in SE to 1e-8. Then the curve of the cross-fitted cells is checked somewhere.

## 5. MEDIUM: the 1.3 consistency argument: the identity is wrong and one condition is missing

**Evidence.** 1.3 states `P_0 D(Q*, G) = P_0[(P(C_a = 1 | W) - G)/G (Qbar_0 - Q*)]`. With
`D(Q, G) = C_a/G (Y - Q) + Q - Psi(Q)`, `P_0 D(Q*, G) = E[P(C_a=1|W)/G (Qbar_0 - Q*)]`. That equals
the displayed term plus `psi_0 - Psi(Q*)`. The exact expansion is
`psi_n - psi_0 = (P_n - P_0) D(Q*_n, G_n) + R_2`, with
`R_2 = P_0[(P(C_a=1|W) - G_n)/G_n (Qbar_0 - Q*_n)]`. Consistency needs both terms to vanish:

- `R_2 -> 0` by Cauchy-Schwarz when `||Q*_n - Qbar_0|| -> 0` and `G_n` is bounded below. The
  clipping (`g_bounds`, `nuisance_bound`) bounds `G_n` below. It is linear in the error, which is
  harmless for consistency (finding 12).
- `(P_n - P_0) D(Q*_n, G_n) -> 0` needs a Glivenko-Cantelli class in sample. It holds with no class
  condition when cross-fitted with bounded functions. The plan does not state this term.
- `Q*_n -> Qbar_0` needs `eps_n -> 0`. That holds for the logistic fluctuation with `G_n` bounded
  below. The admitted one-step and linear variants (2.5b) do not solve `P_n D = 0` exactly. Their
  consistency follows from the plug-in form, not from the score.

The "projection inside its bound" condition is not needed for consistency, because the clipping
bounds the realised factors. It serves parity with `drtmle` and the design-gap witnesses (condition
d). The identification row lists no positivity condition. `P(C_a = 1 | W) > 0` almost surely is
needed for identification and for the transfer of `L2(P(. | C_a = 1))` consistency to `L2(P_0)`. The
design bounds do not imply it, and an instrument can push it toward 0.

No step needs a new limit theorem: a GC or cross-fit condition, the continuous mapping for
`rr`, `or`, `par` and `paf`, a finite partition, and the median of finitely many consistent
repeats (CONFIRM). No wording in 1.3 promises an interval (CONFIRM).

**Required plan change.** Replace the identity with the exact expansion above. Add the
empirical-process condition: GC in sample, automatic when cross-fitted. Say that the one-step and
linear variants are consistent by the plug-in form. Move the factor-bound condition to "parity and
design-gap conditions". Add `P(C_a = 1 | W) > 0` almost surely, and per stratum, to identification.
Label the Benkeser, Cai and van der Laan locators as arXiv:1901.05056v1, as F19 does. The plan says
the source was not re-read in this revision.

## 6. MEDIUM (honesty of section 0): say what X29 buys for points

**Evidence.** By 1.3's own argument, the point is consistent for every bounded design. The shipped
in-sample `strata=` and `delta=` per-arm fits (1.1: pooled design; `g_a(q_a) pi(a, W)`) are
therefore also consistent when `Qbar_n` is. X29 changes their values to the source construction. It
does not repair an inconsistent point. Section 0 does not say so. Other overstatements:

- "Deferring ... gains nothing." Deferring saves the implementation and the study, and leaves
  shipped values unchanged.
- "The X17 run found bias equivalent to zero in every cell." That is complete data without strata.
  It is evidence for the base design, not for steps (g) to (j).
- "four lifted refusals of 1.1." The 1.1 table shows three refusal sites: the cross-fitted `delta=`
  contract, the natural-course method clause, and the missing-treatment collaborative clause.

**Required plan change.** In section 0, state that the gain for points is source fidelity, parity
with `drtmle`, and the lifted refusals, and that the shipped in-sample construction is also
consistent. Replace "gains nothing" with the cost it saves. Name the lifted refusals and count them
correctly. DECISION, recommended: report one more quantity on the primary draws, with no verdict.
It is the RMSE ratio of the new design to the shipped construction, which `design_gap_*` already
refits. That is the only measured statement of what the change buys a points-only user.

## 7. MEDIUM: R3 cannot run "before any learner" where the plan puts it

**Evidence.** Plan 2.6 places R3 "after the fold draw and before any learner, at the top of the
per-arm nuisance build". `CTMLE._nuisances` first calls `self._fit_nuisances(...)`, which fits the
outcome learner and, with `delta=`, the missingness learner. Only then does it call
`_outcome_adaptive_nuisances` (`ctmle.py:1001-1031`). R3 at the top of that build runs after two
learners. 3.1 #12's `never_fit_learners` assertion would fail. Three more gaps sit near this one:

- After the lift, the general `_check_training_support` (`tmle.py:2545-2645`) does not require a
  nonrespondent in each training complement. The per-arm fit still fits the full-`W`
  `P(Delta = 1 | A, W)` for the tilt. The arm-indexed preflight asked for one. A complement with no
  nonrespondent now reaches a single-class learner fit, or a constant-target path the plan does not
  name.
- The Super Learner two-per-class rule (`_super_learner_inner_split_roles`, `tmle.py:2352`) covers
  the whole-sample treatment and response roles only. It does not cover the new per-mask,
  per-stratum factor targets.
- For the scalar `ey_obs` request, `_preflight_training_support` returns early
  (`_is_natural_course`, `tmle.py:2532`). The natural-course preflight asks no arm question for
  two arms. Only R3 then guards the per-arm treatment factor.

**Required plan change.** Run R3 in `CTMLE._nuisances` before `self._fit_nuisances`, as
`_preflight_selection_folds` runs (`ctmle.py:1017-1018`), or in a CTMLE fold-preflight override.
Make R3 also check a nonrespondent per complement for the tilt model, and the two-per-class rule
when the resolved learner is a package Super Learner. Make it cover the scalar natural-course
request. Keep the exception type `ValueError`, which `_strata.py:189-232` raises. The shipped
function already checks the in-sample complement (`complements = [every]`) with its cross-fitting
wording. The DR-TMLE in-sample message must keep that wording bit for bit. The new in-sample
sentence applies to the new families only.

## 8. MEDIUM: tests and mutation controls: witnesses that can fail

| item | evidence | required change |
| --- | --- | --- |
| #5 / #7 and the mutation "read the natural-course `pi` at arm 0" | #5 uses an oracle `Qbar` on an exact law, so `eps = 0` and the point does not depend on the design. That is the CLAUDE.md blind spot. #7 does not say whether its outcome is estimated. The mutation can pass both | #7 uses an estimated outcome, a law where `pi` differs across arms given `q`, and the witness `abs(eps_nc) > 1e-3`. #5's curve check includes the natural-course curve row by row |
| multi-draw tilt (#17) | "gets the plug-in columns" does not check the values. F21 says the branch "needs its own witness" once live (`roadmap.md:1402-1404`) | at `gamma = 0` the multi-draw tilt equals the reported point. At `gamma = ±1` it equals the median over draws of a per-draw longhand, to 1e-10 |
| the constant-target rule (2.1) | no test or mutation | a stratum where every arm-`a` row responds: the factor is 1 and no learner is called. Mutation: fit the learner anyway. It must fail |
| admitted one-step, linear and target-weight variants (2.5b) | #9 checks only that they run | iterative and linear: the score is below 1e-8 (#8). One-step: the point equals a longhand. Target weights: equal to a longhand with weights `C_a/G` |
| the shared predicate `is_per_arm_oat` | 2.2 relies on it at two gates | mutation: the predicate admits `oat_design="shared"`. #12 must fail |
| shipped tests X29 inverts | `test_natural_course_boundary.py:151-160` pins `CTMLE(strategy="oat")` (per-arm by default) to the variant refusal. The `ctmle` row of `test_arm_indexed_stacked_mar.py:129` uses the default strategy (`greedy`) and stays | list the shipped tests to edit in step 5. Re-target the natural-course case to `oat_design="shared"` and a selector, and keep the per-arm case as an admitted run |
| #10 cross-fitted weights | duplication is exact in sample only, because folds change with duplicated rows | state that #10 is in sample. The cross-fitted weighted claim rests on the weighted bias cell |

## 9. CONFIRM: the 1.1 table and the refusal control flow

- The review probe confirms each row of 1.1 at `287a1fb`. In-sample and cross-fitted `strata=`
  run with `generated_design_plugin`. In-sample `delta=` runs, with `nuisance.missingness` of shape
  `(600, 2)`, the full-`W` model. The tilt runs. Cross-fitted `delta=` meets the arm-indexed
  C-TMLE clause. `ey_obs` with `delta=` meets the method clause. `treatment_delta=` meets the
  collaborative clause on both designs. The rev 3 probe printed no status, and this probe adds it.
  The shipped TMLE composite route admits `strata=` in sample (`influence_curve`). So 1.3's
  "`treatment_delta=` with or without `strata=`" has a route.
- `missing_treatment_refusal` (`composite.py:433-518`): the collaborative clause returns before the
  method gate, and the method gate returns before the `cross_fit` (F21) clause and the
  `_UNIDENTIFIED_TARGETS` clause. 2.2's two-part change (skip the clause and pass the gate through
  one predicate) is what reaches the F21 and target sentences. The `known_treatment`, `randomized`,
  intermediate, incremental, policies and learned-rule clauses are reached first or are refused
  earlier by CTMLE. The order is right.
- `_resolve_natural_course_contract` (`tmle.py:2134-2207`): replacing only the
  `_assessment_method != "tmle"` clause (`:2161`) keeps every other clause for the per-arm fit:
  repeats, pooled, `cv_evaluation`, `split_plan`, logistic, iterative, target weights, bootstrap,
  cross-fitted weights and `id=`, intermediate, and the binary-outcome and `q_bounds` clauses. 2.4's
  statement of the cross-fitted natural course is right.
- 2.5b lists all 14 clauses of `_resolve_arm_indexed_missing_contract` (`tmle.py:2035-2132`). The
  general scale rule `_refuse_unbounded_cross_fitted_scale` runs in `_resolve_estimands_for_data`
  (`tmle.py:1857`) for every estimator, so the scale protection stays. `_on_arm_indexed_stacked_surface`
  has three call sites, `:2045`, `:2223` and `:2532`. All three are refusal or preflight sites, so
  returning `False` changes no estimate. Of the dropped clauses, only the preflight content matters
  for points (finding 7). Weights, repeats (median of consistent points), target weights and
  bootstrap (diagnostic framing) are sound for a points claim.
- Locator nits. `_on_arm_indexed_stacked_surface` (`:2021`) is a `TMLE` method, so X29 adds a
  `CTMLE` override. `CTMLE._inference_status` is `ctmle.py:802-854`. Every other locator in 1.1,
  2.1, 2.2 and 2.5b reads as the plan says.

## 10. LOW: wording of R1 and 2.7

- R1 says the shared design has "no collaborative score for the composite indicator". The shared
  design selects nothing. Its gap is the F19 shared-design item and no composite derivation. Write:
  "The C-TMLE selector strategies have no collaborative score for the composite indicator (F5), and
  the shared outcome-adaptive design has no composite construction (F19)."
- 2.7 "applies ... Theorem 1, to each arm, inside each baseline stratum ..." reads as if the
  theorem's conclusion applied. Write "applies the construction of ... Theorem 1".

## 11. LOW: docs and roadmap steps 9 and 10 miss five places

A grep of main for X29, `treatment_delta` with `CTMLE`, and the multi-draw branch finds:

| place | stale text after X29 | add to |
| --- | --- | --- |
| `roadmap.md:1363-1365` (F21 opening) | "Keep fold-targeted and repeated-split missing-outcome fits refused ... the arm-indexed means and contrasts refuse both variants". A per-arm cross-fitted `delta=` fit with `repeats > 1` is admitted for points | step 10 |
| `roadmap.md:1402-1404` (F21) | "No admitted fit reaches the multi-draw branch of `missingness_tilt`" is false once Q4 admits repeats | step 10, with the #17 witness of finding 8 |
| `roadmap.md:1400` (F21 follow-up table, strata row) | rev 1 finding 15: one sentence that per-arm `CTMLE` ships stacked arm targets, PAR and PAF with strata for points | step 10 |
| `dr-tmle/supported-estimands.md:211` | "a missing treatment with `CTMLE` \| no collaborative score ..." | step 9 |
| `technical-reference/index.md:34` | the evidence column for collaborative TMLE does not name the per-arm studies | step 9 (one cell) |

Step 9 already covers `collaborative-tmle.md:306`, `natural-extension-verdicts.md:46` (its
objection cell already quotes Appendix C), `outcome-adaptive-per-arm-c-tmle.md:244`,
`inference.md:105`, `scope-and-refusals.md:50`, `cv-tmle.md` and `point-treatment-tmle.md`. Step 10
covers `roadmap.md:184`, `:401-445`, `:1386` and F5 (`:1448-1460`). Two more requirements: the new
evidence section must say that its coverage and SE columns read `plugin_std_error`, as X17's page
does. Its heading must be level 2 or 3, because `myst_heading_anchors = 3`.

## 12. CONFIRM: the linear-remainder statement (1.6)

The per-arm design fits its mechanism on the estimated index `Qbar_n(a, W)`, so `R24` is linear in
`Qbar_n - Qbar_0` (`X17-red-diagnosis.md`; `LINEAR-REMAINDER-AUDIT.md:55`, which covers the per-arm
design as a subset of the shared one). The brief requires withholding, and every X29 fit withholds
(2.3, #9 with the flag monkeypatched). The consistency claim does not need a second-order
remainder: `R_2` is O(error) times a bounded factor and vanishes under `L2` consistency (finding 5).
No detecting cell is required, because no interval ships. Every primary runs on a non-H1 law with
an estimated index anyway, so the coverage readings show the term.

## 13. LOW: 3.5 baselines and budget

- 3.5: X29 changes two shared `tmle.py` hooks and `_fit_nuisances`. Add the stacked MAR studies
  that run through them: `canonical-mar-arm-indexed-cvtmle`, `canonical-mar-natural-course`,
  `canonical-mar-natural-course-cvtmle` and `canonical-mar-attributable`. One Python replicate each
  is enough.
- R budget: 3 strata x 2 arms + 2 + 3 + 2 = 13 `drtmle` calls per replicate. At R = 800 to 1,000 and
  0.2 to 0.5 s per call, that is 0.6 to 1.8 CPU-hours, not "about 1". The Python budget depends on
  finding 1(4). Time the multi-estimand runner in the smoke.

## 14. DECISION: add a consistency ladder?

The contract claims consistency, which is a limit statement. 3.4 measures bias at one n per
configuration. X17's ladder (`root_n_and_efficiency`, n = 500/2,000/8,000; `root_n_rate empirical_sd`
slope -0.52, interval [-0.558, -0.484], passed) covers complete data only. **Recommended:** add a
three-rung ladder on cross-fitted `strata_missing`, `ate`, at about R = 500. Publish the
`empirical_sd` rate row as evidence, not as a rate claim. Each rung's coverage reading routes to
F19 by the finding 4 rule, as X17's rungs did. The cost is about 1 CPU-hour. The alternative is to
state on the evidence page that consistency is argued (1.3) and that the study measures bias at the
declared n.

---

## Summary of required changes (for rev 3.1)

| # | sev | change |
| --- | --- | --- |
| 1 | HIGH | one primary n and R; natural course out of the paired primary, with an in-sample natural-course cell; the R runner supplies SEs for every paired estimand (contrasts, stratum marginal); correct 1.5 and 3.3; bias cells use `robustness_contract`; one estimand per cell or a multi-estimand runner; budget recomputed; design-test assertions |
| 2 | MEDIUM | an outcome-wrong `robustness_contract` control on a missing-data law, with its bias computed beforehand |
| 3 | MEDIUM | condition r at a declared nonzero standardized bias (for example 0.10), noncentral t; R about 800 |
| 4 | MEDIUM | route only SE-short coverage reds to F19 (direction band); name the comparator truth rows; a post-run design-test gate on red rows; a cross-fitted longhand in #4 |
| 5 | MEDIUM | 1.3: the exact expansion, the empirical-process condition, plug-in consistency for one-step and linear, positivity `P(C_a=1\|W) > 0`, the factor-bound condition recast; preprint locator labels |
| 6 | MEDIUM | section 0: the shipped in-sample construction is also consistent; X29 buys fidelity, parity and the lifted refusals; correct "gains nothing" and the refusal count; DECISION: report the RMSE ratio to the shipped construction |
| 7 | MEDIUM | R3 before `_fit_nuisances`; a nonrespondent per complement; the SL two-per-class rule; the scalar natural course; keep the DR-TMLE message and `ValueError` |
| 8 | MEDIUM | #7 with an estimated outcome and an `eps_nc` witness; #5 natural-course curve; multi-draw tilt longhand; constant-target test and mutation; checks of the admitted variants; predicate mutation; list the shipped tests to invert; #10 in sample |
| 9 | CONFIRM | 1.1 table, refusal control flow, natural-course hook, the 14 clauses of 2.5b; locator nits |
| 10 | LOW | R1 reason for the shared design; 2.7 "the construction of Theorem 1" |
| 11 | LOW | docs: F21 opening, F21 multi-draw paragraph, F21 strata row, `dr-tmle/supported-estimands.md:211`, `index.md:34`, diagnostic labels, heading level |
| 12 | CONFIRM | 1.6 linear-remainder statement |
| 13 | LOW | 3.5 adds the stacked MAR studies; the R budget is 0.6 to 1.8 CPU-hours |
| 14 | DECISION | consistency ladder (recommended) or an explicit "argued, not measured" sentence |
