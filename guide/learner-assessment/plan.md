# X130 Learner-assessment tools: plan

Rev 32, 2026-11-30

Code is cited at cleverly-tmle main `69f2ff1e` (merge of #921). Sources are in `sources.md`
(cloud reads) and `sources-local.md` (local reads, plans #1089). Two requested sources could not
be read anywhere; the plan designs around them and says where.

Eric chose Path B with B2 for X129 (`guide/decisions.md`, 2026-11-29), and decided on 2026-11-30
(`guide/decisions.md`, the 2026-11-30 line) that the library does not track nuisance estimators at all: no
support row, study, label rule or failure list certifies, pins or singles out a learner class, the
default library included, and a measured learner failure is information in docs, not a tracked
item. Only theory conditions and parts of an estimator itself stay tracked. So no support row or study
certifies a nuisance learner. Users pick their own learners, and the library gives them tools to
judge those learners on their own data or on a synthetic or semi-synthetic copy of it. Eric added:
consider what tools users need to assess validity adequately, and run them on the user's data or
on a synthetic or semi-synthetic copy. This row builds those tools. The X129 assessment, section 4,
is its scope; this plan settles the design forks it left open. Estimators stay TMLE: the tools
assess the user's TMLE fit, and add no estimator.

**Principles (Eric, 2026-11-30).** The plan and every doc it touches are framed by three
principles, in this order:

1. **Bring your own nuisance estimator.** The user picks the learners; the library does not rank,
   certify or default-select them for adequacy.
2. **Own the validation of your nuisance estimator.** Whether a learner is adequate for this data
   and target is the user's judgment, made with evidence on their own data.
3. **The library provides the tools for that validation.** This row is the third principle: each
   tool reads the user's own pipeline, says what it can and cannot show, and never prints a verdict
   that a learner is adequate.

**Rev 27: the learned plasmode leaves Part A (Eric, 2026-11-30, decision card).** This paragraph
governs wherever the text below disagrees with it. Eric chose "Withdraw it from Part A now" after
the L2 P-mis pilot (project files `x130/l2-pmis-pilot/`, 8 samples at `n = 1000` and 4 at
`n = 4000`, both generators at 400 draws). The pilot did not show a tool that detects P-mis too
rarely; it showed a tool that reads P-mis as adequate on the binary-outcome law (review 20, M1):

| `n` | P-mis truth (direct simulation) | generator | mean bias reading | mean SE ratio reading | mean coverage reading |
| --- | --- | --- | --- | --- | --- |
| 1000 | bias +0.68 SD, coverage 0.872 | smooth | -0.07 | 1.02 | 0.947 |
| 1000 | | rough | -0.02 | 1.04 | 0.952 |
| 4000 | bias +1.19 SD | smooth | -0.04 | 0.99 | 0.943 |
| 4000 | | rough | +0.20 | 1.04 | 0.949 |

The one confident fail at `n = 1000` was a negative bias, the wrong sign, so it reads as a false
alarm rather than a detection. The one confident fail at `n = 4000` (seed 302, rough generator,
bias +0.38, interval 0.28 to 0.48) has the right sign, and with the rough mean of +0.20 it is the
pilot's only sign of detection. The likely cause, not yet tested: from 1000 binary outcomes both
generators learn a smoother outcome law than the true one and lose much of the structure P-mis
misses, so P-mis is close to correct on the law it is read against. Cell 1's
separation rule could not hold on L2 (review 20 puts its level part at about 0.0001), and a tool
that marks a broken pipeline as fine is worse than one that is only underpowered.

So, from rev 27:

- **Part A ships** the subsample ladder and `result.diagnostics.learners()` with calibration, the
  overfit gap, drift, the swaps and the opt-in subsample check, on point fits of an arm-coded
  treatment. A continuous dose, alone or as a component of a vector treatment, is refused with
  the X130 gap until Part B (rev 28: CI found the vector fit and its scalar reading drawing
  different share subsamples, and the plan scopes Part A to binary or categorical arms). `LearnedLaw`, `Generator`,
  `FrozenLearnedLaw`, `LawTruth`, `RealismTest`, the `learned_plasmode` test and the `plasmode`
  check of `learners()` are removed from the Part A PR (cleverly-tmle #950, commit 4959e7ad); the
  last head that held them is 283903c6.
- **Part A's study** is cells 2 and 3 on L1 at `n = 1000`, plus P-slow's direct simulation on L1
  at `n = 1000` and `n = 4000`, which cell 3's data sets and P-slow's entry (i) need (rev 28,
  review 21 M1). Cell 1, law L2, P-mem, the generators and the smoothed-law truths served cell 1
  only; `n = 4000` stays in Part A for P-slow's entry alone. Phase 0 ran every other pipeline's
  direct simulation, and Part A runs P-slow's first.
- **Part A3 (new)** is the redesign of the learned plasmode. Section 2.1, cell 1 and the L2 and
  P-mem text are kept unedited below as A3's record, each marked so; they are not Part A's design.
  A3 opens with a plan revision and review of its own, and starts from this pilot: a design must
  keep the pipeline's error on the generated law, and must pass a pilot that separates an adequate
  from a misspecified pipeline on each declared law before any study is declared.
- Parts B, C and D drop their learned-law pieces until A3 lands, and keep the other tools.
- Review 20's findings on cell 1 (M1, m1 to m4, N1 to N3, N5) are moot for Part A; their
  remediation table says so. N4, the `witness()` left in the study code, is fixed when the study
  code is rewritten for cells 2 and 3.

**Rev 31: P-slow's tuning reported, and drift ships as a reading (2026-11-30).** The Part A
pilot (project files `x130/partA-pilot/`, one data set per pipeline at `n = 1000`) timed the
tools: drift 2.5 to 44 s per data set, the ladder 10 to 140 s, P-slow's direct simulation 0.08 s
per fit at `n = 1000` and 0.33 s at `n = 4000`, so Part A's study costs about 16 CPU-h. P-slow's
tuning then ran the shipped drift tool on its 200 tuning data sets (seeds 610000 to 610199) at
every `b` of the declared grid (`x130/partA-tuning/`):

| b | k at n = 1000 | flagged of 200 (tau 0.1) | flags on the negative side | mean signed Delta(1/2) (95% CI) | between-set SD |
| --- | --- | --- | --- | --- | --- |
| 0.2 | 4 | 122 | 33 | +0.216 (+0.148, +0.285) | 0.492 |
| 0.23 | 5 | 137 | 40 | +0.187 (+0.122, +0.252) | 0.469 |
| 0.26 | 6 | 132 | 40 | +0.168 (+0.102, +0.234) | 0.475 |
| 0.29 | 7 | 132 | 46 | +0.132 (+0.068, +0.196) | 0.456 |
| 0.32 | 9 | 127 | 44 | +0.147 (+0.086, +0.207) | 0.434 |
| 0.35 | 11 | 126 | 44 | +0.139 (+0.079, +0.200) | 0.435 |
| 0.38 | 14 | 126 | 38 | +0.146 (+0.087, +0.204) | 0.420 |
| 0.41 | 17 | 121 | 38 | +0.162 (+0.106, +0.219) | 0.407 |
| 0.44 | 21 | 125 | 25 | +0.221 (+0.165, +0.276) | 0.397 |
| 0.47 | 26 | 133 | 23 | +0.286 (+0.232, +0.339) | 0.386 |
| 0.5 | 32 | 150 | 10 | +0.400 (+0.349, +0.452) | 0.370 |
No admissible `b` reaches 174 of 200, even before `tau` rises for P-ok, so P-slow leaves cell 3's
rules and the fallback Eric chose applies: drift ships as a reading. cleverly-tmle #950 carries the
change (commit 8a471a4d): `LearnerCheck.flagged` is `None` for drift, the reading has no
"Flagged" or "Not flagged" clause, `would_show` gives no verdict, `DRIFT_FLAG_TAU` is renamed
`DRIFT_TAU` (the reference threshold the reading names), and `nuisance-learners.md`'s drift row
reads "none; a reading". Wherever section 2.3 or cell 3 below says "flag", read "the interval
lies beyond `tau`", a description that gates nothing.

For the study run P-slow keeps the starting value `b = 0.3` (`SLOW_B`): no `b` qualified, so none
is preferred, and the start is what reviews 13 and 14 read. Cell 3's counts at `tau` are printed
for P-slow and P-ok; the rules still read are P-mis's blind-spot sentence and the slope rule on
the tuning sets (the tool's `Delta(1/2)` against the study code's, with its negated mutation
control). Entry (i) and (ii) are printed from P-slow's direct simulation and tuning set.

Study code (cleverly-tmle commit 466c61ba, not registered or run): `tests/studies/learner_assessment_point.py`
(the `StudyRecord`, seeds and one data set of each family), `learner_assessment_point_properties.py`
(the four property families `learner_ladder`, `learner_drift`, `learner_drift_tuning`,
`learner_slow_status`, and `summarize_properties`), `_learner_assessment_rules.py` (the rules,
cell 1's removed) and `_learner_assessment_cells.py` (`study_delta`, the study code's own
`Delta(1/2)` through `_TrainingShare` and the public fitting path; its share-1 refit reproduces
the base estimate exactly). `tests/unit/test_learner_assessment_point_design.py` checks the
counts, the budget table, the seeds, each rule with a failing witness and the summary on
synthetic rows. Next: the design review, a property smoke (`tests/canonical/property_smoke.py`),
a `regenerate.py` under `tests/canonical/learner_assessment_point/`, the runner brief, and
registration (registry, descriptions, evidence page).

**Rev 32: the study's rules after its design reviews (2026-11-30, `study-review.md`,
`study-review-2.md`).** This paragraph governs cell 2's and cell 3's rules wherever rev 31 or the
text below differs. The primary phase is P-ok's ATE on 1,000 draws. Separation counts upward
rejections only (`rho > 1` and the test rejects). The slope rule is the within-pipeline slope of
the tool's `Delta(1/2)` on the study code's over the 400 tuning data sets (both demeaned by
pipeline, an HC1 standard error on `N - G - 1` degrees of freedom), whose 95% interval must lie
above 0; its mutation control replaces the negation: the rule may pass at most 10% of 200
within-pipeline permutations of the tool's readings. P-mis's blind-spot row is a recorded
declaration check (the tool sets the sentence on every path; a unit test pins it), not a rule.
The gated rows' failure accounting is declared as not accountable, reading every cell each rule
uses (`FAILURE_BOUND = 0`). Seeds carry a stream label, so a smoke never fits a declared data
set. If P-slow fails entry (i) or (ii), that is printed and its readings are described as those
of a pipeline of unestablished status. The smoke (scale 0.01, `x130/partA-smoke/`) ran end to
end; re-review 2 projects about 21.5 CPU-h. Brief: `runner-brief-partA.md` (cleverly-tmle
`5a646ef0`). Registration (registry, descriptions, evidence page, grid row, registry test, the
one-lost-key test and `NOT_ACCOUNTABLE_CLAUSES`) follows the run.

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| [1] Schuler et al. 2017, synth-validation (arXiv v1) | sec. 3.1, eqs. 4 to 7, sec. 3.1.1, 3.2, 6.1.1 | data-anchored laws with a set effect; residual bootstrap noise; generator class biases the selection |
| [2] Athey, Imbens, Metzger, Munro (arXiv v3; *J. Econometrics* 240(2) 2024, published numbering not verified, cite arXiv v3) | sec. 2.1, 2.6, 3.1, 3.3, 5 | critique of homoscedastic residual noise; population truth from a large draw; robustness across generators |
| [3] Neal, Huang, Raghupathi 2020, RealCause (arXiv v2) | sec. 4 (architecture, knobs), sec. 5, Tables 1 to 2 | per-arm outcome heads; overlap and effect knobs; two-sample tests of realism, with a weak baseline to show power |
| [4] Parikh et al. 2022, Credence (PMLR 162) | sec. 2.1 eq. 1, 2.2, 3, 4 | user-set CATE `f(x)`; a suite of laws rather than one |
| [5] Cai and van der Laan 2020 (arXiv v2) | abstract, sec. 1 | the refit bootstrap of a TMLE has a theorem for HAL, a Donsker class, and none for a general learner |
| [6] Lopez-Paz and Oquab 2017, C2ST (ICLR; arXiv v4) | sec. 3, 3.1 (p. 3), Thm. 1 | classifier two-sample test on one train/test split; held-out accuracy is `N(1/2, 1/(4 n_te))` under the null |
| [7] Politis and Romano 1994, *Ann. Statist.* 22(4) (published) | Thm. 2.1 pp. 2033-2034, Remark 2.1 p. 2035, Cor. 2.1 p. 2037, sec. 2.4 | subsampling is valid given a limit law at a known rate with `b -> inf`, `b/n -> 0`; `b` of order `n` does not work in general; random subsamples suffice |
| [8] Bertail, Politis, Romano 1999 | not read (closed) | not used: the ladder computes no rate estimate |
| [9] De Angelis and Young 1992, *Int. Statist. Rev.* 60(1) (published); Silverman and Young 1987 and Silverman 1986 not read | sec. 2 eq. 2.4 to 2.5 pp. 46-48, sec. 3 p. 49 | smoothing a bootstrap gains only at second order for smooth functionals; not a source for this plan's reason to smooth, which is stated as the plan's own (section 2.1) |
| [10] Gneiting, Balabdaoui, Raftery 2007, *JRSSB* 69(2) (published) | Def. 1(a), sec. 3.1, Thm. 2 | the PIT is uniform iff the forecast is probabilistically calibrated; uniformity is necessary, not sufficient; checked on held-out rows (Part B) |
| [11] Franklin et al. 2014, *CSDA* 72 (author manuscript, PMC3935334) | sec. 2 to 2.6, 4 | the plasmode keeps covariates and exposure, simulates outcomes with a set effect; conclusions are specific to the source cohort |

## 1. Scope

### What a user can and cannot learn about a learner

The interval of a TMLE fit is valid when the nuisance fits meet the rate condition (a product of
`L2` errors of order `o_P(n^{-1/2})`) and, for an in-sample fit, a Donsker condition. Neither can
be verified from one data set: both are statements about repeated sampling from an unknown law.
What one data set can support is evidence of three kinds, and the tools are organized by them.

1. **Simulation from a law like the data** (tool 1; withdrawn from Part A in rev 27, A3's
   record). Coverage, bias and the standard-error ratio
   are repeated-sampling properties, so the only way to measure them for the user's pipeline is to
   draw many data sets from a law that resembles the user's, with a known truth. The reading
   transfers to the real law only as far as the generated law resembles it, which is why the tool
   runs two generators of different smoothness, prints a realism check, and states the limit in
   every report. It is also the only tool that can see a nuisance that converges to the wrong
   function, and it may understate that bias: a misspecified pipeline can read much less biased
   on a learned law than on the real one (section 5, cell 1).
2. **Resampling the data itself** (tools 2 and 3). Subsampling measures the actual variability of
   the whole pipeline, nuisance fitting included, against the reported standard error. Shrinking
   the nuisances' training data measures how far the estimate moves as nuisance quality changes:
   the part of the second-order remainder that still shrinks with more data. It is blind to the
   part that does not shrink, an inconsistent nuisance, and says so.
3. **Single-fit diagnostics** (tools 4 to 6). Calibration, the in-sample against cross-fitted gap
   and learner swaps. They detect some failures and certify nothing.

### What ships

The row ships in four parts, one cleverly-tmle PR each, in order. Each part merges only after its
Python studies pass and are committed (project rule). Rev 27 withdrew the learned plasmode from
Part A (the paragraph under the principles), so the cell 1 exception declared here before is
A3's record.

**Part A, point treatment, binary or categorical arms** (PR 1). For fits of the `point` result
family (`TMLE` and its presets, `CTMLE`, `DRTMLE`, with the per-method answers of section 6;
TMLE estimators only, `guide/decisions.md` 2026-11-30, so `AdaptiveIPTW` is refused):

Items 1 and 2 and the plasmode check are withdrawn in rev 27 and are A3's record; Part A ships
items 3 and 4 without them.

1. `LearnedLaw` and `Generator`, a public semi-synthetic law learned from the data
   (section 2.1). `LearnedLaw(...).fit(result)` returns a frozen `FrozenLearnedLaw` with
   `draw(n, seed) -> CausalData`, `truth(estimand) -> LawTruth` (value and Monte Carlo variance)
   and `as_dgp(estimand)`, a `(n, seed) -> (frame, truth)` callable that `CoverageStudy`
   (`validation/simulation.py:679`) accepts. So a user can take the copy away: run their own
   analysis, a second estimator, or `learners()` on a drawn copy, with a known truth.
2. `refute(..., tests=("learned_plasmode",), learned_law=LearnedLaw(...))`: the user's stored
   pipeline refit on draws of that law, with bias, SE ratio and coverage per generator, and the
   realism check (section 2.1).
3. `refute(..., tests=("subset",), subset_fraction=(0.7, 0.1))`: the existing subset test takes a
   ladder of fractions and reports the scatter ratio at each, with its interval (section 2.2).
4. `result.diagnostics.learners(...)`: one call that runs the cheap checks, plans the costly ones
   and, when asked, runs them (section 2.6). It holds:
   - **training-size drift** (section 2.3);
   - **overfit gap** (section 2.4);
   - **outcome calibration** (section 2.5.1), extending `nuisance_models()` to a tested slope for
     continuous and bounded outcome regressions;
   - **learner swaps** (section 2.5.3);
   - the plasmode and subsample checks of items 2 and 3, opt-in, with `planned_refits` counts.

**Part A3, the learned plasmode redesign** (rev 27). Items 1 and 2 above and the `plasmode` check
of `learners()`, redesigned so that a misspecified pipeline keeps its error on the generated law.
Its own plan revision and review, then a separating pilot, then its study. Parts B to D add their
learned-law pieces only after it.

**Part B, continuous treatments, observation processes and clusters** (PR 2). The learned law
gains a conditional-density generator for a continuous dose (modified treatment policies and
point shifts), the frozen observation models of the existing plasmode (missing outcome, missing
treatment, intermediate), and clustered resampling with a learned random intercept; the
calibration check gains the probability integral transform of a fitted dose density [10] and the
balance check of a density ratio (section 2.5.2). Part B also lifts Part A's continuous-dose
refusal (rev 28), so `learners()` and the ladder run on a dose with these checks. Part B's design is stated here at the level of
its laws and readings; it gets a plan revision with its own review before its implementation
starts, because its density generator is a design fork of its own.

**Part C, longitudinal** (PR 3). `LongitudinalPlasmodeLaw`
(`src/cleverly/validation/_longitudinal_plasmode.py:106`) gains learned node models, and
`learners()` runs per node on `LTMLE` (its survival variants included), `SDR` and `IPSI` fits
(review 7, N2). Same rule: a plan revision and review before
implementation.

**Part D, the remaining result families** (PR 4): `augmented_trial`,
`effect_modification`, `continuous_survival`, `continuous_longitudinal` and `dose_response`, the
remaining families of `ASSESSMENT_CAPABILITIES` (`tests/unit/test_assessment_contract.py:272-281`),
and `mediation` (`MediationTMLE`, row X5), a TMLE under the 2026-11-30 decision. If X5 merges
before Part A, Part A adds its `learners` row refused `IMPLEMENTATION_GAP` X130 until Part D; if
after, X5's capability rows include that `learners` row, as the contract test requires every
family to declare it.
Each needs its own law builder for the learned plasmode and its own refit hook for drift, gap and
swaps; the scalar `subset` runs wherever it does today, and each part adds the ladder with its
own tests. Coordinator decision 2026-11-29:
these stay in this row rather than a new roadmap item, because Path B leaves users of every family
needing the tools. Part D gets a plan revision and review before implementation, and a family whose
law has no standard construction is refused there with its reason.

### What is refused, with text

- On a non-TMLE fit, from Part A on: `AdaptiveIPTW`, the SNMM (`structural`),
  `SequentialGComputation`, `SequentialIPW` and `ParametricGFormula`. `API_REDIRECTION`
  (`guide/decisions.md`, 2026-11-30, applying the 2026-11-14 line), built as a `Refusal` whose
  condition is "the learner tools cover TMLE estimators only" and whose alternative names the
  method's TMLE counterpart (`TMLE` for `AdaptiveIPTW`; `LTMLE`, `SDR` or `IPSI` for the sequential
  methods and the g-formula; `LTMLE` or `SDR` for the SNMM's static levels and contrasts, as the
  SNMM's own refusals already redirect, review 7 m1). It refuses `learners()` and the tuple
  `subset_fraction`; the scalar `subset` test keeps running where it runs today. Only the
  `learners` capability row carries the redirect: the `refute` row stays open, and the tuple
  `subset_fraction` is refused when `refute` is called, by the request rule
  `_refuse_learner_tools` (review 7, N1). The `learners` row carries the reason, copied as `OPERATION_REFUSALS` is at
  `assessment.py:1416`, not `_method_gated`'s `INVALID_DECLARATION` (review 6, M1, m1, N5). The EP
  learner of `effect_modification` is assigned in Part D's plan, which states whether it is a TMLE
  under the decision.
- In Part A, on a continuous dose, alone or as a component of a vector treatment (rev 28):
  `learners()` and the tuple `subset_fraction` refuse with `IMPLEMENTATION_GAP`, roadmap X130, text
  "<request> refuses a fit with a continuous dose: the learner tools for a continuous dose are Part B of X130"; the `learners` capability row
  carries the same record. A dose's mechanism is a density or a ratio, whose checks are Part B's.
- On an `LTMLE`, `SDR` or `IPSI` fit (its survival variants included) before Part C, and on a Part D family before Part D: `IMPLEMENTATION_GAP`,
  roadmap X130, text "the learner tools for <family> are Part <C or D> of X130". Each part removes
  its refusals.
- The bullets on `learned_plasmode` and `LearnedLaw` below are A3's record (rev 27); Part A ships
  none of them, and `refute` rejects `learned_plasmode` as an unknown test.
- `learned_plasmode` and `LearnedLaw.fit` on a weighted fit: `IMPLEMENTATION_GAP`, roadmap X82, the
  reason of the existing plasmode (`refute.py:2200-2201`): "rows drawn from the unweighted
  empirical law that keep their weights describe a mixed law." A learned law does not change it.
- (A3's record.) In Part A, on a continuous treatment, an observation process or a clustered fit:
  `IMPLEMENTATION_GAP`, roadmap X130, text "the learned law for <this structure> is Part B of X130;
  until it ships, the declared-process plasmode (`tests=("plasmode",)`) runs on this fit." Part B
  removes these.
- With smoothed covariates, a known treatment mechanism that varies with a continuous covariate,
  and a `known_score` ATT or ATC with such a mechanism: `INVALID_DECLARATION`, text "a known
  mechanism is recorded per row of the data, and a smoothed covariate is a new point where that
  row's probability is not the mechanism; declare `covariates="empirical"`, where the known
  mechanism holds exactly." A known mechanism that is constant, or a function of discrete columns
  only, is carried (section 2.1).
- With smoothed covariates, a target whose per-row law cannot be evaluated at a new covariate
  value (a regime or a stochastic intervention given as a per-row array rather than a function of
  `W`, or a policy built from frame columns that are not covariates): `INVALID_DECLARATION`, text
  "this target is defined row by row on the fitted data, so it has no value at a smoothed
  covariate; declare `covariates="empirical"`, where the target is the exact finite sum over the
  rows." The list of such targets is built from the target builders in section 2.1 and pinned by a
  test.
- `LearnedLaw(effect=...)` on a categorical treatment without one function per non-reference arm:
  `INVALID_DECLARATION`, "an effect function must be given for each non-reference arm".
- A generator whose learner cannot predict probabilities for a binary node: `INVALID_DECLARATION`.

### Out of scope

- Learner certification of any kind (Eric's decision). No tool prints a verdict that a learner is
  adequate.
- Unmeasured confounding in the generated law (Credence's `g` [4] sec. 2.1). The sensitivity
  facade covers omitted confounding; a learned law with injected confounding is a different
  question.
- The X129 Path B relabeling, the B2 Donsker marker and the learner-contract guard. The X129 thread
  plans those. This row reads the Donsker marker once it exists (section 2.4) and does not depend
  on it before then.
- An n-out-of-n refit bootstrap SE (section 2.2 gives the reason).
- A per-nuisance learning curve with a fitted rate and a product-of-exponents flag (X129 sec. 4
  item 3). Narrowed deliberately: successive differences of a learner's predictions measure how
  fast it settles, not how close it settles to the truth, so a fitted exponent would invite exactly
  the certification Path B removes. The drift reading (section 2.3) keeps what is measurable.

## 2. Theory

None of the tools is an estimator, so there is no new influence curve and the linear-remainder
check does not apply. Each tool's statistic, its reference and the condition under which the
reference holds are stated instead.

### 2.1 The learned law and the learned plasmode (withdrawn from Part A; A3's record)

Rev 27 withdrew this tool from Part A (the paragraph under the principles). The section is kept as
it stood in rev 26, as the starting point of A3's redesign; nothing in it is Part A's design.

**Law.** From the fitted data `O_i = (W_i, A_i, Y_i)`, `i = 1..n`, and a generator `G = (q, e)` (an
outcome model `q` and a treatment learner `e`), freeze a law `P~` once:

- **Covariates.** By default `W~` is drawn from a smoothed empirical law. Columns are split by
  type: a column with at most 20 distinct values, or one the data declares categorical, is
  discrete; the rest are continuous. Let a cell be one combination of the discrete columns. A draw
  picks a row `i` uniformly and keeps its discrete columns. Its continuous part `x_i` becomes
  `xbar_c + (x_i - xbar_c + h L z) / sqrt(1 + h^2)`, `z ~ N(0, I)`, where `c` is row `i`'s cell,
  `xbar_c` the cell mean, and `L L' = Sigma` the within-cell covariance pooled across cells. Cells
  with fewer than `2(d_c + 1)` rows (`d_c` the number of continuous columns) are merged for the
  centring into one remainder cell with its own mean. Centring within the cell keeps the dependence
  between discrete and continuous covariates. Before reflection and atoms, the continuous columns
  keep each cell's mean, and their within-cell covariance becomes `(S_c + h^2 Sigma)/(1 + h^2)`,
  which equals `S_c` when the cell covariances are equal. That is this plan's derivation; the usual
  citation, Silverman (1986, sec. 6.4.1), was not read, so the docs cite the derivation.
  - **Atoms.** A value of a continuous column that holds an atom (one value on at least 5% of
    rows, such as zero earnings) keeps the atom: a draw whose source value is the atom is not
    jittered in that column.
  - **Range.** Jittered values are reflected into the column's observed range.
  - **Bandwidth.** The jitter exists to remove the near-copies a bootstrap makes (the reason
    below), so `h` is chosen on the quantity that reason names. In one smoothed draw of `n` (fixed
    seed), call a drawn unit's nearest drawn neighbour (Mahalanobis metric of `Sigma`, continuous
    part, same cell) a *sibling* when both came from the same source row. The sibling share is
    0.63 at `h = 0` and falls with `h`. `h` is the smallest value at which the sibling share is at
    most `epsilon = 0.10`, a declared constant, found by bisection on `[0, 2 h_Scott]`
    (`h_Scott = n^{-1/(d_c+4)}`). The upper end is twice Scott's because the sibling is sought
    within a cell, and cells of `n/4` rows (two binary covariates, as in the study's L1) need about
    1.12 to 1.28 `h_Scott` at `n = 1000` and about 1.0 at `n = 4000` to reach 0.10 (review 4, M1;
    review 5). If the share at `2 h_Scott` is still above `epsilon`, `h = 2 h_Scott` and the report
    says the near-copies were not reduced to `epsilon`. That cap almost never binds (share at it at
    most 0.056 up to 30 continuous covariates with four cells, review 5 m2). The cost that does
    arise is realism: the construction keeps each cell's mean (and its covariance when the cell covariances are equal, above; review 7, N3), but a jitter share
    `h^2/(1 + h^2)` of each point's within-cell deviation is Gaussian noise, which blurs the
    covariate law's shape (skew, clusters, edges). The report prints that share, the two-sample
    test on `W` reads the blur, and the docs say so (review 6, m2). The report prints `h`,
    `h/h_Scott` and the sibling share at `h`. Review 3 (M1) showed that matching median
    nearest-neighbour distances, rev 3's rule, is set by seed noise on Gaussian-like data and stops
    early on skewed data, so it is not used.
  - **Reason.** Under a plain bootstrap, a draw of `n` from `n` points holds each point a
    Binomial(`n`, `1/n`) number of times. About 26% of the source points (`1 - 2e^{-1}`) are drawn
    at least twice, so about 63% of the drawn units (`1 - e^{-1}`) share their exact covariates
    with another drawn unit, and 55% have a copy in a different one of 5 folds (review 2, m1). Under cross-fitting those copies can land in
    different folds. A learner that memorizes (a deep forest, nearest neighbours) then predicts a
    held-out unit from its own copy's outcome, with an accuracy the real data would not give it. A
    continuous covariate law has no exact copies. This is the plan's own reason. The smoothing
    literature studies a different gain, the accuracy of a bootstrap functional, which is second
    order for smooth functionals [9]. The study tests the reason directly (section 5, cell 1's
    control). `covariates="empirical"` keeps the plain bootstrap as a declared option, and a
    callable `(n, rng) -> frame` lets a user supply any sampler, such as a GAN or a flow trained
    elsewhere [2].
- **Treatment.** `e` is fitted on `(W_i, A_i)` and frozen. `g~(a | w)` is its prediction, clipped
  to the fit's `g` bounds, or to `PLASMODE_G_BOUNDS` (`_point_generated.py:22`) when the fit
  records none, with the categorical floor-and-renormalize rule of `PlasmodeLaw.fit`
  (`_point_generated.py:932-945`). An overlap knob `overlap = kappa > 0` replaces `logit g~` by
  `kappa logit g~` before the clip (binary), or the multinomial logits likewise. [3] sec. 4 uses a
  linear interpolation toward the deterministic arm. The logit scale keeps every probability inside
  (0, 1) before the clip, so the clip rather than the knob sets the floor.
  - **Known mechanism.** A fit with a declared known mechanism draws `A~` from it, as the existing
    plasmode does (`_point_generated.py:1129-1138`), and each refit carries it. Under
    `covariates="empirical"` the mechanism is the source row's. With smoothing, a mechanism that is
    constant, or a function of the discrete columns only, is carried per source row. Any other
    known mechanism is refused (section 1). The `known_score` ATT and ATC follow the same rule,
    since `held_weights` reads the mechanism (`_point_generated.py:731-745`).
- **Outcome mean.** `q` is fitted per arm, on the rows of that arm, as in RealCause's per-arm heads
  [3] sec. 4, because a pooled fit with `A` as one feature among many can shrink the effect toward
  zero. `m~(a, w)` is the frozen prediction. A user can pass a callable `m(a, W) -> array` as the
  outcome model instead (X129 sec. 4 item 1). Its residual pool then uses the callable's residuals
  on the fit's rows. Those are out of sample only if the callable was not fit on these rows; if it
  was, they shrink the noise. The report says so beside the per-arm ratio of generated to real
  `Var(Y | A)`, which shows the shrinkage, and `LearnedLaw(residuals=...)` accepts a user's own
  out-of-sample residual vector.
  - **Effect knob.** It replaces the contrast. For a binary arm, `m~(1, w) = m~(0, w) + f(w)`, on
    the identity scale for a continuous or bounded outcome and on the logit scale for a binary one,
    with `f` a constant or a callable of `W`. [1] eq. 4 sets the ATE and [4] sec. 2.1 sets the
    CATE; this knob does the second, which contains the first.
- **Noise.** A binary outcome is `Y~ ~ Bernoulli(m~(A~, W~))`, with `m~` clipped to
  `[1e-6, 1 - 1e-6]`, and the truth uses the same clipped `m~`. A continuous outcome is
  `Y~ = m~(A~, W~) + eps`, where `eps` comes from a local residual pool.
  - The residuals are out of fold, `r_j = Y_j - m^{(-k(j))}(A_j, W_j)` from a 5-fold cross-fit of
    the same generator, so an overfit generator does not shrink the noise.
  - For a draw whose pre-knob mean is `mu` in arm `a`, the pool is the `k` rows of arm `a` nearest
    `mu` by frozen pre-knob mean, `k = max(20, ceil(sqrt(n_a)))`. Ties are broken by
    `|m_j - mu|`, then by row index, and the truth uses the same rule. Indexing by the pre-knob
    mean keeps the noise structure of the fitted surface when the effect knob moves the mean.
  - One residual is drawn uniformly from the pool, and the pool's mean residual is subtracted. The
    pool is a function of `(A, W)` alone and the residuals are frozen, so `E[eps | A~, W~] = 0`
    exactly, and the conditional variance follows the local spread. This keeps
    heteroscedasticity, which [2] sec. 3.1 notes the residual bootstrap of [1] loses.
  - An outcome with declared bounds (`q_bounds`, or a bounded outcome family) is clipped to the
    bounds after the noise is added.
  - Out-of-fold residuals around the in-sample frozen mean carry the generator's out-of-fold
    error, so the generated noise variance is about `sigma^2` plus that error. The report prints,
    per arm, the ratio of generated to real `Var(Y | A)` as a realism reading.
- **Draws.** `draw(n, seed)` draws `n` i.i.d. units from `P~` and returns a `CausalData` with the
  fit's column names, roles and declarations. The `learned_plasmode` test draws at the fit's `n`,
  refits the stored pipeline on each draw as `refute` does, and records the estimate and its
  standard error.

**Truth.** The target is the fit's estimand on `P~`.

- **Empirical covariates.** With `covariates="empirical"` the support is the fit's rows, and the
  truth is the exact finite sum of the existing plasmode (`PlasmodeLaw.means`,
  `_point_generated.py:992-1042`, and `PointTarget`), with `g~` in place of the frozen logistic `g`
  and `m~` in place of the declared process mean. `V_T = 0`.
- **Smoothed covariates.** The truth is an integral, computed on a population of `N` covariate
  draws independent of the replicate draws. The population is built as a `CausalData` of `W~` with
  the fit's column names, each point's source-row stratum, and a treatment column drawn from `g~`.
  The `PointTarget` is rebuilt on that population with the same builders `refute` uses for the fit
  (`_policy_laws`, `_intervention_laws`, `_msm_projection`, `refute.py:3200-3360`). So regimes,
  rules, policy transitions and working-model bases are evaluated at `W~`, not looked up at the
  source row, which would give a different estimand. The weights and the mixture that
  `PlasmodeLaw.means` reads from `self.probabilities` (`_point_generated.py:1031-1042`) are the
  population's knobbed and clipped `g~(a | W~_j)`: the ATT and ATC weights, the natural-course
  mixture, and the mechanism of tilts and policies. The strata mask reads the population's strata.
  `means` gains this population path; the declared-process path is unchanged. A target whose
  builder reads a per-row array of the fitted data is refused (section 1).
- **Conditional means.** At each population point the outcome mean is exact: the clipped `m~` for
  a binary outcome, `m~` for an unbounded continuous outcome, and for a bounded one the average of
  `clip(m~ + r - rbar)` over the point's residual pool, the exact conditional mean of the clipped
  noise. So the only Monte Carlo error in the truth is over `W~`, and over the population treatment
  draw for a target that averages over the natural arm.
- **Truth variance.** The population draws are i.i.d., so `V_T` is the i.i.d. variance of the
  target's per-point contributions over `N`. A mean of arm means uses the contributions directly.
  An ATT or ATC is a ratio of means and uses its delta-method contributions. A risk or odds ratio
  reads on the log scale (`refute.py:4292-4310`), so `V_T` is that of the log truth by the delta
  method. A projection uses the estimating-equation contributions of its coefficient.
- **Population size.** The truth is computed after the `R` replicate draws, so the SD `s` of
  their estimates is known. The bias interval's half-width is `1.96 sqrt(s^2/R + V_T)` against a
  band of `0.20 s` (`_readings.py:379,386`), so any `V_T` above `(0.2/1.96)^2 - 1/R`
  (0.0079 `s^2` at `R = 400`) makes the bias reading unpassable (review 2, B1). `N` grows in
  chunks of `20n` until `V_T <= kappa s^2/R`, `kappa = 0.1`, a declared constant. Evaluating the
  frozen law is cheap, and the truth, its i.i.d. variance and, for a projection, its estimating
  equation are sums, so the chunks are accumulated in a stream and the population is never held
  whole (review 2, m6). `N` is then about `R n Var(contribution)/(kappa Var(IF))`, of order `4000 n`
  for an arm mean. The stream stops at a declared ceiling (`N_max = 5 x 10^7` points or 10 minutes,
  whichever comes first). If the ceiling is reached first, the bias reading prints with its
  `V_T/s^2` and no verdict, the test's verdict rests on the SE ratio and coverage, and the text
  says the truth was not precise enough for a bias verdict.
  - **Pass probability.** Computed with `band_readings` on an ideal pipeline (unbiased, exact SE,
    `R = 400`, the truth's error drawn; 8000 replications, Monte Carlo SE about 0.003, review 3
    N1): all three readings of one generator pass with probability 0.927 at `V_T = 0` and 0.904 at
    the stopping `V_T = 0.1 s^2/R`; both generators pass with 0.859 and 0.818. So a valid pipeline
    fails the two-generator test about one time in five, from the bands alone. The report prints this rate beside the verdict, and the docs say so. Raising
    it would need a wider bias band or more draws, which are the bands' calibration and not this
    row's to change.
  - **Coverage.** At the stop `V_T <= 0.1 s^2/R`, the truth's error has SD at most `0.016 s`.
    A pipeline that covers at 95% around the exact truth covers at least 94.99% around one
    shifted by that, so the coverage reading is taken at the point truth. At the ceiling the same
    holds while `V_T <= 0.01 s^2` (at least 94.8%, `P(|Z + 0.1| <= 1.96)`); above that the coverage
    reading also prints without a verdict.
- **Readings and the truth variance.** `V_T` widens the bias interval, because the truth's error
  is one shift shared by all draws (`band_readings(..., truth_variance=)`, `_readings.py:330-386`).
  It does not enter the SE ratio, which does not read the truth. It does not enter the coverage
  reading: `band_readings` today adds it to each draw's interval (`_readings.py:405-406`), which
  measures a wider interval rather than a shifted truth. `band_readings` gains a keyword that keeps
  `V_T` out of the coverage count. The learned law passes it, and the existing longitudinal Monte
  Carlo path keeps today's behavior.

**Readings.** Per generator, the three band readings of the existing generated tests: bias in SD
of the draws, SE ratio, and coverage of the nominal 95% interval (`EquivalenceBands`,
`_readings.py:269-292`, defaults 0.20, (0.85, 1.15), (0.88, 0.99)), and the count of failed fits.
The test passes when every generator's three readings pass at `minimum_draws` (400) or more. Below
that it prints at `L1` with no verdict, as the generated tests do today. When the truth's ceiling
leaves a reading without a verdict (section 2.1, "Population size" and "Coverage"), the test passes
when every remaining reading of every generator passes, the report names the dropped readings, and
the ideal pass rate it prints is the one for the remaining readings (computed the same way; one
generator 0.967 without the bias reading, 0.968 with the SE ratio alone). The SE ratio does not
read the truth, so the ceiling never drops all three; a generator with fewer than `minimum_draws`
successful fits has no verdict, as today. Test 4 pins each case (review 3, m2; review 5, N3). The default is 400 draws
per generator, opt-in like every check above 20 refits.

**Generators.** The default is two generators of different smoothness, because the reading
depends on the generator. A smooth law flatters any flexible learner, and a rough law can defeat
one that would do well on the real law ([1] sec. 6.1.1; [2] sec. 5).

- `smooth`: an additive spline model per arm (scikit-learn `SplineTransformer(n_knots=5,
  degree=3)` into `RidgeCV`, or into `LogisticRegressionCV` for a binary node), no interactions.
- `rough`: `HistGradientBoostingRegressor` / `HistGradientBoostingClassifier` per arm, library
  defaults with early stopping.

Both are scikit-learn, so no extra is needed. A user can pass any `Generator(name, outcome=,
treatment=)`, where `outcome` is a learner or a callable. When a generator's learner is the same
class with the same parameters as an analysis learner (or a Super Learner member), the report
warns that the analysis is correctly specified on that law and its reading flatters the pipeline
([1] sec. 3.1, the paragraph after eq. 4). The check reads the learner inside the drift wrapper of
section 2.3, so it sees the real class.

**Realism.** Three classifier two-sample tests per generator, on the design of [6] sec. 3: one
stratified split of the `2n` pooled rows (real labelled 1, one generated data set of size `n`
labelled 0) into halves, a `HistGradientBoostingClassifier` trained on one half, and its accuracy
`t` on the other half, `n_te = n`. [6] sec. 3.1 (p. 3) takes `n_te t` as Binomial(`n_te`, 1/2)
under the null. The stratified split keeps both labels at exactly half of the test half, so the
null mean is exactly 1/2 and the null variance is at most the Binomial one (given the number of
points predicted as label 1, the count correct is hypergeometric), so the test is conservative.
Test 12 measures its realised null rate. The three tests are:

- on `(W, A, Y)`, real against generated;
- on `(W_real, A~, Y~)`, the real covariates with a generated treatment and outcome, which
  separates the treatment and outcome models from the covariate smoothing;
- on `W` alone, which reads the smoothing.

Beside each generator the report prints the same tests for a deliberately weak generator
(main-term Gaussian or logistic per arm), as [3] Table 2 does, so a pass reads against a test that
is shown to reject on this data. The report states what the test cannot see. A classifier on `n`
rows detects gross departures: a wrong noise law, wrong support, heavy smoothing. A departure in
`E[Y | A, W]` of the size that moves the estimate by a fraction of its SE is of order
`sigma/sqrt(n)`, far below what a two-sample test of `n` rows can detect. The two-sample results
never change the plasmode verdict.

**What it cannot show** (printed as the scope sentence): the reading is the pipeline's behavior on
a law built from the data, not on the law that produced the data. The truth is the generated law's
truth, not the real effect ([11] sec. 4: conclusions are specific to the source data). No
unmeasured confounding is generated. A reading whose interval lies wholly outside its band is
strong evidence, not proof, of a problem on a law like the data. A reading not shown inside its band is common even for a valid
pipeline (the ideal-rate sentence gives how common), so it is not by itself a problem. A
misspecified pipeline can read much less biased on a learned law than on the real one, so neither
a pass nor the size of a bias reading bounds the pipeline's bias. `SCOPE_SENTENCE`
(`_learned_plasmode.py`) prints this text (section 3). Each reading in the report states its
place: inside its band, not shown inside (its interval crosses an edge), or outside (its interval
lies wholly beyond the band).

### 2.2 The subsample ladder

The subset test refits on random subsamples of `m` of the `n` units without replacement. It
compares the scatter with `SE sqrt((n/m - 1) n/(n - 1))` (`_readings.py:166-195`), the standard
deviation of the linear term `(P_S - P_n) D` over random subsets. So the reference holds at any
fraction for an asymptotically linear estimator whose reported SE estimates `sd(D)/sqrt(n)`.
Because each refit reruns the whole pipeline, nuisance fitting included, the scatter measures the
pipeline's actual variability. When the reported SE misses a term, the scatter ratio `rho` departs
from 1. Examples are an in-sample adaptive fit whose empirical-process term is not negligible, or a
ratio fit whose variance the influence curve understates, as Fix-18's classifier ratio did at about
0.80 of the variance.

Why subsampling and not an n-out-of-n refit bootstrap:

- A bootstrap draw holds duplicates, which cross-fitting splits across folds. The existing
  `bootstrap_stability` test has to carry fold labels (`refute.py:3896-3931`), and its own
  docstring says no theorem covers it (`refute.py:3969-3970`).
- The refit bootstrap of a TMLE has a theorem for HAL-type fits ([5] abstract) and none for a
  general learner.
- Subsampling needs only a limit law at a known rate ([7] Thm. 2.1, Assumption A, with
  `b -> inf`, `b/n -> 0`; Cor. 2.1 covers random subsamples). It has no duplicates, so
  cross-fitting needs no special folds.

So the SE check is the subset test, given the power it lacks today. Two regimes are read, and the
report keeps them apart.

- **The top rung** is the largest fraction in the ladder: 0.7 by default. A ladder (a tuple
  `subset_fraction`, the one-rung `(0.7,)` included) gives no verdict at any rung: see "Measured
  scatter on L1" below. The scalar default `subset_fraction=0.7` with 20 refits
  (`refute.py:5692`) is covered by the last bullet of this section. At such a fraction `b/n` does
  not go to zero, which [7] Remark 2.1 says does not work in general, and the reference there is
  exact only for the linear term. So `rho` at the top rung reads one hypothesis: that the estimator
  is asymptotically linear with the influence curve whose SE the fit reports. A departure is
  evidence against that hypothesis, not an estimate of the right SE.
- **The small rung** runs only when `b = max(200, ceil(n^{2/3}))` is at most `n/4`, so at
  `n >= 800`. Its fraction is `b/n`: 0.25 at `n = 800`, 0.20 at `n = 1000`, 0.046 at `n = 10^4`,
  0.01 at `n = 10^6`. It is labelled "nearer the `b/n -> 0` regime of [7]" only when
  `b/n <= 0.1`. There the scatter estimates the sampling spread of a root-n estimator whatever its
  limit law, with a larger finite-sample error, and the report prints it as a reading. Below
  `n = 800` the report says the data are too small for a `b/n -> 0` reading. `n^{2/3}` is the size
  [7] sec. 2.4 suggests in regular cases, and 200 units is a floor below which most learners fail.

`learners()` runs the ladder `(0.7, b/n)` with `R = 120` per rung. The rate is taken as root-n, as
[7] assumes known. No rate is estimated, because the estimator of [8] was not read and its
restatement leaves a step open (`sources-local.md` sec. 2).

- The reading prints `rho` at each rung with its interval (`(R - 1) rho^2 ~ chi^2_{R-1}`, already
  the statistic, `_readings.py:220-229`) and the p-value. The interval is conditional on the
  data: given `O_1..O_n`, the `R` refits are i.i.d. and the reference is exact for the linear term.
- **Power.** `log rho_hat` has standard deviation about `1/sqrt(2(R - 1))`. To detect
  `rho = 1.25` (a reported SE at 0.80 of the true spread) with a two-sided 5% test at power 0.90
  needs `R >= 107` (`((1.96 + 1.2816)/log 1.25)^2/2 + 1 = 106.5`). At `R = 120` the exact
  chi-square power is 0.934 at `rho = 1.25` and 0.924 at `rho = 0.80`. The test also rejects a
  small excess spread: 0.128 at `rho = 1.05` and 0.339 at `rho = 1.10`. That is the test working,
  since the reported SE is then smaller than the pipeline's spread, and the report prints `rho`
  with its interval so a user sees the size of the excess as well as the p-value.
- **Data-to-data scatter.** `rho` is conditional on the data set, and nuisance refitting makes it
  vary from one data set to the next even for a valid pipeline. Over data sets the rejection rate
  is the average power at each data set's own `rho_D`, which exceeds 5% when `rho_D` scatters
  around 1: 0.121 at `sd(log rho_D) = 0.05` and 0.285 at 0.10 (exact chi-square, `R = 120`;
  review 2, M1). A rejection is therefore not a demonstration that the SE is wrong.
- **Measured scatter on L1.** Review 9 ran the top rung (`m = 700`, `R = 120`) on fresh L1
  data sets at `n = 1000`: the geometric mean of `rho_hat` was 1.03 for P-par (107 data sets) and
  1.11 for P-ok (16), with `sd(log rho_D)` 0.135 to 0.154 (5% lower bound for P-par 0.116), and the
  test rejected in 43% to 50% of data sets. At that spread a rejection is common for a valid
  pipeline, and the ladder gives no verdict. Decision (rev 11): the ladder is a reading. The report prints each rung's
  `rho`, interval and p-value, says that the ladder gives no verdict, and, once cell 2 registers,
  states the rejection rate cell 2 measured for valid pipelines on L1. Code: `_LADDER_SENTENCE`
  (`refute.py`) drops "The verdict reads the largest fraction" and the "small excess" sentence for
  that statement, and the tuple path never sets `passed`; test 13 pins both. Docs:
  `nuisance-learners.md` ("none until the X130 study registers" becomes "none; a reading"),
  `validation-methods.md`, `methods-learners.md` and `refutation.md` say the same.
  - The scalar default, 20 refits at 0.7, prints a pass or fail only where a `subset` row of
    `refuter_calibration_point` (cells T1, T2, D1: GLM nuisances, five folds, `n >= 2000`) or of
    the longitudinal and continuous-survival refuter studies covers the fit. A pilot measured that
    verdict on L1 inside T1's scope (`x130/scalar-subset-pilot.md` in the project files): TMLE
    with `LinearRegression()` and `LogisticRegression(C=inf, max_iter=2000)`, five folds, on L1's
    covariates plus the basis columns `W1^2`, `W2 W3`, `W3 B2` and `1(W4 > 0.3)`, so the propensity
    is correctly specified. That pipeline is valid (bias 0.008 SD, SE ratio 0.973, coverage 0.939
    over 1,000 fits at `n = 2000`), yet the licensed verdict rejected it in 165 of 1,200 data sets
    (0.14; 0.143 at `n = 2000`, 0.128 at `n = 4000`). The study law's size cells reject 0.025 to
    0.045, and the row's sentence claims only that true size is below 0.15. No scope axis separates
    L1 from the study law, so the scope cannot be narrowed to exclude it. Decision (rev 12, the
    option recommended to Eric; a later rev records a different choice): the point `subset`
    verdict becomes a reading. `_POINT_CELL_READINGS` drops `subset` from T1, T2 and D1, so the
    scalar test on a point fit prints `rho`, its interval and p-value with `passed` `None` and a
    `withheld` that names the pilot. A pilot of the same kind on the longitudinal rows (rev 13,
    at the coordinator's request) used a two-node law with nonlinear outcome regressions and
    treatment models made correct by basis columns, at `n = 2500` so covariates per row stay
    under the rows' 0.003 cap: SDR (cell S1) was valid (bias 0.04 SD, SE ratio 0.964, coverage
    0.946) and its licensed verdict rejected 76 of 600 data sets (0.127) against 0.045 on law E,
    so `_LONGITUDINAL_READINGS` drops `subset` too. SequentialIPW (cell B2) rejected 0.085, but
    its SE ran 11% short there, so it is not a clean case. `_subset_record` takes
    `reading_only`, which `refute.py`'s point and longitudinal path always sets; only the
    continuous-time survival path keeps a subset verdict: its pilot (rev 22; a variant law whose cause hazards gain `0.3 X3^2` and `0.5 |X3|`, the default `ContinuousSurvivalTMLE` valid there over 400 fits) rejected 22 of 200 data sets, 0.11 with a 95% interval of 0.070 to 0.162, which contains the row's stated 0.080 to 0.095, so no excess is confirmed and the verdict stays. The refuter-calibration study's artifacts
    are not regenerated: its subset size and power cells stay registered as readings of that
    law.
- The `refute` default stays 20 refits at one fraction. The subsample is of units, or of clusters
  on a clustered fit, as today.

### 2.3 Training-size drift

For TMLE, `psi_hat - psi_0 = (P_n - P_0) D(P_hat*) + R_2(P_hat, P_0)`, with `R_2` of the order of
the product of the nuisance errors. Write `R_2(m) = R_inf + V(m)`, where `V(m) -> 0` with
training size `m`, and `R_inf` is the limit, nonzero when a nuisance converges to the wrong
function.

- Refit the nuisances on a random share `f` of each training split, keeping the evaluation rows,
  folds and seeds of the original fit, and run the same targeting on all rows.
- The first-order term is evaluated on the same data. The change of `D` with the nuisances enters
  only through `(P_n - P_0)(D_f - D_1)`, which on a cross-fitted fit is
  `O_P(n^{-1/2} ||D_f - D_1||)`, of smaller order than a remainder that matters.
- So the mean change of the estimate `Delta(f) = E[psi(f)] - psi(1)` is, to that order,
  `V(nf) - V(n)`: the change of the vanishing part of the remainder when the nuisances lose a share
  `1 - f` of their training data.

What it reads and what it cannot:

- It reads the sensitivity of the estimate to nuisance training size. A pipeline whose nuisances
  are consistent but slow has `V(n)` that is not small against the SE, and drift shows it.
- It is blind to `R_inf`. A nuisance that settles on the wrong function moves little when its
  training data halve: a doubly misspecified cross-fitted AIPW with bias 13 SE and coverage 0
  showed `Delta(1/2)` of 0.05 SE (review simulation, `plan-review.md` B1). The report says so in
  every reading: "drift does not see a learner that converges to the wrong function; the swaps are
  the check for that" (rev 29: the learned plasmode left the sentence with the tool).
- It is printed as an extrapolation, not a bound. If `V(m) ~ C m^{-b}`, then
  `V(n) = Delta(1/2)/(2^b - 1)`. The report prints the value at `b = 1/2`,
  `Delta(1/2)/(sqrt 2 - 1)`, about `2.41 Delta(1/2)`, and says it overstates `V(n)` for a faster
  rate and understates it for a slower one (by 2.2 times at `b = 1/4`). When both drifts differ
  from zero at the 5% level, it also prints the rate implied by `Delta(1/4)/Delta(1/2) = 2^b + 1`.
- Its interval is conditional on the data. The term `(P_n - P_0)(D_f - D_1)` and the fold draw are
  shared by all share draws, so the interval covers `E[psi(f) | data] - psi(1)`, and the report
  says so.

Design:

- Fractions `f = 1/2` and `1/4`. The number of share draws is set by the precision it buys, not
  fixed: start at `r = 5` per fraction and add draws, up to `r = 40`, until the half-width `hw` of
  the `Delta(1/2)` interval is at most 0.05 SE. The stopping rule reads only the spread of the
  draws, not their mean. The cap is reached with `hw > 0.05 SE` when the share-draw SD exceeds
  `0.05 sqrt(40)/t_{0.975,39} = 0.156 SE`; the report then prints the width reached and the flag's
  power at that width. Cost: 10 to 80 refits.
- **Reading at `tau`, read on `Delta(1/2)` directly (rev 31: no flag; it gates nothing).** The fit was to be flagged when the `Delta(1/2)` interval
  excludes `tau = 0.1 SE` in the direction of `Delta(1/2)`: `|Delta_hat(1/2)| - hw > 0.1 SE`. If
  `V(m) = C m^{-b}` with `0 < b <= 1`, then `V(n) = Delta(1/2)/(2^b - 1) >= Delta(1/2)`, so a flag
  means the vanishing part of the remainder is at least 0.1 SE at this `n` for any power-law rate
  up to `n^{-1}`, without choosing `b` (review 3, N3). The extrapolation depends on `b` (it is 2.41, 3.85 and 5.29 times `Delta(1/2)` at
  `b = 1/2, 1/3, 1/4`), so it is printed as a reading only and never sets the flag (review 2, M2).
  The power law describes the remainder's trend across data sets; the interval is conditional on
  the data and folds, so a flag reads this data set's drift, whose sign can differ from the trend
  (review 14 found a third of a slow pipeline's flags on the opposite sign), and a fit with a short
  SE flags more readily. The tool's reading and the docs say so (cleverly-tmle `b876ece8`).
  - **The flag's own power** at `hw = 0.05 SE` is about `Phi((|Delta(1/2)| - 0.15)/0.0255)`,
    using the normal critical value; with the `t` interval the estimate's SD is
    `0.05/t_{0.975, r-1}` (0.018 at `r = 5`, 0.025 at `r = 40`), so the normal curve is slightly
    conservative above 0.15 SE (review 3, N2), and the report prints the curve at the `r` reached.
    It is 0.50 at `Delta(1/2) = 0.15 SE`, 0.975 at 0.20 and above 0.9999 at 0.25. In terms of the
    remainder, power 0.975 needs `V(n)` of 0.48 SE at `b = 1/2`, 0.77 at `b = 1/3` and 1.06 at
    `b = 1/4`. So the flag sees a slow remainder only when it is large, and a slower rate needs a
    larger one. The power is conditional on the data set: over data sets the flag rate is the
    average power at each data set's own `Delta_D`, which a scatter of `Delta_D` pulls toward 1/2
    (review 3, M3). The report says both.
  - `tau` is a declared constant, not a theorem. The study (section 5, cell 3) fixes it with a
    floor on the positive control's flag rate and a ceiling on P-ok's.
- Per-nuisance movement, from the same refits at no extra cost: for each nuisance, the root mean
  square change of the out-of-fold predictions between `f = 1/4`, `1/2` and 1. Printed under the
  drift as how much each nuisance's fit still moves with more data, with no fitted exponent and
  never as a verdict (section 1, out of scope).
- **The wrapper** `_TrainingShare(learner, share, seed)` (private):
  - It wraps the whole role learner (a Super Learner as one unit, not its members), so the inner
    folds and the meta-learner see only the share.
  - It fits the inner learner on a seeded random share of the rows it is given. Every class of a
    classification target is sampled within class (binary or categorical), so a rare class keeps
    its share. On a grouped fit the share is drawn by group.
  - At share 1 it passes the rows through in order and consumes no random draws, so a refit at
    share 1 reproduces the original fit exactly.
  - It declares `sample_weight` and `groups` in `fit` and forwards `groups` only when
    `accepts_groups(inner)`, because `accepts_groups` (`learners/_fitting.py:216-235`) inspects
    the wrapper's own signature.
  - It forwards `predict`, `predict_proba`, `classes_` and scikit-learn tags, and is cloneable.
  - Library code that reads a learner's identity (X129's Donsker marker, the generator warning,
    planned-fit counting) unwraps it.
- **Per method.**
  - `TMLE` and the CV-TMLE presets: the argument above.
  - `CTMLE`: the share applies to the initial outcome fit and the propensity candidates. The
    collaborative selection reruns on all rows, so the drift includes the selection's response to
    worse nuisances, and the report says so.
  - `DRTMLE`: the share applies to the outcome and treatment learners; the secondary regressions
    rerun on all rows as part of the targeting.
- An in-sample fit (`n_folds=1`) has no evaluation rows apart from its training rows, so its drift
  mixes the remainder with the change of the in-sample empirical-process term. The report says so
  and points to the overfit gap.

### 2.4 Overfit gap

- Cross-fitted fit: one refit with `n_folds=1` and the same learners. Report the in-sample against
  out-of-fold risk ratio for each nuisance, and the estimate gap `(psi_in - psi_cf)/SE`.
- In-sample fit: one refit cross-fitted with the library's resolved fold count
  (`resolve_n_folds`, `learners/crossfit.py:1135`), and the same two readings.
- Reading: a large estimate gap says the in-sample version of this pipeline depends on how the
  learners fit their own training rows, the Donsker failure that B2 gates. Once X129's Donsker
  marker exists, the report names whether each learner declares it. No verdict.

### 2.5 Single-fit checks

#### 2.5.1 Outcome calibration

`nuisance_models()` reports an untested regression slope and a binned table for a continuous
outcome (`validation/nuisance.py:1325-1358`), and a tested calibration slope for a propensity
(`nuisance.py:339-394`, Bonferroni over the eligible models). This row adds a tested slope for the
outcome regression, built as the propensity's is (`_recalibration`, `nuisance.py:1391-1420`), with
per-fold intercepts and a cluster-aware sandwich: a least-squares recalibration of `Y` on the
out-of-fold `Q_hat(A, W)` for a continuous or bounded outcome, and the logistic recalibration for a
binary one. The outcome slope joins the same Bonferroni family. That changes the critical value of
the existing propensity findings (`_critical_value(eligible)`, `nuisance.py:329-331`); the docs and
the changelog say so, and the tests that pin the propensity's level label are updated. An in-sample
fit's calibration is printed with the existing in-sample note.

#### 2.5.2 Density PIT and ratio balance (Part B)

For a continuous dose, Part B adds the probability integral transform `u_i = F_hat(A_i | W_i)` of
the out-of-fold fitted density, with its histogram (10 or 20 bins, read by its shape as in [10]
sec. 3.1) and a uniformity test. A uniform PIT is the empirical form of probabilistic calibration
([10] Def. 1(a), Thm. 2), which is necessary for a correct density and not sufficient. [10]'s
theorems take each forecast as stated before the observation, which out-of-fold predictions honor
and in-sample ones do not, so an in-sample density gets no PIT test.

For a density ratio, Part B adds the balance identity `E[r(A, W) h(A, W)] = E[h(d(A, W), W)]` for a
declared set of `h` (by default `A`, `A^2`, and each `W_j` times `A`), each standardized by its
sandwich SE, with Bonferroni across `h`. A function of `W` alone checks nothing beyond the mean of
`r`, so the default set always involves `A`. Fix-18 located its shortfall in this ratio term.

#### 2.5.3 Learner swaps

Refit with each alternative learner set, `r = 3` seeds each, and the fit's own learners at the
same 3 seeds as the fold-noise baseline. Report, per alternative, the mean shift of the estimate in
units of the fit's SE, the SE ratio, and the baseline's seed spread. Default alternatives: the
library default learner and `GLM`, each only when it differs from what the fit used. Descriptive:
a large shift says the answer depends on the learner choice, which is the one single-data check
that can point at an inconsistent learner. It does not say which learner is right.

### 2.6 The summary call

`result.diagnostics.learners(checks=None, *, estimand=None, alternatives=None, random_state=None,
plan_only=False) -> LearnerAssessment` (rev 28: the plasmode's `n_replicates` and `learned_law`
left with it).

- `checks=None` runs the cheap and moderate checks: calibration (no refit), overfit gap (1 refit),
  training-size drift (10 to 80 refits) and swaps (3 refits per alternative plus 3 baseline
  refits). `checks=("subsample",)` or `"all"` adds the costly one, 240 refits for the subsample
  ladder (120 when the data are too small for the small rung).
- `plan_only=True` returns the planned refits and learner fits of the request without fitting
  (reusing `planned_refits`, `validation/_planned_refits.py:351`), so a user sees the cost first.
  Drift reports its 80-refit ceiling.
- `LearnerAssessment.summary()` gives a plain-language reading per check: what it measured, the
  number, what it would show if the learners were inadequate, and what it cannot show.
  `to_frame()` gives one row per check, and `plot()` draws the drift ladder.
- `assess()` runs `learners` only through `include_refits=True`, as it treats every refit
  operation today (`assessment.py:5772-5831`).

## 3. Code

Rev 27: the rows for `_learned_law.py`, `_learned_plasmode.py` and the `learned_plasmode` parts of `refute.py`, `_refute_checkpoint.py`,
`_planned_refits.py`, `_readings.py` (`label`, `truth_in_coverage`), `_interpretation.py` (its
rows), `vocabulary.py` and `__init__.py` were implemented and then removed from the Part A PR; they
are A3's record. `_point_generated.py`'s population path was planned and never written, so it is
A3's record too. The three-place band reading and the ladder stay.

| file | change |
| --- | --- |
| `src/cleverly/validation/_learned_law.py` (new) | `LearnedLaw`, `Generator`, `FrozenLearnedLaw` (`draw`, `truth`, `as_dgp`), `LawTruth`, the smoothed covariate sampler, the local residual pool, the population truth and its variance, the two-sample tests |
| `src/cleverly/validation/_point_generated.py:798-1143` | `PlasmodeLaw.means` gains a population path: external population arrays of `g~` for weights and the mixture, population strata, and per-point arm means; the declared-process path is unchanged |
| `src/cleverly/validation/refute.py` | Part A (rev 29): `subset_fraction` accepts a tuple, `subset_fractions` validates it, `_subset_record` prints one reading per rung, and the request rule `_refuse_learner_tools` refuses the tuple where `learner_tools_refusal` does. A3's record: `"learned_plasmode"` in `_KNOWN_TESTS` and `_GENERATED_TESTS`, the `learned_law=` keyword, eligibility beside `_validate_plasmode_eligibility`, and the target builders on the population `CausalData` |
| `src/cleverly/validation/_learner_refusals.py` (new) | `learner_tools_refusal` and `family_refusal`: the non-TMLE redirect, the later parts' gaps, and the continuous-dose gap (rev 28), shared by `learners()`, the ladder and the `learners` capability row |
| `src/cleverly/validation/_subsample_ladder.py` (new) | `ladder_fractions(units)` and `LADDER_DRAWS`: 0.7 and `(b + 0.5) / n` with `b = max(200, ceil(n^(2/3)))` when `4b <= n` |
| `src/cleverly/validation/_interpretation.py` | `_POINT_CELL_READINGS` drops `subset` from T1, T2 and D1, and `_LONGITUDINAL_READINGS` drops it (section 2.2, the scalar default), so no point or longitudinal row licenses a subset verdict; `refute.py`'s `_subset_record(reading_only=True)` names the pilots in `withheld` and its scope sentence |
| `src/cleverly/validation/_readings.py:140-229, 330-410` | `SubsetReading` gains the interval of `rho`; `band_readings` gains the keyword that keeps `V_T` out of the coverage count |
| `src/cleverly/validation/_refute_checkpoint.py:38-44` | `CHECKPOINTED_TESTS` adds `learned_plasmode`. The ladder's `subset` checkpoint is roadmap item X130 (A2): `subset` draws from the call's shared generator and keeps estimate and SE pairs rather than stored refit records, so a resumable ladder needs its own seeds and records. Part A ships the ladder without it, and the roadmap row names the resume test |
| `src/cleverly/validation/_planned_refits.py:351` | counts for `learned_plasmode` (draws times generators, plus the generator fits and the two-sample tests) and for a subset ladder |
| `src/cleverly/validation/_learner_assessment.py` (new) | `learners()` body: drift with `_TrainingShare`, overfit gap, swaps, `LearnerAssessment` and its rows |
| `src/cleverly/validation/nuisance.py:329-394, 1325-1420` | the outcome calibration slope test in the Bonferroni family |
| `src/cleverly/assessment.py:542` | a `learners` capability row for each of the eight families, resolved per fit by `learner_tools_refusal` (the non-TMLE `API_REDIRECTION`, the later parts' gaps and the continuous-dose gap) before the method gate as `OPERATION_REFUSALS` is (`:1416`); `DiagnosticsFacade.learners` (class at `:3602`). (A3's record: the `refute` interpretation text that names `learned_plasmode`.) |
| `src/cleverly/_summary/vocabulary.py:893-1010` | labels and descriptions of `learned_plasmode`, the ladder and `learners` |
| `src/cleverly/validation/__init__.py` | export `LearnedLaw`, `Generator`, `FrozenLearnedLaw`, `LawTruth`, `RealismTest`, `LearnerAssessment`, `LearnerCheck`. They stay out of the top-level `cleverly` namespace, as `CoverageStudy` and `refute` do: they are validation tools, and the top level holds the analysis path |
| `src/cleverly/validation/_learned_plasmode.py` | `SCOPE_SENTENCE` says what 2.1's "What it cannot show" says: a reading wholly outside its band is strong evidence of a problem, a reading not shown inside is not by itself, and since a misspecified pipeline can read less biased and a too-small SE less short, neither a pass nor a reading's size bounds the pipeline's error |
| `src/cleverly/validation/refute.py` (`_band_place`, `_band_sentence`) | each band reading of `generated_outcome`, `plasmode` and `learned_plasmode` states one of three places, inside, not shown inside or outside, in its detail line and its licence sentence, so a reading whose interval crosses an edge is never reported as outside (review 13, M2) |
| `tests/docs_map.py` | the three new modules (`_learner_assessment.py`, `_learner_refusals.py`, `_subsample_ladder.py`) and `learners/_training_share.py` form the learner-assessment area |

The refit path is the one `refute` already uses (`_run_empirical_refits`, `refute.py:3463`). Its
`refit_estimator` hook (`:3472`) lets drift and swaps refit with wrapped or swapped learners, so
progress, failures and the frozen-rule replay come with it.

## 4. Tests

Fast-tier unit tests, each with an exact-law witness or a mutation control where a component can
vanish at the truth. Rev 27: tests 1 to 12, of the learned law and the learned plasmode, left
Part A with the tool (`tests/unit/test_learned_law.py` was removed) and are A3's record.

1. **Empirical truth.** A known `m~` with a heterogeneous effect and a nonuniform `g~`,
   `covariates="empirical"`: the learned-law truth equals the finite-sum truth of the existing
   plasmode to `1e-12`, for the ATE, the ATT, a risk ratio and a stratum.
2. **Smoothed truth, by target kind.** On unbounded continuous covariates with no atoms, each with
   a closed-form truth under the smoothed law: an ATE with a linear `m~`; an ATT with a
   heterogeneous effect and nonuniform `g~`; a static rule of a continuous covariate; a
   working-model projection on a continuous modifier; a risk ratio, read on the log scale. Each
   matches within 4 of its `V_T`-based SEs. Mutation control for each: look the target up at the
   source row instead of evaluating it at `W~`, and the test fails. The test sets a large `h`
   explicitly (test-only), computes the mutation's shift of the truth in closed form, and asserts
   that the shift exceeds the tolerance by a factor of at least 3 before it checks that the
   mutation fails, so the witness cannot be blind at a small `h` (review 2, m2).
3. **Truth variance.** `V_T` from the i.i.d. contributions matches the variance of the truth over
   200 independent populations, within the tolerance the ratio of the two variance estimates has,
   computed in the test. Ratio targets use the delta-method form.
4. **Adaptive `N`.** `N` stops at the first chunk with `V_T <= 0.1 s^2/R`. The streamed sums
   equal a one-shot computation on the same points to `1e-10`. A ceiling set low leaves the bias
   reading without a verdict and prints the reached `V_T/s^2`; the test then passes on the
   remaining readings, names the dropped one, and prints the ideal rate for the remaining
   readings (0.967 for SE ratio and coverage). With `V_T > 0.01 s^2` at the ceiling, coverage is
   dropped too and the printed rate is the SE ratio's alone (0.968; review 6, m3) (review 4, m2; review 5, N3). An ideal pipeline (normal
   estimates, exact SE, the truth's error drawn) passes the bias reading at the stopping `V_T`
   over 2000 replications at the rate `band_readings` gives (0.93), within its binomial interval.
5. **Readings and the truth variance.** With the new keyword, `V_T` widens the bias interval and
   leaves the coverage count alone. Mutation: adding it to the coverage count changes the count on
   a constructed set of draws. The longitudinal path's behavior is unchanged.
6. **Noise centring.** Mutation control: remove the pool-mean subtraction. On a pool with a nonzero
   mean the generated mean departs from `m~` by the pool mean, and the test fails. With the
   subtraction the mean matches to Monte Carlo error. A bounded outcome: the exact clipped mean
   over the pool equals a 10^6-draw average. Ties: a piecewise-constant `m~` gives the same pool in
   the draw and in the truth.
7. **Heteroscedasticity kept.** A law whose residual SD doubles across `m~`: the generated
   conditional SD tracks it within 10% in the top and bottom deciles. The mutation (one global
   pool) fails.
8. **Smoothing.** Within each cell, the continuous mean matches the cell mean and the covariance
   matches `(S_c + h^2 Sigma)/(1 + h^2)` within sampling error, on unbounded columns. A draw of `n`
   holds no exact duplicate rows, and the sibling share at the chosen `h` is at most `epsilon`
   on a Gaussian and a log-normal law at `d_c = 2, 4, 8`, each with one cell and with four cells
   (two binary columns). A test-only `epsilon = 0.01` on a four-cell law at `d_c = 8` reaches the
   cap, and the report's sentence for it is checked (review 6, N3). A separate test checks the atom's share and the reflection into
   range. Mutations: `h = 0` gives duplicates; centring at the global mean moves the cell means.
9. **Known mechanism.** A constant known mechanism is carried under smoothing. One that depends on
   a continuous covariate refuses, and passes under `covariates="empirical"`.
10. **Knobs.** `overlap=1` reproduces the frozen `g~`; `overlap=2` doubles the logit before the
    clip. `effect=c` gives truth `c` exactly for a continuous outcome. A logit-scale effect on a
    binary outcome gives the closed-form truth. The effect knob leaves the pool indexed by the
    pre-knob mean.
11. **Callable outcome and export.** A callable `m(a, W)` gives its own truth. `draw` returns a
    `CausalData` that refits. `as_dgp` runs in `CoverageStudy` and reports the same truth.
12. **Two-sample tests.** Null: real against a draw from the true law with a fast classifier
    (logistic regression) at small `n`; the 5% rejection rate over 400 seeds lies in its binomial
    99% range, and one gradient-boosting case confirms the split design. Power: a mean-shifted law
    is rejected, and the weak baseline rejects on a nonlinear law.
13. **Subset ladder.** The reference at each rung is `subset_reference_sd`. With the stored SE
    scaled by 0.8 (mutation), `rho` is near 1.25 at both rungs on a linear estimator at large `R`.
    The interval is the chi-square interval. The small rung is skipped below `n = 800`. The default
    call (0.7, 20 refits) keeps its refits; on a point fit it gives no verdict (section 2.2). A
    tuple `subset_fraction`, the one-rung `(0.7,)` included, gives no verdict: the ladder's record
    has `passed` `None` and its `withheld` says the ladder is a reading. The scalar `subset` on a T1-configured point fit, and on a longitudinal fit
    that a row covers, has `passed` `None` and a `withheld` naming the reading. A mutation
    control calls `_subset_record` with the same licensed resolution with and without
    `reading_only` and sees the verdict only without it. A tuple `subset_fraction` on an `LTMLE` fit and on a Part D
    family raises the X130 `IMPLEMENTATION_GAP`, and the scalar `subset` still runs on both. The
    small rung is labelled nearer `b/n -> 0` only when `b <= 0.1 n`.
14. **Drift mechanism.** `_TrainingShare` fits on the declared share, stratifies every class,
    draws by group, forwards `groups` and `sample_weight` only as declared, and clones. At share 1
    the refit reproduces the original estimate exactly (frozen folds and seeds). A constant
    predictor gives `Delta = 0`. An outcome learner whose error halves when its training data
    double gives `Delta(1/2)` of the known sign and size. A learner consistent for a wrong function
    gives `Delta` near 0, and the report prints the blind-spot sentence. The stopping rule stops at
    the declared width. Mutation: `Delta_hat` scaled by 2 fails the known-size check, so a
    tool that inflates drift cannot pass (review 5, m4).
15. **Overfit gap and swaps.** On a GLM fit the in-sample and cross-fitted estimates differ by
    Monte Carlo error. With a 1-nearest-neighbour outcome learner the gap is large. A swap to the
    same learner gives a shift equal to the seed baseline.
16. **Outcome calibration slope.** Slope 1 on a well-specified model. A learner whose predictions
    are scaled by 0.5 gives slope 2 and a finding. A clustered fit uses the cluster sandwich. The
    propensity's critical value changes with the family size as documented.
17. **Refusals.** Each refusal of section 1 raises the stated reason and text, and
    `planned_refits` raises the same record. (The list of targets refused under smoothing is A3's
    record.)
18. **Capability rows.** `tests/unit/test_assessment_contract.py:263-292` adds `learners` to
    `expected` for every family. `tests/unit/_capability_sweep_support.py` `sweep_arguments`
    (`:3934-3953`) gives `learners` cheap arguments (calibration plus one swap), so the sweep's
    group stays within `tests/ci-budget.json`.
19. **Registry tables.** (A3's record: `tests/unit/test_refusal_test_names.py:34-46` finds the
    `validation-methods.md` refuter-table row for `learned_plasmode`. Part A adds no refute test.)
20. **Docs runtime.** The new user-guide example runs in the fast tier with explicit cheap
    learners.

## 5. Studies

The tools are validated, not the learners. On laws where a pipeline is known to fail, the tool
must say so, and where it is known to work, the tool must not. One Python study per part. Part A's
study is `learner-assessment-point`, following the refuter-calibration pattern
(`tests/studies/refuter_calibration_point.py` with its design and registry tests). It gets the
pre-run design review of `guide/studies.md` before it runs. The sizes below are the plan's first
computation, and the declaration recomputes them.

Rev 27: Part A's study is cells 2 and 3, on L1 at `n = 1000`, plus P-slow's direct simulation on
L1 at both `n` (rev 28). Law L2, P-mem, the generators, cell 1 and its budget lines are A3's
record and are not declared or run for Part A. The text below keeps them as they stood in rev 26.
Under True status, these bullets are cell 1's machinery and A3's record: "Expected readings from
the direct simulation", the P-mis and P-ins entry rule (the 5% lower bound of the fail
probability), control (a) and (a'), the P-ok retuning paragraph, P-mem on L2, and "Why P-ok's
entry is not a tighter margin or `p_hat_ok`".

Part A's pipeline entry rules, one line each (rev 28):

- P-ok (cells 2 and 3): each direct-simulation reading's 95% interval lies inside its band
  (phase 0: met on L1 at `n = 1000`).
- P-ins (cell 2): its direct-simulation SE ratio's 95% interval lies wholly below its band
  (phase 0: 0.577 on L1 at `n = 1000`).
- P-par (cell 2): each direct-simulation reading's 95% interval lies inside its band, as for P-ok.
- P-mis (cell 3, the declared blind spot): its direct-simulation bias interval lies wholly outside
  its band (phase 0: 1.62 SD on L1 at `n = 1000`).
- P-slow (cell 3): entries (i) and (ii) under True status, from its own direct simulation.

### Laws and pipelines (Part A, with A3's record)

- Law L1: `W = (W1, ..., W4, B1, B2)`, four standard normal and two fair coins, independent.
  Propensity `g(W) = expit(-0.3 + 1.1 (1.2 W1 - 1.0 W2 + 0.8 B1 + 1.2 W3 B2 - 0.6 W3))`, with no
  threshold and no clip: its 5th and 95th percentiles are 0.049 and 0.963 (6.9% above 0.95).
  Outcome mean `0.5 W1^2 + 0.8 W2 W3 + 0.9 W3 B2 + 1(W4 > 0.3) + 0.5 B1 + A (1 + 0.5 B2 + 0.4 W1)`,
  so the ATE is exactly 1.25, with noise `(0.6 + 0.4 |W1|) N(0, 1)`. Law L2: binary `Y` with
  `logit P(Y = 1 | A, W) = c0 + c1 m(A, W)`, `m` L1's outcome mean, and its ATE by Gauss-Hermite
  quadrature over `(W1, W2, W3)` with the threshold and coins summed exactly. The declaration
  searches `c1` over the seven values {0.4, 0.5, ..., 1.0}, in that order; for each, `c0` is the
  one value, found by quadrature, that sets `P(Y = 1) = 0.4`. Each pair is screened with 300
  direct-simulation draws of P-ok, P-mis and P-ins at `n = 1000` on point values, since 300 draws
  cannot carry the full-`R` interval test: P-ok's three readings inside their bands with its
  witness's point value at least `1.5 delta`, and P-mis and P-ins with their failing reading
  outside its band by at least twice its 300-draw half-width. (The screen ran this way in phase 0
  and chose 0.5; its witness part is withdrawn in True status and is not used again.) The first screened pair goes to the
  full-`R` direct simulations at both `n`; if it fails its entry there, the next screened pair is
  confirmed, up to two confirmations. No pair confirmed is a finding reported before the run, and
  L2 then leaves the study rather than its rules changing. The search and two confirmations are in
  the budget.
  - Why this propensity. Rev 7.1's thresholded and clipped propensity (`1(W4 > 0.5)`, clipped to
    [0.03, 0.97]) made every adaptive P-ok biased by 0.5 to 0.6 SD at `n = 1000`: with the true
    propensity and a learned outcome the bias was still -0.24 SD, and with oracle outcome and
    propensity it was 0.04 SD. The bias came from limited overlap meeting outcome misfit, a law on
    which no realistic adequate pipeline exists. The propensity above is one a pairwise-interaction
    logistic model represents, and the overlap stays limited.
- Pipelines. Each is measured once by direct simulation from the true law (`R = 2000` per law and
  `n`), which fixes its true bias, SE ratio and coverage before any tool runs. P-ok's direct
  simulation uses `R = 20000` per law and `n`, because cell 1's fidelity rule subtracts its true
  values (their Monte Carlo error enters every interval) and its false-alarm rate `q_delta` is
  resampled from it. P-par's direct simulation uses `R = 2000` at `n = 1000`. On L1 at `n = 1000`, 200 of the direct-simulation data sets of P-ok and of
  P-slow, and 50 of P-mis, also run the drift tool itself; this is cell 3 (review 4, m1 and N3).
- **Expected readings from the direct simulation.** For each pipeline, the tool's expected
  agreement under a perfect generator is computed from its own direct simulation, not from an ideal
  pipeline (review 3, M2): resample `R = 400` of its direct simulation's pairs (2000; 20,000 for
  P-ok), apply `band_readings`
  at the stopping `V_T`, repeat 10^4 times, and take the both-generator product. This gives
  `p_hat_ok`, P-ok's pass probability, and the fail probabilities of P-mis and P-ins. `p_hat_ok`
  carries the Monte Carlo error of the direct simulation's bias and SE estimates, which at
  `R = 2000` (bias SD 0.022 s) made it run 0.05 to 0.08 low with SD up to 0.16; at `R = 20000` its
  SD is 0.016 to 0.049 (review 4, M2). Its sampling distribution is measured by repeating the
  computation on bootstrap resamples of the 20000 pairs. The fail probabilities of P-mis and P-ins
  get the same bootstrap, and their margin is judged on its 5% lower bound (review 5, N4).
  - P-ok: a cross-fitted TMLE whose outcome Super Learner holds a degree-2 polynomial `GLM` (every
    square and pairwise product of `A` and `W`) and extremely randomized trees (40 trees, leaf
    size 10), with a pairwise-interaction logistic model at `C = 100` for the propensity (the
    true logit is linear plus `W3 B2`, which it represents). Neither outcome class is a
    default generator's (additive splines, boosting), so P-ok is not correctly specified on the
    generated laws. On L1 the polynomial misses only the threshold.
  - P-mis: a TMLE with main-terms `GLM` for both nuisances, biased on these laws.
  - P-ins: an in-sample TMLE with a random-forest outcome, whose SE falls short of its spread.
  - P-mem: a cross-fitted TMLE with a 1-nearest-neighbour outcome, the memorizing pipeline for the
    smoothing control.
  - P-slow: a cross-fitted TMLE whose nuisances are consistent but slow (a `k`-nearest-neighbour
    outcome with `k` growing slowly with `n`, and an undersmoothed propensity), the positive
    control for drift. Its true status rests on the direct simulation alone: a bias that shrinks
    from `n = 1000` to `n = 4000` (review 5, m4). Its propensity must be smooth enough for its SE
    to be usable: a `k`-nearest-neighbour propensity at `k = n^0.2` gave an SE ratio of 3.3 to 3.6
    from extreme weights, so the declaration starts from a `k`-nearest-neighbour propensity at
    `k = n^0.5` under the default propensity bound, and keeps the slow part in the outcome.
  - Every pipeline uses `TMLE`'s default propensity bound, `5 / (sqrt(n) log n)` (0.023 at
    `n = 1000`, 0.0095 at `n = 4000`), which truncates 4.8% and 1.4% of L1's units. Each direct
    simulation prints its truncated share. A fixed bound of 0.01 left P-ok where it was (bias -0.075
    SD and SE ratio 1.11 at `n = 1000`, -0.12 SD and 0.96 at `n = 4000`, 300 draws each), so the
    bound is not what sets P-ok's readings. The mean `Delta(1/2)` is printed as a reading, computed in study code that
    builds P-slow's learners at the full `n`, as the tool does, and trains them on a half share in
    study code rather than through the tool's refit path: each share's rows are drawn by calling
    `_TrainingShare(learner, share=0.5, seed=s, classification=...)._rows(y, None)` with the
    study's own seeds, one seed shared by every role's learner on a refit as `_shared_estimator`
    does, at a fixed 20 draws per share, so `k` is the full-`n` value ("`k` grows with `n`"
    describes the direct simulation's two `n`, not the tool's shares) and the reading does not
    read the tool under test. Tuning uses separate tuning sets of 200 direct-simulation data sets each for P-slow
    and P-ok, disjoint from the cell's: P-slow is tuned on the flag count itself, the quantity
    cell 3 reads, until the tool flags at least 174 of its 200, and `tau` until it flags at most
    10 of P-ok's 200. At those targets the cell goes red about 2% (P-slow, with tuning steps of
    0.03; 5% at steps of 0.01) and 4% (P-ok, with `tau` chosen continuously on the same refits) of
    the time (review 5, M1; review 6, N2). Each retune of P-slow reruns its direct simulation and
    its tuning set.
    - Configuration. The rev 12 pilot ran a P-slow that is not this one: `k = max(5, round(n^0.2))`
      for both nuisances, 5 at both `n`, with the small-`k` propensity this paragraph rules out;
      its SE was 0.297 against P-ok's 0.094 on the same data set, so it was not flagged. The study
      code now fixes the propensity at a `k`-nearest-neighbour fit with `k = round(n^0.5)` (32 and
      63; not a tuning lever) and sets the outcome's `k = round(n^b)` with no floor, from
      `b = 0.3` (8 and 12). The declared lever is `b`, on the grid 0.2, 0.23, ..., 0.5 (0.29 and
      0.32 are the grid points beside the starting value, which tuning reads first).
    - What the flag reads. `Delta` is in units of one fit's SE and takes the sign of that data
      set's remainder change; the flag is two-sided. Review 13 ran the tool on 40 data sets at
      `b = 0.3`: 24 flagged, mean signed `Delta(1/2)` +0.088 SE (SE 0.065), between-data-set SD
      0.41, 16 of 40 negative, with flags on both signs; P-ok flagged 2 of 16 (SD 0.15). A single
      data set's flag reads that data set's drift, whose sign can differ from the population
      trend, so the docs do not describe the flag as measuring how the bias shrinks with `n`.
      Beside the flag count, the tuning set prints the mean signed `Delta(1/2)` with its 95%
      interval, the mean `|Delta|` and the between-data-set SD. The sign check is entry
      condition (ii) under True status, compared with the effect-scale bias change (not each
      `n`'s own SD, in which a rate slower than `n^-1/2` grows).
    - SE condition: in "True status" below.
- True status. Each pipeline's status is the band rule applied to its direct simulation: the three
  `EquivalenceBands` readings at its `R` (2000; 20,000 for P-ok). A pipeline enters the study only
  when its status is clear at both `n`, and the laws are retuned until each one's is. (Rev 29: in
  Part A, the entry rules in the rev 27 note at the head of this section (before "Laws and pipelines") govern, at `n = 1000`; P-slow alone
  reads `n = 4000`, for its entry (i).)
  - P-slow: its true status is a vanishing remainder that matters at `n = 1000`. Entry, with
    levels fixed now: (i) its direct-simulation bias interval at `n = 1000` lies wholly outside
    the bias band, and the magnitude of its effect-scale bias falls from `n = 1000` to `n = 4000`
    with a 95% interval above 0; (ii) the tuning set's mean signed `Delta(1/2)`, read by the study
    code's own refits (above), not by the tool, has a 95% interval that excludes 0 on the side the
    bias change predicts. A fail of either is the fallback below. The tool's own `Delta` is
    compared with the study code's on the same data sets, so a sign defect in the tool shows as a
    disagreement and is diagnosed as a red cell, not absorbed by the fallback. Rule (one cell 3
    test at the 5% level, read first, whether or not P-slow qualifies): over the 400 data sets of
    the P-slow tuning set at the final `b` and the P-ok tuning set, pooled, the least-squares slope of the tool's `Delta(1/2)` on
    the study code's has a 95% interval above 0. It reads agreement data set by data set, which
    the between-data-set spread (SD 0.41 on P-slow, 0.15 on P-ok, against each reading's noise of
    about 0.05) makes strong, so a sign-flipped tool gives a negative slope whatever P-slow's mean
    `Delta`; a mean paired difference would not see a flip when the mean is near zero (review 17).
    Mutation control: the tool's `Delta` negated must fail the rule. A fail turns cell 3 red and
    is diagnosed before anything else in cell 3 is read. Test 14 checks the sign on an exact law;
    this rule is the in-situ backstop.
  - P-slow's SE must not hide drift. The condition's purpose was recorded in rev 14's propensity
    note: the small-`k` propensity's SE ratio of 3.3 to 3.6 shrinks every `Delta` read in SE
    units. The condition is therefore the point SE ratio at `n = 1000`, cell 3's only `n`, at
    most the band's upper edge 1.15. It is the more permissive of the two readings of "usable"
    (the other, inside 0.85 to 1.15, was put to Eric with rev 16 and withdrawn with rev 17 as moot
    on review 14's prediction, below; if P-slow qualifies only at an SE ratio below 0.85, that goes
    back to him before the run). It accepts a short SE, which raises `Delta` in SE units and so helps the positive
    control, and a real slow pipeline shows one too. Cell 3 prints P-slow's and P-ok's SE ratios
    beside their flag counts, and the docs say a short SE flags more readily.
  - Non-levers, pinned now: the drift tool's shares (1/2 and 1/4), its draw rule (5 to 40 draws,
    `DRIFT_MAX_DRAWS`, target half-width 0.05 SE), the propensity's `k = round(n^0.5)`, and `b`'s
    range `[0.2, 0.5]` in steps of 0.03. Only `b` and `tau` (on P-ok's set) are tuned.
  - The likely outcome is recorded before tuning. Review 14 ran the shipped tool on 60 data sets of
    P-slow at each of `b = 0.2, 0.3, 0.4` and 24 of P-ok: P-slow's flag rate was 0.60 to 0.68 at
    every `b`, each 95% upper bound at or below 0.80 against the 0.87 target, and P-ok flagged 3 of
    24, so `tau` must rise, which lowers P-slow's rate further. About a third of P-slow's flags
    were on the opposite sign to the trend. P-slow is therefore expected not to qualify.
  - If no admissible `b` reaches 174 of 200 on the tuning set, or entry (i) or (ii) fails, that is
    reported before the run: P-slow leaves cell 3's rules, its flag rate is printed with its
    interval, and P-ok's false-flag ceiling and P-mis's blind-spot reading still run and are read.
    How the drift check then ships was put to Eric with rev 17, because the outcome is expected,
    and he chose on 2026-11-30: drift ships as a reading, `Delta(1/2)` and `Delta(1/4)` with their
    intervals and the extrapolation and no flag, since the study could not show the flag finds a
    slow pipeline at the declared rate (the alternative offered kept the flag with its measured
    rates quoted). The code keeps the flag until tuning reports; if the fallback triggers, the
    reading change below lands in Part A before it merges. If drift ships as a reading, cell 3's counts at `tau` are printed as a description of the
    reading's spread on P-slow and P-ok and gate nothing; the P-mis blind-spot sentence and the
    `Delta` comparison above stay rules. The text that changes if drift ships as a reading:
    `_learner_assessment.py`'s drift `reading` (the "Flagged" and "Not flagged" clauses go) and
    `would_show` (says what a `Delta(1/2)` interval beyond 0.1 SE suggests, with no verdict),
    `LearnerCheck.flagged` (always `None` for drift), the `drift` row of `nuisance-learners.md`'s
    table (its rule column reads "none; a reading"), the drift paragraph of `validation-methods.md`,
    and 2.3's "Flag" heading.
  - P-mis and P-ins: the 5% lower bound of the fail probability (from the expected readings,
    above) is at least 0.95.
  - P-ok: each direct-simulation reading's 95% interval lies inside its band.
  - Phase 0 results (2026-11-30, `R = 20,000` for P-ok and 2000 for the others, no failed draws;
    `/mnt/project-files/x130/phase0/`). L2's screen failed at slope 0.4 and passed at 0.5. At 0.4
    every band held and the screen's `1.5 delta` point check on P-ok failed (that check is
    withdrawn below); the 300 screen draws are the first 300 of the 20,000-draw run, and the
    fresh 19,700 alone read the same SE ratio (1.077). P-ok holds its bands on both laws at both
    `n`: SE ratio 1.044 (1.034 to 1.055) and 0.977 on L1, 1.077 (1.066 to 1.088) and 0.990 on L2;
    bias within 0.03 SD and coverage 0.936 to 0.949 everywhere. P-mis and P-ins fail their bands on
    both laws: P-mis's bias is 1.62 and 2.80 SD on L1 and 0.68 and 1.19 SD on L2; P-ins's SE ratio
    is 0.577 and 0.606 on L1 and 0.569 and 0.582 on L2. Their entry rule (5% lower bound of the fail
    probability at least 0.95) was computed by review 19: 400 pairs per generator resampled from
    each direct simulation, 1,000 repeats, read by `band_readings` at the stopping truth variance;
    both generators fail, and fail confidently, in 1.000 of repeats in all eight cells. The
    declaration repeats that computation. The 29-draw slope-0.6 file in the L2 output is an
    unused remnant of the screen and is not read.
  - Control (a) against P-ok's fidelity (review 19, M1, replacing the `1.5 delta` witness of reviews
    8 to 10). The nominal tool reports the same reading on every sample, so its fidelity interval
    is `e_k +- t(0.975, 79) tau_k`, with `e_k` the nominal value less P-ok's true value and `tau_k`
    the true value's Monte Carlo SD; its verdict is fixed by P-ok's direct simulation and computed
    now. It fails P-ok's fidelity rule in all four law-and-`n` cells: on L1 at `n = 1000` through
    the SE ratio (`e = -0.044`, interval -0.055 to -0.033), on L1 and L2 at `n = 4000` through
    coverage (`e = +0.014`, upper ends 0.017 and 0.018 against 0.016), and on L2 at `n = 1000`
    through the SE ratio (`e = -0.077`, interval -0.088 to -0.066). The declaration recomputes the
    four verdicts and labels each fail: a departure where `|e_k| - t tau_k > delta_k` (L2 at
    `n = 1000` only), and otherwise a fail that rests on the truth's Monte Carlo term, which a
    larger `R` would remove. What this means: on L1 at both `n` and on L2 at `n = 4000`, P-ok's
    true readings lie within `delta` of nominal, so there the fidelity rule cannot tell a tool
    that tracks P-ok's departures from one that reports nominal readings, beyond that margin. It
    is a property of P-ok on those laws, and the docs say so. A free control (a') adds `1.5 delta_k`
    to the real tool's readings on P-ok's samples, keeping its own scatter, and must fail P-ok's
    fidelity rule in every cell; it reads the rule's power independently of P-ok's distance
    from nominal.
  - Retuning P-ok was piloted before review 19 (L1, `n = 1000`): two TMLE folds instead of five
    read an SE ratio of 1.146 (1.125 to 1.168, 6000 draws), whose interval crosses 1.15; three
    folds read 1.075 (1.042 to 1.110, 2000 draws). P-ok is not retuned: control (a) fails on every
    cell as it stands. The tuning figures earlier revisions quoted for P-ok (SE ratio 1.09 to 1.11
    at `n = 1000`) were 300-draw readings with an interval of about +-0.08.
  - P-mem on L2 is an adequate pipeline: bias 0.122 (0.078 to 0.166) and 0.143 (0.099 to 0.187) SD,
    SE ratio 0.947 and 0.916, coverage 0.919 and 0.911, all inside their bands. With a perfect
    generator it passes both generators 0.05 and 0.007 of the time and never fails confidently
    (review 19, M2). The smoothing control is therefore read on L1 only, where P-mem fails on bias
    (0.387 and 0.536 SD, wholly outside). On L2, P-mem's cell 1 samples are kept and printed as an
    adequate pipeline's readings, with no rule. On L1, P-mem's true coverage (0.882 and 0.879) sits
    at the band's edge, so the control's claim rests on the bias reading and the agreement drop;
    the coverage reading is printed.
  - Why P-ok's entry is not a tighter margin or `p_hat_ok`. Rev 7.1 asked for a 5% lower bound of
    `p_hat_ok`, the both-generator pass probability, of at least 0.7: about 0.84 per generator,
    against 0.904 per generator (0.818 for both) for an ideal pipeline. Tuning found no pipeline
    near it. P-ok's one-generator pass probability was 0.23 to 0.26 at `n = 1000` and 0.29 to 0.32
    at `n = 4000`. A pipeline with the true outcome basis and the propensity's own form (P-par
    below) had an SE ratio of 1.07 to 1.08 at `n = 1000` at every overlap scale tried (0.6, 0.8
    and 1.1, 1500 draws each from two seed blocks; 1.048 at 2000 draws in phase 0), so a conservative cross-fitted influence-curve SE at this `n` is a property
    of the estimator on L1, not of misfit or truncation. A tighter margin on P-ok's readings would
    exclude every pipeline the study can build. `p_hat_ok` is computed and printed.
  - P-par: P-ok with its outcome learner replaced by least squares on L1's own basis
    (`W1^2, W2 W3, W3 B2, 1(W4 > 0.3), B1, A, A B2, A W1`). It is the reference for cell 2 and is
    not read in cell 1. Entry (rev 29): each direct-simulation reading's 95% interval lies inside
    its band at `n = 1000`, as for P-ok.
- `n` in {1000, 4000}.

### Cells

1. **Plasmode fidelity (withdrawn from Part A in rev 27; A3's record).** Real samples per law and `n`: `O = 80` for P-ok and `O = 30` each for
   P-mis and P-ins, with the learned plasmode on each, both generators at 400 draws.
   - Terms. A reading is licensed when the learned plasmode gives it a verdict (its draw count and
     truth variance meet `EquivalenceBands`, as `_learned_plasmode` decides; an unlicensed reading
     is printed and not read here). A reading fails confidently when its 95% interval lies wholly
     outside its band. `delta_k` is three quarters of the 95% half-width of the reading itself at
     400 draws (0.103 SD, 0.069 and 0.021 for a normal estimator at coverage 0.95):
     `delta = (0.075 SD, 0.05, 0.016)` for bias, SE ratio and coverage. A tool that is off by less
     than `delta` is off by less than its own reading's noise.
   - P-ok, fidelity. For each sample `o`, generator `j` and reading `k`, the fidelity error is the
     plasmode's point reading less P-ok's true value from its direct simulation. Rule: for each
     generator and reading, the 95% t-interval of the mean error over the `O` samples, with the
     true value's own Monte Carlo variance added, lies inside `+-delta_k`. The tolerance is a
     declared value, not a theorem. This tests what the tool claims for an adequate pipeline: that
     its readings reproduce the pipeline's behaviour, to within its own noise, on a law learned
     from one sample.
   - P-ok, false alarms. The tool's costly error on an adequate pipeline is a confident fail. The
     predicted rate `q_delta` is fixed before any plasmode runs, from P-ok's direct simulation
     alone: move P-ok's bias by `delta_bias` and its SE ratio by `delta_ratio`, each toward its
     nearer band edge (estimates shifted; SEs scaled), so coverage moves with them; resample 400
     pairs per generator, independently for the two generators; apply `band_readings` with
     `V_T = 0.1 s^2 / 400`, the stopping value; and record whether any licensed reading of either
     generator fails confidently, over `10^4` repeats. The resampling carries the reading's own
     noise once, and no spread is taken from the tool under test. Rule: the count of samples with
     a confident fail is at most the 95% point of the binomial at `q_delta`'s bootstrap 95% upper
     bound over P-ok's pairs. The declaration states the cap per law and `n` (on L1, `q_delta` is
     0.042 at `n = 1000` and 0.045 at `n = 4000`. At the point `q_delta` the 95% binomial point is 7
     of 80 at an SE ratio of 1.089 and 13 of 80 at 1.11; at the bootstrap upper bound, from 2,000
     resamples of P-ok's pairs, the cap at 1.089 is about 10. The declaration states both, and the
     cap rises as P-ok's ratio nears the band edge; phase 0 put P-ok's ratio at 1.044 on L1 and
     1.077 on L2 at `n = 1000`, so the declaration recomputes the caps from those) and the rate at which the rule
     fails a tool with probability 0.9. The rule bounds only false alarms of about `delta`'s size,
     and bounds nothing useful where the shifted reading crosses the band edge. A tool that is off by `delta` on every sample sits at the cap; one
     that also scatters between samples exceeds it, which is a finding about the tool. A perfect
     generator's own rate (about 0.0015) is printed beside it.
   - Mutation controls, from the cell's own runs with no new fits. (a) Nominal tool: every reading
     replaced by its nominal value with the sample's own interval width. It must fail P-ok's
     fidelity rule in every law-and-`n` cell (its verdicts are computed in True status, each
     labelled a departure or a Monte Carlo fail) and the P-ins agreement rule. Its P-mis agreement
     verdict is printed only: the real tool's P-mis agreement cells are expected red, so a fail
     there separates nothing (review 19, m1). (a') Real readings shifted by `1.5 delta_k` on P-ok's
     samples: it must fail P-ok's fidelity rule in every cell.
     (b) Truth replaced by the mean of the plasmode's own refits, so bias reads 0: it must fail the
     P-mis agreement rule. That holds while P-mis's fail share with its bias at zero stays below
     about 0.7 (at 0.85 the control would pass about half the time; on L1 the share is 0.31 at
     `n = 1000` and 0.48 at `n = 4000`, review 9, m2). The declaration checks it on each law from
     P-mis's direct simulation, and where the share's bootstrap upper bound exceeds 0.7, control
     (b) is printed and not read. Each control prints its
     verdict; a control that passes is a red cell.
   - `O = 80`. Each interval's standard error is `s = sqrt(sigma_k^2 / O + tau_k^2)`, with
     `sigma_k` the between-sample SD of the error and `tau_k` the true value's Monte Carlo SD
     (0.007 SD for bias, 0.0061 for the SE ratio and 0.0015 for coverage at `R = 20,000`, the
     reason P-ok keeps its larger direct simulation). The truth term does not shrink with `O`, so
     the rule tests a tolerance a little inside `delta`. At `sigma` equal to the reading's own noise
     (0.052 SD, 0.035, 0.011) and up to 1.3 times it, a mean error of 0 passes each of the 24
     intervals (3 readings, 2 generators, 2 laws, 2 `n`) with probability above 0.9999; the rule
     passes half the time at a mean error of 0.055 to 0.057 SD, 0.034 to 0.036 and 0.012, and fails
     with probability 0.9 at 0.068, 0.045 and 0.015. Those are the tolerances the study actually
     tests, and the docs state them. The smoke run adds five samples of P-ok on L1 at
     `n = 1000` to measure `sigma_k` and the mean errors. If `sigma_k` exceeds 1.3 times the
     reading's own noise, the declaration recomputes these figures; if a smoke mean error already
     exceeds `delta_k`, that is reported as a finding before the run, and `delta` is not widened.
   - P-mis and P-ins: the agreement count is at least the 5% point of the predictive distribution
     of the count, binomial at `p` with `p` drawn from the fail probability's bootstrap
     distribution (at least 0.95 by the margin; review 4, M2). The margin's lower limit, 0.95,
     would give 26 of 30, but the floor the declaration computes is from the measured `p`: P-mis
     (1.62 and 2.80 SD on L1, 0.68 and 1.19 on L2, phase 0) and P-ins (SE ratio 0.57 to 0.61)
     fail every resample under a perfect generator, so
     `p` is 1.000 and the floor is 30 of 30 (29 where `p` is 0.99 to 0.998). A single sample of
     either that passes both generators turns its cell red. The declaration states the computed
     floor per pipeline, law and `n`. In the tuning runs on the revised L1 at `n = 1000` (the thread's tuning notes,
     `x130/study-tuning.md` in the project files), P-mis had bias 1.8 to 1.95 SD and P-ins an SE
     ratio of 0.49; at the declared overlap scale 1.1 review 9 measured P-mis at 1.66 SD (coverage
     0.54) at `n = 1000` and 2.78 SD (0.19) at `n = 4000`. All are far outside their bands, and the
     direct simulations restate them (phase 0, True status; P-ins's SE ratio there is 0.57 to
     0.61, not 0.49).
   - The pilot checks the timing and that the computation runs; it cannot measure an agreement
     rate, so no rule is set from it. The rev 12 pilot (project files `x130/study-pilot/`, one
     sample per pipeline on L1 at `n = 1000`, plus six more of P-mis) found the plasmode
     understates P-mis's bias: against its true 1.66 SD, the bias reading over 7 samples was -0.04
     to 0.56 SD on the smooth generator (mean about 0.24) and 0.13 to 1.32 SD on the rough one
     (mean about 0.58). Main-terms `GLM` is far less biased on a law the generators learned than
     on the true law (a hypothesis from one law). Every one of the 7 samples failed the band rule
     (seed 101 in `pilot.jsonl`, seeds 201 to 206 in `pmis-extra.jsonl`; seed 101's rough bias
     interval was [0.024, 0.229], about 0.03 SD from passing; the verdicts of seeds 201 to 206
     are inferred from their rough bias readings, 0.46 to 1.32 SD, against a nominal half-width
     of about 0.10 SD, since `pmis-extra.jsonl` keeps point readings only). Plan review 12
     modelled those samples: per-sample agreement about 0.97 to 0.99, so at a floor of 30 the rule
     passes about 0.4 to 0.75 of the time on L1 at `n = 1000`. L2 and `n = 4000` (true bias 2.78
     SD) are not measured. If the four P-mis cells were independent at those rates, all four would
     be green with probability about 0.03 to 0.3, so a red P-mis result is the expected outcome.
     That is a prediction from 7 samples, not a rule, and the agreement rule is kept as declared.
   - A red P-mis cell follows the red-cell procedure of method-benchmarking ("Red cells"):
     diagnose it first. Two diagnoses are open now and neither is presumed: the understatement is
     a limit of any law learned from one sample (no defect), or the generators are too smooth to
     carry L1's interactions (a design defect). A defect is fixed and the cell re-runs under a
     fresh declaration that says what changed. A richer generator chosen for realism reasons, with
     its realism check, is allowed; one chosen because P-mis then fails is not ("Never game a
     test"). With no defect found, the cell is published red with an owner row, and the docs state
     P-mis's measured agreement rate with its 95% interval beside the understatement; section 1's
     claim is worded to that rate.
   - Publication policy, declared before the first run: the study declares
     `publication_policy="reporting"` (method-benchmarking: a red scientific result is part of the
     declared evidence), since a red P-mis cell is the expected outcome.
   - Separation rule and merge condition (put to Eric with rev 18, revised in rev 19, adopted by
     him on 2026-11-30 with `L = 0.8`).
     Provenance, stated plainly: no doc makes a claim about how often the plasmode catches a
     misspecified pipeline (`nuisance-learners.md` says no theorem gives it). Rev 17 wrote a claim
     and its level (0.8) together after the pilot; review 15 found its stated source did not exist
     and that it counted any non-pass, which a valid pipeline also shows. Rev 18 changed the event
     to confident fails and, in the same revision, lowered the recommended level to 0.5 without
     saying so; review 16 found that the pilot's confident-fail figure was already known then
     (about 6 of 7 samples, 95% interval 0.42 to 0.996), so the lower level offset the stricter
     event. Rev 19 recommends no level from that history: it puts the stricter 0.8 first, as the
     level first proposed, and shows both power curves below so the choice is made on them.
   - The rule counts the event the scope sentence calls evidence of a problem: a confident fail,
     a licensed reading of either generator whose interval lies wholly outside its band. On each
     of P-mis's four cells (L1 and L2 at `n = 1000` and 4000, 30 samples each) and pooled over them
     (120 samples), two parts: the separation part, P-mis's confident-fail share's two-sided 95%
     Clopper-Pearson lower bound lies above P-ok's upper bound in the same cell (80 samples; 320
     pooled); and the level part, the pooled lower bound is at least `L`. Per cell, P-ok's upper
     bound is 0.045 at 0 confident fails of 80 and 0.262 at 13, so P-mis needs 5 to 14 of 30. The
     level part needs 105 of 120 at `L = 0.8` and 72 of 120 at `L = 0.5`. The level part's pass
     probability against P-mis's true confident-fail rate (review 16):

     | true rate | 0.5 | 0.55 | 0.6 | 0.65 | 0.7 | 0.75 | 0.8 | 0.85 | 0.875 | 0.9 | 0.95 |
     | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
     | `L = 0.5` | 0.02 | 0.16 | 0.54 | 0.89 | 0.99 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
     | `L = 0.8` | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.27 | 0.57 | 0.86 | 1.00 |

     `L` was Eric's to set, from the tool's purpose: how often a clearly misspecified pipeline must
     produce a confident fail for the check to be worth running. Offered 0.8, 0.5, or holding Part
     A until every cell is green, he chose 0.8 on 2026-11-30 ("usually": at least 105 of 120).
   - Mutation control (c), built to fail the separation part with certainty: every P-mis and P-ok
     interval is replaced by one that contains its whole band (from the cell's own readings), so
     no reading fails confidently, P-mis's share is 0 and the separation part fails. The nominal
     tool, control (a), has no confident fails either and must fail the separation part. Control
     (b) is not read against the separation rule: its readability condition was set for the
     agreement floor, and P-mis's confident-fail share with its bias at zero is not measured, so
     its separation verdict is printed only.
   - Prediction from phase 0 (review 19, M3). P-mis's true bias on L2 is 0.68 SD at `n = 1000`
     and 1.19 SD at `n = 4000`, under half of L1's. The rev 12 pilot's design was run on L2 at
     slope 0.5 (`/mnt/project-files/x130/l2-pmis-pilot/`, seeds 301 to 308 at `n = 1000` and 301
     to 304 at `n = 4000`, 400 draws per generator): P-mis failed confidently on 1 of 8 samples at
     `n = 1000` (and that one through a negative bias reading) and 1 of 4 at `n = 4000`. The
     plasmode's bias readings for P-mis on L2 sat between -0.31 and 0.38 SD, with SE ratio and
     coverage readings inside their bands. At rates like these, L2's two cells give a handful of
     confident fails of 60, and the pooled level part (105 of 120) fails whatever L1 gives: the
     separation rule, the merge condition, is predicted to fail. Under the rule's terms neither L2
     nor `L` changes; the prediction goes to Eric before the declaration (2026-11-30), with the
     fail branch below as the outcome it leads to.
   - Scope and fail branch: the rule reads the learned plasmode only. If it holds and no defect is
     found, Part A merges with the agreement cells published red if they are, and the docs state
     each cell's confident-fail and agreement rates. If it fails, Part A does not merge with the
     learned plasmode's docs claim: either the plasmode is withdrawn from Part A (the other tools
     merge, if Eric agrees) or the tool is redesigned under a fresh declaration.
   - When the agreement rule is red, mutation control (b), which must fail that rule, cannot
     separate the real tool from the mutated one; its verdict is printed and is not read as
     support. The separation rule above then carries the comparison.
   - Printed with no rule, per law, `n` and generator: the mean reading of P-mis's failing reading
     (bias) and of P-ins's (SE ratio) over their samples, each with its 95% t-interval, beside the
     pipeline's true value from its direct simulation. The bias is printed three ways, since part
     of the understatement can come from the two SDs: in SD of the plasmode's draws, on the effect
     scale, and the two SDs themselves (the plasmode's mean draw SD and the direct simulation's).
     The pilot read P-ins's SE ratio at 0.67 to 0.71 against a true 0.577 (phase 0), also understated. Also
     printed: each pipeline's share of samples with a confident fail and its share passing each
     generator, beside P-ok's, so the docs can say how far the verdict separates them.
   - Control, the smoothing reason: P-mem with `covariates="empirical"` against the default
     smoothing at the `h` the rule chose, with the sibling share at that `h` recorded. The claim
     tested is that exact copies flatter a memorizer under cross-fitting: the tool's coverage
     reading for P-mem rises toward its band without smoothing, and its agreement with P-mem's true
     status drops by at least 0.2. Red-cell readings declared now. If it does not drop at a
     sibling share of at most `epsilon`, the docs drop the memorization claim, keep smoothing as
     the default only for realism, and state no reason beyond what the two-sample test on `W`
     reads. If the rule ended at `2 h_Scott` with a share above `epsilon` (not expected on L1 by
     review 4's computation), the cell is read at that share, a non-drop is reported as
     inconclusive for the claim, and the declaration changes L1's covariates before the run rather
     than after.
2. **Subsample readings.** Law L1, `n = 1000`, `R = 120` per rung (the top rung 0.7 and the
   small rung `b = 200`, fraction 0.2). The ladder gives no verdict (section 2.2), so this cell
   measures what the reading shows and checks that it still separates a real failure.
   - Readings: `O = 200` data sets of P-ok and 100 of P-par. For each, the centre (mean of
     `log rho_hat_D`) and the spread (its variance less the chi-square part `1/(2(R - 1))`), with
     bootstrap intervals, and the rejection rate at the 0.7 rung with its binomial interval.
     The docs quote these rates as the rate at which the reading rejects a valid pipeline on L1.
     The geometric mean of `rho_hat_D` is printed beside each pipeline's directly simulated
     `sd(psi_n)/E[SE]`.
   - Real failure: P-ins (in-sample random-forest outcome on L1), whose direct simulation puts its
     SE ratio far below the band (0.57 to 0.61 in phase 0), on `O = 200` data sets. Rule: its rejection rate
     at the 0.7 rung exceeds P-ok's, with the two rates' 95% intervals disjoint, and is at
     least 0.80. The pilot measures P-ins's `rho_hat`, and the declaration retunes P-ins if its
     rate would fall short.
   - Arithmetic check: P-ok with the stored SE scaled by 0.8, which moves every data set's `rho` by
     exactly 1.25. Each data set's reading must equal 1.25 times its unscaled one to rounding. This
     checks the reading's arithmetic only.
3. **Drift.** Law L1, `n = 1000`, the drift tool run on 200 direct-simulation data sets each of
   P-slow and P-ok and 50 of P-mis (above). The flag probability given a data set cannot be
   observed (estimating it from each data set's `Delta_hat_D` counts the share-draw noise twice;
   review 4, m1), so the cell reads the share of data sets the tool flags, against each
   pipeline's true status from the direct simulation.
   - P-slow, positive control (status: a vanishing remainder that matters at `n = 1000`, True
     status (i) and (ii); the flag reads each data set's drift): at least 161 of 200 flagged, so the
     two-sided 95% Clopper-Pearson lower bound is at least 0.74 (review 5, N2). The control cannot
     pass by never flagging (review 2, M2).
   - P-ok (status: inside its bands): at most 19 of 200 flagged, so the two-sided 95%
     Clopper-Pearson upper bound is at most 0.15. This and the P-slow rule are read only while
     drift ships as a flag (True status, P-slow's fallback).
   - The tuning targets (174 and 10 of 200 on the disjoint tuning sets) give these rules margin.
   - If P-slow did not qualify (True status, above), its rule is not read: its flag rate is
     printed with its interval, and the cell reads P-mis's blind spot and, while drift ships as a
     flag, P-ok's ceiling. The check then ships as a reading (Eric, 2026-11-30;
     True status).
   - Printed beside each count: the mean signed `Delta(1/2)` with its 95% interval, the mean
     `|Delta|`, the between-data-set SD, the share of flags on each sign, and the pipeline's
     direct-simulation SE ratio.
   - P-mis, declared blind spot: drift is expected not to flag it, and the reading must print the
     blind-spot sentence on every sample. A flag rate near zero here is the declared reading, not a
     red cell.
4. **Calibration slope.** Exact-law unit tests cover it (section 4, test 16). No study cell.

Budget, rev 28 (Part A: cells 2 and 3 and P-slow's direct simulation), at the tuned P-ok's 0.8 s
per fit at `n = 1000` (the other pipelines are faster, P-par 0.05 s). Phase 0's direct simulations
of the other pipelines have run and are read; each cell refits its data sets' base pipelines once
more inside the cell.

| part | fits | CPU-h |
| --- | --- | --- |
| cell 3: (200 P-slow + 200 P-ok + 50 P-mis) x up to 80 share refits, plus two tuning sets of 200, at `n = 1000` | up to 68,000 | about 10 |
| cell 3, the study code's `Delta(1/2)` for the slope rule: 400 tuning data sets x 20 share refits | 8,000 | about 1 |
| cell 2: (200 P-ok + 200 P-ins + 100 P-par) x 240 subsample refits at `n = 1000` (the scaled-SE check reuses P-ok's refits) | 120,000 | about 14 |
| P-slow's direct simulation on L1: 2000 at `n = 1000` and 2000 at `n = 4000` (a nearest-neighbour pipeline) | 4,000 | about 1 |
| base refits of the cells' data sets (cell 3's 450 and the tuning sets, cell 2's 500) | about 1,350 | under 1 |
| total | about 201,000 | about 26, plus any P-slow retunes (about 24,000 fits and 5 CPU-h each; review 6, N1) |

Rev 26's budget, A3's record: cell 1 at about 222 CPU-h, the direct simulations at about 39
(run in phase 0), the L2 search at about 18, the smoke at about 1 and the smoothed-law truths, for
about 304 CPU-h in all.

The declaration recomputes the table. Pilot first (Eric, 11-29): the drift and ladder tools on one
sample per pipeline at `n = 1000` with timing, before any brief.

Parts B, C and D each declare a study of the same shape on their laws at their plan revision.

## 6. Plots and assessment

No estimator, engine, target, estimand or support-key value is added, so `KINDS` in
`tests/unit/_capability_sweep_support.py` and the plot result matrix gain nothing. The row adds
one diagnostics operation and the subset ladder (rev 27: the refutation test and the public law
left with the learned plasmode; their column below is A3's record). Their answers per family of
`ASSESSMENT_CAPABILITIES` (`test_assessment_contract.py:272-281`):

| family | `learners` | `learned_plasmode` (A3's record) | subset ladder |
| --- | --- | --- | --- |
| `point`: `TMLE`, presets, `CTMLE`, `DRTMLE`, binary or categorical treatment | supported (Part A; tests 14 to 16) | supported, binary or categorical arms (Part A; tests 1 to 12); continuous dose, observation process, clusters refused until Part B | supported (test 13) |
| `point`: `TMLE`, presets, `CTMLE`, `DRTMLE`, a continuous dose (alone or in a vector treatment) | refused `IMPLEMENTATION_GAP` X130 until Part B (rev 28) | refused until Part B | scalar `subset` as today; ladder refused, same |
| `point`: `AdaptiveIPTW` | refused `API_REDIRECTION` (TMLE estimators only) | refused, same | scalar `subset` as today; ladder refused, same |
| `longitudinal`: `LTMLE` and its survival variants, `SDR`, `IPSI` | refused `IMPLEMENTATION_GAP` X130 until Part C | refused, same | scalar `subset` as today; ladder refused, same |
| `longitudinal`: `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula` | refused `API_REDIRECTION` (TMLE estimators only) | refused, same | scalar `subset` as today; ladder refused, same |
| `structural` | refused `API_REDIRECTION` (TMLE estimators only) | refused, same | scalar `subset` as today; ladder refused, same |
| `augmented_trial`, `effect_modification`, `continuous_survival`, `continuous_longitudinal`, `dose_response`, and `mediation` once X5 merges | refused `IMPLEMENTATION_GAP` X130 until Part D | refused, same | scalar `subset` as today; ladder refused, same |

The ladder follows the other learner tools on the Part C and Part D families. Its small rung
reads a root-n scatter only where the family's subsample keeps the unit of independence and the
target's own row structure (whole trajectories, whole clusters of follow-up), and no Part A test
or study checks that on those families; each part adds the ladder with its own tests. The scalar
`subset` test is unchanged there.

`exposure_ranking` and `CausalStudy` results have no static capability rows: they answer through
the candidate (point) results they hold, so they route to the point rows and need nothing new.

Plots: `LearnerAssessment.plot()` is new and draws the drift ladder; its unit test checks it. Rev 27
removed its plasmode panel. Sensitivity operations read nothing the new tools
change, so they are unchanged.

## 7. Docs

Rev 27: the docs carry no learned plasmode. `nuisance-learners.md` says it was withdrawn after a
pilot and that A3 plans its redesign, and the roadmap entry lists A3. The bullets below on the
learned plasmode, the learned law, the drawn copy in `learner-choice.ipynb`, and sources [1] to
[6] and [9] are A3's record, and [10] is Part B's. `references.md` keeps [7] (Politis and Romano) and [11]
(Franklin et al.), whose entry now names the existing `plasmode` only (rev 28, review 21 m2).

The three principles of the header are stated in full once, in the new `methods-learners.md`
section "Choosing and checking learners", which presents the tools as the third. Every other
page below that describes learners says in a sentence that the user picks and validates them and
links there (the decision's "a page that describes learners says that the user picks and validates
them, and points to the tools"); the references, roadmap and API pages do not repeat it. X129 owns
the framing of `nuisance-learners.md` (review 5, m3).

- User guide `refutation.md`: "Check against a known answer" gains the learned plasmode. "Every
  test and argument" (`:516`) and the per-family table (`:395-398`) gain `learned_plasmode`,
  `learned_law` and the tuple `subset_fraction`. The subset sentence (`:72-75`, "the pass or fail
  still reads the largest share") says instead that a tuple prints a reading at each fraction with
  no pass or fail, and that the scalar gives a pass or fail only on the fits whose rows still
  license it (point and longitudinal fits get a reading, section 2.2; the continuous-survival rows keep
  their verdict, since their pilot confirmed no excess).
- User guide `methods-learners.md`: a new section "Choosing and checking learners", which X129
  asked for. It leads with `learners()` and says what each check can and cannot show, including
  drift's blind spot and the plasmode's limit. The limit is stated with cell 1's printed readings
  (not the pilot's): the plasmode reads a pipeline on a law learned from the data, so a
  misspecified pipeline can look much less biased there than on the true law, and an SE that is
  too small can look less short. A reading wholly outside its band is strong evidence of a
  problem; a reading not
  shown inside its band is common for a valid pipeline; neither a pass nor the size of a bias
  reading bounds the pipeline's bias (2.1).
- User guide `assessment.md`, `results-assessment.md` and `run-time-and-memory.md` (the refit
  costs). `run-time-and-memory.md` says that `refute`'s checkpoint covers the learned plasmode but
  not the 240-refit subsample ladder until roadmap X130 (A2), and that `learners()` takes no
  checkpoint, so a long plasmode or ladder run that must resume goes through `refute`.
- Technical reference `validation-methods.md`: the learned law, its truth and variance, the
  subsample ladder (a reading) and the separation cell 2 measures, the point `subset` test as a
  reading with the pilot's rate, the drift reading and its extrapolation, each with its limit, and
  the refuter-table row a test enforces.
- Technical reference `nuisance-learners.md`, "The checks that exist" and "What the checks do not
  establish": point to the new tools. X129's rewrite of the second section owns its framing; this
  row adds the tool list only.
- Technical reference `scope-and-refusals.md`: the new refusals.
- Technical reference `evidence.md`: the new study's instrument.
- API: `docs/api/sensitivity-validation.md` and `docs/api/object-index.rst` (`LearnedLaw`,
  `Generator`, `FrozenLearnedLaw`, `LawTruth`, `RealismTest`, `LearnerAssessment`, `LearnerCheck`);
  `docs/api/results-assessment.md` (`DiagnosticsFacade.learners`).
- Example: `docs/examples/learner-choice.ipynb` gains a short `learners()` section and a drawn copy
  run through `CoverageStudy`.
- `docs/references.md`: sources [1] to [7] and [9] to [11].
- `docs/roadmap.md`: an X130 entry opens with Part A's PR and leaves with Part D's.
- The handoff runs `python -m tests.docs_impact --worktree` and fixes what it lists.

## 8. Order of work and dependencies

1. Plans PR: this revision. A repeat plan review, then remediation until clean.
2. Part A implementation on `claude/project-thread-2q1eja`, implementation review, study pilot,
   study declaration and design review, runs (cloud or local per `guide/studies.md`),
   registration, docs review, PR 1, merge on green.
3. Part A3 (the learned plasmode redesign): plan revision and review, a separating pilot, then
   the same steps. Part B plan revision and review, then the same steps. Parts C and D likewise,
   in that order; their learned-law pieces wait for A3.

Dependencies: X129's Path B plan supplies the Donsker marker the overfit gap names and the docs
framing of `nuisance-learners.md`. Part A does not wait for it: the gap prints without the marker
until it exists. Both rows write the new `methods-learners.md` section, so whichever lands second
merges into the other's text (review 6, N4). Fix-18 (classifier ratio) is the
motivating case of Part B's balance check and does not block it.

## 9. Open questions

- **Q1. Families beyond point and longitudinal.** Settled (coordinator, 2026-11-29): Part D of
  this row.
- **Q2. Default draws** (A3's record). 400 per generator for users (the generated tests' calibrated minimum,
  `DEFAULT_BAND_REPLICATES`), with the cost shown first by `plan_only`. Agreed in review 1.
- **Q3. Two generators by default** (A3's record). Yes. A single generator's reading is known to depend on its
  class ([1] sec. 6.1.1), and the study's P-ok avoids both classes. Agreed in review 1.
- **Q4. Drift flag threshold.** Open until the pilot: `tau` on `Delta(1/2)` starts at 0.1 SE and is
  fixed in the declaration on P-ok's tuning set (at most 10 of 200 flagged), with P-slow tuned on
  its own (at least 174 of 200),
  section 5, cell 3.
