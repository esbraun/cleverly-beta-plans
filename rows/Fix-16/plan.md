# Fix-16 plan: a known treatment mechanism beside observation weights

Rev 2.1, 2026-11-14 (rev 2 plus section 12, which overrides earlier sections where they differ). cleverly-tmle base: main `80895cf` (after #648 sweep coverage and #649 plot
result matrix); rev 1 cited `709e220`, and the cited lines are unchanged in the files this row
touches unless noted. Thread "Fix weighted TMLE with known propensity". Review of rev 1:
`plan-review.md` (amend then implement; 2 blockers, 9 majors, 7 minors, 1 nit). Every finding is
adopted; section 11 maps them.

Eric's decision (2026-11-14 06:21Z, decision card): the reading of a declaration beside weights
is **required** (`mechanism_law=`), not defaulted.

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| cleverly `data/weighting.py` | 13-77 (estimand, curve), 36-41 (identification under P_w), 203-217 (sampling and case-control weights) | Psi(P_w), dP_w = w dP / E w; every nuisance is a P_w conditional; curve (w / w̄) D*_{P_w}; sampling weights 1/pi(O) that read A and Y are a core use |
| `data/causal_data.py:428-438`, `docs/technical-reference/point-treatment-tmle.md:1268-1271` | | already state that the declaration is the P_w mechanism, equal to the design's when w reads W only; nothing checks it |
| Moore and van der Laan (2009), Sections 2 and 5 | as cited in `data/known_mechanism.py:1-12` | remainder zero at the true mechanism for any outcome regression; applied at P_w |
| `guide/linear-remainder-audit.md` | | the per-path verdict in section 3 |

No new external source: the fix is Bayes' rule for the tilted law plus shipped weighted
classification.

## 1. What is wrong

Exact-law witness at `709e220` (`rows/Fix-16/witness.py`; `point_frame(2)`, n = 4,800, empirical
law = law, main-terms logistic outcome learner (wrong), `cross_fit=False`), ATE with the design
mechanism declared:

| weight | truth Psi(P_w) | declared-g0 fit | bias | SE |
| --- | --- | --- | --- | --- |
| `wt` (W only) | 0.355000 | 0.355000 | 0.000000 | 0.0156 |
| `wt (1 + A)` | 0.370161 | 0.359158 | -0.011003 | 0.0143 |
| `wt (1 + A)(1 + 2Y)` | 0.303369 | 0.253451 | -0.049919 | 0.0097 |
| `wt (1 + 2Y)` | 0.287589 | 0.257789 | -0.029801 | 0.0120 |

Declaring g_w = g0 m / Σ g0 m, m(a, W) = E[w | A = a, W], returns the truth to 4e-13.

The arithmetic is right under the documented reading (the declaration is the P_w mechanism) and
wrong under the sample reading (the declaration is the mechanism of the rows as drawn) when w
reads A or Y. The readings are not distinguishable from data. Both occur:

- **Target reading.** Randomization holds in the population the weights restore: a case-cohort
  or outcome-dependent subsample of a randomized cohort, two-phase designs, survey or transport
  weights on W. Today's arithmetic is right. `tests/unit/test_learned_rule_ep.py:335-368` and the
  long-horizon mass-as-weight frames are this case.
- **Sample reading.** Randomization holds in the rows as drawn, and the analyst tilts by a weight
  fitted after assignment (non-response or analytic weight on (A, W)). The fit must use g_w.

## 2. Scope

### 2.1 What ships

1. **`mechanism_law: Literal["target", "sample"] | None = None`** (Eric chose the keyword; the
   values are `"target"` and `"sample"` rather than rev 1's `"weighted"` / `"sampled"`, because
   case-cohort sampling weights belong to the first value and the old names said the opposite;
   review n1). Stored on the carriers (`KnownMechanism.law`, `KnownNodeMechanisms.law`) and kept
   by `subset`.
   - weights present, a declaration present, `mechanism_law=None`: refused before any learner
     with `KNOWN_WEIGHTED_LAW_REFUSAL` (`RefusalReason.INVALID_DECLARATION`; text 2.3). Exception:
     a declaration whose every value is 0 or 1 (a degenerate longitudinal retention of 1, as in
     `tests/studies/survival_node_bounds_law.py:419-423`) means the same under both readings and
     is not refused; its `law` stays `None` and reads as `"target"`.
   - no weights: optional; either value is recorded and changes nothing.
   - `"target"`: today's arithmetic. No number moves.
   - `"sample"`: the fit estimates the P_w mechanism from the declaration (2.2 and section 3) and
     is an **estimated-mechanism** fit for every reader of inference, evidence and status.
2. **Entries** that take the keyword (review M3): `CausalData.from_frame`, `from_arrays`
   (`causal_data.py:603-623`), `with_known_mechanism` (1637); `TMLE.fit` and every `fit` or
   function that forwards `treatment_probabilities=` (`cleverly.tmle`, `drtmle.py`, `iptw.py`,
   `ep.py`, `methods.py`; the implementer greps `treatment_probabilities=` under `src/`); the
   designs `PointTreatment` (`study.py:597-605`, and `_check_prepared` at 793-801 compares `law`),
   `LongitudinalTreatment` (1231-1238), `TimeToEvent` (1446, 1543-1552), `LongPanel` (1751,
   1848-1849); `LongitudinalData.from_frame` (542), the long form (1107), `from_time_to_event`
   (1408-1425), `with_known_mechanisms` (1333); `longitudinal/panel.py` (100-101, 462-463);
   `LTMLE.fit` and the SDR and IPSI entry points.
3. **The `"sample"` route** at a point treatment and at every declared longitudinal treatment and
   retention node, for TMLE (all targets the declaration admits today, including incremental and
   discrete policies, learned rules, CV-TMLE), `DRTMLE(guard=())`, LTMLE, SDR, IPSI,
   `SequentialIPW` and the g-formula's natural draws.
4. **Docs** (section 8), including the causal-reading caveat for a weight that reads Y (M8).

### 2.2 Estimating the P_w mechanism under `"sample"` (review M9; rev 1's regression of w is dropped)

Three options were compared:

| option | design information | positivity | loss | composition |
| --- | --- | --- | --- | --- |
| regress w on (A, W), g0 m̂ / Σ g0 m̂ (rev 1) | uses g0 | none: squared loss on heavy-tailed w can go negative; a floor sends ĝ_w to 0 or 1 | squared error on w | new nuisance type, new learner keyword |
| drop the declaration, weighted classification of A on W | discards g0 | the classifier's | log loss | shipped everywhere |
| **r̂(a \| W) = P_v(A = a \| W), v = w / g0(A \| W), then ĝ_w ∝ g0 r̂** | uses g0 | r̂ ∈ (0, 1) from a classifier; ĝ_w = 0 iff g0 = 0 | log loss | the shipped weighted classification with weights v |

Chosen: the third. Identity: P_v(A = a | W) = E[v 1{A = a} | W] / E[v | W]
= m(a, W) / Σ_a' m(a', W), so g0 r / Σ g0 r = g0 m / Σ g0 m = g_w. The review checked it on
`point_frame(2)` with w = wt (1 + A)(1 + 2Y): maximum error 1.1e-16. The classifier is the
estimator's own `treatment_learner` (no new keyword), fitted on (mechanism covariates) with sample
weights v, cross-fitted on the fit's folds with its cluster groups, in sample when
`cross_fit=False`. Against option 2, it keeps the design: with weights that hardly read A, r̂ is
nearly flat and ĝ_w ≈ g0 whatever the learner, while option 2 must learn g0 too. Option 2 remains
the documented alternative for the refused paths (2.4).

Longitudinal node t: treatment, r̂_t(a | H_t) = P_v(A_t = a | H_t) on the rows at risk at t (and in
`fit_rows`, `sequential.py:1418-1420`), v = w / g0_t(A_t | H_t); retention, the same with C_t and
its declared probability, conditioning on the retention node's parents (H_t, A_t) (review m3).
Tilting changes probabilities, not support, so the at-risk set is the same rows under P and P_w.

### 2.3 Refusal text

`KNOWN_WEIGHTED_LAW_REFUSAL` (point; the longitudinal variant names
`treatment_probabilities=` / `censoring_probabilities=`):

> treatment_probabilities= with weights= needs mechanism_law=. A weighted fit estimates the effect
> in the weight-tilted population and divides by that population's treatment mechanism.
> Pass mechanism_law="target" when the declared probabilities hold in the population the weights
> restore: randomization before sampling, as in a case-cohort subsample of a trial, or weights
> that read the covariates only, as survey and transport weights do. Pass mechanism_law="sample"
> when they hold in the rows as drawn and the weights may read the treatment; the fit then
> estimates the tilted mechanism with treatment_learner and counts it as estimated.

### 2.4 Refused under `"sample"` (review M1)

- `DRTMLE` with a non-empty `guard`, and `AdaptiveIPTW`: `API_REDIRECTION`. Condition: their
  reduced regressions and fold slabs treat a declared mechanism as fixed in every fold
  (`_nuisance.py:2862`, 3017-3021, 3081-3087; `iptw.py:1233`), and under `"sample"` the mechanism
  is estimated. Alternative: "fit without treatment_probabilities=; the treatment learner, fitted
  by weighted loss, estimates the same weight-tilted mechanism, and this estimator supports that
  fit." No roadmap id is needed and no capability is missing: the redirected fit estimates the
  same P_w mechanism with this estimator's shipped theory.
- The DR-TMLE companion with `"sample"`: same refusal (the companion is a DR-TMLE composition).
- Everything already refused beside a declaration stays refused.

The new branch keeps the type distinction explicit: `"sample"` returns a new
`TiltedPropensity(Propensity)` marker, and every `isinstance(..., KnownPropensity)` site is listed
in section 4 with its decision, so no slab silently refits `treatment_learner` (the refusals above
make the fold-slab sites unreachable; an assertion there guards it).

### 2.5 Out of scope

The efficient estimator of Psi(P_w) in the model where g0 is known in the sample. Its EIF
subtracts (m(A, W) − E[w | W]) / w̄ · (blip_w(W) − ψ), nonzero when w reads A (review confirmed).
The shipped estimator reports the correct variance of itself; the docs say it is not efficient in
that smaller model.

## 3. Theory

Estimand Psi(P_w), unchanged. P_w(A = a | W) = g0 m / Σ g0 m (Bayes). Curve: the shipped weighted
curve (w / w̄) D*(Q*, ĝ_w).

Remainder at (Q, ĝ_w), per arm: E_{P_w}[(g_w − ĝ_w) / ĝ_w · (Q_w − Q)]. **Intervals need both the
outcome regression and the tilt classifier consistent with an o(n^-1/2) product**, as for any
estimated-mechanism TMLE (review B1). Consistency of the point holds if either is consistent; the
interval does not. With Q wrong, D* also omits the classifier's contribution. Under the sample
reading the known-mechanism robustness to the outcome learner cannot be restored: Psi(P_w) needs
E[w | A, W] or Q_w, and g0 identifies neither. When w reads Y, m (and r) depend on Q0, so the
classifier is as hard as the outcome regression. The docs say all three.

**Linear-remainder verdict, per path** (`guide/linear-remainder-audit.md`):

| path | `"target"` | `"sample"` |
| --- | --- | --- |
| TMLE, CV-TMLE, LTMLE, SDR, IPSI, `DRTMLE(guard=())` | known mechanism of P_w (H2): remainder zero, as today | ordinary estimated-mechanism TMLE; r̂ is a classification on observed (A, W) or (A_t, H_t), no estimated index; intervals under the product condition |
| DRTMLE with a guard, AdaptiveIPTW | as today | refused (2.4) |
| learned rules | as today | the in-sample key reads the treatment learner's family (`_support.py:600`), so C5a reads it |

Bounds: ĝ_w goes through `g_bounds` like an estimated mechanism; the known-values bound refusal
(`tmle.py:2285-2326`) and the longitudinal product-bound check apply to `"target"` only. The
other longitudinal preflight checks (finite values, zero-probability contradiction,
`_refuse_unidentified_regimens`, `sequential.py:1779-1862`) hold for both readings, since
g_w = 0 iff g0 = 0 (review m2).

Causal reading (review M8): under the sample reading with w reading Y, the tilt
∝ g0(a | W) w(W, a, Y(a)) does not factor, so A is not independent of Y(a) given W under P_w and
Psi(P_w) has no causal reading unless identification holds under P_w by another argument. A
weight on (A, W) keeps the factorization. The docs and the study use weights on (A, W) for the
causal examples; exact-law tests also cover Y-reading weights as statistical functionals.

## 4. Code

Point:

- `data/known_mechanism.py`: `law` on both carriers; `KNOWN_WEIGHTED_LAW_REFUSAL` and its
  longitudinal text; the two `API_REDIRECTION` refusals; parsers take `law=`. A module function
  `declared_law(data) -> Literal["target", "sample"] | None` and a predicate
  `divides_by_declaration(data) -> bool` (declaration present and not (`"sample"` and weighted)).
- `data/causal_data.py`: keyword on `from_frame`, `from_arrays`, `with_known_mechanism`; one check
  `_refuse_ambiguous_weighted_declaration` wherever weights and a declaration first meet
  (end of each constructor, `with_known_mechanism`, and any `replace(self, weights=...)` path;
  the implementer greps).
- `estimators/_nuisance.py:2375`: known branch splits. `"sample"` with weights: weighted
  classification of A on the mechanism covariates with weights v = w / g0(A | W) through the
  existing `cross_fit_companion` call (as the estimated branch at 2407-2424, weights v), then
  ĝ_w = normalize(g0 r̂), returned as `TiltedPropensity`; incremental (`mechanism_known=False`)
  and discrete policies take the estimated path. Diagnostics record the classifier like an
  estimated mechanism.
- `isinstance(..., KnownPropensity)` sites (`_nuisance.py:2862`, 3017-3021, 3081-3087) assert not
  `TiltedPropensity` (unreachable after 2.4).
- Sites of `known_treatment is not None` (review M2), each with its decision:

| site | decision |
| --- | --- |
| `tmle.py:4787-4791` `treatment_mechanism` | predicate |
| `tmle.py:4863` summary wording | predicate |
| `tmle.py:2276`, `2308` refusals and bound check | 2276 keeps the raw test (CTMLE, classifier ratio, screening stay refused under both readings); 2308 predicate |
| `effect_curves.py:1619`, `targeting_curves.py:1127`, `ep.py:1311` | predicate |
| `iptw.py:913` (positivity class counts), `iptw.py:1062` `_has_known_keys` | refusal precedes both under `"sample"`; raw test kept, assertion |
| `_support.py:555-562` AdaptiveIPTW learner family | unreachable under `"sample"` (refused) |
| `_support.py:600` learned-rule `treatment_learner_family="known"` | predicate; `"sample"` reads the treatment learner's family |
| `_support.py:782` `known_mechanism` qualifier | predicate |
| `evalue.py:1081-1085` linear-remainder note | predicate (a `"sample"` DR-TMLE with a guard is refused, but `guard=()` is not; the note logic must read the predicate) |
| `validation/_interpretation.py:281-283, 309` refutation fingerprint | predicate; `"sample"` keeps `treatment_learner` |
| `positivity.py:1524`, `1650-1653` | predicate; `"sample"` reads the fitted ĝ_w |
| `omitted_variable.py:3155` benchmark refusal | predicate |
| `simulated_confounding.py:1989-2000` re-declaration | carries `law` (U is independent of w given (A, W), so P_w(A_sim \| W) is the flip of g_w under either reading) |
| `refute.py:4637-4650` placebo re-declaration | declares `"target"`: the permuted A' is independent of (W, A, Y), so E[w \| A', W] = E[w \| W] and the declared arm shares are the P_w mechanism |
| `validation/_point_generated.py:772-980` | carries `law` |
| `study.py:793-801` `_check_prepared` | compares `law` |
| bootstrap, data subset | carry `law` through `subset` |

Longitudinal:

- `longitudinal/sequential.py:1428-1436` and `1514-1519`: under `"sample"` with weights, the node
  factor is normalize(g0_t r̂_t) (retention: r0_t r̂_t / Σ), r̂_t fitted on the rows at risk and in
  `fit_rows`; the node is not appended to `known_treatment_nodes` / `known_censoring_nodes`, so
  IPSI keeps its mechanism term and the summary reads estimated. The node model is kept where
  `keep_models` asks.
- `validation/longitudinal.py:1304, 1404`: a `"sample"` node has a treatment model (the tilt
  classifier); the nuisance report reads it.
- `SurvivalDRTMLE` refuses weights already; `SurvivalCTMLE` and structural nested mean refuse
  declarations already. Unchanged.

## 5. Tests

New file `tests/unit/test_known_mechanism_weights.py`, exact laws (empirical law = law):

- W1 refusal at every entry of 2.1 item 2 (frame, arrays, container, `cleverly.tmle`, each design,
  LTMLE wide, long, time-to-event, panel), before any learner (`assert_refused_before_any_call`),
  text pinned. W1b: a 0/1 declaration beside weights is not refused.
- W2 `"target"` with W-only weights equals the pre-change fit bit for bit (E9 moves here).
- W3 `"target"` is exact on a case-cohort law: population `point_frame(2)`, sample counts =
  population counts × pi(A, Y, W) with pi ∈ {1, 1/2, 1/5, 1/10} (every cell count is a multiple
  of 10), w = 1/pi, population mechanism declared, wrong outcome learner: Psi(population) to
  1e-9. Mutation: `"sample"` with the trainable cell learner is off by > 1e-3.
- W4 `"sample"` exact with a **trainable** saturated classifier (cell-frequency classifier that
  honours `sample_weight`; on the exact law its weighted fit returns r exactly) and a wrong
  outcome learner, at the section 1 weights including Y-reading ones: ATE, ey0, ey1, ATT, ATC, RR,
  OR equal Psi(P_w) to 1e-9. Mutations (review M6): the same classifier fitted with weights w
  instead of v, and fitted unweighted, each miss by > 1e-3; `"target"` misses by the section 1
  biases.
- W5 nonzero witness of the g0 factor: replacing ĝ_w = normalize(g0 r̂) by r̂ alone misses by
  > 1e-3 on a law with non-constant g0 (guards a dropped factor or a wrong normalization).
- W6 three arms, exact.
- W7 status: `"sample"` reads `treatment_mechanism == "estimated"`, no `known_mechanism`
  qualifier, the summary says estimated, the refutation fingerprint keeps the treatment learner,
  the E-value note of a `DRTMLE(guard=())` fit follows the predicate; `"target"` reads known.
- W8 incremental and discrete policies under `"sample"` carry the mechanism term and are exact.
- W9 cross-fitted `"sample"` on `ReplicaFolds` with the trainable classifier is exact.
- W10 longitudinal: `smart_frame(censoring=True)` (`_known_mechanism_support.py:338-421`) with a
  weight on observed data only (L0, A1, C1, and L1 where uncensored), truth by a longhand
  g-formula on P_w; declared treatment and retention under `"sample"`, trainable node classifier:
  LTMLE, SDR and IPSI exact. Mutations: classifier on all rows instead of the at-risk rows misses;
  `fit_rows` ignored misses (fold-restricted call); `"target"` misses.
- W11 refusals of 2.4 (DRTMLE with a guard, AdaptiveIPTW, companion) under `"sample"`, text
  pinned; `DRTMLE(guard=())` under `"sample"` equals TMLE.
- W12 readers: bootstrap and data subset keep `law`; placebo declares `"target"`; simulated
  confounding carries `law`; generated-data validation carries `law`; positivity reads ĝ_w under
  `"sample"`.
- Call sites that combine weights with a declaration add `mechanism_law="target"`: the rev 1
  list plus the long-horizon sites (review M4: `tests/studies/long_horizon_common.py:466,523`,
  `tests/studies/long_horizon_mutations.py:296`, `test_long_horizon_mutations.py`,
  `test_long_horizon_exact.py`, `test_long_horizon_design.py:398`). The complete inventory comes
  from running the targeted files with the refusal in place: every refusal is a missed site. CI's
  fast suite is the final check. These edits are result-neutral; Python study-module hashes are
  not gated, so no provenance-revisions row (review m4). The PR records the judgement, and W2 is
  its evidence.

## 6. Plots and assessment

No new result class, method, engine, target family or estimand. A new option value
(`mechanism_law="sample"`) changes what the mechanism is; no new support-key value (the
estimated-mechanism keys exist).

Plots (`cleverly.plotting.__all__`, `plotting/__init__.py`): `"target"` changes no number, so
every plot is unchanged. Under `"sample"`:

| plot | answer |
| --- | --- |
| `overlap`, `weights`, `balance`, `influence` | supported, read `nuisance.propensity` (ĝ_w); drawn in `test_sample_plots` |
| `learners` | supported: shows the treatment learner as the tilt classifier; drawn |
| `repeats`, `bootstrap`, `calibration`, `forest`, `notes`, `targeting`, `zipper`, `curve` | unchanged: they read estimates, intervals, repeats or the targeting path, which the option feeds like any estimated-mechanism fit; drawn on a `"sample"` fit in `test_sample_plots` |
| `confounding`, `sensitivity` | supported through the operations below; drawn |

Plot result matrix (`tests/unit/test_plotting_result_matrix.py`, #649): add the `"sample"` TMLE
and LTMLE fits as entries.

Operations:

| operation | `"sample"` answer |
| --- | --- |
| placebo, data subset, random common cause, bootstrap refit | supported; placebo declares `"target"`, subset carries `law` (W12) |
| generated-data validation | supported; carries `law` (W12) |
| E-value, omitted-variable bound and benchmark, positivity, marginal bounds, simulated confounding | supported; predicate sites in section 4; tests in W7, W12 and one call each in the new file |
| truncation curve, `variable_importance`, effect and targeting curves, score assessment, missingness tilt (with `delta=`) | supported: they read ĝ_w as an estimated mechanism; the effect and targeting curve keys read the predicate; one call each in the new file |
| DRTMLE with a guard, AdaptiveIPTW | refused (2.4), so no assessment |

Capability sweep: kinds `tmle_known_sample_weights` and `ltmle_known_sample_weights` in `KINDS`
(`tests/unit/_capability_sweep_support.py`); `test_sweep_coverage.py` passes with no exemption.

## 7. Study

`known-mechanism-sample-weights`, Python, cloud run-only runner, PRIORITY: fix study. The design
test computes every number below before the run; the design review checks it.

- **Law SW** (causal reading holds: w reads (A, W) only): W1 ~ N(0, 1), W2 ~ Bern(0.5);
  g0(1 | W) = 0.3 + 0.4 W2 (sample randomization); Y ~ Bern(expit(−1 + A + W1 + 1.5 A W1 −
  W1² / 2 + 0.5 W2)); w = exp(0.8 A + 1.0 A W1 + 0.3 W1). Then m = w, and
  r(1 | W) = expit(0.8 + 1.0 W1) − so a main-terms logistic tilt classifier on (W1) is correct.
  Truth Psi(P_w) (ATE) by quadrature over W1 with Q_w = Q0 here (w does not read Y), cross-checked
  against a 10^7-draw MC; a guard asserts it differs from the unweighted ATE.
- **Gated cells** (correct nuisances): `"sample"`, correct logistic outcome learner (terms A, W1,
  A W1, W1², W2), main-terms logistic tilt classifier, 5-fold cross-fit; n = 1,000, 4,000,
  16,000. Gates: bias (registry `standardized_bias`), SE-ratio band and coverage, per the registry
  rules. R sized for a family pass probability ≥ 0.95 over the gated cells (review M5: about
  2,800 per cell for four cells; the design test computes it).
- **Control** (failure: the old reading): `"target"` with the **misspecified** outcome learner
  (main terms) on the same draws. The design test computes its exact-law bias (large-n oracle
  fit) and requires it to exceed the 0.25-SD margin with power ≥ 0.9 at n = 4,000 and 16,000;
  failure reading declared: the control's bias interval lies outside the margin. If the computed
  bias is too small, the law's A W1 and W1² coefficients are raised before declaration (review B2).
- **Reporting cell** (not gated, review B1): `"sample"` with the misspecified outcome learner,
  to show the bias shrinking against the control's.
- **Longitudinal cell** (gated): two-node law with a declared node-one treatment and a weight on
  (L0, A1), LTMLE `"sample"` with correct nuisances, n = 4,000, R sized as above; bias, SE-ratio
  and coverage gates.
- **Default-learner scope**: the support row covers the declared learner classes; with another
  learner the ordinary TMLE conditions apply, which the docs state. No default-library cell.
- **Budget**: parametric fits, about 1 to 3 s per replicate at 16,000 with 5 folds; about 15 to
  30 CPU-h in total; the design test times one replicate per cell and the brief carries the
  measured figure.
- **Red-cell reading** declared before the run: a calibration red at n = 1,000 only, with 4,000
  and 16,000 green, is a small-sample shortfall labelled in the support row; any other red blocks
  the merge and goes to remediation, never a rerun at a larger size.

## 8. Docs

- `fit` docstrings of every entry in 2.1 item 2 (the keyword and the two readings);
  `treatment_probabilities` docstring at `tmle.py:1710-1724`.
- `data/causal_data.py:428-438`, `data/known_mechanism.py` module docstring ("Weights"),
  `data/weighting.py` (section "A known treatment mechanism"; fix 111-121),
  `estimators/drtmle.py:576-584`, `estimators/base.py:158`.
- Technical reference: `point-treatment-tmle.md:1268-1271` (both readings, Bayes formula,
  remainder, causal-reading caveat); `adaptive-iptw.md:129`;
  `dr-tmle/supported-estimands.md:89,139`; `natural-extension-verdicts.md` rows (u) and (al); the
  LTMLE page's known-mechanism section; `evidence.md` row for the new study.
- User guide (review M8): `user-guide/data-design.md:79-104` (the main plain-words paragraph:
  which value to pass, a case-cohort example and a non-response-weight example),
  `user-guide/longitudinal.md:78,844`, `user-guide/survival.md:468`, `workflow.md:68`.
- `docs/roadmap.md:1362` (X62 (a)) names `mechanism_law`. Changelog entry.
- Prose procedure (`python -m tests.prose`, judge, `--update`, ledger reasons); `nox -s docs`.

## 9. Order of work

1. Implementation on cleverly-tmle `claude/project-thread-jl10mo` from main `80895cf`: carriers,
   refusals, entries, point route, longitudinal route, sites, tests W1-W12, call sites, sweep kinds
   and matrix entries, docs.
2. Implementation review (Opus medium) and remediation.
3. Study module, declaration and design test; design review; runner brief to the coordinator;
   results committed to the branch.
4. PR, CI green, admin merge; close the row; tell the coordinator and the X11 thread.

No dependency on other rows.

## 10. Open questions

1. Values `"target"` / `"sample"`: recommended (n1). Eric chose the keyword; the reply in the
   thread names the values.
2. 0/1 declarations exempt from the refusal: recommended (m5); both readings coincide.

## 11. Review findings and where they are handled

| finding | handled |
| --- | --- |
| B1 interval condition; misspecified gate | 3 (both consistent, product rate); 7 reporting cell |
| B2 control powerless | 7 law SW and computed control power |
| M1 DR-TMLE, AdaptiveIPTW, slabs | 2.4 refusals; `TiltedPropensity`; 3 per-path verdict |
| M2 site classification | 4 table |
| M3 entries | 2.1 item 2 |
| M4 long-horizon sites | 5 call sites; inventory by refusal run |
| M5 sizing and budget | 7 |
| M6 training masks | 5 W4, W9, W10 trainable learner and mutations |
| M7 plots and operations | 6 |
| M8 docs and causal reading | 3, 8 |
| M9 weight regression | 2.2 weighted classification with v = w / g0 |
| m1 reason code | 2.1 `INVALID_DECLARATION` |
| m2 preflight scope | 3 |
| m3 retention parents, W10 weight, truth | 2.2, 5 W10 |
| m4 provenance | 5 |
| m5 OQ1 wording, 0/1 declarations | 2.1, 10 |
| m6 truth uses Q_w and P_w(W) | 7 (here Q_w = Q0 because w does not read Y; the design test asserts both formulas agree on SW and differ on a Y-reading variant) |
| m7 citation slips | 0, 4 (support row `AI.known_weighted` is AdaptiveIPTW's; `drtmle.py:1138` is the companion check) |
| n1 name | 2.1 |

## 12. Rev 2.1 amendments (review 2, `plan-review-2.md`: 2 blockers, 5 majors, 5 minors, 3 nits; all adopted)

These override sections 2 to 7 where they differ.

1. **Law SW (B1).** Halve every weight coefficient: w = exp(0.4 A + 0.5 A W1 + 0.15 W1), so
   r(1 | W) = expit(0.4 + 0.5 W1); Kish ESS about 0.65 n; truth about 0.3304 against an unweighted
   ATE of 0.2341; control bias about -0.032 (-1.0 SD at n = 1,000, -2.0 SD at 4,000), far outside the
   0.25-SD margin. The design test measures each gated cell at the declared size (ESS, SE ratio,
   kurtosis, SE spread) and sizes R from the measured values for a family pass probability >= 0.95
   (guide "Sizing"), not from perfect calibration. The red-cell reading is the guide's ("Red cells"):
   a finite-sample label only when the 99% SE-ratio interval contains 1 and coverage is consistent
   with 0.95; anything else blocks the merge and goes to remediation. The control's explanation is the
   paired difference of control and reporting cell on shared draws (m5; no new gate).
2. **Longitudinal law (m4).** The design test writes the two-node law with coefficients, truth by a
   longhand g-formula on P_w, ESS >= 0.5 n, and a measured SE ratio at n = 4,000 before declaration.
3. **LTMLE odds tilts (B2).** `LTMLE._resolve_tilts` (`longitudinal/estimator.py:5061-5097`) turns a
   tilt on a declared node into a known policy from g0. Under `"sample"` with weights the node is not
   declared for this purpose: the existing `LTMLE_TILT_REFUSAL` fires (its alternative, IPSI, estimates
   the tilt with its mechanism term). W10 case: an LTMLE `Incremental` on a `"sample"` node is refused.
4. **`_known_factors` (B2)** (`longitudinal/estimator.py:1516-1527`) reads a per-node predicate
   (declared and not a `"sample"` weighted node), so the support key qualifiers
   (`_support.py:990-993`) and the summary note (`longitudinal/_summary.py:117, 166, 957-962,
   1041-1044`) carry no known factor for a `"sample"` node. W10 checks the key and the summary.
5. **Learners that ignore `sample_weight` (M1).** Under `"sample"` with weights, a
   `treatment_learner` (or any `SuperLearner` member) whose `fit` takes no `sample_weight` is refused
   before any learner, reusing `interventions/learned.py:574-605` (`_unweighted_member`);
   alternative "pass a classifier whose fit takes sample_weight". In W11.
6. **Tilted retention per plan (M2).** r̂_t is predicted at each plan's history design (as the
   estimated path, `sequential.py:1649-1657`); r0_t is read at the observed row (the convention of the
   shipped known treatment factor, 1430-1434); the factor is normalize over the two values of
   r0 r̂. W10 adds a stochastic plan that reads non-followers, with a mutation that predicts r̂ at the
   observed design and misses.
7. **Other longitudinal sites (M3).**
   - `longitudinal/gformula.py:1046-1093` (`declared_natural`): under `"sample"` the natural draw
     uses normalize(g0 r̂) at the node (keeps the design, same estimator as the other paths); W10 g-formula
     natural draw exact on the SMART law with the trainable classifier.
   - `validation/_interpretation.py:350-359, 402-424` (longitudinal fingerprint): per-node predicate.
   - `validation/_markov_placebo.py:393-430`: the re-declaration sets `law`; if the placebo treatment is
     independent of (history, w) the value is `"target"` by the point argument, else it carries the
     original `law`; the implementer verifies which and records it.
   - `sensitivity/_simulated_confounding_longitudinal.py:768-771`: carries `law`.
   - `_summary/_setup.py:271`: per-node predicate in the data summary wording.
   One test each in W10 or W12.
8. **Point corrections (M4).** `omitted_variable.py:3155-3162` keeps the raw test under both readings
   (the design randomized in the sample under `"sample"` too, and a benchmark refit would still divide
   by g0); its text says so; section 6 lists the benchmark as refused. `_summary/_setup.py:232` uses the
   predicate (W7 checks the data summary wording). `simulated_confounding.py:2112`: under `"sample"`
   the report says the declared design mechanism was carried with the tilt re-estimated.
9. **Exemption and law semantics (m1).** The refusal fires when the weights are non-constant
   (`np.ptp(w) > 0`; constant weights tilt nothing, so both readings coincide) and the declaration has
   a finite value farther than 1e-12 from 0 and 1. The exemption is per declaration (point
   declarations lie in (0, 1) and never qualify). `law=None` on data that is not refused reads as
   `"target"`. A `law` recorded on unweighted data that later gains weights takes its route; W12 pins it.
10. **Conditioning set (m2).** `treatment_covariates=` is already refused beside
    `treatment_probabilities=` (`known_and_restricted`), so the tilt classifier always sees the full
    adjustment set. No change; the docs say so.
11. **Weights v (m3).** v = w / g0(A | W) is normalised to mean one within each training fold (keeps
    the regularisation of the estimated branch for penalised learners); the diagnostics record the
    Kish ESS of v; v = 0 off the risk set at longitudinal nodes. Section 2.2's "r̂ in (0, 1)" becomes
    "r̂ in [0, 1] after the shipped clip (`_nuisance.py:2419`); a zero reaches `g_bounds` like any
    estimated mechanism".
12. **Test helper (n3).** W4 uses a new weighted cell-frequency classifier; the existing
    `CellMeanClassifier` (`tests/unit/_known_mechanism_support.py:241-268`) ignores `sample_weight`
    and must not be reused for the tilt.
13. **Budget (n1).** Measured 0.14 s per fit at n = 16,000 on 4 workers; the point cells cost under
    5 CPU-h at the sized R; the design test times them. `tmle.py:4863` follows 4787-4791 (n2).
