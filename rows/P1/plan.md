# P1 plan: EP learner compositions (rev 2.2)

Row P1 of cleverly-tmle `docs/roadmap.md` ("P1. EP learner", lines 1823-1854 at `709e2207`).
Parts (a) to (c) shipped under the archived plan (`git -C <plans> show 329f5d8:P1-plan.md`, rev
2.7, cited below as "the shipped plan"). This plan covers everything the roadmap section still
holds. PR 1 is planned in full. The later parts get an outline and an eligibility verdict.

Every code anchor is `file:line` at cleverly-tmle `709e2207`. "EPL" is van der Laan, Carone and
Luedtke, arXiv:2402.01972v2, a preprint with no journal version (`rows/P1/sources.md`).
"CCDDHNR" is Chernozhukov, Chetverikov, Demirer, Duflo, Hansen, Newey and Robins (2018),
*Econometrics Journal* 21(1):C1-C68. "JCI" is van der Laan and Luedtke (2015), *Journal of Causal
Inference* 3(1):61-95. "The projection" is the shipped `ConditionalContrast(..., model=basis)`
fitted by `method="tmle"`: the CATE projection (`cate_projection[term]`, family P13, rows `T49`)
and the log-CRR projection (`log_crr_projection[term]`, P14, `T50`).

Decisions already made, not reopened here (Eric, 2026-11-14, via the coordinator): the row's scope;
PR 1 holds the five natural-extension compositions; the composite route stays in-sample, and
the cross-fitted route keeps the X53 (c) refusal; the bootstrap is labelled by the shipped
support-row rule; the exceptional-law under-coverage of the EP rule is missing theory unless a
read source licenses an interval.

## Rev 2.2 (post design review)

Design review of PR 1 (`rows/P1/design-review.md`: 4 blockers, 7 should-fix, 4 nits). The code on
branch `claude/project-thread-p7j75p` is now the declaration; where this plan's later sections
disagree with the list below, the list and the code win. Each change, with what it supersedes:

| change | study | supersedes |
| --- | --- | --- |
| `rep3_sl_2k` dropped (S1: at GLM nuisances the split displacement adds 0 to 0.62% to the SE over 8 fits, so the cell measured nothing it was added for); 11 arms, 42 gated rows | projection-compositions | the `rep3_sl_2k` group and its ensemble learner; 12 arms, 45 rows |
| control cells renamed to the shared verdict's kinds: `<group>_<term>__shrunken_se_control` (was `boot_shrunk`), `__independent_splits_control` (was `se_over_root_r`) (B1) | projection-compositions | the old control suffixes |
| streams: `property_sample`/`fold_partition` (run), `pilot_sample`/`pilot_fold_partition` (pilot), `smoke_sample`/`smoke_fold_partition` and `smoke_primary` (smoke); fold seeds `stream_seed(STUDY, <fold label>, group, r)`, distinct per group, replacing `random_state=replicate` (S2) | both | the shared fold seeds; the pilot on the first declared replicates |
| pilot drivers `tests/studies/projection_compositions_pilot.py` (3,200 draws per gated group, error correlations within a group) and `tests/studies/learned_rule_ep_declared_pilot.py` (1,400 per gated cell, independent cells, R per arm) (S2) | both | "pilots on their own streams" with no entry point |
| `se_ratio_without_displacement_ci_lower`/`_upper` published on positive rows; the `rep3_*` above-band reading reads that interval inside 0.93 to 1.07 (S5) | projection-compositions | the reading without an interval |
| EP cells renamed `nonexc__S`, `misspec__S`, `optimal__S`, `nonexc__L`, `misspec__L`, `optimal__L`; controls `nonexc_S__shrunken_se_control` and `nonexc_L__validation_rule_control` (B2) | learned-rule-ep-declared | `S_shrunk`, `L_fold_leak` and the old cell names |
| `optimal__L` diagnostic: 2,400 replicates, publishes coverage, SE ratio with its interval and `regret_mean`, no verdict; gated arms `__S` 3 and `__L` 2 (S4) | learned-rule-ep-declared | `optimal__L` gated on the value of `d0`; `__L` 3 |
| `L` budget R = 7,200 (S3) and `S` budget R = 7,200 (design review 2 S-b); the pilot rule sizes each arm at family pass sqrt(0.95) = 0.975, so the two arms together reach 0.95 (design review 2 S-a), and may raise either | learned-rule-ep-declared | `L` and `S` at 4,800; per-arm 0.95 |
| primaries 2,000 replicates per cell: each passes its 0.90 floor at coverage 0.930 with probability at least 0.98, all four at least 0.90 (S6) | learned-rule-ep-declared | 1,000 primary replicates |
| every `S` row carries a paired fit with the rule fixed at the `S` limit rule, same folds (`limit_estimate`, `limit_std_error`, `limit_truth`; reading `limit_se_ratio`) (B3) | learned-rule-ep-declared | the reading with no paired fit |
| harness: the truth integrates the fit's own fold rules, recorded as the fit learns them; every 25th replicate and every pilot replicate refits each fold's rule and compares row and grid exactly (`harness_verified`); `oracle_se_ratio` and `regret` published (B4) | learned-rule-ep-declared | the refit of every fold's rule on every replicate |
| `ep.final_stage` passes no `sample_weight` to a declared final learner when all weights are 1: equal fits (estimate, SE, fold rules, fold values) at n = 4,000 and 16,000, about half the time (B4); recorded result-neutral in `tests/canonical/provenance-revisions.md` | both, and shipped `ep-cate`, `learned-rule-ep` | none (code) |
| red-cell readings, the 1.5x smoke cost gate, `SMOKE_TIMINGS` and `RUN_FILES` in code: `tests/canonical/<study>/regenerate.py`, the study modules (S7) | both | the plan-only readings and file list |
| `StudyRecord.modules` adds `inference/influence.py`, `results.py`, `multiplier.py` (N4) | projection-compositions | the shorter list |

Declaration (2026-11-14, cleverly-tmle 07943c57): the projection-compositions pilot (cf8219fc)
computes R = 20,400, now `BUDGETED_R`, so that run costs about 170 CPU-h single-thread (10.7 h on 16
cores) and the 58 CPU-h below is superseded. The diagnosis (`rows/P1/pilot-diagnosis.md`) found no
defect; its red-cell reading is declared in code (`DIAGNOSED_READINGS`, `DEFECT_SEARCH_BELOW` =
0.965, and the regenerate docstring). Laws, margins, cells and learners are unchanged.

Registration (2026-11-18, cleverly-tmle ea5e3de0): the declared run (94ffa25e, 18h12m) passed all 56
gated cells and both primaries; projection-compositions is registered with rows T49/T50 variants.
The EP declared part stays in PR 1, declared and unrun (choice (a), `progress.md`).

New budgets, single-thread CPU-hours from measured seconds on this container (smokes on the
smoke streams; N1): `projection-compositions` 58 for the run at R = 6,000 plus 25 for the pilot;
`learned-rule-ep-declared` 211 for the run (S 7,200, L 7,200, `optimal__L` 2,400, control 500,
primaries 2,000) plus 49 for the pilot. Measured seconds per replicate: projection insample 8.9,
insample_crr 12.3, boot_stacked 35.8, mtreat 0.42 to 0.86, strata 0.65 and 0.73, rep3 0.70 to
1.90; EP `S` 2.8 with its paired fit, `optimal__S` 2.3, `L` 38.5, `optimal__L` 34.0, control
0.85, primaries 0.7 (`S`) and 12.5 (`L`). Both pilots precede the declaration commit, which
writes any larger computed R.

## Rev 2.1

Plan review 2 (`rows/P1/plan-review-2.md`, 0 blockers, 1 major, 3 minors). Every finding is
adopted; none is rejected.

| finding | disposition | sections changed | supersedes in rev 2 |
| --- | --- | --- | --- |
| 1 (major) an unstratified log-ratio group dominates the refusal | adopted, option (d): under `strata=` on the log ratio the marginal names come from the shipped unstratified log-ratio fluctuation, run as its own target group on the same initial nuisances. Theory of the joint influence curve in 2.2; witness ST2b (marginal group equals the unstratified fit bit for bit) and mutation control ST2c (marginal plug-in read after the stratified fluctuation). `strata_crr_4k` returns to 9 rows; sizing rerun | 1.1, 1.2, 1.3, 2.2, 3.1, 3.3, 3.6, 4.2, 5.1, 5.3, 6 | rev 2's option (b), R7-strata-crr-marginal and every reference to it, the old ST2b, `strata_crr_4k` with 6 rows, the 42-row count |
| 2 (minor) the refusal's pre-fit trigger cannot occur | moot: the refusal is deleted | 1.3, 4.2 | the R7-strata-crr-marginal bullet and its ST2b trigger |
| 3 (minor) the refusal's text is for contributors | moot: the refusal is deleted | 1.3 | as above |
| 4 (minor) the 6,000 budget assumes pilot ratios of 1 | adopted: 5.1 and 5.3 state R from 6,000 to 12,400 for pilot means within ±0.02 of 1, about 395 to 660 CPU-h for `projection-compositions` (the review rounds the top to 700), with the rebudget rule | 5.1, 5.3 | the single 395 CPU-h figure |

**Difference scale, checked.** The shipped stratified fluctuation already solves the marginal score
there, because the numerators `c_a` do not read the coefficients, so the marginal direction is the
weighted sum of the blocks (`tmle.py:5554-5560`; 2.2). Rev 2.1 keeps that construction on the
difference scale. A separate unstratified group would also be valid, with the same influence
curve, but it would add a fluctuation that changes nothing first order. It would also depart from
how every shipped stratified point target reads its marginal names, from one stratified
fluctuation. ST2 pins the solved marginal score at a wrong `Qbar`.

## Rev 2

Plan review 1 (`rows/P1/plan-review.md`, 1 blocker, 5 majors, 8 minors, 3 nits). Every finding
is adopted; none is rejected. Rev 1 is in git history (`785b102`).

| finding | disposition | sections changed | supersedes in rev 1 |
| --- | --- | --- | --- |
| 1 (blocker) marginal log-CRR score unsolved under `strata=` | adopted; **the choice of option (b) is superseded by rev 2.1 (option (d))**. Rev 2 text: option (b): under `strata=` the log ratio reports the stratum coefficients only and refuses the marginal names (new R7-strata-crr-marginal). Reason on merit in 2.2. Witness at a wrong `Qbar` with oracle `g` and the mutation control in ST2b; ST1 at a wrong `Qbar` | 1.2, 1.3, 2.2, 3.3, 3.6, 4.2, 5.1, 6 | 2.2 "the stratified fluctuation solves the marginal score too" and the log-ratio sentence of the identity paragraph; 1.2 "reports the marginal coefficients"; ST2; `strata_crr_4k` with 9 rows |
| 2 (major) complete-case control cannot reach 0.6 SD | adopted: `mtreat` law now has `V = (W1)`, `Linear(["W1"])`, and `logit P(Delta_A = 1 given A, W) = 1 + 2.0 W3 - 0.5 A`; displacements recomputed; escalation is a search over `c` in {1.6, 2.0, 2.5} with an upper limit and a stop rule | 5.1 | 5.1 `mtreat` bullet and the `complete_case` and `no_treatment_observation` rows |
| 3 (major) calibration budget unsupported at the planned pilots | adopted: arms and the label-correlation function declared; Wald and bootstrap rows in separate arms; pilots 3,200 per arm; R computed (4,400 to 6,000) and the budget rebuilt at 6,000 (about 395 CPU-h, local queue) | 5.0, 5.1, 5.3, 7 | 5.1 "Predicted R" paragraph, the pilot sizes, the budget table, 5.3 totals |
| 4 (major) `strata` outcome learner misspecified | adopted: the `strata` groups fit the spline GLM with the raw columns `S` and `S W1` added, per arm; the design test checks its population limit | 5.1 | 5.1 "Learners" for the `strata` groups |
| 5 (major) stratum-singular resamples not refused | adopted: the per-stratum rank rule runs in `_fit_nuisances`, so every replicate and every repeat meets it; test BT6 | 3.3, 4.4 | 3.3 first bullet (preflight-only check) |
| 6 (major) ST4 mutations cannot fail; ST1 needs a wrong `Qbar` | adopted: ST4 on a law with `V` given `S` varying; normaliser mutation read on the curve; ST1 at a wrong `Qbar`, oracle `g`, both scales; mutation "marginal `beta` in the stratum blocks" | 4.2 | ST1, ST4 |
| 7 (minor) EP declared sizing needs two arms | adopted: arms `__S` and `__L` declared with the label correlation; R computed at 4,000 to 4,800 | 5.2, 5.3 | 5.2 "Sizing" and the budget |
| 8 (minor) pages and generated texts missed | adopted | 3.1, 3.6, 4.6, 6 | 6 page table (extended, not replaced) |
| 9 (minor) repeated-row red-cell reading | adopted: publish `se_without_displacement`; owner P1 until PR 4, which moves it to F42 | 5.0, 5.1, 6 | 5.0 "repeated rows above the band" bullet; `displacement_share` |
| 10 (minor) `mtreat_dr_4k` pass copied from MT2 | adopted: the design test computes the bias and the control displacement from the GLM limits of the factors; control rows named | 5.1 | `mtreat_dr_4k` and `no_treatment_observation` rows |
| 11 (minor) `marginal_as_stratum` cannot load on `W3` | adopted: control rows are the intercept and `W1` | 5.1 | `marginal_as_stratum` row |
| 12 (minor) F2 reason in a shared helper | adopted: `attach_bootstrap` gains `experimental_reason=`, passed only by the point-treatment TMLE; tested on both result kinds | 3.5, 4.4 | 3.5 second bullet |
| 13 (minor) composite group costs too low | adopted: budget from the sibling's 0.54 to 0.69 s | 5.1 | budget rows `mtreat_*`, `strata_*` |
| 14 (minor) rank-check wording and `_blocked` | adopted | 3.3 | 3.3 first and second bullets |
| 15 (nit) `0.999^48` | adopted (0.964), and the paragraph is rebuilt by finding 3 | 5.1 | 5.1 count paragraph |
| 16 (nit) MT5 bit for bit | adopted: `1e-12` on a law with no binding bound | 4.1 | MT5 |
| 17 (nit) reserve F42 now | adopted: the coordinator is asked to reserve F42 when this plan is accepted (this thread does not edit `TRACKER.md`) | 8.6 | 8.6 "reserved by the coordinator in PR 4" |

Also from the review's answers: 8.3 links roadmap X55 (a); 8.5's limit sentence names the
measured learner and states that C3 is the user's condition; the Fix-3 ordering is settled in 7
(only `learned-rule-ep-declared` waits for Fix-3 PR 2). Code anchors the review corrected are
fixed in place (3.3, 3.5).

## 0. Sources read

| source | locator | what it gives this plan |
| --- | --- | --- |
| EPL (`rows/P1/sources.md` sections 1-8, first-hand read 2026-11-05) | Sec 2.2, Examples 1 and 2 | the CATE and log-CRR risks and their minimizers over `L2(P_V)`; the projection estimands of the shipped plan 2.1 |
| EPL | Sec 4, Example 1 | at a fixed linear class the debiasing regression is a TMLE of the best linear projection; the base of the projection that every PR 1 composition extends |
| EPL | Sec 5.1 (C1-C4, Thm 2), Sec 5.2 (Thms 3-5), Sec 7.1 | the theorems need a deterministic sieve and ERM over a convex class; no theorem for a CV-chosen size (Algorithm 4) or a greedy final learner; no interval for the curve. Basis of the verdicts in 1.4 and 2.5 |
| EPL | Sec 3.2 | the log-CRR final stage is a weighted logistic regression with fractional targets; basis of the later-part verdict on a declared log-ratio final learner |
| CCDDHNR, as `docs/references.md:241-251` records the first-hand read | Definition 3.3 and eq. (3.14), p. C30 | the coordinatewise median point; the matrix rule `C_r = Sigma_r + d_r d_r'`, candidate of median operator norm. The record does not state the content of eq. (3.13); this plan does not cite it |
| shipped repeat argument, `docs/technical-reference/longitudinal-tmle.md:2075-2093` | "Why the median keeps each draw's expansion" | the package's licence for the median rule at a fixed `R`: each draw is the single-draw estimator, so the median's remainder is at most the largest draw's. CCDDHNR Corollary 3.3 is the DML analogue, not the licence |
| JCI, as `docs/references.md` records the first-hand read (PMC4517487) | Section 6 Theorem 5; Section 7 Theorem 6 (as the shipped plan and `point-treatment-tmle.md:1400-1460` cite them) | the CV-TMLE interval of the learned-rule value under C1-C6, C3 a limiting rule; the EP curve only sets each fold's rule |
| Benkeser, Carone, van der Laan and Gilbert (2017), as `docs/technical-reference/dr-tmle/theorem.md:262-340` records it | Section 3.2, Theorem 1; the composite contract | the indicator reduction to `O'_a = (W, C_a, C_a Y)`; the four identification conditions; "a regime mean and an arm-indexed msm= coefficient read only the outcome regression and the law of W, so the composite identifies them" |
| shipped missing-treatment gate, `src/cleverly/estimators/composite.py:481-630` | `missing_treatment_refusal`, cross-fit branch `:557-576` | the in-sample-only rule (`roadmap X53` for TMLE) that the projection inherits |
| shipped baseline strata, `src/cleverly/estimators/_strata.py:1-10`, `:347-391`; `src/cleverly/estimators/tmle.py:5137-5145`, `:5195-5222`, `:5543-5600` | module text; `check_stratified_msm_design`; the log-ratio branch; the retarget; `_stratified_submodel` | a stratum parameter is the marginal parameter of the law given `S = s`, one score block `I(S=s) H_s / P_n(S=s)` per stratum; the rank rule inside each stratum; the log-ratio branch has no stratified form today, and the marginal estimates are read from the unstratified submodel |
| shipped bootstrap contract, `docs/technical-reference/inference.md:677-697`; `method-evidence/full-refit-bootstrap-and-derived-contrasts.md:73-79`; `src/cleverly/inference/bootstrap.py:861-890` | "A support row lists the bootstrap kind ..."; the replicate loop | the percentile interval publishes under its inferential names; `supported` only where a registered cell measured that configuration; the cross-fitted cells read SE ratios 1.17 to 1.33 (fail, conservative); a replicate that raises is dropped and counted |
| roadmap F2, F27, X53, X11 (f2b), X55 (a) | `docs/roadmap.md:2203-2219`, `:2585-2610`, `:1229-1243`, X11 table, `:1263-1270` | the owners of the claims this row cannot make |
| `guide/studies.md` "Sizing"; `tests/studies/repeated_sizing.py:399-470`, `:675-760` | the calibration rule, the label correlations, `PilotGroup`, `heterogeneity_bound`, the arm-pooled predictive rule (`calibration_groups`, `calibration_family_pass_probability`, `calibration_replicates`) | every R in section 5 |

Not read, so not cited: Tang and Westling (2024), arXiv:2404.03064v2 (`docs/references.md:2772`
does not record a first-hand read; roadmap X55 (a) names it as a base and is linked, not cited, in
8.3); Luedtke and van der Laan (2016), *Annals of Statistics*, beyond what roadmap F27 quotes; any
source on the bootstrap of a cross-fitted estimator. Where this plan would lean on them it says so
and makes no claim.

## 1. Scope

### 1.1 What ships, by PR

| PR | content | readiness | merges when |
| --- | --- | --- | --- |
| **PR 1** | the projection with (i) a missing treatment, in sample; (ii) `strata=` with marginal and stratum coefficients on both scales (on the log ratio the marginal names come from their own unstratified target group); (iii) `repeats` above 1; (iv) the full-refit bootstrap; (v) the EP rule's interval with a declared `sieve=` or `learner=` read `supported` once measured. Studies `projection-compositions` and `learned-rule-ep-declared` | natural extension (i)-(iii); shipped rule (iv); measurement of a shipped interval (v) | both studies pass |
| PR 2 | the projection of the controlled direct effect (an intermediate); a declared final learner on the log-ratio scale; the evidence study `projection-evidence` (simultaneous band, pooled outcome regression, score-assessment configurations outside the measured table) | natural extension; no new theory | its study passes |
| PR 3 | the projection by `method="drtmle"` (intervals only in H1, H2 or with a known mechanism) and by per-arm `CTMLE` (points); truncation curve, refutations and the omitted-variable bound of a projection fit | natural extension (DR-TMLE: linear-remainder form); source audit (omitted-variable bound) | its study passes |
| PR 4 | the `hte3` comparator runs (local queue, never blocking); refusal recoding; the repeated-row reporting owner moves from P1 to F42; P1 leaves the roadmap | comparator; no new theory | green CI |

PR 2 to PR 4 are outlined in 1.4; each gets its own plan revision before implementation.

### 1.2 PR 1 in one paragraph

Each composition reuses a shipped construction and lifts a refusal. A missing treatment runs the
projection's clever covariate through the composite mechanism, as the arm MSM already does in
sample. `strata=` runs a stratified fluctuation, one block of basis columns per stratum, each
block read at its own stratum's coefficients, and reports the marginal and the stratum
coefficients. On the difference scale the stratified fluctuation also solves the marginal score.
On the log ratio it does not, so the marginal names come from the shipped unstratified log-ratio
fluctuation, run as a second target group on the same nuisances (2.2). `repeats` above 1 reports the
coordinatewise median of the coefficients with the median rule per name, and gives the projection
what the longitudinal engine already gives its estimates: `covariance(names)` by the matrix rule,
the heterogeneity test on the median vector and that matrix, and the curve and band computed per
draw. The bootstrap runs the shipped full-refit percentile bootstrap, labelled by the shipped
rule. The EP rule fit with a declared sieve or final learner is the shipped CV-TMLE interval; a
registered study measures it, and `ep_rule_condition` stops labelling it.

### 1.3 Refused after PR 1, with text

Every refusal is a `Refusal` raised before any learner and pinned by a pre-fit test with its
message (Definition of done). New or changed texts:

- **R7-ct, a continuous or vector treatment** (unchanged until PR 4, then recoded, 1.4 (b)):
  `COMPOSITION_GAPS["a continuous or vector treatment"]`, `src/cleverly/effect_modification.py:76-78`.
- **R7-int, an intermediate** (until PR 2): unchanged, `effect_modification.py:70-73`.
- **R7-mt-cf, a cross-fitted projection with a missing treatment**: the shipped
  `missing_treatment_refusal` text with roadmap X53, raised from
  `composite.py:557-576`, after the `_SUPPORTED_COMPOSITIONS` sentence (`composite.py:443-450`)
  is extended to read: "A missing treatment is supported for arm means and their contrasts (ey,
  ate, rr, or) on in-sample TMLE and DRTMLE fits and, for point estimates, per-arm
  outcome-adaptive CTMLE fits, and for regime means, arm-indexed MSM coefficients and the
  projection coefficients of a ConditionalContrast on in-sample TMLE fits, through the composite
  indicator Delta_A * Delta * 1{A = a}." The cross-fitted reason stays "The composite
  construction uses the in-sample (Donsker) theorem. The cross-fitted composite construction is
  open (roadmap X53)." Alternative: "Pass cross_fit=False (CrossFitting(enabled=False) on a
  method)." Code `IMPLEMENTATION_GAP`, roadmap X53.
- **R7-mt-int, a missing treatment with an intermediate**: the shipped F33 text
  (`composite.py:578-586`), reached once PR 2 admits the intermediate.
- **R7-ep-mt, `method="ep"` with a missing treatment** (new, `IMPLEMENTATION_GAP`, roadmap X53):
  "The EP learner cross-fits its nuisances and pools every row in one debiasing regression, and
  the cross-fitted composite construction of a missing treatment is open (roadmap X53)."
  Alternative: "Fit method='tmle' with model= declared and cross_fit=False (in sample), or drop
  the rows with a missing treatment if they are missing completely at random."
- **R7-ep-strata, `method="ep"` with `strata=`** (new, `API_REDIRECTION`, no roadmap): "The EP
  curve is a function of the modifiers, and a baseline stratum is one more modifier: the curve
  given V within stratum s is the curve given (V, S)." Alternative: "Declare the stratum column
  as a modifier, with an Indicators basis of it in the sieve."
- **R7-strata-rank, a basis singular inside a stratum** (new `DataError`, mirrors
  `_strata.py:347-391`): "inside baseline stratum {label}: {the shipped rank message}". A modifier
  equal to the stratum column, or an `Indicators` term constant in a stratum, raises it. It is
  raised in `_fit_nuisances` (3.3), so a bootstrap replicate or a repeat that meets it raises too.
- **R7-rep-clusters**: none new. The point engine's repeat path already composes with clusters;
  the support key reads `repeated` and `clustered`, and no cell measures both, so it reads
  experimental.
- **R7-boot-rule**: none new. `check_rule_bootstrap` (`tmle.py:1474`) already refuses the
  bootstrap under a declared stopping rule.
- **R12-ep-optimal-declared** is withdrawn: `OptimalRuleValue` with a declared sieve or learner
  is measured by PR 1 (5.2), so `ep_rule_condition` (`interventions/learned.py:2610-2650`) is
  deleted, not narrowed.

`EPMethod` already refuses `repeats` above 1 and a non-default `Inference`
(`methods.py:1452-1475`), so lifting the TMLE refusals needs no new EP refusal for repeats or the
bootstrap.

Out of scope for P1 entirely: losses other than CATE and log-CRR (roadmap text: "Other losses and
contrasts need their own derivations"); lasso screening and the R-learner targeting style of
`hte3`; HAL (owner decision 2026-11-05).

### 1.4 Later parts: verdicts and outlines

| part | verdict | outline and reason |
| --- | --- | --- |
| (a) an intermediate: the projection of the controlled direct effect at a fixed `z` | **natural extension**, PR 2 | target `beta_z = M^{-1} E[phi(V){Qbar(t, z, W) - Qbar(r, z, W)}]`, `V` baseline. The shipped CDE TMLE is the base; the known weight `phi(V)` enters by the chain rule, the inverse by the delta method, as for the projection. The clever covariate is the shipped CDE covariate times `c_a(V)`. Remainder: the shipped CDE product over the outcome, treatment and intermediate mechanisms, no estimated index, so not the linear-remainder form. A missing treatment with an intermediate keeps the F33 refusal. Study cell on the shipped CDE law |
| (b) a continuous or vector treatment | **stays refused: missing fundamental theory** | the conditional contrast of two fixed doses is the effect of fixed values of a continuous treatment, which `docs/roadmap.md:281-287` lists as not pathwise differentiable. PR 4 recodes R7-ct from `IMPLEMENTATION_GAP` to `INVALID_DECLARATION` with no roadmap (an absence that no bounded extension fills), text: "A conditional contrast compares two arms, and a dose has none: the effect of two fixed doses of a continuous treatment is not pathwise differentiable in a nonparametric model." Alternative: "Discretize the treatment and declare treatment= and reference=, or fit DoseResponseTMLE for the dose-response curve." |
| (c) a method other than `tmle` | **DRTMLE: natural extension with the linear-remainder form; per-arm CTMLE: points only; non-TMLE methods: refused permanently**, PR 3 | DR-TMLE: Benkeser et al. (2017) Theorem 1 on the projection as a known-weight functional of the arm regressions, one reduced regression block per basis term. Its conditioning terms are linear in one nuisance's error (`dr-tmle/theorem.md`, "The conditioning terms are linear in one error"), so the interval ships only in the cases listed there (H1, H2, a known mechanism) and reads a withholding status elsewhere; the study needs a non-H1 cell with an estimated index (`guide/science.md`). Per-arm outcome-adaptive CTMLE: point estimates only (F18, F19 own the interval). AIPW, IPW, g-computation and the other non-TMLE methods: the TMLE-first rule admits them only as auxiliaries, so PR 4 recodes their refusal (`study.py:5940-5952`) to `API_REDIRECTION` with no roadmap |
| (d) the truncation curve, refutations and sensitivity analyses of a curve | **projection fit: no new theory (truncation curve, refutations), source audit (omitted-variable bound), refused (E-value of a non-constant term, tilt, simulated confounding); EP curve: refused permanently**, PR 3 | the truncation curve retargets the shipped fit at other `g_bounds` and the refute catalog refits it, adding no claim. The omitted-variable bound of a difference-scale coefficient is a linear functional of `Qbar` with Riesz representer `M^{-1} phi(V) s(A)/g(A given W)`; it qualifies if the shipped bound's base result (to be located and read before PR 3) covers a linear functional with a known representer. No E-value maps a working-model slope (the constant basis on the log ratio is the marginal log risk ratio: redirect to `RiskRatio`). An EP curve has no influence curve, so its sensitivity rows become `API_REDIRECTION` to the projection |
| (e) a declared final learner on the log-ratio scale | **no new theory**, PR 2 | the weighted logistic loss with fractional targets `p_i` and weights `w_i` equals the weighted log loss of the doubled data set (each row once with label 1 and weight `w_i p_i`, once with label 0 and weight `w_i (1 - p_i)`), an algebraic identity. A seam passes it to any classifier with `sample_weight`. The curve carries no interval, and a declared learner reads experimental (EPL Sec 7.1: the theorems need ERM over a convex class, which the package cannot check). `EP_FINAL_LEARNER_RATIO_REFUSAL` (`study.py:2972-2978`) is deleted |
| (f) scalar aggregates of an EP curve | **refused permanently, redirected** | an average of the EP curve over a set `G` estimates `E[tau(W) given V in G]` only when its averaging function lies in every candidate span of the debiasing at a declared size, and then it is the projection on a basis that contains `1{V in G}`, which ships. With a CV-chosen size or a declared learner the average is a data-adaptive plug-in with no derivation (`docs/roadmap.md:283`, "inference after a data-adaptive selection step"). PR 4 recodes R8 to `API_REDIRECTION`, no roadmap: "An average of the EP curve over a subgroup is the subgroup's average effect, which TMLE estimates directly." Alternative: "Declare PointTreatment(..., strata=['V']) and fit ATE(), or fit the projection with a basis that holds the subgroup indicator." |
| (g1) `hte3` comparator runs of `ep-cate`, `ep-crr`, `ep-assessment` | **comparator, never blocks**, PR 4 | `hte3` at `eac64673` with tlverse dependencies; R package downloads are blocked in the cloud, so the local queue runs them. The `pending_reference=` records stay until then |
| (g2) experimental labels: projection band, pooled outcome regression, external-score configurations | **evidence only**, PR 2 | no theory gap: the band is the shipped multiplier band over a fixed finite set; a pooled outcome regression has the same product remainder; the score-assessment configurations (weights, clusters, missing outcomes, a pair of a multi-arm treatment, an in-sample ATE fit) are shipped constructions. A registered cell each lifts the label |
| (g3) experimental labels: CV sieve size, declared final learner, on the EP curve | **stay experimental: missing theory** | EPL proves Thms 4-5 for a deterministic `k(n)` and ERM over a convex class; Algorithm 4 has no theorem (Sec 5.1 "it can be shown") and greedy learners are outside the theorems (Sec 7.1). A study measures, but cannot lift a theory gap (`guide/science.md`, "Theory and comparators"). PR 4 moves them, with the EP curve interval (R1), to F42 (open question 8.6) |
| (g4) the EP rule's under-coverage at the exceptional law (0.901, SE ratio 0.833, n = 2,000) | **missing fundamental theory; owned by F27, candidate X11 (f2b)** | the failure is that of C3 (no limiting rule), not of the EP curve. JCI Theorem 6 and Hubbard et al. (2016) Theorem 1 both need a limit curve (roadmap F27). F27 names Luedtke and van der Laan (2016) Sections 4.2 and 5, the online estimator of the optimal value, which X11 (f2b) holds; it targets the optimal value, not the fold-average learned value, so even X11 (f2b) would not license this interval. What P1 does in PR 1: F27's first row gains the EP rule's reading; the EP rule subsection states that `rule_disagreement` (`interventions/learned.py:989-1013`) is reported on EP rule fits and is descriptive (no threshold separates exceptional laws: 0.052 against 0.284 on the witness draws, `point-treatment-tmle.md:2125-2129`). No threshold moves, no warning is added |

## 2. Theory (PR 1)

Notation as `docs/technical-reference/conditional-effects.md:22-105`: arms `t, r`,
`s(A) = 1{A=t} - 1{A=r}`, `tau(W) = Qbar(t, W) - Qbar(r, W)`, known basis `phi(V)` of dimension `p`,
`M = E[phi phi']`, `c_a(V)` the clever-covariate numerator (`c_t = phi`, `c_r = -phi` on the
difference scale; `c_t = phi{expit(eta) - 1}`, `c_r = phi expit(eta)` on the log ratio, with
`eta = phi(V)' beta`, so the log-ratio numerators read the coefficients).

### 2.1 A missing treatment (in sample)

**Estimand.** Unchanged: `beta_0 = M^{-1} E[phi(V) tau(W)]` (difference) or the root of
`U(beta)` (log ratio), now with `Qbar(a, W) = E[Y given A = a, Delta_A = 1, Delta = 1, W]` and the
expectation over the law of `W` on every row.

**Identification.** The four composite conditions of `dr-tmle/theorem.md:325-333`: consistency
and no unmeasured confounding; `Y(a)` independent of `Delta_A` given `(A, W)`; `Y` independent
of `Delta` given `(A, Delta_A = 1, W)`; `g_c,a(W) > 0` for both compared arms and `W` complete.
Then `E[Y(a) given W] = Qbar(a, W)`, so `E[Y^t - Y^r given V] = E[tau(W) given V]` for `V` within
`W`. The projection reads only `Qbar` and the law of `W`, never `P(A = a given W)`, which is not
identified when `Delta_A` depends on `A`. This is the reading the theorem page already makes for
an arm-indexed MSM coefficient. Modifiers must be adjustment columns
(`effect_modification.py:425-437`), so `V` lies within the complete `W`.

**Influence curve.** Indicator reduction (`O'_a = (W, C_a, C_a Y)`, `C_a = Delta_A Delta 1{A=a}`,
`g_c,a = pi_A g(a given Delta_A = 1, W) pi(a, W)`), then the shipped projection curve with
`g Pi` replaced by `g_c,a`:

`IC_beta = M^{-1} [ phi(V){tau(W) - phi(V)' beta} + phi(V) sum_a s(a) C_a / g_c,a(W) {Y - Qbar(a, W)} ]`,

and on the log ratio `-J^{-1}[phi{(Qbar_t + Qbar_r) expit(eta) - Qbar_t} + sum_a c_a(V) C_a/g_c,a {Y - Qbar(a, W)}]`.
Steps: indicator reduction, chain rule with a known weight, delta method (difference) or a
stacked estimating equation (log ratio), fixed-dimension stack. No source records a step as open.
**Natural extension.** The base is the shipped ordinary TMLE on `O'_a` (Benkeser et al.'s
Theorem 1 is the base of the DR-TMLE variants, not needed here).

**Remainder.** `M^{-1} P_0[ phi(V) sum_a s(a) (g_c,a,0 - g_c,a,n)/g_c,a,n (Qbar_0 - Qbar*_n)(a, W) ]`,
plus the log-ratio `O(|beta_n - beta_0|^2)` term, plus the empirical-process term, which the
in-sample fit controls by the Donsker condition on the nuisance classes (the composite contract's
reason for `cross_fit=False`). The composite mechanism is a product of three factors, so the
product splits into a sum of products of each factor's error with the outcome error.

**Linear-remainder check.** The submodel's features are `c_a(V) C_a / g_c,a(W)` with `phi` known;
no regression of anything on `g_n(W)` or `Qbar_n(A, W)` as a conditioning variable. **Not the
linear-remainder form.** The interval needs every nuisance consistent at the product rate and the
Donsker condition. One consistent nuisance gives a consistent point estimate and no interval
claim, as for the shipped projection. No known-mechanism case: a declared mechanism with a missing
treatment is refused (`KNOWN_TREATMENT_DELTA_REFUSAL`, `composite.py:544-545`).

### 2.2 Baseline strata

**Estimand.** For a fixed finite partition `S` of the adjustment columns with `P(S = s) > 0`, for
each stratum, `beta_s = M_s^{-1} E[phi(V) tau(W) given S = s]`, `M_s = E[phi phi' given S = s]`
invertible (difference), or the root of
`U_s(beta) = E[phi{(Qbar_t + Qbar_r) expit(phi' beta) - Qbar_t} given S = s]` (log ratio).
`beta_s` is the projection of `E[tau(W) given V, S = s]` onto `span(phi)`. The fit also reports
the marginal `beta_0` on both scales; on the difference scale it satisfies
`beta_0 = M^{-1} sum_s p_s M_s beta_s` with `p_s = P(S = s)`.

**Identification.** The point-treatment conditions; within a stratum they are the same
conditions on the law given `S = s`.

**Influence curve of a stratum coefficient.** Finite partition: the marginal projection applied
to the law given `S = s` gives `IC_s = 1{S = s}/P(S = s) * IC_beta computed on that law`, stacked
over strata (the `_strata.py:1-8` construction, which the shipped MSM with strata already uses).
The stratum score is solved by block `s` of the fluctuation,
`1{S = s} sum_a c_a(V; beta_s) C_a/g_a(W) / P_n(S = s)`, which on the log ratio must be read at
the stratum's own `beta_s`: the block alternates with its own projection, as the unstratified
log-ratio covariate alternates with `beta`. **Natural extension.**

**The marginal coefficients.** On the difference scale `c_a` does not depend on the
coefficients, so `H_s = H` on stratum `s`, and the blocks' weighted sum
`sum_s P_n(S=s) [1{S=s} H_s / P_n(S=s)] = H` is the marginal direction (`tmle.py:5554-5560`
states it). The stratified fluctuation then solves the marginal score, and the marginal
coefficients keep `IC_beta`. On the log ratio `H_s` is read at `beta_s` and the marginal score at
`beta`. Where the effect differs by stratum, `expit(phi' beta_s) != expit(phi' beta)` on a set of
positive mass, the marginal direction lies outside the span of the blocks, and the marginal
plug-in from the stratified fluctuation carries the first-order term
`J^{-1} P_0[sum_a c_a(V; beta) /g_a (Qbar_0 - Qbar*_n)(a, W)]`, which vanishes only at a correct
`Qbar` (review finding 1).

**Chosen on the log ratio: a second, unstratified target group (option (d), review 2 finding
1).** Under `strata=` on the log ratio the fit runs two target groups on the same initial
nuisances: the stratified group above, which reports the stratum names, and the shipped
unstratified log-ratio group, which runs `_solve_projection` exactly as an unstratified fit does
and reports the marginal names. The engine already gives each target group its own fluctuation
from shared nuisances (`tmle.py:5112-5176`, `fluctuations[group] = fluctuation` at `:5176`).

- *Each group's expansion.* The marginal group is the registered `T50` estimator on these
  nuisances, so `beta_n - beta_0 = P_n IC_beta + Rem` with the shipped remainder. Each stratum
  block gives `beta_s,n - beta_s = P_n IC_s + Rem_s`. Neither fluctuation moves the initial
  nuisances the other starts from, so each remainder is the single-group product remainder.
- *Joint influence curve.* Stacking the two groups gives the vector
  `(IC_beta, IC_s1, ..., IC_sK)`, each centred and with finite variance, so the stacked estimator
  is asymptotically normal with covariance `P_0[IC IC']` (a fixed-dimension stack of
  asymptotically linear estimators). The plug-in `P_n[IC_n IC_n']` over the two groups' curves
  estimates it. `covariance(names)` over marginal and stratum names, a contrast of a stratum
  coefficient against the marginal coefficient, `heterogeneity_test(stratum=None)` and
  `effect_curve(stratum=None)` all read this stack, as they read one group's curves today.
- *Why not (a) or (b).* Option (a) stacks a marginal block beside the stratum blocks in one
  fluctuation. When `beta_s = beta` for every `s` the marginal column equals
  `sum_s P_n(S=s) block_s`, so the design is singular at the null of no effect modification by
  `S`, and ill-conditioned near it, which is where a user who stratifies to test that question
  is. Option (b), refusing the marginal names (rev 2), gives the same marginal estimator only
  through a second fit and loses the joint stratum-versus-marginal inference. Option (d) keeps
  the registered estimator, has no degenerate design, reuses the shipped one-vector alternation,
  and gives the joint inference from one fit. Its cost is one more fluctuation solve per fit.

**Difference scale: kept as shipped.** There the stratified fluctuation already solves the
marginal score (above), so the marginal names keep `IC_beta` from the one stratified fluctuation,
and the joint curve is the stack of that fluctuation's curves. A separate unstratified group would
be valid with the same influence curve, but it adds nothing first order. It would also break with
every shipped stratified point target, which reads its marginal names from the stratified
fluctuation. The two scales therefore differ in construction for a reason in the theory (whether
`c_a` reads the coefficients), and the docs say so.

The identity used by ST1: on both scales `beta_s` equals the block-`s` coefficients of the
unstratified projection on the interacted basis `{1{S = s} phi(V)}_s`. The Gram of that basis is
block diagonal and the log-CRR risk is separable over strata, so the plug-ins agree, and the
clever-covariate columns span the same space when each block is read at `beta_s`. Away from the
truth of `Qbar` the agreement needs the per-stratum `beta_s` in the log-ratio covariate, which is
why ST1 runs at a wrong `Qbar`.

**Remainder.** The product of 2.1 without the composite, within each stratum, weighted by
`1{S = s}/P(S = s)`. **Not the linear-remainder form.** The interval needs the product rate,
or a known mechanism without missing outcomes (H2: identically zero, as for the shipped
projection).

### 2.3 Repeated splits

**Estimand.** Unchanged.

**Point and variance.** Draw `r = 1..R` is the shipped single-draw fit (stacked, pooled
fluctuation) at its own split and seed. Reported coefficient `j`: the median rule of
`median_estimates` (`inference/influence.py:2188-2290`), `tilde beta_j = median_r beta_{j,r}`,
`tilde sigma_j^2 = median_r{sigma_{j,r}^2 + (beta_{j,r} - tilde beta_j)^2}`. This is what
`_combine_repeats` (`tmle.py:2697-2734`) already computes for every non-learned-rule target.
Projection targets have scale `"level"` (`targets/builtin.py:1185-1210`), so the median is taken
on the coefficient itself on both scales.

**Joint quantities.** As the longitudinal engine does (`longitudinal-tmle.md:2052-2073`):

| quantity | rule |
| --- | --- |
| `covariance(names)` over projection names | the matrix rule, `median_covariance` (`inference/results.py:574-628`) over each draw's coefficient covariance |
| `heterogeneity_test()` | Wald statistic `tilde beta_q' tilde Sigma_q^{-1} tilde beta_q`, with `tilde beta_q` the reported non-constant coefficients and `tilde Sigma_q` the matrix rule over those names; the Hotelling reference below 40 clusters as on one draw |
| `effect_curve()`, `predict(interval=True)` at a point `v` | the median rule applied to the per-draw values `phi(v)' beta_r` with variances `phi(v)' Sigma_r phi(v)` |
| simultaneous band | `median_bands` (`inference/multiplier.py:1164`): each draw's multiplier critical value from its own curves, the median of them around the per-point estimates; label experimental (the band is experimental on one draw too) |
| `influence_curves` | the central draw's, marginal diagnostics only (shipped) |
| `se_without_displacement` (new, published per coefficient on a repeated fit) | `median_r sigma_{j,r}`, the median rule with `d_r = 0`; read by the study's red-cell rule (5.0) and printed beside the SE |

**Asymptotics.** Each draw satisfies `beta_r - beta_0 = P_n IC_beta + Rem_r` with
`Rem_r = o_P(n^{-1/2})` under the single-draw conditions. For a fixed `R` each coordinate's median
lies between the smallest and largest draw, so `tilde beta - beta_0 = P_n IC_beta + o_P(n^{-1/2})`
coordinatewise. `n Sigma_r -> Sigma` for each `r`, and `d_r d_r' = o_P(n^{-1})`, so
`n tilde Sigma -> Sigma` whichever candidate the rule picks. The Wald statistic is then
asymptotically chi-square by Slutsky, and each per-draw curve value is asymptotically linear with
the same curve, so its median is too. Steps: the shipped per-draw argument, a fixed-dimension
stack, linearity, Slutsky. **Natural extension.**

**Median or mean: the choice.** The alternative is the mean of the draws with a variance from the
averaged curve (the learned-rule rule, `cv-tmle.md:201-210`), or the mean with a displacement
term. Both are first-order equivalent to the median at a fixed `R`: every draw shares
`P_n IC_beta`. They differ in finite samples:

- the mean is linear, so every derived quantity agrees with the coefficient table exactly, and
  the matrix of a mean-plus-displacement rule does not depend on the selection;
- the median resists one bad draw. A projection basis can hold a term that is sparse in the data
  (an `Indicators` level, a tail spline), and one split can put a near-positivity row in a
  training fold and move that coefficient far; the median ignores that draw and the mean does
  not;
- the median rule's displacement term widens the interval by the split variability, which the
  averaged-curve variance of the mean omits. With flexible learners the split variability is not
  negligible at moderate `n`;
- the median is the rule every other non-learned-rule point target uses (`cv-tmle.md:185-200`),
  and its matrix form, its band and its derived quantities are shipped, tested and registered in
  `repeated-cross-fitted-longitudinal`.

The learned-rule exception exists because each split defines its own target there, so the median
estimates no parameter; the projection has one target. **Chosen: the median**, for robustness to
an outlying draw and the split-adjusted variance (the review agreed). The selection dependence of
the matrix rule is the known cost: the coefficient table, the test's matrix and a curve point's
variance can come from different draws. Each is valid; the docs say which number each consumer
reads, as `inference.md:184-197` does for longitudinal fits.

**Remainder.** At most the largest per-draw remainder, a plain product. **Not the
linear-remainder form.** Status: each name takes the precedent status of its draws
(`with_precedent_status`), so a draw that withholds an interval withholds it in the report.

### 2.4 The full-refit bootstrap

**Construction.** `n_bootstrap=B` refits the projection estimator on each resample
(`run_bootstrap`, `tmle.py:2569-2584`; per replicate `_bootstrap_point_estimates`,
`tmle.py:6635-6680`, which calls `_nuisances` and `_retarget_detailed` and skips the preflight;
`attach_bootstrap`, `inference/results.py:1308-1386`) and attaches the percentile interval to each
coefficient. A replicate that raises is dropped and counted (`bootstrap.py:861-890`), so every
refusal that must apply per replicate sits in `_fit_nuisances` or later (3.3). The heterogeneity
test, the curve and the band keep reading the influence curve, as they do today; the bootstrap
adds per-coefficient intervals and nothing else. `estimate.bootstrap.std_error` is the SD of the
draws.

**What licenses it.** No read source covers this bootstrap (section 0). The shipped rule
(`inference.md:677-690`): a support row lists the `bootstrap` kind when a registered cell
measured the percentile interval for that configuration; any other bootstrap publishes under its
names labelled experimental. The registered cells are in-sample fits with correctly specified
parametric nuisances (`T01.binary`, `T31`). The projection follows that rule exactly:

| configuration | label |
| --- | --- |
| in sample (`cross_fit=False`), measured key (5.1 `insample_2k`, `insample_crr_2k`) | `supported` for the `bootstrap` kind |
| stacked cross-fitting | experimental with the F2 reason: "The bootstrap redraws the cross-fitting split, and a resample can put copies of one row in a training fold and its validation fold. No read source gives the bootstrap law of a cross-fitted estimator (roadmap F2); the registered full-refit bootstrap study measured the cross-fitted ATE's percentile interval with SE ratios of 1.17 to 1.33." Passed by the point-treatment estimator only (3.5) |
| any other key | experimental, by the shipped rule |

The statistical argument behind the in-sample row, stated and not cited: with parametric
nuisances the projection solves a finite stack of smooth estimating equations (the GLM scores,
the fluctuation score and the projection equation), and the nonparametric bootstrap of such a
Z-estimator is the classical case. This plan relies on the shipped rule, not on that sentence
(8.3).

**Linear-remainder check.** The bootstrap adds no term; the fit is the projection of 2.1-2.3.
Not applicable.

### 2.5 The EP rule with a declared sieve or final learner

**Estimand.** Unchanged: the fold average of the value of the rules the fit learned (and, for
`OptimalRuleValue`, the value of the optimal rule).

**Interval.** The shipped CV-TMLE interval of JCI Theorem 6 under C1-C6. The curve sets each
fold's rule `1{theta_v(V) > 0}` from training rows only, so it enters only through C3: the fold
rules must converge to a fixed limit rule whose sign is not ambiguous on a set of positive mass.

| curve | limit for C3 | source |
| --- | --- | --- |
| declared sieve, fixed size `k` (any known basis) | the sign of the projection of `tau_V` onto `span(phi_k)`; the debiased curve converges to it if either nuisance is consistent | EPL Sec 4 Example 1, the shipped plan rev 2.7 "Limit" |
| declared sieve, deterministic schedule `k(n)` | `tau_V` itself under EPL Thms 4-5 and their conditions | EPL Sec 5.2 |
| declared final learner (default sieve or declared) | none claimed. C3 is the user's condition on the learner, as it is for a blip learner on rows `T39.blip` (`_support_rows.py:820-850`), whose key holds no learner | JCI C3 |

No new term enters the interval: the influence curve, the fluctuation and the variance are those
of the shipped rows `T51` and `T51.optimal`. What PR 1 adds is a measurement, so the support rows
can drop the condition. **Not the linear-remainder form** (the audit's learned-rule row).

**The exceptional law.** At a law with no limiting rule C3 fails whatever the curve. No read source
licenses an interval there (1.4 (g4)).

## 3. Code (PR 1)

### 3.1 Refusal plumbing

- `src/cleverly/effect_modification.py:64-101`: delete the keys `"missing treatments"`,
  `"strata="`, `"repeats above 1"`, `"the full-refit bootstrap"` and their alternatives.
  `effect_modification_data_refusal` (`:123-145`) keeps the continuous/vector and intermediate
  branches only (`EffectModificationSet.evaluate`, `:428-430`, refuses through it, so narrowing it
  is enough there). Add `effect_modification_ep_refusal(data) -> Refusal | None` with R7-ep-mt and
  R7-ep-strata.
- `src/cleverly/estimators/tmle.py:4035-4067` (`_refuse_effect_modification_settings`): delete
  the `repeats` and `n_bootstrap` raises (`:4064-4067`).
- `src/cleverly/estimators/tmle.py:2782-2790`: unchanged call; its refusal no longer covers
  strata or a missing treatment, which now meet `missing_treatment_refusal` (`:2064-2075`) and
  `check_stratified_targets` (`:2788`).
- `src/cleverly/estimators/composite.py:443-450`: extend `_SUPPORTED_COMPOSITIONS` (text in 1.3).
  `missing_treatment_refusal` needs no new branch: the projection is a TMLE fit, the cross-fit
  branch (`:557-576`) raises X53, and `_UNIDENTIFIED_TARGETS` does not hold the projection names.
  Check that `resolve_estimands(..., axis="effect_modification")` (`tmle.py:2069-2072`) resolves.
- `composite.py:681`: `missing_treatment_design_refusal` admits
  `axis in ("arm", "regime", "msm", "effect_modification")`.
- `src/cleverly/study.py:4304-4327` (`_refuse_conditional_contrast`): unchanged call to the
  narrowed data refusal.
  `study.py:5909-5952` (`_effect_modification_methods`): the `ep` record becomes unavailable with
  `effect_modification_ep_refusal(data)` when it is not `None`.
- `src/cleverly/estimators/ep.py:1118-1145` (`EPEstimator.check`): raise
  `effect_modification_ep_refusal(data)` first, so the engine route refuses before the nuisance
  TMLE (whose cross-fit branch would otherwise give the wrong remedy "Pass cross_fit=False").
- `tests/unit/test_conditional_contrast.py:154` and `:163` parametrize the four lifted refusals;
  their cases are removed and replaced by the positive tests of section 4 (finding 8).

### 3.2 Missing treatment

- `tmle.py:5064-5079`: the composite branch already replaces `data` and `nuisance` before every
  target group. Its comment ("The gate admits the arm means, their contrasts, regimes and arm
  MSMs") gains the projection. The projection reads `nuisance.effect_modification.design`, which
  `_fit_nuisances` (`tmle.py:4433-4438`) evaluated on the prepared rows (all `n`), so `M`, the
  plug-in and the `phi(V) tau` term average over every row, as the identification needs. The
  covariate is `coefficients_at(beta)` over the composite `Propensity` (`targeting.py:500-535`),
  and `effect_modification_coefficients` (`inference/influence.py:3298`) reads the composite
  view's `observed = Delta_A Delta`.
- Log ratio: the alternation (`solve_with_projection`) runs unchanged on the composite view; it
  reads `build_submodel`, which reads the replaced `nuisance` (`targeting.py:520-531`, `:862`).
- The fit records `extra["missing_data"] = "composite"`; every post-fit reader of a projection
  (`effect_curve`, `heterogeneity_test`, diagnostics, `assess_score` on that fit) reads through
  `targeting_inputs` (`composite.py:386-417`) where it reads data or nuisances. Audit each reader
  in `src/cleverly/estimators/base.py:1420-1620` and `src/cleverly/effect_curves.py`;
  `assess_score` with a missing treatment stays refused (X98 has no composite construction;
  keep it as `IMPLEMENTATION_GAP`, roadmap X98, text "The score assessment fits one pooled
  fluctuation over the ATE fit's mechanism, and its composite form is not built.").

### 3.3 Strata

- **Rank rule, per stratum, in every fit** (findings 5, 14). `EffectModificationSet.subset`
  (`effect_modification.py:484-500`) only slices, and `project` solves with `np.linalg.solve`
  (`:573`), so the check forms each stratum's Gram itself. Add
  `check_stratified_projection_rank(design, strata, terms)` in `_strata.py` beside
  `check_stratified_msm_design` (`:347-391`): for each stratum `s`, `gram_s =
  design[rows_s]' W_s design[rows_s] / sum(W_s)` with the fit's weights, then the shipped
  `check_projection_rank(gram_s, terms, axis=...)` (`msm.py:188-210`), its `DataError` message
  prefixed "inside baseline stratum {label}: " (R7-strata-rank). Call it in `_fit_nuisances`
  right after `EffectModificationSet.evaluate` (`tmle.py:4433-4438`), so the preflight, every
  repeat and every bootstrap replicate (`_bootstrap_point_estimates` calls `_nuisances`) meet it,
  and a singular replicate raises and is dropped and counted. `CausalStudy.identify`
  (`study.py:4703-4705`) calls the same function on the full data before any learner.
  `check_stratified_targets` (`_strata.py:394-430`) gains `effect_modification=None` and admits
  the projection on both scales.
- **Stratified fluctuation.** `tmle.py:5543-5600` (`_stratified_submodel`): the
  effect-modification group builds one block per stratum, `1{S = s} sum_a c_a(V; beta_s) C_a/g_a
  / P_n(S = s)`, from `coefficients_at(beta_s)` restricted to stratum `s`. The log-ratio branch
  (`tmle.py:5137-5145`, whose comment at `:5141-5142` says such a contrast refuses `strata=`)
  gains a stratified form: each block alternates with its own projection `beta_s`, computed from
  that stratum's rows, until every block's score is solved. The block bookkeeping reuses the
  `StratumBlocks` helper (`targeting.py:1333-1400`), the helper of the reduction and mechanism
  alternations, which already holds per-stratum column blocks.
- **Marginal log-ratio group** (review 2 finding 1). In the group loop (`tmle.py:5112-5176`), a
  stratified log-ratio fit runs two groups on the same `nuisance`: the stratified projection
  group above, and a marginal group that takes the existing `needs_projection` branch
  (`_solve_projection`, `:5137-5145`) unchanged, on all rows, with its own
  `fluctuations[group]` (`:5176`). `_groups(requested)` adds the marginal group only when
  `data.has_strata` and the contrast is the log ratio; the difference scale keeps one stratified
  group. The comment at `:5141-5142` is rewritten to say this.
- **Estimates.** `tmle.py:6395-6470` (`_stratum_estimates`): for the projection group, call
  `effect_modification_coefficients` on each stratum's rows (`subset`) with the stratum's slice of
  the fluctuation; it normalises by the stratum mass (`influence.py:3374-3388`,
  `effect_modification.py:567-575`). Embed each curve with `embed_stratum_curve`
  (`_strata.py:61-70`, scale `n/n_s`). Names: `stratum_alias(parameter_name(target, arm=term),
  label)` (`targets/base.py:145`). The retarget (`tmle.py:5195-5222`) reads the marginal
  estimates from the unstratified submodel; on the difference scale that stays (2.2). On the log
  ratio the marginal names are read from the marginal group's own submodel and fluctuation, and
  the stratum names from the stratified group's; both groups' influence curves enter the
  estimates, so `covariance()` spans them (2.2, joint influence curve).
- `src/cleverly/estimators/base.py:1484-1523` (`heterogeneity_test`) and `:1525-1620`
  (`effect_curve`): add `stratum: Any = None`; with a label they read that stratum's names, and
  with `None` the marginal names on both scales. `_projection_names`
  (`base.py:1425`) gains the same argument.
- `src/cleverly/_support.py:780-781`: the key already adds the `strata` qualifier.

### 3.4 Repeats

- `src/cleverly/estimators/_nuisance.py:917-967` (`RepeatFit`): add
  `projection: DrawProjection | None = None`, a frozen record of the draw's coefficient vector,
  its `(p, p)` covariance (`estimate_covariance` with the cluster codes) and its `(n, p)`
  influence matrix, filled at `tmle.py:2417-2426` for an effect-modification fit only (memory
  `R n p` floats: 8 MB at `R = 10`, `n = 10,000`, `p = 10`). With strata it holds one block per
  stratum. Written generically, so the MSM can use it later (8.2).
- `src/cleverly/estimators/base.py:648-657` (`_median_draws`): unchanged. In `covariance`
  (`:863-873`) admit a repeated fit when every requested name is a projection name of this fit
  and return `median_covariance` over per-draw estimate mappings rebuilt from `DrawProjection`
  (`inference/results.py:574`). Other names on a repeated point fit keep the shipped refusal.
- `se_without_displacement`: `_combine_repeats` (`tmle.py:2697-2734`) records `median_r
  sigma_{j,r}` for each projection name in the estimate's `extra`, and the summary table prints
  it on repeated projection fits.
- `base.py:1505-1511` and `:1566-1572`: replace `refuse_after_repeats` in `heterogeneity_test`
  and `effect_curve` with the repeated forms of 2.3.
  `src/cleverly/effect_curves.py:271-438` (`ProjectionCurve`): add `draws:
  tuple[DrawProjection, ...] = ()`; `predict`, `std_error` and `band` apply the median rule and
  `median_bands` when `draws` holds more than one. `EffectCurveResult.save` and `cleverly.load`
  carry the draws (`effect_curves.py:740-812`).
- `heterogeneity_test` (`effect_curves.py:129-235`) takes an optional `covariance=` so the caller
  passes the matrix rule; the statistic and reference are otherwise unchanged.
- `src/cleverly/msm.py:1684-1694` keeps its repeat refusal (MSM fitted means), which is not P1.

### 3.5 Bootstrap

- `tmle.py:6635-6680` (`_bootstrap_point_estimates`): it calls `_nuisances` and
  `_retarget_detailed` and returns a vector of projection names per replicate (`:6676-6680`); no
  change beyond lifting the refusal. The stratum rank rule reaches it through `_fit_nuisances`
  (3.3).
- **F2 reason, point-treatment only** (finding 12). `attach_bootstrap`
  (`inference/results.py:1308-1386`) serves `TMLEResult` and `LongitudinalResult`. It gains a
  keyword `experimental_reason: str | None = None`; when given and the summary's support reads
  experimental, the summary's `status_reason` is that sentence. The point-treatment TMLE passes the
  F2 sentence of 2.4 when its key's splitting is not `in_sample`; longitudinal callers pass
  nothing and keep the generic reason. `_support.py` (`support_for(..., kind="bootstrap")`) is
  unchanged.

### 3.6 Support rows

`src/cleverly/_support_rows.py:3310-3360` (the `T49`/`T50` builder). New variants, each with its
measured cells from `projection-compositions` and its limits sentence:

| row | key change | cells |
| --- | --- | --- |
| `T49.in_sample`, `T50.in_sample` | `splitting=("in_sample",)`, `kinds` Wald and `bootstrap` | `insample_2k`, `insample_crr_2k` |
| `T49.missing_treatment`, `T50.missing_treatment` | `splitting=("in_sample",)`, `missing=("treatment",)` | `mtreat_4k`, `mtreat_dr_4k`; `mtreat_crr_4k` |
| `T49.missing_both` | `splitting=("in_sample",)`, `missing=("outcome", "treatment")` | `mtreat_both_4k` |
| `T49.strata`, `T50.strata` (marginal and stratum names; the T50 limit says the marginal names come from their own unstratified group) | `qualifiers=("strata",)` | `strata_4k`; `strata_crr_4k` |
| `T49.repeated`, `T50.repeated` | `splitting=("stacked", "repeated")` | `rep3_obs_4k`, `rep3_sl_2k`, `rep3_null_2k`, `rep3_power_4k`; `rep3_crr_4k` |

A repeated row read under the split-adjustment reading of 5.0 is not added (its configuration
stays experimental until a passing cell). The T49/T50 common limit at `_support_rows.py:3305-3308`
("strata=, an intermediate variable, missing treatment values, repeats and the bootstrap refuse")
is rewritten to name only what still refuses (an intermediate, a cross-fitted missing
treatment).

`T51` and `T51.optimal` (`_support_rows.py:1410-1500`) cite `["learned-rule-ep",
"learned-rule-ep-declared"]`. T51's `ep_limits[0]` ("A declared sieve or final learner reads
experimental") is replaced by the 8.5 sentence. Delete `ep_rule_condition` and its call
(`tmle.py:2804-2806`), the export (`interventions/learned.py:92`), and its tests
(`tests/unit/test_learned_rule_ep.py:560-600`, the parametrized test starting at `:560`),
replacing them by the tests of 4.5.

### 3.7 What does not change

The single-draw stacked projection, its interval, its rows and its study; the EP curve; the
learned-rule CV-TMLE engine; `median_estimates`, `median_covariance` and `median_bands`
themselves.

## 4. Tests (fast tier)

Files: `tests/unit/test_effect_modification_exact.py` (exact laws), a new
`tests/unit/test_projection_compositions.py` (the four compositions),
`tests/unit/test_conditional_contrast.py` (refusals), `tests/unit/test_learned_rule_ep.py` (EP
rule). Exact laws use `tests/discrete_law.py`, `tests/discrete_law_mar.py` and
`tests/discrete_law_composite.py`.

### 4.1 Missing treatment

| id | check | the term it guards, and why it can vanish |
| --- | --- | --- |
| MT1 | at oracle factors on the two-arm composite law, the point equals the functional and the curve equals the Gateaux derivative to `1e-12`, both scales, with and without `delta=` | exactness |
| MT2 | nonzero witness of the treatment-observation factor: on a law where `pi_A` depends on a modifier, at a declared wrong outcome regression and oracle factors, the point stays exact, while the fit with `pi_A` replaced by 1 misses by its computed limit (asserted at least `1e-2` at import) | `pi_A` in `g_c,a`; vanishes at a correct `Qbar` |
| MT3 | mutation: the plug-in and `M` averaged over recorded rows only misses the functional by its computed limit when `pi_A` depends on `W` | the law of `W` on every row; vanishes when `pi_A` is constant |
| MT4 | mutation: the view masked by `Delta` alone (a stale treatment code on an unrecorded row reaches an indicator) fails an identity | the composite mask |
| MT5 | reduction: with the treatment-observation factor supplied as 1, the composite projection equals the shipped missing-outcome projection to `1e-12`, on a law where no bound on the factors or their product binds (the composite clips the product, `dr-tmle/theorem.md:336-340`) | the bridge to the shipped route |
| MT6 | log ratio: the reference block dropped from `c_r`, and `expit` dropped, each fail double robustness on the composite law (the shipped mutations at `test_effect_modification_exact.py:410-470`, rerun on the composite view) | the log-ratio numerators |
| MT7 | pre-fit refusals with their texts and no learner fitted: cross-fitted (X53), declared mechanism, `randomized=True`, an intermediate (until PR 2), `method="ep"` (R7-ep-mt), `assess_score` on a composite fit | refusals |

### 4.2 Strata

Laws: a two-stratum discrete law with stratum-specific effects (ST1 to ST3, ST5), and for ST4 a
variant where the law of `V` differs by stratum.

| id | check | guards |
| --- | --- | --- |
| ST1 | at a declared wrong `Qbar` and oracle `g`, both scales: the stratified fit's stratum coefficients and curves equal the unstratified fit on `Tensor(Indicators(S), basis)` with the same nuisances, to `1e-10`, and both equal the stratum functionals (double robustness). Mutation: the log-ratio blocks read at the marginal `beta` instead of `beta_s` miss the interacted fit by a limit computed at import (asserted at least `1e-3`) | the per-stratum `beta_s` in the log-ratio covariate; vanishes at a correct `Qbar` and on a law with a common effect |
| ST2 | difference scale: at a declared wrong `Qbar` and oracle `g`, the marginal coefficients under strata equal the marginal functional, and at oracle nuisances their curve equals the Gateaux derivative | the marginal score is solved on the difference scale; vanishes at a correct `Qbar` |
| ST2b | log ratio, witness of the marginal group (review 2 finding 1): on the ST1 law at a declared wrong `Qbar` and oracle `g`, the stratified fit's marginal `log_crr_projection[term]` estimates and influence curves equal those of an unstratified fit on the same supplied nuisances bit for bit (same group code path and inputs; `1e-12` if the solver's row order differs), and equal the marginal functional (double robustness). `covariance()` over one marginal and one stratum name equals the empirical covariance of the two groups' stored curves; `heterogeneity_test(stratum=None)` and `effect_curve(stratum=None)` equal the unstratified fit's | that the marginal names come from the unstratified group; the joint curve |
| ST2c | deliberate-mutation control for ST2b: on the same law, the marginal plug-in read after the stratified fluctuation (rev 1's construction, the unstratified group skipped) misses the marginal functional by a limit computed at import (asserted at least `1e-2`), so ST2b fails if the engine reads the marginal names from the stratified group | the unsolved marginal score; vanishes at a correct `Qbar` and on a law with a common effect |
| ST3 | nonzero witness: on the ST1 law each stratum's truth differs from the marginal truth by at least 0.05 (asserted at import), and each stratum estimate is exact at the wrong `Qbar` and oracle `g` | blocks collapsing to the marginal; vanishes on a law with a common effect |
| ST4 | on the variant law, `max abs (M_s - M)` is at least 0.1 (asserted at import). Mutation: the full-sample `M` in place of `M_s` misses the stratum truth by the computed limit. Mutation: the curve embedding without `n/n_s` fails the stratum curve's Gateaux derivative and its variance (the point is unchanged, since scaling a block does not change the fluctuation span) | stratum Gram; stratum curve scaling |
| ST5 | `heterogeneity_test(stratum=s)` equals the exact noncentrality on a two-stratum law with clusters summed within cluster | the stratum test |
| ST6 | R7-strata-rank before any learner; R7-ep-strata | refusals |

### 4.3 Repeats

| id | check | guards |
| --- | --- | --- |
| RP1 | `repeats=1` through the new path equals today's fit bit for bit | the bridge |
| RP2 | on three draws from supplied split plans that give distinct coefficients, `covariance(names)` equals a test-local matrix rule from the stored draws; a one-name call equals the reported variance exactly | the matrix rule |
| RP3 | nonzero witness of the displacement: the same draws give `d_r` nonzero, and the matrix rule without `d_r d_r'` differs from the reported one by at least `1e-8` relative; `se_without_displacement` equals `median_r sigma_{j,r}` and is below the reported SE | displacement; vanishes when draws agree |
| RP4 | `heterogeneity_test()` equals `tilde beta' tilde Sigma^{-1} tilde beta` over the tested names; mutation: reading the central draw's covariance misses it on the RP2 draws | the test |
| RP5 | `effect_curve().predict(v, interval=True)` equals the median rule on `phi(v)' beta_r`; witness that `phi(v)' tilde beta` differs on a constructed set of three draws (asserted at import) | per-draw evaluation |
| RP6 | the band equals `median_bands` over the per-draw curves; it reads experimental | the band |
| RP7 | a draw that withholds inference withholds it in the report and in `covariance` | precedent status |
| RP8 | `save()`/`cleverly.load()` round trip keeps `draws`; a loaded curve predicts identically | persistence |
| RP9 | a non-projection name on a repeated point fit keeps the shipped `covariance()` refusal | scope |

### 4.4 Bootstrap

| id | check | guards |
| --- | --- | --- |
| BT1 | two replicates recomputed by hand (fresh fits on the resampled rows) equal the stored draws for every projection name, both scales | the refit |
| BT2 | the percentile interval equals the order statistics of the stored draws | the interval |
| BT3 | labels: an in-sample fit on the measured key reads `supported` for the `bootstrap` kind; a stacked fit reads experimental with the F2 reason; mutation: a stacked fit that read `supported` fails the test | the support rule |
| BT4 | `heterogeneity_test` and `effect_curve` on a bootstrapped fit equal those of the same fit without the bootstrap | scope of the bootstrap |
| BT5 | a cluster bootstrap resamples whole clusters for the projection names | the unit |
| BT6 | a stratified fit with supplied resample indices, one of which leaves a stratum's basis singular (an `Indicators` level absent from the stratum): that replicate raises `DataError` with the R7-strata-rank text, is dropped, and the failed count is one; the other replicates are kept. Mutation: the check moved back to the preflight lets the replicate through and the test fails | per-replicate rank rule |
| BT7 | the F2 reason reaches a stacked point-treatment projection's bootstrap summary; a cross-fitted `LongitudinalResult` bootstrap summary keeps the generic experimental reason | the reason's scope |

### 4.5 EP rule with a declared sieve or learner

| id | check | guards |
| --- | --- | --- |
| EP1 | W-c1 (`test_learned_rule_ep.py`) rerun with a declared fixed-size `BSpline` sieve: every fold curve equals the projection of the effect onto that member to `1e-10` on the finite population; the five shipped mutations fail | the declared sieve reaches the curve |
| EP2 | W-c2 rerun with the declared learner: a spy records the rows each final-stage fit sees, and none is a validation row of its outer fold; the mutation that fits on all rows fails | fold locality of the learner |
| EP3 | a declared-sieve and a declared-learner fit carry no `INFERENCE_GAP` condition and match `T51` (learned value) and `T51.optimal` (optimal value, known `g`) | the deleted condition |
| EP4 | an EP rule fit reports `rule_disagreement` per split | the documented diagnostic |

### 4.6 Contract and docs tests

Registry and evidence gates (`tests/unit/test_registry.py`), the refusal-code test
(`tests/unit/test_refusal_codes.py`), the support-row tables (including the rewritten T49/T50
common limit and T51 `ep_limits[0]`), the lifted cases of
`tests/unit/test_conditional_contrast.py:154` and `:163`, the docstring examples, and
`python -m tests.prose` with the ledger refreshed.

## 5. Studies (PR 1)

### 5.0 Common rules

Each study is registered (`StudyRecord`), declared in a commit before its run, with a design test
that computes every pass probability, control power and the budget from the law and the pilots.
Pilots run on their own named streams, are committed as CSVs, and only estimate the SE ratios
and costs the sizing reads; no margin is set from them. Truths by quadrature (`QUADRATURE_NODES`
as `tests/studies/conditional_projection.py:96-97`). Margins are the framework defaults:
calibration needs the 99% bootstrap SE-ratio interval in `[0.93, 1.07]` and the 99%
Clopper-Pearson coverage interval in `[0.92, 0.98]`; bias needs the 99% interval of the
standardized bias inside `±0.25`; type-I needs the 99.5% upper end at most 0.10; power needs the
99% lower end at least `MINIMUM_POWER = 0.80`.

**Calibration sizing.** The arm-pooled predictive rule (`guide/studies.md` "Sizing";
`repeated_sizing.calibration_replicates`): the smallest multiple of 400 with family-wise pass
probability at least 0.95 over every gated calibration row, computed in the design test from the
pilots before any calibration run. Cells are named `label__arm`
(`repeated_sizing.calibration_arms`). Within an arm the pilot noise of two ratios has the squared
correlation of their labels (`calibration_groups`); the study's label-correlation function
returns the correlation of the labels' influence curves, computed by quadrature on the arm's law
(`influence_correlations`). The between-cell spread `tau` is `heterogeneity_bound` of the pilots.
Per-row pass probability of the rule (`repeated_sizing.calibration_pass`, run for this plan at
`709e2207`, reproduced by the review):

| R | ratio 1.00 | 0.99 | 0.98 | 0.97 | 1.02 | 1.03 |
| --- | --- | --- | --- | --- | --- | --- |
| 2,400 | 0.977 | 0.945 | 0.824 | 0.589 | 0.794 | 0.545 |
| 3,200 | 0.997 | 0.988 | 0.933 | 0.760 | 0.911 | 0.702 |
| 3,600 | 0.999 | 0.995 | 0.960 | 0.820 | 0.943 | 0.764 |
| 4,000 | 1.000 | 0.998 | 0.976 | 0.866 | 0.965 | 0.815 |
| 4,800 | 1.000 | 1.000 | 0.992 | 0.928 | 0.987 | 0.890 |
| 7,200 | 1.000 | 1.000 | 1.000 | 0.991 | 1.000 | 0.981 |

If a pilot arm's plug-in pass probability is below 0.90, its pilot is extended before the
declaration (`guide/studies.md`). The computed R is never lowered to fit a queue; if it exceeds
the budgeted R, the budget is rebuilt at the computed R and the run waits for it.

Controls: a shrunken interval (factor 0.70) falls below the band with probability above 0.999 at
R = 500 (`calibration_control_probability`); a bias control whose displacement is 0.5 SD fails
the bias bound with probability 0.9987 at R = 500 and above 0.9999 at R = 1,000
(`bias_discriminated_probability`); a positive bias row at standardized bias 0.10 passes with
probability 0.985 at R = 1,000.

**Red-cell reading** (declared before each run, `guide/studies.md` "Red cells"): a red
calibration row is a finite-sample red only when its 99% SE-ratio interval contains 1, its
coverage is consistent with 0.95, and the diagnosis finds no defect; it then goes to `reporting`
with owner P1 until PR 4, which moves the owner to F42 (8.6). Two readings are declared in
addition, each with its evidence column:

- *repeated rows above the band* (finding 9): every `rep3_*` row publishes, beside the SE ratio,
  the SE ratio computed from `se_without_displacement` (2.3), the median rule with `d_r = 0`. A
  row red above the band reads as the median rule's split adjustment, a conservative variance and
  not a defect, only when the ratio from `se_without_displacement` lies in `[0.93, 1.07]` by the
  same 99% interval rule. It is then published red under `reporting`, owner as above, and its
  support row is not added. A row whose `se_without_displacement` ratio is also outside the band
  is a defect suspect;
- *bootstrap rows*: a `boot_*` or bootstrap-arm row whose mean failed-replicate share exceeds 1%
  reports `bootstrap_conditional` and claims no coverage (the shipped bootstrap study's rule).

Every other red row is a defect suspect: diagnose with paired arms on fresh seeds, fix, rerun the
affected cell under a fresh declaration. No margin, replication count, law or cell moves to pass.

**Runner and queue.** Python only. Both studies run on the local 16-core queue (budgets in 5.1
and 5.2): one queue item each (`guide/studies.md` "The local Study queue"), thread variables at 1,
`--jobs` from `nproc --all`. The cloud container's 4 cores would take about 100 h wall for
`projection-compositions` alone. The smoke runs on the cloud on two replicates per group and
measures per-fit cost; if any group's cost exceeds 1.5 times its estimate, that group runs as a
second declared run of its own.

### 5.1 `projection-compositions` (gated)

**Laws.** All reuse `tests/studies/conditional_projection.py:105-200` (`W1, W2, W3 ~ U(-1, 1)`,
`logit mu(a, W) = -0.3 + 0.6 W1 - 0.4 W2 + a(0.3 + 0.5 W1 + 0.4 sin(pi W3))`, `logit pi = 0.4 W1
- 0.5 W2 + 0.3 W3`, `V = (W1, W3)`, `Linear(V)`, three coefficients). Every law draws binary `Y`
(`conditional_projection.py:220-245`). New pieces:

- `mtreat` (finding 2): the observational law with `V = (W1)`, `Linear(["W1"])` (two
  coefficients), and a recorded-treatment indicator
  `logit P(Delta_A = 1 given A, W) = 1.0 + c W3 - 0.5 A` with `c = 2.0` (MAR given `(A, W)`,
  depends on `A`). `W3` is now outside `span(phi)` and carries effect heterogeneity
  (`0.4 sin(pi W3)` in the blip), so reweighting by `pi_A(W)` moves the projection. Computed for
  this plan (n = 2,000,000 Monte Carlo, fixed seed; SDs at n = 4,000 of 0.0213 and 0.0361 for the
  intercept and `W1`): the complete-case displacement is 0.825 and 0.013 SD; with the declared
  wrong `Qbar` and `pi_A` replaced by 1 it is −2.54 and −0.51 SD; the smallest `g_c,a` is 0.043.
  The design test recomputes all three by quadrature at the factor learners' population limits.
  **Escalation, a search over the law before declaration:** if the design test's complete-case
  displacement of the intercept is below 0.6 SD at `c = 2.0`, `c` moves to 2.5 (computed 0.944
  SD; 1.6 gives 0.694), and the declared value is recorded. `c = 2.5` is the upper limit: past it
  the smallest `g_c,a` falls further and positivity, not the composition, drives the cells. If
  the floor is not reached at 2.5, the law goes back to plan review; no cell is declared.
- `mtreat_both`: `mtreat` with the shipped missing-outcome mechanism `observation`
  (`conditional_projection.py:143-149`), `Pi(a, W)` in `[0.60, 0.93]`.
- `mtreat_dr`: `mtreat` with the declared wrong outcome regression `declared_error("missing",
  ...)` (`:177-192`), which loads on `W3`, the direction `pi_A` moves in.
- `strata`: the observational law plus `S ~ Bern(0.4)` independent of `W`, an adjustment column,
  with the blip `0.3 + 0.5 W1 + 0.4 sin(pi W3) + 0.5 S - 0.4 S W1`; `strata=("S",)`. Stratum-1
  minus marginal truth is +2.80 (intercept), −1.35 (`W1`) and 0.00 (`W3`) stratum-1 SDs at
  n = 4,000 (review command 8); the design test recomputes it.
- `hetero_trial`: `conditional_projection.py:167-170` (`mu(a, W) = 0.4 + 0.1 W2 + a(0.2 + s
  W1)`, known `P(A = 1) = 0.5`), `s = 0` and `0.10`, `Linear(W1, W3)`, test df 2.

**Learners.** As the shipped study: the spline GLM per arm (`spline_glm`,
`conditional_projection.py:658-664`), main-terms logistic GLMs for `g`, `pi_A`,
`g(a given Delta_A = 1, W)` and `Pi`. On `mtreat` the factor GLMs are misspecified (a mixture over
`A`): the largest relative error of `g_c,a` at their limits is 3.7% (computed as above), which is
why the design test reads the limits and not MT2. The `strata` groups (finding 4) fit, per arm,
the spline GLM with the raw columns `S` and `S W1` appended to the spline features of `W1, W2,
W3` before the main-terms logistic regression, so the arm-1 regression can hold `0.5 S - 0.4 S
W1`. The design test asserts that this learner's population limit is within the shipped spline
GLM's own approximation error of `Qbar_0` (the same tolerance the shipped study's consistent
learners meet on the observational law). `rep3_sl_2k` uses the ensemble (`ensemble`, `:665-689`)
for `mu` and `g`, five outer folds. In-sample groups pass `cross_fit=False`. Repeated groups pass
`repeats=3`, five folds. Bootstrap groups pass `n_bootstrap=200` (`n_jobs=1`), as the shipped
bootstrap study does.

**Cells.**

| cell | law, scale, n | fit | family and claim | designed pass |
| --- | --- | --- | --- | --- |
| `insample_2k` | observational, difference, 2,000 | in sample, Wald and bootstrap | `interval_calibration` of each coefficient's Wald interval (arm `__wald_diff`, 3 rows) and percentile bootstrap interval (arm `__boot_diff`, 3 rows) | family rule |
| `insample_crr_2k` | observational, log ratio, 2,000 | same | same, arms `__wald_crr` and `__boot_crr` (3 + 3 rows) | family rule |
| control `boot_shrunk` | `insample_2k` fits | percentile interval shrunk ×0.70 about its median | must fall below the SE-ratio band | > 0.999 at R = 500 |
| `boot_stacked_2k` (reporting) | observational, difference, 2,000 | stacked, bootstrap | coverage and SE ratio published, no verdict; the evidence the F2 reason cites | none |
| `mtreat_4k` | mtreat, difference, 4,000 | in sample, composite | `interval_calibration` (arm `__mtreat`, 2 rows); primary test (1,000 replications, the framework's bias, coverage-floor and SE-sanity legs) | family rule; primary as the shipped study |
| `mtreat_both_4k` | mtreat_both, difference, 4,000 | in sample, composite with both factors | `interval_calibration` (arm `__mtreat_both`, 2) | family rule |
| `mtreat_crr_4k` | mtreat, log ratio, 4,000 | in sample, composite | `interval_calibration` (arm `__mtreat_crr`, 2) | family rule |
| `mtreat_dr_4k` | mtreat_dr, difference, 4,000, R = 1,000 | in sample, composite, declared wrong `Qbar`, GLM factors | `bias` (2 rows): the targeted point stays within ±0.25 SD | computed bias at the GLM limits −0.035 and −0.001 SD (design test recomputes): ≥ 0.985 |
| control `complete_case` | `mtreat_4k` fits | the projection on the rows with a recorded treatment, correct learners | must fail `bias` on the intercept (computed 0.825 SD; `W1` 0.013 SD is not a control row) | > 0.9999 at R = 1,000 (0.6 SD floor) |
| control `no_treatment_observation` | `mtreat_dr_4k` fits | `pi_A` replaced by 1 in `g_c,a` | must fail `bias` on the intercept (computed −2.54 SD; `W1` at −0.51 SD is too near the 0.5 SD row rule to be declared) | > 0.9999 |
| `strata_4k` | strata, difference, 4,000 | stacked, `strata=("S",)` | `interval_calibration` of the 3 marginal and 6 stratum coefficients (arm `__strata`, 9 rows) | family rule |
| `strata_crr_4k` | strata, log ratio, 4,000 | same; marginal names from the unstratified group (2.2) | `interval_calibration` of the 3 marginal and 6 stratum coefficients (arm `__strata_crr`, 9 rows) | family rule |
| control `marginal_as_stratum` | `strata_4k` fits | the marginal coefficients read against the stratum-1 truth | must fail `bias` on the intercept and `W1` (computed +2.80 and −1.35 stratum-1 SDs; `W3` is 0.00 and not a control row) | > 0.9999 |
| `rep3_obs_4k` | observational, difference, 4,000 | stacked, `repeats=3` | `interval_calibration` (arm `__rep3`, 3) | family rule |
| `rep3_crr_4k` | observational, log ratio, 4,000 | same | same (arm `__rep3_crr`, 3) | family rule |
| `rep3_sl_2k` | observational, difference, 2,000 | ensemble, 5 folds, `repeats=3` | same (arm `__rep3_sl`, 3); the cell where split displacement is material | family rule |
| control `se_over_root_r` | `rep3_obs_4k` fits | the reported SE divided by `sqrt(3)` (the error of treating draws as independent) | must fall below the band (SE ratio 0.577) | > 0.999 |
| `rep3_null_2k` | hetero_trial `s = 0`, 2,000, R = 2,400 | `repeats=3` | `type_i_error` of `heterogeneity_test()` | 1.000 (size 0.05 against ceiling 0.10) |
| `rep3_power_4k` | hetero_trial `s = 0.10`, 4,000, R = 1,000 | `repeats=3` | `power` | single-draw noncentrality 14.27 gives power 0.933; at a 10% variance inflation 0.907; pass 1.000 at R = 1,000 for either |

**Arms and why.** Twelve arms, 45 gated calibration rows: four in-sample arms of 3 (Wald and
bootstrap on each scale), three `mtreat` arms of 2, `__strata` of 9, `__strata_crr` of 9, and
three `rep3` arms of 3. An arm holds rows of one interval kind on one law and scale, so the pooled
reading compares like with like. The Wald and bootstrap rows of one coefficient sit in separate
arms although their pilot noise is strongly correlated (they share the point estimates, hence the
empirical SD, finding 3): the two intervals are different instruments whose true SE ratios need
not agree, so pooling them would hide one behind the other. The family rule treats arms as
independent; positively correlated arms pass together more often than independent ones, so this
treatment is conservative for the family probability.

**Computed R** (`calibration_family_pass_probability`, every true ratio 1, `tau = 0`, a common
within-arm label correlation `rho` as a stand-in for the quadrature correlations; scratch
computation for rev 2.1 with arm sizes 3, 3, 3, 3, 2, 2, 2, 9, 9, 3, 3, 3):

| pilots per arm | `rho` 0.3 | 0.5 | 0.8 |
| --- | --- | --- | --- |
| 2,400 | 4,800 | 5,600 | 7,200 |
| 3,200 | 4,400 | 4,800 | 6,000 |
| 4,800 | 4,400 | 4,400 | 4,800 |

**Declared pilots: 3,200 draws per arm**, including `insample_2k`, `insample_crr_2k` (bootstrap
included) and `rep3_sl_2k`. From 3,200 to 4,800 the computed R falls by at most 1,200 while the
`rep3_sl_2k` pilot alone rises by 49 CPU-h, so 3,200 is the smaller total at every `rho` above.
**Budgeted R: 6,000** (covers `rho` up to 0.8 when every pilot ratio is 1, `tau = 0`). **Range:**
the pilot ratios set R as much as `rho` does. With 3,200-draw pilots at `rho = 0.5`, every arm at
a pilot ratio of 0.98 gives R = 10,400 and every arm at 1.02 gives 12,400 (rev 2.1 computation,
matching review 2 command C). The shipped siblings' calibrated ratios sit within ±0.02 of 1 (for
example 0.985 and 1.008 in T51), so the plausible R runs from 6,000 to about 12,400. The design
test computes R from the pilots' ratios, their `heterogeneity_bound` and the quadrature
correlations; if it exceeds 6,000, the run is rebudgeted at the computed R and waits for queue
time at that size (5.0). R is never lowered to fit the queue. At independent rows the product would be
`0.999^48 = 0.964` at R = 3,600 under rev 1's 48 rows (finding 15); that reading ignored the
pilot noise and is superseded by the table above.

**What each control targets.** `boot_shrunk`: that the bootstrap instrument can fail
calibration. `complete_case`: that the composite route's use of every row's `W` matters on this
law (MT3's term, in repeated sampling). `no_treatment_observation`: the `pi_A` factor (MT2's
term), seen through a wrong outcome regression, which is the only place it is first order.
`marginal_as_stratum`: that the stratum cells can see a stratum-specific effect.
`se_over_root_r`: the plausible defect of reading three draws as independent replicates. The
median rule's displacement term itself is invisible to any study cell at GLM learners and rests
on RP2 and RP3; every `rep3_*` row publishes the `se_without_displacement` ratio. The marginal
rows of `strata_crr_4k` measure the unstratified group inside a stratified fit in repeated
sampling; ST2c shows the term that reading them from the stratified fluctuation would leave.

**Comparator.** None run; no maintained package fits a projection TMLE of the CATE on a declared
basis, with strata, repeats, a missing treatment or a bootstrap. The record states the absence.

**Budget** (single-thread seconds per replicate: stacked spline fit 0.21 to 0.31 s and ensemble
fit about 37 s from `conditional_projection.py:465-500`; the composite and stratified groups at
the measured missing-outcome sibling's 0.54 to 0.69 s, `:493-494` (finding 13); in sample assumed
a fifth of stacked; the smoke replaces these):

| group | per replicate | at R = 4,400 | at R = 6,000 |
| --- | --- | --- | --- |
| `insample_2k` (201 fits) | about 12 s | 15 CPU-h | 20 |
| `insample_crr_2k` | about 20 s | 24 | 33 |
| `boot_stacked_2k` (R = 1,000) | about 44 s | 12 | 12 |
| `mtreat_*` (three groups) and `mtreat_dr_4k` (R = 1,000) | about 0.7 s | 2.7 | 3.7 |
| `strata_*` (the log ratio solves two fluctuations, about 0.7 s) | about 0.65 to 0.7 s | 1.6 | 2.3 |
| `rep3_obs_4k`, `rep3_crr_4k` | about 1.4 s | 3.4 | 4.6 |
| `rep3_sl_2k` | about 111 s | 136 | 185 |
| `rep3_null_2k`, `rep3_power_4k` | 0.6 to 1 s | 0.7 | 0.7 |
| pilots, 3,200 per arm (`rep3_sl_2k` 99, in sample 28, GLM groups 6) | | 133 | 133 |
| total | | **about 330 CPU-h** | **about 395 CPU-h** |

At R = 12,400, the top of the range, the same rows give about 660 CPU-h (`rep3_sl_2k` 382,
in sample 110, the GLM groups 22, pilots and fixed parts 146); review 2 rounds this to 700. Local
16-core queue: 21 to 25 h wall at the budgeted R, about 41 h at the top of the range. The `rep3_sl_2k` group dominates; it runs as the second
declared run if the smoke measures its cost above 1.5 times the estimate.

### 5.2 `learned-rule-ep-declared` (gated)

**Laws.** The RM30 laws of `learned-rule-ep` (`tests/studies/_learned_rule_law.py`):
`non_exceptional` and `misspecified_limit`, and `optimal_known_g` (non_exceptional, known `g`,
`estimands=["ey_optimal_rule"]`). Same outcome and treatment learners, ten outer folds,
`cv_evaluation=True`, pooled targeting, `g_bounds="auto"`, unweighted, `repeats=1`, no `id`.
Truth per replicate by the shipped rule L4 (`fit_fold_rule` refits; `truth_varies_by_replicate`).

**The two declared curves.**

- `S` (declared sieve): `LearnedRule(loss="ep", modifiers=..., sieve=Sieve(Additive(BSpline(["W1"],
  4), Indicators("W2")), size=fixed))`, a different family from the default and a fixed size, so
  no cross-validation. Its EP limit is the projection of the effect onto that member; the design
  test computes its thresholds, its regret against `d0` and its efficiency bound by quadrature
  (`tests/studies/_learned_rule_ep_law.py` extended), and asserts that the limit rule differs
  from `d0` by a regret below 0.01 SE at `n = 16,000` on `optimal_known_g`.
- `L` (declared final learner): `sieve=None` (the default sieve, size by CV) and
  `learner=HistGradientBoostingRegressor(max_depth=2, learning_rate=0.1, max_iter=100,
  early_stopping=False, random_state=...)`. A greedy learner, outside EPL's theorems (Sec 7.1),
  inside the CV size step; the stronger test of the seam. No limit is claimed.

**Cells.**

| cell | curve, law | n | family |
| --- | --- | --- | --- |
| `nonexc__S`, `misspec__S`, `optimal__S` | S at the three laws | 16,000 | `interval_calibration`, arm `__S` |
| `nonexc__L`, `misspec__L`, `optimal__L` | L at the three laws | 16,000 | `interval_calibration`, arm `__L` |
| `S_nonexc_2k`, `S_misspec_2k`, `L_nonexc_2k`, `L_misspec_2k` | primary, 1,000 replications each | 2,000 | framework defaults on the error: bias ±0.25 SD, coverage floor 0.90, SE sanity 0.80 to 1.20 |
| control `S_shrunk` | `nonexc__S` fits, SE × 0.70 | 16,000 | must fall below the band |
| control `L_fold_leak` | `L` with each fold's curve fitted on its own validation rows (the shipped `validation_row_rule` control), non_exceptional, R = 500 | 2,000 | must fail the coverage floor (the shipped control read coverage 0.008) |

`n = 16,000` is the calibration size of `learned-rule-ep`, chosen there after a 4,000-row pilot
read 6.5% excess error variance from rule learning (shipped plan rev 2.6); it is fixed here
before any pilot, so the two studies compare. Paired limit-rule fits run for the `S` cells only
(publishing `limit_estimate`, `limit_std_error`, `limit_truth`); `L` has no limit to pair.

**Arms and sizing** (finding 7). Two arms, one per declared curve, three cells each. The three
laws of one curve share an arm because the pooled reading asks one question per curve: does the
shipped CV-TMLE variance, with this curve setting the fold rules, match the spread? The interval,
its influence curve and the learners are the same across the three laws; only the law moves. The
label correlation is 0: each cell draws its own replicates from its own law on its own stream, so
the cells are independent; the between-law spread enters through `heterogeneity_bound` of the
pilots. Computed for this plan (`calibration_family_pass_probability`, true ratios 1, `tau = 0`):
R = 4,000 with 1,400-draw pilots per cell (the shipped size pilot's count, predictive SD of the SE
ratio about 0.019), 3,600 with 2,400-draw pilots; the review also reads 4,000 at the registered
T51/T51.optimal ratios (0.999, 1.008, 0.985). As a stress case with label correlation 0.5 (if the
cells shared draws), 4,800 and 4,000. **Declared pilots 1,400 per cell; budgeted R 4,800.** The
design test computes R from the pilots and rebudgets above 4,800 (5.0). The declared reading of
shipped plan rev 2.7 carries over: a cell red above the band whose paired limit-rule fit reads an
SE ratio above 1 by about the same amount reads as the fixed-rule CV-TMLE's conservative variance
(reporting, owner P1 until PR 4 and then F42, no row change for that law), and for `L` cells,
which have no pair, a red row is a defect suspect.

**Comparator.** None: no maintained package fits a CV-TMLE of the value of an EP rule (as the
shipped study records).

**Budget** (the shipped calibration ran about 15 s per replicate at 16,000 with the CV size
step and the paired fit, `learned-rule-ep` 90 CPU-h over 21,600 replicates; `S` skips the CV
size step, about 5 s with its pair; `L` adds the boosting fits inside the size step, about 30 s,
to be replaced by the smoke):

| part | at R = 4,000 | at R = 4,800 |
| --- | --- | --- |
| `S` calibration, 3 × R × 5 s | 17 CPU-h | 20 |
| `L` calibration, 3 × R × 30 s | 100 | 120 |
| pilots, 3 × 1,400 × 5 s + 3 × 1,400 × 30 s | 41 | 41 |
| primaries and controls | 6 | 6 |
| total | **about 164 CPU-h** | **about 187 CPU-h** |

Local 16-core queue: about 10 to 12 h wall. **Fix-3 PR 2 and PR 3 are on main (2026-11-18)** (section 7): the
Fix-3 default flip moves the Wald scale of bounded binary means, which the learned-rule value is
(`ey_learned_rule` has `bounded="mean"`, `targets/builtin.py:1057-1058`, and the RM30 laws draw
binary `Y`).

### 5.3 Totals

| study | CPU-hours | where | blocks |
| --- | --- | --- | --- |
| `projection-compositions` | 330 to 395 at pilot ratios of 1 (budgeted 395); up to about 660 at pilot ratios within ±0.02 of 1 | local queue (one or two runs) | PR 1 |
| `learned-rule-ep-declared` | 164 to 187 (budgeted 187) | local queue (Fix-3 on main) | PR 1 |
| total | **about 495 to 580 budgeted; up to about 850 at the top of the range** | 31 to 37 h wall on 16 cores; up to about 53 h | |

Both budgets follow the rebudget rule of 5.0: the design test's computed R replaces the budgeted R
when it is larger, and the queue item is sized to it.

## 6. Docs (PR 1)

| page | change |
| --- | --- |
| `docs/technical-reference/conditional-effects.md` | new sections "Missing treatments", "Baseline strata", "Repeated splits" and "Bootstrap" after "Weights, clusters and missing outcomes" (`:449`): estimand, conditions, curve, remainder verdict, what each consumer reads on a repeated fit (a table as `inference.md:192-197`, with `se_without_displacement`); the strata section states the marginal relation `beta = M^{-1} sum_s p_s M_s beta_s` and why the log ratio reads its marginal names from a second, unstratified fluctuation while the difference scale reads them from the stratified one (2.2); refusal table rows (`:490-524`) replaced; status table (`:526-545`) gains the new rows; evidence paragraphs for both studies |
| `docs/user-guide/conditional-effects.md` | short reader-facing paragraphs: rows with an unrecorded treatment (in-sample fit), per-stratum effects beside the overall ones, repeating the split, and the bootstrap; plain words, linking the technical page for refusals and status |
| `docs/technical-reference/method-evidence/conditional-projection.md:217` | the sentence "`strata=`, ..., missing treatment values, repeated out-of-fold fits and the bootstrap refuse before fitting" names only what still refuses and links `projection-compositions` |
| `docs/technical-reference/method-evidence/learned-rule-ep.md:222-223`, `:356` | a declared sieve or final learner no longer reads experimental on the EP rule; link `learned-rule-ep-declared` (the EP curve's own experimental labels stay) |
| `docs/technical-reference/point-treatment-tmle.md` (EP rule learner subsection, `:1620-1680`) | declared sieve and learner read supported; the limit table of 2.5; `rule_disagreement` on EP fits; the exceptional-law paragraph names F27 and X11 (f2b) as 1.4 (g4) states |
| `docs/technical-reference/cv-tmle.md:185-217` | the repeat rule: a projection fit gets `covariance()`, the test, the curve and the band by the longitudinal rules; the "no mean option" sentence keeps its learned-rule exception |
| `docs/technical-reference/inference.md:655-697` | the repeated point-fit refusal of `covariance()` now names the projection exception; the bootstrap paragraph lists `T49.in_sample` and `T50.in_sample` and the F2 reason |
| `docs/architecture-invariants.md:290` | the status table's `median_covariance` entry covers point projection fits under repeats as well as longitudinal repeats |
| `docs/technical-reference/dr-tmle/theorem.md:334-337` | "A regime mean and an arm-indexed msm= coefficient" adds the projection coefficients |
| `docs/technical-reference/scope-and-refusals.md`, `evidence.md` | refusal and instrument rows |
| `docs/technical-reference/method-evidence/projection-compositions.md`, `learned-rule-ep-declared.md` | new evidence pages (generated tables), with the declared readings |
| `docs/technical-reference/method-evidence/validation-grid.md`, `index.md` | grid rows |
| `docs/references.md:241-251` (CCDDHNR) | add the projection to where the matrix rule is applied |
| `docs/roadmap.md` P1 (`:1823-1854`) | the composition paragraph drops missing treatments, `strata=`, `repeats` and the bootstrap, and "an interval for an EP rule fitted with a declared sieve= or learner="; the evidence paragraph keeps the rest. The table row (`:107`) is unchanged until PR 4 |
| `docs/roadmap.md` F27 (`:2591`) | the exceptional-law row adds "the EP rule reads coverage 0.901 and SE ratio 0.833 at n = 2,000 (`learned-rule-ep`)" |
| `docs/roadmap.md` F2 (`:2205-2211`) | correct the stale sentence "A cross-fitted point-treatment fit prints its bootstrap as a diagnostic": the code publishes it under its names, labelled experimental (`tmle.py:1186-1200`, `inference.md:684-688`) |
| `tests/prose-report.md` | refreshed ledger with `accepted:` reasons |

Generated texts changed in code (3.6): the T49/T50 common limit (`_support_rows.py:3305-3308`),
T51 `ep_limits[0]`, and the new rows' limits.

**When P1 leaves `docs/roadmap.md`.** In PR 4, once PR 2 and PR 3 have merged: the P1 section and
its table row are deleted, R7-ct, R8, the non-TMLE method refusals and the EP curve sensitivity
rows are recoded as 1.4 says, the theory-blocked claims (EP curve interval R1, CV sieve size,
greedy final learner) move to F42 (8.6), and the `reporting` owner of any red row of the two PR 1
studies moves from P1 to F42. Until then each remaining refusal keeps naming P1.

## 7. Order of work and dependencies

1. Plan review 2 (this revision), then the study design review of 5.1 and 5.2 (`guide/studies.md`
   step 2).
2. Code 3.1 to 3.6 and the fast tests of section 4; `nox -s docs`; the fast suite.
3. Pilots: the GLM groups on the cloud; the expensive pilots (`insample_2k`, `insample_crr_2k`,
   `rep3_sl_2k`, `learned-rule-ep-declared`) as a local queue item. Design tests compute R.
   Declaration commits.
4. Smoke on the cloud (two replicates per group). Local queue items for both declared runs;
   `learned-rule-ep-declared` (Fix-3 PR 2 and PR 3 merged 2026-11-18; design review 3 resolved).
5. Read, register, docs, merge PR 1.

Dependencies:

| row | relation |
| --- | --- |
| Fix-3 (in flight, PR 1 implementation) | its PR 2 flips the default Wald scale of bounded binary means and differences library-wide (decision E1). `learned-rule-ep-declared` reads a binary learned-rule value, so it runs after Fix-3 PR 2 merges. Settled for the projection: Fix-3 rule (b) keeps working-model coefficients on a binary outcome at today's reference, and its site list leaves the heterogeneity test and `ProjectionCurve` unchanged (`git show 6019021:rows/Fix-3/plan.md:61`, `:537-538`), so `projection-compositions` does not wait |
| X53 (c) | owns the cross-fitted missing-treatment projection; no dependency for PR 1. When X53 (c) ships, the projection's cross-fitted route follows with its own cell |
| X11 (f2b), F27 | own the exceptional-law claim; P1 only edits their text |
| F2 | owns the cross-fitted bootstrap; P1 cites it in a label |
| X98 | owns score-assessment compositions; `assess_score` with a missing treatment is refused there |
| F42 (to reserve when this plan is accepted) | receives the theory-blocked EP claims and the reporting owner in PR 4 |
| fixes first (`TRACKER.md` priority) | the local queue runs fix studies first; P1's items wait their turn |

## 8. Open questions

8.1 **Median or mean for repeated projection fits?** Settled by review 1: the median (2.3). It
resists an outlying draw on a sparse basis term, carries the split adjustment, and reuses shipped
and registered machinery. The red-cell reading uses `se_without_displacement` (5.0).

8.2 **Should a repeated point fit's `covariance()` open for the arm MSM too?** Settled: not in this
row; P1's scope is the conditional contrast, and the MSM keeps its refusal (`msm.py:1684-1694`).
`DrawProjection` is written generically so a later change is small.

8.3 **Record the Z-estimator argument for the in-sample bootstrap?** Settled: state the argument
in the conditional-effects page as the package's own reasoning (marked so), add no citation, and
link roadmap X55 (a) (`docs/roadmap.md:1263-1270`), which already names Tang and Westling (2024)
Theorem 3.4 as the base of the in-sample finite-dimensional case, so the page does not imply a
read source. Asking the local research thread to read that theorem first-hand stays optional;
nothing in PR 1 waits on it.

8.4 **Measure `L` with the default CV sieve or a fixed one?** Settled: the default CV sieve (5.2).
It puts the declared learner inside the size step, the more complex path; a fixed sieve with a
learner then reads supported by the same row, as the key holds neither.

8.5 **Support any declared final learner once `L` passes, or only the measured class?** Settled:
any, matching the blip-learner rows, whose keys hold no learner (`_support_rows.py:836-860`,
`:1425-1432`). T51's limit sentence: "A declared sieve or final learner is measured with a
fixed-size B-spline sieve and with a shallow gradient-boosting final learner (max_depth=2). The
interval needs the fold rules to converge to a fixed rule (C3), which is a condition on the
user's learner that the package cannot check; a more variable learner may need a larger n."

8.6 **Where do the theory-blocked EP claims go when P1 leaves?** Settled: one future-investigations
row, F42 "EP learner theory" (the next free ID at `TRACKER.md:104`), with EPL Sec 5.1 and 7.1 as
the missing arguments; it holds the EP curve interval (R1), the CV sieve size, a greedy final
learner on the curve, and the reporting owner of the PR 1 studies' red rows. The coordinator is
asked to reserve F42 when this plan is accepted, not in PR 4 (finding 17).

8.7 **Is `rep3_sl_2k` worth its cost (about 235 to 285 CPU-h with its 3,200-draw pilot)?**
Settled: yes. The GLM cells cannot see the split displacement, so without it no cell measures the
median rule where it matters, and study cost never justifies the weaker design.

8.8 **Should `boot_stacked_2k` run at all, given it cannot change a label?** Settled: yes, as a
reporting cell (12 CPU-h); the experimental label then cites a measured projection reading
rather than the ATE's.
