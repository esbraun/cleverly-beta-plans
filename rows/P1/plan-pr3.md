# P1 plan, PR 3: the projection by DR-TMLE and per-arm C-TMLE, and the truncation curve, refutations and omitted-variable bound of a projection (rev 2)

Row P1 of cleverly-tmle `docs/roadmap.md` ("P1. EP learner", lines 1674-1720 at `8a1f61b6`). This
file plans PR 3 in full. Its scope is parts (c) and (d) of `rows/P1/plan.md` 1.1 and 1.4. It is
self-contained. Where it cites `plan.md` or `plan-pr2.md` it names the section, and where they
disagree with this file for PR 3, this file wins. PR 2 merged as cleverly-tmle #738 (main
`8a1f61b6`), so PR 3 builds on the CDE projection, the band rows and `CDE_CURVE_TOOLS_REFUSAL`.

Every code anchor is `file:line` at cleverly-tmle `origin/main` `8a1f61b6`. Each one was checked in
a detached worktree of that commit
(`/tmp/claude-0/-home-user/f9635f3d-2d15-5643-88e8-7d8ff09fe129/scratchpad/wt-pr3`). The figures
were computed by the scripts in `scratchpad/p1pr3/`, which the section quoting each figure names.
Rev 2 figures for law P's wrong outcome regression were recomputed by the review's
`scratchpad/pr3review/lawP_AW1.py`, `bp.py` and `size.py` and by `p1pr3/da_AW1.py`; the
"Revision 2" table at the end lists every change.

Sources are cited as follows:

- "BCLG" is Benkeser, Carone, van der Laan and Gilbert (2017), *Biometrika* 104(4):863-880. The
  shipped DR-TMLE contract reads it at Theorem 1 and Appendices A and B
  (`docs/technical-reference/dr-tmle/theorem.md`).
- "BCvdL" is Benkeser, Cai and van der Laan (2020), *Statistical Science* 35(3):484-495. The
  shipped per-arm C-TMLE reads it at the preprint arXiv:1901.05056v1 locators
  (`docs/technical-reference/collaborative-tmle.md:731-822`).
- "CCNSS" is Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis (2026), *Review of Economics and
  Statistics*, doi:10.1162/REST.a.1705. The package read the online appendix and arXiv:2112.13398v6
  (`docs/references.md:2057-2064`; `validation-methods.md:1373`).
- "The projection" is the shipped `ConditionalContrast(..., model=basis)`.

Decisions in force, not reopened here:

- everything in `plan.md`'s header and revs 2 to 2.2;
- `plan-pr2.md` rev 3, and the coordinator's answers recorded in its section 11;
- the point-reading fallback at a family target of 0.95 (Eric's choice for PR 2, kept here);
- the theory rule of `docs/architecture-invariants.md` ("Theory and comparators");
- the linear-remainder rule of `guide/science.md:34-44`.

## Lessons carried from PR 2

| lesson | source | where this plan applies it |
| --- | --- | --- |
| list every path a deleted refusal opens, each with a test and a label or a refusal | `plan-pr2-review.md` S7; `impl-review-pr2.md` S1 (three compositions were missed) | 1.6 |
| the composition a study registers needs its own exact-law test, on the route it registers (per-arm, not pooled) | `impl-review-pr2.md` S2 and R1 | 4.1, 4.2 |
| a witness or control must move the estimator that is actually run (the TMLE limit, not the one-step), and its expected value must be computed for that estimator | `plan-pr2-review.md` B1, S5 | 2.1, 5.1, 5.3 |
| a guard that protects a public entry is a `CapabilityError` at that entry, not an assertion | `plan-pr2-review.md` R2 | 3.1, 3.3 |
| a design test must read the rule the code runs; heterogeneity inside one arm gives no budget | `plan-pr2-review.md` S2; `learned-rule-ep-declared` pilot (`progress.md`, 2026-11-19) | 5.4, 6 |
| a computed witness can vanish by symmetry: a linear-in-`W2` mechanism error barely moves the slope of `Linear(W1)` on law P (0.03 SD), and a wrong GLM that keeps `A W1` barely moves the slope's plug-in (-0.15 SD) | this plan's own computation (`lawP.py`); `plan-pr3-review.md` S1 | 5.1, 5.3 |
| smoke every new group before sizing; label cost figures unsmoked until then | `plan-pr2-review.md` S12 | 5.6 |
| the fallback is declared before the pilot, with a family target, on either side of 1 | `plan-pr2-review.md` S3, S4, R5 | 5.0 |
| a fallback path catches only the no-budget error and checks that `pilot_2` ran | `impl-review-pr2.md` S6 | 5.0 |
| name the exact refusal, status and support-row texts in the plan | coordinator, 2026-11-21 | 1.3, 1.5, 3.1, 8 |

## 0. Sources read

| source | what this plan takes from it |
| --- | --- |
| `docs/technical-reference/dr-tmle/theorem.md:8-145, 416-716` | the objects, Theorem 1, the known-mechanism case, the remainder terms. The section "The conditioning terms are linear in one error" (`:463-570`) gives the H1/H2 case table and the release claim. Also "A parametric mechanism makes the interval conservative" (`:664-693`) |
| `docs/technical-reference/dr-tmle/supported-estimands.md:1-80` | DR-TMLE covers arm means and reference contrasts only; the two-arm route tilts `g_1` along a two-column covariate |
| `guide/linear-remainder-audit.md` | the pattern, the identity `P_0[(F_0 - E[F_0 given index_0])(index_0 - index_n)/index_n]`, and what a detecting cell needs |
| `src/cleverly/estimators/drtmle.py:351-382, 385-, 679-711, 895-911` | `drtmle_axis_refusal`, the class, the status hook, the axis refusals |
| `src/cleverly/estimators/reduced.py:442-` | `fit_reduced`, one set of reduced regressions per arm |
| `tests/studies/drtmle_one_wrong.py:1-120, 136-260, 351-420, 481-552` | law L, its quadrature, its outcome limit, the level-set mean, the offset learners, the remainder proxy (each term enters "with a plus sign, so its mean predicts the bias") |
| `docs/technical-reference/collaborative-tmle.md:731-822` | the per-arm outcome-adaptive design, the curve of BCvdL Theorem 1, the measurability step, condition (v) |
| `src/cleverly/estimators/ctmle.py:634-655, 709, 780-791, 892-` | `is_per_arm_oat`, the parametric predicate and its `effect_modification=None` requirement |
| `src/cleverly/sensitivity/omitted_variable.py:1-137, 405-430, 632-700, 2000-2130` | the CCNSS scope, the axis refusals, the MSM coefficient representer `e_j' M^{-1} H(A, W)` with the `M`-hat curve term |
| `docs/technical-reference/validation-methods.md:874-960` | the regime, shift and MSM bound table, and the tests that pin it |
| `src/cleverly/validation/refute.py:1-80, 1091-1105` | the refutation catalog and `_refuse_projection` |
| `src/cleverly/sensitivity/positivity.py:1200-1230, 1424-1500` | the truncation curve; `_reported_beta` already reads a projection's coefficients |
| `src/cleverly/assessment.py:348, 392-411, 784-820, 1040-1060, 5666-5700, 5856-5869` | the method families, `projection_sensitivity_refusal` (R9), the curve-family rows, `_refuse_on_projection`, `curve_sensitivity_refusal` |
| `src/cleverly/study.py:6202-6247` | `_effect_modification_methods`: every method but `tmle` and `ep` refuses with "{name} has no projection target for a conditional contrast." |
| `rows/P1/impl-review-pr2.md`, `rows/P1/plan-pr2-review.md` | the lessons above |

**Probes run for this plan** (scratch scripts, no code edited):

- `p1pr3/probe_engine.py`. The engine `DRTMLE(effect_modification=...)` and
  `CTMLE(effect_modification=...)` refuse today, but only by accident. With the default
  estimands they refuse ATT and ATC. With `estimands=["cate_projection"]` they raise "do not
  belong to a fit without interventions=, ...". Neither text says that no projection route
  exists. PR 3 replaces both with explicit routes and refusals (1.6).
- `p1pr3/probe_trunc.py`. On a TMLE projection fit, `diagnostics`/`sensitivity`
  `truncation_curve()` already runs and returns `TruncationCurve(16 rows, ...)`. The point-family
  row is available (`test_projection_composition_operations.py:71`). Only the curve-family row
  refuses (`assessment.py:797-810`).

## 1. Scope

### 1.1 What PR 3 ships

| part | what changes | label after PR 3 |
| --- | --- | --- |
| (c1) DR-TMLE | `method="drtmle"` fits `ConditionalContrast(..., model=basis)` on the difference scale, with one block of reduced regressions per basis term | with a declared known treatment mechanism on complete data, the interval ships (`influence_curve`), and the in-sample `("Q", "g")` fit is measured (`T49.drtmle.known`). With an estimated mechanism the interval is withheld (new status `reduced_regression_plugin`) and the point reads measured on the registered key (`T49.drtmle`) |
| (c2) per-arm C-TMLE | `CTMLE(strategy="oat", oat_design="per_arm")` fits the projection on both scales, points only | `generated_design_plugin` (shipped status); the in-sample point is measured on `T49.ctmle_oat` |
| (d1) truncation curve | the curve-family row routes a projection curve to its producing fit's truncation curve; EP curve redirected | the curve's rows inherit the producing fit's status |
| (d2) refutations | `refute` runs on a projection fit of any admitted method | readings without verdicts, as for any configuration no evidence row covers |
| (d3) omitted-variable bound | `omitted_confounding`, `robustness_value`, `elements`, `benchmark`, `contour` on a difference-scale projection coefficient, with the representer `e_j' M^{-1} phi(V) sum_a s(a) 1{A=a}/g_a` | point bound supported as for the MSM axis; limits descriptive (no `ovb_limit` row) |
| (d4) the other sensitivity rows | the E-value, the missingness tilt, `tipping_gamma`, `simulated_confounding`, `marginal_bounds` | refused with specific texts (1.3, 1.5) |

### 1.2 PR 3 in one paragraph each

**(c1).** The projection's difference-scale coefficients are `beta = M^{-1} psi` with
`psi_j = sum_a s(a) E[phi_j(V) Qbar(a, W)]`. Each `psi_j` is a known-weight mean of the arm
regressions. BCLG Theorem 1 is stated for `E[Qbar(a, W)]`. With a known bounded weight `f(W)` the
proof runs with `f` multiplying every term, and the reduced regressions read `f` in their targets.
The DR-TMLE projection therefore fits one block of reduced regressions per basis term, in place of
one per arm. Its remainder has the linear-remainder form (`guide/science.md:34-44`). So the
interval ships only where the conditioning term vanishes and a fit can check it, which is a
declared known mechanism. Everywhere else the point ships with a withholding status. A registered
detecting cell (`dr_slow`, non-H1, level-set-breaking mechanism error) shows the term.

**(c2).** The per-arm outcome-adaptive C-TMLE supplies, for each arm, the propensity
`G_n(a given Qbar_n(a, W))`. The projection's submodel reads it in place of `g_n(a given W)`. The
point is consistent when `Qbar_n` is. BCvdL's interval needs condition (v), which fails for an
estimated outcome regression (`collaborative-tmle.md:770-790`). Once `phi(V)` enters the covariate,
the measurability step (`Q*(a, .)` a function of `Qbar_n(a, W)` alone) also fails. So points only,
under the shipped `generated_design_plugin` status. The study gates the point's bias.

**(d).** The point-family truncation curve of a projection fit already runs. PR 3 routes the
curve-family row to it, and redirects the EP curve's row. Refutations refit the estimator and add
no claim: PR 3 deletes `_refuse_projection` and supplies the projection's plasmode truth. The
omitted-variable bound of a difference-scale coefficient is a linear functional of `Qbar` with a
Riesz representer. CCNSS Theorem 2 covers linear functionals, and the shipped bound already
applies it to the identity-link MSM coefficient, with the same `M^{-1}` structure
(`validation-methods.md:921-960`). The log-ratio coefficient is not linear in `Qbar` and refuses,
as a non-identity MSM does.

### 1.3 Refusals lifted or replaced

| key | anchor | text today | what replaces it |
| --- | --- | --- | --- |
| the generic method refusal | `study.py:6234-6246` | "{record.name} has no projection target for a conditional contrast." alternative "Fit method='tmle' with model= declared." | `drtmle` and `collaborative_tmle` get availability rules (3.1 step 2). Every other method keeps this text. PR 4 recodes it (`plan.md` 1.4 (c)) |
| R9 on `refute` of a point projection fit | `validation/refute.py:1098-1105`; `assessment.py:812-820` (curve row) | "refute is defined for a mean or a contrast of means, and a working-model coefficient of a conditional contrast has no derivation of it." | point fit: deleted (3.4). Curve family: refute refuses with R-curve-refute (1.5), because a curve is not a fitted estimand |
| R9 on the omitted-variable bound of a point projection fit | `omitted_variable.py:421-422`; `assessment.py:5856-5869` | "the omitted-variable bound is defined for a mean or a contrast of means, ..." | difference scale: admitted (3.5). Log ratio: R-ovb-ratio (1.5) |
| R9 on `evalue` of a point projection fit | `assessment.py:5856-5869` | as above | R-evalue-slope and R-evalue-constant (1.5) |
| the curve-family truncation row | `assessment.py:797-810` | "truncation_curve retargets one arm-indexed parameter at each bound, and no retargeting of a projection's coefficients across bounds is built." | projection curve: routed to the producing fit (3.3). EP curve: R-curve-ep (1.5) |
| the accidental engine refusals | `estimators/drtmle.py` (ATT/ATC check); the axis check (`tmle.py:5270-5292`) | "DRTMLE does not support estimand(s) ['att', 'atc'] ..."; "estimand(s) ['cate_projection'] do not belong to a fit without interventions=, ..." | an explicit engine route for the admitted fits, and the 1.5 refusals for the rest (3.1 step 4) |

On a projection curve (the curve family), only the `truncation_curve` row and the `refute` row
change. The curve-family omitted-variable, E-value and other sensitivity rows keep their shipped
refusals (`assessment.py:5666-5700`): a curve is computed from a fit, and the bound is run on that
fit's coefficient.

### 1.4 Refusals that stay, and why

| refusal | anchor | why it stays |
| --- | --- | --- |
| R9 on `missingness`, `tipping_gamma`, `simulated_confounding`, `marginal_bounds` of a projection | `assessment.py:392-411` | no derivation read for a working-model coefficient. The MNAR tilt and `tipping_gamma` derive arm means under a tilted response law. `simulated_confounding` refits under a simulated common cause of arm means. The marginal sensitivity bounds (`marginal.py`) are matched to `dvds.binary` for the ATE. Text unchanged; PR 4 recodes |
| `DRTMLE` refusal of `intermediate=` | `drtmle.py` (before its nuisances; `linear-remainder-audit.md` names it) | unchanged; the CDE projection by DR-TMLE has no reductions |
| `drtmle_axis_refusal` for `msm=` and the others | `drtmle.py:351-382`, `:909-911` | X50 owns the DR-TMLE MSM. PR 3 adds the effect-modification axis only |
| DR-TMLE fold-wise targeting and `cv_evaluation` | `drtmle.py:895-907` | inherited, text unchanged |
| the OVB premise refusals of `drtmle` and selecting C-TMLE fits | `sensitivity/omitted_variable.py:102-104`; `validation-methods.md:982-997` | inherited, with the `assume_consistent_mechanism=True` point bound (3.5) |
| `per_arm_parametric_support` refusing on the effect-modification axis | `ctmle.py:788-791` | its stacked interval solves the arm-mean equations, not a projection; it keeps refusing, so C-TMLE projections take `generated_design_plugin` |
| `EP_*` refusals, `CDE_CURVE_TOOLS_REFUSAL`, R-int-strata, X53, F33, X63, X28 | as `plan-pr2.md` 1.4 and 1.5 | unchanged |

### 1.5 New refusals, statuses and texts

All are raised before any learner, as `CapabilityError.from_refusal`. "P1 then F42" means owner P1
until PR 4, which moves them with the other P1 compositions.

| key | where | reason, roadmap | text | alternative |
| --- | --- | --- | --- | --- |
| R-dr-ratio | DRTMLE availability (3.1 step 2) and `DRTMLE.check` | `IMPLEMENTATION_GAP`, P1 then F42 | "DRTMLE fits a projection on the difference scale only. A log-ratio coefficient weights the arm regressions by expit(phi(V)'beta), which moves with the coefficients, so its reduced regressions would regress on a target the fit changes, and no derivation here covers that." | "Fit scale='difference' with method='drtmle', or the log ratio with method='tmle'." |
| R-dr-bivariate | as above | `IMPLEMENTATION_GAP`, P1 then F42 | "DRTMLE fits a projection with reduction='univariate' only. The bivariate reduction conditions on (Qbar, g), and no derivation here says what it must condition on when each basis term weights the target." | "Use reduction='univariate'." |
| R-dr-missing | as above, when `data.has_missing_outcome or data.has_missing_treatment` | `IMPLEMENTATION_GAP`, P1 then F42 | "DRTMLE fits a projection on complete outcomes and treatments only. The randomized missing-outcome and composite routes would need one block of reduced regressions per basis term over the response or composite mechanism, and none is built." | "Fit method='tmle' with model=: missing outcomes in sample or cross-fitted, a missing treatment in sample." |
| R-dr-strata | as above, when `data.has_strata` | `IMPLEMENTATION_GAP`, P1 then F42 | "DRTMLE fits a projection without strata=. The stratified projection fluctuation has no reduced regressions per stratum and basis term." | "Fit method='tmle' with strata=, or add the stratum to the basis as a modifier." |
| R-dr-one-step | as above, when `targeting="one_step"` or `evaluation=` is set | `IMPLEMENTATION_GAP`, P1 then F42 | "DRTMLE fits a projection with the iterative alternation and no evaluation companion. The one-step update and the companion carry one scalar per arm, and the projection needs one per arm and basis term." | "Use targeting='iterative' and drop evaluation=." |
| R-ct-strategy | C-TMLE availability (3.2 step 1) and `CTMLE.check` | `IMPLEMENTATION_GAP`, P1 then F42 | "Only the per-arm outcome-adaptive C-TMLE (strategy='oat', oat_design='per_arm') fits a projection, as a point estimate. A selector path chooses its treatment model by the loss of the arm means, and the shared design's vector mechanism has no derivation for a weighted target." | "Use CTMLE(strategy='oat', oat_design='per_arm'), or method='tmle' with model=." |
| R-ct-data | as above, when `data.has_strata`, `has_missing_outcome` or `has_missing_treatment` | `IMPLEMENTATION_GAP`, P1 then F42 | "The per-arm outcome-adaptive C-TMLE fits a projection on complete, unstratified data only. Its point contract for strata and missing data covers the arm means." | "Fit method='tmle' with model=." |
| R-curve-refute | curve-family `refute` row (`assessment.py:812-820`) | `API_REDIRECTION`, no roadmap | "refute refits an estimator and compares one reported estimate. A curve is computed from a fit and reports no estimand of its own." | "Run refute on the fit that produced the curve, naming a coefficient such as 'cate_projection[W1]'." |
| R-curve-ep | curve-family `truncation_curve` row of an EP curve | `IMPLEMENTATION_GAP`, P1: the shipped reason and roadmap of the row it replaces (11.5) | the shipped text of `assessment.py:797-810`, unchanged, scoped to an EP curve. The curve sensitivity rows of an EP curve keep `curve_sensitivity_refusal` (`assessment.py:5666-5700`) unchanged. PR 4 recodes both to `API_REDIRECTION`, with the draft text "An EP curve carries no influence curve, so it has no truncation curve and no sensitivity analysis. The projection on the same basis is the estimand these analyses are defined for." | shipped: "Refit the projection at the bounds you want to compare, with g_bounds=." |
| R-ovb-ratio | `omitted_variable._refuse_axis_configuration` (`:642-678`), effect-modification branch, through the shipped `_axis_gap` (`:632-639`) | `IMPLEMENTATION_GAP`, X82, as the non-identity MSM (11.4) | "the omitted-variable bound covers a projection coefficient only in its basic form, and a log-ratio coefficient is not linear in the outcome regression, so the linearized bound it would need is not derived." | `_axis_gap`'s shipped `NO_ALTERNATIVE` |
| R-ovb-strata | as above, when the fit has `strata=` | `IMPLEMENTATION_GAP`, P1 then F42 | "the omitted-variable bound of a projection coefficient is not built for a stratified projection, whose stratum and marginal coefficients read different representers." | "Fit the projection without strata=, with the stratum in the basis." |
| R-evalue-slope | `evalue` row of a projection fit | `INVALID_DECLARATION`, no roadmap | "An E-value maps a risk ratio, and a working-model coefficient of a conditional contrast other than the constant term on the log-ratio scale is not one." | "Bound the CATE projection with omitted_confounding() on scale='difference'." |
| R-evalue-constant | the same row, for a log-ratio fit whose basis is the constant alone | `API_REDIRECTION`, no roadmap | "The constant term of a log-ratio projection on the constant basis is the marginal log risk ratio." | "Identify RiskRatio() on the same study and run the E-value there." |

**New inference status `reduced_regression_plugin`** (`_inference_status.py:79-97` list, a
`StatusRecord` at `:500-`), taken by a DRTMLE projection fit with a non-empty guard and an
estimated treatment mechanism:

- `plain_reason`: "DR-TMLE fits its extra regressions on the fitted values of an estimated
  treatment model. Its estimate of a projection coefficient can then carry a bias of the same
  order as that model's error, unless conditions hold that no fit can check. The point estimate
  stands. For an interval, pass the known treatment probabilities, or fit method='tmle' with
  model=."
- `reason`: "A DRTMLE fit of a conditional contrast's projection with an estimated treatment
  mechanism reports no confidence interval, p-value or standard error. For each basis term its
  remainder holds P_0[(phi_j (Qbar_0 - Qbar) - E[phi_j (Qbar_0 - Qbar) | g_0]) (g_0 - g_n) / g_0],
  which is linear in g_n - g_0 (docs/technical-reference/dr-tmle/theorem.md, 'The conditioning
  terms are linear in one error'). It vanishes when the mechanism is declared known, when g_n
  keeps the level sets of g_0, when phi_j (Qbar_0 - Qbar) is a function of g_0, or, with a wrong
  treatment model, when the error of Qbar_n is a function of Qbar_0. No fit can check the last
  three. The scalar DR-TMLE keeps its interval under a contract that predates the rule of
  guide/science.md; theorem.md's route table records both. The plug-in standard error remains as a diagnostic under plugin_std_error
  and plugin_interval."
- `assessment_note`: "the plug-in interval is not valid inference here: the treatment mechanism is
  estimated, and the conditioning term of the reduced regressions cannot be checked".
- `bootstrap_note`: "a diagnostic: the bootstrap resamples the same estimator, so its range rests
  on the same remainder".
- `diagnostic_noun`: "reduced-regression plug-in diagnostic".
- `reopened_by`: "P1" until PR 4, then "F42" (11.2, coordinator's answer).
- `alternative`: "Pass treatment_probabilities= on complete data, or fit method='tmle' with
  model=."

The status is resolved through `precedent_status` with the shipped hook
(`drtmle.py:679-711`), so `estimated_weight_plugin` and the cluster statuses keep their order.
`guard=()` is the plain TMLE, bit for bit (`supported-estimands.md:72-80`), and keeps
`influence_curve`.

### 1.6 Every path the deleted refusals open

Each row gets a fast test (4.x). "experimental" means the fit runs and matches no support row.
The roadmap's acceptance asks for "a registered study for each composition that ships"
(`docs/roadmap.md`, P1 "Acceptance"). As in PR 1 and PR 2, an experimental composition is recorded
with owner P1 then F42.

**DR-TMLE projection** (opened by the `study.py:6234-6246` deletion for `drtmle`, and by the new
engine route):

| composition | outcome | test |
| --- | --- | --- |
| difference, guard `("Q","g")`, univariate, in sample, known mechanism, complete binary outcome | measured, interval (`T49.drtmle.known`) | exact law (4.1); `dr_known_4k` |
| the same with an estimated mechanism | measured point, interval withheld (`T49.drtmle`) | exact law at the oracle mechanism; `dr_both_4k` |
| cross-fitted, either `reduced_crossfit` | experimental, status by mechanism | exact law with the six-copies fold trick (`impl-review-pr2.md` S1) |
| guard `("Q",)` or `("g",)` | experimental, status by mechanism | exact law, and the reported curve subtracts only the solved corrections |
| guard `()` | experimental, `influence_curve` | equals the TMLE projection bit for bit |
| `repeats` above 1, full-refit bootstrap | experimental | fits; bootstrap reads the status's bootstrap note |
| fixed weights, clusters | experimental | exact law with weights against duplicated rows; the cluster sum of the curve |
| a pair of a multi-arm treatment | experimental | exact law on `tests/discrete_law_multi.py` |
| `randomized=True` on complete data | as its mechanism: declared probabilities read known, else withheld | the status on each |
| continuous outcome with `q_bounds` | experimental | fits |
| log ratio; bivariate reduction; missing outcome or treatment; strata; one-step or evaluation | refused: R-dr-ratio, R-dr-bivariate, R-dr-missing, R-dr-strata, R-dr-one-step | refusal before any learner |
| intermediate; `msm=` and the other axes; fold-wise targeting | refused, shipped texts | refusal text |
| `diagnostics.corrections()` on a DRTMLE projection fit | opened by the point-family `corrections` row (`assessment.py:451-457`, `methods=("drtmle",)`), whose `correction_check` (`validation/drtmle.py:587-`) recomputes one scalar correction per arm today. It gains a term index: one row per arm and basis term, each identity checked per term (3.1 step 8) | exact law: every `P_n D_A,j,a` and `P_n D_Y,j,a` below tolerance after targeting; on the 4.1 law P draw, nonzero before |
| the curve-family `corrections` row of a DR-TMLE curve | its text (`assessment.py:784-796`, "a projection curve is fitted by TMLE ... and neither solves doubly-robust correction equations") is false for a DRTMLE producing fit. Routed to the producing fit's `corrections`, as the truncation row (3.3); TMLE and EP curves keep the row, reworded to "a projection curve fitted by TMLE and an EP curve fitted by one debiasing regression solve no doubly-robust correction equations" | equals `fit.diagnostics.corrections()`; the TMLE and EP curve texts |
| `curve.diagnostics` on a DR-TMLE curve | refused: new text R-dr-tools, "The held-out curve checks rebuild the TMLE pseudo-outcome from the fit's nuisances, and a DRTMLE projection's estimate also solves the reduced-regression equations, which they would not reproduce." (`IMPLEMENTATION_GAP`, P1 then F42). Raised only where the producing fit is held: `EffectCurveResult.diagnostics` (`effect_curves.py:733-735`, `self.fit`) | refusal before any learner |
| `study.assess_score`, `study.targeting_curve`, `score_assessment`, the pooled targeting fit, on a study whose projection was fit by DRTMLE | unchanged: each fits its own `TMLE` (`study.py:5700-5765`, `:5875-5935`) or receives `data` only (`effect_curves.py:1887-1889`, `_pooled_targeting.py:225-229`), so none reads the DRTMLE fit. The CDE refusal stays at `effect_curves.py:1889`, `_pooled_targeting.py:229`, `study.py:5711`, `:5886` | each runs and reports the TMLE reading |

**Per-arm C-TMLE projection** (opened by the same deletion for `collaborative_tmle`):

| composition | outcome | test |
| --- | --- | --- |
| `oat`, `per_arm`, in sample, difference, complete data | measured point (`T49.ctmle_oat`), `generated_design_plugin` | exact law (4.2); `ctmle_points_4k` |
| the same on the log ratio | experimental point | exact law |
| cross-fitted, `repeats` | experimental point | exact law with the fold trick |
| fixed weights, clusters, a pair of a multi-arm treatment | experimental point | exact law |
| every other strategy, and `oat_design="shared"` | refused, R-ct-strategy | refusal before any learner |
| strata, missing outcome or treatment | refused, R-ct-data | refusal |
| intermediate | refused, shipped C-TMLE text | refusal |
| `curve.diagnostics` | refused, R-dr-tools text with "also reads the per-arm outcome-adaptive design" in place of "also solves the reduced-regression equations", at `effect_curves.py:735` only | refusal |
| the study-level score tools | unchanged, as for DR-TMLE above | each runs |

**Refutations** (opened by deleting `_refuse_projection`, `refute.py:1098-1105`), for each TMLE
projection kind of the sweep (`test_projection_composition_operations.py:22-31`) and the two new
method kinds:

| test | on a projection fit | check |
| --- | --- | --- |
| `placebo` | runs; null 0 for every coefficient on both scales | reading against 0 |
| `random_common_cause`, `subset`, `bootstrap_stability`, `bootstrap_measurement_error`, `negative_control_outcome` | run; descriptive | runs and names the coefficient |
| `dummy_outcome`, `simulated_outcome` | difference scale: runs, truth from the simulated effect function. Log ratio: refused by the shipped log-ratio outcome rule (`log_ratio_scale_refusal`), which a Gaussian outcome fails | truth equals the closed form; refusal text |
| `plasmode` | runs; truth per kind below, a finite sum like the MSM truth (`refute.py:58-66`) | truth equals an independent finite sum to 1e-12 |
| on a CDE projection | `placebo` of the treatment runs; the learned-rule placebo of a level is not applicable | as above |
| no verdict anywhere | no `_interpretation` row covers a projection | `passed is None` on every reading |

The generated truth of `plasmode`, `dummy_outcome` and `simulated_outcome`, per sweep kind and
estimand (`tau_sim(W) = Qbar_sim(t, W) - Qbar_sim(r, W)`, sums over the resampled rows, weights
where the fit has them):

| kind | truth, or the shipped refusal that applies | test |
| --- | --- | --- |
| `projection`, `+repeats`, `+bootstrap`, the DRTMLE and C-TMLE kinds, difference | `M_n^{-1} P_n[phi tau_sim]` | independent finite sum |
| the same, log ratio | the Newton root of the empirical `U(beta)` (`tests/discrete_law.py:283` mirrors it) | independent root |
| `projection+strata`, `+strata+log_ratio` | marginal coefficients as `projection`; stratum `s`: `M_{n,s}^{-1} P_n[phi tau_sim given S = s]` with `M_{n,s} = P_n[phi phi' given S = s]` (`conditional-effects.md:561-564`), or the stratum root of `U` on the log ratio | independent finite sum per stratum |
| `projection+missing_treatment` | as `projection`: the truth reads `W` alone, so the held-design refusal for ATT and ATC on a missing treatment (`refute.py:2922-2931`) does not apply. `plasmode` runs, one observation mechanism | independent finite sum |
| `projection+intermediate`, `+intermediate+log_ratio` (CDE) | `Qbar_sim(a, z, W)` with the intermediate held at the declared `z`, threaded as `refute.py:2934-2966` does | independent finite sum at `z` |
| two observation mechanisms (for example a missing outcome with an intermediate) | `plasmode` refuses with the shipped text (`refute.py:2150-2165`) | refusal |

**Omitted-variable bound** (opened by deleting the effect-modification branch at
`omitted_variable.py:421-422` and the point-family block at `assessment.py:5856-5869`):

| composition | outcome | test |
| --- | --- | --- |
| TMLE projection, difference, complete, in sample or cross-fitted | point bound, limits under the shipped rules with feature `projection` (descriptive) | Riesz identity on an exact law (4.4) |
| with a missing outcome, a missing treatment in sample, an intermediate (CDE projection) | point bound; features `response`, `missing_treatment`, `intermediate` compose as for the arm bound | Riesz identity per feature |
| `repeats` above 1 | median rule (shipped) | bound per draw equals the single-draw bound at that seed |
| log ratio | R-ovb-ratio | refusal |
| strata | R-ovb-strata | refusal |
| DRTMLE or C-TMLE projection | shipped premise refusal; `assume_consistent_mechanism=True` gives the point bound | refusal text; point bound |
| `benchmark` naming a modifier | refused by the shipped rule (`_axis_benchmark_refusal`, `omitted_variable.py:3444-3458`, noun "basis of the modifiers") | refusal |
| fixed weights | point bound; `M = P_n^w[phi phi']` and every moment through the shipped weighted averages (`omitted_variable.py:1715-1745`) | weights against duplicated rows |
| `target_weights=True` | no projection fit carries it: every row loads `p` covariate columns, which `weighted_form` refuses (`submodel.py:1561-1569`). The fit test pins that refusal, so the bound needs no branch | refusal at the fit |
| `benchmark` naming no modifier | runs. `_axis_target_moved` (`omitted_variable.py:3461-3474`) gains an `effect_modification` branch that compares the basis design and the row weights of the long and short fits, as its `msm` branch does. It is false in every admitted case, because the basis reads only modifiers | the branch returns false; a mutated basis returns true |

**Truncation curve:**

| composition | outcome | test |
| --- | --- | --- |
| TMLE projection fit (point family) | shipped, unchanged | rows equal a refit at each bound with the cached nuisances, both scales, to 1e-10 (new) |
| DRTMLE projection fit | runs; refits the reductions per bound, as the guarded DR-TMLE does (`positivity.py:1440-1450`) | rows equal a refit at each bound |
| C-TMLE projection fit | runs; status `generated_design_plugin`, so plug-in columns | columns named `plugin_*` |
| projection curve (curve family) | routed to the producing fit | equals `fit.sensitivity.truncation_curve()` |
| EP curve | R-curve-ep | refusal |

## 2. Theory

Notation as `plan.md` section 2: arms `t, r`, `s(A) = 1{A=t} - 1{A=r}`, a known basis `phi(V)` of
dimension `p` with `V` within `W`, `M = E[phi phi']`. For arm `a`, `g_a = P(A = a given W)`.

### 2.1 (c1) The DR-TMLE projection on the difference scale

**Estimand.** Unchanged: `beta = M^{-1} psi`, `psi_j = sum_a s(a) psi_{j,a}`,
`psi_{j,a} = E[phi_j(V) Qbar(a, W)]`.

**Reduced regressions, per arm `a` and term `j`.** This is BCLG's univariate construction
(`theorem.md:12-30`), with the target multiplied by the known weight `phi_j(V)`:

- `Q_r,j,a(w) = E_0[phi_j(V)(Y - Qbar(a, W)) given A = a, g_a(W) = g_a(w)]`;
- `g_r1,a(w) = E_0[1{A = a} given Qbar(a, W) = Qbar(a, w)]`, the same for every term;
- `g_r2,j,a(w) = E_0[phi_j(V)(1{A = a} - g_a(W))/g_a(W) given Qbar(a, W) = Qbar(a, w)]`.

**Corrections and equations.** `D_A,j,a = (Q_r,j,a / g_a)(1{A = a} - g_a)` and
`D_Y,j,a = 1{A = a}(g_r2,j,a / g_r1,a)(Y - Qbar(a, W))`. The extra equations are BCLG (9) and (10)
for each `j`:

- `P_n[Q_r,j,a/g*_a (1{A=a} - g*_a)] = 0` fluctuates the mechanism. On two arms the shipped route
  tilts `g_1` alone (`supported-estimands.md:20-30`), along `2p` columns
  `(-Q_r,j,0/g_0, +Q_r,j,1/g_1)` for `j = 1, ..., p`. A pair of a multi-arm treatment tilts `g_t` and
  `g_r`, `p` columns each. `beta` itself needs only the `p` combinations
  `sum_a s(a) P_n D_A,j,a`;
- `P_n[1{A=a} g_r2,j,a/g_r1,a (Y - Qbar*)] = 0` fluctuates the outcome along `p` columns per arm.

These run beside the projection's own score `P_n[phi(V) s(A)/g_A (Y - Qbar*)] = 0`, solved by the
shipped `solve_with_projection` (`targeting.py:812-960`).

**Influence curve.** The limit curve of `beta` is
`IC_beta = M^{-1}[ phi(V){tau(W) - phi(V)'beta} + sum_a s(a){phi(V) 1{A=a}/g_a (Y - Qbar(a, W)) - I(g = g_0) D_A,a - I(Qbar = Qbar_0) D_Y,a} ]`.
Here `D_A,a` and `D_Y,a` are the `p`-vectors of the corrections. The reported curve subtracts one
correction per solved equation, as the shipped `guard=` does (`supported-estimands.md:72-80`).

**Steps.** BCLG Theorem 1 for each `psi_{j,a}`, with the weight carried through each display of
Appendices A and B. Then linearity over arms, the delta method through `M^{-1}`, and a
fixed-dimension stack over `p` terms. The weight is known and bounded, so no display needs a new
limit theorem. **Natural extension.** No source records a step as open. Two things are new to this
plan and stated as its own derivation: the weighted reduced regressions, and the H1 condition
below. A reviewer should check both (11.1).

**Remainder, outcome-wrong branch.** For term `j` and arm `a`, with `D = Qbar_0 - Qbar` and
`F_{j,a} = phi_j(V) D(a, W) - E[phi_j(V) D(a, W) given g_0]`:

`R_{3,n,j,a} = P_0[ F_{j,a} (g_{0,a} - g_{n,a}) / g_{0,a} ]`, which is linear in `g_n - g_0`
(the identity at `theorem.md:480-492`, with `D` replaced by `phi_j D`).

**Remainder, mechanism-wrong branch.** The leftover is `P_0[h_{j,a} (Qbar_0 - Qbar_n)]`. Here
`h_{j,a} = phi_j r_a - g_{0,a} E[phi_j r_a given Qbar_0]/E[g_{0,a} given Qbar_0]` and
`r_a = (g_{0,a} - gbar_a)/gbar_a`. It is linear in `Qbar_n - Qbar_0`.

**Linear-remainder check.** **Yes, the linear-remainder form.** Both terms condition on an
estimated index. The term vanishes in five cases:

1. both nuisances consistent at the product rates;
2. H2, a declared known mechanism (`g_n = g_0`), in the outcome branch, where the mechanism
   branch cannot occur;
3. H1 for term `j`, outcome branch: `phi_j(V)(Qbar_0 - Qbar)(a, .)` is a function of `g_0`. When
   the basis contains a constant, "for every `j`" is stronger than the arm-mean H1, because the
   weight must not break it. Without a constant neither condition implies the other;
4. H1, mechanism branch: `Qbar_n - Qbar_0` is a function of `Qbar_0`. Because `h_{j,a}` is
   orthogonal to every function of `Qbar_0`, the term is then zero, and the condition carries no
   `phi_j`;
5. an error direction orthogonal to `F_{j,a}` or `h_{j,a}` by accident.

Case 2 also needs `Q_r,j,a` consistent for `E[phi_j D given g_0]` (BCLG's condition). If it is
not, the estimator carries `c D_A` with `c` the regression coefficient of the truth on the fitted
`Q_r`, while the reported curve subtracts `D_A`. That is a variance error, not a bias. The study's cubic reduced
learners on the scalar index are its working assumption for this condition, and
`T49.drtmle.known` names both (8). The `dr_known_4k` calibration rows would show a failure.

Only case 2 is checkable from a fit, and the H2 check is exact (`theorem.md:170-178, 246-258`:
`g* - g_0` moves along `Q_r,j,a/g_0`, a function of `g_0`, and `E[F given g_0] = 0`). **So the interval ships only with a declared known mechanism
on complete data (`guide/science.md:41-43`); every other fit takes `reduced_regression_plugin`.**
This is stricter than the scalar DR-TMLE, whose status stays `influence_curve` on every route
(`theorem.md:556-560`, `linear-remainder-audit.md`, "Verdict"). The guide's rule applies to new
rows, and the scalar contract predates it (11.2).

**A correctly specified parametric mechanism.** As `theorem.md:664-693`, term by term: the
estimator's curve is the `L_2` residual of `IC_beta` on the score span. The reported variance is
too large by `c'I^{-1}c` per coefficient, with `c = Cov(IC_beta, S)` and `S = X(A - g_0)`. The
interval is conservative. It is still withheld, because a fit cannot know that its mechanism is
correctly specified. The study publishes the predicted ratio as a reading (5.3).

**Zero-at-truth components and their witnesses.**

| component | vanishes when | witness |
| --- | --- | --- |
| `D_A` (equation 9) | `g_n = g_0`: `P_n D_A = 0` at an exact law before any fluctuation | finite sample, as the shipped known-mechanism test (`theorem.md:118-123`): initial `P_n D_A,j > 1e-3` for every `j`, final solved, `max abs(g* - g_0) > 1e-4` (4.1) |
| `D_Y` (equation 10) | `Qbar_n = Qbar_0` (`g_r2 = 0` at `g = g_0`) | exact law at an arm-specific wrong `g`, row-wise curve against the closed form (4.1) |
| the weight `phi_j` inside `Q_r,j` | `phi_j` constant on the level sets of `g_0` | variant L-g with `G = (0.40, 0.40, 0.25)`, a tie in `g` across `w = 0, 1` (4.1). It witnesses the weight-after mutant `phi_j E[D given g]` on the `w = 0` rows. The drop-`phi_j` mutant departs only on the `w = 2` rows, because `w^2 = w` on `{0, 1}` |
| the weight `phi_j` inside `g_r2,j` | `phi_j` constant on the level sets of `Qbar_0(a, .)` | variant L-Q with a tie in `Qbar_0(1, .)` across `w = 0, 1` (4.1). The base law's `Qbar_0(a, .)` has no ties, so without this variant the weight-after mutant equals the right construction on every row |
| both, on law P | | `L_2(Q_r,slope - W1 Q_r,intercept) = 0.137` for arm 1 (`lawP_AW1.py`) |
| the conditioning term `R_3` | H1, H2, or an orthogonal error | the registered ladder `dr_slow` (5.1, 5.3) on a non-H1 law, with an error that loads on both terms |

### 2.2 (c2) The per-arm C-TMLE projection, points only

**Construction.** BCvdL step 1 gives `Qbar_n`. For each arm, step 2 fits `G_n(a given Qbar_n(a, W))`
by a binary regression of `1{A = a}` on `Qbar_n(a, W)` (the shipped per-arm design,
`collaborative-tmle.md:733-740`). The projection submodel (`fluctuation/submodel.py:795-882`,
`msm_submodel`) then reads `G_n` in place of `g_n`. Difference scale: covariate
`phi(V) s(a)/G_n(a)`. Log ratio: `c_a(V)/G_n(a)`, iterated by `solve_with_projection`.

**Point.** The plug-in `M_n^{-1} P_n[phi (Q*_t - Q*_r)]` is consistent when `Qbar_n` is consistent,
whatever `G_n` converges to. A correct `g` alone does not make it consistent, as for the arm mean
(`collaborative-tmle.md:790`). **No new theory** for the point: the plug-in of a consistent
regression, with a bounded fluctuation.

**Why no interval.** First, condition (v) of BCvdL fails for an estimated outcome regression on a
continuous `W` (`collaborative-tmle.md:762`). Second, the measurability step needs the fluctuated
regression to be a function of `(Qbar_n(W), Qbar_0(W))`. With the covariate `phi(V)/G_n`,
`Q*(a, .)` depends on `phi(V)` as well, so the proof's replacement of `A` by
`G_0(. given Qbar_n, Qbar_0)` no longer applies. F19 owns the generated-design term. The diagnostic
curve `M^{-1}[phi(tau - phi'beta) + phi sum_a s(a) 1{A=a}/G_n(a)(Y - Q*_a)]` is reported under
`plugin_std_error`, labelled a diagnostic by the shipped status.

**Zero-at-truth component.** The per-arm design differs from `g_n(a given W)` whenever `g` is not
a function of `Qbar(a, W)`, which is unrelated to H1. Witness: the exact law of `tests/unit/test_outcome_adaptive_per_arm.py`, on which the two designs
differ (`collaborative-tmle.md:808`). The diagnostic curve with `g` in place of `G` differs from the
closed form there (4.2).

### 2.3 (d1) The truncation curve

The truncation curve retargets the fit at other `g_bounds` from cached nuisances
(`positivity.py:1424-1500`). On a projection fit it already runs, and reads the coefficients
through `_reported_beta` (`:1225-1228`). **No new theory**: the bound changes a finite-sample
regularization, not the estimand (`positivity.py:1485-1490`). The curve-family row reads the
producing fit's curve. The rows carry the producing fit's status, so a withheld fit reports
`plugin_*` columns.

### 2.4 (d2) Refutations

Each test refits the estimator on perturbed data and compares a reported estimate with a stated
reference (`refute.py:1-80`). **No new theory, no new claim.** A verdict prints only where an
evidence row licenses the rule (`refute.py:9-14`), and no row covers a projection, so every
reading prints with `passed = None`. What PR 3 adds is the plasmode truth of a projection.

### 2.5 (d3) The omitted-variable bound: source audit

**Claim.** For a difference-scale coefficient `beta_j = e_j' M^{-1} E[phi(V){Qbar(t, W) - Qbar(r, W)}]`,
the map `Qbar -> beta_j` is linear for a fixed `M`. Its Riesz representer is
`alpha_j(A, W) = e_j' M^{-1} phi(V) s(A)/g_A(W)`, and `m(O, alpha) = sum_a s(a) e_j' M^{-1} phi(V) alpha(a, W)`.

**Audit.**

| question | answer | evidence |
| --- | --- | --- |
| does CCNSS cover it | yes. Theorem 2 (Section 3.2, v6) gives the bias of a linear functional with a Riesz representer; Eq. (14) the bounds; Lemma 3 the `nu^2` score; Theorem 4 the limits | `validation-methods.md:1373`, read by this package |
| does `M` depend on the omitted confounder | no. `M = E[phi(V) phi(V)']` is a function of the observed `V`, identical in the short and the long model, so `M^{-1}` is a known weight for the bound | the definition |
| precedent | the shipped bound covers the identity-link MSM coefficient with representer `e_j' M^{-1} h(A,V) phi(A,V)/g(A given W)`. Its `nu^2` curve adds the `M`-hat term, which the package derived | `validation-methods.md:938-950`; `omitted_variable.py:2064-2120` |
| the `M`-hat term here | each row's Gram contribution `phi(V) phi(V)'` differs from `M`, so the term is nonzero, unlike a marginal MSM. It has the same form with `h phi phi'` replaced by `phi(V) phi(V)'` | this plan; tested by a Gateaux derivative (4.4) |
| log ratio | not linear in `Qbar`; refused (R-ovb-ratio), as the non-identity MSM refuses (`omitted_variable.py:658-662`) | |
| a nonzero witness | wrong mechanisms on an exact law: `nu^2_hat = nu^2_0 - E[(alpha_hat - alpha_0)^2]` with the error term nonzero (`validation-methods.md:956-959` pattern) | 4.4 |

**Verdict: covered by CCNSS Theorem 2, by the same argument as the shipped MSM axis.** No new
source read is needed. The limits are descriptive, because no `ovb_limit` evidence row covers the
`projection` feature (`validation-methods.md:1180-1185`).

**Residual mask.** The shipped rule masks the residual to the rows the representer reads
(`support = support * stratum`, `omitted_variable.py:1717-1721`). For coefficient `j` the mask is
the targeted rows times `1{e_j' M^{-1} phi(V) != 0}`. For a `Linear` basis that is every targeted
row almost surely. For `Indicators` it is the strata the coefficient reads.

**Bridge.** `Indicators` defaults to `intercept=True` (`bases.py:947-964`), and then its
coefficients are the reference stratum's CATE and differences from it. With
`Indicators(V, intercept=False)` on a discrete `V` the coefficients are the stratum CATEs. Their
bounds must equal the shipped stratum-conditional bound of `ATE()` with `strata=["V"]`, which
restricts the representer to the stratum and divides by its share (`omitted_variable.py:68-79`).
Under `intercept=True` the bridge holds for the intercept only. The test runs on an exact law,
where both fits' fluctuations are zero. Away from the truth the two fits target different
covariates, so their `Qbar*` and `sigma^2` agree only to a tolerance (4.4).

### 2.6 (d4) The other sensitivity rows

- **E-value.** It maps a risk ratio (VanderWeele and Ding), and a working-model slope is not one.
  The constant term on the log-ratio scale with the constant basis is the marginal log risk ratio,
  so it is redirected to `RiskRatio()`.
- **Missingness tilt, `tipping_gamma`, `simulated_confounding`, `marginal_bounds`.** These keep R9:
  no derivation for a coefficient has been read (1.4).

### 2.7 Classification summary

| part | classification | comparator |
| --- | --- | --- |
| (c1) DR-TMLE projection | natural extension, **linear-remainder form**; interval only with a known mechanism | none: R `drtmle` fits no projection. Absence blocks nothing |
| (c2) per-arm C-TMLE projection | no new theory for the point; the interval stays missing theory (F19) | none |
| (d1) truncation curve | no new theory | none |
| (d2) refutations | no new theory | none |
| (d3) omitted-variable bound | source audit: covered (CCNSS Theorem 2, MSM precedent) | none |
| (d4) the other rows | refused | none |

## 3. Code

### 3.1 (c1) DR-TMLE

1. `estimators/reduced.py:442-` `fit_reduced`. Add a `weights` argument: a `(n, p)` array of
   `phi(V)`. Given it, the `Q_r` and `g_r2` families fit one regression per arm and term on the
   weighted target; `g_r1` stays one per arm. Both `reduced_crossfit` paths go through the same
   column builders (`_foldwise_column` `:1074`, `_pooled_column` `:1153`).
2. `study.py:6202-6247` `_effect_modification_methods`. Add a `drtmle` branch: available on the
   difference scale; else R-dr-ratio, then R-dr-bivariate, R-dr-missing, R-dr-strata,
   R-dr-one-step, read from the method and the data. Add a `collaborative_tmle` branch as 3.2
   step 1. `assessment.py:348` adds `"drtmle"` and `"collaborative_tmle"` to the
   `effect_modification` method family.
3. `estimators/drtmle.py`:
   - `check` (`:895-911`) runs the same refusals on the engine route;
   - the alternation reads the `p`-column reduced covariates for the projection axis;
   - `_inference_status` (`:679-711`) adds `reduced_regression_plugin` for a projection fit with
     a non-empty guard and `data.known_treatment is None`.
4. The engine routes. `DRTMLE(effect_modification=...)` and `CTMLE(effect_modification=...)` take
   the projection axis explicitly. The ATT/ATC check and the axis-estimand check stop being the
   reason a projection fails (1.3, last row). Test: the engine and study routes agree to 1e-12
   (the PR 2 `eq.py` pattern).
5. `_inference_status.py:79-97` and its `StatusRecord` table: add `reduced_regression_plugin` with
   the 1.5 texts. `tests/unit/test_inference_status_registry.py` pins the two lists.
6. `EffectCurveResult.diagnostics` (`effect_curves.py:733-735`) raises R-dr-tools on a DRTMLE or
   C-TMLE producing fit (`self.fit`), as a `CapabilityError` before any learner (PR 2 R2), after
   the shipped `refuse_cde_curve_tools` call. The other four entries
   (`effect_curves.py:1889`, `_pooled_targeting.py:229`, `study.py:5711`, `:5886`) fit their own
   TMLE or receive `data` only, so they hold no producing fit and stay unchanged. A test runs each
   on a study whose projection was fit by DRTMLE.
7. `targets/builtin.py` and `_point_summary._meaning` (PR 2 S3 pattern). The meaning line of a
   DRTMLE projection is unchanged, since the target is the same; the status row names the
   withholding.
8. `validation/drtmle.py:587-` `correction_check` and `correction_parts`: one row per arm and
   basis term for a projection fit, read from the weighted reductions. `assessment.py:784-796`, the
   curve-family `corrections` row, routes a DRTMLE producing fit to it and keeps the reworded text
   for TMLE and EP curves (1.6).

### 3.2 (c2) Per-arm C-TMLE

1. `study.py` `collaborative_tmle` branch: available when `strategy == "oat"` and
   `oat_design == "per_arm"` (`ctmle.py:634-655` `is_per_arm_oat`); else R-ct-strategy. Then
   R-ct-data on the data.
2. `estimators/ctmle.py`: the per-arm design's column `G_n(a)` reaches the projection submodel as
   its propensity; the arm-mean stack is not run. `per_arm_parametric_support` keeps refusing on
   `effect_modification` (`:788-791`), so the status is `generated_design_plugin`.

### 3.3 (d1) Truncation curve

1. `assessment.py:797-810`: the curve-family row becomes available for a curve whose producing fit
   is a projection fit, and delegates to it. The EP curve gets R-curve-ep.
2. `EffectCurveResult.sensitivity.truncation_curve` calls the producing fit's
   `truncation_curve`. A loaded curve with no fit refuses with the shipped "needs the fit" text.

### 3.4 (d2) Refutations

1. `validation/refute.py:1098-1105`: delete `_refuse_projection` and its entry in the refusal
   chain.
2. The plasmode and simulated-outcome truths gain a projection branch: a finite sum over the
   resampled support, per kind as the 1.6 truth table. On the difference scale it is
   `M_n^{-1} P_n[phi tau_sim]`; on the log ratio, the Newton root of the empirical `U(beta)`, the
   routine `discrete_law.effect_modification_beta` (`tests/discrete_law.py:283`) mirrors. Strata
   add the per-stratum Gram and moment; a CDE kind holds the intermediate at `z` through the
   shipped `intermediate` thread (`refute.py:2934-2966`).
3. `assessment.py:812-820`: the curve-family `refute` row takes R-curve-refute.

### 3.5 (d3), (d4) Omitted-variable bound and the other rows

1. `omitted_variable.py:405-430` `_refuse_non_arm_axis`: the effect-modification branch returns
   `_refuse_axis_configuration(result, "effect_modification")`, which raises R-ovb-ratio on the log
   ratio and R-ovb-strata with strata.
2. `_AxisInputs.build` (`:2064-2110`) gains the projection inputs as two arrays. The first is the
   `(n, K, p)` arm numerators `c_a(V) = s(a) phi(V)`, read by `K b`. The second is `phi(V)`, with
   `M = P_n^w[phi phi']`, read by the inverse and by the bracket `(phi'z)(phi'b)` of
   `_gram_influence`. The shipped MSM path forms `M` as `sum_a h phi_a phi_a'`, which fed the
   numerators `+-phi` would give `2M`; the two arrays keep the jobs apart. The representer is
   `submodel.observed @ M^{-1} e_j`, the shipped MSM line unchanged, because the projection's
   observed covariate (`effect_modification_submodel`, `submodel.py:1214-1290`, through
   `msm_submodel`) is already `phi(V) s(A)/g`. The `nu^2` curve adds the `M`-hat term.
   The residual is masked per coefficient as 2.5 states.
3. `AXIS_ESTIMANDS` and `_FEATURE_MECHANISMS` (`:205-240`, `:1549-1560`) gain
   `"effect_modification"` and the feature `"projection"`.
4. `assessment.py:5856-5869`: the blanket refusal goes. The five OVB rows read the bound's own
   refusals. `evalue` reads R-evalue-slope or R-evalue-constant. The other four keep R9
   (`_refuse_on_projection` with an explicit operation list).

### 3.6 What does not change

- the TMLE projection's estimator, IC and support rows;
- the scalar DR-TMLE and C-TMLE;
- `CDE_CURVE_TOOLS_REFUSAL`'s text;
- the EP learner;
- `repeated_sizing.py`.

## 4. Tests (fast tier)

### 4.1 (c1) DR-TMLE projection

**Exact laws.** The base is `tests/discrete_law.py` (`W` in {0, 1, 2}, `N = 1000`,
`EFFECT_MODIFICATION_DESIGN` at `:280`, `P_W = (0.50, 0.30, 0.20)`, `G = (0.40, 0.60, 0.25)`).
Two variants carry the ties, each with every cell count integral at `N = 1000`:

- **L-g**: `G = (0.40, 0.40, 0.25)` ties the propensity of `w = 0` and `w = 1`, so a reduction on
  `g` merges those cells while `phi = (1, w)` separates them. The wrong outcome regression is
  arm-specific, `Q + 0.1 w` on arm 1 only (PR 2 N9);
- **L-Q**: `Q[1, 1] = 0.70`, so `Qbar_0(1, .) = (0.70, 0.70, 0.80)` ties `w = 0` and `w = 1` on
  arm 1, with the base `G`. The wrong mechanism is arm 1's `g_n = G + (0.05, -0.05, 0)`, so
  `r_1 = (g_0 - g_n)/g_n = (-0.1111, 0.0909, 0)`. On the tied rows the slope term's
  `g_r2 = E[w r_1 given tie] = 0.0341`; the weight-after mutant gives `w E[r_1 given tie]`, which is
  0 on `w = 0` and -0.0354 on `w = 1`; the drop-`phi_j` mutant gives -0.0354 on both. The cell
  counts are (180, 120, 60, 140), (96, 24, 54, 126), (60, 90, 10, 40) (`p1pr3`, inline check).

- **known mechanism, wrong `Qbar`, in sample, on L-g** (the registered composition): `beta`
  equals the truth to 1e-10, and the curve equals `IC_beta` with `D_A` row by row, with saturated
  reduced learners on the discrete index. The weighted `Q_r,j` differs from the weight-after
  mutant `phi_j E[D given g]` on the `w = 0` rows, by `0.0375 (1{A=1} - g)/g` on arm 1 at the
  slope term. The drop-`phi_j` mutant equals the right `Q_r` there (both -0.0375, since
  `w^2 = w` on `{0, 1}`) and departs on the `w = 2` rows. The test asserts both departures.
- **estimated mechanism at the oracle**: exact `beta`; status `reduced_regression_plugin`;
  `plugin_std_error` equals the closed form.
- **wrong `g`, oracle `Qbar`, on L-Q** (the `D_Y` witness): exact `beta`; the curve with `D_Y`
  weighted by `phi_j` row by row. The weight-after mutant departs on the tied rows and the
  drop-`phi_j` mutant on every tied row, by the figures above.
- **finite-sample `D_A` witness**, on a 2,000-row draw of law P with the mechanism declared, at a
  fixed seed: initial `abs(P_n D_A,j) > 1e-3` for each `j`, final score below tolerance,
  `max abs(g* - g_0) > 1e-4`. At a random seed the first holds with probability about 0.83 (SDs of
  `P_n D_A` 0.0080 and 0.0110; 0.900 and 0.927 per term, `p1pr3/da_AW1.py`), so the test fixes the
  seed and its docstring says the threshold was checked at it.
- **guard `()` equals the TMLE projection** bit for bit; guards `("Q",)` and `("g",)` subtract
  only their correction.
- **cross-fitted**: six copies of the law grouped by cluster into three folds make every fold the
  law, so the stacked fit is exact (`impl-review-pr2.md` S1, R1); both `reduced_crossfit` values.
- **every row of the 1.6 DR-TMLE table**: one test each, refusals before any learner (sentinel
  learners that fail if fitted).
- **engine route equals study route** to 1e-12 at `n = 1,000`.

### 4.2 (c2) Per-arm C-TMLE projection

- the exact law of `test_outcome_adaptive_per_arm.py` with the oracle `Qbar`: the point equals the
  truth on both scales; the diagnostic curve equals the closed form with `G(a given Qbar(a))` row by
  row; the mutant with `g(a given W)` departs (the designs differ on that law);
- at an arm-specific wrong `Qbar`: the point is not the truth, which shows the point needs a
  consistent `Qbar` (it is not doubly robust);
- the status is `generated_design_plugin`; `ci` raises the status's reason;
- every row of the 1.6 C-TMLE table.

### 4.3 (d1), (d2) Truncation curve and refutations

- on the TMLE projection (both scales), the DRTMLE projection and the C-TMLE projection, each
  truncation row equals a refit at that bound with the same oracle learners, to 1e-10;
- the curve-family row equals the producing fit's; the EP curve refuses with R-curve-ep;
- each refutation test of the 1.6 table runs on each projection kind. The generated truth of
  each kind in the 1.6 truth table, the stratum and CDE kinds included, equals an independent
  finite sum to 1e-12 on both scales; the two-mechanism plasmode refuses. Gaussian outcomes on the log ratio refuse. No
  reading prints a verdict;
- a curve's `refute` row refuses with R-curve-refute.

### 4.4 (d3) Omitted-variable bound

In `tests/unit/test_omitted_variable_axes.py`, following the MSM tests listed at
`validation-methods.md:952-960`:

- **Riesz identity** on exact laws, `nu^2_hat = nu^2_0 - E[(alpha_hat - alpha_0)^2]` to
  `rtol=1e-12`. The mechanisms are wrong, which is the nonzero witness. It runs for the complete
  projection, and for each feature: response, missing treatment in sample, intermediate;
- **oracle representer**: at the law's mechanisms, `alpha_hat = alpha_0` on every row. Three
  mutations each fail: one drops `M^{-1}`, one drops `phi_j`, and one doubles `M` (the MSM Gram
  path fed the arm numerators), which the drop-`M^{-1}` mutant does not cover;
- **the `M`-hat term**: the `nu^2` curve equals a finite-difference Gateaux derivative on every row.
  A mutation without the term departs, nonzero because `phi phi' != M` row by row;
- **residual mask**: on `Indicators(V, intercept=False)`, `sigma^2` of coefficient `j` averages
  over its stratum's rows only; a mutant on the unmasked support departs;
- **bridge**, on an exact law: `Indicators(V, intercept=False)` coefficients' bounds, robustness
  values and contours equal `ATE()` with `strata=["V"]`; under `intercept=True` the intercept's
  equals the reference stratum's;
- the refusals R-ovb-ratio, R-ovb-strata, R-evalue-slope, R-evalue-constant, the inherited DR/C-TMLE
  premise refusal, and `benchmark` naming a modifier.

### 4.5 Contract, plot and docs tests

- `tests/unit/test_projection_composition_operations.py`. `WORKING_MODEL_REFUSED` (`:38-50`) splits.
  On the difference-scale kinds, `refute` and the five OVB rows become available. On the log-ratio
  kinds the OVB rows refuse with R-ovb-ratio. `evalue` refuses with its texts. `missingness`,
  `tipping_gamma`, `simulated_confounding` and `marginal_bounds` keep R9.
- `tests/unit/test_inference_status_registry.py` pins `reduced_regression_plugin`.
- the plot matrix and sweep (section 7).

## 5. Study `projection-methods` (gated)

### 5.0 Rules

These are `plan-pr2.md` 5.0, unchanged in substance:

- **margins**: the framework defaults;
- **sizing**: `calibration_replicates` at family pass 0.95 over every gated calibration row, with
  one heterogeneity spread across the study's arms, as the code computes it;
- **pilots**: 3,200 draws per gated calibration cell, plus a declared `pilot_2` of 3,200 for any arm
  whose plug-in pass is below 0.90;
- **point-reading fallback**, at a family target of 0.95. If no R up to 50,000 meets the rule after
  `pilot_2`, every calibration row is read at its pooled pilot ratio (`tau = 0`). R is the smallest
  multiple of 400 at which the product of the rows' pass probabilities is at least 0.95. Any arm
  whose pilot 99% interval excludes 1, on either side, is diagnosed first, and only points within
  [0.97, 1.03] with no defect found are absorbed. The fallback catches only the no-budget error,
  and it checks that every `pilot_2` arm carries its draws (`impl-review-pr2.md` S6);
- **smoke before sizing**: 20 replicates of every group on `smoke_sample`, which replace the
  unsmoked cost figures of 5.6;
- **arms**: one coefficient per arm (6.1).

One `StudyRecord`: name `projection-methods`, seed `20261531` (unique against the registry by the
design test), streams `property_sample`, `pilot_sample`, `pilot_2_sample`, `smoke_sample`,
`primary_sample`. Primary scenario: `dr_known_4k` intercept (R3 of PR 2: every registered study
declares primary scenarios).

- **Source modules**: `estimators/drtmle.py`, `estimators/reduced.py`, `estimators/targeting.py`,
  `estimators/ctmle.py`, `estimators/tmle.py`, `estimators/_nuisance.py`,
  `fluctuation/submodel.py`, `inference/influence.py`, `effect_modification.py`,
  `_inference_status.py`, `_support_rows.py`.
- **Test-side modules**: `tests/studies/projection_methods.py`, `projection_methods_law.py`,
  `projection_methods_pilot.py`, `projection_methods_properties.py`, `drtmle_one_wrong.py` (law L
  pieces), `repeated_sizing.py`.

### 5.1 Law P

Law P is law L of `drtmle_one_wrong.py` with effect modification by `W1` on the logit scale:

- `W1, W2 ~ N(0, 1)`; `g_0(1 given W) = expit(0.6 W1 + 0.3 W2)`, which is law L's mechanism;
- `Qbar_0(a, W) = expit(-0.2 + a(0.5 + 0.6 W1) - W1 + 2 W2)`;
- `V = W1`, `Linear(["W1"])`, n = 4,000, binary `Y`.

The wrong outcome regression is law L's own wrong learner, a logistic GLM on `(A, W1)` (the
shipped `drtmle_one_wrong` "wrong" learner), which omits `W2` and the modification. Its
population limit is `(-0.2473, 0.6678, -0.4731)`. Rev 1 used a GLM on `(A, W1, A W1)`, whose
interaction carries most of the slope's modification: its plug-in moved the slope by only
-0.15 SD, so a no-targeting slope would pass the bias row (review S1, `pr3review/alt.py`).

Figures by 120 x 120 Gauss-Hermite quadrature on the `g_0` index and its orthogonal coordinate
(`scratchpad/pr3review/lawP_AW1.py`, rerun for rev 2):

| quantity | intercept | slope |
| --- | --- | --- |
| `beta` | 0.07302 | 0.08141 |
| efficient SD at n = 4,000 | 0.0128 | 0.0136 |
| SD of `IC_beta` (known `g`, wrong `Qbar`, `D* - D_A`) at n = 4,000 | 0.0157 | 0.0159 |
| SD of `D*` alone (the TMLE projection at the same wrong `Qbar` and known `g`) | 0.0167 | 0.0177 |
| plug-in at the wrong `Qbar`, displacement in SD of `IC_beta` | +5.35 | -4.95 |
| `L_2(F_{j,1})`, `L_2(F_{j,0})` (H1 fails when nonzero) | 0.259, 0.282 | 0.221, 0.243 |
| predicted conservative SE ratio, correct GLM mechanism, wrong `Qbar` | 1.19 | 1.00 |
| correlation of the two coefficients' `IC_beta` | 0.002 | |

**The slow mechanism of `dr_slow`.** It is the correct GLM plus a logit offset
`n^(-1/3) W2 (1 + W1)`, a constructed error in the manner of `drtmle_one_wrong.py:351-420`. The
offset breaks the level sets of `g_0 = expit(0.6 W1 + 0.3 W2)`. Predicted `R_3` displacement of
`beta` in SD of `IC_beta` (the remainder proxy convention, `drtmle_one_wrong.py:492-529`):

| n | intercept | slope |
| --- | --- | --- |
| 1,000 | -0.71 | -0.54 |
| 4,000 | -0.91 | -0.69 |
| 16,000 | -1.15 | -0.88 |

The term grows like `n^(1/2 - 1/3)`. **Why the product offset.** The registered study's offset
`n^(-1/3) W2` alone moves the slope by -0.03 to -0.04 SD on this law. A pure `W1 W2` offset moves
only the slope (-0.53, -0.67, -0.84 SD; intercept 0.01), and a `W1` offset moves only the
intercept (0.36, 0.45, 0.57 SD; slope 0.01 to 0.02). These are near-symmetries of the Gaussian
law (`lawP_AW1.py`). The combined offset loads on both terms, so the slope's own
reduction is witnessed.

**Why law L itself is not used.** On law L the projection's slope is 0.0005 on `Linear(W1)` and
-0.0009 on `Linear(W2)` (`lawL_proj.py`). Its CATE is close to symmetric around its peak, so its
slope witnesses read 0.004 to 0.017 SD.

### 5.2 Cells

The reduced learners are cubic polynomials in the scalar design (`drtmle_one_wrong.py:294-340`).
The outcome learner is the wrong GLM except in `dr_both_4k` and `ctmle_points_4k`, which use the
correct logistic GLM on `(A, W1, W2, A W1)`. The mechanism is a logistic GLM on `(W1, W2)`, the
declared law, or the offset learner. Every fit is in sample, with guard `("Q", "g")` and
`g_bounds = (0.01, 0.99)`.

| group | fit | gated arms or family | R |
| --- | --- | --- | --- |
| `dr_known_4k` | DRTMLE, mechanism declared, wrong `Qbar` | calibration `__dr_known_intercept` (1 row), `__dr_known_slope` (1 row); bias on both | sized |
| primary | `dr_known_4k` intercept, `primary_sample` | coverage floor 0.90 | 2,400 |
| `dr_both_4k` | DRTMLE, correct GLM mechanism and outcome | bias, 2 rows; the plug-in SE ratio published, no verdict | 2,400 |
| `dr_slow_1k`, `dr_slow_4k`, `dr_slow_16k` | DRTMLE, slow mechanism, wrong `Qbar` | the ladder control (5.3) | 1,000 each |
| `dr_glm_4k` | DRTMLE, correct GLM mechanism, wrong `Qbar` | gated under the shipped `one_wrong_rule`: intercept `conservative`, slope `valid` (5.3) | 2,400 |
| `ctmle_points_4k` | per-arm OAT C-TMLE, correct outcome GLM, per-arm logistic design | bias, 2 rows; plug-in SE ratio published | 2,400 |

K = 2 gated calibration arms, 2 rows. Bias rows: 8 gated rows (2 each in `dr_known_4k`,
`dr_both_4k`, `dr_glm_4k` and `ctmle_points_4k`). The R of 2,400 is sized against a design
standardized bias of 0.10. Per row, `bias_equivalent_probability` at R = 2,400 is 0.999999 at 0.10
and 0.990 at 0.15. Over the 8 rows the family probability is 0.99999 at 0.10 and 0.922 at 0.15
(`pr3review/bp.py`, raised to the eighth power).

**SE columns of the withheld groups.** `dr_slow_*`, `dr_glm_4k`, `dr_both_4k` and
`ctmle_points_4k` take a withholding status, so `std_error` is not reported. Their SE ratio and
coverage columns read `plugin_std_error` and `plugin_interval`, as the C-TMLE studies do. The
shipped `one_wrong_rule` reads `se_ratio` in its union band for `first_order` cells and in its C
clauses (`property_verdicts.py:3590-3630`); those columns feed it.

### 5.3 Controls and readings

| control or reading | read on | expected | rule |
| --- | --- | --- | --- |
| `dr_slow__ladder_control` | the three `dr_slow` groups | intercept -0.71, -0.90, -1.15 SD and slope -0.52, -0.66, -0.84 SD: signs predicted, magnitude growing with n | the shipped `one_wrong_rule` (`drtmle_one_wrong_properties.py:101-106`, `:412-422`; `property_verdicts.py:3549`) with `PREDICTED_SIGNS` and the ladder; plug-in SE columns in the union band. Each rung fails the ±0.25 bias bound with probability above `1 - 1e-9` at R = 1,000 (`bias_discriminated_probability(0.52, 1000) = 1 - 1.2e-9`, and the smallest rung is now 0.54). Growth, smallest to largest rung: 0.44 and 0.34 SD at an SE of about 0.045 |
| `dr_known_intercept__shrunken_se_control` | `dr_known_4k` | SE times 0.70 falls below the band | `calibration_control_probability(500, 0.70)` above 0.999999 |
| `dr_glm__conservative` (intercept), `dr_glm__valid` (slope) | `dr_glm_4k`, plug-in SE columns | SE ratio 1.19 and 1.00; predicted coverage 0.980 and 0.950 | gated under the shipped `one_wrong_rule`: the intercept as `conservative` (SE ratio above the band, coverage floor, bias equivalent), the slope as `valid` (SE sanity, coverage floor, bias equivalent), with planning figures in the manner of `drtmle_one_wrong_properties.py:108-120` (`PLANNING_RATIO`, `PLANNING_COVERAGE`). The design test pins the predicted ratios and computes each clause's pass probability at R = 2,400 (SE-ratio spread 0.014 to 0.017) |
| `dr_known__d_star_reading` | `dr_known_4k` | the reported SE beside the SD of `D*` alone: predicted ratios 1.063 (intercept) and 1.113 (slope). A fit that skips equation (9) but subtracts `D_A` would report 0.94 and 0.90 | published, not gated. The slope's 1.113 lies above the band (0.93, 1.07), so this reading is the study's only `D_A` witness; the intercept's 1.063 lies inside. As a gated control its 99% interval would clear 1.07 with probability 0.76 at R = 3,600 and 0.98 at 7,200, too low at the expected R |
| `dr_both__plugin_reading`, `ctmle__plugin_reading` | those groups | plug-in SE ratio near 1 | published, no verdict, because the status withholds the interval |
| `dr_known__wrong_q_witness` | `dr_known_4k` | plug-in at the wrong `Qbar`: +5.35 SD (intercept) and -4.95 SD (slope) | must fail bias on both terms, gated |

### 5.4 Pilot and sizing

Pilot: 3,200 draws per gated calibration cell, on `pilot_sample`, committed as
`tests/studies/projection_methods_pilot.csv`.

The calibration rule runs over the two one-row arms. The one-row-per-arm column is the same at
every correlation (checked at 0, 0.002 and 0.5). The both-rows-in-one-arm column depends on it
and is computed at law P's quadrature correlation of the two curves, 0.002 (`pr3review/size.py
0.002`; rev 1 used 0.5):

| pilot ratios (intercept, slope) | `tau` | R, one row per arm | R, both rows in one arm |
| --- | --- | --- | --- |
| 1.00, 1.00 | 0 | 3,600 | 3,200 |
| 0.98, 0.98 | 0 | 7,200 | 5,200 |
| 0.98, 0.985 | 0 | 6,400 | 5,200 (`tau` 0.006) |
| 1.00, 0.98 | 0 | 5,600 | none (`tau` 0.054) |
| 1.00, 0.97 | 0 | 10,800 | none (`tau` 0.083) |
| 1.03, 1.03 | 0 | 20,400 | 10,800 |
| 1.00, 1.03 | 0 | 13,200 | none (`tau` 0.083) |

The declared design is one row per arm. It costs a little more when the two ratios agree and buys a
budget when they differ, which is the PR 1 failure (6.1). Expected R is 3,600 to 10,800. The
primary is `primary_replicates(Margins(), covered, 3200, implementations=1)`, which gives 2,400 at a
pilot coverage of 0.95.

### 5.5 Red-cell readings (declared before the run)

These are `plan-pr2.md` 5.5, with the two-sided precondition. One reading is added:

- **`dr_glm_4k` intercept above the band** is the predicted conservative case and passes its
  gated `conservative` clauses. Its slope is gated `valid`. A miss of either is a defect suspect,
  diagnosed as below.

Every other red row is a defect suspect: diagnose it with paired arms on fresh seeds, fix the
defect, and rerun the affected cell under a fresh declaration. No margin, R, law or cell moves to
make a row pass.

### 5.6 Cost (unsmoked)

No DRTMLE projection or C-TMLE projection has been timed. The guesses below scale the shipped
DR-TMLE in sample at n = 4,000 by the extra `2p` reduced regressions per arm. All are replaced by
the smoke (5.0).

| item | seconds per fit (guess) | replicates | CPU-h |
| --- | --- | --- | --- |
| `dr_known_4k` calibration | 0.5 | 3,600 to 10,800 (cap 50,000) | 0.5 to 1.5 (7 at the cap) |
| primary | 0.5 | 2,400 | 0.3 |
| `dr_both_4k`, `dr_glm_4k` | 0.5 | 2,400 each | 0.7 |
| `dr_slow` ladder | 0.12, 0.5, 2.0 | 1,000 each | 0.7 |
| `ctmle_points_4k` | 0.3 | 2,400 | 0.2 |
| pilot | 0.5 | 3,200 | 0.4 |

The expected total is about 3 to 4 CPU-h, or about 9 at the cap. The cloud container is
sufficient.

## 6. Lessons applied to the sizing

### 6.1 One coefficient per arm

The PR 1 EP pilot failed because X32a's arm-pooled rule reads a gap between genuinely different
cells of one arm as spread between true ratios. Two coefficients of one fit can be such cells: the
intercept and the slope of a projection have different curves and can sit at different SE ratios.
5.4 shows the cost. With both rows in one arm, ratios of 1.00 and 0.98 give `tau = 0.055` and no
budget up to 50,000. With one row per arm they give 5,600. PR 2's projection arms held two or three
coefficients, and it was not hurt only because its pilots agreed. This plan does not rely on that.

### 6.2 A witness that vanishes by symmetry

The first candidate law (law L) and the first candidate offset (`W2`) both gave slope witnesses of
about 0.004 to 0.04 SD. Rev 1's wrong GLM kept `A W1` and moved the slope's plug-in by only
-0.15 SD, which the review caught (S1). None of these failures was visible from the formula. Each
became visible only once the number was computed, for every term. The design test therefore
asserts each declared displacement above a floor before the pilot: 0.4 SD for the ladder at
n = 1,000 and 3 SD for the wrong-`Qbar` witness, both terms.

## 7. Plot-matrix and refutation coverage

Eric requires both in in-flight work.

- `tests/unit/test_plotting_result_matrix.py`: families `projection_drtmle_known`,
  `projection_drtmle` (withheld: forest and curve plots draw points with no interval) and
  `projection_ctmle_oat` in `FAMILIES` (`:418`), with pins in `EXPECTED` (`:506`). An
  `effect_curve()` from a DRTMLE fit with a known mechanism draws its band; one from a withheld fit
  draws no band; one from C-TMLE draws no band.
- `tests/unit/_capability_sweep_support.py` (`:2600-2680`): new kinds `projection+drtmle_known`,
  `projection+drtmle`, `projection+ctmle_oat`, `projection+ctmle_oat+log_ratio`, and
  `curve_projection_drtmle` beside the curve kinds (`:2851-2881`).
  - The existing projection kinds change their rows: `refute` and the OVB rows become available on
    the difference scale (`:2619-2631`).
  - Each new kind asserts its status, its support label, and the refusals of 1.6.
- `tests/unit/test_sweep_coverage.py:75`: `UNSWEPT` stays empty.
- `tests/unit/test_projection_composition_operations.py`: rewritten as 4.5. It also pins that every
  refutation runs and prints no verdict on each projection kind, and that the EP kinds' rows are
  unchanged except R-curve-ep on the curve family.

## 8. Support rows and keys

Two rows in `_support_rows.py`, in a new `_projection_method_rows()` beside `_projection_rows`
(`:3417-3517`):

**`T49.drtmle.known`**: `point_row("T49.drtmle.known", ["projection-methods"], families=("P13",),
engine=("drtmle",), qualifiers=("known_mechanism",), cells=["dr_known_4k"], limits=...)`.
The default DRTMLE options (`_support_rows.py:102-110`) key `reduced_crossfit="pooled"`, which an
in-sample fit records. The limits:

1. "The study measures the pointwise Wald intervals of the coefficients of the projection on
   Linear(['W1']) fitted by DRTMLE with guard=('Q', 'g'), the univariate reduction and cubic
   reduced regressions, in sample, on a binary treatment whose probabilities are declared
   (treatment_probabilities=), with complete binary outcomes and a wrong outcome regression (a
   logistic GLM on the treatment and W1 that omits W2). The interval also needs the reduced
   regressions to be consistent; cubic polynomials in the scalar index
   (the treatment probability or the outcome prediction) were used. The
   basis, the law and n are not in the key."
2. "With the mechanism declared, the conditioning term of Benkeser et al. (2017) vanishes, so the
   interval holds with a wrong outcome regression; the ordinary projection TMLE's interval holds
   there too, and on this law its standard deviation was larger (predicted 0.0167 and 0.0177
   against 0.0157 and 0.0159). With an estimated mechanism the fit withholds its interval
   (reduced_regression_plugin).
   The ladder dr_slow measured a bias that grows with n under a mechanism error that breaks the
   level sets of the true mechanism."
3. "Every other DRTMLE composition of a projection reads experimental: another guard,
   cross-fitting, repeats, the bootstrap, weights, clusters and a pair of a multi-arm treatment.
   The log ratio, the bivariate reduction, strata=, missing outcomes or treatments, an
   intermediate, targeting='one_step' and evaluation= refuse. No comparator: R drtmle fits no
   projection."

**`T49.drtmle`** (`kinds=_POINT`, no qualifier, `cells=["dr_both_4k"]`). Its limit: "The study
measures the bias of the point estimate of the projection on Linear(['W1']) fitted by DRTMLE in
sample with correctly specified logistic outcome and treatment models. The interval is withheld
(reduced_regression_plugin), so the row covers the point only."

**`T49.ctmle_oat`** (`engine=_ctmle("oat", "per_arm")` (`_support_rows.py:313-314`),
`kinds=_POINT`, `cells=["ctmle_points_4k"]`). Its limit: "The study measures the bias of the point
estimate of the projection on Linear(['W1']) fitted by the per-arm outcome-adaptive C-TMLE in
sample, with a correctly specified logistic outcome regression and a logistic per-arm design. The
interval is withheld (generated_design_plugin): condition (v) of Benkeser, Cai and van der Laan
(2020) fails for an estimated outcome regression, and the projection's covariate reads phi(V), so
the fluctuated regression is not a function of the outcome prediction alone. A correct treatment
model alone does not make the point consistent."

The `T49`/`T50` common limit (`:3446-3452`) changes in two places. "The plug-in learner
(method='ep'), ..." gains "DRTMLE and the per-arm C-TMLE have rows of their own (study
projection-methods)". Its refutation and sensitivity sentence becomes "Refutations run and print no
verdict; the omitted-variable bound of a difference-scale coefficient reports limits as
descriptive."

## 9. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/conditional-effects.md` | a "Methods" subsection before "Refusals" (`:672`): the DR-TMLE projection (reduced regressions per term, the IC, the remainder, both branches' H1, H2 with its `Q_r` consistency condition, the withholding) and the per-arm C-TMLE points. It states the efficiency comparison on law P with a declared mechanism and a wrong outcome regression: SDs 0.0157 and 0.0159 for the DR-TMLE projection, 0.0167 and 0.0177 for the TMLE projection, and 0.0128 and 0.0136 for the efficient bound, which needs a correct outcome regression. The DR-TMLE is 6% and 10% tighter than the TMLE there. "Assessing a curve" (`:620-670`, `:643`) gets the truncation-curve routing, refutations and the OVB. "Refusals" (`:672-717`) gets every 1.5 text. "Status and evidence" (`:718-`) gets the new rows |
| `docs/technical-reference/dr-tmle/supported-estimands.md`, `theorem.md` | the projection as a supported estimand; the route row "projection coefficients" in the route table (`theorem.md:556-566`) with its index and withholding |
| `docs/technical-reference/collaborative-tmle.md:731-822` | the per-arm design admits the projection for points; "the diagnostic's cases" row |
| `docs/technical-reference/validation-methods.md:874, 921-960` | the projection axis in the OVB axis table, the `M`-hat term, the refusals |
| `docs/technical-reference/inference.md` | the status table gains `reduced_regression_plugin` |
| `docs/technical-reference/scope-and-refusals.md:93` | the conditional-contrast row's list |
| `docs/technical-reference/method-evidence/projection-methods.md` (new) and `validation-grid.md` | at registration |
| `docs/user-guide/conditional-effects.md` | one paragraph on which methods fit the projection and when the interval shows, in plain words. With known treatment probabilities the DR-TMLE interval is predicted to be 6% to 10% narrower than the ordinary fit's in the study's setting (the method page gives the measured figure), and with estimated probabilities it gives a point estimate only |
| `docs/roadmap.md` P1 (`:1674-1720`) | (c) and (d) shipped; what stays |
| `tests/prose-report.md` | `python -m tests.prose --update`, each finding judged |

`nox -s docs` before handoff. The numpydoc rules of `CLAUDE.md` apply to `fit_reduced`'s new
`weights` and the status record.

## 10. Order of work and CPU-hours

1. (d1), (d2): the truncation routing, `_refuse_projection` deleted, plasmode truths, R-curve-*.
   These are independent and small.
2. (d3), (d4): the OVB projection axis, the E-value texts, the R9 rows that stay.
3. (c2): the per-arm C-TMLE route, its refusals and exact laws.
4. (c1): weighted reductions, the DRTMLE route, the status, its refusals and exact laws.
5. Plot and sweep coverage.
6. The study: smoke all groups (under 0.1 CPU-h), then the pilot (about 0.4), sizing, `pilot_2` if
   needed, the declaration commit, and the run (expected 3 to 4 CPU-h).
7. Registration: support rows, docs, the prose ledger.

Steps 1 to 5 can merge with the study declared and unrun, as PR 1 did for its EP part, if the run
lags.

## 11. Open questions and answers

1. **The weighted reductions and their H1.** 2.1 states this plan's own derivation of BCLG Theorem 1
   with a known weight: `phi_j` multiplies the targets of `Q_r` and `g_r2`, and `g_r1` stays
   unweighted. **Review answer:** agreed, derived independently. `g_r1` carries no weight because
   the mechanism-branch residual `h` is orthogonal to every function of `Qbar_0`. Rev 2 adds the
   mechanism branch's own H1 (2.1 case 4, S8) and the `Q_r` consistency of H2 (N3). Still open for
   Eric only as part of the method page's review.
2. **A stricter status than the scalar DR-TMLE.** **Answer (coordinator):** acceptable.
   `reduced_regression_plugin` names `reopened_by` P1 until PR 4, then F42. The status reason
   cites the guide's rule and `theorem.md`'s route table, so a reader sees why the scalar contract
   differs (1.5).
3. **Is the DR-TMLE projection worth its surface?** **Answer (coordinator):** keep the method. The
   docs state the efficiency comparison (S9): with a declared mechanism and a wrong outcome
   regression on law P the DR-TMLE projection's SDs are 0.0157 and 0.0159, the TMLE projection's
   0.0167 and 0.0177, and the efficient bound's 0.0128 and 0.0136 (9).
4. **R-ovb-ratio's code.** **Answer (coordinator):** `IMPLEMENTATION_GAP`, following the MSM
   precedent (X82, through `_axis_gap`), without the words "no Riesz representer". The text says
   the coefficient "is not linear in the outcome regression, so the linearized bound it would need
   is not derived" (1.5). The shipped MSM text keeps its wording; PR 4's recode can align it.
5. **EP-curve recoding in PR 3.** **Answer (coordinator):** recoding stays in PR 4. R-curve-ep
   therefore keeps the shipped text, reason and roadmap of the row it replaces, scoped to EP
   curves (1.5), and PR 4 recodes it with the drafted text.
   R-curve-refute is a new refusal that PR 3's own capability creates, so it is not a recode.
6. **Refused DR-TMLE compositions.** **Answer (coordinator):** missing data, strata, the bivariate
   reduction and the log ratio stay refused in PR 3, with follow-ups under P1 (then F42). The
   composite route's observation-mechanism step has a linear term of its own
   (`theorem.md:205-224`), so the follow-up needs its own remainder audit, not only the per-term
   weights.

## Revision 2

Rev 2 applies `plan-pr3-review.md` (APPROVE WITH CHANGES) and the coordinator's answers. Every
changed number was recomputed: law P figures by `pr3review/lawP_AW1.py` and `alt.py`, bias and
control probabilities by `pr3review/bp.py`, sizing by `pr3review/size.py` at correlations 0, 0.002
and 0.5, the `D_A` witness by `p1pr3/da_AW1.py`, and the L-Q figures and cell counts inline.

| finding | change | where |
| --- | --- | --- |
| S1 slope witness nearly vanishes | wrong GLM is law L's `(A, W1)` learner; limit `(-0.2473, 0.6678, -0.4731)`; plug-in +5.35 / -4.95 SD; `L_2(F)`, ladder (-0.54, -0.69, -0.88 on the slope) and the `W2`, `W1 W2`, `W1` offsets recomputed; the witness gated on both terms | 5.1, 5.3, 6.2, 8, lessons |
| S2 `g_r2` weight unwitnessed | variant L-Q with a tie in `Qbar_0(1, .)`; each mutant's departure stated per variant; the drop-`phi_j` `Q_r` mutant departs only at `w = 2` | 2.1 witness table, 4.1 |
| S3 Indicators bridge | per-coefficient residual mask; bridge on `intercept=False` (intercept only under `intercept=True`), exact law only | 2.5, 3.5, 4.4 |
| S4 `phi` squared, `M` doubled | two input arrays; representer `submodel.observed @ M^{-1} e_j`; mutant "`M` doubled" | 3.5, 4.4 |
| S5 R-dr-tools sites | raised only at `EffectCurveResult.diagnostics`; the four study and data-only entries unchanged and tested; anchors corrected | 1.6, 3.1 |
| S6 refutation truths per kind | truth table per sweep kind, strata and CDE truths, the missing-treatment and two-mechanism cases | 1.6, 3.4, 4.3 |
| S7 withheld SE columns, `dr_glm` status | plug-in SE columns named; `dr_glm` gated, intercept `conservative`, slope `valid`; bias rows 6 to 8 | 5.2, 5.3, 5.5 |
| S8 mechanism-branch H1 | case 4 added; status reason extended | 2.1, 1.5, 9 |
| S9 efficiency comparison | the three SDs in the method page and user guide; SD of `D*` in 5.1 | 5.1, 9, 8 |
| N1 `2p` columns | equation (9) covariate stated per route | 2.1 |
| N2 H1 with no constant | stated | 2.1 case 3 |
| N3 `Q_r` consistency for H2 | stated, and in `T49.drtmle.known` | 2.1, 8 |
| N4 per-arm design wording | reworded | 2.2 |
| N5 `D_A` witness in the study | `d_star` reading: 1.063 / 1.113 predicted; the slope is the only study witness; not gated, with the pass probabilities that rule a gate out | 5.3 |
| N6 discrimination call and design bias | `(0.52, 1000)`; design bias 0.10; family 0.922 at 0.15 over 8 rows | 5.2, 5.3 |
| N7 correlation of the sizing table | stated (0.002); one-arm column recomputed | 5.4 |
| N8 `D_A` witness at a random seed | fixed seed; probability 0.83 stated | 4.1 |
| N9 weights, `target_weights`, curve OVB rows | rows added; `_axis_target_moved` branch; curve-family OVB rows stay refused | 1.3, 1.6 |
| found while applying S5 | the point-family `corrections` row opens `correction_check` on a DRTMLE projection fit, which is per arm only, and the curve-family `corrections` text becomes false for a DRTMLE curve. Both added with tests | 1.6, 3.1 step 8 |
| coordinator Q2 to Q6 | answers recorded; R-ovb-ratio recoded to `IMPLEMENTATION_GAP` X82; `reopened_by` P1 then F42; R-curve-ep keeps the shipped text, reason and roadmap until PR 4 | 11, 1.5 |

## Implementation correction (after `impl-review-pr3.md`)

| finding | change | where |
| --- | --- | --- |
| F1 known-mechanism predictions at the untargeted `Q` | recomputed at the targeted limit, epsilon (-0.0795, 0.0700): SD of `D* - D_A` 0.0157 / 0.0162, of `D*` 0.0163 / 0.0171, d_star ratios 1.039 / 1.057 (both inside the calibration band, so the study has no `D_A` witness; the fast-tier exact-law curve test is the witness); ladder -0.698 / -0.887 / -1.122 and -0.518 / -0.659 / -0.835; plug-in witness +5.35 / -4.86 SD; `dr_glm` 1.189 / 1.000 unchanged; sizing unchanged (3,600 / 5,600 / 10,800). A fit at n = 60,000 reads d_star 1.01 to 1.04, so the figures stay labelled predictions | 5.1, 5.3, 6.2; code `6549caff` |
| F2, F3 residual mask | relative tolerance, rounding witness, bridge test extended to sigma^2, bound and robustness value | 3.5, 4.4; `3e0ce204` |
| F4, nits | `correction_check` term-index witness at K = 2 and 3; `guard=()` curve corrections row mirrors the fit's refusal | 3.1, 4.1; `e0511702` |

## Redesign after the declared run (rev 3)

The declared run `c566a4c2` (commit `32f9d8ac`) failed two gated cells. The diagnosis is
`pilot-diagnosis-pr3.md`, and the review of this section is `redesign-review-pr3.md` (APPROVE WITH
CHANGES, S1 to S8 and nits applied below). Neither failure is an estimator defect. In both, the
design measured something other than what the cell was for.

The law-P quadrature models the outcome regression's limit under equations (8) and (9). The
declared estimator also solves (10). Equation (10)'s covariate `1_a g_r2,j / g_r1` goes to 0 at a
correct mechanism, but its fitted fluctuation grows like `sqrt(n)`. `Qbar*` therefore moves by an
amount that does not shrink with n. With `guard=("Q",)` the fit reproduces every quadrature figure,
and only the declared `("Q", "g")` departs from them.

This revision changes no margin, band, rule, law, offset or threshold. It redesigns two groups on
fresh streams, under a fresh declaration and before any new draw.

**Sources.** The probe scripts are in
`/tmp/claude-0/-home-user/f9635f3d-2d15-5643-88e8-7d8ff09fe129/scratchpad/pr3diag/`. Run them from
the `p1-pr3` worktree with `PYTHONPATH=src:.` and `OMP_NUM_THREADS=1`. Declared-stream probes
(`p9.py`) seed with `stream_seed(STUDY, "<stream>_sample" | "<stream>_fold_partition", group,
replicate)`. The earlier private probes (`p4.py`, `p6.py`) seeded with `default_rng`. `p4.py`
seeded through the salted `hash` of a string, so its batches cannot be reproduced. No planning
number below rests on `p4.py`. `p7.py` reproduces the run's replicates 0 to 4 of `dr_glm_4k` and
`dr_slow_1k` bit for bit. The reviewer's `rv_c.py` did the same for replicates 0 and 1 of the
three other groups (34 rows). The implementation commits the declared-stream readings as probe
artifacts (R3.8).

### R3.0 Route: a design bug, not a resize to cross a bound

`docs/development/method-benchmarking.md` ("Red cells") lists "adding replications to cross a
bound" and "dropping or relabelling a cell" as gaming. R3.1 raises `dr_glm_4k`'s R, and R3.2 drops
the `n1000` cells, so both need the route spelled out. Both changes go under the table's first row:
"a test or design bug that makes the cell measure the wrong thing". Under that row, a rerun under a
fresh declaration commit is allowed after a verdict.

- **`dr_glm` intercept.** The cell was sized from a harness that modelled the (8)+(9) estimator,
  not the declared (8)+(9)+(10) one. Its design showed a pass probability of 0.999 where the
  estimator actually run had about 0.4. Its R therefore measured the harness's estimator, not the
  claim.
- **`n1000` ladder rung.** The intercept rung measured a finite-sample bias of the opposite sign
  (+0.0022 with no offset), not the first-order term. That is outside the regime the ladder claim
  addresses. The `drtmle_oat_per_arm_strata_missing` precedent dropped its `n_500` rung on the
  same ground.
- **Why this is not gaming.**
  - The first verdicts stand and are published (R3.3).
  - The draws are new, and no row of a failed cell enters the new verdict.
  - R follows the declared sizing rule at a corrected planning value. The planning value is now
    lower than the one declared before, so R rises, which is the conservative direction.
  - No threshold, band or rule moves, and the ladder keeps its spacing and span.
- **One-time departure in `regenerate.py`.** The docstring's red-cell readings say "no cell is
  re-sized, re-drawn or downgraded after the run" and "No re-run buys a pass". They are rewritten
  to say that rev 3 departed from them once, under the design-bug route, for these two groups.
  They also gain the second-run readings of R3.4. The `dr_glm` reading's "diagnosed against the
  quadrature's predicted SE ratios (1.19 and 1.00)" becomes "the planning ratio 1.105 (pooled
  finite-n pilot reading 1.108) and 1.00, beside the declared-guard limit 1.143".

### R3.1 `dr_glm_4k`: conservative intercept

| quantity | value | source |
| --- | --- | --- |
| guard `("Q",)`, n = 200,000: reported SD x sqrt(n) / true SD / ratio, intercept | 0.994 / 0.837 / **1.188** (quadrature 0.993 / 0.835 / **1.189**) | `p5.py 200000 Q 1` |
| declared guard `("Q","g")`, n = 200,000, seeds 1 and 2: ratio, intercept | 1.148, 1.137, mean **1.143**; slope 1.001 | `p3.py 200000 {1,2}`, `p5.py 200000 Q,g 1` |
| run `c566a4c2`, 2,400 replicates: SD, mean SE, ratio (99% CI) | 0.01369, 0.01517, **1.108** (1.066, 1.151) | `properties.csv` |
| declared probe `glm4k_probe`, n = 4,000, 1,000 replicates: SD, mean SE, ratio | 0.013672, 0.015164, **1.109**; bias -0.0005 +- 0.0004; slope 0.982 | `p9.py glm4k_probe 1000 4 glm4k_probe.csv` |
| pooled n = 4,000 (3,400 replicates) | SD 0.013688, ratio **1.108** | `p10.py` |
| excluded: private probe (`p4.py`, salted seeds), 1,000 replicates | 1.162 | not reproducible (S4) |

"True SD" means the reported curve with its projection on the mechanism GLM's scores
`(1, W1, W2)(A - g)` removed. That is `LawP.conservative_ratio`'s construction, applied to the
fit's own curve.

- **Planning value.** The derived prediction is the declared-guard limit, 1.143. The cell measures
  the finite-n ratio at 4,000, which lies below it. The review (S4) declared, before the
  declared-stream probe ran, that the planning ratio is `min(1.12, pooled)` rounded down to 0.005
  and that R follows it.
  - The probe read 1.109, and the pooled value is 1.108, so the **planning ratio is r = 1.105**.
  - It is a pooled finite-n pilot reading, not a prediction.
  - The quadrature's 1.189 stays as the harness check, the (8)+(9) estimator under `guard=("Q",)`.
  - Predicted coverage: `2 Phi(1.959964 x 1.105) - 1 = 0.970`.
  - `PLANNING_RATIO = {"(intercept)": 1.105, "W1": 1.00}` and
    `PLANNING_COVERAGE = {"(intercept)": 0.970, "W1": 0.950}`.
- **Spread constant `k = spread x sqrt(R) / r`.** Measured three ways:

  | estimate | k | source |
  | --- | --- | --- |
  | first run, 10,000-draw bootstrap SD of the ratio | 0.736 | `p10.py` |
  | first run, by the reviewer (bootstrap SD, percentile half-width, delta method) | 0.742 / 0.738 / 0.736 | `rv_a.py` |
  | first run, percentile half-width, earlier estimate | 0.732 | `pilot-diagnosis-pr3.md` |
  | declared probe, 1,000 rows, 10,000-draw bootstrap | 0.681 | inline on `glm4k_probe.csv` |

  **Declare k = 0.74**, at least every estimate. The design function's `sqrt(0.51) = 0.714` reads
  narrow.
- **Sizing.** The clause passes when `r_hat - 2.5758 k r_hat / sqrt(R) > 1.07`. The convention is a
  pass probability of 0.999 at the planning ratio, with `z = 3.0902`:
  `R = (0.74 x 1.105 x (2.5758 + 3.0902) / 0.035)^2 = 17,522`, the smallest passing multiple of 400
  is **R = 17,600** (0.99904; 17,200 gives 0.99881). R is the same 17,600 at k = 0.736. At
  k = 0.732 it is 17,200. Pass probability at 17,600 (`p10.py`):

  | true r | 1.100 | 1.105 | 1.108 | 1.110 | 1.120 |
  | --- | --- | --- | --- | --- | --- |
  | pass probability | 0.990 | 0.999 | 0.9998 | 0.9999 | about 1 |

  For comparison, R = 8,800 (rev 3a) gives 0.925 at 1.105. The declared 2,400 gave about 0.39 at
  1.108.
- **Honest pass probability (S2).** Integrated over the planning uncertainty, `r ~ N(1.108, 0.014)`
  (the pooled ratio's SE at 3,400 replicates and k = 0.74), the predictive pass probability at
  17,600 is **0.928**. At sd 0.020 it is 0.858. A second red therefore has a probability of about
  7%, not 0.1%. More R buys little: R = 8,800 would give 0.829.
- **Other clauses at R = 17,600.** The coverage floor (0.90 against 0.970) and the bias clause
  (half-width `2.5758 x 0.0137 / 132.7 = 0.00027` against a margin of 0.0034) pass with probability
  about 1. The slope's `valid` row reruns with the group. It read 0.957 in the run and 0.982 in the
  probe, inside the sanity band (0.80, 1.20) of `Margins.se_ratio_sanity`.
- **Seeds.** `dr_glm_4k` takes `stream = "property_r3"` (R3.6). The cell names stay
  `dr_glm__intercept__conservative` and `dr_glm__W1__valid`.
- **Cost.** 17,600 x 0.50 s = 2.44 CPU-h.

### R3.2 The slow-mechanism ladder: (4k, 16k, 64k)

The 1k rung goes. At n = 1,000 the intercept's bias read -0.26 SD in the run and -0.095 +- 0.05 in
a 400-replicate private probe (`p6.py 1000 1000 1 400 4`). A pass needs -0.383 or below at
R = 1,000, and no reachable R passes. Scaling the offset does not help at 1k: at 2 x and 3 x the
intercept reads -0.136 and -0.244 SD (`p6.py 1000 1000 {2,3} 400 4`). The law and the offset
`n^(-1/3) W2 (1 + W1)` are unchanged.

**Top rung: 64k, not 32k.**
- 64k keeps the factor-4 spacing and the factor-16 growth span of the first ladder.
- The declared probe measured it, whereas 32k would need its own probe.
- It costs about 1.3 CPU-h more than 32k.

| rung | intercept (SD units) | slope (SD units) | source |
| --- | --- | --- | --- |
| 4k | -0.634 | -0.531 | run `c566a4c2`, `properties.csv` (R = 1,000; planning only) |
| 16k | -0.961 | -0.800 | same |
| 64k | **-1.401 +- 0.141** | **-0.898 +- 0.118** | declared probe `ladder_probe`, 100 fits (`p9.py ladder_probe 100 4 ladder_probe.csv`). Raw bias -0.00460 / -0.00354, SD 0.00329 / 0.00395 (root-n extrapolation from 16k: 0.00344 / 0.00393), SE ratio 1.151 / 1.024. The SE combines the bias and SD errors by the delta method: `sqrt((1 + b^2 / 2) / m)` |
| superseded: private 40-fit probe | -1.25 +- 0.16 | -1.28 +- 0.16 | `p6.py 64000 64000 1 40 4`; replaced by the 100-fit declared probe (S7) |
| quadrature `R_3` proxy (sign and floor only) | -0.887 / -1.122 / -1.418 | -0.659 / -0.835 / -1.056 | `LawP.remainder_displacement` at 4k / 16k / 64k |

The proxy overstates the bias because it ignores equation (10)'s response under a slow mechanism.
With the 1k offset at n = 16,000, the bias is -0.0116 against the proxy's -0.0219
(`p4.py slow_off1k_at16k 160 2`; private seeds, diagnostic only). The proxy keeps plan 6.2's role
only: the signs, and a floor of 0.4 SD at the smallest rung, which now reads at 4k.

- **R per rung: 1,000.**
  - At the smallest planning rung (0.531), the miss probability is 1.4e-10
    (`repeated_sizing.bias_discriminated_probability(Margins(), 0.531, 1000)`). At a pessimistic
    0.45 it is 8.9e-5.
  - The 64k slope (-0.898) misses with probability about 0.
- **Growth from 4k to 64k.**
  - Planned at 0.766 on the intercept and 0.367 on the slope. The verdict SE is
    `sqrt(2 / 1000) = 0.045`, and the rule needs growth above 0.116.
  - At the planning values both pass with probability about 1.
  - At the probe's 99% low end, the intercept passes with probability about 1. The slope's low-end
    growth is 0.062, where it passes with probability 0.12.
  - **Predictive pass probability.** Combining the verdict SE, the probe SE (0.141 / 0.118) and the
    4k planning SE (0.032): 1.000 on the intercept and **0.973** on the slope (inline, `p10.py`
    figures).
  - `ladders["dr_slow"]` becomes `(4_000, 16_000, 64_000)`. The growth cells keep their names, and
    their bootstrap seeds take the new sizes.
- **Seeds: all three rungs on `property_r3`.** The precedent replayed its unchanged rungs on their
  first-run streams. Here, replaying 4k and 16k would make the verdict data the same rows the
  planning values came from, so fresh streams avoid that. Cells become
  `dr_slow_n{4000,16000,64000}__{term}__first_order`, and `PREDICTED_SIGNS` is unchanged (-1, -1).
- **Cost.** By CPU time, a 64k fit takes 4.7 x a 16k fit (5.4 s against 1.15 s, `p8.py`). Against
  the smoke's 1.88 s at 16k, that gives about 8.8 s at 64k. The rungs cost 1,000 x
  (0.70 + 1.88 + 8.8) s = 3.16 CPU-h. The smoke (R3.8) replaces the 64k figure.

### R3.3 Publishing the two red rows of `c566a4c2`

- **`dr_glm__intercept__conservative`, red.**
  - Read under the declared "defect suspect" reading, the diagnosis found no estimator defect:
    - coverage 0.9675, CI (0.957, 0.976);
    - SE-ratio CI (1.066, 1.151), which excludes 1;
    - bias equivalent.
  - It found a design bug (R3.0). For that run, the claim of a conservative interval at a correct
    parametric mechanism is withheld, and the redesigned cell decides it.
- **`dr_slow_n1000__intercept__first_order`, red.**
  - The declared reading applies: "a control that does not detect ... a red of the study, not of
    the estimator".
  - The ladder's claim (5.3: the projection's first-order bias under a slow mechanism is visible
    and grows with n) is withheld until the redesigned ladder passes.
- **Study page section "The re-declared cells" (S3).** History is not publication. The study page
  (`docs/technical-reference/method-evidence/<projection-methods page>`) gets a section modelled on
  the precedent's "The re-declared ladder", with two tables.
  - **`dr_glm` intercept, first run.** It shows:
    - SE ratio 1.1076 (99% CI 1.0661 to 1.1514);
    - coverage 0.9675 (0.957 to 0.976);
    - bias 0.00075;
    - the (8)+(9) limit 1.189 against the declared limit 1.143;
    - the n = 200,000 guard table of `pilot-diagnosis-pr3.md`;
    - the pooled 4k reading 1.108.
  - **`dr_slow_n1000`, first run.** It shows:
    - -0.26 SD on the intercept and -0.44 SD on the slope;
    - the private probe's -0.095;
    - the +0.0022 bias of the no-offset fit at 1k;
    - the 2 x and 3 x offset readings.
  - **Limitation of the first-order claim.** At n = 1,000 on law P, the slow mechanism's bias on
    the intercept is masked by an opposing finite-sample bias.
  - **Quoted values.** The page quotes them through `tests/studies/evidence/claims.py` from
    committed artifacts. The first-run values come from the probe artifact's `first_run` rows
    (R3.8), which copy them from `c566a4c2`'s `properties.csv`.
- **What the second run supersedes.**
  - It replaces every artifact in `tests/canonical/projection_methods/`.
  - The rev 3 cells (`dr_glm_4k`, all rungs, the growth cells) supersede the first run's, and the
    `n1000` cells cease to exist.
  - Every other row reproduces the first run's (R3.5).
  - The `regenerate.py` docstring and the manifest `configuration` cite `c566a4c2`, its two red
    rows and `pilot-diagnosis-pr3.md`.

### R3.4 Readings of the second run (declared now, S2)

- **A red rev 3 cell publishes red.** This covers `dr_glm__intercept__conservative`,
  `dr_glm__W1__valid`, any `dr_slow` rung and either growth cell.
  - Its claim is withheld.
  - An owner row goes in `docs/roadmap.md` under `reporting` (owner P1, then F42 after PR 4).
  - PR 3 does not resize, redraw or re-ladder that cell again. There is no rev 4 for these cells.
- **Registry.** `publication_policy="gated"` refuses publication on a failed verdict
  (`registry.py:277-280`). So the rev 3 declaration sets **`publication_policy="reporting"`
  before the run**, which is the "declare the route before the repeat run" requirement of the
  red-cell table.
  - Under `reporting` the study registers with any red rows published, and the claims they gate
    are withheld in the docs and the evidence grid.
  - The unchanged groups cannot hide a red under `reporting`: they reproduce rows that passed, and
    the R3.5 check stops the run on any verdict flip.
- **A red on an unchanged group** cannot occur without a determinism failure. That failure stops
  the run as a defect suspect, and the run publishes nothing.
- **Error rates.** Over two attempts at the same claim, the false-pass rate at the boundary is at
  most about 1% (0.5% each, rule C). The honest pass probability of the redesigned cells together
  is about 0.93 x 0.97, roughly 0.90.

### R3.5 The second declared run

**What it fits.** The whole study, at one new declared commit.
- The unchanged groups keep their labels and the `property` stream: `dr_known_4k` (R = 5,600), the
  primary (2,400), `dr_both_4k` (2,400) and `ctmle_points_4k` (2,400). Sample and fold seeds depend
  only on the record's seed, the stream label, the group label and the replicate. The primary
  uses `replicate_seed(record, scenario, replicate)`. Verdict bootstraps key on `(family, cell)`
  or `(family, cell, size)` (`property_verdicts.py:407, 2334, 2376`). Their rows and verdicts
  therefore reproduce `c566a4c2`'s.
- `dr_glm_4k` (17,600) and the three rungs (1,000 each) draw on `property_r3`.

**Why not a partial run.** The driver has no partial declared run.
- `regenerate.main` calls `generate_property_rows(n_jobs=...)` over every group. Passing `groups=`
  only checks declared cells (`projection_methods_properties.py:210-245`).
- The resume key covers the code, so no checkpoint of `c566a4c2` carries over
  (`regenerate.py:_claim_scratch`).
- A partial run would need three changes: a declared `--groups` path in `declared_run`, a merge
  with the first run's committed `property-replicates.parquet`, and a manifest that records two
  commits and two stacks.
- That would save about 1.5 CPU-h. The full run keeps one commit, one manifest and one stack.

**Determinism check, as code (S6).** Add `tests/canonical/projection_methods/first_run.py`,
listed in the record's `modules`.
- **What it reads.** It reads the first run with
  `git show c566a4c2:tests/canonical/projection_methods/<file>` through `subprocess`, for
  `property-replicates.parquet`, `replicates.parquet`, `properties.csv` and `summary.csv`.
- **What it compares.** The rows of the four unchanged groups and the primary: estimate,
  `std_error`, covered and rejected per replicate. It also compares their summary rows: verdict,
  intervals and SE ratios.
- **Outcomes.**
  - Exact equality is expected.
  - A relative difference within 1e-9 is recorded with the stack difference. The first run's stack
    is in its manifest, and this run's is in `run.log`.
  - Anything larger, or any verdict flip, raises and stops the run.
- **Where it runs.** The shared driver gains one optional hook, `study.check_rows(rows,
  property_rows)`, called in `regenerate.main` after the property rows are generated and before
  the verdicts. Its returned lines go to `RUN_NOTES`, which `run.log` publishes. That is about
  5 lines in `regenerate.py`, plus a unit test of the hook with a mismatching frame and a matching
  frame.
- **Manifest.** The `configuration` names both commits (`32f9d8ac` declared the first run, the rev 3
  commit declares this one), both streams, and the check's outcome line.

**Cost** (declared seconds, `run_cpu_hours`):

| item | seconds x R | CPU-h |
| --- | --- | --- |
| dr_known_4k | 5,600 x 0.55 | 0.86 |
| primary | 2,400 x 0.55 | 0.37 |
| dr_both_4k | 2,400 x 0.32 | 0.21 |
| ctmle_points_4k | 2,400 x 0.03 | 0.02 |
| dr_glm_4k | 17,600 x 0.50 | 2.44 |
| ladder 4k, 16k, 64k | 1,000 x (0.70 + 1.88 + 8.8) | 3.16 |
| total | | **7.06** |

The first run measured about 0.85 x its declared seconds, so expect about 6.0 CPU-h, or about
1.8 h of wall time on 4 cores. A smoke of the redesigned groups adds about 0.06 CPU-h.

### R3.6 Streams (S8)

- **Stream pair.** `property_r3 = ("property_r3_sample", "property_r3_fold_partition")`.
- **Group field.** Add `stream: str = "property"` to `Group`. It overrides only the declared
  `property` stream. `smoke`, `pilot` and `pilot_2` keep their own streams for every group.
- **One function.** `sample_seed(label, replicate, stream)` and `fold_seed(...)` both route through
  `_stream_labels(label, stream)`. It returns `STREAMS[group.stream]` when
  `stream == "property"`, and `STREAMS[stream]` otherwise.
- **Same mapping everywhere.** `_draw`, `_replicate` and the failure accounting's
  `seed_of=lambda key: sample_seed(*key)` all call these functions, so a lost replicate records the
  seed it was drawn with.
- **Probe streams.** `glm4k_probe` and `ladder_probe` (declared above) and `limit_probe` (R3.8)
  are named in `STREAMS` for the uniqueness test. No group reads them.

### R3.7 Corrections for the equation (10) SDs

The declared estimator's curve SDs x sqrt(n) at n = 200,000 (`p3.py`, `p5.py`):

| fit | intercept | slope |
| --- | --- | --- |
| DR-TMLE, declared guard | 0.967 (seed 2: 0.962) | 1.024 (seed 2: 1.025) |
| DR-TMLE, `guard=("Q",)` | 0.994 | 1.036 |
| TMLE projection, `guard=()` | 1.031 | 1.093 |

- **`docs/technical-reference/conditional-effects.md:746-748`.**
  - Replace "0.0157 and 0.0162 ... 0.0163 and 0.0171 ..., about 4% and 5% wider" with the large-n
    fit figures at n = 4,000: 0.0153 and 0.0162 for the declared DR-TMLE projection, against
    0.0163 and 0.0173 for the TMLE projection, about 6% wider on both terms.
  - Add one sentence: the quadrature's 0.0157 / 0.0162 are the limit without equation (10), whose
    fluctuation along a vanishing covariate moves the outcome regression's limit by an amount that
    does not vanish with n.
  - The efficient bound (0.0128 / 0.0136) is unchanged.
  - The paragraph still ends "inside the calibration band", because run `c566a4c2` read d_star
    ratios of 1.033 and 1.008.
  - Follow the documentation procedure (`python -m tests.prose`, refreshed ledger).
- **`READING_CLAIMS["d_star_reading"]`.** The quadrature's 1.039 / 1.057 become the
  (8)+(9) estimator's figures. The declared estimator's limit carries the equation (10) move, and
  `c566a4c2` read 1.033 / 1.008, both inside the band, so the reading is still not a `D_A` witness.
  The "0.96 and 0.95" mutant figure is labelled as quadrature.
- **Superseded by rev 3.** This plan's 5.1 (SD, conservative-ratio and ladder figures), 5.2
  (`dr_slow_1k` and `dr_glm_4k` rows), 5.3 (ladder and `dr_glm` rows), 5.6 (cost), 6.2 (the 0.4 SD
  floor at n = 1,000, which now reads at 4k) and the F1 row are each marked "superseded by R3".

### R3.8 Fast-tier and design-test changes

- **Probe artifacts.** `tests/studies/projection_methods_limit.py` regenerates them, joins the
  record's `modules`, and is checked by `test_study_provenance.py`. The design test reads the
  artifacts and never refits.
  - `tests/studies/projection_methods_limit.csv` holds:
    - the five 200k fits above, recomputed on `limit_probe` (guard, replicate, the reported and
      true SD per term, the ratio);
    - the `glm4k_probe` summary;
    - `first_run` rows copied from `c566a4c2`'s `properties.csv` (the two red rows and the `dr_glm`
      SD and mean SE), with the commit named.
  - `tests/studies/projection_methods_probes.parquet` holds the per-replicate rows of
    `glm4k_probe` (1,000) and `ladder_probe` (100). The rows already drawn by `p9.py` on those
    stream labels are what the module writes.
- **`test_the_law_p_readings_are_the_plans`.** Keep the quadrature pins and rename `dr_known_sd`
  and `conservative_ratio` as the (8)+(9) readings.
- **New `test_the_quadrature_is_the_guard_q_estimator`.** The `("Q",)` ratio is within 0.005 of
  1.189, and the reported SDs are within 1.5% of the quadrature.
- **New `test_equation_10_moves_the_conservative_ratio`.**
  - The declared-guard mean ratio lies in (1.12, 1.16).
  - The pooled 4k ratio is computed from the artifact's `first_run` and `glm4k_probe` rows.
  - Assert `PLANNING_RATIO["(intercept)"] == min(1.12, floor(pooled / 0.005) x 0.005)`, which is
    1.105.
- **`test_the_dr_glm_clauses_pass_at_their_planning_figures`.**
  - Planning figures 1.105 / 0.970.
  - `RATIO_SPREAD = 0.74` is declared. The test computes the constant from the artifact rows: a
    10,000-draw bootstrap on `stream_seed(STUDY, "ratio_spread")` over the probe rows, and the
    recorded first-run 0.736. It asserts `RATIO_SPREAD` is at least each.
  - `conservative_pass_probability` reads `RATIO_SPREAD`. The test asserts that R = 17,600 is the
    smallest multiple of 400 with pass probability >= 0.999 at (1.105, 0.74), computed by search.
    It pins no third digit.
  - It publishes the predictive 0.928 at sd 0.014, to a tolerance of 0.01.
- **Ladder tests.**
  - `test_the_ladder_is_the_plans_and_each_other_offset_vanishes_on_a_term` takes the quadrature at
    4k / 16k / 64k: -0.887 / -1.122 / -1.418 and -0.659 / -0.835 / -1.056.
  - `test_every_declared_witness_clears_its_floor_before_the_pilot` reads the 4k rung.
  - `test_every_ladder_rung_and_growth_cell_detects` reads the planning rungs. The 4k and 16k values
    come from the `first_run` rows, and 64k is computed from the probe rows.
    - Discrimination is above 1 - 1e-9 at the smallest.
    - Growth is 0.766 / 0.367, with predictive pass probability above 0.95 on each term.
  - `test_the_declared_signs_are_the_conditioning_terms` covers the new rungs.
- **Groups, cells, record, streams, cost.**
  - `test_the_groups_are_the_plans`: `dr_glm_4k` at 17,600 on `property_r3`, rungs 4k / 16k / 64k
    on `property_r3`.
  - `test_every_cell_is_declared_once_and_the_record_reads_them`: reads `STUDY.property_cells` and
    the module. It requires `n64000` cells, no `n1000` cells, and `publication_policy ==
    "reporting"`.
  - `test_each_stream_has_its_own_samples_and_folds_per_group` adds `property_r3`, `glm4k_probe`,
    `ladder_probe` and `limit_probe`. For every group on `property_r3` and replicates 0 to 9, it
    asserts the sample and fold seeds differ from the `property` seeds of the same label.
    `seed_of` returns the routed seed.
  - `test_the_smoke_cost_stays_inside_the_cost_gate` needs a 20-replicate smoke of the redesigned
    groups in `projection_methods_smoke.csv`, with `LADDER_SECONDS[64_000]` taken from it.
  - New test of `first_run.py`. A frame equal to the first run's passes. A 1e-12 relative change
    passes with a note, and a 1e-6 change or a flipped verdict raises. It runs on a small fixture,
    not on `git show`.
- **Nits in `tests/studies/projection_methods.py` and `projection_methods_law.py`.**
  - The module docstring's ladder ("1,000, 4,000 and 16,000 rows").
  - The `PLANNING_RATIO` comment ("the quadrature's predicted ratios (1.19 ...)").
  - `LADDER_SECONDS` keyed on 1,000.
  - `LADDER` (`projection_methods_law.py:48`).

  All four follow R3 and cite it.
- **`regenerate.py` docstring.** The one-time departure and the second-run readings (R3.0, R3.4),
  the first run and its two red rows, and the determinism check.

### R3.9 Reviewer's answers recorded

- **(a) Planning at r = 1.12 was not circular, and the label changes.** The cell measures the
  finite-n ratio at 4,000, not the limit. Adding the failed run lowers r and raises R, which is the
  conservative direction. Rule C's false-pass rate at a true 1.07 is at most 0.5% per attempt
  whatever R is, and the draws are fresh. 1.12 was a pooled finite-n pilot reading, not a
  prediction; the prediction is the declared-guard limit 1.143.
  - Since the review, the declared-stream probe (S4) replaced the unreproducible private probe. The
    pooled reading fell to 1.108, so under the declared rule the planning value is 1.105, with
    R = 17,600.
- **(b) Replacing the 1k rung with 4k / 16k / 64k is a legitimate redesign.** It repairs a control
  and downgrades no claim. It keeps the factor-4 spacing, the factor-16 span, the law, the offset,
  the margin and the rule, and it matches the `n_500` precedent. Planning from the failed run's 4k
  and 16k rows is acceptable because they passed with wide margins and only size the cell. Fresh
  streams keep the verdict rows apart from the planning rows. The 1k result is published as a
  finding (R3.3).
- **(c) The unchanged groups reproduce `c566a4c2`.** The seeding depends only on the record's seed,
  the stream, the label and the replicate (the primary on the scenario index). `rv_c.py` matched 34
  rows bit for bit. numpy has since moved from 2.5.5 to 2.5.4, so the check tolerates library
  drift (R3.5).
