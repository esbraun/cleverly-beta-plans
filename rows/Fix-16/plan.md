# Fix-16 plan: a known treatment mechanism beside observation weights

Rev 1, 2026-11-14. cleverly-tmle base `709e220` (main). Thread "Fix weighted TMLE with known
propensity". Found by the X11 PR 2 review: a weighted fit with `treatment_probabilities=` divides
by the declared values, but when the weights depend on the treatment or the outcome the weighted
target's mechanism is not the design's, so a misspecified outcome model leaves a bias that does
not shrink with n (X11 probe: +0.006 at n = 20,000, SE 0.0053).

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| cleverly `data/weighting.py` | lines 1-100 (estimand, influence curve), 175-240 (which weighting problem is which) | the contract: every weighted fit estimates Psi(P_w), dP_w = w dP / E[w], every nuisance is a P_w conditional, the curve is (w / E w) D*_{P_w}; case-control and sampling weights (w = 1/pi(O), possibly reading A and Y) are the supported core use |
| cleverly `CausalData.from_frame` docstring | `data/causal_data.py:428-438` | already states: "With `weights=`, the declaration is the mechanism of the weight-tilted law, which equals the design mechanism when the weights depend on `W` only" |
| technical reference | `docs/technical-reference/point-treatment-tmle.md:1268-1271` ("Weights.") | same statement; "the declaration is the analyst's assertion" |
| Moore and van der Laan (2009), Sections 2 and 5 | as cited in `data/known_mechanism.py:1-12` (already read for the shipped feature) | remainder zero at g = g0 for any outcome regression; applied here at P_w with g = the P_w mechanism |
| roadmap X62 (a) | `docs/roadmap.md:1362` | the missing-outcome DR-TMLE weighted item already names the same condition |

No new external source is needed: the fix is the Bayes rule for the tilted law plus the shipped
estimated-mechanism TMLE.

## 1. What is wrong, exactly

Exact-law witness, run at `709e220` on `tests/unit/_known_mechanism_support.point_frame(2)`
(empirical law = law, n = 4,800, main-terms logistic outcome learner, which the law's table is
not, `cross_fit=False`), ATE, declared design mechanism `p0, p1`:

| weight | truth Psi(P_w) | fit with declared g0 | bias | SE |
| --- | --- | --- | --- | --- |
| `wt` (W only) | 0.355000 | 0.355000 | 0.000000 | 0.0156 |
| `wt * (1 + A)` | 0.370161 | 0.359158 | -0.011003 | 0.0143 |
| `wt * (1 + A) * (1 + 2Y)` | 0.303369 | 0.253451 | -0.049919 | 0.0097 |
| `wt * (1 + 2Y)` | 0.287589 | 0.257789 | -0.029801 | 0.0120 |

Declaring instead g_w(a|W) = g0(a|W) m(a,W) / sum_a' g0(a'|W) m(a',W) with m(a,W) = E[w | A = a, W]
(computed from the law) returns the truth to 4e-13 in all three rows. Script:
`rows/Fix-16/witness.py`.

So the arithmetic is right *for the documented reading* (the declaration is the P_w mechanism)
and wrong for the reading most trial analysts hold (the declaration is the mechanism of the rows
as drawn). The two coincide when w depends on W only. Nothing checks which reading the user
means, the `fit()` docstring (`estimators/tmle.py:1710-1724`) does not mention weights at all, and
the reading cannot be inferred from data: with continuous W, whether w depends on (A, Y) given W
is not testable without a model.

Both readings occur in practice:

- **P_w reading ("weighted").** Randomization happened in the population the weights restore:
  a case-cohort or outcome-dependent subsample of a randomized cohort, two-phase designs, a trial
  population reached through sampling weights. The declared g_pop is P_w(A|W) and is used as is.
  `tests/unit/test_learned_rule_ep.py:335-368` is exactly this case (weights read A and Y; the
  declaration is the population mechanism) and is correct today.
- **Sample reading ("sampled").** Randomization happened in the rows as drawn, and the analyst
  then tilts by a weight that reads A or Y (an analytic or non-response weight fitted after
  assignment, a weight learned with the outcome). The declared g0 is P(A|W); the fit must use
  g_w.

Reweighting the declaration unconditionally (the first remedy the finding suggested) would break
the P_w reading, which is the case the weighting module is built for. Refusing every weighted
known fit would break W-only transport and survey weights, which are exact today (support row
`AI.known_weighted`, `tests/unit/test_known_treatment_mechanism.py:451`).

## 2. Scope

**Ships.**

1. A required declaration of the reading whenever a known mechanism meets observation weights:
   a new keyword `mechanism_law: Literal["weighted", "sampled"] | None = None` on every entry
   that takes a point declaration (`CausalData.from_frame`, `CausalData.with_known_mechanism`,
   `TMLE.fit` and the estimators whose `fit` forwards `treatment_probabilities=`, `cleverly.tmle`)
   and on the longitudinal entries that take `treatment_probabilities=` or
   `censoring_probabilities=` (`LongitudinalData.from_frame` / long form,
   `with_known_mechanisms`, `LTMLE.fit`). It is stored on the carrier
   (`KnownMechanism.law`, `KnownNodeMechanisms.law`).
   - weights present, declaration present, `mechanism_law=None`: refused before any learner with
     `KNOWN_WEIGHTED_LAW_REFUSAL` (reason `AMBIGUOUS_DECLARATION` if that reason exists, else
     `USER_DECLARATION`; implementer checks `_refusal.RefusalReason`), text in 2.1.
   - no weights: the keyword is optional; either value is recorded and changes nothing (the two
     laws are the same law). A unit-weight column counts as weights (the data layer keeps it).
   - `"weighted"`: today's arithmetic, unchanged. Every guarantee of a known mechanism holds at
     P_w. No number moves.
   - `"sampled"`: the fit derives the P_w mechanism from the declaration (section 3), and the
     fit is an **estimated-mechanism** fit for every downstream reader: `treatment_mechanism`
     reads `"estimated"`, the support key drops `known_mechanism`, the interval conditions are
     the ordinary TMLE ones (outcome regression or weight regression consistent, product rate).
2. The same for longitudinal declared treatment factors **and declared retention factors**: the
   P_w factor at node t is g0_t(a | H_t) m_t(a, H_t) / sum_a' g0_t(a' | H_t) m_t(a', H_t) with
   m_t(a, H_t) = E[w | A_t = a, H_t, at risk at t]; for retention, the same with C_t in place of
   A_t over the two values. LTMLE, SDR, IPSI, `SequentialIPW` and the g-formula's natural draws
   read the derived factors through the one `Mechanism` object (`longitudinal/sequential.py`
   1428-1436, 1514-1519), so one change covers them.
3. Docs: the reading stated in the `fit()` docstrings, `data/known_mechanism.py`, the weighting
   module, the technical reference, the user guide page on known mechanisms, and the DR-TMLE
   weighting docstring that calls the divisor "the weighted fit" (`data/weighting.py:111-121`,
   `estimators/drtmle.py:576-584`), which is false for a declaration.

**Refused (unchanged, or new text).**

- `"sampled"` beside a DR-TMLE guard with the Q guard (`guard` containing `"Q"`): it fluctuates
  the mechanism along equation (9), and the derived mechanism's leave-two-out designs read the
  declaration in every fold (`_nuisance.py:2862-2870, 3020, 3083-3087`). Implementer: if the
  leave-two-out path can rebuild g_w per fold from the per-fold m, ship it; else refuse with
  text naming the step that is missing (`"sampled"` needs the weight regression refitted in each
  leave-two-out design). Decide during implementation and record which in the plan rev 2.
- `"sampled"` with `weights_estimated=True`: allowed; the interval conditions on the weights as
  every estimated-weight fit does (no change to `estimated_weight_plugin` rules).
- Everything already refused beside a declaration stays refused (`KNOWN_CTMLE_REFUSAL`,
  classifier ratio, screening, `treatment_covariates=`, composite missing treatment, dose,
  `SurvivalDRTMLE` weights, `SurvivalCTMLE`, structural nested mean, optimal-rule value with
  weights).

**Out of scope.** The efficient estimator of Psi(P_w) in the model where g0 is known in the
sample reading. Its EIF subtracts the projection on the treatment tangent space,
(E[w|A,W] - E[w|W]) / E w * (plug-in(W) - psi), which is nonzero when w reads A. The shipped
estimator with the nonparametric curve is valid, not efficient in that smaller model. This is a
statement in the docs, not a gap: the estimator reports the right variance of itself.

### 2.1 Refusal text

`KNOWN_WEIGHTED_LAW_REFUSAL`:

> treatment_probabilities= with weights= needs mechanism_law=. A weighted fit estimates the
> effect in the weight-tilted population, so it must divide by that population's treatment
> mechanism. Pass mechanism_law="weighted" when the declared probabilities hold in the
> population the weights restore (randomization before sampling, or weights that depend on the
> covariates only, as survey and transport weights do), or mechanism_law="sampled" when they
> hold in the rows as drawn and the weights may read the treatment or the outcome; the fit then
> estimates E[w | A, W] and the mechanism counts as estimated.

The longitudinal variant names `treatment_probabilities=` / `censoring_probabilities=`.

## 3. Theory

Estimand: Psi(P_w), unchanged. Under P_w, Bayes' rule gives
P_w(A = a | W) = g0(a|W) E[w | A = a, W] / E[w | W], and E[w | W] = sum_a g0(a|W) E[w | a, W],
so only m(a, W) = E_P[w | A = a, W] (unweighted, under the sampling law P) is needed. With Y in
w, m integrates Y out; the formula is unchanged. Same per node in time, conditioning on H_t and
being at risk.

Influence curve: the shipped weighted curve (w / mean w) D*(Q*, g_w)
(`data/weighting.py:51-77`) with g_w replaced by its estimate. Remainder at (Q, g_hat_w):
E_{P_w}[(g_w - g_hat_w) / g_hat_w * (Q_w - Q)] per arm, a product of the weight-regression error
and the outcome error. **Linear-remainder verdict**: it does not have the linear-remainder form
when m is estimated (it is the ordinary double-robust product). Intervals ship as for any
estimated-mechanism TMLE: under the product-rate condition; the fit's support rows are the
estimated-mechanism rows, and the new study (section 5) is the evidence for the `"sampled"` route
itself. With `"weighted"` the remainder is identically zero as today (known mechanism of P_w).

Bounds: g_hat_w goes through the same `g_bounds` truncation as an estimated mechanism (the
known-values bound refusal, `tmle.py:2285-2326`, applies to `"weighted"` only, since g_hat_w is
not a declared value).

The weight regression: a new estimator keyword `weight_learner` (default: the default regression
library used for continuous outcomes, `learners` module; implementer names the exact constant),
fitted **unweighted** on (A, W) (point) or (A_t, H_t) among rows at risk (time), cross-fitted on
the fit's folds (in sample when `cross_fit=False`), clustered folds when `id=`. Predictions are
floored at a small positive value relative to mean(w) (1e-8 * mean w) so g_hat_w stays a
probability; the floor is reported if it binds. One regression with A as a feature, evaluated at
each arm, is used (not one per arm), so arms with few rows borrow strength; a per-arm option is
not offered.

Witness of the formula: section 1 (true m gives the truth to 4e-13).

## 4. Code

Point treatment:

- `data/known_mechanism.py`: `KnownMechanism.law: Literal["weighted", "sampled"] | None`;
  `KnownNodeMechanisms.law`; `KNOWN_WEIGHTED_LAW_REFUSAL` (+ longitudinal text); parser takes
  `law=`; `subset` keeps it.
- `data/causal_data.py`: `from_frame(..., mechanism_law=None)` (docstring 428-438 rewritten),
  `with_known_mechanism(treatment_probabilities, *, mechanism_law=None)` (1637), and one check
  `_refuse_ambiguous_weighted_declaration` run where both weights and the declaration are known
  (end of `from_frame`, in `with_known_mechanism`, and in any `with_weights`-style method if one
  exists; implementer greps `replace(self, weights=`).
- `estimators/tmle.py`: `fit(..., mechanism_law=None)` forwarded at 1757 and 2001-2031; docstring
  1710-1724 adds the weights paragraph; `treatment_mechanism` at 4787-4791 reads `"known"` only
  for `law != "sampled"` or unweighted; `_refuse_moved_known_values` (2285) skips `"sampled"`.
  `cleverly.tmle(...)` (7149) gains the keyword. Other `fit` signatures that forward
  `treatment_probabilities` (`drtmle.py`, `iptw.py`, `ep.py`, `study.py`, `methods.py`) gain it;
  implementer greps `treatment_probabilities=` in `src/`.
- `estimators/_nuisance.py:2375-2406`: in the known branch, when `data.is_weighted` and
  `data.known_treatment.law == "sampled"`, call a new helper `tilted_known_propensity(data,
  weight_learner, folds, groups)` in a new module `estimators/_tilted_mechanism.py` that
  returns a plain `Propensity` (not `KnownPropensity`) of g_hat_w; incremental and policy sets
  then take the estimated path (`mechanism_known=False`). The DRTMLE companion: the companion is
  prepared with `weights=None` (`drtmle.py:1103-1113`), so its declaration is its own; check
  whether the companion composition with `"sampled"` is well-posed, else refuse.
- `estimators/base.py:158` (`treatment_mechanism` doc) and the summary line that prints
  "a known" / "an estimated" (`tmle.py:4863`).
- Support keys: `_support_rows.py` computes `known_mechanism` from `known_treatment is not None`
  in several places (`effect_curves.py:1619`, `targeting_curves.py:1127`, `ep.py:1311`,
  `drtmle.py:1138`, `iptw.py:1062`). Add one predicate `declares_known_mechanism(data)` on
  `CausalData` (true when the declaration exists and is not `"sampled"`-with-weights) and use it
  at every site where the qualifier means "the fit divides by a declared value". Implementer
  greps `known_treatment is not None` and classifies each site (carry-the-declaration readers
  such as bootstrap, subset and simulated confounding keep the raw test).

Longitudinal:

- `longitudinal/data.py` (`from_frame` 542, long form 1107, `with_known_mechanisms` 1333):
  `mechanism_law=`, the same refusal.
- `longitudinal/sequential.py` 1428-1436 and 1514-1519: under `"sampled"` with weights, replace
  `declared` / `retention` by the tilted factor from the same helper (node-wise, rows at risk),
  and do not append the node to `known_treatment_nodes` / `known_censoring_nodes` (so IPSI keeps
  its mechanism term, the pooled censoring path is not skipped incorrectly, and the summary reads
  estimated). `preflight_known_mechanisms` (1779-1862) and `known_product_refusal` (1865-1927)
  apply to `"weighted"` only.
- `LTMLE.fit` / `SDR` / `IPSI` keyword plumbing; `weight_learner` on `LTMLE`.

## 5. Tests

Exact laws (`tests/unit/test_known_mechanism_weights.py`, new):

- W1 refusal: weights + declaration + no `mechanism_law` refuses before any learner, at every
  entry (frame, container, `cleverly.tmle`, LTMLE wide and long), with the text pinned
  (`assert_refused_before_any_call`).
- W2 `"weighted"` with W-only weights equals today's fit bit for bit (`test_a_weighted_fit_...`
  moves here or adds the keyword).
- W3 `"weighted"` P_w reading is exact: build a population law (point_frame), declare the
  population mechanism, and form the sample by giving each row weight w = 1 / pi(A, Y, W) on a
  sample whose cell counts are population counts times pi (choose pi in the law's denominators
  so the counts are whole). Fit with `"weighted"` returns Psi(population) to 1e-9 with a wrong
  outcome learner. Mutation control: the same fit with `"sampled"` and the true m (a fixed
  weight learner returning the law's m) is wrong by more than 1e-3.
- W4 `"sampled"` exact: the section 1 law with A- and Y-dependent weights, a fixed
  `weight_learner` that returns the law's m(a, W), wrong outcome learner: estimate equals
  Psi(P_w) to 1e-9 for ATE, ey0, ey1, ATT, ATC, RR, OR (truth by enumeration). Mutation control:
  `"weighted"` on the same data is off by the section 1 biases (> 1e-2).
- W5 nonzero witness of the m term: a weight learner that returns m with the A-dependence
  removed (E[w|W]) reproduces the `"weighted"` (wrong) estimate; one that returns the law's m
  does not. This guards a sign or a dropped arm in the Bayes formula.
- W6 three arms: `point_frame(3)` with A-dependent weights, exact.
- W7 status: `"sampled"` fit reads `treatment_mechanism == "estimated"`, its support key has no
  `known_mechanism`, the summary says estimated; `"weighted"` reads known.
- W8 incremental and discrete policies under `"sampled"` carry the mechanism term
  (`mechanism_known=False`) and are exact at the law with a fixed weight learner.
- W9 cross-fitted `"sampled"` on the replica folds (`ReplicaFolds` mixin) is exact.
- W10 longitudinal: a two-node exact law (`_known_mechanism_support` longitudinal law, with a
  weight reading A_1, L_1 and Y and censoring after node one), declared treatment and retention
  under `"sampled"` with a fixed node weight learner returning m_t: LTMLE exact; `"weighted"`
  mutation off. SDR and IPSI exact on the same law.
- W11 the bootstrap, a data-subset refutation and simulated confounding carry `law` on the
  declaration (subset keeps it; a rewritten treatment drops the declaration as today).
- Existing tests that combine weights with a declaration add `mechanism_law="weighted"`
  (the inventory: `test_known_treatment_mechanism.py:451`, `test_adaptive_iptw_support.py:223`,
  `test_adaptive_iptw_status.py:235`, `test_adaptive_iptw_refute.py:150,262`,
  `test_learned_rule_ep.py:351,394`, studies `canonical_adaptive_iptw.py:476`,
  `survival_node_bounds_law.py:404`). These are call-site edits; no recorded result changes, so
  the study manifests get a result-neutral entry in `tests/canonical/provenance-revisions.md`,
  not a rerun.

## 6. Plots and assessment

The change adds one option value (`mechanism_law="sampled"`) that changes what the mechanism is;
no new result class, method, engine, target family or estimand. Support-key value: none new (the
`"sampled"` fit carries the estimated-mechanism key, which exists).

| operation | `"weighted"` | `"sampled"` |
| --- | --- | --- |
| plots `overlap`, `weights`, `influence`, `balance`, `learners`, `repeats`, `curve` | unchanged (no number moves) | supported: they read `nuisance.propensity`, which holds g_hat_w; `learners` shows no treatment learner and gains the weight learner if the plot lists nuisance learners (implementer checks `plotting`); test: `test_known_mechanism_weights.py::test_sampled_plots` draws each on a `"sampled"` fit |
| refutations (placebo, data subset, random common cause, bootstrap refit) | unchanged | supported; placebo drops the declaration as today (rewritten treatment); subset carries `law`; test W11 |
| validation (`refute`, generated data) | unchanged | supported; `_point_generated.py:772-980` copies `known_treatment` and must copy `law`; test W11 |
| sensitivity (E-value, omitted-variable, positivity, marginal bounds, simulated confounding) | unchanged | positivity reads the declaration at `positivity.py:1524,1650` when known: under `"sampled"` it must read the fitted g_hat_w (use the new predicate); omitted-variable benchmark refusal for known (`omitted_variable.py:3155`) applies to `"weighted"` only; simulated confounding carries `law`; test per operation in the new file |

Capability sweep: add kinds `tmle_known_sampled_weights` and `ltmle_known_sampled_weights` to
`KINDS` in `tests/unit/_capability_sweep_support.py`; plot result matrix entries for the same two
fits once Fix-13's matrix is on main (if not yet merged at implementation time, add them in the
Fix-13 rebase; note in PR).

## 7. Studies

One registered study, `known-mechanism-sampled-weights` (cloud, Python, run-only runner):

- Law PS: W = (W1 ~ N(0,1), W2 ~ Bern(0.5)); randomized in the sample, g0(1|W) = 0.3 + 0.4 W2;
  Y ~ Bern(expit(-0.5 + A + W1 + 0.5 A W1 + 0.5 W2)); w = (1 + A)(1 + 1.5 Y) exp(0.3 W1)
  (reads A, Y, W). m(a, W) known in closed form for the truth; Psi(P_w) by 10^7-draw MC (or
  quadrature over W1), ATE.
- Fits: `"sampled"` with the default weight learner, main-terms logistic outcome learner
  (misspecified: no interaction) and a correct outcome learner; cross-fitted (5 folds).
- Control (failure: the old reading): `"weighted"` on the same draws; its bias in SE units must
  grow with n. Power: at the X11 probe size, |bias| / SE ~ 1.1 at n = 20,000; the control is
  read as a power check on the mean bias over replicates (detects with probability ~ 1 at 1,000
  replicates).
- Ladder: n = 1,000, 4,000, 16,000. Replicates: 1,000 per cell. Calibration gate: coverage of the
  95% interval with the family-wise rule of `guide/studies.md` (the design review computes the
  pass probability; at 1,000 replicates and true coverage 0.95 the lower 99% bound is about
  0.932).
- Bias gate: |mean bias| / MC SE below the registry rule at each n for `"sampled"` with the
  misspecified outcome learner (this is the DR claim the defect broke).
- Longitudinal cell: two-node LTMLE with a known node-one treatment, w reading A_1 and Y,
  n = 4,000, 1,000 replicates, `"sampled"` vs `"weighted"`.
- Budget: point cells ~ 3 x 2 x 1,000 fits at about 0.5 to 4 s each with a small learner library
  (estimate ~ 10 CPU-h); longitudinal ~ 5 CPU-h. Cloud, under 24 h on 4 cores. The design review
  sets the final numbers.
- Red-cell reading declared before the run: a calibration red cell at n = 1,000 only, with the
  larger cells green, is read as a small-sample shortfall and labelled in the support row;
  any red at 16,000 or any bias red blocks the merge.

## 8. Docs

- `estimators/tmle.py` `fit` docstring (treatment_probabilities and new keyword), the same for the
  other forwarding `fit`s and `cleverly.tmle`.
- `data/causal_data.py:428-438`, `data/known_mechanism.py` module docstring (a "Weights"
  paragraph), `data/weighting.py` (new short section "A known treatment mechanism" and the fix of
  111-121), `estimators/drtmle.py:576-584`.
- `docs/technical-reference/point-treatment-tmle.md:1268-1271` ("Weights." rewritten with the two
  readings, the Bayes formula and the remainder), the LTMLE technical-reference page's
  known-mechanism section, `docs/technical-reference/evidence.md` row for the new study.
- User guide: the page that documents `treatment_probabilities=` (implementer greps
  `docs/user-guide` and `docs/getting-started`) gains a plain-words paragraph: which value to
  pass, with the case-cohort and the post-randomization-weight examples.
- `docs/roadmap.md:1362` (X62 (a)) now says the declared mechanism must be declared with
  `mechanism_law`; no roadmap item is delivered or added. Changelog entry.
- Prose ledger procedure (`python -m tests.prose`, `--update`).

## 9. Order of work

1. PR (single): keyword, refusal, point `"sampled"` route, longitudinal route, tests W1-W11,
   call-site updates, docs, sweep kinds, study modules and declaration.
2. Design review of the study; runner brief to the coordinator; results committed to the branch;
   then the PR opens and merges on green CI.
3. Tell the X11 thread (its docs point at `mechanism_law`) and the coordinator.

No dependency on other rows. Fix-13 (plot matrix) and Fix-14 (#648 sweep coverage) may land
first; rebase and add entries then.

## 10. Open questions

1. **Required declaration or a default?** Recommended: required beside weights. A default of
   `"weighted"` reproduces the silent defect for sample-randomized analysts; a default of
   `"sampled"` silently degrades the case-cohort and W-only cases (estimated m in place of an
   exact known mechanism). The keyword costs one word and the refusal says which to pass. This
   is an API choice; Eric is asked on a decision card.
2. **Derived g_w from g0 x m, or drop the declaration and estimate g_w directly?** Recommended:
   g0 x m. It uses the design information; with W-only weights m is flat in A and g_hat_w is
   close to g0 with no treatment-model error; positivity comes from the design.
3. **Name.** `mechanism_law` with values `"weighted"` / `"sampled"`. Alternatives
   `known_mechanism_population`, `"population"` / `"rows"`. Reviewer may propose.
