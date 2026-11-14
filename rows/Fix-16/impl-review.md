# Fix-16 implementation review

**Verdict: merge after fixes.** 1 blocker, 1 major, 5 minor, 1 nit.

Reviewed `git diff 80895cf...a081220` (cleverly-tmle `claude/project-thread-jl10mo`) against plan rev 2.1
(section 12 overriding), plan-review.md, plan-review-2.md and progress.md. The accepted items listed in the brief
were not re-raised. Known open items (study, evidence.md row, full row sweep and summary contract) are not reported.

## Verified, no finding

- **Plan conformance.** Every item in plan sections 2 to 6 and 12 is built: carriers and `law`, both refusals with
  the 0/1 and constant-weight exemptions, every entry in 2.1 item 2, the point `"sample"` route (`TiltedPropensity`,
  v = w / g0 at the observed arm, mean one on each training fold, the same folds, clusters and clip as the estimated
  branch), IPSI and policies on the estimated path, the 2.4 refusals, the 12.5 refusal of an unweighted learner, the
  per-node predicates at every longitudinal site in 12.4 and 12.7, tilted retention fitted per node and kept out of
  pooled censoring, and the g-formula natural draw. Nothing outside the plan changed apart from the
  `known_sample` repeats witness, which supports the keyword's EACH_DRAW witness.
- **Refusal texts** match plan 2.3 and 2.4 word for word (`KNOWN_WEIGHTED_LAW_REFUSAL`, the shared
  `_SAMPLE_ALTERNATIVE`). The 12.5 alternative is reworded but carries the same meaning. W1 and W11 pin the text.
- **Signs, masks and folds.** The point route: `searchsorted(arms, treatment)` gives the observed arm. Longitudinal
  nodes: weights are zero off `fit_at`, and `fit_at = at_risk & fit_rows`. `cross_fit_companion` normalises over
  `train[mask[train]]`, so normalisation is per fold and over the at-risk rows only. `groups=data.cluster` is passed.
  `_composed` and `_composed_retention` normalise over the levels. The g-formula tilt weights are zero off `rows`.
  `_tilt_weights` refuses a declared zero, and the preflight refuses a retention of 1 for a unit that left.
- **Traces run here.** (1) Point, cross-fitted, 5 folds, 800 clusters, law SW of 12.1 with logistic learners: runs,
  `treatment_mechanism="estimated"`, `tilt_effective_n` recorded. (2) LTMLE, SDR and IPSI on the censored SMART law
  with declared A1, A2, C1 and C2: exact (W10, which passed). (3) IPSI: x1, x2 and x12 exact. (4) g-formula natural
  draw: the analytic SE matches a 300-replicate nonparametric bootstrap. With a node-2 tilt (`Incremental(3)`) and a
  `GLM()` learner the SE is 0.013622 against 0.013601. With a node-1 tilt it is 0.014285 against 0.014223. The
  g-formula arithmetic is therefore right; finding M1 is about its test.
- **Pattern search (check 6).** Every reader of `known_treatment` and `known_mechanisms` in `src/` was classified.
  Those that decide inference, status or evidence use the predicates: `tmle.py` treatment_mechanism and the bound
  check, `_support.py` 600/781, the `_known_factors` support key, the summary header, the fingerprints, `ep.py`,
  `effect_curves.py`, `targeting_curves.py`, `evalue.py`, `positivity.py`, `iptw.py` 913/1062,
  `known_product_refusal`, `_resolve_tilts`, the `study.py` tilt availability, and `_mechanism_declared`. The raw
  readers left are refusals that hold under both readings: `composite.py` 544/660, `dose_response.py`, `ctmle.py`,
  the omitted-variable benchmark (12.8), the policy-classifier refusal, `_refuse_unidentified_regimens`, the
  hazard-process and simulated-confounding refusals, `drift.py`, and `refute.py:2310`. The others are
  carriers and keys (`frequency.py`, the `study.py` held-column readers) or are unreachable under `"sample"`
  (`_support.py:556`, `composite.py:140` with a guard). `treatment_fits` is left `None` under `"sample"`, so the
  plug-in omitted-variable SE refuses ("unrecorded") instead of reading the raw classifier without g0. That is the
  correct conservative outcome.
- **SequentialIPW.** `TiltedNodeModel` makes `mechanism_reads_parametric` false, so no stacked-equation SE reads a
  tilt as a GLM factor (W12 tests this).
- **Check 3(a), longitudinal witness strength.** Adequate for the sequential estimators. The node code is shared
  across nodes. Node 2 (non-constant g2) makes g0-side errors visible: a dropped g0, v = w, or the wrong arm index
  each give g2² or 1/2 in place of g2. Node 1 and C1 (r1 = 0.75 at L0 = 0, a weight that reads A1, C1 and L1) make
  classifier-side errors visible: training rows, `fit_rows`, v. I reran a mutation that drops g0 in `_composed`; it
  fails 5 tests (LTMLE, SDR, IPSI, two W12). The file was restored and its sha256 verified. An optional strengthening
  needs no law change elsewhere: give the weight a factor that reads A2 where observed, for example `(1 + A2 * L1)`.
  Node 2 would then carry a non-trivial tilt and a non-constant g0 together. The gap that matters is the g-formula
  path (M1), not LTMLE, SDR or IPSI.
- **Check 3(b), retention at the plan's history.** The convention is moot for the shipped estimators. Each one
  reads a retention factor only on rows that follow the plan through t, and there the plan's history is the observed
  one. The implementer measured a difference of exactly 0. The mechanism-level witness
  (`test_w10_the_tilted_retention_is_read_at_each_plan_s_history`) pins the plan convention, which is the right level.
- **Plots and assessment (check 7).** Kinds `tmle_known_sample_weights` and `ltmle_known_sample_weights` are in
  `KINDS`. `test_sweep_coverage.py` and `test_plotting_result_matrix.py` have no new exemption and pass. A run here
  of those two files plus both new test files gave 265 passed. `test_sample_plots` and `test_sample_operations`
  reach every plot and operation in section 6.
- **Project rules.** No alias, migration code or backfill. The private `_nuisance.py` docstring follows that
  module's existing style. The study-module edits are result-neutral `mechanism_law="target"` additions, and the
  Python hashes they touch are not gated. Tolerances: 1e-9 on exact laws, a 1e-3 miss threshold.
- **Docs, conditions present.** These docs state that the interval needs both nuisances consistent at a product
  rate, that the fit is not efficient in the known-g0 model, and the corrected W3 reading (`"sample"` is exact on
  the case-cohort law for any positive g0, and the reading decides what the interval needs): the module docstring,
  `TMLE.fit` and `LTMLE.fit` docstrings, point-treatment-tmle.md, longitudinal-tmle.md and the reader page.

## Findings

### B1 (blocker): the reader page's `"sample"` example is a `"target"` case

`docs/user-guide/data-design.md:137-141`. "Pass `mechanism_law="sample"` when the declared chances hold in the rows
you have … A non-response weight is the usual example: everyone was randomized, people answered the follow-up survey
at rates that differ by arm, and the weight scales up those who answered."

Failing state: the rows analysed are the respondents and the weight is 1/P(R = 1 | A, W). Among respondents,
P(A = 1 | W, R = 1) = 0.5 π(1, W) / (0.5 π(1, W) + 0.5 π(0, W)), which is not 0.5 when response differs by arm. So the
declared 0.5 does **not** hold in the rows you have. It holds in the population the weight restores, which is the
`"target"` reading. If non-respondents stay in the data with weight 0, then E[w | A, W] = 1 and the two readings
coincide. Either way `"target"` is correct and gives the stronger guarantee, while the page steers the most common
weighted-trial case to the weaker fit. The fit stays consistent, because the `"sample"` product equals P_w for any
positive g0, but the statement is false.

Smallest fix: move non-response weights to the `"target"` paragraph, as randomization before the sampling that the
weights undo. Give `"sample"` the case the plan means: the randomized rows are the ones you have, and the analyst
applies a weight built after assignment that reads the treatment and is not meant to restore the randomized
population, such as an analytic weight on (A, W). Re-run the reader review and the prose procedure for the page.

### M1 (major): the g-formula `"sample"` path has no test of its variance term or its estimate

`src/cleverly/longitudinal/gformula.py:799-836` (`draw_score` offset, `_offset_score`) and 1399-1411 (tilt weights,
normalisation). `test_w10_the_g_formula_draws_the_natural_treatment_from_the_tilted_law`
(`tests/unit/test_known_mechanism_weights_longitudinal.py:542`) uses `WeightedCellClassifier`. That learner is not a
GLM, so `model.stack and model.is_glm` skips the score, and `_offset_score` (binomial and multinomial branches) is
never executed in the suite. The test checks the composed law only at the observed histories, not the estimate.

Failing state: deleting the offset from `draw_score`, or the `- shift[:, 0]` term, changes the reported SE of every
g-formula `"sample"` fit with the default `GLM()` learner, and no test fails. My bootstrap check shows the current
code is right, so this is a gap in evidence, not a wrong number.

Smallest fix: add a fast test that compares `FittedModel.draw_score(x, drawn, offset=log g0)` with a central finite
difference of the composed log-likelihood in the coefficients, for a binary and a three-level node. Add an
estimate-level check of a `"sample"` g-formula fit with `GLM()` at a node whose declaration reads baseline only
(node 1). There the simulation redraws nothing the declaration reads, so the estimate can be compared with the
`"target"` fit on a law where the readings coincide, or with the longhand truth.

### m1 (minor): no per-node Kish ESS of v (plan 12.11, check 8)

`src/cleverly/longitudinal/sequential.py:2180` (`_categorical_node`) and 1669 (`_retention_factor`). Only the point
route records the ESS (`_nuisance.py:2446`, `diagnostics["tilt_effective_n"]`). Plan 12.11 asks for the ESS of v,
and v exists per node. It is the overlap diagnostic for the tilt, and the longitudinal study cell (12.2, ESS ≥ 0.5 n)
needs it. Fix: record `effective_sample_size(weights[fit_at])` per tilted node beside the node's diagnostics, or on
the mechanism, and assert it in one W10 test.

### m2 (minor): the per-fold mean-one normalisation of v has no test

`src/cleverly/estimators/_nuisance.py:1178-1181`, and the same flag in `sequential.py` and `gformula.py:1410`. Every
test learner on these paths (`WeightedCellClassifier`) is invariant to the weight scale, so removing
`mean_one_weights=True` fails nothing. The study's default-penalised `LogisticRegression` is not invariant. Fix: a
spy on `fit_on_rows` asserting that the training-row weights have mean 1 in each fold, on a cross-fitted point fit
and one longitudinal node.

### m3 (minor): longitudinal-tmle.md misstates where a treatment factor reads its declaration

`docs/technical-reference/longitudinal-tmle.md:1591`: "A treatment factor reads both at each plan's history."
`_categorical_node` composes every plan's prediction with `declared`, which is the observed-row matrix
(`sequential.py`, `_composed(declared, values)`). This matches the `fit_mechanism` docstring ("with g0_t read at the
observed row"). The two coincide on the rows that follow the plan, which are the only rows read. Fix: "A treatment
or retention factor reads the classifier at each plan's history and the declaration at the observed row."

### m4 (minor): `available_methods` reports methods that refuse a `"sample"` design at fit

`src/cleverly/study.py:6045` (`_adaptive_iptw_refusal`) and the `drtmle` record (5835-5842). On a `CausalStudy`
whose design has non-constant weights and `mechanism_law="sample"`, `adaptive_iptw` and `drtmle` (whose default
guard is non-empty) are listed as available, and the fit refuses with `KNOWN_SAMPLE_*`. The study holds its data,
which the longitudinal tilt availability already reads (`divided_treatment_at(self._study.data, …)`), so the reason
progress.md gives ("cannot know weights are non-constant") does not hold for a study. Fix: return
`KNOWN_SAMPLE_ADAPTIVE_IPTW_REFUSAL` when `data.known_treatment is not None and not divides_by_declaration(data)`,
and do the same for the DRTMLE record, noting that `guard=()` still fits.

### m5 (minor): the causal-reading caveat does not name the failing case

`docs/technical-reference/point-treatment-tmle.md:1304-1308` and `data-design.md:166`. Plan section 3 (M8) says:
under `"sample"`, a weight that reads Y breaks A ⊥ Y(a) | W under P_w, so Psi(P_w) has no causal reading without
another argument, while a weight on (A, W) keeps it. The text says instead that the parameter is causal "only when
the weights describe how that population was sampled … when the sampling fractions are known". That condition is
the `"target"` situation, and the text never says that `"sample"` with a Y-reading weight loses the reading. Fix:
add one sentence to each page. Under `"sample"`, randomization in the rows as drawn does not carry over to the
weighted population when the weight reads the outcome. A weight that reads only the treatment and covariates keeps
the causal reading.

### n1 (nit): placebo report wording under a tilted retention

`src/cleverly/validation/refute.py:5335`. When `_placebo_law` returns `"sample"` (a tilted retention), the placebo
treatment nodes are estimated tilts, but the detail says "The refit keeps a known mechanism: the placebo law's own
kernel". Fix: use the divided predicate in `_declares_known_treatment`, or reword the detail for that case.
