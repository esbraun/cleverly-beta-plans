# X82 part F plan: simulated common cause (rev 3)

- Row: X82 part F (TRACKER row 31). Absorbs X47, X48, X66 (a), (b), (d), (e), (g), (i) and the
  shipped part of (f), and X11 (o).
- Sources: `X82-plan.md` rev 5 section 5.8 and the part F row of 7.1; cleverly-tmle
  `docs/roadmap.md` X82 "Part F: simulated common cause" (merged in #390, main cc213462);
  `docs/technical-reference/hard-stop-review.md`, "Simulated confounding" (rows F8 to F15, F23,
  F27).
- Base: cleverly-tmle main cc213462. Branch `claude/project-thread-onvakz` in both repos.
- Thread: "Simulated common cause (X82 part F)", cmsg_01SGEzGjUnRawkmyRzYxJfL9YAS5cwiACDNo8cn2m1KS1M.
- Studies: none. Section 7.1 of `X82-plan.md`: "No study reads the replay (n3)". Every output
  stays descriptive (L0), as the shipped surface is. No interval claim.

## Revision 3

Rev 3 (2026-10-22) records two changes from the X82 planning thread, made after F2 merged
(cleverly-tmle #399).

| change | where |
| --- | --- |
| F3 splits into F3a, the estimator gate of (e) and (g), (a) and (b), and F3b, the (i) off-axis rows | 2 |
| (d) moves to the new roadmap row X85. A risk-ratio tilt has no typed study request, so no fit carries the backdoor identification that the surface reads. The typed requests are a study-API feature, not an X82 gap. F3a rewords `_refuse_risk_ratio_tilt` to name that blocker and cite X85. X85 lifts it and adds the policy-reading replay of section 6, row (d) | 1, 2, 6 |
| An (i) row whose fit has no typed study request upstream follows the rule of (d): a refusal that names the blocker, and its own roadmap row | 6.1 |

## Revision 2

Rev 2 takes in the plan review (plans `X82F-plan-review.md`, #336) and the F1a implementation
review of cleverly-tmle #393.

| finding | where |
| --- | --- |
| B1, and the per-component rule from the implementation review | 3.2 refusal row |
| M1 | new section 6.1 |
| M2 | 6, row (e), (g) |
| m1, and the exact separation test from the implementation review | 3.3 separation row |
| m2 | 4.3 comparable-scale row |
| m3 | 4.1 report row |
| m4 | 5 nested-flips row |
| m5 | 6, row (d) |
| m6 | 7 row-index row |

F1a ships in cleverly-tmle #393. It also fixed a multi-arm PAR and PAF alias check.

## 1. What ships today

`cleverly.sensitivity.simulated_confounding(result, estimand, *, grid, benchmark_covariates,
random_state)` draws one standard-normal latent `U` per row (tagged child seed 3), flips a binary
treatment in the upper latent tail with probability `s`, shifts a dose by `k_A U`, flips a binary
outcome or shifts a Gaussian outcome by `-k_Y U`, and refits the stored estimator per cell. The
request validator `_simulated_confounding_request.py` holds an ordered fit-wide rule table
(`_FIT_WIDE_RULES`) shared with the assessment capability row, so a refused fit is never
advertised.

The rows of part F lift these refusals:

| refusal (today) | part | PR |
| --- | --- | --- |
| `_MULTI_ARM_REFUSAL` | point (a) | F1a |
| `_CLUSTERED_REFUSAL` | point (b) | F1a |
| categorical calibration refusal in `_calibration_refusal` | point (c) | F1a |
| `_ESTIMATED_WEIGHT_REFUSAL` | point (d) | F1a |
| `_MISSING_OUTCOME_REFUSAL`, `_MISSING_TREATMENT_REFUSAL` | point (e) | F1b |
| `_INTERMEDIATE_REFUSAL` | point (f) | F1b |
| per-cell failure when a Gaussian shift leaves `q_bounds` | point (g) | F1b |
| `_LONGITUDINAL_REFUSAL` | longitudinal latent | F2 |
| MSM link refusal and regime-class refusal in `fixed_replay_refusal` | further (a), (b) | F3a |
| `_refuse_risk_ratio_tilt` | further (d) | X85 (rev 3); F3a rewords it |
| `_refuse_binary_estimator`, `fixed_replay_refusal` non-TMLE branch | further (e), (g) | F3a (gate), Part I (witness) |
| `check_only_declared_axis` and target-set refusals off the arm and policy axes | further (i) | F3b |
| `_refuse_learned_rule`, `LEARNED_RULE_REFIT_REFUSAL` in `refute` | learned rules (o) | F4 |

## 2. PR split and order

| PR | content | depends on |
| --- | --- | --- |
| F1a | point laws (a) to (d) | main |
| F1b | point laws (e) to (g) | F1a (shares the request and cell changes) |
| F2 | longitudinal time-fixed latent | the longitudinal replay that part C adds (asked in the part C thread 2026-10-22); F1b |
| F3a | further replays (a), (b); the estimator gate of (e) and (g) | F2 |
| F3b | further replays (i) | F3a |
| F4 | frozen-rule replay for learned rules: `simulated_confounding` and the `refute` tests that refit | F3b |

Each PR: fast unit tests with a witness and a mutation control per row, refusal constants and
roadmap rows changed in the same commit, the user-guide and technical-reference sentences that
name the old refusals, the prose ledger, `nox -s docs`, an Opus medium implementation review, then
an admin merge on green test jobs.

## 3. F1a: point laws (a) to (d)

### 3.1 (a) Multi-arm treatment: pairwise swap

| item | contract |
| --- | --- |
| scope | a categorical treatment with `K >= 3` arms (a one-column treatment; a vector treatment keeps the binary-component rule) |
| declaration | the pair `(a, b)`. A two-arm contrast alias (`ate[a vs b]`, `att`, `atc`, `rr`, `or` on the arm axis) declares it. An arm-mean alias `ey[a]` needs the new keyword `arm_pair=(a, b)` with `a` the reported arm. A given `arm_pair` that disagrees with the contrast alias is a `ValueError` |
| law | `M = 1{U >= -Phi^{-1}(s)}`; on rows with `A in {a, b}` and `M = 1`, `A' = b` where `A = a` and `A' = a` where `A = b`. Other rows keep `A`. `s` in `[0, 0.5]` as for a binary flip |
| known mechanism | `g'_a = (1-s) g_a + s g_b`, `g'_b = (1-s) g_b + s g_a`, every other column unchanged. A fit that declares a known mechanism carries it, as the binary flip does |
| induced association | the weighted correlation of `U` and `1{A' = a}` over the rows with `A' in {a, b}` inside the selected baseline population. The anchor reports the same on the original treatment |
| ATT, ATC | membership follows the perturbed treatment, as on a binary fit |
| metadata check | `_validate_binary_parameter_state` today requires exactly one non-reference arm. It is extended to a declared pair: the key's `value` and `reference` must be fitted arms and equal the pair |
| refusal kept | none. A `K x K` transition is not adopted (hard-stop review F8 (b)), and no request reaches it |

Witnesses (`tests/unit/test_simulated_confounding_arms.py`):
1. Label invariance: the same data with the codes of `a` and `b` exchanged, the contrast `b vs a`
   read, gives identical cell estimates up to the sign of a difference (or the reciprocal of a
   ratio) at every cell.
2. The swap touches only arms `a` and `b`: rows of a third arm keep their treatment (exact).
3. Mutation control: a swap that also moves rows of the third arm (a `K`-cycle) fails witness 2,
   and a swap that flips `a` to `b` only (one direction) fails witness 1.
4. Known mechanism: on a design with a declared known mechanism the refit receives exactly
   `(1-s) g_a + s g_b` in column `a` (exact), and the other columns unchanged.

### 3.2 (b) Clustered fit: declared latent level

| item | contract |
| --- | --- |
| keyword | `latent_level: {"row", "cluster", "mixed"} | None = None` and `latent_rho: float | None = None` |
| clustered fit | `latent_level` is required; `None` raises `ValueError` naming the three levels. Not a refusal: the call is malformed until the caller declares the level |
| unclustered fit | `latent_level` must be `None` or `"row"`; `"cluster"` and `"mixed"` raise `ValueError` |
| `"row"` | today's row-level draw |
| `"cluster"` | one standard normal per cluster, `U_i = U_{c(i)}` |
| `"mixed"` | `U_i = sqrt(rho) U_{c(i)} + sqrt(1 - rho) e_i`, `rho` in `(0, 1)` required, so `U_i` stays standard normal and `s` stays the flip probability; `rho` is the intra-cluster correlation of the latent |
| refusal | `"row"` and `"mixed"` are refused (`INVALID_DECLARATION`) for a treatment column that is constant within every cluster and that some grid point moves (review B1). A vector reads each component alone (implementation review). An outcome-only grid runs at every level, the natural model of within-cluster outcome confounding |
| seeds | the cluster draws and the row draws come from one generator seeded by the tagged latent child seed, cluster draws first, so `"row"` keeps today's stream exactly |
| report | the result records `latent_level`, `latent_rho` and the cluster count; `summary()` prints them |

Witnesses: a cluster-level latent is constant within each cluster (exact); `"mixed"` at a fixed seed
has the recorded composition `sqrt(rho) U_c + sqrt(1-rho) e` (exact reconstruction); `"row"` on an
unclustered fit reproduces today's latent bit for bit. Mutation: a `"cluster"` draw indexed by row
fails the constancy witness; the refusal of `"row"` on a cluster-constant treatment fires before any
draw or refit (`forbid_draw_and_refit`).

### 3.3 (c) Categorical benchmark: block calibration

| item | contract |
| --- | --- |
| request | `benchmark_covariates` may name a categorical column (its logical name, as encoded in `data.encodings`). A generated indicator name stays refused with a pointer to the logical name |
| block | every encoded indicator of the covariate |
| binary target | an unpenalized logistic regression (`C=np.inf`, since sklearn 1.9 deprecates `penalty=None`) of the target on the standardized design. The strength is the weighted share of rows whose predicted class changes when every column of the block is set to its weighted mean (0 after standardizing) |
| Gaussian target | `R(block) * sd(target)`, with `R` the multiple correlation of an unpenalized weighted least-squares fit of the target on the block. Unsigned, because a block has no sign. The method string says "block multiple correlation times target SD" |
| numeric covariates | the binary calibration of a numeric covariate moves to the same unpenalized fit, so every row of one report is on one fit. This changes the numeric strengths of existing reports (no compatibility, CLAUDE.md). Gaussian numeric calibration is unchanged |
| why unpenalized | the class change at the block's mean point is invariant to the reference level only when the fit is invariant to reparametrization; the default L2 penalty is not (hard-stop review F10) |
| separation | complete or quasi-complete separation, of the whole target or of one class, has no maximum-likelihood fit (Albert and Anderson 1984), and lbfgs can stop at its tolerance with large finite coefficients. The surface tests separation exactly with the Konis (2007) linear programme written for K classes, before the fit, and reports a `nan` strength with `SEPARATION_METHOD`. A fit that stops at its iteration limit without separation reports `nan` with `NONCONVERGENCE_METHOD`. `summary()` counts both (review m1) and says block strengths are unsigned while numeric Gaussian strengths are signed |

Witnesses: relabelling the reference level (a different `dropped_level`) gives the same strength to
`rtol=1e-8`, for both families; a two-level categorical gives the numeric result of its single
indicator (exact for the Gaussian target, where `R = |corr|`). Mutation: the penalized fit fails the
reference-invariance witness at a sample where the penalty binds (the test asserts the penalized
strengths differ, so the witness can fail).

### 3.4 (d) Estimated weights held fixed

| item | contract |
| --- | --- |
| change | drop `_ESTIMATED_WEIGHT_REFUSAL` and its rule; the weight-kind and provenance rules stay |
| law | the supplied weights stay on their rows in every cell. Each cell targets the fit's weighted population, `E[w h(W, A', Y')]` |
| report | `population_lines()` adds "observation weights: declared estimated; held fixed at the supplied values, so each cell targets the fit's weighted population" |

Witnesses: a refit of the unperturbed data at the resolved seed reproduces the weighted estimate
exactly; at a nonzero strength on a finite law (binary `W`, saturated outcome regression, in-sample,
known mechanism) the cell estimate equals the weighted plug-in `sum_i w_i (Qbar'(1, W_i) - Qbar'(0,
W_i)) / sum_i w_i` computed from the perturbed table by hand (`rtol=1e-10`). Mutation: the same
calculation without `w` differs from the cell by more than `1e-3` on that law, so dropping `w` from
the refit fails.

## 4. F1b: point laws (e) to (g)

### 4.1 (e) Missing outcome or missing treatment

| item | contract |
| --- | --- |
| outcome-axis cells | allowed on every missing-outcome or missing-treatment fit. The outcome law acts on recorded outcomes only. `U` is independent of `(W, A, Delta, Y)`, so `Delta ⟂ Y' | A, W` holds whenever `Delta ⟂ Y | A, W` holds |
| treatment-axis cells | need the new keyword `observation_reads: tuple[str, ...] | None`, the covariates the outcome (and treatment) observation mechanism reads. It must be a subset of the adjustment covariates and must not name the treatment, the outcome or the intermediate. With it, `Delta ⟂ (A', Y') | W` holds |
| refusal kept | a grid with a nonzero treatment strength and no `observation_reads` is refused before any draw, `IMPLEMENTATION_GAP`, roadmap F12: the observation mechanism may read the treatment, and then missing at random fails under the flip |
| missing treatment | the flip or shift acts on recorded treatments only; unrecorded rows stay `NaN` (as `with_treatment` already enforces) |
| refit | the stored estimator, unchanged: its response model reads `(A, W)` and stays consistent under the declaration |
| report | `population_lines()` prints "the treatment-axis cells assume the observation mechanisms read only <names>" (review m3), because the code cannot verify the declaration |

Witnesses: on a missing-outcome fit the perturbed outcome equals the published law on recorded rows
and is untouched on the others; the observation indicator is identical in every cell (exact).
Mutation: an `observation_reads` that names the treatment column is refused (the declaration check),
and a check that skips the name test fails this test.

### 4.2 (f) Intermediate: outcome axis and intermediate axis

| item | contract |
| --- | --- |
| grid | `ConfounderStrengthGrid` gains `intermediate: tuple[float, ...] = (0.0,)`, flip probabilities in `[0, 0.5]` (the intermediate is binary, `direct_effect.py`). Cells run over treatment x intermediate x outcome. A fit without an intermediate refuses a nonzero intermediate strength (`ValueError`) |
| treatment axis on an intermediate fit | refused before any draw when any treatment strength is nonzero, `IMPLEMENTATION_GAP`, roadmap F15 |
| intermediate law | `Z' = 1 - Z` where `U >= -Phi^{-1}(s_Z)`, the DoWhy flip at the `Z` node; `A` held. The latent confounds `Z'` and `Y'` |
| cell fields | `SimulatedConfoundingCell` gains `intermediate_strength` and `induced_intermediate_association` (correlation of `U` and `Z'`). Both are `None` on a fit without an intermediate; `to_frame()` adds the columns only on an intermediate fit |
| target | the controlled-direct-effect parameter the result holds (one level `z` per result of the `TMLEResultSet`). The refit returns a result set; the replay reads the same level |
| missing outcome with intermediate | follows 4.1 |

Witnesses: `A` is identical in every cell (exact); `Z'` equals the published flip; the intermediate
axis at strength 0 with outcome strength 0 reproduces the estimate. Mutation: a law that flips `A`
instead of `Z` fails the `A`-unchanged witness.

### 4.3 (g) Declared `q_bounds`: outcome law on the logit scale

| item | contract |
| --- | --- |
| trigger | a Gaussian outcome whose stored estimator declares `q_bounds = (lo, hi)` |
| keyword | `bounded_outcome_law: {"logit", "normal_score"} = "logit"`, read only on such a fit; any other fit refuses a non-default value (`ValueError`) |
| logit law | `t = (Y - lo)/(hi - lo)`; rows with `t in {0, 1}` never move; elsewhere `t' = expit(logit(t) - k_Y U)` and `Y' = lo + (hi - lo) t'`. Identity at `k_Y = 0`; values stay in `[lo, hi]` |
| normal-score law (lower confidence) | `z = Phi^{-1}(rank/(n + 1))` with average ranks, `z' = z - k_Y U`, `Y' = Qhat(Phi(z'))`, where `Qhat` is the Weibull-plotting-position empirical quantile of the recorded outcomes, so `Y'` = `Y` at `k_Y = 0` and `Y'` stays in `[min Y, max Y]` |
| report | `bounded_share`: the weighted share of recorded rows at a bound (logit law); `outcome_law` names the law and says the normal-score law depends on the empirical quantile |
| comparable scale | the logit law is the default on every `q_bounds` Gaussian fit, so `k_Y` is a log-odds coefficient on the scaled outcome there, not outcome SD units. Every cell of such a fit reports `induced_outcome_association`, the weighted `corr(U, Y')`, as the quantity comparable across fits, and `summary()` states the change of units (review m2) |

Witnesses: every perturbed outcome lies in `[lo, hi]` at a strength that pushes today's shift
outside it; rows at a bound are unchanged; both laws are the identity at zero strength (exact).
Mutation: today's linear shift fails the support witness at that strength.

## 5. F2: longitudinal time-fixed latent

| item | contract |
| --- | --- |
| estimators | `LTMLE`, `SDR`, `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula` (coverage table of `X82-plan.md` section 6). `IPSI` and the SNMM stay in F13 |
| panel scope | no censoring node (or every unit uncensored), an end-of-study outcome (no survival, competing or repeated outcome), no time-varying covariate block after node 1, binary or continuous nodes (a categorical node with more than two levels and a mixed node are refused, roadmap X82), no cluster |
| latent | one `U` per unit, shared by every node and the outcome |
| node law | the DoWhy law at each node: a tail flip at a binary node, `A'_t = A_t + k_t U` at a dose. One strength per node (grid mapping keyed by node column, like a vector treatment) or one strength for every node |
| later nodes | **choose "define the induced association"**: every cell reports, per node, the weighted correlation of `U` and `A'_t` over all units. It includes the path through `A'_{1..t-1}` by construction, and the reading says so. "Restrict the mechanisms" would refuse every default fit, because each nuisance design reads the full treatment history unless a Markov order of 0 is declared, so it would leave the row almost empty. A held decision (`treatment_held`) flips node 1 only, and its identity nodes follow |
| nested flips | one shared latent and one tail rule per node give flipped row sets `{U >= Phi^{-1}(1 - s_t)}` that are nested in strength order across nodes. The reading states this, because it fixes the joint law of the flips (review m4). Witness: the flipped sets are nested in strength order |
| known node mechanisms | refused before any draw at a node after the first (`IMPLEMENTATION_GAP`, F13): `P(A'_t | W, A'_{1..t-1})` is not a known function when the declared mechanism reads an earlier treatment. Node 1 carries the flipped mechanism |
| replay | part C's PR C1 (branch `claude/project-thread-yp76iy`): `LongitudinalResult.estimator` and `_SequentialEstimator.refit(data, *, intermediate_value=None, random_state=None, frozen_folds=None, frozen_seeds=None)`, with `frozen_seeds=[r.seed for r in result.repeats]` reproducing the original folds and learner seeds, and `LongitudinalData.with_treatment(matrix)`. F2 starts after C1 merges |
| parameters | regimen means and contrasts, MSM coefficients on a terminal outcome. Movement on the stored scale |

Witnesses: zero strength reproduces the estimate; a two-node binary law where the cell at a nonzero
treatment and outcome strength equals the sequential g-formula on the perturbed table with saturated
regressions (exact enumeration); per-node association equals a hand computation. Refusals before any
draw: censoring, survival, repeated outcome, a block after node 1, a known later-node mechanism.

## 6. F3: further replays

| part | contract |
| --- | --- |
| (a) MSM link | any registered `msm.LINKS` link; the replay refits under the fit's own link; movement on the stored coefficient scale. `MSMSet` stays as today if it is refused upstream |
| (b) regime class | any `Intervention` whose density is declared known (`density_kind="known"`, or a known `Rule`), frozen on the original baseline rows as `_FrozenRegime` freezes `Static`, `Rule` and `Stochastic` today |
| (d) risk-ratio tilt | **moved to X85 (rev 3).** X85 ships this contract with its typed study requests. **Choose the policy reading**: the tilt is a known rule on the natural value (the `lmtp` `ipsi` rule with a known two-point randomizer), so the replay applies the known rule to each cell's perturbed treatment. The incremental reading (rebuild the mechanism) belongs to an odds tilt, whose rule reads `g`. The reading text names that contrast with `ipsi` (review m5, and the M1 table below) |
| (e), (g) other estimators | the gate becomes "a point estimator that declares `simulated_confounding_replay = True` and a `refit`", instead of the class set. The same PR adds an enumeration test (review M2): it collects every point-estimator class that declares the attribute (`TMLE`, `CTMLE` and `DRTMLE` today) and runs, for each, the zero-strength reproduction and one nonzero cell on a small law. A class added later, such as `AdaptiveIPTW` in part I, enters the test automatically. Mutation control: a stub class that declares the attribute and whose refit ignores the perturbed column fails the nonzero cell. DR-TMLE and C-TMLE regimes stay in X50 and X51 |
| (i) off-axis parameters | the enumeration step of F3 lists every target and axis the validator still refuses (registry: `arm`, `regime`, `msm`, `ipsi`, `policy`, `rr_tilt`, `learned_rule`) and, for each refusal that is not a joint-axis fit (X66 (c)) or a learned rule (F4), adds the replay with a declared reading and a nonzero witness |

Witnesses: each part's zero-strength reproduction and a nonzero witness; (a) a user link with a
closed form gives the same cells as the identity fit on the transformed scale where they must agree;
(b) a user `Intervention` equal in density to a `Rule` gives identical cells to that `Rule`; (d) the
replay rule applied to the perturbed treatment equals a hand application.

### 6.1 (i) Off-axis enumeration (review M1)

F3 opens only with this table settled. Each row is a target and axis that the validator refuses
on main after F1a. The F3 enumeration test confirms each refusal before the row is lifted.

| target and axis | fit | reading | the replay freezes | the replay refits | nonzero witness |
| --- | --- | --- | --- | --- | --- |
| `ey_ipsi`, `ate_ipsi` (`ipsi`) | multi-arm | incremental: the odds tilt reads `g`, so each cell rebuilds the mechanism on the perturbed treatment. This differs from the policy reading of the risk-ratio tilt (F3 (d)), whose rule reads the natural treatment | the declared multipliers and the arm pair | the treatment mechanism, the outcome regression and the targeting | a saturated law where the cell equals the incremental g-formula on the perturbed table, computed by hand |
| `ey_ipsi`, `ate_ipsi` in a baseline stratum (`ipsi`) | binary | incremental, as above | the multipliers and the stratum rows | as above | as above, inside the stratum |
| `msm` coefficients (`msm`) | multi-arm | fixed policy, as the binary fixed replay | the MSM design and the regimens | as the binary fixed replay | an identity-link MSM on a saturated law equals the projection of the perturbed arm means |
| `msm` in a baseline stratum (`msm`) | continuous | fixed policy | the policies and the stratum rows | as the marginal continuous MSM replay | as the marginal witness, inside the stratum |
| `ey_regime`, `ate_regime` (`regime`) with a known stochastic density | continuous | fixed policy: the known density is frozen on the baseline rows | the density values per row | the outcome regression and the targeting | the cell equals the plug-in under the frozen density on a finite law |

An (i) row whose fit has no typed study request upstream gets a refusal that names that blocker,
and its own roadmap row, as (d) does (rev 3).

Out of scope: joint-axis fits (X66 (c)), learned rules (F4), the risk-ratio tilt (X85), and
DR-TMLE and C-TMLE regimes and MSMs (X50, X51). F1a already lifts `ey_regime` on a multi-arm fit
through the arm pair, with a run-and-move test.

## 7. F4: frozen-rule replay for learned rules (X11 (o))

| item | contract |
| --- | --- |
| target | the fold-average value of the fit's realized fold rules, `sum_v (1/V) mean_{i in fold v} Qbar(d_v(W_i), W_i)`. `W` is unchanged by every perturbation that F4 covers, so each row's rule value `d_v(W_i)` (stored in `result.nuisance.regimes`) is frozen per row |
| replay | a fold-evaluated regime fit on the perturbed data with the stored per-row rule values as a known one-hot regime, the stored folds, and the `1/V` fold weights of the learned-rule record. Reading: "confounding of the value of these fixed rules", not of the learned-rule procedure |
| simulated_confounding | `_refuse_learned_rule` lifted for `ey_learned_rule` |
| refute | `random_common_cause`, `subset` and the generated-outcome tests (`dummy_outcome`, `simulated_outcome`, plasmode) on a learned-rule fit use the frozen-rule replay; `subset` freezes each kept row's rule. Tests that change `W` other than by subsetting (`bootstrap_measurement_error`) stay refused with `LEARNED_RULE_REFIT_REFUSAL` narrowed to them |
| folds | the replay reuses `result.nuisance.folds`; a perturbation that would change a stratified split does not move the folds, because they are passed, not redrawn |
| row index | frozen rule values index the original rows. A subset or plasmode draw carries each kept or resampled row's source value, so a duplicated row carries its source row's value twice (review m6). Witness: a plasmode or subset draw with a duplicate row |

Witnesses: zero strength reproduces the learned-rule estimate exactly; on a law where the frozen
rules are known, the replay equals a fixed-rule fit of those rules evaluated fold-wise; a nonzero
witness at a strength. Mutation: a replay that relearns the rule changes the target and fails the
zero-strength reproduction at a fold-noise level the test reads; a replay with `n_v/n` fold weights
fails the frozen-value check on unequal folds.

## 8. Docs, roadmap and refusals per PR

- `docs/roadmap.md`: mark each delivered table row "shipped" and point to the validation-methods
  contract. The hard-stop review's inherited-conditions table cites the rows by letter, so they
  stay until part F closes. X66 keeps (c), (h) and the non-TMLE continuous part of (f).
- `docs/technical-reference/hard-stop-review.md`: set a delivered row's verdict to "shipped", the
  page's own convention, and update its "refusal today" column.
- `docs/technical-reference/validation-methods.md`, "Simulated common-cause stress surface": the
  coverage list per PR. User guide sensitivity page: the new keywords with one example each where an
  example fits the fast tier.
- Every refusal whose condition changes is edited in the same commit; refusal constants that move to
  F12, F13 or F15 name those rows.

## 9. Open questions for the review

1. F1a (c): moving the numeric binary calibration to the unpenalized fit changes shipped strengths.
   The alternative keeps the penalized numeric fit and makes the categorical one unpenalized, which
   puts two fits in one report. The plan prefers one fit.
2. F1a (b): refuse `"mixed"` with the cluster-constant treatment as well as `"row"`.
3. F2: "define the induced association" over "restrict the mechanisms" (section 5).
4. F3 (d): the policy reading of the risk-ratio tilt.
5. F3 (e), (g): the declared-attribute gate with the witness deferred to part I, since no other
   point estimator exists today.
