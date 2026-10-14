# X31 study design review: `vector-mtp` (pre-queue, Opus high)

Reviewed: cleverly-tmle `claude/project-thread-11hqi6` at `d62c0181` (scaffold `1c4d3128`, merged
with the `x31-remed` remediation). Read-only; nothing in either repo was edited or committed.
Files read: `tests/studies/canonical_vector_mtp.py`, `vector_mtp_common.py`,
`vector_mtp_properties.py`, `tests/unit/test_vector_mtp_design.py`,
`tests/canonical/lmtp_vector_adapter.R`, `vector_mtp_runner.R`, `vector_mtp_parity.{R,py}`,
`tests/canonical/vector_mtp/regenerate.py`, the shared `lmtp_crossfit_adapter.R` and
`lmtp_policy_adapter.R`, the verdict code (`tests/studies/evidence/property_verdicts.py`,
`performance.py`, `inference.py`, `registry.py:Margins`, `tests/canonical/regenerate.py:1295-1325`),
the siblings' property modules, the plan (sections 6, 10.4, 10.7, 11.6, 12), the rev 3 review
(H6, M4, M5), `X31-progress.md` "Study scaffold", and AGENT-BRIEF.

**lmtp 1.5.4 source.** The pinned sources are not in this container, but
`raw.githubusercontent.com` serves the pinned commit `f04a2b47f46debc515ce4ae778e05ebfde922c44`
(its `DESCRIPTION` reads `Version: 1.5.4`). I read `R/density_ratios.R`, `R/tmle.R`,
`R/theta.R`, `R/utils.R`, `R/Task.R`, `R/Vars.R`, `R/sl.R`, `R/checks.R` and `R/estimators.R`
from it (copies under the scratchpad `x31design/lmtp_src/`). The local thread must still confirm
that the image holds the same bytes (list at the end).

**Probes run for this review** (scratchpad `x31design/`, fresh streams
`stream_seed(STUDY, "design_review_probe…", …)`, none of the declared streams):

| probe | what | result |
| --- | --- | --- |
| `mutations.py` | exact-law (2M-draw) limit of the outcome-wrong positives under each ratio mutation, through the Hajek reduction (below) | table in M2 |
| `ordered_ratio_check.py` | the one-fold outcome-wrong `LTMLE` estimate against `sum(r Y) / sum(r)` with the package's own node ratio, 3 draws | equal to every printed digit (0.04121 / 0.04121, 0.03094 / 0.03094, 0.03904 / 0.03904); package ratio against closed form: correlation 0.998, Hajek gap at most 3.7e-4 (0.03 SD) |
| `hajek_sim.py` | the outcome-wrong `LTMLE` positives by that exact reduction with the closed-form ratio, 20,000 replications at n = 2,000 | `longitudinal_vector_density` (= `declared_preimage`): standardized bias −0.013 (MC SE 0.007), kurtosis 3.06. ordered (8,000 replications): −0.008 (MC SE 0.011), kurtosis 3.01 |
| `dr_probe*.py` | package fits of `point_vector_ordered_density__outcome_wrong`, 400 draws (and about 50 of each `LTMLE` positive, superseded by the Hajek reduction) | bias −0.023 (MC SE 0.050); see M1 |
| `calib_probe.py` | package fits of the three classifier calibration positives, 2,400 draws each at n = 2,000 | SE ratios 1.006, 0.991, 0.990; see H3 |
| `designs.py` | which design columns each `SquaredLogistic` squares | the dose columns in every scenario (D; D2; D1 and D2): correct |

## Verdict

The laws, truths, bounds, oracles and most sizes are sound, and the H6 cells exist. The study
must not be queued yet. One comparator defect would waste the whole declared run (B1). The
`gated` policy contradicts the declared red-cell routes (H2). The thread's decision (1) is right
on the merits but is not implementable as worded (H1). Decision (2) is right, needs one more
cell, and is met at the declared R by this review's probes (M1). The open sizing risk is the
three density calibration positives, which are probed only at 150 draws (H3).

## BLOCKER

### B1. The unsupplied classifier pair runs `lmtp` with `mtp = FALSE`, so `lmtp`'s ratio is zero wherever a component moved

**Evidence.**
- `lmtp_vector_classifier_tmle` (`lmtp_vector_adapter.R:134-162`) calls the shared
  `lmtp_tmle_with_folds`, which calls `cf_density_ratios(task, learners_trt, FALSE, control,
  progress)` (`lmtp_crossfit_adapter.R:177-178`). The third argument is `mtp`. The parity script
  passes `FALSE` too (`vector_mtp_parity.R:33-37`).
- lmtp 1.5.4 `R/density_ratios.R:58-61`:
  `followed <- followed_rule(natural$valid, shifted$valid, A_t, mtp)`;
  `pred <- ifelse(followed & !mtp, pmax(pred, 0.5), pred)`;
  `density_ratios[, time] <- (pred * obs * at_risk * followed) / (1 - pmin(pred, 0.999))`.
  `R/utils.R:24-39`: with `mtp = FALSE`, `followed` is the product over the node's components of
  `isTRUE(all.equal(natural, shifted))`.
- So under `ordered` (every `D1` scaled unless it exceeds 4.4) and `full`, `lmtp`'s ratio is 0
  on every row whose components moved, and `max(pred, 0.5) / (1 - pred)` on the rest. That is the
  static-regime "followed the rule" weight, not an MTP ratio. `lmtp_tmle` itself defaults to
  `mtp = TRUE` and documents "If your intervention ... adds, subtracts, or multiplies the observed
  treatment values ... use `mtp = TRUE`" (`R/estimators.R:69-75, 95`). Its `check_trt_type`
  warning for decimal `trt` with `mtp = FALSE` (`R/checks.R:150-160`) is bypassed because the
  adapter calls the internal function.
- Every other caller of `cf_density_ratios` in `tests/canonical/` passes `FALSE` for static or
  dynamic regimes, which is correct there. `vector-mtp` is the first MTP routed through it.

**Consequence.** The parity check fails by order one. The declared fallback (H4)
then demotes the scenario to margin-read. The `lmtp` truth rows of
`longitudinal_vector_ordered_classifier` are red (its estimate is a followed-rows estimator).
Under `gated`, `regenerate` raises after the full run (`tests/canonical/regenerate.py:1309`), so
the run is lost.

**Remediation.**
1. In `lmtp_vector_adapter.R` (new bytes; the shared adapter stays byte-identical), define the
   vector classifier pair on `vector_task`: `cf_density_ratios(task, learners_trt, TRUE,
   control, progress)`, then `cf_tmle`, the unfluctuated plug-in, and `theta_dr` with
   `fits_r = density$fits`. Keep the `1e-5` prediction screen of `lmtp_vector_tmle`.
2. Pass `TRUE` in `vector_mtp_parity.R`.
3. Add a nonzero witness to the parity check: on the `ordered` and `full` plans, the fraction of
   rows with a positive `lmtp` ratio must equal the package's (every row with a positive true
   ratio). With `mtp = FALSE` that fraction is the share of unmoved rows, so the check fails.
4. A design test that reads both R files and asserts the `mtp` argument of every vector-path
   `cf_density_ratios` call is `TRUE`.

## HIGH

### H1. Decision (1) is right on the merits, but "basis terms supplied as columns" cannot work as worded

A correctly specified stacked classifier on both sides is the right fix. The main-terms GLM's
known misspecification (60 draws: SE ratios 0.68 and 0.74, coverage 0.85 and 0.87) would
otherwise publish a known-invalid interval or force a carve-out. The scenario still tests what M5
asked for: `lmtp`'s `stack_data`, the id-grouped Super Learner, the prediction bound and the
`pred / (1 - pmin(pred, 0.999))` ratio against the package's stack. These points must be in the
amendment:

1. **The feature must be computed from the stacked design, inside the learner.**
   `lmtp`'s `stack_data` (`R/density_ratios.R:69-83`) replaces only the node's `trt` columns
   in the shifted half and copies every other column from the natural rows. A data column
   holding `log r` at the natural value would carry the natural row's feature into the label-1
   copy. Then both copies of a unit share the feature, and the model is misspecified again. Write
   an R Super Learner wrapper, for example `SL.logratio.<plan>`, that computes `log r(a, h)` from
   the named columns `F, D1, D2, W1, W2` of `X` and `newX`. Python already does this in
   `OracleLogOdds._feature`. Use the same clip, `1e-13`.
2. **One plan per fit.** `LTMLE` takes one `treatment_learner` for every regimen, and
   `OracleLogOdds` takes one plan label. The primary fit holds `natural`, `ordered` and `full`.
   Fit `(natural, ordered)` and `(natural, full)` separately on both sides, each with its own
   one-feature learner. `lmtp` already fits each plan separately. The `natural` fit is exact
   either way: identical copies give `u = 1/2`. A single learner with both plans' features is
   also correctly specified, but the other plan's `log(1e-13)` rows add a high-leverage nuisance
   column. That column makes the 1e-6 parity harder to reach.
3. **A pinned R transcription of `ordered_ratio`.** Add a container-side check that evaluates the
   R feature on a fixed grid (both plans, all four branches of the `full` map, the cap and knee
   edges) and compares it with Python at `rtol = 1e-12`. The local thread runs it with the parity
   check.
4. **Screens.** Fail the replicate if any fitted `u` reaches `0.999`, because `lmtp` clips the
   denominator there (`density_ratios.R:61`) and the package clips at `1 - 1e-12`
   (`density_ratio.py:46`). The closed-form ratio's maximum is 23.2 on 2M draws (`u = 0.959`), so
   the screen must never bind.
5. **Withdraw the declared exception** (`canonical_vector_mtp.py:101-108`) and the evidence row's
   "Blind spot" sentence (`X31-progress.md`, drafted row). Update `REFERENCE_METADATA`,
   `CONFIGURATION["treatment_learner"]` and the module docstring.
6. **Probe the redesigned pair** on at least 400 fresh draws (classifier fits cost about 0.1 to
   1 s), and record bias, SE ratio and coverage in the design test before declaration.

### H2. `gated` contradicts every declared "goes to `reporting` with an owner" route

**Evidence.** Under `gated`, `regenerate` raises when any gate is red unless `--allow-failures`
is passed (`tests/canonical/regenerate.py:1309-1315`). The fast tier also asserts that every
performance, equivalence and property row passed (`tests/unit/test_method_evidence.py:462, 516,
558`). The module declares in-run routes that `gated` cannot take
(`canonical_vector_mtp.py:89-113`): a finite-sample calibration red "moves to `reporting` with the
owner row `vector-mtp-calibration`", and a margin-read paired red "goes to the owner row
`vector-mtp-pairing` under `reporting`". `method-benchmarking.md` "Red cells" and
`longitudinal-mtp`'s history (re-registration, then a full repeat to flip the policy) show what
happens instead: one red cell with no defect costs a re-registration and a second full run.

**Remediation.** Decide before queueing and write the decision into the module.
- **Option A (recommended).** Declare `publication_policy="reporting"` now. Keep the declared
  reading as the merge gate: a defect suspect blocks the merge, and a finite-sample red that
  meets the three conditions takes its owner row. The fast tier then gates artifact integrity, and
  the PR review gates the reading.
- **Option B.** Keep `gated`, and state that any red cell means a re-registered full repeat.
  Also record the probability that every cell passes. That probability is the product over about
  14 independently sized positives and controls (H3, M1).

### H3. Calibration pass probability holds only at a ratio of exactly one, and the density positives are unprobed at the resolution the band needs

**Evidence.** `test_the_calibration_positives_pass_with_high_probability` evaluates the rule at
`se_ratio = 1` only. It also checks that each probe ratio's 99% interval holds 1, which a 150-draw
probe cannot fail (its interval half-width is 0.15). The SE-ratio leg is steep in the true ratio.
At R = 2,400 the pass probability is 0.977 at 1.000, 0.93 at 1.011, 0.83 at 1.018, 0.73 at 1.023,
0.55 at 1.030, 0.78 at 0.977 and 0.22 at 1.043. At the scaffold's probe estimates the six
positives pass together with probability about 0.08.

My fresh-stream package probes (2,400 draws each at n = 2,000):

| positive | scaffold probe | this probe: SE ratio [99% boot] | coverage | efficiency emp. / rep. | kurtosis |
| --- | --- | --- | --- | --- | --- |
| `point_vector_classifier` | 1.043 (1,000) | 1.006 [0.971, 1.048] | 0.952 | 0.994 / 1.000 | 3.08 |
| `longitudinal_vector_classifier` | 0.977 (1,000) | 0.991 [0.957, 1.030] | 0.943 | 0.996 / 0.988 | 2.96 |
| `longitudinal_vector_ordered_classifier` | 1.011 (1,000) | 0.990 [0.956, 1.026] | 0.948 | 1.003 / 0.993 | 2.92 |

So the 1.043 reading was chance, and the classifier cells look calibrated. Their pass
probabilities at these estimates are about 0.97 at R = 2,400. The three density
positives remain at 150 draws each (their ratio is known only to ±0.15).

**Remediation.**
1. The classifier positives cost 0.09 s (point) to 0.16 s (longitudinal) per fit under load.
   A 2,400-draw probe still cannot resolve a ratio to the 0.03 the band needs (99% half-width
   about 0.04). Raise their R to 10,000: the pass probability is then at least 0.998 for any
   ratio within 0.03 of 1, at under 0.5 CPU-hour a cell. This is sizing before declaration, not
   buying a pass. The cells already pass with probability about 0.97 at R = 2,400 if these
   estimates hold, so this item is cheap insurance, not a correction.
2. Probe each density positive on at least 1,000 fresh draws, about 2 to 3 CPU-hours a cell.
   Size its R from the probe: 2,400 if the ratio is within 0.01 of 1, 4,800 if within 0.03
   (pass probability 0.89 at 1.03). Report the pass probability at the probe estimate beside the
   value at 1.
3. Add the probe-estimate pass probability to the design test, beside the ratio-one value.

### H4. The parity fallback turns any failure, a comparator defect included, into a margin-read pair

**Evidence.** "If every ratio agrees below `1e-6` the scenario becomes an exactness witness ...
and otherwise it stays margin-read" (`canonical_vector_mtp.py:65-72`, `vector_mtp_parity.py`).
B1 is exactly a failure this rule would silently absorb.

**Remediation.** Give the fallback three outcomes:
- every gap below `SMOKE_GATE`: exact;
- a gap explained by a diagnosed, named numerical cause (for example the IRLS stopping rule)
  and below a declared relative tolerance (for example `1e-4` of the ratio): margin-read;
- anything else: the declaration is blocked until the cause is found.

## MEDIUM

### M1. Decision (2) is right; it must include the preimage positive, and the LTMLE positives need no 400-fit probe

- `preimage_necessity/flag_scaled__declared_preimage` is the same fit as
  `double_robustness/longitudinal_vector_density__outcome_wrong` (`preimage_fit(cut=False)` equals
  `robustness_fit(..., "outcome_wrong")`) on its own stream. Its 80-draw probe reads 0.071 SD, and
  it answers to the same bias rule at R = 1,000. Size it with the DR positives.
- **The two LTMLE positives reduce exactly to a Hajek estimator.** With a constant initial
  outcome regression and one fold, each node's intercept fluctuation solves
  `sum(R (Y - Q*)) = 0`, so the estimate is `sum(R Y) / sum(R)` with `R` the cumulative ratio.
  `ordered_ratio_check.py` confirms equality to every printed digit on three draws. The binned
  ratio moves the Hajek value by at most 0.03 SD. So a closed-form simulation sizes these cells
  far more precisely than 400 package fits do. Over 20,000 replications,
  `longitudinal_vector_density__outcome_wrong` reads a standardized bias of −0.013 ± 0.007, and
  `longitudinal_vector_ordered_density__outcome_wrong` reads −0.008 ± 0.011 over 8,000
  replications (kurtosis 3.01). Both pass the rule at
  R = 1,000 with probability above 0.99, with any margin.
- The point-`TMLE` positive does not reduce this way. On one draw the fit gave 0.4315, against
  Hajek 0.4333 and IPW 0.4162. It needs package fits. My 400-draw fresh-stream probe reads a standardized bias of −0.023
  (MC SE 0.050), SE ratio 1.047, coverage 0.973 and kurtosis 2.91, with no failed fit. So
  `|bias| + 1 SE = 0.073`, below the 0.128 that pass probability 0.90 needs at R = 1,000.
  The pass probability at 0.073 is 0.999. This completes decision (2) for that cell.
- With these numbers, R = 1,000 stays for the DR family. Record the simulation in the design test
  in place of the 80-draw probe.

### M2. The double-robustness positives see the new terms only weakly; the evidence row over-claims

Exact-law limit of the outcome-wrong positive under each deliberate defect (Hajek reduction, 2M
draws, in the contrast's SD at n = 2,000). The `cut` row on the two-node law reproduces the
scaffold's measured displacement (3.60 here, 3.55 measured), which validates the reduction.

| defect | `full`, ordered law | `flag scaled`, two-node law |
| --- | --- | --- |
| preimage sum cut to `c = c'` (M11) | −1.06 SD | +3.60 SD |
| Jacobian dropped (M10) | +0.50 SD | +0.31 SD |
| `D2` density conditioned on the shifted `D1` (M12) | +0.42 SD | n/a |
| `D2` map reads the shifted `D1` (M13) | −0.19 SD | n/a |
| flag map reads the shifted `D1` | 0.00 SD (structurally null: `D1` moves only where the natural flag is 1, which maps to 1 anyway) | n/a |

The Hajek normalization absorbs most of a ratio error that rescales the weights, so a dropped
Jacobian moves the estimate by 0.3 to 0.5 SD, not the 4.7 SD the unnormalized weight would. The
bias rule (margin 0.25, Student half-width 0.082) fails a positive with probability near 1 at
0.42 and above, about 0.76 at 0.19, and near 0 for the flag read. The drafted evidence row says
the DR cells cover plans that "carry a non-unit Jacobian and read an earlier dose". The study
detects the dose-read only weakly and the flag read not at all. The fast tier (M10 to M13) is the
witness for those terms.

**Remediation.** Either (a) add a `jacobian_necessity` pair on the ordered law (`LTMLE`, outcome
wrong, Jacobian dropped in `joint_density`, same pattern as `preimage_cut`). Its exact-law
displacement is 0.50 SD, so the control passes `bias_discriminated` with probability near 1 at
R = 1,000, and the displacement clears 0.10. Or (b) restate the evidence row to claim only what
`preimage_necessity` and the DR cells measure, and name the fast-tier witnesses for the
Jacobian and the ordered read. Record the table above in the design test in either case.
Recommendation: (a), because the Jacobian is the term the density route adds.

### M3. The double-robustness family publishes one leg

The siblings publish `both_correct`, `outcome_correct`, `mechanism_correct` and `both_wrong`
(`longitudinal_mtp_properties.py:477`, `policy_point_mtp_properties.py:267`). `vector-mtp` has
only the ratio-carried leg and the control. The calibration cells already put the outcome
regression's evaluation at the vector policy value on the estimate: with a correct ratio, an
error in that evaluation is not corrected. So no defect class is unwitnessed. But the family name
claims a union model. Add `outcome_correct` (correct outcome, the `marginal` oracle) for at least
the two `LTMLE` cells, or state on the page that the family shows the ratio-carried leg only.

### M4. The comparator phase is unbudgeted

"`lmtp` reference: not measured". About 12,000 `lmtp` fits, each with a two-fold Super Learner.
Measure them in the R smoke and record the wall time and `--reference-jobs` before declaration.

## LOW

- **L1.** `preimage_cut` patches `joint_density._enumerate` module-wide. It is safe only
  because `map_parallel` uses process workers (loky). A thread backend, or `n_jobs > 1` inside a
  fit, would leak the cut into concurrent fits. Assert in `preimage_fit` that the patch is the
  only one active, or document the process assumption.
- **L2.** The SE-ratio sizing assumes normal estimates (`ratio / sqrt(2R)`). The measured
  kurtosis is 3.06 to 3.13 on the cells probed here, so the assumption holds there. Record the
  kurtosis of each probed positive.
- **L3.** The docstring's "every term of the induced density at once" for `full` should say that
  the flag map's read of `D1` cannot be observed under this plan (M2 table).
- **L4.** Once `longitudinal_vector_ordered_classifier` becomes exact (H1, H4), its R function
  needs the same `1e-5` prediction screen as `lmtp_vector_tmle`. Without that screen the exact
  claim is unguarded.
- **L5.** No size ladder. Acceptable for this row: the oracle bins grow as `n^(2/3)`, and the
  `longitudinal-mtp` ladder already carries the binned-ratio rate. State it as a page limit.

## Checked and sound (no action)

| item | finding |
| --- | --- |
| laws | flag probabilities 0.29 to 0.67 (point, ordered), 0.48 to 0.57 and 0.25 to 0.67 (two-node); doses truncated to [0, 6] with every map capped at 5.5; categorical joint cells at least about 0.1. Every ratio is bounded: max 23.2 (`full`), 12.4 (point `flag scaled`), 79 cumulative (two-node), with `E[R^2]` 2.0, 2.6 and 5.0 |
| truths | quadrature self-checks at twice the order; simulation check within 4 SE; every contrast above 0.01; no near-zero truth |
| controls | `both_wrong` controls read 2.1 to 3.3 SD (confounders, not instruments, are what the marginal oracle drops: `W` enters both `Y` and every treatment factor); preimage cut 2.45 SD in its own SD; shrunken and noise controls leave their bands by more than 0.1 |
| outcome designs | the squared columns are the doses in every scenario (spy probe); the first-node `RichPseudo` RMSE is below 0.002 |
| per-fit sizes | about 500 to 1,400 rows per flag cell at n = 2,000; classifier: 2 parameters on 4,000 stacked rows; oracle bins need no rows per bin; no censoring, so every row is at risk at each node |
| exactness pair `longitudinal_vector_mixed` | designs match column for column (node 2: `W, L2, F1, D1, F2, D2` + `D2^2`; node 1: Gaussian GLM on `W, F1, D1`, which is `lmtp`'s `continuous` type at `t < tau`, `R/tmle.R:46`); ratios and shifts supplied; intercept fluctuation weighted by the cumulative ratio (`R/tmle.R:79,104-106`); `1e-5` screen present; `g_bounds` cannot bind (smallest cumulative flag probability 0.0625) |
| margin-read point pairs | paired-difference margin 0.15 SD against a construction difference of second order; `lmtp`'s `initial` plug-in moves by more than `1e-3` (the `test_method_evidence.py:1683` check) |
| near-zero comparisons | `SMOKE_GATE = 1e-6` named; the preimage check uses a named `1e-3` median gap; contrasts above 0.01 |
| seeds, streams | new seeds; families do not share streams |
| memory | 0.27 GiB peak per worker, `fit_bytes` 0.5 GiB, 12 workers on 16 GiB |
| lmtp vector `trt` | `LmtpVars` accepts a list `A` (`R/checks.R:21-57`); `current_trt` returns the whole component vector (`R/utils.R:101-106`); `cf_tmle` replaces every component at prediction (`R/tmle.R:67,73`); `stack_data` replaces every component of the node in the shifted half (`R/density_ratios.R:69-83`); the history at node 2 holds both components of node 1 (`R/Vars.R`, `parents_L`) |

## What must change before the study is queued

1. **B1.** Add the vector classifier R function with `mtp = TRUE`; pass `TRUE` in the parity
   script; add the nonzero-ratio witness and the static `mtp` test.
2. **H1.** Implement decision (1) as stacked-design features inside a learner on both sides,
   one plan per fit, with a pinned R transcription checked against Python on a grid and the
   `u < 0.999` screen. Withdraw the declared exception and the blind-spot text. Probe the pair on
   at least 400 draws.
3. **H4.** Replace the parity fallback with the three-outcome rule.
4. **H2.** Choose `reporting` now (recommended) or record that `gated` means a full repeat on
   any red, and write the choice into the module.
5. **H3.** Probe each density calibration positive on at least 1,000 draws and size its R from
   the probe. The classifier positives are probed here (2,400 draws each, ratios 0.990 to 1.006).
   Raise their R to 10,000, which is cheap. Report both pass probabilities in the design test.
6. **M1.** Size `declared_preimage` with the DR positives. Copy this review's numbers into the
   design test: the Hajek simulation for the `LTMLE` positives (−0.013 and −0.008) and the
   400-draw package probe for the point positive (−0.023 ± 0.050). With these numbers decision (2)
   is met at the declared R = 1,000, and no resize is needed.
7. **M2.** Add `jacobian_necessity` on the ordered law (recommended), or narrow the evidence-row
   claim. Record the sensitivity table.
8. **M3, M4.** Add or explain the missing DR leg. Measure the `lmtp` phase in the R smoke.

**Local-thread verifications in the container** (cannot run here):
- The image's `lmtp` sources equal commit `f04a2b47` for the files read above: `density_ratios.R`,
  `utils.R`, `tmle.R`, `theta.R`, `Task.R`, `Vars.R`, `sl.R`.
- With one learner, `run_ensemble`'s `method.NNLS` gives weight 1. The custom `SL.*` wrappers are
  found through `env = environment(SuperLearner::SuperLearner)` (`R/sl.R:14-19`), as
  `policy_point_mtp_runner.R`'s wrappers already are.
- `make_folds(V = 1)` inside `LmtpTask` succeeds before `task$folds` is replaced (precedent:
  `longitudinal-mtp`'s one-fold pairs).
- The parity check, after B1 and H1, at `SMOKE_GATE`, and the R grid check of the log-ratio
  feature.
- The R smoke of `longitudinal_vector_mixed` at `SMOKE_GATE` (unchanged plan).
