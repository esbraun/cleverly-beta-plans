# P1 plan, PR 2: the CDE projection, a log-ratio EP learner, and projection evidence (rev 3)

Row P1 of cleverly-tmle `docs/roadmap.md` ("P1. EP learner compositions", lines 1642-1680 at
`1c64e423`). This file plans PR 2 in full: parts (a), (e) and (g2) of `rows/P1/plan.md` 1.4. It is
self-contained. Where it cites `plan.md` it names the section, and where the two disagree for PR 2,
this file wins. PR 1 (registered 2026-11-18, `projection-compositions`) is the base it builds on.

Every code anchor is `file:line` at cleverly-tmle `origin/main` `1c64e423`, checked in a worktree
of that commit. Anchors on the PR 1 branch (`claude/project-thread-p7j75p`) say so. "EPL" is van der
Laan, Carone and Luedtke, arXiv:2402.01972v2 (`rows/P1/sources.md`). "CCK" is Chernozhukov,
Chetverikov and Kato (2013), *Annals of Statistics* 41(6):2786-2819, the multiplier bootstrap of the
shipped band (`docs/references.md`). "The projection" is the shipped
`ConditionalContrast(..., model=basis)` fitted by `method="tmle"`: `cate_projection[term]` (rows
`T49`) and `log_crr_projection[term]` (rows `T50`).

Decisions in force, not reopened here: everything in `plan.md`'s header and revs 2 to 2.2; Eric's
choice of R = 12,000 with the point-reading fallback for `learned-rule-ep-declared` (2026-11-20);
the theory rule of `docs/architecture-invariants.md:33-52` ("Theory and comparators").

**Dependency.** The `calibration_replicates` NaN defect (rev 1 section 3.4) is now a separate Fix
row that lands before PR 2. Every sizing figure below was computed with that fix applied (a NaN
node pass read as 0), in `scratchpad/p1pr2/rev2_sizing.py`.

## Revision 2

Independent review `rows/P1/plan-pr2-review.md` (verdict REVISE: 4 blocking, 12 should-fix, 11
nits). Coordinator decisions of 2026-11-20 are marked "(C)". Every changed number was recomputed
for this revision; the script is named in the section that quotes it.

| finding | change | where |
| --- | --- | --- |
| B1 | the "selection" control is split in two (C). (i) **plug-in stratum**: the targeted contrast averaged over the `Z = z` rows, read on `cde_4k` intercepts (-0.71 / +0.65 SD). (ii) **covariate selection**: the TMLE with `1{Z = z}` dropped, read on `cde_dr_4k` at the declared wrong `Qbar` (TMLE limit -3.70 / +2.99 SD). The 4.1 witness uses the discrete variant at a wrong `Qbar` (displacement 0.013 to 0.035) | 2.1, 4.1, 5.3 |
| B2 | X53 (`tmle.py:3818-3857`) added to the refusals that stay (C). `cde_missing_4k` and `T49.intermediate.missing` dropped and listed as follow-ups; the in-sample missing-outcome CDE projection reads experimental, owner P1 | 1.1, 1.4, 1.6, 5.2, 8 |
| B3 | every `isinstance(..., ConditionalContrast)` site in `study.py` and every `_pseudo_outcomes` caller enumerated, each unwrapped or refused, each with a test (C). New refusal `CDE_CURVE_TOOLS_REFUSAL` for `curve.diagnostics`, `assess_score`, `targeting_curve` | 1.5, 3.1, 4.1 |
| B4 | the primary is sized by `primary_replicates` (C): 2,400 at pilot coverage 0.94 to 0.95; `coverage_floor_pass_probability` at 0.93 is 0.755 at 1,000 and 0.996 at 2,400 | 5.2, 5.4 |
| S1 | 1.2 (e) gives the doubled weights as `w Q*_t` and `w Q*_r`. Parent `plan.md` 1.4 (e) has the same slip; fix it there when PR 2 merges | 1.2 |
| S2 | sizing by the study-wide rule over each study's declared arms, one `tau` across them, as the code does (C). Per-arm fallback at `0.95^(1/13)` deleted. Score arms split into a risk arm and a calibration arm per configuration, so no arm mixes parameter kinds | 5.0, 5.4, 6.4 |
| S3 | a reading for pilot ratios above the band is declared (C) | 5.5, 6.4 |
| S4 | the point-reading fallback states its family target: the product over every calibration row of the study at its pilot ratio at least 0.95 (C); needs Eric's OK before the pilot | 5.0, 11.1 |
| S5 | the `q_z`-omitted control quotes the TMLE limit (+3.14 / -3.06 SD intercepts), not the one-step. The 4.1 observed-`Z` witness asserts `(0.3523, -0.3864)`, not the total-effect value | 4.1, 5.1, 5.3 |
| S6 | `1/pi` gets a fast-tier mutation on the discrete law (the study has no missing-outcome cell after B2) | 2.1, 4.1 |
| S7 | every composition R7-int's deletion makes reachable is listed with a test and a label or a refusal | 1.6 |
| S8 | seam: pairs kept together through `groups`, early stopping noted, bridge on a `Linear` sieve with a tight solver, class 1 read through `classes_`, R-ep-learner-api placed at `study.py:6708-6716` | 3.2, 4.2 |
| S9 | `few_clusters` reuses `FEW_CLUSTER_THRESHOLD = 40` (`_inference_status.py:94`); `SCORE_LIMITS` names the measured 800 clusters of 5; the clustered red-cell reading is removed | 2.3, 3.4, 5B |
| S10 | `SCORE_COMPOSITIONS_MEASURED` keyed by `((scale, outcome, mechanism), code)`; log-ratio compositions stay experimental | 3.4 |
| S11 | docs table adds the method-evidence pages, the validation grid, `scope-and-refusals.md`, the user guide by path, and the tests that pin deleted texts | 9 |
| S12 | cost figures labelled unsmoked and rebuilt from committed seconds; a 20-replicate smoke of each new group is required before sizing (C) | 5.6, 5B.5 |
| N1 | anchors corrected: `study.py:3118-3125`, `targeting.py:547`, `:932`, `base.py:1629`, plot `FAMILIES` `:393`, `EXPECTED` `:462`; the `submodel.py:1334-1337` docstring claim removed | throughout |
| N2 | R-ep-int's reason restated; adding it to `effect_modification_ep_refusal` covers `EPEstimator.check` (`ep.py:1361`) | 1.5 |
| N3 | largest residual at z = 1 is 0.364 | 4.1 |
| N4 | CDE band grid stated: `linspace(-0.8, 0.8, 5)` | 5.1 |
| N5 | the total-effect control reads intercepts only (slopes 0.30 / 0.58 SD) | 5.3 |
| N6 | remainder written as the shipped R2 form; the per-factor expansion has cross terms | 2.1 |
| N7 | rev 1 3.4, section 10 step 1 and 11.11 dropped | 10, 11 |
| N8 | `StudyRecord.modules` lists the test-side modules and adds `estimators/tmle.py`, `estimators/_nuisance.py` | 5.0, 5B |
| N9 | the 4.1 wrong `Qbar` is arm-specific (`+0.125 W` on arm 1 only) | 4.1 |
| N10 | 2.1 names the stacked CV-TMLE base of the cross-fitted projection | 2.1 |
| N11 | test that a modifier equal to the intermediate column refuses (`effect_modification.py:348-353`) | 4.1 |
| 11.4 | clip the log-ratio learner's probability to `[min_i p_i, max_i p_i]` (C) | 3.2 |
| 11.8 | `not_cross_fitted` means the ATE fit is in sample (`effect_curves.py:980`, `:1058`); `assess_insample_2k` lifts it (C) | 2.3, 5B |
| 11.9 | score assessment becomes its own study, `score-assessment-compositions`, sized separately (C) | 5B |

## Revision 3

Review 2 (`rows/P1/plan-pr2-review.md`, "Review 2": APPROVE WITH CHANGES, 0 blocking, 5 should-fix,
3 nits) and the coordinator's answers of 2026-11-20 to rev 2's questions 2 to 7, marked "(C)".
Changed numbers were recomputed in `scratchpad/p1pr2/rev3.py`.

| finding | change | where |
| --- | --- | --- |
| R1 | strata with an intermediate is refused (C, answer 2): a pre-fit refusal `R-int-strata` in `_refuse_conditional_contrast` (`study.py:4494-4518`), `IMPLEMENTATION_GAP`, P1, with a test and a docs row; the strata threading of rev 2's 3.1 step 9 is dropped | 1.4, 1.5, 1.6, 3.1, 4.1, 9 |
| R2 | the engine guards are `CapabilityError` refusals, not assertions: `CDE_CURVE_TOOLS_REFUSAL` at the top of the public `score_assessment` (`effect_curves.py:1668`) and of the shared engine `solve_pooled` (`_pooled_targeting.py:186`), which every score-assessment and targeting-curve path calls. On main, `score_assessment(result[0.0], data, ...)` already builds the total-effect pseudo-outcome on a CDE fit; that pre-existing defect gets its own early commit and test | 1.5, 3.1, 4.1, 10 |
| R3 | the score study gets a cheap primary: the paired row of `assess_weighted_2k`, R = 2,400 by `primary_replicates` (about 0.1 CPU-h). Reason: every registered study declares primary scenarios, `StudyRecord.scenarios` has no default (`registry.py:133`), and its readers (`evidence/seeds.py:29`, `schema.py:177`, `claims.py:501`, `:595`) are keyed by it, so an empty mapping is an untested path; the primary costs less than proving that path (C, answer 6) | 5B.2, 5B.4, 5B.5 |
| R4 | the clustered `row_se_control` is gated on the S risk-difference and S calibration-slope rows, with power by `calibration_control_probability`; a pilot precondition keeps the law strong enough for it | 5B.2 |
| R5 | the fallback's precondition is symmetric: an arm whose pilot 99% interval excludes 1 on either side is diagnosed first, and only points within [0.97, 1.03] with no defect found are absorbed | 5.0, 5.5 |
| N1 | repeats test: the reported point equals the repeat rule applied to the per-repeat fits (under cross-fitting the repeats draw different partitions) | 1.6 |
| N2 | the total-effect control has its own group, `cde_total_4k`, on its own stream | 5.2, 5.3 |
| N3 | section 11 records answers 2 to 7; 1.6, 3.1 and 5B.4 match them. Question 1 stays open for Eric | 1.6, 3.1, 5B.4, 11 |
| answer 3 (C) | P1 owns R-ep-int, R-int-strata, `CDE_CURVE_TOOLS_REFUSAL` and the experimental compositions until PR 4, then F42 | 1.5, 1.6 |
| answer 4 (C) | the pseudo-outcome tools are refused now, with a follow-up row for threading `1{Z = z}/q_z` into `_pseudo_outcomes` | 1.6, 3.1 |
| answers 5, 7 (C) | in-sample CDE and pooled projections experimental, owner P1; the missing-outcome follow-up waits under P1 | 1.6 |

## 0. Sources read

| source | what this plan takes from it |
| --- | --- |
| `src/cleverly/estimators/direct_effect.py:1-297` | the CDE functional `Psi_{a,z} = E[Qbar(a, z, W)]`, its efficient influence curve, identification assumptions 1 to 5, the remainder R2 (`:176-186`), binary `Z` only |
| `src/cleverly/estimators/direct_effect.py:326-379` | `clever_covariate_inputs` (the intermediate density and the selection `1{Z = z}`) and `targeted_rows` |
| `src/cleverly/estimators/_nuisance.py:2858-2864` | the observed prediction of a CDE fit is `Qbar(A, Z_i, W)` at the observed `Z` (the reason for B1) |
| `src/cleverly/estimators/tmle.py:505-525`, `:3818-3857` | the stacked missing-outcome contract excludes an intermediate; X53 refuses a cross-fitted CDE with missing outcomes |
| `docs/technical-reference/conditional-effects.md:22-105, 137-322` | projection notation, the band section, the EP section, external scores |
| `docs/technical-reference/point-treatment-tmle.md:105-` | the shipped CDE section; its R `tmle` 2.1.1 comparator (`index.md:24`) |
| EPL Sec 3.2 and Sec 7.1 (`rows/P1/sources.md`) | the log-CRR final stage is a weighted logistic regression of `Q*_t/(Q*_t + Q*_r)` with weight `w(Q*_t + Q*_r)`; learners named for the CRR stage; theorems only for ERM over a convex class |
| CCK Theorem 3.1 and Corollary 3.1 | the max-t multiplier critical value over a finite set of linear functionals of an asymptotically linear vector |
| `tests/studies/repeated_sizing.py` | `calibration_replicates`, `heterogeneity_bound` (`:469-514`, one spread over all groups), `primary_replicates` (`:592-672`), `joint_band_pass_probability`, `coverage_floor_pass_probability`, `MAXIMUM_REPLICATES = 50,000` |
| `tests/studies/evidence/simultaneous.py` | the `simultaneous_coverage` family: `label__simultaneous_band` in `[0.92, 0.98]`, `label__pointwise_joint_control` upper end below 0.95 |
| `tests/studies/score_assessment_pilot.csv` | prior SE ratios and seconds of the shipped score-assessment groups |
| `src/cleverly/_inference_status.py:84-94` | `FEW_CLUSTER_THRESHOLD = 40` and its `t(J-2)` reference |
| `guide/studies.md`, `guide/science.md` | sizing, red cells, the `pilot_2` precedent, natural extensions, the linear-remainder check |
| `rows/P1/pilot-diagnosis.md`; `learned-rule-ep-declared` pilot (branch commits `cebd9c72`, `bac27692`; `learned_rule_ep_declared.py:85-108` on the PR 1 branch) | the lessons in section 6 |

## 1. Scope

### 1.1 What PR 2 ships

| part | what changes | label after PR 2 |
| --- | --- | --- |
| (a) | `ControlledDirectEffect(intermediate=z, contrast=ConditionalContrast(..., model=basis))` fits the CDE projection at `z` in {0, 1}, both scales | cross-fitted, stacked, per-arm, complete outcome: measured (`projection-evidence`). Every other reachable composition: experimental with an owner, or refused (1.6) |
| (e) | `EPMethod(final_learner=...)` on the log-ratio scale, through the doubled-data weighted log loss | experimental (EPL Sec 7.1; `plan.md` (g3)) |
| (g2), projection | `projection-evidence`: the simultaneous band on `T49`, `T50`, `T49.clustered`, `T49.repeats`; the pooled outcome regression | measured where a cell is registered |
| (g2), score | `score-assessment-compositions`: weights, clusters (at least 40), missing outcomes, a pair of a multi-arm treatment, an in-sample ATE fit | measured where a cell is registered |

### 1.2 PR 2 in one paragraph each

**(a).** The shipped CDE TMLE shares its nuisances over both levels (`estimators/tmle.py:1898-1919`)
and the shipped projection builds its clever covariate from `c_a(V)` times the mechanism inverse
(`fluctuation/submodel.py:795-882` divides by `g pi pz` and multiplies the observed covariate by
the selection). What is missing is a contrast type, a refusal to delete, the intermediate value
threaded through three call sites, and an explicit decision at every site that tests for a
`ConditionalContrast` or rebuilds a pseudo-outcome (3.1). The study adds two CDE cells per scale
and four controls.

**(e).** `ep.final_stage` (`estimators/ep.py:367-417`) fits the log-ratio stage by
`logistic_newton(design, share, w * total)` (`:414-416`) with no learner seam. The seam expands each
row into two, labelled 1 and 0 with weights `w Q*_t` and `w Q*_r` (that is, `w T p` and
`w T (1 - p)` with `T = Q*_t + Q*_r`), and fits any classifier that accepts `sample_weight`. The
curve value is the logit of the classifier's class-1 probability. No study: the label stays
experimental for a reason no study can lift.

**(g2).** Two studies. `projection-evidence` registers the band and the pooled regression that
`_support_rows.py:3425-3449` holds experimental, beside the CDE cells. `score-assessment-compositions`
registers the configurations `effect_curves.py:968-984` holds experimental. Both are designed after
the lesson of section 6: few calibration arms, each holding one parameter kind.

### 1.3 Refusals lifted

| key | anchor | text today | why it lifts |
| --- | --- | --- | --- |
| R7-int, "an intermediate" | `effect_modification.py:66-69` (gap), `:123-124` (data branch), `:76` (alternative) | "the controlled direct effect fixes an intermediate variable, and the projection's clever covariate with the intermediate mechanism and its study cell are not built." | both pieces ship (3.1, 5A). The key, the branch and the `_COMPOSITION_ALTERNATIVE` entry are deleted |
| `EP_FINAL_LEARNER_RATIO_REFUSAL` | `study.py:3128-3134`, raised at `:6711-6716` | "The log-ratio final stage is a weighted logistic regression with fractional targets (arXiv:2402.01972v2, Section 3.2), and no seam passes that loss to a declared learner." | the seam ships (3.2). Constant and branch deleted; `EP_FINAL_LEARNER_PROJECTION_REFUSAL` (`:3118-3125`) keeps its branch |
| the `ControlledDirectEffect.contrast` type check | `study.py:3027`, `:3033-3039` | "ControlledDirectEffect(contrast=...) takes a typed arm contrast: ATE(), ATT(), ATC(), RiskRatio(), or OddsRatio()" | `ConditionalContrast` joins the annotation and the check |
| the submodel docstring claim | `fluctuation/submodel.py:1256-1258` | "a conditional contrast refuses an intermediate before any learner" | rewritten to say what the code then does |

### 1.4 Refusals that stay, and why

| refusal | anchor | why it stays |
| --- | --- | --- |
| X53: cross-fitting with missing outcomes and an intermediate | `tmle.py:3818-3857` ("No audited result covers controlled-direct-effect targets under cross-fitting with missing outcomes"); `_is_stacked_arm_indexed` `:505-525` | lifting it needs the stacked CV-TMLE derivation for the CDE with `Delta`, which X53 owns; not a natural-extension step of this PR |
| F33: a missing treatment with an intermediate | `estimators/composite.py:579-587`, `:664-672` | the composite indicator reduction has no CDE derivation (`plan.md` 1.4 (a)) |
| X63: a non-binary intermediate | `study.py:5002-5003` ("the evidenced binary intermediate must be fixed at 0 or 1") | the CDE base is derived and evidenced for binary `Z` only |
| X28: fold-evaluated strata with an intermediate | `estimators/_strata.py:610-614` | a refusal of the strata route, out of P1 |
| `EP_FINAL_LEARNER_PROJECTION_REFUSAL` | `study.py:3118-3125` | a learner and a basis are two final stages; unchanged |
| `EP_MISSING_TREATMENT_REFUSAL`, `EP_STRATA_REFUSAL` | `effect_modification.py:129-151` | owned by PR 1's EP decisions |
| "a design with intermediate= must identify ControlledDirectEffect explicitly" | `study.py:5026-5030` | a bare `ConditionalContrast` on an intermediate design is ambiguous between a total and a controlled effect |
| the modifier-is-not-an-adjustment-column refusal | `effect_modification.py:348-353` | the intermediate is not an adjustment column, so `V` cannot contain `Z`; a test pins it (N11) |
| score reasons `reduced_span`, and `few_clusters` (new) | `effect_curves.py:968-984` | see 2.3 |

### 1.5 New refusals

| key | where | reason, roadmap | text | alternative |
| --- | --- | --- | --- | --- |
| R-ep-int | `effect_modification_ep_refusal` (`effect_modification.py:154-169`), which `EPEstimator.check` (`ep.py:1361`) already calls | `IMPLEMENTATION_GAP`, P1 (PR 4 then F42, 11.3) | "The EP curve's debiasing step has no clever covariate with the intermediate mechanism, so it does not estimate a controlled direct effect." | "Fit the projection: ControlledDirectEffect(intermediate=z, contrast=ConditionalContrast(..., model=basis))." |
| R-int-strata | `_refuse_conditional_contrast` (`study.py:4494-4518`), when `data.has_strata and data.has_intermediate`, before any learner | `IMPLEMENTATION_GAP`, P1 (PR 4 then F42) | "Strata and an intermediate are not combined for a conditional contrast: the stratified projection's clever covariate with the intermediate mechanism has no exact-law test and no study cell." | "Fit the CDE projection without strata=, or fit the stratified projection of the total effect." |
| `CDE_CURVE_TOOLS_REFUSAL` | `CurveDiagnostics` construction (`effect_curves.py:710-718`); `assess_score` (`study.py:5686`) and `targeting_curve` (`study.py:5859`) for their clear text; and in the engines, where a direct call arrives: the top of the public `score_assessment` (`effect_curves.py:1668`) and of `solve_pooled` (`_pooled_targeting.py:186`), the shared targeting engine of both scales of score assessment (`effect_curves.py:1426`, `:1500`) and of the targeting curve (`targeting_curves.py:1245`). Each when `data.has_intermediate`, before any learner | `IMPLEMENTATION_GAP`, P1 (PR 4 then F42); follow-up row for threading | "The held-out curve checks, the score assessment and the targeting curve build pseudo-outcomes without the intermediate's selection 1{Z = z} and density q_z, so on a controlled direct effect they would check a different estimand." | "Read the projection's coefficients and band; these tools run on a total-effect projection." |
| R-ep-learner-api | the log-ratio branch at `study.py:6708-6716`, where the deleted ratio refusal sat; it runs before any learner | `INVALID_DECLARATION`, no roadmap | "A log-ratio final learner must be a classifier with predict_proba whose fit accepts sample_weight: the final stage is a weighted log loss on two labels." | "Pass a classifier such as LogisticRegression or HistGradientBoostingClassifier, or leave final_learner=None." |

Why each is needed. Without R-ep-int, `method="ep"` with an intermediate fails an
`assert isinstance(estimand, ConditionalContrast)` at `study.py:6185` or `:6699`, or past it
`TMLEResultSet.single` (`base.py:1923-1930`): an error, not a refusal that says what is missing.
Without `CDE_CURVE_TOOLS_REFUSAL`, `curve.diagnostics` on a CDE projection would report checks of
`Delta 1{A = a}/(g pi)(Y - Q_a) + Q_a` (`effect_curves.py:1286-1329`), a pseudo-outcome of the total
effect, the silent approximation `CLAUDE.md` forbids. That path is already open on main, before
PR 2: the public `score_assessment` takes a fit directly and nothing in `effect_curves.py`,
`_pooled_targeting.py` or `_curve_assessment.py` tests `has_intermediate`, so
`score_assessment(result[0.0], data, ...)` on a CDE fit builds the total-effect pseudo-outcome
today. The engine refusal fixes that defect, in its own early commit (10). Without R-int-strata,
deleting R7-int's data branch (`effect_modification.py:123-124`), which is what stops strata with
an intermediate today, would open a stratified CDE path with no test. Without R-ep-learner-api,
`learners/_fitting.py:221-265` warns and fits unweighted, which on the doubled data fits a different
loss. `EPMethod.__post_init__` cannot hold R-ep-learner-api because it does not know the scale (S8).

### 1.6 Compositions R7-int's deletion makes reachable

Roadmap P1's acceptance asks for "a registered study for each composition that ships"
(`docs/roadmap.md:1674-1676`). As PR 1 did for the cross-fitted bootstrap, each composition below
without a cell reads experimental by key mismatch and is recorded with an owner, or refuses. Each
gets a fast test (4.1).

| composition with an intermediate | outcome | owner or refusal | test |
| --- | --- | --- | --- |
| cross-fitted, stacked, per-arm, complete outcome | measured (`T49.intermediate`, `T50.intermediate`) | `projection-evidence` | exact law, both scales |
| in sample, complete outcome | experimental | P1 until PR 4, then F42 (11.5) | exact law |
| in sample, missing outcome | experimental | P1 until PR 4, then F42; follow-up cell (below) | exact law with `pi` and its mutation |
| cross-fitted, missing outcome | refused | X53 | refusal text |
| pooled outcome regression | experimental | P1 until PR 4, then F42 | exact law |
| strata (pooled targeting) | refused | R-int-strata (11.2) | refusal text before any learner |
| fold-evaluated strata | refused | X28 | refusal text |
| repeats above 1 | experimental | P1 until PR 4, then F42 | fits; the reported point and SE equal the shipped repeat rule applied to the per-repeat fits (the repeats draw different fold partitions, so they are not equal to one fit) |
| full-refit bootstrap | experimental | P1 until PR 4, then F42 (as F2 for the projection) | fits; reads the bootstrap support rule |
| weights, clusters | experimental | P1 until PR 4, then F42 | exact law with weights; cluster sum of the IC |
| a pair of a multi-arm treatment | experimental | P1 until PR 4, then F42 | exact law on a three-arm variant |
| a missing treatment | refused | F33 | refusal text |
| a non-binary intermediate | refused | X63 | refusal text |
| `method="ep"` | refused | R-ep-int | refusal text before any learner |
| `curve.diagnostics`, `assess_score`, `targeting_curve`, and direct calls of `score_assessment` and the targeting engine | refused (11.4); follow-up row to thread `1{Z = z}/q_z` into `_pseudo_outcomes` | `CDE_CURVE_TOOLS_REFUSAL` | refusal text before any learner, through the study and through the direct call |
| refute, sensitivity on a coefficient | refused by name (shipped) | as the total projection | `test_projection_composition_operations.py` |

Follow-ups, not in PR 2. They wait under P1 (11.7), with no new row: the in-sample missing-outcome
CDE projection cell (`cde_missing_insample_4k`, row `T49.intermediate.missing.in_sample`), which
would read the pilot-diagnosis in-sample shortfall; the cross-fitted missing-outcome CDE
projection, which needs X53; and a stratified CDE projection (lifts R-int-strata). One new
follow-up row (11.4): thread `1{Z = z}/q_z` into `_pseudo_outcomes`, with an exact-law test and a
wrong-`Qbar` witness per consumer, lifting `CDE_CURVE_TOOLS_REFUSAL`.

## 2. Theory

Notation as `plan.md` section 2 and `conditional-effects.md:22-105`: arms `t, r`,
`s(A) = 1{A=t} - 1{A=r}`, basis `phi(V)` of dimension `p`, `M = E[phi phi']`, clever numerators
`c_t = phi`, `c_r = -phi` (difference) or `c_t = phi{expit(eta) - 1}`, `c_r = phi expit(eta)`
(log ratio, `eta = phi(V)' beta`). For the CDE: `Z` binary, `q_z(a, W) = P(Z = z given A = a, W)`,
`pi(a, W) = P(Delta = 1 given A = a, W)` with `Delta` independent of `Z` given `(A, W)`
(assumption 5 of `direct_effect.py`), `Qbar(a, z, W) = E[Y given A = a, Z = z, Delta = 1, W]`.

### 2.1 (a) The CDE projection at a fixed `z`

**Estimand.** For fixed `z` in {0, 1} and `V` within `W`:

- difference: `beta_z = M^{-1} E[phi(V) tau_z(W)]`, `tau_z(W) = Qbar(t, z, W) - Qbar(r, z, W)`;
- log ratio: `beta_z` the root of `U_z(beta) = E[phi(V){(Qbar(t, z, W) + Qbar(r, z, W)) expit(eta) - Qbar(t, z, W)}]`.

With a saturated basis in `V` the difference target is `E[Y(t, z) - Y(r, z) given V]`. With a
working basis it is the `L2(P_V)` projection of that function, as for the shipped projection.

**Identification.** The shipped CDE assumptions 1 to 5 (`direct_effect.py:1-297`: consistency; no
unmeasured confounding of `A` given `W` and of `Z` given `(A, W)`; positivity
`g(a given W) q_z(a, W) pi(a, W) > 0`; missingness at random with `Delta` independent of `Z` given
`(A, W)`) give `E[Y(a, z) given W] = Qbar(a, z, W)`. Averaging over `W given V` gives the
conditional controlled effect, since `V` is within `W` (`effect_modification.py:344-356`). Nothing
new is assumed.

**Influence curve.** With `H_a(O) = 1{A = a} 1{Z = z} Delta / {g(a given W) q_z(a, W) pi(a, W)}`:

`IC_{beta_z} = M^{-1}[ phi(V){tau_z(W) - phi(V)' beta_z} + phi(V) sum_a s(a) H_a(O){Y - Qbar(a, z, W)} ]`

and on the log ratio, with `J_z = E[phi phi' {Qbar(t, z, W) + Qbar(r, z, W)} expit(eta)(1 - expit(eta))]`:

`IC_{beta_z} = -J_z^{-1}[ phi{(Qbar(t, z, W) + Qbar(r, z, W)) expit(eta) - Qbar(t, z, W)} + sum_a c_a(V) H_a(O){Y - Qbar(a, z, W)} ]`.

Steps: the shipped CDE EIF of `E[f(W) Qbar(a, z, W)]` for a known bounded `f`, which is the shipped
EIF with `f` multiplying both terms; the chain rule with the known weight `phi(V)`; the delta method
through `M^{-1}` (difference) or a stacked estimating equation in `beta` (log ratio); a
fixed-dimension stack over `p` terms. The review checked both curves (`plan-pr2-review.md`,
"Verified plan claims"). No source records a step as open.

**Clever covariate.** `c_a(V) H_a(O)` on the observed row, `c_a(V)/{g q_z pi}` on the
counterfactual rows. `msm_submodel` (`fluctuation/submodel.py:795-882`) computes this when it
receives `intermediate_density` and `selection`; `build_submodel` (`estimators/targeting.py:394-545`)
passes both to every builder (`:507-508`).

**Remainder.** In the shipped R2 form (`direct_effect.py:176-186`), for the difference scale:

`R2 = M^{-1} P_0[ phi(V) sum_a s(a) {(g q_z pi)_0/(g q_z pi)_n - 1}(Qbar_0 - Qbar*_n)(a, z, W) ]`,

on the log ratio `-J^{-1}` and `c_a` in place of `M^{-1}` and `phi s(a)`, plus an
`O(|beta_n - beta_0|^2)` term, plus the empirical-process term. The ratio's expansion into
per-factor errors has cross terms, all products of mechanism errors with the outcome error. At the
true mechanisms R2 is exactly 0 on both scales.

**Base of the cross-fitted fit.** The cross-fitted rows use the stacked CV-TMLE of the shipped
projection (`T49`/`T50`, `projection-compositions`), which controls the empirical-process term by
cross-fitting; the CDE changes the covariate and the counterfactual design, not the stacking. The
scalar CDE row `T30` is in sample (`_support_rows.py:1716-1726`) and is the base of the functional,
not of the cross-fitting.

**Linear-remainder check.** The features are `c_a(V) H_a(O)` with `phi` known; nothing is regressed
on an estimated index. **Not the linear-remainder form.** The interval needs every factor and
`Qbar` consistent at the product rate. One consistent side gives a consistent point estimate and no
interval claim. The study measures double robustness of the point (`cde_dr_4k`), not an interval
under one-sided misspecification.

**Classification.** Natural extension (`guide/science.md`). The comparator of the base is the R
`tmle` 2.1.1 CDE row (`index.md:24`). No published CDE projection comparator exists or is claimed,
and its absence blocks nothing (`architecture-invariants.md:33-52`).

**Components that vanish at the truth.** Five, each with a witness or control:

| component | vanishes when | fast-tier witness (4.1) | study control (5.3) |
| --- | --- | --- | --- |
| plug-in stratum: average the contrast over all rows, not the `Z = z` rows | `tau_z` lies in the `phi` span | discrete variant: stratum average gives `(0.0882, -0.2647)` (z = 0) | `__plugin_stratum_control` on `cde_4k`, -0.71 / +0.65 SD |
| covariate selection `1{Z = z}` on the observed row | `Qbar` is consistent (the extra rows' residuals have mean 0, since the observed prediction is `Qbar(A, Z_i, W)`, `_nuisance.py:2858-2864`) | discrete variant at an arm-specific wrong `Qbar` | `__no_selection_control` on `cde_dr_4k`, TMLE limit -3.70 / +2.99 SD |
| intermediate density `q_z` | `Qbar` is consistent | as above | `__no_intermediate_weight_control` on `cde_dr_4k`, TMLE limit +3.14 / -3.06 SD |
| response mechanism `1/pi` | `Qbar` is consistent | as above, on the in-sample missing-outcome fit | none (no missing-outcome cell, B2) |
| counterfactual `Z = z` block of the outcome design | `Qbar` does not depend on `Z` | prediction at the observed `Z` gives `(0.3523, -0.3864)` | `__total_effect_control`, intercepts about 4.3 SD |

The shipped discrete law (`tests/discrete_law_cde.py`) has `tau_z` exactly linear in `W` at both
levels, so the plug-in stratum term vanishes on it under `Linear(W)`. Section 4.1 uses a variant.

### 2.2 (e) A declared final learner on the log ratio

**Estimand of the stage.** Unchanged from the shipped EP log-ratio curve: the log CRR curve
`theta(v) = log{E[Y(t) given V = v]/E[Y(r) given V = v]}`, estimated by minimizing over a learner
class the empirical risk of EPL Sec 3.2,

`R_n(f) = sum_i w_i T_i l(p_i, expit f(V_i))`, `T_i = Q*_t,i + Q*_r,i`, `p_i = Q*_t,i / T_i`,
`l(p, m) = -p log m - (1 - p) log(1 - m)`.

**Identity.** `w_i T_i l(p_i, m) = (w_i Q*_t,i)(-log m) + (w_i Q*_r,i)(-log(1 - m))`. So `R_n(f)`
equals the weighted log loss of the doubled set `{(V_i, 1, w_i Q*_t,i), (V_i, 0, w_i Q*_r,i)}`. This
is algebra; it holds for every `f` and every sample.

**What the seam must preserve.** The identity holds for any learner whose fit minimizes weighted
log loss with per-row `sample_weight`. Penalized and boosted classifiers minimize a regularized
version, the declared learner's own choice, as on the difference scale. The shipped default
(`logistic_newton` on `phi(V)`) is the unpenalized logistic GLM on the basis columns, which gives
the bridge test (4.2). At each `v` the weighted log-loss minimizer is a weighted average of the
`p_i`, so a correct fit lies within `[min_i p_i, max_i p_i]`; that is the clip (3.2).

**Interval and label.** None, and experimental. EPL Sec 7.1 names learners for the CRR stage but its
Theorems 4 and 5 need ERM over a convex class (`plan.md` (g3)). A study measures and cannot lift a
missing theorem. **Classification: no new theory** for the seam; the label's missing theory is owned
by `plan.md` (g3), moved to F42 in PR 4.

**Components that vanish.** The total `T_i` (a constant `T` hides a dropped weight) and the
fractional label (`p_i` in {0, 1} hides rounding to labels). Each gets a mutation test (4.2).

### 2.3 (g2) The experimental labels

No theory gap in any item. Each is a shipped construction the derivation already covers.

| item | shipped construction | why no new theory | what the cell measures |
| --- | --- | --- | --- |
| projection band | `ProjectionCurve.band` (`effect_curves.py:535-610`): `multiplier_critical_value` over the fixed grid, Rademacher multipliers, 1,000 draws, plus the residual margin | CCK Corollary 3.1 for a finite set of linear functionals of an asymptotically linear `beta_n` with a consistent covariance | joint coverage over the grid on `T49`, `T50`, `T49.clustered`, `T49.repeats`; free readings on the new CDE and pooled rows |
| pooled outcome regression | `outcome_by_arm=False` (`_support_rows.py:86-111` default) | the remainder is the same product (`plan.md` 2.1); pooling changes the learner, not the functional | calibration and coverage of the coefficients with a pooled spline GLM with an `A x spline(W)` interaction |
| score assessment: weights, clusters (at least 40), missing outcomes, a pair of a multi-arm treatment, an in-sample ATE fit | `score_assessment_codes` (`effect_curves.py:1027-1084`), reasons at `:968-984` | each is the shipped external-score IC with the weight, the cluster sum, the missing-data mechanism, or the arm pair already in the derivation (`conditional-effects.md:220-322`) | calibration of the S, SB and paired rows of each configuration |

`not_cross_fitted` means the ATE fit is in sample: the reason reads "the ATE fit is not
cross-fitted" (`effect_curves.py:980`) and the flag "Whether the ATE fit cross-fitted its
nuisances" (`:1058`). `assess_insample_2k` lifts it. `reduced_span` stays: a fluctuation settled on
a reduced span has no coverage study, and PR 4 decides between a refusal and the label.

`clusters` lifts only at `FEW_CLUSTER_THRESHOLD = 40` clusters or more (`_inference_status.py:94`,
Nugent et al. 2024). Below it, score assessment already takes a `t(J-2)` reference
(`test_score_assessment_tmle.py:874-898`) that no score-assessment study measures. The new code
`few_clusters` says so: "fewer than 40 clusters, where the interval takes a t(J-2) reference that
no score-assessment study measures".

## 3. Code

### 3.1 (a) The CDE projection

1. `study.py:3027`, `:3033-3039`: add `ConditionalContrast` to `ControlledDirectEffect.contrast`'s
   annotation and type check; update the docstring parameter type.
2. `effect_modification.py:64-80`, `:123-124`: delete the "an intermediate" gap, its alternative
   and the data branch. Add R-ep-int to `effect_modification_ep_refusal` (`:154-169`).
3. Thread `intermediate_value` through every projection submodel build that lacks it:
   `estimators/targeting.py:800-930` `solve_with_projection` and `:932-945` `_projection_submodel`;
   `:547-582` `_stratified_ratio_submodel`; `estimators/tmle.py:6126-6136`. `tmle.py:6512-6533`
   `_submodel` already passes it, so the difference path works; the log-ratio path raises
   `DataError` from `direct_effect.py:352-357` until this step.
4. Every site that tests for a `ConditionalContrast` in `study.py` (found by
   `grep -n 'isinstance([^)]*ConditionalContrast' src/cleverly/study.py`), with its decision:

   | site | what it does | decision | test |
   | --- | --- | --- | --- |
   | `:3540` `_point_target` | reads the target of the estimand | already unwraps a CDE; keep | CDE target sentence names "with the intermediate held at z" |
   | `:4305` functional | builds the effect-modification spec from `actual` | `actual` is the unwrapped contrast; keep, and `:4305-4326` already passes `intermediate=` | the functional carries both the spec and the level |
   | `:4894` `_refuse_conditional_contrast` | the conditional-contrast data refusals | runs on `actual`; keep; its intermediate branch goes with R7-int | every 1.4 refusal still raises with its text |
   | `:5686` `assess_score` | refuses a non-`ConditionalContrast` with a misleading text | refuse first with `CDE_CURVE_TOOLS_REFUSAL` when the estimand is a CDE | refusal before any learner |
   | `:5859` `targeting_curve` | as above | `CDE_CURVE_TOOLS_REFUSAL` | as above |
   | `:6185` `_effect_modification_methods` | `assert isinstance(estimand, ConditionalContrast)` | unwrap a CDE before the assert, so `available_methods` lists `tmle` available and `ep` refused by R-ep-int | `available_methods` on a CDE projection |
   | `:6699` `_effect_curve_estimator` | the same assert | unwrap; R-ep-int has already refused EP | EP with an intermediate refuses with R-ep-int text |

5. Every caller of `effect_curves._pseudo_outcomes` (`:1286-1329`, the total-effect pseudo-outcome),
   with its decision:

   | caller | reached through | decision |
   | --- | --- | --- |
   | `_curve_assessment.py:390-402` `CurveDiagnostics._pieces` | `curve.diagnostics` (`effect_curves.py:710-718`) | `CDE_CURVE_TOOLS_REFUSAL` when the curve's fit has an intermediate, at `diagnostics` access, before any refit |
   | `_pooled_targeting.py:273` | `targeting_curve`, and `score_assessment` on both scales through `solve_pooled` | `CDE_CURVE_TOOLS_REFUSAL` raised at the top of `solve_pooled` (`_pooled_targeting.py:186`) when `data.has_intermediate`: a `CapabilityError`, not an assertion (an assertion is stripped under `-O`) |
   | `effect_curves.py:1495` `_alternate_log_ratio` | `assess_score` on the log ratio, or a direct `score_assessment` call | `CDE_CURVE_TOOLS_REFUSAL` at the top of the public `score_assessment` (`effect_curves.py:1668`), before any refit; `solve_pooled` refuses as well |
   | `ep.py:1429-1433` | the EP debiasing step | covered by R-ep-int |

   The `study.py` refusals at `:5686` and `:5859` stay for their clearer text. Threading
   `1{Z = z}/q_z` into `_pseudo_outcomes` is the follow-up row of 1.6 (11.4).
6. `effect_curve` (`estimators/base.py:1629-`): the target sentence gains "with the intermediate
   held at z".
7. `inference/influence.py:4183-4275` `effect_modification_coefficients` reads `submodel.observed`
   and the level's predictions, so the IC composes with no change. A test pins it.
8. `fluctuation/submodel.py:1256-1258`: rewrite the docstring.
9. Strata with an intermediate: R-int-strata in `_refuse_conditional_contrast`
   (`study.py:4494-4518`), before any learner (11.2). The strata submodel is not threaded.
10. The pre-existing `score_assessment` defect (1.5) is fixed first, in its own commit:
    `CDE_CURVE_TOOLS_REFUSAL` at the top of `score_assessment` and `solve_pooled`, with a test that
    calls `score_assessment(result[0.0], data, ...)` on a shipped CDE fit and expects the refusal.
    It needs nothing else from PR 2, since a CDE fit already exists on main.

### 3.2 (e) The log-ratio learner seam

1. `estimators/ep.py:367-417` `final_stage`, log-ratio branch: when `learner` is given, build the
   doubled input (`_learner_input(values)` stacked twice, `ep.py:329-330`), labels
   `(1, ..., 1, 0, ..., 0)`, weights `(w Q*_t, w Q*_r)` always (unit weights are not unit here), and
   `groups = concatenate([arange(n), arange(n)])`. `fit_learner` (`learners/_fitting.py:221-265`)
   routes `groups` to a learner whose `fit` names it, so a SuperLearner's inner folds keep each
   pair together.
2. `EPCurve._raw` (`ep.py:324-334`) calls `learner.predict`. On the log ratio it reads the class-1
   column of `predict_proba` through `classes_` (not column 1 by position), clips it to
   `[min_i p_i, max_i p_i]` of the fit's own labels (C, 11.4), and returns its logit. The clipped
   share is recorded on the result as `ep_clipped_share`; no warning level is set without evidence.
3. R-ep-learner-api at `study.py:6708-6716`, before any learner: no `predict_proba`, or a `fit`
   that does not accept `sample_weight` (the signature check `fit_learner` already makes, reused).
4. `study.py:6709-6716`: delete the ratio branch and `EP_FINAL_LEARNER_RATIO_REFUSAL`
   (`:3128-3134`); keep the projection branch.
5. `ep.py:1544-1549` `_planned_fits`: count the learner on the log ratio.
6. `ep.py:555-678` `EP_MEASURED` and `ep_status`: the `declared_learner` reason (EPL Sec 7.1)
   covers the log ratio; no new reason.
7. `methods.py:1376-1520` `EPMethod`: the `final_learner` doc drops "Difference scale" and states
   that `HistGradientBoostingClassifier` turns on early stopping by default above 10,000 rows,
   which a doubled `n` above 5,000 reaches, and then validates on a random split that separates
   pairs; declare `early_stopping=False` to keep every pair in the fit.

### 3.3 (g2) Band and pooled labels

1. `_support.py:1149-1179`, `:1539-1630`: `CurveBand` gains a support from `band_support`, keyed by
   the coefficients' row plus kind `"band"` with
   `band_options = (("rademacher", "identity", "normal"),)` and `band_option_draws = 1000`.
2. `estimators/base.py:1629-` `effect_curve`: attach the band's support to the band.
3. `_summary/vocabulary.py:4556-4559`: the "curve_band" note reads the band's own status; "No
   registered study measures its joint coverage" stays, naming the configuration, where the band
   row is not measured.
4. `_support_rows.py`: the rows of section 8.

### 3.4 (g2) Score-assessment labels

1. `effect_curves.py:947-984`: a new table `SCORE_COMPOSITIONS_MEASURED` keyed by
   `((scale, outcome, mechanism), code)`, matching the key `score_assessment_codes` computes
   (`:1065-1083`). All five entries are `(("difference", "binary", "estimated"), code)`. A
   weighted, clustered, missing-outcome, multi-arm or in-sample assessment on the log ratio, a
   continuous outcome or a known mechanism stays experimental.
2. `score_assessment_codes` drops a code whose pair is measured; `clusters` is dropped only when
   the cluster count is at least `FEW_CLUSTER_THRESHOLD`, and `few_clusters` is added below it
   (reusing the constant, not a copy).
3. `SCORE_LIMITS` (`effect_curves.py:988-`) names what was measured: 800 clusters of 5 rows,
   the weight law, the response law, the three-arm pair (2, 0), and the in-sample ATE at n = 2,000.
4. `score_assessment_support` (`:1087-1167`) reads the new table.

## 4. Tests (fast tier)

### 4.1 (a) CDE projection

A variant of the discrete law, `tests/discrete_law_cde.py` with `QBAR[1, 1, 0] = 0.75` and
`QBAR[1, 1, 1] = 0.25` (cell counts stay integral at `N = 1024`), breaks the linearity of `tau_z`.
Truths under `Linear(W)`, exact (`scratchpad/pr2review/discrete.py`, rerun):

| level | `beta_z` | largest residual off the span | plug-in stratum `beta` | prediction at observed `Z` |
| --- | --- | --- | --- | --- |
| z = 0 | (0.0455, -0.2273) | 0.182 | (0.0882, -0.2647) | (0.3523, -0.3864) |
| z = 1 | (0.4091, -0.2955) | 0.364 | (0.4474, -0.3816) | (0.3523, -0.3864) |

Covariate mutations at an arm-specific wrong `Qbar` (`QBAR + 0.125 W` on arm 1 only; true
mechanisms; logistic TMLE solved to 1e-15; `scratchpad/p1pr2/rev2_discrete.py`). Full covariate
recovers the truth exactly; each mutant's displacement from the truth:

| mutant | z = 0 | z = 1 |
| --- | --- | --- |
| selection `1{Z = z}` dropped | (0.0128, 0.0271) | (-0.0352, 0.0111) |
| `q_z` omitted | (-0.0375, 0.0174) | (0.0086, 0.0088) |
| `1/pi` omitted | (0.0060, 0.0136) | (-0.0007, 0.0131) |

Tests, each on the `N = 1024` exact rows with oracle mechanisms unless stated:

- **exact law**: both levels, both scales, `beta` equals the truth to 1e-10 and the IC mean is 0;
  the IC equals the closed form of 2.1 row by row;
- **plug-in stratum witness**: averaging the targeted contrast over the `Z = z` rows gives the
  stratum `beta` above (nonzero difference 0.04 to 0.09);
- **counterfactual block witness**: predicting at the observed `Z` gives `(0.3523, -0.3864)`;
- **covariate mutations**: each mutant above differs from the truth by its tabled vector to 1e-8,
  and the largest component of each is at least 0.005 (the `1/pi` mutant on the in-sample
  missing-outcome fit);
- **log-ratio threading**: a log-ratio fit that raised `DataError` now equals the truth;
- **shared nuisances**: both levels from one fit, nuisances fitted once;
- **every site of 3.1 steps 4 and 5**: one test each, as tabled there;
- **every composition of 1.6**: one test each;
- **refusals**: X53, F33, X63, X28, R-ep-int, R-int-strata, `CDE_CURVE_TOOLS_REFUSAL` with their
  texts, before any learner where the table says so; `CDE_CURVE_TOOLS_REFUSAL` also through a direct
  `score_assessment` call and a direct `solve_pooled` call on a CDE fit, and under `python -O`
  semantics (a `CapabilityError`, not an `AssertionError`); a bare `ConditionalContrast` on an intermediate design still
  raises `study.py:5026-5030`; a modifier equal to the intermediate column raises
  `effect_modification.py:348-353`.

### 4.2 (e) Log-ratio learner

- **bridge**: `LogisticRegression(penalty=None, tol=1e-12, max_iter=10_000)` as `final_learner`, on
  a `Linear` sieve over the modifier columns (the learner reads the modifiers, `ep.py:329-330`),
  gives the default final stage's curve to 1e-8 at unequal `w`;
- **mutation, weight total**: weights `w` in place of `w T` change the curve on a law where `T`
  varies by at least a factor 2;
- **mutation, labels**: rounding `p` to {0, 1} changes the curve;
- **classes**: a classifier fitted with labels in the order (1, 0) gives the same curve;
- **pairs**: `groups` reaches a learner whose `fit` names it, and every inner fold holds both rows
  of a pair;
- **refusal**: a regressor and a classifier wrapper whose `fit` takes no `sample_weight` raise
  R-ep-learner-api, with a sentinel `fit` that fails if called;
- **clip**: a learner returning probability 1 on some rows is clipped to `max_i p_i` and records
  `ep_clipped_share`;
- replaces `tests/unit/test_ep_contract.py:708-711` `test_a_final_learner_on_the_log_ratio`.

### 4.3 (g2) Labels

- `band_support` reads measured on exactly the registered keys, experimental on a neighbour key (a
  different `band_options` tuple or draw count);
- `score_assessment_support`: each lifted code reads measured; `few_clusters` at 39 and 40
  clusters; new witnesses for multi-arm and in sample, which `test_score_assessment_tmle.py` lacks
  (it has t10 missing, t11 weights, t12 clusters); a log-ratio weighted assessment stays
  experimental;
- the vocabulary note text for a measured and an unmeasured band.

## 5. Studies

### 5.0 Rules common to both studies

`plan.md` 5.0 applies (margins, red cells, design test, pilot CSVs, truths by quadrature) with these
differences, from section 6:

1. **Arms.** Each calibration arm holds one parameter kind of one fit at one level: the
   coefficients of one projection (intercept and slopes are one kind, as in the registered
   `projection-compositions` arms), or the risk rows, or the calibration rows, of one score
   configuration.
2. **Sizing.** `calibration_replicates` at family pass 0.95 over every gated calibration row of the
   study, one heterogeneity spread `tau` from `heterogeneity_bound` across all its arms
   (`repeated_sizing.py:469-514`, `:725-760`), as the code computes it. Within-arm correlations by
   quadrature (`influence_correlations`). No per-arm fallback.
3. **Pilots.** 3,200 draws per gated cell on `pilot_sample`. A `pilot_2` extension (another 3,200)
   is declared before the pilot and runs for every arm whose plug-in pass is below 0.90.
4. **Point-reading fallback** (needs Eric's OK before the pilot, 11.1). If no R up to 50,000 meets
   rule 2 after `pilot_2`, the declaration reads every calibration row at its pooled pilot ratio
   (`tau = 0`) and takes the smallest multiple of 400 at which the product of the rows' pass
   probabilities over the whole study is at least 0.95. The EP study's declaration read 0.989 for
   its two arms together at R = 12,000 (`learned_rule_ep_declared.py:91-108`, PR 1 branch).
   **Precondition, on either side of 1** (R5): any arm whose pilot 99% interval excludes 1, below
   or above, gets the targeted diagnosis of 5.5 first. The fallback reads a point as truth only if
   it lies within [0.97, 1.03] and the diagnosis found no defect. Reading pilot points as truth
   (`tau = 0`, no pilot noise) is weaker than X32a at the same 0.95, which is why the precondition
   is needed. The figure is a stated plan deviation and red cells are read by 5.5.
5. **Smoke before sizing** (C). 20 replicates of each new group on `smoke_sample` replace the cost
   figures, which are unsmoked until then (5.6, 5B.5).

### 5A. Study `projection-evidence` (gated)

One `StudyRecord`, name `projection-evidence`, seed `20261501`, streams `property_sample`,
`fold_partition`, `pilot_sample`, `pilot_2_sample`, `smoke_sample`, `primary_sample`; fold seeds
`stream_seed(STUDY, <fold label>, group, r)`. Source modules: `effect_curves.py`,
`effect_modification.py`, `estimators/direct_effect.py`, `estimators/targeting.py`,
`estimators/tmle.py`, `estimators/_nuisance.py`, `fluctuation/submodel.py`,
`inference/influence.py`, `inference/multiplier.py`, `_support_rows.py`. Test-side modules
(`test_study_provenance.py:261`): `tests/studies/projection_evidence.py`,
`projection_evidence_law.py`, `projection_evidence_pilot.py`, `projection_evidence_properties.py`,
`conditional_projection.py`, `repeated_sizing.py`, `evidence/simultaneous.py`.

### 5.1 Laws

**`proj_obs`** (band, pooled): `tests/studies/conditional_projection.py:105-260` as registered,
`W ~ U(-1, 1)^3`, `V = (W1, W3)`, `Linear(V)`, binary `Y`, n = 4,000. Truth `beta = (0.0715,
0.1101, 0.0855)`, SD at n = 4,000 `(0.0155, 0.0263, 0.0269)`. Band grid `{-0.8, 0, 0.8}^2`, 9
points: joint coverage of the 9 pointwise 95% intervals 0.779, max-t critical value 2.63 (`T50`
grid 0.780, 2.62; `scratchpad/pr2review/band.py`).

**`cde_obs`** (new):

- `W ~ U(-1, 1)^3`, `g(1 given W) = expit(0.4 W1 - 0.5 W2 + 0.3 W3)`;
- `q_1(a, W) = expit(-0.2 + 0.8 a + 1.2 W3 - 0.4 W1)`;
- `logit Qbar(a, z, W) = -0.3 + 0.6 W1 - 0.4 W2 + a blip(W) + z(0.5 - 0.9 a)`,
  `blip(W) = 0.3 + 0.5 W1 + 0.4 sin(pi W3)`;
- `V = W1`, `Linear(["W1"])`, n = 4,000, complete outcomes.

The `z(0.5 - 0.9 a)` term makes `tau_z` depend on `z`; the `1.2 W3` term in `q_1` correlates the
intermediate with the nonlinear part of the blip, which makes the plug-in stratum matter in the
`V = W1` span. Smallest `g q_z` 0.0355. Truths by 32^3 Gauss-Legendre quadrature
(`scratchpad/pr2review/cde_obs.py 1.2`, rerun; TMLE limits by `pr2review/tmle_limit.py` and
`p1pr2/rev2_tmle_nosel.py`):

| quantity | z = 0 | z = 1 |
| --- | --- | --- |
| `beta_z` (intercept, slope) | (0.0715, 0.1101) | (-0.1358, 0.1007) |
| SD at n = 4,000 | (0.0253, 0.0433) | (0.0224, 0.0384) |
| plug-in stratum displacement (SD) | (-0.71, 0.05) | (0.65, 0.11) |
| total-effect displacement (SD) | (-4.34, 0.30) | (4.36, 0.58) |
| plug-in at the declared wrong `Qbar` (SD) | (-0.07, -1.06) | (0.75, -1.06) |
| TMLE at the wrong `Qbar`, full covariate (SD) | (0, 0) | (0, 0) |
| TMLE at the wrong `Qbar`, `q_z` omitted (SD) | (3.14, -0.59) | (-3.06, -0.39) |
| TMLE at the wrong `Qbar`, selection dropped (SD) | (-3.70, -0.28) | (2.99, -0.18) |

The declared wrong `Qbar` is `conditional_projection`'s "missing" `declared_error`: arm 1 adds
`0.8 W3 + 0.6 sin(pi W3)`, arm 0 adds `-0.6 W3`. The `q_1` coefficient 1.2 was chosen on these
numbers: at 0.9 the plug-in stratum displacement is 0.56 / 0.52 SD, below the 0.6 SD floor; at 1.5
the smallest `g q_z` drops to 0.027.

CDE band grid: `W1` in `linspace(-0.8, 0.8, 5)`. Pointwise joint coverage 0.871, critical value
2.377 (`pr2review/cdeband.py`).

### 5.2 Cells

Learners: per-arm spline GLM on `(W, Z)` (`conditional_projection.py:660-662` `spline_glm`, with
`Z` added), logistic GLMs for `g` and `q`, cross-fitted, 5 folds, stacked. Pooled cells: one spline
GLM with an `A x spline(W)` interaction, `outcome_by_arm=False`.

| group | law, n | fit | gated arm (rows) | R |
| --- | --- | --- | --- | --- |
| `cde_4k` | `cde_obs`, 4,000 | difference, both levels from one fit | `__cde_z0` (2), `__cde_z1` (2) | sized |
| `cde_crr_4k` | `cde_obs`, 4,000 | log ratio, both levels | `__cde_crr_z0` (2), `__cde_crr_z1` (2) | sized |
| `cde_dr_4k` | `cde_obs`, declared wrong `Qbar`, true mechanisms | difference | bias family, 4 rows | 1,000 |
| `cde_total_4k` | `cde_obs`, 4,000, its own stream `stream_seed(STUDY, "property_sample", "cde_total_4k", r)` | the total-effect projection: no intermediate declared, outcome regression without `Z` | control only (5.3) | 500 |
| `pooled_4k` | `proj_obs` | difference, pooled | `__pooled` (3) | sized |
| `pooled_crr_4k` | `proj_obs` | log ratio, pooled | `__pooled_crr` (3) | sized |
| `band_obs_4k` | `proj_obs` | `T49` key | `simultaneous_band` | 2,400 |
| `band_crr_4k` | `proj_obs` | `T50` key | `simultaneous_band` | 2,400 |
| `band_clustered_4k` | `proj_obs` clustered | `T49.clustered` key | `simultaneous_band` | 2,400 |
| `band_rep3_4k` | `proj_obs` | `T49.repeats` key, 3 repeats | `simultaneous_band` | 2,400 |
| primary | `cde_obs`, 4,000 | `cde_4k` intercepts, both levels, on `primary_sample` | coverage floor 0.90 | 2,400 |

K = 6 gated calibration arms, 14 rows. Band readings on `cde_4k` and `pooled_4k` are published,
not gated (free readings of `simultaneous_coverage`).

### 5.3 Controls

| control | read on | mutation | expected |
| --- | --- | --- | --- |
| `cde_z0_intercept__plugin_stratum_control`, `cde_z1_...` | `cde_4k` fits | targeted contrast averaged over the `Z = z` rows, `M_z^{-1} P_n[1{Z = z} phi (Q*_t - Q*_r)]` | fails bias at -0.71 and +0.65 SD; `bias_discriminated_probability` about 1 at R = 500 |
| `cde_dr_z0_intercept__no_selection_control`, `z1` | `cde_dr_4k` fits | TMLE with `1{Z = z}` dropped from the observed covariate | fails bias at -3.70 and +2.99 SD (TMLE limit) |
| `cde_dr_z0_intercept__no_intermediate_weight_control`, `z1` | `cde_dr_4k` fits | TMLE with `q_z` omitted | fails bias at +3.14 and -3.06 SD (TMLE limit) |
| `cde_z0_intercept__total_effect_control`, `z1` | `cde_total_4k`, 500 replicates | the total-effect projection | fails bias at -4.34 and +4.36 SD; intercepts only (slopes 0.30, 0.58 SD) |
| `cde_z0_intercept__shrunken_se_control` | `cde_4k` | SE times 0.70 | below the band with probability above 0.999 at R = 500 |
| `<band group>__pointwise_joint_control` | each band group | the 9 pointwise intervals read jointly | upper end below 0.95 at true 0.779; power about 1 at R = 500 |

The `cde_dr_4k` positive rows (full TMLE at the wrong `Qbar`, true bias 0) pass the bias bound with
probability 0.985 at standardized bias 0.10 and R = 1,000 (`bias_equivalent_probability`). Its
plug-in reading is published as the witness that the wrong `Qbar` is wrong (-1.06 SD on both
slopes). Every control reads intercepts only where the table says so.

### 5.4 Pilot and sizing

**Bands.** No pilot sets R. `joint_band_pass_probability` at true joint coverage:

| R | 0.95 | 0.945 | 0.94 | 0.955 |
| --- | --- | --- | --- | --- |
| 1,600 | 0.989 | 0.913 | 0.686 | 0.999 |
| 2,000 | 0.998 | 0.970 | 0.815 | 1.000 |
| 2,400 | 0.9997 | 0.990 | 0.893 | 1.000 |
| 3,200 | 1.0 | 0.9988 | 0.964 | 1.000 |
| 4,000 | 1.0 | 0.9999 | 0.9915 | 1.000 |

R = 2,400 per band group. The pilot records each band group's joint coverage; any reading below
0.94 rebuilds that group at 4,000 before the declaration.

**Primary.** `primary_replicates(Margins(), covered, 3200, implementations=1)`, one implementation
because no comparator fits a CDE projection. At pilot coverage 0.94, 0.945 or 0.95 it returns
2,400; `coverage_floor_pass_probability` at 0.93 is 0.755 at 1,000, 0.954 at 1,600, 0.986 at 2,000
and 0.996 at 2,400. The design test computes it from the pilot's covered counts.

**Calibration arms.** Rule 2 over the 6 arms, 3,200-draw pilots, within-arm correlation 0.5 as a
stand-in for the quadrature correlations (`scratchpad/p1pr2/rev2_sizing.py`):

| scenario (pilot ratios) | `tau` | R |
| --- | --- | --- |
| every row 1.00 | 0 | 4,400 |
| every row 0.99 | 0 | 5,600 |
| every row 0.98 | 0 | 9,200 |
| one CDE arm [0.98, 0.985], rest 1.00 | 0 | 5,200 |
| one CDE arm [1.00, 0.97], rest 1.00 | 0 | 5,200 |
| both log-ratio arms and `__pooled_crr` at 0.98, rest 1.00 | 0 | 7,600 |
| one CDE arm [1.03, 1.03], rest 1.00 | 0 | 12,000 |
| one CDE arm [1.04, 1.04], rest 1.00 | 0 | 33,600 |

Heterogeneity is diluted across arms, so a single odd arm moves R modestly. Expected R: 4,400 to
9,200. Budget at 12,000; the computed R replaces it, never lowered.

### 5.5 Red-cell readings (declared before the run)

As `plan.md` 5.0, plus:

- **pilot ratios off 1, on either side** (S3, R5). `Margins` is two-sided because a departure is a
  defect, not a regime. An arm whose pilot 99% interval excludes 1, wholly above or wholly below,
  gets a targeted diagnosis before the declaration. Candidate causes above 1: a cluster sum plus
  row terms counted twice, weights entering squared, the variance of an in-sample spline fit.
  Below 1: a missing IC term (the selection, `q_z`, the multiplier residual margin), a fold
  covariance, the in-sample shortfall of `pilot-diagnosis.md`. The point-reading fallback (5.0
  rule 4) may absorb a pilot point within [0.97, 1.03] only after that diagnosis finds no defect.
  A confirmed departure beyond goes to `reporting` with owner P1 before the run; buying
  replications is not the remedy.

Every other red row is a defect suspect.

### 5.6 Cost (unsmoked)

Seconds per fit, with their sources: projection at n = 4,000 0.31 s (`conditional_projection.py:469-472`
declared `seconds`); log-ratio projection about 0.4 s (unsmoked guess); CDE fit with both levels
0.6 to 0.8 s (no committed source; to be smoked); band repeats about 3 x 0.31 s. Single-thread
CPU-hours:

| item | CPU-h |
| --- | --- |
| smoke, 20 replicates per new group | under 0.1 |
| pilot, 3,200 per calibration and band group | about 4 |
| `pilot_2` if needed | about 2 |
| calibration groups at R = 9,200 (about 2.3 s per replicate of the four groups) | about 6 |
| calibration groups at the 50,000 cap | about 32 |
| band groups at 2,400 (about 2.0 s per replicate of the four) | about 1.3 |
| primary 2,400, `cde_dr_4k` 1,000, total-effect control 500 | about 0.8 |

Expected total about 12 to 15 CPU-h; about 40 at the cap. The cloud container suffices.

### 5B. Study `score-assessment-compositions` (gated)

One `StudyRecord`, name `score-assessment-compositions`, seed `20261502`, the same stream names as
5A. Source modules: `effect_curves.py`, `estimators/tmle.py`, `estimators/_nuisance.py`,
`inference/influence.py`, `_inference_status.py`. Test-side modules:
`tests/studies/score_assessment_compositions.py`, its law, pilot and properties modules,
`score_assessment.py`, `conditional_projection.py`, `repeated_sizing.py`.

**5B.1 Law.** `proj_obs` pieces (`conditional_projection.py:105-260`): `sampling_weight`,
`clustered`, `observation`, `multi_arm`. The score and its SB companion are the shipped
`score_assessment.py:446-550` paired design: an estimated mechanism, a difference-scale ATE fit, a
binary outcome.

**5B.2 Cells.** Each configuration is two arms (rule 1): `risk` (S and SB risk differences, the
paired row: 3 rows) and `calibration` (S and SB calibration intercepts and slopes: 4 rows).

| group | configuration, n | arms | R |
| --- | --- | --- | --- |
| `assess_weighted_2k` | sampling weights, 2,000 | `__w_risk`, `__w_cal` | sized |
| `assess_clustered_4k` | 800 clusters of 5 | `__cl_risk`, `__cl_cal` | sized |
| `assess_missing_4k` | MAR outcome, 4,000 | `__mis_risk`, `__mis_cal` | sized |
| `assess_arms3_4k` | three arms, pair (2, 0), 4,000 | `__k3_risk`, `__k3_cal` | sized |
| `assess_insample_2k` | in-sample ATE fit, 2,000 | `__in_risk`, `__in_cal` | sized |

K = 10 arms, 35 rows. Controls:

- a shrunken SE (0.70) on the `__w_risk` S risk-difference row;
- **`assess_cl__row_se_control`, gated** (R4) on the S risk-difference and S calibration-slope rows
  of `assess_clustered_4k`: the row-level SE that ignores clusters must fall below the band. The
  shipped clustered law puts treatment and `W1` at the cluster level with a `N(0, 1)` logit effect
  per cluster (`conditional_projection.py:218-226`), and the score `s(V) = 0.2 + 0.3 W1`
  (`:162-164`) loads on that variation. On the projection the row-level SE ratios are 0.785
  (intercept) and 0.772 (`W1`) (`conditional_projection_pilot.csv`, `clustered_4k`,
  `iid_se_ratio`). `calibration_control_probability` at R = 500: 0.9994 at 0.785, 0.9999 at 0.772,
  0.65 at 0.85, 0.06 at 0.90; at R = 2,400 it is 1.000 at 0.85 and 0.39 at 0.90. The control is
  read on the run's fits (R at least 4,800), so it has power above 0.999 if the row-level ratio is
  at most 0.85. **Pilot precondition:** if either row's pilot row-level ratio exceeds 0.85, the
  clustered law is too weak to show that the cluster sum matters, and the cluster effect is raised
  before the declaration (not the control dropped);
- the primary (5B.4).

No clustered red-cell reading: at 800 clusters the sandwich's small-sample factor `G/(G-1)` is
about 1.001, so a red clustered row is a defect suspect.

**5B.3 Sizing.** Rule 2 over the 10 arms, with the shipped `score_assessment_pilot.csv` ratios as a
prior (`scratchpad/p1pr2/rev2_sizing.py`):

| scenario | `tau` | R |
| --- | --- | --- |
| every row 1.00 | 0 | 4,800 |
| every configuration like shipped `paired_2k` (risk 0.995 to 1.019, calibration 1.017 to 1.022) | 0 | 9,200 |
| every configuration like shipped `paired_trial_2k` (calibration up to 1.030) | 0.0096 | 13,200 |
| alternating the two | 0.0034 | 9,200 |

Expected R 9,200 to 13,200. The shipped calibration rows at 1.02 to 1.03 make the above-band
reading of 5.5 the likely one here; it applies to this study unchanged.

**5B.4 Readings and primary.** 5.5 applies. Primary (R3, 11.6): the paired row of
`assess_weighted_2k` on `primary_sample`, coverage floor 0.90, R by
`primary_replicates(Margins(), covered, 3200, implementations=1)`, which returns 2,400 at pilot
coverage 0.95 (`scratchpad/p1pr2/rev3.py`). It is declared because every registered study declares
primary scenarios, `StudyRecord.scenarios` has no default (`registry.py:133`), and the readers keyed
by it (`evidence/seeds.py:29`, `schema.py:177`, `claims.py:501`, `:595`) have never run on an empty
mapping; the primary costs about 0.1 CPU-h, less than proving that path.

**5B.5 Cost (unsmoked).** Seconds per replicate: 0.10 to 0.14 at n = 2,000
(`score_assessment_pilot.csv`, `seconds`), 0.30 for `assess_score_2k`, expected 0.3 to 0.6 at
n = 4,000. Per replicate of the five groups about 2.1 s at worst. Pilot about 2 CPU-h; run at
13,200 about 8 CPU-h; at the cap about 29; primary 2,400 x 0.14 s, about 0.1 CPU-h.

## 6. Lessons from the PR 1 pilots

### 6.1 The arm-pooled bound and mixed arms

The `learned-rule-ep-declared` pilot (2,800 draws per cell: `nonexc__S` 1.011, `misspec__S` 0.969,
`optimal__S` 0.966, `nonexc__L` 0.980, `misspec__L` 0.969) found no budget up to 50,000. X32a's
rule reads the gap between an arm's 2 or 3 genuinely different cells (there, a non-exceptional law
beside misspecified ones) as spread between true ratios: an upper bound near 0.05, at which the
family pass stays near 0.34 at 16,000. The declaration read each cell at its pooled pilot ratio
instead (`POINT_READING_PASS = 0.989` at `BUDGETED_R = 12,000`, `learned_rule_ep_declared.py:91-108`,
PR 1 branch).

### 6.2 What this plan does about it

Arms are designed homogeneous before the pilot (5.0 rule 1): `__cde_z0` holds only the two `z = 0`
coefficients of one difference-scale fit; each score configuration is two arms, risk and
calibration, because the shipped pilot reads 0.995 to 1.006 on the risk rows and 1.017 to 1.030 on
the calibration rows. Score assessment is its own study, so its expected above-band calibration
rows do not enter the spread of the CDE and band arms. The `pilot_2` extension and the point-reading
fallback, with its family target, are declared before the pilot.

### 6.3 The in-sample SE shortfall

`rows/P1/pilot-diagnosis.md` found a 1 to 2% in-sample composite SE shortfall with no defect. In
sample CDE and pooled projections are therefore not cells in PR 2 (11.5); `assess_insample_2k` is
an in-sample ATE fit with shipped score assessment, whose shipped pilot reads within the band.

### 6.4 How the sizing rule reads heterogeneity

`heterogeneity_bound` sums squared deviations over every group of the study and applies one `tau`
to every arm. A single odd arm is diluted (5.4: one CDE arm at [1.00, 0.97] needs 5,200, not "none"
as rev 1's per-arm table said), but a whole study of mixed-kind arms is not (the EP study). Rev 1's
sizing table ran each arm alone at `0.95^(1/13)`, which is not the rule the code runs. Above-band
ratios cost as much as below-band ones (5.4: 12,000 at 1.03, 33,600 at 1.04), so a reading for them
is declared (5.5).

## 7. Plot-matrix and refutation coverage

Eric requires both in in-flight work.

- `tests/unit/test_plotting_result_matrix.py`: families `projection_intermediate`,
  `projection_intermediate_log_ratio`, `ep_curve_log_ratio_learner` in `FAMILIES` (`:393`), pins in
  `EXPECTED` (`:462`). The CDE projection draws through `plotting/_curves.py:2221-2330`
  `_effect_curve`, the band via `_point_band`. An EP curve draws no interval, so the learner family
  pins a curve with no band.
- `tests/unit/_capability_sweep_support.py` (`:2265-2289`): kinds `"projection+intermediate"` and
  `"projection+intermediate+log_ratio"`, each asserting the support label and that
  `curve.diagnostics`, `assess_score` and `targeting_curve` refuse with `CDE_CURVE_TOOLS_REFUSAL`.
  The pooled kind exists (`fit_projection` is pooled by default, `:327-333`); the band gains its
  support assertion there.
- `tests/unit/test_sweep_coverage.py:79-108`: no new `UNSWEPT` entry.
- `tests/unit/test_projection_composition_operations.py`: the CDE projection's refute and
  sensitivity refuse a coefficient by name, as for the total projection.

## 8. Support rows and keys

| row | key | status after PR 2 |
| --- | --- | --- |
| `T49.intermediate` | stacked, per-arm, cross-fitted, `missing=("intermediate",)` (axis value at `_support.py:777-778`) | measured (`cde_4k`) |
| `T50.intermediate` | as above, log ratio | measured (`cde_crr_4k`) |
| `T49.pooled`, `T50.pooled` | default options (`outcome_by_arm=False`, `_support_rows.py:86-111`) | measured (`pooled_4k`, `pooled_crr_4k`) |
| band rows on `T49`, `T50`, `T49.clustered`, `T49.repeats` | kind `"band"`, `band_options = (("rademacher", "identity", "normal"),)`, draws 1000 | measured |
| band rows on the new rows | same | experimental (free reading only) |
| `SCORE_COMPOSITIONS_MEASURED` | `((difference, binary, estimated), code)` for weights, clusters (at least 40), missing, multi_arm, not_cross_fitted | measured (`score-assessment-compositions`) |

Not added (B2): `T49.intermediate.missing`. The `T49`/`T50` common limit text
(`_support_rows.py:3425-3449`: band experimental, pooled experimental, intermediate refused) is
rewritten, and lists the compositions of 1.6 that stay experimental with owner P1, in the style of
`T47`'s limits (`:1337-1356`). `T30` (`:1716-1726`) is not touched.

## 9. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/conditional-effects.md` | a CDE projection section (estimand, IC, remainder, refusals, experimental compositions); band section (`:137-154`) with the study's evidence; EP section (`:156-218`, and the log-ratio learner sentence at `:175`) with the seam; external scores (`:220-322`) with the lifted codes and `few_clusters`; refusals (`:577-620`, including `:599`): delete the intermediate row and the "final_learner= on the log-ratio scale" row, add R-ep-int, R-int-strata, `CDE_CURVE_TOOLS_REFUSAL`, R-ep-learner-api; status (`:619-660`) |
| `docs/technical-reference/method-evidence/projection-evidence.md` (new) and `method-evidence/score-assessment-compositions.md` (new) | the two studies' evidence pages |
| `docs/technical-reference/method-evidence/validation-grid.md` | rows for both studies |
| `docs/technical-reference/method-evidence/controlled-direct-effect-tmle.md` | a pointer to the projection |
| `docs/technical-reference/scope-and-refusals.md:340-345` | the pooled regression is measured |
| `docs/technical-reference/point-treatment-tmle.md:105-` | a pointer from the CDE section |
| `docs/technical-reference/index.md`, `evidence.md` | study and instrument rows |
| `docs/user-guide/conditional-effects.md` | `:38` (band experimental) and `:321` (intermediate unsupported) rewritten; one paragraph and an example of the CDE projection in plain words |
| `docs/roadmap.md` | P1 (`:1642-1680`): (a), (e), (g2) shipped; follow-ups of 1.6; X98 (`:1739-1760`) if it cites the band label |
| tests pinning deleted texts | `tests/unit/test_conditional_contrast.py`, `test_projection_compositions.py`, `test_ep_contract.py:708-711` (found by `grep -rln "does not yet compose with an intermediate\|no seam passes that loss" tests`) |
| `tests/prose-report.md` | `python -m tests.prose --update`, each finding judged |

`nox -s docs` before handoff. The reader review of `writing-for-readers.md` runs on the user-guide
change.

## 10. Order of work and CPU-hours

0. The separate Fix row for `calibration_replicates` lands first.
1. The pre-existing `score_assessment` defect: `CDE_CURVE_TOOLS_REFUSAL` in `score_assessment` and
   `solve_pooled`, with its direct-call test, as the first commit of PR 2 (3.1 step 10).
2. (e): seam, refusal, tests, docs. Independent of the rest.
3. (a): contrast type, threading, the sites of 3.1 steps 4 and 5, R-int-strata, the compositions
   of 1.6, refusals, fast tests, plot and sweep coverage.
4. (g2) code: band support, score table, `few_clusters`.
5. Smoke both studies (20 replicates per new group); replace the cost figures.
6. `projection-evidence`: pilot (about 4 CPU-h), sizing, `pilot_2` if needed, declaration commit,
   run (expected 8 to 10 CPU-h).
7. `score-assessment-compositions`: the same (pilot about 2, run expected 6 to 8, primary 0.1).
8. Registration: support rows, docs, prose ledger.

Steps 1 to 4 can be one pull request with the studies declared and unrun, as PR 1 did for its EP
part, if a run lags. Expected total about 20 to 25 CPU-h, about 70 if both studies reach the cap.

## 11. Open questions and recorded answers

1. **Open, for Eric: point-reading fallback, needed before the pilot.** 5.0 rule 4 declares it for
   both studies with a family target of 0.95 over every calibration row of the study at its pooled
   pilot ratio, under the two-sided precondition. The EP study read 0.989 at Eric's 12,000; is
   0.95 the target he wants, or 0.99?
2. **Strata with an intermediate: refused** (C). R-int-strata in `_refuse_conditional_contrast`,
   with a test (1.5, 1.6, 3.1 step 9).
3. **Owner** (C): P1 owns R-ep-int, R-int-strata, `CDE_CURVE_TOOLS_REFUSAL` and the experimental
   compositions of 1.6 until PR 4, then F42.
4. **Pseudo-outcome tools: refused now** (C), with a follow-up row to thread `1{Z = z}/q_z` into
   `_pseudo_outcomes` (1.6, 3.1 step 5). The refusal also fixes the pre-existing direct-call defect
   (1.5, 3.1 step 10).
5. **In-sample CDE and pooled projections: experimental, owner P1** (C).
6. **Score study primary: declared** (C, by R3): the paired row of `assess_weighted_2k`, R = 2,400,
   because no registered study has an empty scenario mapping and its readers are untested on one
   (5B.4).
7. **Missing-outcome follow-up: waits under P1** (C), no new row (1.6).
