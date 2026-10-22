# X82 part I plan: every applicable instrument for AdaptiveIPTW (rev 2)

- Row: X82 part I (TRACKER row 31; `X82-plan.md` rev 5, sections 6 and 7.1 row I). X21 merged as
  cleverly-tmle #395, so the row is unblocked. Base: cleverly-tmle main d3b76a06 (after #397,
  part C2/C3).
- Branch: `claude/project-thread-jb62tt` in both repos. Thread "Adaptive-IPTW refuters (X82
  part I)".
- Reviews: the X82 planning thread (Opus medium) reviews this plan and the implementation.
- Follow-up: SI (`X82-plan.md` 7.2, cell AI1) adds the registry rows after this part merges. Until
  then every study-backed AdaptiveIPTW reading prints descriptively.
- Rev 2 records the review (`X82I-plan-review.md`, APPROVE): R1 (the zero mean needs unit
  weights), Q1 (CTMLE strategy in `method`), the nits, and two changes the implementation forced
  (the witness sizes and the cross-fitted placebo witness, 2.1).

## 1. What the matrix asks for

`X82-plan.md` section 6, column AdaptiveIPTW, and what this part does with each cell. "Today"
is main d3b76a06, checked by the probes of section 6.

| instrument | matrix | today | this part |
| --- | --- | --- | --- |
| placebo (permute, draw) | V (Part I) | refused (`OPERATION_REFUSALS["refute"]`) | runs; the t rule, descriptive until SI. Known mechanism: the refit keeps the placebo law's arm shares (shipped `_placebo_data`) |
| random common cause, paired shift | D | refused | runs, L0 |
| noise-column generated report | V² | refused | runs through the generated tests on data with the noise column. No new code (it is a caller composition, as for TMLE) |
| subset | V/D⁷ | refused | runs; descriptive until SI. SI may register a row only for `influence_curve` fits (known mechanism, complete data) |
| bootstrap stability, measurement error | D | refused | runs, L0 |
| generated outcome, held design: bias | V | refused | runs; L2 from the exact row at `R >= 400` |
| generated outcome, held design: SE ratio, coverage | V/D⁸ | refused | runs on an `influence_curve` fit; withheld on a fit that reports no interval (section 3.4) |
| plasmode: bias, SE ratio, coverage | V | refused | as the held design. Known mechanism: the draw takes `A*` from it (shipped `_PlasmodeLaw`) |
| negative-control outcome, pre-treatment form | V⁹/D⁷ | refused | runs; descriptive until SI. Needs one fix (section 3.3) |
| future-treatment exposure | - | - | not applicable (point treatment) |
| simulated common cause | D (point scope) | refused | runs on the arm axis (section 4). Regimes stay refused under part F (g) |
| E-value | D/V¹¹ | runs on a fit with an interval; refused on an estimated mechanism | adds the derived risk ratio (section 5). The estimated-mechanism refusal stays, as for C-TMLE shared `oat` (`X82-G-plan.md` 2.3) |
| omitted-variable bound | X | refused (`api_redirection`) | stays refused: no outcome regression |
| missingness tilt, tipping gamma | X | refused (`api_redirection`) | stays refused: no outcome regression |
| marginal sensitivity model bounds | X | - | not applicable |
| `truncation_curve` (not an X82 instrument) | - | refused, X81 (c) | unchanged |

## 2. Theory specific to AdaptiveIPTW

The instrument theory is `X82-plan.md` section 5. This section states only what differs for this
estimator. Notation: `g` the treatment mechanism, `Q_r = E(T | I = 1, g(W))` the reduced
regression, `g*` the tilted mechanism, `pi_a` the arm share.

### 2.1 Placebo, known mechanism: the estimate is the arm-mean contrast

On the placebo law the exact mechanism is constant, `g_0(a | W) = pi_a` (the empirical arm
shares, `_placebo_data`). With a constant `g`, the reduced regression on `g(W)` has one distinct
regressor value, so `Q_r` is a constant `c_a` on the arm. The tilt covariate `H = c_a / pi_a` is
then constant, so `g*` is constant, and the score equation `P_n[w H (I - g*)] = 0` gives
`g* = P_n[w I] / P_n[w]`. The targeted form is therefore

`psi_a = P_n[w I Y] / P_n[w I]`,

the weighted arm mean of the permuted data. The ATE is the difference of weighted arm means.
With unit weights, over all permutations of the recorded treatment, its mean is exactly 0 (each
unit lands in arm `a` with probability `n_a / n`). With general weights a weighted arm mean is a
ratio, so its permutation mean is not exactly the overall weighted mean (R1). On weighted fits
the tests assert only the per-refit identity. This holds whatever the bounds, as long as `g_bounds` does not
bind at `pi_a`. A bound that binds clips `g` and `g*` to a constant again, so the same closed
form holds after the tilt.

The one-step form at a constant `g = pi_a` is `P_n[w I Y]/(pi_a P_n[w]) - P_n[w D_g]/P_n[w]` with
`D_g = (c_a/pi_a)(I - pi_a)`. With an intercept-only reduced fit, `c_a` is the weighted arm mean,
and the form also equals the weighted arm mean whenever `pi_a` equals the realized arm share,
which a permutation preserves. A learner that is not intercept-equivalent on a constant regressor
breaks this, and the witness names that condition.

**Witness (exact enumeration).** `n = 10` (the `CausalData` floor), 5 treated, unit weights, a
fixed `(W, Y)`, a declared known mechanism. The package's placebo construction applied to each of
the `C(10, 5) = 252` distinct assignments, through `AdaptiveIPTW.refit`, gives an in-sample ATE
whose mean over the 252 is 0 to `1e-12`. Each in-sample refit equals the difference of arm means
to `1e-12`, in both forms. A weighted fit asserts the per-refit identity only (R1).

**Cross-fitted placebo (rev 2).** Cross-fitted, the reduced regression is fitted per fold, so
`c_a` varies by fold and the arm-mean identity does not hold. With 5 of 10 treated, the shares
are `1/2`, and swapping the two labels maps each assignment to its complement. The construction
is then antisymmetric: the refit on the swapped assignment is the negated ATE, to `1e-12`. The
test checks this on 20 assignment pairs. Antisymmetry gives a zero enumeration mean, so the
cross-fitted claim is still exact, through a different identity. The stale-row mutation runs in
sample only.

**Mutation controls.**

| mutation | what fails |
| --- | --- |
| the refit drops the known mechanism and estimates `g` (the pre-A1 behaviour) | the refit's inference status reads `estimated_mechanism_plugin`, so the status check fails (shipped generic witness, run here on AdaptiveIPTW) |
| a stale-row placebo: two declared rows keep their observed treatment | the enumeration mean is the computed nonzero value, and the test reads it |

### 2.2 Placebo, estimated mechanism

`X82-plan.md` 5.13 gives AdaptiveIPTW "V within scope" for the placebo, because the t rule uses
no SE. The WP302 linear term is `P_0[(Q_0 - Q_{r,0})(g_0 - g_n)/g_0]`. On the placebo law `g_0`
is the constant `pi_a`, so `Q_{r,0} = E[Y]` and the term is
`E[(E[Y | W] - E[Y]) (pi_a - g_n(W))] / pi_a`. A `g_n` fitted to a treatment independent of `W`
has an error whose dependence on `W` is pure noise, so the term adds permutation variance and has
first-order conditional mean zero. It is not exactly zero: the permutation law of a logistic
coefficient is not exactly symmetric. That is the same status as DR-TMLE's placebo (5.13), and SI
measures the size on AI1. The report names nothing more than 5.1.3's reading.

### 2.3 Random common cause on a known-mechanism fit

A known-mechanism fit fits no treatment learner. The reduced regression reads `g(W)` only. So a
noise column enters no fitted function, and the paired shift is exactly 0. This is a nonzero-
witness pair: on the same data, the estimated-mechanism fit's shift is nonzero, because the
logistic `g_n` reads the noise column. The test asserts both: 0 to `1e-12`, and above `1e-6`.

### 2.4 Subset and negative control

Both read the fit's SE. On an `influence_curve` fit (complete data, declared mechanism) the
interval is Theorem 1 of WP302 with the linear term identically 0 (`g_n = g_0`), so the subset
reference of 5.3 and the negative-control z of 5.7.3 have the same theory as TMLE's. A registry
row still needs SI's cell (L2 is not exact here). On a fit that reports no interval the SE is
`plugin_std_error`, a diagnostic, and both readings stay descriptive by the registry's inference
axis. The detail line says so (section 3.2).

### 2.5 Generated outcomes and plasmode

The draws are i.i.d. given the held design (or from the plasmode law), so the bias reading is
exact for any estimator. It reaches L2 at `R >= 400` through the shipped exact rows. The SE-ratio
and coverage rows are scoped to `influence_curve`. On a known-mechanism fit the held design and
the plasmode keep the declared mechanism on every draw, so the refits stay `influence_curve`.
They also keep the fit's `form` and cross-fitting. The measurement-error bootstrap holds the
declared mechanism too. The random-common-cause exact 0 of 2.3 needs complete data: with a
missing outcome the missingness learner reads the noise column.

## 3. Changes in `refute`

### 3.1 The gate

- Remove `_refuse_adaptive_iptw` from `_REQUEST_RULES` and the `refute` entry of
  `estimators/iptw.py:OPERATION_REFUSALS`.
- Remove `"refute"` from the AdaptiveIPTW override in `assessment.py:assessment_capabilities`
  (keep `truncation_curve`). The `refute` capability row then reads `refute_refusal`, as on
  every other point fit.
- The other `_REQUEST_RULES` apply unchanged. AdaptiveIPTW refuses a continuous treatment, an
  intermediate and a learned rule at fit time, so their rules do not arise.

### 3.2 Readings that use a plug-in SE

On a fit whose status withholds an interval (`supplies_inference` false: AdaptiveIPTW with an
estimated mechanism, and the existing C-TMLE `oat` and selector paths and F35 baselines), three
readings use `plugin_std_error`:

| reading | today | change |
| --- | --- | --- |
| placebo extra "mean reported SE over SD of the draws" | names it "reported SE" | names it with `spread_name(status)`, as the other details do |
| subset detail | "against X from sampling m of n units alone" | appends "; the fit reports no interval, so the reference uses the plug-in spread of its curve, a diagnostic" |
| negative control | already names "plug-in standard errors" | none |

This is wording only; no verdict changes, because no registry row covers a withheld status.

### 3.3 The negative-control estimator

`_control_estimator` sets `q_bounds` to the control's range on a cross-fitted fit.
`AdaptiveIPTW` refuses `q_bounds` (it fits no outcome regression and has the identity scaler), so
the control refit raises `MethodConfigurationError` today (probe P1). Change: an estimator with
`_uses_corrections() is False` and an identity scaler is returned unchanged, with no bounds. The
control's reduced regression regresses the control on `g(W)`; a classifier reduced learner with
a continuous control fails in the refit, and the report names that failure, as for a point TMLE
with a classifier outcome learner (shipped behaviour).

Test: a cross-fitted AdaptiveIPTW with a pre-treatment control runs, and its estimate equals a
direct `AdaptiveIPTW.refit` on the control outcome at the same seed.

### 3.4 Withhold SE ratio and coverage where the fit reports no interval

`_generated_outcome_test` prints SE ratio and coverage from `plugin_std_error` on a fit with a
withheld status. The registry already keeps them out of the verdict (inference axis), but the
numbers print beside "outside [0.85, 1.15]" and read like a finding about an interval the fit does
not report. `X82-plan.md` note 15 and n5 say these readings do not exist there.

Change: the readings print only when the covariate part vanishes **and** the original fit's
status supplies inference. Otherwise the detail says "standard-error ratio and coverage withheld
(the fit reports no interval: `<status>`)". This applies to every withheld status, so C-TMLE
`oat` and selector paths and F35 baselines change with it ("fix the pattern").

Witness: an estimated-mechanism AdaptiveIPTW and a C-TMLE `oat` fit print bias only. Mutation
control: the known-mechanism AdaptiveIPTW on the same law prints all three readings.

### 3.5 The scope read of an AdaptiveIPTW fit

`_interpretation.fit_configuration` fingerprints `outcome_learner`. AdaptiveIPTW fits no outcome
regression; its reduced regression uses `reduced_outcome_learner`, else `outcome_learner`, else
the default library (`iptw.py` class docstring). The form changes the estimator. Changes:

| axis | AdaptiveIPTW value |
| --- | --- |
| `method` | `"AdaptiveIPTW"` for `form="targeted"`, `"AdaptiveIPTW[one_step]"` for `form="one_step"` |
| `method`, CTMLE (Q1) | `"CTMLE[<strategy>]"`, and `"CTMLE[oat:<oat_design>]"` for `strategy="oat"` |
| `learners` | the reduced-regression learner, then the treatment learner unless known, then the missingness learner when an outcome is missing |

Witness: two fits that differ only in `reduced_outcome_learner` have different fingerprints, and
two that differ only in `outcome_learner` while a reduced learner is set have equal ones. Two
fits that differ only in `form` have different `method` values. Mutation control: the pre-change
read gives the opposite on both pairs.

Question for the review (Q1): `CTMLE` strategies have the same gap. `method` reads
`type(estimator).__name__`, so a greedy-only row (SP cell C1) would cover a per-arm `oat` fit.
This part does not change CTMLE, because SP's run in flight records `method` in `cells.csv`. The
fix belongs before SP registers C1's row. Should Part I fix it, or SP?

**Answer (review Q1): Part I.** `validation._interpretation.method_axis` encodes the strategy as
in the table above. SP's `cells.csv` records the class name, so SP's registry row for C1 states
`methods=("CTMLE[greedy]",)` when it registers. Test: a `CTMLE[greedy]` row does not cover a
`CTMLE[oat:per_arm]` fit.

## 4. Simulated common cause

`_refuse_binary_estimator` admits `{TMLE, CTMLE, DRTMLE}` by exact class. `X82F-plan.md` 6 (F3)
replaces the class set with a declared attribute (`simulated_confounding_replay = True`) and an
enumeration test, and defers the AdaptiveIPTW witness to this part.

| step | content |
| --- | --- |
| gate | remove `_refuse_adaptive_iptw` from the fit-wide rules and the `simulated_confounding` entry of `OPERATION_REFUSALS`. Add `AdaptiveIPTW` to the binary set, or set the attribute if F3 has merged first |
| scope | the arm axis: arm means, ATE, RR, OR, and PAR and PAF where AdaptiveIPTW reports them. The fixed-regime replay stays refused by the shipped regime refusal ("exact ordinary TMLE only"), which part F (g) holds. A missing outcome or treatment follows F1b (e), with `observation_reads` |
| reading | unchanged: descriptive movement under the declared latent law. The refit is the stored `AdaptiveIPTW` |
| witnesses | the zero-strength cell reproduces the fit's estimate exactly (it is the original fit); a nonzero treatment-strength cell moves the estimate by more than `1e-6`; on a known-mechanism fit the cell's refit keeps the declared mechanism (status `influence_curve`) |

Probe P3 (section 6) ran the arm-axis cells with the gate patched: ATE, `ey1` and RR move, and
the zero cell equals the fit. Coordination: the part F thread hears of this before the PR opens,
so F3 keeps AdaptiveIPTW in its enumeration test.

A known-mechanism fit: the shipped replay carries the exact mechanism of the flipped treatment,
`g_s = (1 - s) g_0 + s g_0(1 - a)` (`simulated_confounding.py:flipped_mechanism`, used at
`:1836-1848`). The flip is independent of `(W, A)`, so `g_s` is the perturbed law's mechanism
and the AdaptiveIPTW refit keeps `influence_curve`. Witness: the cell's refit at `s = 0.3`
equals a direct `AdaptiveIPTW` fit on the flipped data with `g_s` declared, to `1e-12`.

## 5. E-value

| request | change |
| --- | --- |
| `evalue(result)` on a binary-outcome ATE or OR fit | add `"adaptive_iptw"` to `sensitivity/_derived.py:DERIVED_METHODS`. The retarget path exists (`AdaptiveIPTW.retarget`); probe P4 shows the derived ratio equals a same-seed fit that requested `rr`, point and plug-in SE, in all four cells (known or estimated mechanism, cross-fitted or not) |
| its limit | the `derived_adaptive_iptw` feature routes the limit through `evalue_limit`; no row exists, so it prints descriptively (Part G B1 design) |
| an estimated-mechanism fit | the derived ratio inherits `estimated_mechanism_plugin`, so the no-interval refusal stays |

Witness: the same-seed equality of `test_evalue_part_g.py`, parametrized over the four cells.
Mutation control: a retarget that drops the known mechanism changes the status and fails.

## 6. Probes (main d3b76a06, scripts under `/tmp/claude-0/x82i/`)

| id | script | finding |
| --- | --- | --- |
| P1 | `probe.py`, `probe2.py` | with the refute gate removed: placebo, random common cause, subset, bootstrap stability, generated outcomes and plasmode run on direct and study-built fits. The negative control raises `MethodConfigurationError` on a cross-fitted fit (`q_bounds`). SE ratio and coverage print from the plug-in SE on an estimated-mechanism fit |
| P2 | `probe.py` | a known-mechanism fit gives a random-common-cause paired shift of exactly 0 |
| P3 | `probe6.py` | with the class gate patched, simulated confounding runs ATE, `ey1` and RR; a regime contrast meets the shipped regime refusal |
| P4 | `probe5.py` | the derived risk ratio equals the same-seed `rr` fit exactly in all four cells |

## 7. Tests

New file `tests/unit/test_adaptive_iptw_refute.py`:

| test | kind |
| --- | --- |
| placebo enumeration (2.1), both forms, with and without cross-fitting | exact witness |
| stale-row placebo mutation | mutation control |
| known-mechanism placebo refit keeps `influence_curve` | witness |
| random common cause: 0 on a known mechanism, nonzero on an estimated one (2.3) | witness pair |
| subset on a cross-fitted fit keeps each unit's fold label | witness (shipped generic check, on this estimator) |
| negative control and pre-treatment control on a cross-fitted fit equal a direct refit (3.3) | witness |
| generated outcome and plasmode: bias only on an estimated mechanism, three readings on a known one (3.4) | witness and mutation |
| empty registry: every AdaptiveIPTW test prints `passed=None` except the exact generated rows | registry check |
| fit configuration: learner and form (3.5) | witness and mutation |
| simulated confounding: zero cell, nonzero cell, the known-mechanism cell equals a direct fit with `g_s` (4) | witnesses |
| the `refute` and `simulated_confounding` capability rows read available on an AdaptiveIPTW fit and agree with the call | contract |

Edits: `test_adaptive_iptw_surface.py` and `test_adaptive_iptw_refusals.py` (the two lifted
refusals), `test_simulated_confounding.py` (the rule-order pin loses `adaptive_iptw`),
`test_evalue_part_g.py` (section 5), the capability sweep expectations, and any C-TMLE generated
test that reads SE ratio on an `oat` fit (3.4).

## 8. Docs

| page | change |
| --- | --- |
| `technical-reference/adaptive-iptw.md`, "Result surface" | `diagnostics.refute` and `sensitivity.simulated_confounding` rows: supported, with the readings of section 1 |
| `technical-reference/validation-methods.md` | the refute and stress-surface coverage lists add AdaptiveIPTW |
| `roadmap.md` X82 | part I row: shipped, with SI pending. The simulated-common-cause regimes stay under part F (g) |
| `technical-reference/hard-stop-review.md`, `scope-and-refusals.md` | any row that names the lifted refusals |

Prose ledger, `nox -s docs`, the fast suite, ruff and mypy before handoff.

Part F (F3) will replace the binary estimator class set in
`_refuse_binary_estimator` with a `simulated_confounding_replay` attribute. Part I adds
`AdaptiveIPTW` to the class set. The review asked to tell part F, and the PR body does.

## 9. Order and size

One PR. About 300 lines of source and tests, no study. SI follows as its own declaration.
