# X82 plan: refutation and sensitivity checks for every estimator, with evidence-gated interpretation (rev 1)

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
- Repo base: cleverly-tmle main 4b11f391 (2026-10-21, after #382). Plans main e3bf151.
- Branch: `claude/project-thread-wcd6aj` in both repos. This revision changes the plans repo only.
- Status: rev 1, written by the row thread (Opus medium). Needs the Opus medium plan review
  (section 13) and Eric's answers to section 12 before any part starts.

## 0. Sources and read status

| source | what it supplies here | read status |
| --- | --- | --- |
| cleverly-tmle main 4b11f391: `src/cleverly/validation/refute.py`, `src/cleverly/assessment.py`, `src/cleverly/sensitivity/*.py` | the shipped instruments, their rules and their refusal tables | read for this plan (locators below) |
| `docs/technical-reference/validation-methods.md` | the reader-facing account of every instrument | read |
| `docs/roadmap.md` rows X9, X11 (o), X47, X48, X49, X50 (e), X51 (f), X65, X67, X74, F12, F13, F15, F16, F27, F34 | the existing owners of parts of this work | read |
| `tests/unit/_capability_sweep_support.py` (`KINDS`) | one fit of each kind that the capability sweep checks | read and run: section 2.2 is its output |
| DoWhy at the pinned commit `2116d5cbace5a057937e03b2efba95c13140cc4c` (the pin `validation-methods.md` already cites), `dowhy/causal_refuters/*.py` and `dowhy/causal_refuter.py` | the comparator refuters and DoWhy's significance rule | file list and `test_significance`, `perform_bootstrap_test`, `perform_normal_distribution_test`, the placebo, subset, bootstrap and unobserved-common-cause parameters read. DoWhy main at 9a0ec4a9 (2026-10-18) changes 22 lines in `causal_refuters` and adds no refuter |
| Ding and VanderWeele (2016); VanderWeele and Ding (2017); Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis (2026); Sharma and Kiciman (2020) | the shipped E-value, omitted-variable bound and simulated-confounding theory | already read and cited by the shipped pages; this plan adds no new claim from them |
| Sources named in section 10 | theory for the new verdict rules and the new instruments | **not read**. Section 10 is the research brief. No locator from them appears in this plan as a citation, and no part that depends on one starts before its read |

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
> what its rung licenses, for the estimator family that produced it.

| rung | name | what must exist | what the report may say |
| --- | --- | --- | --- |
| L0 | computed | the instrument runs and is tested for the right arithmetic | the numbers, with no reading |
| L1 | exact target | a derivation of the target on the perturbed law, an exact finite-support law test with a nonzero witness, and a deliberate-mutation control | "on the perturbed law the target equals T", beside the numbers |
| L2 | calibrated rule | L1, a decision rule whose reference distribution is stated by a cited theorem or a standard step, and a registered simulation for this estimator family that measures the rule's size under the null and its power against a declared defect | a verdict (`passed` / `failed`) and its scope sentence |
| L3 | design reading | L2, plus the declared assumptions under which a failure points to a named cause, such as a valid negative control | the named cause, conditional on the declared assumptions |

The existing [Theory and comparators](https://github.com/esbraun/cleverly-tmle/blob/main/docs/architecture-invariants.md#theory-and-comparators) invariant
still holds. A comparator corroborates a construction and never replaces a missing derivation or a
missing calibration study.

## 2. What exists today

### 2.1 Estimator families

| family | methods | result family | refit replay |
| --- | --- | --- | --- |
| point TMLE | `TMLE` on arm means, ATE, RR, OR, ATT, ATC, multi-arm, PAR, PAF, natural course, regimes, known stochastic regimes, learned rules, MTP shifts (scalar and vector), incremental (binary and categorical), point MSM, CDE, missing outcomes, missing treatment, known mechanism, clusters, strata, weights, CV-TMLE, repeats | `point` | yes |
| collaborative TMLE | `CTMLE` greedy, ordered, discrete, lasso, learners, `oat`, per-arm `oat`, `derivative` (C-TMLE0) | `point` | yes |
| DR-TMLE | `DRTMLE` with every guard, MAR, composite, multi-arm | `point` | yes |
| longitudinal TMLE | `LTMLE` static, dynamic, stochastic and MTP regimens; survival and competing risks; repeated outcomes; longitudinal MSM; clusters; cross-fitting; repeats; known node mechanisms; hazard and isotonic survival models; point-treatment survival through `TimeToEvent` | `longitudinal` | yes |
| SDR | `SDR` (sequentially doubly robust), including repeated outcomes | `longitudinal` | yes |
| IPSI | `IPSI` (Kennedy incremental over time), including repeated outcomes | `longitudinal` | yes |
| sequential baselines | `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula` | `longitudinal` | yes |
| structural nested mean | `StructuralNestedMean` (`snmm`) | none (X74) | not declared |
| adaptive-propensity IPTW | `AdaptiveIPTW` | not on main (X21 in progress, thread alognj) | - |

`variable_importance` is an assessment that refits, not an estimator. It is out of scope.

### 2.2 Instrument coverage on main 4b11f391

The table is the output of the capability rows on the sweep's fits
(`tests/unit/_capability_sweep_support.py:KINDS`, run 2026-10-21 by this thread; script
`reviews/x82/matrix.py`, output `reviews/x82/matrix.json`). `run` means the row reads `passed`, so the operation
runs. Other cells give the status and the owning roadmap row. The sweep builds its fits with the
estimators directly, so `simulated_confounding` reads `unavailable` (no identification metadata)
on every sweep fit. Section 2.3 gives its coverage on study-built fits from the reference page.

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
| SDR | not in the sweep; same declarations as LTMLE (`assessment.py:576`) | | | | | |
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
hold every longitudinal fit.

### 2.4 Which shipped outputs assert an interpretation, and on what evidence

| output | rule (`refute.py` line on 4b11f391) | what backs the reading today | rung today |
| --- | --- | --- | --- |
| `placebo` `passed` | mean of 5 permuted refits within `max(3 SE / sqrt(R), 1.5 SE)` of the null (`refute.py:2166-2172`) | the null value is exact (L1). The tolerance is a heuristic with no stated size and no study | L1, but publishes a verdict |
| `random_common_cause` `passed` | mean shift of 5 refits within 3 SE (`:2204`) | the target is unchanged (L1). No size, no power | L1, publishes a verdict |
| `subset` `passed` | SD of 5 subsample estimates at most `3 * SE * sqrt(1/f)` (`:2224-2232`) | **defective reference**: the scatter of subsample estimates of one data set has SD of about `SE * sqrt(1/f - 1)` (section 5.3). At the default `f = 0.7` the rule expects 1.20 SE where the right value is 0.65 SE, so the 3x tolerance admits 3.6 SE against a correct 2.0 SE | L0, publishes a verdict |
| `negative_control_outcome` `passed` | the control estimate within 3 control SE of the null (`:2268`) | the null holds under negative-control assumptions the code does not record. 3 SE is not the interval the fit reports | L1, publishes a verdict |
| `dummy_outcome`, `simulated_outcome` `passed` | `EmpiricalInclusionRule`: the declared effect inside the central 95% of 100 refits | exact target (L1). The page states that the rule "fails only when at most two draws fall on one side" (probability about `8e-27` under the null): it has almost no power against bias | L1, publishes a verdict |
| `bootstrap_measurement_error` `passed` | the same rule against the original estimate | the target changes under measurement error, so "includes the original" is a stability description, not a refutation | L0, publishes a verdict |
| combined report row `refute` | `FAILED` if any test failed, else `PASSED` (`assessment.py:3395`) | inherits the above | - |
| E-value point and limit | Ding and VanderWeele (2016) bounding factor; approximate conversions labelled | theorem for the point; the limit reading inherits the interval's coverage evidence | L2 for the exact branch on a family with registered coverage, L1 elsewhere |
| omitted-variable bound and robustness value | Chernozhukov et al. Theorem 2 and Equation (14); limit SE study `omitted-variable-bound` | theorem plus a registered coverage study (TMLE, linear law) | L2 for that scope |
| simulated confounding | no verdict; `movement_scale` descriptive | - | L0 by design, correctly labelled |
| missingness tilt, tipping gamma | identification under the logit tilt | theorem; the tipping limit inherits the interval | L1 / L2 as the E-value |

Two conclusions follow. First, five refute rules publish a verdict without L2 evidence, and one of
them (`subset`) compares against the wrong reference. Second, the sensitivity analyses are honest
about their readings, so the gate changes their wording only where a limit is read on a family
without coverage evidence.

## 3. The comparator set

### 3.1 DoWhy at 2116d5c, mapped

| DoWhy refuter or analyzer | file | cleverly instrument | this row |
| --- | --- | --- | --- |
| placebo treatment, `placebo_type="permute"` | `placebo_treatment_refuter.py` | `refute(tests=("placebo",))` | rule replaced (5.1); longitudinal and SNMM adapters (Part C, D) |
| placebo treatment, random draw (default `"Random Data"`) | same | none | added as `placebo_mode="draw"`: a fresh Bernoulli or categorical draw at the observed arm shares. Same null as the permutation (5.1) |
| random common cause | `random_common_cause.py` | `random_common_cause` | descriptive (5.2); per-node noise covariates for longitudinal fits |
| data subset (`subset_fraction=0.8`) | `data_subset_refuter.py` | `subset` (default 0.7) | reference fixed and rule replaced (5.3) |
| bootstrap, with optional `noise` on chosen covariates | `bootstrap_refuter.py` | `bootstrap_measurement_error` (noise), none without noise | split into `bootstrap_stability` (no noise, descriptive) and the measurement-error sensitivity (descriptive) (5.4) |
| dummy outcome (noise, and `f(W) + h(A)` transformations) | `dummy_outcome_refuter.py` | `dummy_outcome`, `simulated_outcome` | reading replaced by an exact conditional operating-characteristic report (5.5); new families and longitudinal processes (Part E) |
| add unobserved common cause, `simulation_method="direct-simulation"` | `add_unobserved_common_cause.py` | `simulated_confounding` | X47 laws; X48 longitudinal time-fixed latent (Part F) |
| same, `"linear-partial-R2"` | `linear_sensitivity_analyzer.py` (Cinelli and Hazlett) | none | excluded: it bounds an OLS coefficient, and cleverly ships no OLS estimator. The nonparametric bound below generalizes it |
| same, `"non-parametric-partial-R2"`, `reisz.py` | `non_parametric_sensitivity_analyzer.py` | omitted-variable bound, robustness value, benchmark, contour | X9, X50 (e), X51 (f) coverage (Part G) |
| same, `"e-value"` | `evalue_sensitivity_analyzer.py` | `evalue` | X49, X65, survival point (Part G) |
| graph refuter (conditional-independence tests of a DAG) | `graph_refuter.py` | none | excluded, proposed: it tests a user DAG, not an estimate, and cleverly holds no graph object (question Q3) |
| OverRule overlap rules | `assess_overlap_overrule.py`, `overrule/` | the support report describes overlap, with no rule set | proposed after beta (question Q3) |
| `test_significance` (bootstrap or normal test of the original estimate against the refuter draws) | `causal_refuter.py:182` | none | not adopted as a verdict rule: section 5 shows that for subset, bootstrap and random common cause the original estimate sits at the centre of the draws by construction, so the test has no size or power against the failures those refuters target. It stays a comparator for the perturbation law only |

### 3.2 Instruments beyond DoWhy (Eric: "this list may be incomplete")

| instrument | calculation | proposed | why |
| --- | --- | --- | --- |
| marginal sensitivity model (Γ) bounds for point-treatment arm means and ATE | published sharp bounds and estimators (section 10, R4) | yes, Part H, after the source read | the standard Γ-scale analysis for IPW-type estimands, complementary to the R²-scale bound |
| pre-treatment negative-control outcome ("placebo in time") | the effect on an outcome measured before the first treatment is zero by time order | yes, as a declared use of `negative_control_outcome`, point and longitudinal (Part C) | the time order gives a known null without any modelling assumption |
| future treatment as a negative-control exposure | - | **no** | when treatment at `t+1` responds to an outcome at `t`, the "effect" of `A_{t+1}` on `Y_t` is nonzero by reverse dependence. The null is not known on the laws this package targets. (This corrects the wording of the 23:4xZ thread message, which named it.) |
| plasmode generated-history process | the sequential g-formula of a declared generated law, by exact enumeration or a declared Monte Carlo truth | yes, Part E | gives longitudinal dynamic, MTP, stochastic and incremental targets a known truth |
| Rosenbaum bounds | randomization inference in matched designs | **no** | the calculation is for matched sets. No estimator here produces matched sets |
| R `EValue` package | E-value conversions | comparator for `evalue` (matching implementation) | exact parity of the conversions |
| `sensemakr`, DoubleML `sensitivity_analysis` | OVB | not adopted | `tests/canonical/omitted_variable_bound/README.md` already rejects both: DoubleML omits the share term, and `dml.sensemakr` is R with a different point |

## 4. Part A: the interpretation gate

### 4.1 Design

1. **A registry of verdict evidence.** New module `src/cleverly/validation/_interpretation.py`
   holds `VERDICT_EVIDENCE`, a tuple of frozen `VerdictEvidence` rows:
   `instrument`, `rule` (the rule's registered name), `family` (a predicate over
   `fitted_method`, `assessment_family` and the parameter axis), `rung` (`L1`, `L2`, `L3`),
   `theory` (a locator string), `study` (a registered study id and cell ids, required for L2 and
   L3), `scope` (the sentence the report may print). Data, not branches, as
   `ASSESSMENT_CAPABILITIES` is.
2. **Tri-state verdicts.** `RefutationTest.passed` becomes `bool | None`. `None` means
   *descriptive*: the rule's statistic is reported, and no verdict is claimed. The test gets a
   `rung` field and a `scope` sentence. `RefutationResult.passed` becomes `bool | None`:
   `None` when any requested test is descriptive and none failed. `__bool__` raises
   `TypeError` on `None` rather than coercing (no compatibility shim; CLAUDE.md).
3. **Lookup at report time.** Each rule computes its statistic, then asks the registry for this
   fit. With no L2 row for the fit's family, the test is descriptive. The `scope` sentence of
   the matching row is the only interpretation text the test prints. The current `detail`
   strings that interpret ("A large gap can indicate fold leakage") move into the registry rows
   and print only at L2 or above.
4. **The combined report.** `_refute_item` maps: any failed test to `FAILED`; else any
   descriptive test to `COMPLETED` ("ran, not a pass", the status the notebooks already
   explain); else `PASSED`.
5. **Fast-suite enforcement.** A new test `tests/unit/test_verdict_evidence.py` checks, in both
   directions:
   - every L2 and L3 row names a registered study, and that study's committed artifacts pass
     the named cells (the fast tier already recomputes study verdicts from artifacts);
   - every rule that can set `passed` to a bool is reached only through the registry (a
     mutation control: a rule that sets `passed=True` without a registry row fails the test);
   - every row's `family` predicate matches at least one sweep kind, so no row is dead.
6. **Docs audit.** Every reader-facing sentence that interprets a refute or sensitivity output
   is checked against the registry. A sentence without a matching rung is rewritten to the
   numbers-only form. The grep list: `docs/**/*.md`, `docs/examples/*.ipynb`, docstrings in
   `validation/` and `sensitivity/`, for `passed`, `refute`, `robust`, `explain away`, `fails`.

### 4.2 Rules replaced in Part A (statistics only; verdicts wait for Part B)

| test | new statistic | reference distribution under the null | source of the reference |
| --- | --- | --- | --- |
| `placebo` | `zbar = mean_r (psi*_r - null) / se*_r` over `R` permutations, each with its own reported SE; ratios on the log scale | approximately `N(0, 1/R)` given the data (5.1) | permutation CLT for a studentized asymptotically linear statistic: standard step plus a source read (R1) |
| `subset` | `rho = sd_r(psi_r) / (SE * sqrt(1/f - 1))`, log scale for ratios | `(R-1) rho^2` approximately `chi^2_{R-1}` given the data (5.3) | finite-population sampling of an asymptotically linear statistic; independent subsets are uncorrelated given the data |
| `negative_control_outcome` | `z = (psi_nc - null) / se_nc`, and the fit's own interval | `N(0, 1)` under the declared negative-control assumptions | the fit's interval; size equals one minus its coverage |
| `dummy_outcome`, `simulated_outcome` | bias `mean_r psi_r - T` with its Monte Carlo SE; SE ratio `mean se_r / sd psi_r`; coverage `share of draws whose interval holds T` with the exact Clopper-Pearson interval | exact: draws are i.i.d. given `(W, A)` | the generated law (5.5) |
| `random_common_cause` | `shift / SE` and its spread over `R` | none claimed | descriptive by design (5.2) |
| `bootstrap_measurement_error` | movement of the estimate and its spread under the declared noise | none claimed | descriptive by design (5.4) |

`dummy_outcome` and `simulated_outcome` reach L2 in Part A without an estimator-family study,
because their reference is exact on the generated law. Their scope sentence states it: "on the
generated outcome law, with your covariates and treatments held fixed". Part A still adds the
implementation witnesses (4.3).

### 4.3 Part A tests

| test | witness | mutation control |
| --- | --- | --- |
| subset reference | an exact finite-population calculation: on a fixed sample with a linear statistic (difference in means at a known `g`), the SD over all `C(n, m)` subsets equals `SE * sqrt((1/f - 1) * n/(n-1))` within float tolerance | the old `sqrt(1/f)` reference fails it |
| placebo `zbar` | on a two-arm fixed sample with difference in means, the exact permutation mean of `psi*` is zero; `zbar` reads that | a mutation that refits with the original treatment column yields `zbar` far from zero |
| dummy and simulated OC report | a stub estimator returning `T + bias` with a fixed SE: the report recovers `bias`, the SE ratio and the coverage exactly | a mutation that drops the declared effect from the generated outcome fails the bias reading |
| tri-state | a registry with no L2 row makes every verdict `None` and the report `COMPLETED` | a rule that sets `passed=True` without a row fails `test_verdict_evidence.py` |
| registry | each L2 row's study cells exist and pass in committed artifacts | a row naming a missing cell fails |

## 5. Theory of each instrument

Each subsection states the target on the perturbed law, the statistic, its reference
distribution, what a rejection can indicate, and what it cannot.

### 5.1 Placebo treatment

**Perturbed law.** Replace the treatment column (point) or the whole treatment trajectory
(longitudinal, one permutation of units applied to every node, or of clusters when treatment is
cluster-constant) by a permutation, or by an independent draw at the observed arm shares. Then
`A'` is independent of `(W, L, C, Delta, Y)` jointly.

**Target.** Every conditional expectation that the identifying functional takes given `A'` drops
`A'`. So every identified counterfactual mean equals one functional of the observed law that does
not depend on the treatment value, and every contrast of two treatment values, regimes or
policies is exactly null: zero for differences and attributable fractions, one for ratios. This
holds with MAR outcomes, missing treatments, censoring and competing risks, because `Delta`, `C`
and the event process were generated under the original treatment and are independent of `A'`.
It holds for dynamic, stochastic, MTP and incremental policies, because the outcome regression is
free of `A'`. A level (an arm mean) has no constant null: it equals an observed-law functional, so
the placebo reads contrasts only, as today. The SNMM blip coefficients are zero. A longitudinal MSM
treatment coefficient is zero when the working model has no baseline-modifier terms; with
modifier terms `V`, the projection of a function of `V` alone can load on treatment terms, so the
null is not constant and those coefficients are refused with that reason.

**Statistic and reference.** `zbar` (4.2). Given the data, permutations are i.i.d. For an
asymptotically linear estimator whose inference is valid on the permuted law, each `z_r` is
approximately standard normal over permutations, so `sqrt(R) zbar` is approximately `N(0, 1)`.
The argument is the permutation CLT for a studentized statistic applied to the linearization
(R1). The size of the two-sided rule `|sqrt(R) zbar| > z_{1-alpha/2}` is what Part B measures.

**A rejection can indicate** an implementation fault that keeps information from the original
treatment (a cached column, a leaked fold, a misdefined estimand), or an estimator that is biased
on the permuted law at this `n` (an overfit, non-cross-fitted outcome regression).
**It cannot indicate** anything about confounding in the original data: the permuted law has
none.

### 5.2 Random common cause (noise covariate)

**Perturbed law.** Append an independent standard-normal column to the baseline covariates
(point and longitudinal), and optionally one to each node's time-varying block (longitudinal).

**Target.** Unchanged exactly: the column is independent of everything, so it changes no
conditional expectation that the functional takes, and no identifying assumption.

**Statistic.** The shift of the estimate in SE units, and its spread over `R`.

**Why descriptive, permanently.** The efficient influence function with the noise column equals the
one without it, so for an asymptotically linear estimator `sqrt(n)(psi_U - psi) -> 0` in
probability. The shift has a degenerate limit, and its finite-sample law is set by the learner's
instability, not by the estimator's theory. No rule has a stated size for every learner and law.
A study could calibrate a threshold for one learner and one law only, and the verdict would then
claim more than the study showed. Recommendation adopted under "best theoretical option": the
report states the target (L1) and the movement, and never a verdict. DoWhy's
`test_significance` is not a substitute: the refits cluster at the original estimate by
construction.

### 5.3 Data subset

**Perturbed law.** Draw `m = floor(f n)` units without replacement (whole clusters on a clustered
fit; whole trajectories on a longitudinal fit) and refit.

**Target.** Unchanged.

**Reference.** For an asymptotically linear estimator with influence curve `D`,
`psi_S - psi_n ≈ (1/m) Σ_{i∈S} D_i - (1/n) Σ_i D_i`. Given the data, the variance over random
subsets is `σ²_D (1/m - 1/n) n/(n-1)`, so the SD is `SE · sqrt(1/f - 1)` to first order. Two
independently drawn subsets give uncorrelated deviations given the data. So
`(R-1) rho²` is approximately `chi²_{R-1}`, and both tails carry information: a large `rho` reads
"the estimator varies more than its SE says", and a small `rho` reads "the SE is too large".

**Known finite-sample departure.** A cross-fitted refit redraws its folds, which adds split noise
of order `o_p(n^{-1/2})` asymptotically but visible at moderate `n` (X46 measured single-draw
spread ratios near 0.66 to 0.70 for three-repeat medians). So the upper tail over-rejects at
finite `n` on cross-fitted fits. That is why the verdict waits for the Part B study per family,
and why the study must include cross-fitted cells.

**A rejection can indicate** a mis-sized standard error for this fit, or influential units.
**It cannot indicate** bias.

### 5.4 Bootstrap (with and without measurement noise)

**Without noise.** Resampling with replacement duplicates units, and a duplicated unit can land
in a training fold and its own validation fold. The cross-fitting argument then fails for the
refit, and no general bootstrap-validity theorem covers cross-fitted TMLE with data-adaptive
learners (R2). The no-noise draws are therefore descriptive (L0): the spread and the shift.
`subset` is the calibrated stability check.

**With noise** (`bootstrap_measurement_error`). The noise changes the target (attenuation toward
the confounded contrast), so "the draws include the original estimate" is a sensitivity
description. It stays L0 with a scope sentence that names the declared noise.

### 5.5 Dummy outcome and simulated outcome (generated outcomes)

**Perturbed law.** Keep `(W, A)` (point) or `(W, L, A, C)` (longitudinal), replace `Y` by a draw
from a declared process with a known target `T`: independent noise (`T = 0` for contrasts and the
noise mean for levels), or `f(W) + τA + ε` (`T = τ` for an additive contrast).

**Reference.** Exact. Given the held columns, the `R` draws are i.i.d., so the bias has Monte
Carlo SE `sd/sqrt(R)`, the coverage count is binomial, and the SE ratio has a delta-method
interval. The report is a conditional operating-characteristic study of this estimator on a law
that keeps the observed design, and it is L2 by construction.

**Longitudinal.** A noise outcome is independent of `C`, so MAR holds and every regimen level is
the noise mean, exactly, with censoring. A process `f(W) + Σ_t τ_t A_t + ε` gives a static regimen
`ā` the exact level `mean_i f(W_i) + τ·ā` given the sample, with censoring, because `Y'` reads no
`L`. A dynamic, MTP, stochastic or incremental policy reads `L` or the natural treatment value,
whose law under the policy is unknown when `L` is held, so it needs the plasmode process (5.6).

**A failure can indicate** bias or mis-sized intervals of this estimator on a law with your
design. **It cannot indicate** that your own estimate is biased: your outcome law is not the
generated one.

### 5.6 Plasmode generated-history process (new)

**Perturbed law.** Keep `W`. Generate each node's `L_t`, `A_t`, `C_t` and the outcome from declared
kernels fitted to the data by declared parametric models (a GLM per node with the fitted
coefficients frozen), with a declared effect injected into the outcome kernel.

**Target.** The sequential g-formula of the generated law for every declared policy: by exact
enumeration over discrete nodes, or by a declared Monte Carlo truth with its own error budget
(`10^6` histories per policy gives a Monte Carlo SE below `10^{-3}` of the outcome SD; the report
carries it).

**Reference.** Exact, as 5.5. Draws are i.i.d. given `W`.

**Scope.** Operating characteristics on a law fitted to resemble yours. The process does not
estimate your law's truth. Precedents to read: section 10, R5.

### 5.7 Negative-control outcome, including the pre-treatment outcome

**Perturbed law.** None: the fit is repeated with a declared negative-control outcome in place of
`Y`. The pre-treatment form uses a variable measured before the first treatment node. The adjustment
set must not contain that variable, and the code enforces it.

**Target.** Zero under the declared assumptions: no causal path from treatment to the control, and
the same confounding structure as the primary outcome. The time-ordered form needs only the second
assumption. The first holds by time order.

**Rule.** The fit's own interval excludes the null. Its size equals one minus the interval's
coverage on the control law, so the L2 evidence is the family's registered coverage evidence for
that estimand and outcome family. L3 adds the declared assumptions: a failure then reads
"residual confounding of the primary outcome, or an invalid control", and never one of the two
alone.

### 5.8 Simulated common cause

Unchanged in reading: descriptive movement under a declared latent law, with no verdict. X47
adds the seven point laws and X48 the longitudinal time-fixed latent (Part F). F13's parts stay
excluded (section 9).

### 5.9 E-value

The bounding factor is a theorem, so the point E-value is L1 on every fit it covers, under its
stated conditions. The limit E-value reads the interval, so its reading is L2 only on a family
with registered coverage evidence for that estimand and scale. Elsewhere the limit prints with the
sentence "the interval's coverage is not established for this fit". New coverage in Part G:

| request | calculation | status |
| --- | --- | --- |
| CDE risk ratio (X49) | per-arm bounding factor (X49 contract) | include |
| standardized E-value with a response mechanism (X65 a) | plug-in population SD | include |
| stratum-conditional (X65 b) | finite partition | include |
| derived RR for C-TMLE, DR-TMLE, after fold evaluation, CDE (X65 c to e) | same-seed equality witnesses | include |
| point-treatment survival risk ratio at a horizon (baseline treatment, `TimeToEvent`) | the risk ratio of the event by `t` is a point-exposure ratio. The bound needs `U` to confound treatment and event only, with censoring at random given `(A, W)`. That assumption is declared in the report | include |
| ATT, ATC on a binomial outcome (F34) | no source read gives the bound | excluded: calculation unknown, R3 |
| regime, policy or incremental contrast; any longitudinal regimen contrast (F34, F16 c) | no source read maps a regime contrast to the bounding factor | excluded: calculation unknown, R3 |
| learned-rule contrast (F27) | data-adaptive target | excluded: calculation unknown |

### 5.10 Omitted-variable bound

Theorem-backed where the fit's representer is derived. New coverage in Part G:

| request | calculation | status |
| --- | --- | --- |
| regime, shift and MSM axes; a response mechanism; an intermediate (X9) | each is a linear functional of one outcome regression with a Riesz representer (X9 contract) | include |
| DR-TMLE (X50 e) and C-TMLE (X51 f) | the bound computed from a full-covariate representer, under a declared consistent mechanism, recentred on the fit's point | include, and the report names the assumption, because the fit itself does not make it |
| repeats above 1 (X65 f) | per-draw bound, median | include |
| benchmark dropping every covariate (X65 g) | intercept-only short model, after X63 (c) | include when X63 (c) lands |
| incremental (`ipsi`) axis | the mechanism is part of the estimand | excluded: calculation unknown |
| any longitudinal fit (F16 c) | no per-period latent law identifies the bias | excluded: calculation unknown, R3 |

### 5.11 Missingness tilt and tipping gamma

X65 (h) and (i) add the natural-course mean, ratios, regime means and MSM coefficients. The
longitudinal censoring tilt is excluded until R3 finds a sample estimator for an exponential tilt
of the censoring process under a regimen.

### 5.12 Marginal sensitivity model bounds (new, Part H)

Point-treatment binary arm means and ATE under a bounded odds ratio `Γ` between the true and the
observed propensity. The calculation and its estimator are published (R4). The longitudinal
analogue stays in F16 (a) and (b).

## 6. The target coverage after X82

Rows are instruments; columns are families. `V` = verdict reachable (L2 or L3) once the Part B
study for that family passes; `D` = runs, descriptive (L0 or L1); `X` = excluded, with the reason
in section 9; `-` = not applicable.

| instrument | TMLE | C-TMLE | DR-TMLE | LTMLE (incl. survival, competing, repeated, MSM) | SDR | IPSI | g-comp / g-formula | seq. IPW | SNMM | AdaptiveIPTW |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| placebo (permute or draw) | V | V | V | V | V | V | V | V | V | V (after X21) |
| random common cause | D | D | D | D | D | D | D | D | D | D |
| subset | V | V¹ | V | V | V | V | V | V | V | V |
| bootstrap stability | D | D | D | D | D | D | D | D | D | D |
| bootstrap measurement error | D | D | D | D | D | D | D | D | D | D |
| dummy outcome | V | V | V | V | V | V | V | V | V | V |
| simulated outcome, static | V | V | V | V | V | - ² | V | V | V | V |
| plasmode, any policy | V | V | V | V | V | V | V | V | V | V |
| negative-control outcome | V³ | V¹ | V³ | V³ | V³ | V³ | V³ | V³ | V³ | V³ |
| simulated common cause | D | D | D | D (X48 scope); X (F13 rest) | D (X48 scope) | X | D (X48 scope) | D (X48 scope) | X | D (point scope) |
| E-value | D/V⁴ | D | D | X (F16 c); D for `TimeToEvent` | X | X | X | X | X | D/V⁴ |
| omitted-variable bound | V⁵ | D⁶ | D⁶ | X (F16 c) | X | X | X | X | X | X |
| missingness tilt | D/V⁴ | D/V⁴ | D/V⁴ | X (R3) | X | X | X | X | - | X |
| marginal sensitivity model bounds | V⁵ (Part H) | X | X | X (F16 a, b) | X | X | X | X | X | X |

1. A C-TMLE selector-path fit reports no inference (`plugin_std_error` only). Its placebo and
   subset statistics use the plug-in SE, so the reachable verdict is about the plug-in, and the
   study must measure size on that scale. `oat` per-arm parametric (X58) reports inference.
2. IPSI's targets are incremental means. A static outcome process gives no closed form for them,
   so IPSI uses the plasmode process.
3. L3 needs the declared negative-control assumptions. Without them the reading stops at L2.
4. The point reading is L1. The limit reading is L2 where the family has registered coverage for
   that estimand.
5. Within the scope of its registered coverage study; outside it, D.
6. Under the declared consistent-mechanism assumption the report names.

Excluded on cost: none at the instrument level. Section 8.4 lists the verdict calibrations whose
study cost is infeasible, which stay descriptive.

## 7. Parts, order and PRs

Each part is one PR in cleverly-tmle, each with its own Opus medium implementation review. Parts
that declare a study follow the pre-queue design review rule and the study-runner rule
(section 8). A part merges once its Python studies pass (Python-studies gate).

| part | content | depends on | study | absorbs |
| --- | --- | --- | --- | --- |
| A | the evidence ladder, registry, tri-state verdicts, replaced statistics, subset reference fix, docs audit; every verdict starts descriptive except the exact generated-outcome reports | - | none (unit witnesses only) | - |
| B | refuter calibration studies for the point families (TMLE, C-TMLE, DR-TMLE) and the L2 registry rows they earn | A | `refuter-calibration-point` (8.2) | - |
| C | longitudinal refute adapter: placebo, random common cause (baseline and per node), subset, bootstrap stability, dummy outcome, static simulated outcome, negative-control and pre-treatment negative-control outcome, for LTMLE, SDR, IPSI, g-comp, IPW, g-formula, survival, competing risks, repeated outcomes, MSM | A | `refuter-calibration-longitudinal` (8.2) | X67 (a) |
| D | SNMM: `assessment_family`, one declaration per operation, the refute adapter (blip nulls) | A, C | cells in the longitudinal calibration study | X74 (a) |
| E | generated processes: point families beyond Gaussian ATE (binomial, other arms, ratios, CDE, MSM, interventions, missing outcomes) and the longitudinal plasmode process | A, C | none for the verdict (exact reference); witnesses | X67 (b) to (e) |
| F | simulated common cause: X47 point laws and the X48 longitudinal time-fixed latent; learned-rule replay with frozen rules | A | none (descriptive) | X47, X48, X11 (o) |
| G | E-value and omitted-variable bound coverage of 5.9 and 5.10; missingness tilt X65 (h), (i) | A | `omitted-variable-bound` extension for each new interval claim (X65 acceptance) | X9, X49, X50 (e), X51 (f), X65 |
| H | marginal sensitivity model bounds, point treatment | R4 read; A | a coverage study of the bound's interval | new |
| I | AdaptiveIPTW: every applicable instrument | X21 merged; A, C | cells added to the longitudinal or point calibration study | - |

Order: A first; then B and C in parallel; then D, E, F, G; H after its read; I after X21. Every part blocks the beta (Eric, 2026-10-21 23:42Z), so X68 and X69 wait for all of them.

Roadmap edit (in Part A's PR, since plans never enter cleverly-tmle but the roadmap does): add
X82 with parts A to I; remove the absorbed parts from X9, X11, X47, X48, X49, X50, X51, X65, X67
and X74, and repoint every refusal constant whose `roadmap=` names an absorbed row to `X82` in
the same commit (CLAUDE.md: no stale owners).

## 8. Studies

### 8.1 Why studies are needed at all

A verdict is a decision rule. Its size and power depend on the estimator family, the learner, the
law and `n`, through finite-sample departures that theory does not pin (fold noise in 5.3,
studentization error in 5.1). The study measures them. The generated-outcome reports need no
family study, because their reference is exact.

### 8.2 Design (to be fixed in each part's declaration, then design-reviewed before queuing)

| element | rule |
| --- | --- |
| laws | each family reuses the law of its registered primary study at that study's `n` and learners, so the calibration describes the configuration the evidence pages already describe. One cross-fitted and one in-sample configuration per family where both ship |
| null cells | the rule on a correct fit of the family's law: placebo `zbar`, subset `rho` (both tails), negative-control `z` on a declared valid control (a pre-treatment covariate excluded from adjustment, with no shared unmeasured confounder) |
| power cells (mutation and design) | placebo: a source mutation that refits with the original treatment column, and an in-sample overfit outcome regression where the family allows one; subset: a source mutation that halves the reported SE, and one that doubles it (lower tail); negative control: a law with a shared unmeasured confounder of declared strength |
| pass criterion | size: the 99% Clopper-Pearson upper limit of the rejection rate at most `alpha + 0.02` at `alpha = 0.05`. Power: the 99% lower limit at least 0.80 against each declared defect |
| sizing | trials per null cell from the binomial pass probability under perfect calibration (at least 0.95, the arm-pooled predictive rule in memory), not copied from a sibling. Indicative: 2,000 trials puts the 99% upper limit at about `alpha + 0.013` when the true size is `alpha`. Power cells at 400 to 800 trials |
| refits per trial | the default `R` of each rule (placebo 20, subset 20 after Part A; the defaults change in Part A to make `sqrt(R) zbar` and `chi²_{R-1}` usable) |
| controls | every power cell is the control of its null cell: the mutation must fail the rule (CLAUDE.md nonzero witness) |
| red reading | declared before each run, per AGENT-BRIEF "Reading a red calibration row" |

### 8.3 Budget (indicative; each declaration recomputes it)

One trial costs `1 + R_placebo + R_subset` fits = 41 fits. A null cell at 2,000 trials is 82,000
fits. With the families' registered learners, a point fit costs about 0.05 to 2 s and a
longitudinal fit about 1 to 20 s. Order of magnitude: Part B about 50 to 150 CPU-hours, Part C
about 300 to 900 CPU-hours across the six longitudinal methods and their survival, competing and
repeated variants. Runs go to Sonnet runner threads (cloud, Python only), with chunked
checkpoints, per Eric's study-runner rule. The local queue stays paused.

### 8.4 Calibrations excluded on cost

| family configuration | why infeasible | consequence |
| --- | --- | --- |
| fits whose inference is the full-refit bootstrap (X39 BCa, `full_refit_bootstrap`) | one fit is about 500 refits, so one trial is about 20,000 refits and a 2,000-trial cell is about 4·10⁷ refits | placebo and subset stay descriptive on those fits; the other instruments run |
| `ParametricGFormula` at its default Monte Carlo size, if its fit time exceeds 60 s on the study law | 82,000 fits per cell | decided in Part C's declaration from a timing probe; the default is to calibrate at a declared smaller Monte Carlo size and state it in the scope |

## 9. Exclusions (calculation unknown)

| instrument and fit | missing calculation | owner after X82 | research task |
| --- | --- | --- | --- |
| E-value of an ATT or ATC on a binomial outcome | a bound for the causal RR among the treated | F34 | R3 |
| E-value of a regime, policy or incremental contrast, point or longitudinal | a mapping of a regime contrast to the bounding factor | F34, F16 (c) | R3 |
| omitted-variable bound on a longitudinal fit | a per-period latent law that identifies the bias of a sequential g-formula target | F16 (c) | R3 |
| sample longitudinal sensitivity bounds and their intervals | Tan (2025) leaves sample estimation open | F16 (a), (b) | R3 |
| simulated common cause with censoring, post-treatment covariates, treatment-reading later nodes, time-varying latents | the identification arguments F13 lists | F13 | R3 |
| simulated common cause and E-value with missing outcomes or an intermediate beyond X47 | F12, F15 | F12, F15 | - |
| anything on a learned-rule value except the frozen-rule replay | the target is data-adaptive | F27 | - |
| omitted-variable bound on the `ipsi` axis, point or longitudinal | the mechanism is part of the estimand | stays refused | - |
| longitudinal censoring tilt | a sample estimator of a tilt of the censoring process under a regimen | new F-row in Part A | R3 |
| linear partial-R² analysis (DoWhy `linear-partial-R2`) | bounds an OLS coefficient; no OLS estimator ships | not filed | - |
| Rosenbaum bounds | matched designs | not filed | - |
| graph refuter | tests a DAG; no graph object | not filed, pending Q3 | - |

## 10. Research brief (for the local research RC session, never for Eric)

Each item names what the plan needs. Report published (DOI) locators that were read.

| id | question | candidate sources to check |
| --- | --- | --- |
| R1 | Is the permutation distribution of a studentized asymptotically linear (not just difference-in-means) statistic asymptotically standard normal? Under which conditions? | Chung and Romano (2013, *Annals of Statistics*) on studentized permutation tests; Hoeffding's combinatorial CLT; any result for permutation tests of TMLE or AIPW |
| R2 | Is the nonparametric bootstrap valid for cross-fitted TMLE or DML with data-adaptive learners, and what happens with duplicated units across folds? | any published result; else state "no result found" |
| R3 | Longitudinal sensitivity: an E-value or bounding factor for static regime contrasts; a regime-contrast mapping; an OVB for sequential g-formula targets; a sample estimator for longitudinal Γ bounds; a censoring tilt for LTMLE | Tan (2025), arXiv:2308.15725; Bonvini, Kennedy, Ventura and Wasserman, arXiv:2210.04681 (published version); Scharfstein et al. on informative dropout; any 2023 to 2026 work on time-varying E-values or OVB |
| R4 | Marginal sensitivity model: sharp bounds and an estimator with valid intervals for arm means and ATE | Tan (2006, *JASA*); Zhao, Small and Bhattacharya (2019, *JRSS-B*); Dorn and Guo (2023, *JASA*); Dorn, Guo and Kallus (published version) |
| R5 | Plasmode and synthetic validation precedents for a generated-history process | Franklin et al. (2014); Schuler et al. (2017) synth-validation; Neal et al. RealCause; Parikh et al. Credence |
| R6 | DoWhy's own statement of what each refuter's significance test claims | Sharma and Kiciman (2020); the DoWhy docs at the pinned commit |

## 11. Comparators per part

| part | comparator | kind | blocks? |
| --- | --- | --- | --- |
| A, C | DoWhy 2116d5c perturbation constructions (permute, random placebo, noise column, subset draw, bootstrap draw, dummy outcome) | matching implementation of the perturbation only | no |
| G | R `EValue` (version pinned at Part G) | matching implementation of the conversions | no |
| H | the authors' code of R4, if published | matching implementation | no |

## 12. Questions for Eric (answered 2026-10-21 23:42Z: "this blocks beta and should be prioritized; agree with all the calls you made")

Decision: the whole row (parts A to I) blocks the beta and is prioritized, ahead of X68/X69. Q2 to Q4 take the defaults below. Part I still waits for X21 to merge.

| id | question | default |
| --- | --- | --- |
| Q1 | Does this row block the beta? | answered: the whole row blocks the beta and is prioritized |
| Q2 | Do today's refute verdicts go descriptive now? | yes, in Part A; verdicts return per family as Part B and C studies pass |
| Q3 | Which instruments beyond DoWhy? | add Γ bounds (H), pre-treatment negative controls (C), plasmode (E); exclude the graph refuter and Rosenbaum bounds; OverRule after beta |
| Q4 | Fold the known-calculation parts of X9, X11 (o), X47, X48, X49, X50 (e), X51 (f), X65, X67, X74 (a) into X82? | yes |

## 13. Open questions for the plan review

1. Is the `zbar` rule (5.1) the right statistic, or should the placebo read the share of permuted
   intervals that cover the null? `zbar` uses every draw's information; the share is easier to read
   but has lower power.
2. Should `subset` read both tails, or only the upper tail? The lower tail reads an SE that is too
   large, which is a defect too, but fold noise pushes the upper tail first.
3. Default `R` of 20 for placebo and subset: is the cost acceptable for a user call
   (`run_all(include_refits=True)` would run 41 fits)? The alternative keeps 5 and calibrates at 5,
   with less power.
4. Is the pre-treatment negative-control outcome's adjustment exclusion enough, or must the code
   also refuse a control that is a deterministic function of the adjustment set?
5. Part G's DR-TMLE and C-TMLE bounds rest on an assumption the fit does not make. Is a named
   assumption in the report enough, or should those stay excluded?
6. Is the MSM placebo refusal with modifier terms (5.1) right, or is the null computable as a
   projection of an estimable function of `V`, which would make it a two-estimate comparison?
