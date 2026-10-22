# X82 plan: refutation and sensitivity checks for every estimator, with evidence-gated interpretation (rev 2)

- Row: roadmap id X82 (next free after X81, TRACKER log 2026-10-21). TRACKER row 31 (new).
- Requested by Eric, 2026-10-21 23:24Z, thread "Refutation and sensitivity checks plan"
  (cmsg_01SGEzGjUnRawkmyRzYxJfL9XYwZGgPT4NXTwsSvdHZsxK):
  > have a thread plan how to build the refutation checks for all estimators. only exclude
  > estimators if its computationally unfeasible or the calculation is unknown. especially make
  > sure sensitivity simulation results like adding a common cause, making the treatment random,
  > adding a random covariate to nuisances (see dowhy for comparators; this list may be
  > incomplete) and the evalue are available. gate interpretation assertions behind
  > theory/simulations rather than the availability of these tests themselves. [...] we are
  > committing a plan first before implementation in the library
- Repo base: cleverly-tmle main 4b11f391 (2026-10-21, after #382). Plans main e3bf151; the source
  answers `X82-sources.md` are on plans main 7ffd0d8.
- Branch: `claude/project-thread-wcd6aj` in both repos. This revision changes the plans repo only.
- Status: rev 2. Rev 1 had the Opus plan review `X82-plan-review.md` (amend then implement:
  3 blockers, 7 majors, 12 minors). Rev 2 remediates every finding and folds in the source
  answers R1 to R6. Eric's section 12 decisions stand. Two new questions for Eric are in
  section 12 (Q5, Q6), each with a default that lets Part A start.

## Rev 2: review remediated (2026-10-22)

This section lists each finding and where rev 2 answers it. The body of the plan is rewritten to
match. No rev 1 text survives that this table contradicts.

| id | finding | what changed | where |
| --- | --- | --- | --- |
| B1 | the whole-trajectory permutation is invalid on censored or survival panels | the longitudinal placebo draws a full treatment trajectory from a covariate-free first-order Markov kernel, independent of the panel, then masks it by the observed at-risk pattern. A five-line proof gives the exact null for every policy, censoring, competing risks and repeated outcomes. An exact-enumeration check gives a contrast of exactly 0; the mutation that stratifies the draw by follow-up pattern gives +0.384. Per-node permutation is rejected because it destroys persistence | 5.1.2, 4.3, 8.5 |
| B2 | the held-design generated-outcome readings of SE ratio and coverage are not exact when the target's influence curve has a covariate part | the held design reads bias only (exact for every target). It reads SE ratio and coverage only where the covariate part is identically 0 on the generated law, a condition the code checks. SE ratio and coverage elsewhere come from a plasmode with `W` resampled from its empirical law, where the truth is exact by finite enumeration. A check reproduces the defect (held-design SE ratio 1.190, coverage 0.978) and the fix (plasmode SE ratio 0.972, coverage 0.946) | 5.5, 5.6, 4.2, 4.3 |
| B3 | a family predicate licenses verdicts on fits the study did not cover | the registry row carries the calibration axes: method, axis, outcome family, treatment kind, learner fingerprints, cross-fitting and fold count, inference status, node count, and the `n` and effective sample size range. The study artifact records each cell's configuration. A fast-suite check fails when a row's scope is wider than its cells. Negative-control evidence comes from cells on a declared control law | 4.1, 4.3, 8.2 |
| M1 | null cells pass too rarely under perfect calibration; power cells are not sized | size cells use a Bonferroni-adjusted one-sided Clopper-Pearson limit, with `N` chosen so that all calibrated cells pass together with probability at least 0.90. `N` = 5,600 for Part B (81 readings) and 5,500 for Part C (75 readings). Power cells are sized from the computed power of each declared defect. Computation and output are in 8.3 | 8.2, 8.3 |
| M2 | several V cells have no theorem or standard step | the placebo verdict uses the SE-free t statistic on the permuted draws. Its `t_{R-1}` reference is a standard step given i.i.d. draws, which hold by construction. R1 found no theorem for a refitted AIPW or TMLE, so the remaining condition (conditional normality, negligible conditional bias) is measured, not proved, and the reading says so. A check gives size 0.045 to 0.051. Subset and negative control are V only where the fit's SE has validity theory | 5.1.3, 6 |
| M3 | no linear-remainder statement | new section 5.13: one row per family and reading. DR-TMLE subset, negative-control and limit readings are V only with a known mechanism (H2). The DR-TMLE placebo calibration includes a non-H1 law with an estimated index | 5.13, 8.2 |
| M4 | X66 missing; learned-rule placebo; MSM placebo | X66 joins Part F. Learned-rule contrasts join the placebo (exact null, no frozen rule needed). The MSM placebo reads an exact zero for product weights and tensor designs; elsewhere it reports the computed projection null as L1, with the reason no verdict exists | 5.1.1, 5.1.4, 7 |
| M5 | survival, competing and repeated generated outcomes undefined | held-history form: the original exit is recoded as censoring, and the generated event reads only `(W, Ā)`. That censoring is at random by construction, and the static-regimen truth is a closed form. Bias only (B2). Dynamic, MTP, stochastic and incremental targets use the plasmode | 5.5.2 |
| M6 | the shift mixes fold noise | each noise refit is paired with a same-seed baseline refit on the same folds. The report gives the paired shift and the seed-only spread. The same holds for `bootstrap_stability` | 5.2, 5.4 |
| M7 | budget underestimated | a timing probe (8.6) and the recorded 920 CPU-seconds of a default-library LTMLE fit give 3,250 CPU-hours, about 34 days of one 4-vCPU VM. Default-library calibration costs 1,960 to 60,107 CPU-hours per configuration, so it is excluded on cost (8.7) | 8.6, 8.7, Q5 |
| m1 | DiM subset witness not exact | the witness uses the HT statistic with known `g` | 4.3 |
| m2 | `f` versus `m/n` | `rho` uses `m/n` | 4.2, 5.3 |
| m3 | X46 numbers misread | dropped. The study measures fold noise directly (8.2) | 5.3 |
| m4 | DoWhy draw law | `placebo_mode="draw"` draws i.i.d. from the empirical marginal of `A`, for every treatment kind. This is a deliberate departure from DoWhy's Bernoulli(0.5) and N(0, 1), which break positivity and MTP support | 3.1, 5.1.1 |
| m5 | two DoWhy files unmapped | rows added | 3.1 |
| m6 | pre-treatment control near a function of the adjustment set | refused below a cross-fitted residual-variance floor, and refused when the control is in the primary adjustment set, with a nonzero witness | 5.7 |
| m7 | future-treatment control reason | reason rewritten. Included under a declared no-feedback design | 3.2, 5.7 |
| m8 | 5.4 and 5.12 relied on unread sources | rewritten on the R2 and R4 answers, with their read status | 5.4, 5.12 |
| m9 | ATT/ATC E-value research item | new item R7 | 9, 10 |
| m10 | Monte Carlo truth error | the bias test adds the truth's Monte Carlo variance. Point plasmodes have an exact truth | 5.6 |
| m11 | no lower size bound | the lower limit is reported. A conservative null cell does not gate; its power cell does | 8.2 |
| m12 | fold redraw in subset | the subset refit keeps the original fold labels of the drawn units | 5.3 |
| R1-R6 | source answers landed | folded into 0, 3.1, 5.1, 5.4, 5.6, 5.9 to 5.12, 9, 10. Only published and AM rows are cited as read | 0, 10 |

Rejected findings: none. One review proposal is narrowed. For the non-tensor MSM placebo the
review proposed a two-estimate comparison with a joint influence curve. Rev 2 does not adopt it as
a verdict. The permutation centre and the null estimate share data, and their joint law is not
derived (5.1.4). The null is still computed and reported.

## 0. Sources and read status

| source | what it supplies here | read status |
| --- | --- | --- |
| cleverly-tmle main 4b11f391: `src/cleverly/validation/refute.py`, `src/cleverly/assessment.py`, `src/cleverly/sensitivity/*.py` | the shipped instruments, their rules and their refusal tables | read for this plan (locators below) |
| `docs/technical-reference/validation-methods.md`, `docs/technical-reference/inference.md` | the reader-facing account of every instrument, and the inference statuses | read |
| `docs/roadmap.md` rows X9, X11 (o), X47, X48, X49, X50 (e), X51 (f), X65, X66, X67, X74, F12, F13, F15, F16, F27, F34, F35 | the existing owners of parts of this work | read |
| `LINEAR-REMAINDER-AUDIT.md` (plans repo) | the exposure of each shipped interval | read |
| `tests/unit/_capability_sweep_support.py` (`KINDS`) | one fit of each kind that the capability sweep checks | read and run: section 2.2 is its output |
| DoWhy at `2116d5cbace5a057937e03b2efba95c13140cc4c`, `dowhy/causal_refuters/*.py`, `dowhy/causal_refuter.py` | the comparator refuters and DoWhy's significance rule | read for rev 1; R6 adds the locators in 3.1 |
| `X82-sources.md` (plans main 7ffd0d8): R1 to R6 | the source answers of the research session | read. Each source row there is marked published, AM or preprint. This plan cites only published and AM rows as read. Preprint rows back plan reasoning and are never cited in docs |
| Ding and VanderWeele (2016); Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis (*Rev Econ Stat*, forthcoming); Sharma and Kiciman (2020) | the shipped E-value, omitted-variable bound and simulated-confounding theory | already cited by the shipped pages. `X82-sources.md` marks the second as preprint (arXiv v6) and the third as preprint. This plan adds no new claim from either |

## 1. The ask, and the principle that answers it

Eric asks for three things.

1. Every estimator gets the refutation and sensitivity checks whose calculation is known and whose
   cost is feasible. A check is excluded only when its calculation is unknown or its cost is
   infeasible, and the exclusion says which.
2. The DoWhy family is the comparator set, and the set may be incomplete: placebo (random)
   treatment, random common cause, data subset, bootstrap, dummy outcome, add unobserved common
   cause, and the E-value.
3. An interpretation sentence or verdict ships only when theory or a simulation backs it. A
   check that runs does not, by running, license any reading of its output.

Point 3 is the design centre of this row. It needs one rule, stated once and enforced in code:

> **Evidence ladder.** Every number an instrument reports sits on one rung. A report may say only
> what its rung licenses, for the fit configuration that produced it.

| rung | name | what must exist | what the report may say |
| --- | --- | --- | --- |
| L0 | computed | the instrument runs and is tested for the right arithmetic | the numbers, with no reading |
| L1 | exact target | a derivation of the target on the perturbed law, an exact finite-support law test with a nonzero witness, and a deliberate-mutation control | "on the perturbed law the target equals T", beside the numbers |
| L2 | calibrated rule | L1; a decision rule whose reference distribution follows from a cited theorem or a standard step, or is exact on a generated law; and, unless the reference is exact, a registered study whose cells cover this fit's configuration and measure the rule's size and power | a verdict (`passed` / `failed`) and its scope sentence |
| L3 | design reading | L2, plus the declared assumptions under which a failure points to a named cause, such as a valid negative control | the named cause, conditional on the declared assumptions |

"Covers this fit's configuration" is defined in 4.1 (B3). The
[Theory and comparators](https://github.com/esbraun/cleverly-tmle/blob/main/docs/architecture-invariants.md#theory-and-comparators)
invariant still holds. A comparator corroborates a construction and never replaces a derivation or
a calibration study.

## 2. What exists today

### 2.1 Estimator families

| family | methods | result family | refit replay |
| --- | --- | --- | --- |
| point TMLE | `TMLE` on arm means, ATE, RR, OR, ATT, ATC, multi-arm, PAR, PAF, natural course, regimes, known stochastic regimes, learned rules, MTP shifts (scalar and vector), incremental (binary and categorical), point MSM, CDE, missing outcomes, missing treatment, known mechanism, clusters, strata, weights, CV-TMLE, repeats, point-treatment survival (`TimeToEvent`) | `point` | yes |
| collaborative TMLE | `CTMLE` greedy, ordered, discrete, lasso, learners, `oat`, per-arm `oat`, `derivative` (C-TMLE0) | `point` | yes |
| DR-TMLE | `DRTMLE` with every guard, MAR, composite, multi-arm | `point` | yes |
| longitudinal TMLE | `LTMLE` static, dynamic, stochastic and MTP regimens; survival and competing risks; repeated outcomes; longitudinal MSM; clusters; cross-fitting; repeats; known node mechanisms; hazard and isotonic survival models | `longitudinal` | yes |
| SDR | `SDR` (sequentially doubly robust), including repeated outcomes | `longitudinal` | yes |
| IPSI | `IPSI` (Kennedy incremental over time), including repeated outcomes | `longitudinal` | yes |
| sequential baselines | `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula` | `longitudinal` | yes |
| structural nested mean | `StructuralNestedMean` (`snmm`), influence-curve intervals | none (X74) | not declared |
| adaptive-propensity IPTW | `AdaptiveIPTW` | not on main (X21 in progress, thread alognj) | - |

`variable_importance` is an assessment that refits, not an estimator. It is out of scope.

### 2.2 Instrument coverage on main 4b11f391

The table is the output of the capability rows on the sweep's fits
(`tests/unit/_capability_sweep_support.py:KINDS`, run 2026-10-21 by this thread; script
`reviews/x82/matrix.py`, output `reviews/x82/matrix.json`). `run` means the row reads `passed`, so
the operation runs. Other cells give the status and the owning roadmap row. The sweep builds its
fits with the estimators directly, so `simulated_confounding` reads `unavailable` (no
identification metadata) on every sweep fit. Section 2.3 gives its coverage on study-built fits.
The four `reconfigured_*` kinds refuse refits (`assessment.py:1302-1305`) and are not listed.

| fit kind | refute | truncation | E-value | omitted-variable bound and contour | benchmark | missingness tilt |
| --- | --- | --- | --- | --- | --- | --- |
| TMLE ATE, binary, multi-arm, weighted, stratified, clustered | run | run | run | run | run | n/a |
| TMLE missing outcome | run | run | unavailable (Gaussian with a response mechanism) | unavailable X9 | unavailable X9 | run |
| TMLE shift | run | run | n/a | unavailable X9 | unavailable X9 | n/a |
| TMLE CDE | run | run | unavailable X49 | unavailable X9 | unavailable X9 | n/a |
| TMLE MSM, regime, policy means | run | run | n/a | unavailable X9 | unavailable X9 | n/a |
| TMLE incremental | run | unavailable (g is in the estimand) | n/a | refused (`ipsi` axis) | refused | n/a |
| TMLE learned rule | unavailable X11 | run | unavailable F27 | unavailable X11 | unavailable X11 | unavailable F27 |
| TMLE natural course | run | run | n/a | unavailable X9 | unavailable X9 | unavailable X65 |
| TMLE missing treatment | run | run | run | unavailable X9 | unavailable X9 | n/a |
| C-TMLE (`oat`, ordered) | run | run | unavailable F19 (`oat`: no interval) | unavailable X51 | unavailable X51 | run with missing outcomes |
| DR-TMLE (all fitted kinds) | run | run | unavailable X65 (c) | unavailable X50 | unavailable X50 | run with missing outcomes |
| LTMLE (all four kinds) | unavailable X67 | run | unavailable F16 | unavailable F16 | unavailable F16 | unavailable F16 |
| IPSI | unavailable X67 | run | unavailable F16 | unavailable F16 | unavailable F16 | unavailable F16 |
| g-computation, parametric g-formula | unavailable X67 | unavailable (no mechanism) | unavailable F16 | unavailable F16 | unavailable F16 | unavailable F16 |
| sequential IPW | unavailable X67 | run | unavailable F16 | unavailable F16 | unavailable F16 | unavailable F16 |
| SDR | not in the sweep; the SDR branch of `assessment_capabilities` (`assessment.py:593-602`) declares as LTMLE | | | | | |
| SNMM | no assessment family (X74) | | | | | |

`refute` runs these tests where it runs: `placebo`, `random_common_cause`, `subset`,
`negative_control_outcome`, `dummy_outcome`, `simulated_outcome`, `bootstrap_measurement_error`.
The generated-outcome tests cover a Gaussian outcome and an additive `ate`, `att` or `atc` only.

### 2.3 Simulated confounding on study-built fits

From `validation-methods.md`, "Simulated common-cause stress surface": ordinary TMLE covers
conditional binary arm means, ATE, ratios, PAR, PAF, ATT, ATC, regimes, incremental means and
contrasts, MSM coefficients and modified-policy means. Binary C-TMLE and DR-TMLE cover arm means,
ATE and ratios. X47 holds seven refused point compositions (multi-arm, clustered, categorical
benchmark, estimated weights, missing outcome or treatment, intermediate, `q_bounds`). X48 and F13
hold every longitudinal fit. X66 holds the further compositions (5.8).

### 2.4 Which shipped outputs assert an interpretation, and on what evidence

| output | rule (`refute.py` line on 4b11f391) | what backs the reading today | rung today |
| --- | --- | --- | --- |
| `placebo` `passed` | mean of 5 permuted refits within `max(3 SE / sqrt(R), 1.5 SE)` of the null (`refute.py:2166-2172`) | the null value is exact (L1). The tolerance is a heuristic with no stated size and no study | L1, but publishes a verdict |
| `random_common_cause` `passed` | mean shift of 5 refits within 3 SE (`:2204`) | the target is unchanged (L1). No size, no power. The refits use a fresh seed, so the shift includes fold noise | L1, publishes a verdict |
| `subset` `passed` | SD of 5 subsample estimates at most `3 * SE * sqrt(1/f)` (`:2224-2232`) | **defective reference**: the scatter has SD of about `SE * sqrt(1/f - 1)` (5.3). At `f = 0.7` the rule expects 1.20 SE where the right value is 0.65 SE. The review's check shows a rejection rate of 0.0000 against a halved SE over 2,000 data sets | L0, publishes a verdict |
| `negative_control_outcome` `passed` | the control estimate within 3 control SE of the null (`:2268`) | the null holds under negative-control assumptions the code does not record | L1, publishes a verdict |
| `dummy_outcome`, `simulated_outcome` `passed` | `EmpiricalInclusionRule`: the declared effect inside the central 95% of 100 refits | exact target (L1). The rule fails only when at most two draws fall on one side (probability about `8e-27` under the null), so it has almost no power against bias | L1, publishes a verdict |
| `bootstrap_measurement_error` `passed` | the same rule against the original estimate | the target changes under measurement error, so "includes the original" is a description | L0, publishes a verdict |
| combined report row `refute` | `FAILED` if any test failed, else `PASSED` (`assessment.py:3394-3401`) | inherits the above | - |
| E-value point and limit | Ding and VanderWeele (2016) bounding factor | theorem for the point; the limit inherits the interval's coverage evidence | L2 for the exact branch on a family with registered coverage, L1 elsewhere |
| omitted-variable bound and robustness value | Chernozhukov et al. Theorem 2 and Equation (14); limit SE study `omitted-variable-bound` | theorem plus a registered coverage study (TMLE, linear law) | L2 for that scope |
| simulated confounding | no verdict; `movement_scale` descriptive | - | L0 by design, correctly labelled |
| missingness tilt, tipping gamma | identification under the logit tilt | theorem; the tipping limit inherits the interval | L1 / L2 as the E-value |

Five refute rules publish a verdict without L2 evidence, and `subset` compares against the wrong
reference. The sensitivity analyses label their readings correctly, so the gate changes their
wording only where a limit is read on a configuration without coverage evidence.

## 3. The comparator set

### 3.1 DoWhy at 2116d5c, mapped

| DoWhy refuter or analyzer | file | cleverly instrument | this row |
| --- | --- | --- | --- |
| placebo treatment, `placebo_type="permute"` | `placebo_treatment_refuter.py` | `refute(tests=("placebo",))` | rule replaced (5.1); longitudinal and SNMM adapters (Part C, D) |
| placebo treatment, random draw (default `"Random Data"`) | same, `:100-145`: Bernoulli(0.5), uniform categories, or N(0, 1) for floats | none | added as `placebo_mode="draw"`: i.i.d. draws from the empirical marginal of the treatment. Deliberate departure: DoWhy's laws change the arm shares and give a continuous dose unbounded support, which breaks positivity and MTP support. The null is the same as for the permutation (5.1) |
| random common cause | `random_common_cause.py` | `random_common_cause` | descriptive, paired-seed shift (5.2); per-node noise covariates for longitudinal fits |
| data subset (`subset_fraction=0.8`) | `data_subset_refuter.py` | `subset` (default 0.7) | reference fixed, rule replaced, folds kept (5.3) |
| bootstrap, with optional `noise` | `bootstrap_refuter.py` | `bootstrap_measurement_error` (noise), none without noise | split into `bootstrap_stability` (no noise) and the measurement-error sensitivity, both descriptive (5.4). R6 reads two possible defects at `:113` and `:129`. Comparator parity is for the resampling law only |
| dummy outcome | `dummy_outcome_refuter.py` | `dummy_outcome`, `simulated_outcome` | readings replaced (5.5); plasmode added (5.6) |
| add unobserved common cause, `"direct-simulation"` | `add_unobserved_common_cause.py` | `simulated_confounding` | X47, X48, X66 (Part F) |
| same, `"linear-partial-R2"` | `linear_sensitivity_analyzer.py` | none | not applicable: it bounds an OLS coefficient, and cleverly ships no OLS estimator. The nonparametric bound generalizes it |
| same, `"non-parametric-partial-R2"`, `reisz.py` | `non_parametric_sensitivity_analyzer.py` | omitted-variable bound, robustness value, benchmark, contour | X9, X50 (e), X51 (f) coverage (Part G) |
| partially linear sensitivity analyzer | `partial_linear_sensitivity_analyzer.py` | none | not applicable: cleverly ships no partially linear estimator. The nonparametric bound covers the same targets |
| same, `"e-value"` | `evalue_sensitivity_analyzer.py` | `evalue` | X49, X65, survival point (Part G) |
| graph refuter | `graph_refuter.py` | none | excluded by Eric's Q3 decision: it tests a user DAG, not an estimate, and cleverly holds no graph object |
| OverRule overlap rules | `assess_overlap_overrule.py`, `overrule/` | the support report describes overlap | after beta (Q3) |
| overlap assessment | `assess_overlap.py` | the support report | after beta, with OverRule (Q3) |
| `test_significance` | `causal_refuter.py:182`; null "the estimate is a part of the distribution" (`:203-204`); fewer than 100 draws use a one-sided normal p-value that is not doubled (`:155-179`) | none | not adopted. For subset, bootstrap and random common cause the original estimate sits at the centre of the draws by construction (R6: `random_common_cause.py:137`, `data_subset_refuter.py:152`, `bootstrap_refuter.py:240`). So the test has no size or power against the failures those refuters target. Below 100 draws it also rejects at twice its nominal rate |

### 3.2 Instruments beyond DoWhy (Eric: "this list may be incomplete")

| instrument | calculation | proposed | why |
| --- | --- | --- | --- |
| marginal sensitivity model (Γ) bounds, point treatment | doubly sharp and doubly valid ATE bounds (Dorn, Guo and Kallus 2025, Theorem 1, preprint read only; R4) | yes, Part H | the standard Γ-scale analysis, complementary to the R²-scale bound |
| pre-treatment negative-control outcome ("placebo in time") | the effect on an outcome measured before the first treatment is zero by time order | yes, point and longitudinal (Part C, 5.7) | time order gives the "no causal path" assumption |
| future treatment as a negative-control exposure | `A_{t+1}` has no causal effect on `Y_t` by time order. Its association with `Y_t` given the past is nonzero under feedback (when `A_{t+1}` reads `Y_t` or `L_{t+1}`). Under a declared no-feedback design (the treatment at `t+1` reads only `(W, Ā_t)`), the association given `(W, Ā_t)` is zero without unmeasured confounding, as for a negative-control outcome | yes, under the declared no-feedback design (Part C, 5.7) | the calculation is known under the declaration; the report prints the declaration |
| plasmode generated process | the g-formula of a generated law, by exact enumeration or a Monte Carlo truth | yes, point and longitudinal (Part E) | exact SE ratio and coverage readings (B2), and known truths for every policy |
| Rosenbaum bounds | randomization inference in matched designs | no (Eric, Q3) | no estimator produces matched sets |
| R `EValue` package | E-value conversions | comparator for `evalue` | exact parity of the conversions |
| `sensemakr`, DoubleML `sensitivity_analysis` | OVB | not adopted | `tests/canonical/omitted_variable_bound/README.md` already rejects both |

## 4. Part A: the interpretation gate

### 4.1 Design

1. **A registry of verdict evidence.** New module `src/cleverly/validation/_interpretation.py`
   holds `VERDICT_EVIDENCE`, a tuple of frozen `VerdictEvidence` rows: `instrument`, `rule`,
   `rung`, `theory` (a locator string), `study` (a registered study id and cell ids, required for
   L2 and L3 unless the reference is exact), `scope` (a frozen `CalibrationScope`), and
   `sentence` (the text the report may print). Data, not branches, as `ASSESSMENT_CAPABILITIES`
   is.
2. **The calibration scope (B3).** `CalibrationScope` holds one field per axis that moves the
   size or power of a rule. A fit matches a row only when every axis matches.

   | axis | value on the fit | match rule |
   | --- | --- | --- |
   | method | `fitted_method` and the strategy (for example `CTMLE` greedy versus per-arm `oat`) | in the covered set |
   | parameter axis and estimand kind | for example `arm` ATE, `arm` log RR, `regime`, `msm` | in the covered set |
   | outcome family | Gaussian, binary, survival, competing, repeated | in the covered set; for the negative control, the control outcome's family |
   | treatment kind | binary, categorical, continuous; point or `T` nodes | in the covered set; the node count `T` must be a covered value |
   | learner fingerprints | the class name and the declared hyperparameters of each nuisance learner, as the result records them | every nuisance fingerprint in the covered set |
   | cross-fitting | enabled or not, and the fold count | in the covered set |
   | inference status | `influence_curve` and the others in `inference.md` | in the covered set |
   | known mechanism | which nuisances are declared known | in the covered set |
   | sample size | `n` and the effective sample size of the treatment weights | at least the smallest covered value. A row for an in-sample configuration also has an upper bound, the largest covered value, because overfit bias need not shrink with `n` |

   A fit outside the scope gets the descriptive form, and the report prints the covered
   configuration in one line, so the reader sees why.
3. **Tri-state verdicts.** `RefutationTest.passed` becomes `bool | None`. `None` means
   descriptive. The test gets `rung` and `scope_sentence` fields. `RefutationResult.passed`
   becomes `bool | None`: `None` when any requested test is descriptive and none failed.
   `__bool__` raises `TypeError` on `None` (no compatibility shim; CLAUDE.md).
4. **Lookup at report time.** Each rule computes its statistic, then asks the registry. The
   matching row's sentence is the only interpretation text the test prints. Interpreting `detail`
   strings ("A large gap can indicate fold leakage") move into the rows.
5. **The combined report.** `_refute_item` maps any failed test to `FAILED`; else any descriptive
   test to `COMPLETED`; else `PASSED`.
6. **Study artifacts record configurations.** Each calibration study writes `cells.csv` with one
   row per cell: every scope axis value as the fit recorded it (read off the fitted result, not
   off the declaration), the trial count, and the rule readings.
7. **Fast-suite enforcement.** `tests/unit/test_verdict_evidence.py` checks:
   - every L2 and L3 row that is not exact names a registered study, and that study's committed
     `cells.csv` passes the named cells (the fast tier already recomputes study verdicts from
     artifacts);
   - **scope containment**: for every row, every combination of its categorical axis values
     equals the recorded configuration of at least one named passing cell, and its `n` and
     effective-sample-size bounds lie inside the named cells' range. A row wider than its cells
     fails. Mutation control: the test builds a copy of a real row with one extra learner
     fingerprint, and one with a smaller `n` bound, and asserts that the check rejects both;
   - **empty-registry enforcement**: with `VERDICT_EVIDENCE` patched to empty, `refute` runs on
     every sweep kind and every `passed` is `None`. A rule that sets a bool outside the registry
     fails here;
   - every row's scope matches at least one sweep kind or study cell, so no row is dead.
8. **Docs audit.** Every reader-facing sentence that interprets a refute or sensitivity output
   is checked against the registry. A sentence without a matching rung is rewritten to the
   numbers-only form. The grep list: `docs/**/*.md`, `docs/examples/*.ipynb`, docstrings in
   `validation/` and `sensitivity/`, for `passed`, `refute`, `robust`, `explain away`, `fails`.

### 4.2 Rules replaced in Part A (statistics only; study-backed verdicts wait for Parts B and C)

| test | statistic | reference under the null | source of the reference |
| --- | --- | --- | --- |
| `placebo` | `t = mean_r d_r / (sd_r d_r / sqrt R)`, `d_r = psi*_r - null`, log scale for ratios. Descriptive beside it: the scale ratio `mean_r se*_r / sd_r psi*_r` | `t_{R-1}` given the data | i.i.d. draws given the data (by construction) and the one-sample t: a standard step. Conditional normality and negligible conditional bias are measured in Parts B and C, not proved (5.1.3) |
| `subset` | `rho = sd_r(psi_r) / (SE * sqrt((n/m - 1) n/(n-1)))`, `m` the drawn size, log scale for ratios; both tails at `alpha/2` | `(R-1) rho^2` approximately `chi^2_{R-1}` given the data | finite-population sampling of an asymptotically linear statistic; independent subsets give uncorrelated deviations given the data (5.3) |
| `negative_control_outcome` | `z = (psi_nc - null) / se_nc`, and the fit's own interval | `N(0, 1)` under the declared negative-control assumptions | the fit's interval; its size equals one minus its coverage on the control law |
| `dummy_outcome`, `simulated_outcome` (held design) | bias `mean_r psi_r - T` with Monte Carlo SE. SE ratio and coverage only where the covariate part of the target's influence curve is identically 0 on the generated law (5.5) | exact: draws are i.i.d. given `(W, A)` | the generated law |
| plasmode (new) | bias, SE ratio `mean se_r / sd psi_r` with its delta-method interval, coverage with the exact Clopper-Pearson interval | exact: draws are i.i.d. | the generated law, `W` resampled (5.6) |
| `random_common_cause` | paired shift `mean_r (psi_r^noise - psi_r^base) / SE`, its spread, and the seed-only spread `sd_r psi_r^base / SE` | none claimed | descriptive (5.2). The noise-column generated-outcome report is the calibrated option |
| `bootstrap_stability`, `bootstrap_measurement_error` | movement against a same-seed full-data refit, and the spread | none claimed | descriptive (5.4) |

The generated-outcome and plasmode readings reach L2 in Part A without a family study, because
their reference is exact on the generated law. Their scope sentence says so: "on the generated law
named here; your own outcome law is not this one".

### 4.3 Part A tests

| test | witness | mutation control |
| --- | --- | --- |
| subset reference | on a fixed sample with the HT statistic at a known `g`, the SD over all `C(n, m)` subsets equals `SE * sqrt((n/m - 1) n/(n-1))` to float tolerance (`rtol=1e-12`). The review's check: 0.496799 against 0.496799 | the old `sqrt(1/f)` reference fails it; a reference with `f` in place of `m/n` fails it at an `n` where `m != f n` |
| subset fold slice | on a cross-fitted fit, the subset refit's fold label of each drawn unit equals its original label | a refit that redraws folds fails it |
| placebo `t` | on a two-arm fixed sample with difference in means, the exact permutation mean of `psi*` is 0 (enumeration at `n = 12`) | a stale-row mutation (a declared share of rows keeps its treatment) shifts the permutation mean by a computed nonzero amount, and `t` reads it |
| placebo draw law | `placebo_mode="draw"` on a continuous dose keeps every drawn value inside the observed support | a N(0, 1) draw fails it |
| held-design generated outcome | a stub estimator returns `T + b + e_r` with `e_r` of known SD. The report recovers `b` and the SD exactly. On a level target the report withholds SE ratio and coverage. A worked value prints why: with a perfect unconditional SE the held-design ratio would be `sqrt(1 + Var_n(Qbar'_a(W)) / E_n[H^2 sigma^2])` (1.182 predicted, 1.190 measured in the B2 check of 8.4) | a report that prints SE ratio and coverage on a held design for a level target fails the test |
| covariate-part check | the generated law `f(W) + tau A + eps` with a difference contrast has a zero covariate part (named floor `1e-12`); `f(W) + tau(W) A + eps` does not | a check that reads `tau` only, not `tau(W)`, fails the second law |
| plasmode | a stub with perfect SE on a resampled-`W` law reads SE ratio within its Monte Carlo interval of 1. The exact truth equals a brute-force enumeration over the `n` support points | a plasmode that holds `W` fixed fails the SE-ratio witness |
| paired shift | a learner that ignores the appended column exactly gives a paired shift of exactly 0 on an unseeded cross-fitted fit | the rev 1 unpaired shift (fresh seed against the original) is nonzero on the same fit |
| tri-state and registry | 4.1 item 7 | 4.1 item 7 |

## 5. Theory of each instrument

Each subsection states the target on the perturbed law, the statistic, its reference
distribution, what a rejection can indicate, and what it cannot.

### 5.1 Placebo treatment

#### 5.1.1 Point treatment

**Perturbed law.** Replace the treatment column by a uniform permutation (`permute`, default) or
by i.i.d. draws from its empirical marginal (`draw`). Whole clusters are permuted when treatment is
cluster-constant. With missing treatment, the permutation runs among the rows that record a
treatment. Then `A'` is independent of `(W, Delta, Y)` given the data.

**Target.** Every conditional expectation that the identifying functional takes given `A'` drops
`A'`. So every identified counterfactual mean equals one functional of the observed law, and every
contrast of two treatment values, regimes or policies is exactly null: zero for differences and
attributable fractions, one for ratios. This covers MAR outcomes, missing treatment, CDE, dynamic,
stochastic, MTP and incremental policies, and SNMM blips. A level has no constant null, so the
placebo reads contrasts only.

**Learned rules (M4).** Under the placebo law, `E[Y | A', W] = E[Y | W]`. So the value of any rule
`d`, learned or fixed, is `E[E[Y | W]] = E[Y]`. Each learned-rule contrast (the fold-average value
of the learned rules against a reference value) is therefore exactly null, whatever rule each
training fold learns. The placebo needs no frozen-rule replay. The target is the fold-average value
of rules that are fixed given their training folds, so the C3 non-regularity of the optimal value
does not enter. Subset, random common cause and generated outcomes keep the frozen-rule replay
(Part F).

**R1 and the reading.** In observational data the permutation null is `A ⟂ (W, Y)`, not ATE = 0
(R1 derivation). The report says: "This checks that the estimator returns the null when treatment
is independent of covariates and outcome. It does not test the effect, and it says nothing about
confounding in your data."

#### 5.1.2 Longitudinal treatment (B1)

A whole-trajectory permutation gives an at-risk unit the `nan` treatment of a donor who left
earlier (`longitudinal/data.py:393`, `:2124-2126`). Stratifying by follow-up pattern makes `A'`
depend on the event process and loses the null. Rev 2 uses a drawn trajectory.

**Construction.**

1. Fit a covariate-free first-order Markov kernel `K` to the observed treatments among units at
   risk: `P(A_1 = a)` at node 1, and `P(A_t = a | A_{t-1} = a')` at each later node, from the
   at-risk rows that record both. Binary and categorical treatments use empirical frequencies.
   A continuous dose uses i.i.d. draws from the at-risk empirical marginal at node 1, and for
   later nodes the observed node-`t` dose of a uniformly drawn at-risk unit whose node-`(t-1)`
   dose is nearest in rank (a rank-matched donor). Cluster-constant treatments draw per cluster.
2. For each unit draw a full trajectory `Ā'* = (A'_1, ..., A'_T)` from `K`, independently of the
   panel and of the other units.
3. Mask: set `A'_t = nan` wherever the observed `A_t` is `nan` (the unit has left, or the node is
   unrecorded). Every other column is unchanged.

**Proof of the exact null.** Write `O⁻` for every non-treatment variable of the panel: `W`, each
`L_t`, each `C_t`, each event or outcome. The at-risk pattern is a function of `O⁻`. Given the
data, `Ā'*` is independent of `O⁻`, so the placebo law factorizes as `P(O⁻) × K(Ā'*)`.

1. Claim: under this law each sequential regression `Q_t` depends on the history only through its
   non-treatment part `h⁻_t`. At `t = T + 1`, `Q = Y` is a function of `O⁻`.
2. Suppose `Q_{t+1}` is a function of `O⁻`. Then
   `E[Q_{t+1} | h⁻_t, ā'_t, at risk, uncensored] = E[Q_{t+1} | h⁻_t, at risk, uncensored]`,
   because `Ā'*` is independent of `O⁻` and the conditioning events are functions of `O⁻`.
3. So `Q_t` is free of `ā'_t`. Any policy integrates `Q_t` over a law for `a_t` given `h_t`
   (static, dynamic, stochastic, MTP, or the incremental tilt of `K`). That integral returns
   `Q_t` unchanged.
4. By induction, every policy has the value `E[Q_1(W)]`, and every policy contrast is exactly 0
   (1 for ratios). Each cause-specific hazard in a competing-risk panel and each outcome in a
   repeated panel is a function of `O⁻`, so the same steps apply. SNMM blips are 0. ∎

The masking does not break the factorization, because the mask is a function of `O⁻`. The
identification needs `K(ā) > 0` for each regimen's sequence. The first-order kernel keeps the
observed persistence, so `always` has `P(A'_1 = 1) ∏_t P(1 | 1)`, close to its observed share.

**Rejected alternative.** Per-node permutation among units at risk is also exact, but it makes
`A'_t` independent of `A'_{t-1}`. The positivity of `always` and `never` then falls to
`∏_t p_t`, which inflates the placebo SE and moves size. The Markov kernel avoids that.

**Exact check (8.4, script `b1.py`).** A two-node survival panel with censoring, an absorbing
event, and a time-varying `L_2` that reads `A_1`. The placebo law, enumerated exactly, gives
`risk(always) = risk(never) = risk(1, 0) = 0.497468068021`, contrast exactly 0. The mutation that
draws `A'_1` with a probability that depends on the follow-up pattern gives a contrast of +0.384.

**Part C witnesses.** The exact enumeration above as a fast test on the package's construction;
a panel with early censoring and events, where every masked cell is `nan` exactly when the
observed treatment is; and two mutation controls: the whole-trajectory permutation (fails the
`nan` validity check) and the pattern-stratified draw (fails the exact null).

#### 5.1.3 Statistic and reference (M2, R1)

**Rule.** `t = mean_r d_r / (sd_r d_r / sqrt R)` against `t_{R-1}`, two-sided at `alpha = 0.05`,
`R = 20`.

**What is exact.** Given the data and the fit's seed, the permutations are i.i.d., so the `d_r` are
i.i.d. The t reference then holds exactly for normal draws, and the t-test is robust to moderate
non-normality at `R = 20`. The null of the test is `E[psi* | data] = null`: the estimator's
conditional mean on the permuted law equals the exact target. That is the property the placebo is
meant to check.

**What is not proved.** R1 found no theorem for AIPW, TMLE or DML refit on each permutation.
Chung and Romano (2013, *Ann Stat* 41(2), Theorem 2.2; published, read) covers studentized
two-sample permutation tests of asymptotically linear functionals estimated separately per sample.
A pooled refit with nuisances is outside it. Two conditions therefore rest on measurement: that the
permutation law of `psi*` is close to normal, and that a correct estimator's conditional bias is
small against its permutation SD. Parts B and C measure the resulting size on each covered
configuration. The registry's `theory` field says this in one line.

**Why not the studentized `zbar` (rev 1).** It needs the fit's SE to be valid on the permuted law,
which is the unproved studentization step, and it fails on fits whose SE has no validity theory
(C-TMLE selector paths, baselines with data-adaptive learners). The t rule needs no SE. The scale
ratio `mean se*_r / sd psi*_r` prints beside it as a descriptive check.

**Check (8.4, script `m2.py`).** AIPW with logistic `g` and linear `Q`, refit on each of 20
permutations, 2,000 data sets per row, confounded laws:

| `n` | outcome law | SE-free t size | `zbar` size | median scale ratio |
| --- | --- | --- | --- | --- |
| 300 | linear | 0.0510 | 0.0510 | 1.010 |
| 1,000 | linear | 0.0475 | 0.0425 | 1.017 |
| 1,000 | misspecified `Q` | 0.0450 | 0.0460 | 1.014 |

Each size has a Monte Carlo SE of about 0.005. This is plan evidence, not registry evidence.

**A rejection can indicate** an implementation fault that keeps information from the original
treatment (a cached column, a leaked fold, a misdefined estimand), or an estimator that is biased
on the permuted law at this `n`. **It cannot indicate** anything about confounding in the original
data.

#### 5.1.4 MSM coefficients (M4)

Under the placebo law the counterfactual mean is `m(a, V) = E[Y | V] =: q(V)` for every `a`. The
MSM coefficient is `beta_null = argmin_beta sum_a E[h(a, V) (q(V) - phi(a, V) beta)^2]`.

- **Exact zero.** With a product weight `h(a, V) = h1(a) h2(V)` and a tensor design
  `phi = psi1(a) ⊗ psi2(V)` whose `psi1` contains an intercept, `a` and `V` are independent under
  the weighting measure. The projection of `q(V) · 1` is `1 ⊗ (P_V q)`. Every coefficient on a
  term with a non-intercept `psi1` factor is therefore exactly 0. The t rule applies, and the cell
  can reach V. This holds for point and longitudinal MSMs.
- **Other designs and weights** (for example a stabilized weight `g(a | V)`, or a design such as
  `(1, a, aV)`). `beta_null` is a projection of the estimable regression `E[Y | V]`. The report
  computes `hat beta_null` and prints it beside the permutation mean (L1, descriptive). It claims
  no verdict. The estimate is a fixed offset shared by all `R` draws, so the t rule does not apply.
  A z rule would need the joint law of the permutation centre and `hat beta_null`, which share the
  data. That joint law is not derived.
- **Witness.** Exact enumeration on a finite law: a tensor design with a product weight gives
  treatment coefficients of exactly 0. The design `(1, a, aV)` gives a nonzero `beta_null` that
  equals the computed projection. Mutation control: a report that uses 0 as the null for the
  non-tensor design fails the witness.

### 5.2 Random common cause (noise covariate)

**Perturbed law.** Append an independent standard-normal column to the baseline covariates
(point and longitudinal), and optionally one to each node's time-varying block (longitudinal).

**Target.** Unchanged exactly.

**Statistic (M6).** For each `r`, two refits share the seed `s_r` and therefore the folds: one
with the noise column and one without. The paired shift is
`mean_r (psi_r^noise - psi_r^base) / SE`, with its spread. The seed-only spread
`sd_r psi_r^base / SE` prints beside it, so the reader can see how much of the movement is fold
noise. The cost doubles to `2R` fits.

**Why descriptive.** The efficient influence function with the noise column equals the one
without it, so the shift has a degenerate limit. Its finite-sample law is set by the learner's
instability. No rule has a stated size for every learner and law.

**Calibrated option (review).** The generated-outcome and plasmode reports (5.5, 5.6) run on the
data with the noise column appended. Their references are exact, so they measure whether the
irrelevant column degrades bias, SE ratio and coverage on a generated law. This reaches L2.

### 5.3 Data subset

**Perturbed law.** Draw `m = max(20, int(f n))` units without replacement (`refute.py:2224`),
whole clusters on a clustered fit and whole trajectories on a longitudinal fit, and refit. A
cross-fitted refit keeps each drawn unit's original fold label (m12). Fold sizes then vary
slightly, and no split is redrawn.

**Target.** Unchanged.

**Reference.** For an asymptotically linear estimator with influence curve `D`,
`psi_S - psi_n ≈ (1/m) Σ_{i∈S} D_i - (1/n) Σ_i D_i`. Given the data, the variance over random
subsets is `σ²_D (1/m - 1/n) n/(n-1)`. So the reference SD is `SE * sqrt((n/m - 1) n/(n-1))`
(m2). Independent subsets give uncorrelated deviations given the data. So `(R-1) rho²` is
approximately `chi²_{R-1}`. Both tails are read at `alpha/2`: a large `rho` reads "the estimator
varies more than its SE says", and a small `rho` reads "the SE is too large". The review's check
(`checks.py`, DiM, `n = 2,000`, `R = 20`, 2,000 data sets) gives mean 18.958 (19), variance 37.45
(38) and two-sided rejection 0.0485.

**Finite-sample departure.** The refit's nuisances train on fewer units, so a remainder of order
`o_p(n^{-1/2})` remains. The study measures it on each covered configuration.

**Applies where** the fit's SE has validity theory and no linear-remainder exposure (5.13).
Elsewhere `rho` prints as descriptive.

**A rejection can indicate** a mis-sized standard error for this fit, or influential units.
**It cannot indicate** bias.

### 5.4 Bootstrap (with and without measurement noise)

**Without noise (`bootstrap_stability`).** R2 found no published result for a refit bootstrap of
cross-fitted TMLE or DML, or for copies of one unit that fall in different folds. The construction
therefore keeps every copy of a unit in the fold of the original unit, so no copy trains the
nuisance that predicts another copy. That removes the known defect. It does not supply a theorem,
so the draws stay descriptive (L0): the spread, and the shift against a same-seed full-data refit
(M6). `subset` is the calibrated stability check.

**With noise (`bootstrap_measurement_error`).** The noise changes the target (attenuation toward
the confounded contrast), so "the draws include the original estimate" is a sensitivity
description. It stays L0, and its scope sentence names the declared noise. The same fold rule
applies.

### 5.5 Generated outcomes on the held design (B2, M5)

#### 5.5.1 Point treatment, and longitudinal end-of-study outcomes

**Perturbed law.** Keep `(W, A)` (point) or `(W, L, A, C)` (longitudinal); replace `Y` by a draw
from a declared process with a known target `T`: independent noise, or `f(W) + τ(W)·A + ε`, or the
binomial and other-family versions of Part E.

**What is exact.** Given the held columns, the `R` draws are i.i.d. The truth is the
sample-conditional functional, for example `T = mean_i f(W_i) + τ` for a level under `a = 1` with
constant `τ`. So the bias `mean_r psi_r - T` and its Monte Carlo SE are exact for every target. The
bias is an L2 reading by construction.

**What is not exact.** The fit's SE estimates the unconditional variance, which includes the
variance of the covariate part `D_W` of the influence curve, for example `Qbar'(a, W) - psi` for a
level. Given the held `W`, that part is fixed. A correct estimator then reads an SE ratio above 1
and over-coverage. The B2 check (8.4, script `b2.py`) reproduces it: a known-`g` AIPW of
`E[Y^1]`, `n = 1,000`, 4,000 draws gives SE ratio 1.190 and coverage 0.978.

**Choice (best theory).** The held design reads SE ratio and coverage only where `D_W` is
identically 0 on the generated law. The code checks this from the generated law (4.3): the target
is a difference contrast (ATE, ATT, ATC, a static-regimen difference) and the generated effect is
constant in `W`. Then the conditional and unconditional first-order variances coincide. Everywhere
else the held design reads bias only, and SE ratio and coverage come from the plasmode (5.6),
whose reference is exact.

The rejected alternative compares the draw SD with a conditional SE built from the fit's
estimated influence-curve coefficient on `Y` and the generated `σ²`. That reference is first order
and rests on an estimated coefficient, so it is not exact. The plasmode is exact. The held-design
bias reading stays, because it keeps the user's design exactly.

**Longitudinal policies.** A noise outcome gives every policy contrast the exact null 0, with
censoring, because the outcome is independent of everything. A process
`f(W) + Σ_t τ_t A_t + ε` gives a static regimen `ā` the exact level `mean_i f(W_i) + τ·ā`, because
`Y'` reads no `L`. A dynamic, MTP, stochastic or incremental policy reads `L` or the natural
treatment, whose law under the policy is unknown when `L` is held. Those use the plasmode.

#### 5.5.2 Survival, competing risks and repeated outcomes (M5)

The held history ends at each unit's original exit (`data.py:386-393`). The held-history form
therefore changes the observation process, not only the outcome:

1. Recode the original exit as censoring. A unit whose original record ends by an event at node
   `t_e` is censored at `t_e` (`C_{t_e} = 1`), and its later nodes stay `nan`. Original censoring
   is kept.
2. Generate the event at each node while the unit is under observation, from a declared hazard
   `λ_t(W, ā_{1:t})` (survival), cause-specific hazards `λ_{j,t}(W, ā_{1:t})` (competing risks),
   or an outcome `f_t(W) + τ_t · ā_{1:t} + ε_t` (repeated). The generated process reads only `W`
   and the treatments, and uses fresh noise.

**Why the censoring is at random.** The original exit depends on `(W, L̄, Ā)` and on the original
noise. The generated event depends on `(W, Ā)` and on fresh noise. So the generated event is
independent of the recoded censoring given the observed past, which is the condition the estimator
assumes.

**Exact truth for a static regimen `ā`.** Survival: `S_ā(t) = mean_i ∏_{s ≤ t} (1 - λ_s(W_i, ā_{1:s}))`.
Competing risks: `F_{j,ā}(t) = mean_i Σ_{s ≤ t} S_ā(s-1 | W_i) λ_{j,s}(W_i, ā_{1:s})`. Repeated:
`mean_i f_t(W_i) + τ_t · ā_{1:t}`. These levels and their contrasts have a covariate part, so the
held design reads bias only (5.5.1). Dynamic, MTP, stochastic and incremental policies use the
plasmode.

**Cost of the recoding.** More censoring lowers the uncensored positivity. The report prints the
uncensored share at each node beside the result.

**Witness.** Exact enumeration on a finite law in which the original event reads `L`: the
g-formula of the recoded panel equals the closed-form truth. Mutation control: a generated hazard
that reads `L_t` breaks the closed form, and the witness fails.

**A failure can indicate** bias of this estimator on a law with your design. **It cannot indicate**
that your own estimate is biased.

### 5.6 Plasmode generated process (B2, R5)

R5 found no precedent that generates a time-varying treatment and confounder history. The
plasmode is therefore new. Its correctness rests only on the exact or Monte Carlo g-formula of the
generated law. The point form follows the design of Franklin, Schneeweiss, Polinski and Rassen
(2014, *CSDA* 72; AM read): bootstrap-resampled covariates with generated outcomes.

**Point law.**

1. Draw `W*_1, ..., W*_n` i.i.d. from the empirical law of the observed `W` (whole clusters on a
   clustered fit).
2. Draw `A*` from a declared frozen treatment model fitted once to the data (a GLM by default,
   with the fit's positivity bounds), or from a declared known mechanism. Draw the observation
   indicators from frozen models where the fit has a MAR outcome or a missing treatment.
3. Draw `Y*` from the declared outcome process with its injected effect.

The units are i.i.d. draws from a discrete law. Two units can share a `W` value, but their `A` and
`Y` are fresh, so they are independent units. Cross-fitting therefore has no duplicated-unit
problem (contrast R2).

**Exact truth.** The covariate law is the empirical law, so every target is a finite sum over the
`n` support points. For example the level under `a` is `(1/n) Σ_i Qbar'(a, W_i)`. Targets that read
the mechanism (incremental, MTP natural value) use the frozen model. No Monte Carlo error enters.

**Longitudinal law.** `W` as above. Each node's `L_t`, `A_t`, `C_t` and event from declared kernels
fitted once to the data (a GLM per node, coefficients frozen), with a declared effect in the
outcome kernel. The truth is the sequential g-formula of the generated law for each declared
policy: by exact enumeration when every time-varying node is discrete, else by a Monte Carlo truth
with `N_truth` histories per support point.

**Monte Carlo truth error (m10).** The bias test uses the denominator
`sqrt(sd_psi^2 / R + Var_MC(T))`, where `Var_MC(T)` is the truth's own Monte Carlo variance. The
report prints both terms.

**Reference.** Exact: draws are i.i.d., so bias, SE ratio (delta-method interval) and coverage
(Clopper-Pearson) have exact Monte Carlo references. The fit's SE targets the unconditional
variance on this law, so SE ratio and coverage are read correctly. The B2 check gives SE ratio
0.972 and coverage 0.9457 on the law where the held design read 1.190 and 0.978.

**Scope.** Operating characteristics on a law fitted to resemble yours. The plasmode does not
estimate your law's truth.

### 5.7 Negative-control outcome and exposure

**Perturbed law.** None: the fit is repeated with a declared negative-control outcome in place of
`Y`, or (exposure form) with `A_{t+1}` in place of the treatment and `Y_t` as the outcome.

**Pre-treatment form.** The control is measured before the first treatment node. The code refuses
two cases (m6):

- the control is in the primary fit's adjustment set: the control fit would lose a measured
  confounder and give a false alarm by construction;
- the control is nearly a function of the adjustment set: the cross-fitted residual variance of the
  control on the adjustment set is below a declared floor (default 1% of its variance). The
  estimate is then 0 because the component vanishes, not because confounding is absent.

Nonzero witness: a control with residual variance above the floor and a shared unmeasured
confounder of declared strength gives a nonzero estimate that the rule detects.

**Future-treatment exposure (m7).** Under the declared no-feedback design, `A_{t+1}` reads only
`(W, Ā_t)`. The fit is a point-treatment fit of `Y_t` on `A_{t+1}`, adjusted for `(W, Ā_t)`, on
units observed at `t`. Without unmeasured confounding the target is 0. The report prints the
declaration. Under feedback the target is not 0, and the code cannot check the declaration, so the
reading is L3 only.

**Target.** Zero under the declared assumptions: no causal path from treatment to the control (by
time order for both pre-treatment forms), and the same confounding structure as the primary
outcome.

**Rule.** The fit's own interval excludes the null. Its size equals one minus the interval's
coverage on the control law. The L2 evidence is therefore a study cell on a declared valid control
law (B3), with the control's outcome family as a scope axis. Coverage on the primary law does not
count. L3 adds the declared assumptions: a failure then reads "residual confounding of the primary
outcome, or an invalid control", and never one of the two alone.

### 5.8 Simulated common cause

Unchanged in reading: descriptive movement under a declared latent law, with no verdict. Part F
adds X47's seven point laws, X48's longitudinal time-fixed latent, and X66 (M4):

| X66 part | request | in X82 |
| --- | --- | --- |
| (a) | MSM with another link | yes |
| (b) | another regime class with a known rule | yes |
| (c) | a fixed regime or MSM beside another axis | when X57 lands; the joint fit does not exist before then |
| (d) | risk-ratio tilt | yes, with the declared reading |
| (e) | binary replay under another method | yes, with a zero-strength reproduction witness per estimator |
| (f) | continuous replay under another method | `TMLE` variants yes. `DRTMLE` and `CTMLE` continuous fits need F5, a future-theory row, so no such fit exists |
| (g) | fixed-policy replay under another method | yes for shipped methods; X50 and X51 hold the DR-TMLE and C-TMLE policies |
| (h) | PAR or PAF under `DRTMLE` or `CTMLE` | when X50 (c), X51 (a) and X62 (d) land |
| (i) | a parameter off the arm or policy axis | yes |

Nothing is excluded here. Parts (c), (f) and (h) wait for the fits they would assess. F13's parts
stay excluded (section 9).

### 5.9 E-value

The bounding factor is a theorem (Ding and VanderWeele 2016, Result 1; published, read), so the
point E-value is L1 on every fit it covers, under its stated conditions. The limit E-value reads
the interval, so it is L2 only on a configuration with registered coverage evidence and no
linear-remainder exposure (5.13). Elsewhere the limit prints with "the interval's coverage is not
established for this fit".

| request | calculation | status |
| --- | --- | --- |
| CDE risk ratio (X49) | per-arm bounding factor (X49 contract) | include |
| standardized E-value with a response mechanism (X65 a) | plug-in population SD | include |
| stratum-conditional (X65 b) | finite partition | include |
| derived RR for C-TMLE, DR-TMLE, after fold evaluation, CDE (X65 c to e) | same-seed equality witnesses | include |
| point-treatment survival or cumulative incidence risk ratio at a horizon (`TimeToEvent`) | `1(T <= t)` is a binary outcome. The bound needs `U` to confound treatment and event only, with censoring at random given `(A, W)`. The same holds for a cause-specific cumulative incidence. The report declares it | include; the limit needs registered survival risk-ratio coverage |
| ATT, ATC on a binomial outcome (F34) | not covered by Result 1 as read | excluded: calculation unknown until R7 |
| regime, policy or incremental contrast; any longitudinal regimen contrast (F34, F16 c) | R3: no published longitudinal E-value; with feedback a regime contrast is a g-formula quantity, and Result 1 does not carry over | excluded: calculation unknown (R3 confirmed) |
| learned-rule contrast (F27) | data-adaptive target | excluded: calculation unknown |

### 5.10 Omitted-variable bound

| request | calculation | status |
| --- | --- | --- |
| regime, shift and MSM axes; a response mechanism; an intermediate (X9) | each is a linear functional of one outcome regression with a Riesz representer (X9 contract) | include |
| DR-TMLE (X50 e) and C-TMLE (X51 f) | the bound from a full-covariate representer under a declared consistent mechanism. `sigma^2 = E(Y - Qbar)^2` is at least its true value under a wrong `Qbar`, so the point bound is conservative. Recentring on the fit's point needs the fit's own DR condition, a separate assumption. The report names both | include the point bound, descriptive (D⁶). No limit claim: DR-TMLE is linear-remainder-exposed (5.13) |
| repeats above 1 (X65 f) | per-draw bound, median | include |
| benchmark dropping every covariate (X65 g) | intercept-only short model, after X63 (c) | include when X63 (c) lands |
| incremental (`ipsi`) axis | the mechanism is part of the estimand | excluded: calculation unknown |
| any longitudinal fit (F16 c) | R3: the published OVB covers a linear functional of one long regression whose score reads only short variables; time-varying confounding that affects later covariates breaks that (R3 derivation) | excluded: calculation unknown (R3 confirmed) |

### 5.11 Missingness tilt and tipping gamma

X65 (h) and (i) add the natural-course mean, ratios, regime means and MSM coefficients. The
longitudinal censoring tilt stays excluded: R3 found nothing published for LTMLE or confounded
regimes.

### 5.12 Marginal sensitivity model bounds (Part H)

Tan (2006, *JASA* 101(476), Section 4.2, eq. (9); published, read) defines the model. R4 compared
three estimators. Zhao, Small and Bhattacharya (2019) is valid but not sharp. Dorn and Guo (2023)
is sharp for continuous `Y` only. Dorn, Guo and Kallus (2025, *JASA* 120(549)), Theorem 1, gives
doubly sharp and doubly valid ATE bounds. All three were read only as preprints, so none is
citable yet.

Part H implements the Dorn, Guo and Kallus estimator for the point-treatment ATE. Arm-mean bounds
are the components of the ATE bound (upper ATE = upper `E[Y^1]` minus lower `E[Y^0]`), a
standard step. Before Part H's docs cite anything, the published DOI version is read
(R8). R8 confirms the theorem numbering and whether its conditions admit a binary outcome. If they
do not, the binary-outcome bound is excluded with that reason. The authors' code is the comparator
(section 11). The longitudinal analogue stays excluded: Tan (2025, *Biometrika* 112(1); AM, read)
gives population bounds only and leaves sample estimation to future work (Sections 3.2 and 6.3).

### 5.13 Linear-remainder exposure of each reading (M3)

`LINEAR-REMAINDER-AUDIT.md` gives the exposure of each shipped interval. A reading that uses the
fit's SE or interval inherits it. The placebo t rule uses no SE. A linear term would appear as
conditional bias on the permuted law, which the rule is built to detect, so the placebo
calibration needs a cell where the term can appear.

| family | exposure (audit) | subset, negative control, E-value / OVB / tilt limit | placebo | detecting cell this row adds |
| --- | --- | --- | --- | --- |
| TMLE (every shipped axis), CV-TMLE, MTP, IPSI point, learned rule | no: product remainder | V within scope | V within scope | none needed |
| C-TMLE per-arm `oat` (admitted by `per_arm_parametric_support`) | handled by the stacked parametric curve (X58 evidence: SE ratio 0.98 to 1.01) | V within scope | V | none needed |
| C-TMLE shared `oat` | yes (condition (v), `R24`); no interval (`generated_design_plugin`) | D | V (SE-free) | none: no interval |
| C-TMLE selector paths | unclear; no interval (`working_mechanism_plugin`) | D | V (SE-free) | none: no interval |
| DR-TMLE with a known complete-data mechanism | no: H2, `R_3 ≡ 0` | V within scope | V | the known-mechanism cell P10 (8.2) |
| DR-TMLE with an estimated mechanism (all guards, MAR, composite) | yes: `R_3`, `R̃_5`, eq. (21) | D | V within scope | P11 and P12: a non-H1 law (continuous `W`, residual not a function of `g_0`) with a GLM and a data-adaptive estimated `g`. The placebo law has a constant `g_0`, so it is non-H1 by construction |
| LTMLE, SDR, IPSI, survival, competing | no: sums of products | V within scope | V within scope | none needed |
| `SequentialGComputation`, `SequentialIPW` with every regression a GLM | no | V within scope | V | none needed |
| the same with a data-adaptive regression (`adaptive_baseline_plugin`, F35) | no interval | D | V (SE-free) | none: no interval |
| `ParametricGFormula` | no: second order in `theta_n - theta` (X45) | V within scope | V | none needed |
| `StructuralNestedMean` | not in the audit | D until Part D writes the exposure from `structural-dynamic-effects.md` into the audit; then V within scope if no exposure | V within scope | Part D decides |
| `AdaptiveIPTW` (X21) | yes (WP302) | V only where X21 ships an interval (H1, H2 or a known mechanism); else D | V within scope | Part I adds one non-H1 estimated-index cell |

The plasmode and held-design generated-outcome reports measure coverage; they do not rely on it.
On DR-TMLE they can see the linear term only on a generated law that is non-H1 with an estimated
index. Part E's DR-TMLE witness uses such a law.

## 6. The target coverage after X82

Rows are instruments; columns are families. `V` = verdict reachable (L2 or L3) for fits inside the
scope of a passing registry row (4.1); outside it the same cell is descriptive. `D` = runs,
descriptive (L0 or L1). `X` = excluded, with the reason in section 9. `-` = not applicable.

| instrument | TMLE | C-TMLE | DR-TMLE | LTMLE end-of-study, repeated, MSM | LTMLE survival, competing | SDR | IPSI | g-comp / g-formula | seq. IPW | SNMM | AdaptiveIPTW |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| placebo (permute or draw) | V¹ | V | V | V¹ | V | V | V | V | V | V | V (Part I) |
| random common cause, paired shift | D | D | D | D | D | D | D | D | D | D | D |
| random common cause, noise-column generated report | V² | V² | V² | V² | V² | V² | V² | V² | V² | V² | V² |
| subset | V | V/D³ | V/D⁴ | V | V | V | V | V/D⁵ | V/D⁵ | D⁶ | V/D⁷ |
| bootstrap stability | D | D | D | D | D | D | D | D | D | D | D |
| bootstrap measurement error | D | D | D | D | D | D | D | D | D | D | D |
| generated outcome, held design: bias | V | V | V | V (static) | V (static, recoded exit) | V (static) | V (noise only) | V (static) | V (static) | V | V |
| generated outcome, held design: SE ratio and coverage | V/D⁸ | V/D⁸ | V/D⁸ | V/D⁸ | D⁸ | V/D⁸ | D⁸ | V/D⁸ | V/D⁸ | V/D⁸ | V/D⁸ |
| plasmode, any policy: bias, SE ratio, coverage | V | V | V | V | V | V | V | V | V | V | V |
| negative-control outcome (incl. pre-treatment) | V⁹ | V⁹/D³ | V⁹/D⁴ | V⁹ | V⁹ | V⁹ | V⁹ | V⁹/D⁵ | V⁹/D⁵ | D⁶ | V⁹/D⁷ |
| future-treatment negative-control exposure | - | - | - | V⁹ ¹⁰ | V⁹ ¹⁰ | V⁹ ¹⁰ | V⁹ ¹⁰ | V⁹ ¹⁰ | V⁹ ¹⁰ | V⁹ ¹⁰ | - |
| simulated common cause | D (X47, X66) | D (X66 e, h) | D (X66 e, g, h) | D (X48 scope); X (F13 rest) | X (F13) | D (X48 scope) | X (F13) | D (X48 scope) | D (X48 scope) | X (F13) | D (point scope) |
| E-value | D/V¹¹ | D/V¹¹ (per-arm `oat`) | D¹² | X (R3); D/V¹¹ for `TimeToEvent` | X (R3) | X | X | X | X | X | D/V¹¹ |
| omitted-variable bound | V¹³ | D¹⁴ | D¹⁴ | X (R3) | X (R3) | X | X | X | X | X | X |
| missingness tilt | D/V¹¹ | D/V¹¹ | D¹² | X (R3) | X (R3) | X | X | X | X | - | X |
| marginal sensitivity model bounds | V¹³ (Part H, ATE; arm means) | X | X | X (R3) | X (R3) | X | X | X | X | X | X |

1. The MSM column: V for tensor designs with product weights; otherwise the computed null prints
   as L1, descriptive (5.1.4). The learned-rule contrasts are V (5.1.1).
2. Bias always; SE ratio and coverage through the plasmode form (5.2, 5.6).
3. V for per-arm `oat` admitted by `per_arm_parametric_support`; D for shared `oat` and selector
   paths, which report no interval (5.13).
4. V with a known complete-data mechanism (H2); D with an estimated mechanism (linear remainder,
   5.13).
5. V when every regression is a GLM, and for `ParametricGFormula`; D with a data-adaptive
   regression (F35, no interval).
6. D until Part D records the SNMM exposure; then V within scope if the audit row reads "no".
7. V only where X21 ships an interval; else D.
8. V only where the covariate part of the target's influence curve is identically 0 on the
   generated law (5.5.1). Elsewhere D, and the report points to the plasmode.
9. L3 needs the declared negative-control assumptions. Without them the reading stops at L2.
10. Under the declared no-feedback design (5.7). It is fitted as a point-treatment fit, so the
    point TMLE scope applies.
11. The point reading is L1. The limit reading is L2 where the configuration has registered
    coverage and no exposure.
12. The point reading is L1. The limit is D (linear remainder, 5.13), except with a known
    mechanism.
13. Within the scope of its registered coverage study; outside it, D.
14. The point bound under the declared consistent-mechanism assumption; no limit claim.

Excluded on cost: no instrument. Section 8.7 lists the configurations whose verdict calibration
is infeasible, which stay descriptive.

## 7. Parts, order and PRs

Each part is one PR in cleverly-tmle, each with its own Opus medium implementation review. Parts
that declare a study follow the pre-queue design review rule and the study-runner rule (section 8).
A part merges once its Python studies pass (Python-studies gate).

| part | content | depends on | study | absorbs |
| --- | --- | --- | --- | --- |
| A | the evidence ladder, registry with calibration scopes, tri-state verdicts, replaced statistics (t placebo, subset reference and fold slice, paired shift, bootstrap fold rule), held-design generated-outcome readings with the covariate-part check, point plasmode, scope-containment and empty-registry tests, docs audit. Every verdict starts descriptive except the exact generated-outcome and plasmode readings | - | none (unit witnesses only) | - |
| B | refuter calibration for the point families (8.2) and the L2 rows they earn | A | `refuter-calibration-point` | - |
| C | longitudinal refute adapter: Markov placebo (5.1.2), random common cause (baseline and per node), subset, bootstrap stability, held-history generated outcomes with recoded exit (5.5.2), negative-control outcome, pre-treatment control, future-treatment exposure; for LTMLE, SDR, IPSI, g-comp, IPW, g-formula, survival, competing, repeated, MSM | A | `refuter-calibration-longitudinal` | X67 (a) |
| D | SNMM: `assessment_family`, one declaration per operation, the refute adapter (blip nulls), the linear-remainder audit row | A, C | cells in the longitudinal study | X74 (a) |
| E | generated processes: point families beyond Gaussian ATE (binomial, other arms, ratios, CDE, MSM, interventions, missing outcomes) and the longitudinal plasmode | A, C | none for the verdict (exact reference); witnesses, including a DR-TMLE non-H1 estimated-index generated law | X67 (b) to (e) |
| F | simulated common cause: X47 point laws, X48 longitudinal time-fixed latent, X66 parts (a), (b), (d), (e), (g), (i) and the shipped part of (f); frozen-rule replay for learned rules (subset, random common cause, generated outcomes) | A | none (descriptive) | X47, X48, X66, X11 (o) |
| G | E-value and omitted-variable bound coverage of 5.9 and 5.10; missingness tilt X65 (h), (i) | A | `omitted-variable-bound` extension for each new interval claim | X9, X49, X50 (e), X51 (f), X65 |
| H | marginal sensitivity model bounds, point-treatment ATE and arm means (Dorn, Guo and Kallus) | A; R8 read before docs cite it | a coverage study of the bound's interval | new |
| I | AdaptiveIPTW: every applicable instrument | X21 merged; A, C | cells in the point study, including one non-H1 estimated-index cell | - |

Order: A first; then B and C in parallel; then D, E, F, G; H after R8; I after X21. Every part
blocks the beta (Eric, 2026-10-21 23:42Z), so X68 and X69 wait for all of them. X66 parts (c) and
(h) follow X57, X50 (c), X51 (a) and X62 (d). Those rows are after beta, and the fits these parts
would assess do not exist until they land.

Roadmap edit (in Part A's PR): add X82 with parts A to I; remove the absorbed parts from X9, X11,
X47, X48, X49, X50, X51, X65, X66, X67 and X74. In the same commit, repoint every refusal constant
whose `roadmap=` names an absorbed row to `X82` (CLAUDE.md: no stale owners). Add R7's question to
F34, and add the longitudinal censoring tilt to F16.

## 8. Studies

### 8.1 Why studies are needed at all

A verdict is a decision rule. Its size and power depend on the method, the learner, the law and
`n`, through finite-sample departures that theory does not pin: the placebo's conditional bias and
normality (5.1.3), and the subset remainder (5.3). The study measures them on the configurations
the registry rows claim. The generated-outcome and plasmode reports need no family study.

### 8.2 Design (fixed in each part's declaration, then design-reviewed before queuing)

| element | rule |
| --- | --- |
| laws | each cell reuses the law of its family's registered primary study where one exists, so the calibration describes a configuration the evidence pages already describe. Each law adds a declared valid negative-control outcome (shared measured confounding, no treatment effect, outcome family per cell) |
| configurations | the cells of 8.5. Each cell records its configuration in `cells.csv` from the fitted result (B3) |
| readings | per cell: placebo `t`; subset `rho`, both tails; negative-control `z` on the control law. A reading applies only where 5.13 allows it |
| size criterion | a reading passes size when the one-sided Clopper-Pearson upper limit of its rejection rate, at confidence `1 - 0.05/K`, is at most 0.07. `K` is the number of size readings in the study (Bonferroni). So the probability of licensing any rule whose true size exceeds 0.07 is at most 0.05 per study |
| trials per size cell | the smallest `N` at which all `K` readings pass together with probability at least 0.90 when every true size is 0.05 (8.3). Each reading then passes with probability above 0.998 |
| lower limit (m11) | each size reading also reports its lower limit. A conservative reading does not gate. Its power cell decides whether the rule detects its defect |
| power cells | one per rule and family group: placebo, a stale-row mutation (a declared share `q` of rows keeps its treatment) with `q` chosen so the computed conditional shift is at least 0.85 permutation SD (power at least 0.95); subset, source mutations that halve and double the reported SE (power 0.984 and 0.988 at `R = 20`); negative control, a shared unmeasured confounder whose bias is at least 3.6 control SE (power 0.95). The design test computes each power from the declared law before the declaration commit (F1 lesson) |
| power criterion | the one-sided Clopper-Pearson lower limit at confidence `1 - 0.05/P` is at least 0.80, `P` the number of power cells. 400 trials give a pass probability above 0.99 at a true power of 0.90 for `P` up to 30 (8.3) |
| reporting cells | an in-sample overfit outcome learner under the placebo (power unknown): reported, not gating, 400 trials |
| refits per trial | `R = 20` for placebo and subset (the Part A defaults); one negative-control fit |
| controls | every power cell is the control of its null cells: the mutation must fail the rule |
| red reading | declared before each run, per AGENT-BRIEF "Reading a red calibration row" and the red-cell rule. A size red is a defect suspect until diagnosed. A red with no defect goes to reporting with an owner, and its registry row stays descriptive |

### 8.3 Trial counts (M1)

Command: `/home/user/cleverly-tmle/.venv/bin/python -I m1.py` and `m7.py`, in the session
scratchpad `/tmp/claude-0/-home-user/576d9b60-654e-5411-b7da-d783c19566df/scratchpad/`. The method
is in the text, so each declaration can recompute it. Output (excerpt; long lines shortened):

```text
size cells: one-sided CP upper at 1-0.05/K <= 0.07; family pass >= 0.90 at true size 0.05
  K=1: N=1300, reject count allowed <= 75, per-cell pass 0.90706, family pass 0.9071, P(pass | true size 0.07) 4.30e-02
  K=28: N=4500, reject count allowed <= 265, per-cell pass 0.99660, family pass 0.9091
K=81: N=5600, allowed rejections <= 331, per-cell pass 0.99897, family pass 0.9199, P(pass | size 0.07) 5.9e-04
K=75: N=5500, allowed rejections <= 325, per-cell pass 0.99885, family pass 0.9175, P(pass | size 0.07) 6.5e-04
  no multiplicity, 99% one-sided, N=2600: pass 0.9713
power cells: one-sided CP lower at 1-0.05/P >= 0.80; per-cell pass >= 0.99 at true power 0.90
  P=12: (350, 300, 0.9957)   P=20: (350, 301, 0.9932)   P=30: (400, 344, 0.9957)
placebo t rule, R=20, critical t_19 = 2.0930
  power 0.9 needs conditional shift >= 0.764 permutation SDs
  power 0.95 needs conditional shift >= 0.850 permutation SDs
subset rule, rho=2.0: power 0.9844   rho=1.5: 0.7477   rho=0.5: 0.9883   rho=0.67: 0.5958
negative control: power 0.90 needs |bias|/SE >= 3.242; 0.95 needs 3.605
```

Result: `N = 5,600` trials per Part B size cell (`K = 81`), `N = 5,500` per Part C size cell
(`K = 75`), 400 per power cell. Each declaration recomputes `N` from its final `K`. The subset
rule has power 0.75 against a 1.5-fold SE error and 0.60 against a 1.5-fold over-statement, so the
scope sentence names the halved and doubled SE as the calibrated defects.

### 8.4 Plan checks (scripts in the same scratchpad)

| script | what it checks | output |
| --- | --- | --- |
| `m2.py` | size of the SE-free placebo t rule (5.1.3) | the table in 5.1.3 |
| `b1.py` | exact longitudinal placebo null (5.1.2) | `placebo (independent Markov): risk(always)=0.497468068021 risk(never)=0.497468068021 risk(1,0)=0.497468068021 contrast=+0.000e+00`; `mutant (A1 law depends on follow-up pattern): ... contrast=+3.836e-01` |
| `b2.py` | held design against resampled-`W` plasmode (5.5.1, 5.6) | `held: bias -0.00025 (MC SE 0.00079); SD 0.05000; mean SE 0.05949; SE ratio 1.190; coverage 0.9782`; `plasmode: bias +0.00115 (MC SE 0.00098); SD 0.06168; mean SE 0.05993; SE ratio 0.972; coverage 0.9457`; `held-design prediction ... = 1.182` |

These are plan evidence. Part A turns `b1.py` and the `b2.py` prediction into fast tests.

### 8.5 Cells

Part B (`refuter-calibration-point`), `n` = the primary study's `n` (2,000 where none exists):

| cell | method | learners | cross-fit | outcome | readings |
| --- | --- | --- | --- | --- | --- |
| P1 to P4 | TMLE ATE | GLM | no, yes | Gaussian, binary | 3 each |
| P5, P6 | TMLE ATE | shallow booster (`HistGradientBoosting`, depth 2, 100 iterations) | yes | Gaussian, binary | 3 each |
| P7, P8 | C-TMLE greedy | GLM | no, yes | binary | placebo |
| P9 | C-TMLE per-arm `oat` (admitted) | GLM | as its study | binary | 3 |
| P10 | DR-TMLE, known mechanism | GLM | yes | binary | 3 |
| P11, P12 | DR-TMLE, estimated `g`, non-H1 law | GLM; shallow booster | yes | binary | placebo |
| A1 to A18 | TMLE on each further axis: ATT, ATC, multi-arm, log RR and log OR, PAR and PAF, static and dynamic regimes, known stochastic regime, MTP shift, incremental, tensor MSM, CDE, missing outcome, missing treatment, clusters, weights, strata, learned rule (placebo, frozen-rule subset), `TimeToEvent` | GLM | yes | per axis | 3 (learned rule 2) |

That is 81 size readings. Part I adds AdaptiveIPTW cells to this study.

Part C (`refuter-calibration-longitudinal`), `T = 2` unless stated, `n` = the primary study's `n`:

| cell | method | learners | cross-fit | outcome | readings |
| --- | --- | --- | --- | --- | --- |
| L1 to L8 | LTMLE static | GLM | no, yes | end-of-study, survival, competing, repeated | 3 each |
| L9 to L12 | SDR | GLM | no, yes | end-of-study, repeated | 3 each |
| L13, L14 | IPSI | GLM | as shipped | end-of-study, repeated | 3 each |
| L15 to L17 | g-comp, IPW, parametric g-formula | GLM | as shipped | end-of-study | 3 each |
| L18 to L23 | LTMLE dynamic, known stochastic, MTP, tensor MSM, clustered, known node mechanisms | GLM | yes | end-of-study | 3 each |
| L24 | LTMLE long horizon (`T = 5`) | GLM | yes | end-of-study | 3 |
| L25 | LTMLE static | shallow booster | yes | end-of-study | 3 |

That is 75 size readings. Part D adds the SNMM cell (placebo and, after its audit row, subset and
negative control).

### 8.6 Budget (M7)

Timing probe (scripts `probe_time.py`, `probe2.py`, `probe3.py`, `probe4.py`; one thread; median
of 2 or 3 fits; the shipped datasets):

| fit | seconds per fit |
| --- | --- |
| TMLE GLM, in-sample, `n` = 500 and 2,000 | 0.008, 0.010 |
| TMLE GLM, cross-fitted, `n` = 2,000 (Gaussian; binary) | 0.051; 0.068 |
| TMLE shallow booster, cross-fitted, `n` = 500 and 2,000 | 4.2, 4.6 |
| C-TMLE greedy GLM, `n` = 2,000, in-sample and cross-fitted | 0.81, 1.04 |
| DR-TMLE GLM, `n` = 2,000, in-sample and cross-fitted | 0.074, 0.50 |
| LTMLE GLM, `n` = 1,000, end-of-study in-sample, cross-fitted, survival | 0.21, 0.23, 0.24 |
| SDR, IPSI, g-comp GLM, `n` = 1,000 | 0.38, 0.39, 0.024 |
| LTMLE shallow booster, cross-fitted, `n` = 1,000 | 10.6 |
| LTMLE default library, `n` = 1,000 (recorded, `tests/canonical/sequential_baselines_study/README.md:35`) | about 920 CPU-seconds |

The DR-TMLE booster fit (P12) is not probed; the budget takes 5.0 s, the TMLE booster time plus
the DR-TMLE reduced-regression overhead. Part B's declaration probes it.

Budget at 42 fits per trial (21 for placebo-only cells), from `m7.py`:

| block | CPU-hours |
| --- | --- |
| B: P1 to P4 | 18 |
| B: P5, P6 (booster) | 601 |
| B: P7 to P12 | 342 |
| B: A1 to A18 (0.3 s per fit assumed) | 353 |
| B: power and reporting cells | 140 |
| C: L1 to L8 | 257 |
| C: L9 to L14 | 308 |
| C: L15 to L17 | 19 |
| C: L18 to L24 (0.8 s per fit assumed) | 359 |
| C: L25 (booster) | 680 |
| C and D: SNMM, power and reporting cells | 172 |
| total | about 3,250, which is about 34 days on one 4-vCPU VM |

The runs go to Sonnet runner threads (cloud, Python only), in chunked checkpoints, per Eric's
study-runner rule. Parallel runner VMs divide the wall time (Q6). Part G and Part H coverage
studies are budgeted in their own declarations.

### 8.7 Calibrations excluded on cost

| configuration | cost of one size cell | consequence |
| --- | --- | --- |
| the default learner library, point (30 to 120 s per fit) | 1,960 to 7,840 CPU-hours | placebo, subset and negative control stay descriptive on default-library fits; the generated-outcome and plasmode readings run (Q5) |
| the default learner library, longitudinal (about 920 s per fit) | about 60,107 CPU-hours | same |
| fits whose inference is the full-refit bootstrap (X39 BCa, `full_refit_bootstrap`) | one fit is about 500 refits, so one trial is about 21,000 refits | placebo and subset stay descriptive on those fits |
| `ParametricGFormula` above a declared Monte Carlo size | decided in Part C's declaration from a timing probe | calibrate at a declared Monte Carlo size and state it in the scope |

## 9. Exclusions (calculation unknown)

| instrument and fit | missing calculation | owner after X82 | research |
| --- | --- | --- | --- |
| E-value of an ATT or ATC on a binomial outcome | a bound for the causal RR among the treated or untreated | F34 | R7 |
| E-value of a regime, policy or incremental contrast, point or longitudinal | R3: no published longitudinal E-value; Result 1 does not carry over under feedback | F34, F16 (c) | R3 answered |
| omitted-variable bound on a longitudinal fit | R3: the published bound needs a score that reads only short variables | F16 (c) | R3 answered |
| sample longitudinal sensitivity bounds and their intervals | R3: Tan (2025) gives population bounds and leaves estimation open; nothing published gives an estimator with valid intervals | F16 (a), (b) | R3 answered |
| simulated common cause with censoring, post-treatment covariates, treatment-reading later nodes, time-varying latents | the identification arguments F13 lists | F13 | - |
| simulated common cause and E-value with missing outcomes or an intermediate beyond X47 | F12, F15 | F12, F15 | - |
| anything on a learned-rule value except the placebo and the frozen-rule replay | the target is data-adaptive | F27 | - |
| omitted-variable bound on the `ipsi` axis | the mechanism is part of the estimand | stays refused | - |
| longitudinal censoring tilt | R3: nothing published for LTMLE or confounded regimes | F16 (added in Part A) | R3 answered |
| a placebo verdict for a non-tensor MSM | the joint law of the permutation centre and the null estimate | the computed null prints (5.1.4) | - |
| Rosenbaum bounds, graph refuter | matched designs; a DAG object (Eric, Q3) | not filed | - |

## 10. Research

### 10.1 Answers received (`X82-sources.md`, plans main 7ffd0d8)

| id | question | answer used here | citable as read |
| --- | --- | --- | --- |
| R1 | permutation law of a studentized asymptotically linear statistic | no theorem for a refitted AIPW, TMLE or DML; the permutation null is `A ⟂ (W, Y)`. The placebo uses the SE-free t rule and simulation calibration (5.1.3) | Chung and Romano (2013), published |
| R2 | bootstrap of cross-fitted TMLE or DML | no published result; supported designs keep copies in one fold, freeze nuisances, or subsample. The bootstrap stays descriptive with copies in one fold (5.4) | none needed |
| R3 | longitudinal sensitivity | every longitudinal exclusion confirmed as calculation unknown (5.9 to 5.12, 9) | Ding and VanderWeele (2016), published; Tan (2025), AM |
| R4 | marginal sensitivity model | Part H on Dorn, Guo and Kallus Theorem 1; uncitable until R8 (5.12) | Tan (2006), published |
| R5 | plasmode precedents | none generates a time-varying history; the plasmode rests on the g-formula of the generated law alone (5.6) | Franklin et al. (2014), AM |
| R6 | DoWhy significance tests | supports not adopting `test_significance` (3.1) | code locators |

### 10.2 Open items (for the local research session, never for Eric)

| id | question | candidate sources | blocks |
| --- | --- | --- | --- |
| R7 | a bounding factor for the causal RR among the treated or the untreated (ATT, ATC E-value) | Ding and VanderWeele (2016), the published eAppendix | the F34 exclusion only |
| R8 | the published DOI version of Dorn, Guo and Kallus (2025, *JASA* 120(549)): theorem numbering, conditions, binary outcomes | doi:10.1080/01621459.2024.2335588 | Part H docs |

## 11. Comparators per part

| part | comparator | kind | blocks? |
| --- | --- | --- | --- |
| A, C | DoWhy 2116d5c perturbation constructions: permute, noise column, subset draw, bootstrap draw, dummy outcome | matching implementation of the perturbation only. The `draw` placebo and the longitudinal Markov placebo are deliberate departures | no |
| G | R `EValue` (version pinned at Part G) | matching implementation of the conversions | no |
| H | `CausalML/DoublyValidDoublySharpSensitivity` (commit pinned at Part H) | matching implementation of the bounds | no |

## 12. Questions for Eric

Answered 2026-10-21 23:42Z: "this blocks beta and should be prioritized; agree with all the calls
you made". Q5 and Q6 are new in rev 2. Each default lets work start.

| id | question | answer or default |
| --- | --- | --- |
| Q1 | Does this row block the beta? | answered: the whole row blocks the beta and is prioritized |
| Q2 | Do today's refute verdicts go descriptive now? | answered: yes, in Part A; verdicts return per configuration as Part B and C studies pass |
| Q3 | Which instruments beyond DoWhy? | answered: add Γ bounds (H), pre-treatment negative controls (C), plasmode (E); exclude the graph refuter and Rosenbaum bounds; OverRule after beta |
| Q4 | Fold the known-calculation parts of X9, X11 (o), X47, X48, X49, X50 (e), X51 (f), X65, X67, X74 (a) into X82? | answered: yes. Rev 2 adds X66 under the same rule |
| Q5 | Default-library fits get no placebo, subset or negative-control verdict, because one calibration cell costs 1,960 to 60,107 CPU-hours (8.7). Accept? | default: accept. Those fits get the descriptive statistics, and the exact generated-outcome and plasmode readings, which need no calibration |
| Q6 | The calibration budget is about 3,250 CPU-hours, about 34 days on one 4-vCPU VM. How many runner VMs in parallel? | default: four runner threads, about 9 days of wall time, Part B and Part C split across them |

## 13. Open questions for the plan review (answered by the review; adopted)

1. **`zbar` or the coverage share?** Neither. The placebo reads the SE-free t on the draws
   (5.1.3); the scale ratio prints beside it as a descriptive check.
2. **Both tails of `subset`?** Yes, at `alpha/2` each. Fold redraw is removed at the source
   (5.3, m12).
3. **`R = 20`?** Yes. At `R = 5` the placebo detects only a bias of 1.25 SE (80% power) against
   0.63 SE at `R = 20`, and the subset power against a halved SE falls from 0.984 to 0.596.
4. **Pre-treatment control.** The adjustment exclusion is not enough. The residual-variance floor
   and the in-adjustment-set refusal are added (5.7, m6).
5. **DR-TMLE and C-TMLE OVB.** Include the point bound as descriptive, naming both assumptions. No
   limit claim (5.10, 5.13).
6. **MSM placebo with modifiers.** The refusal is replaced: exact zero for tensor designs with
   product weights; the computed projection null elsewhere, without a verdict (5.1.4).
