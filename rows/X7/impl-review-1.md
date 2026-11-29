# X7 implementation review 1 (two-phase and case-control sampling)

**Verdict: fix then re-review.** 0 blockers, 4 majors, 11 minors, 4 nits.

I reviewed `git diff origin/main...origin/claude/project-thread-w0dhq8` (commits 70b4918, 7b8426f,
96c3bf5, b83e1a9) against plan rev 6.1 and settled plan reviews 1 to 5. The plan's test list is
its Section 4, and the plots and sweep table is Section 6. I ran targeted tests only, in a
worktree. `tests/unit/test_two_phase.py` and `test_case_control.py` pass 105/105. The sweep, plot
matrix and sweep-coverage cells for the two kinds pass 60/60. I made every source mutation below
in the worktree, ran the named tests, and restored the file with `git checkout`; the tree was
clean at the end. Scratch scripts are in `/tmp/claude-0/x7impl1/scratch/`.

## Verified, no finding

1. **EIF and reported curve.** `augmented` (`two_phase.py:1330-1400`) reports
   `IC2_k - (C/pi* - 1) G_{n,k}` on every row, with `G_{n,k} = sum_j c_kj G_{n,j}`. The map `c_kj`
   comes from least squares on the pass-2 basis curves (review 2, minor 1), and a curve outside
   the span is refused at 1e-10 relative. `_full_data` divides by the normalised `pi` factor only,
   so `IC/s~ = (u/u_bar) D^F_w`, which is the chain rule of Section 2.1. The certain rows carry
   `C/pi* - 1 = 0`. T-A1 compares the curve with the Gateaux derivative of the enumerated observed
   law at n = 20,000 with oracle nuisances. The witness is real (|G_0| reaches 0.22 on C = 0 rows),
   and each of the three monkeypatched mutations fails it.
2. **Tilt.** The columns are `(1, G)/pi` on the rows that are not certain, selected by pivoted QR.
   The submodel is re-offset and re-divided at the current `pi` each step
   (`two_phase.py:1465-1479`). Every one of the J + 1 scores is checked, including the ones not
   selected. The constant direction gives `sum C/pi* = n`: T-A2 holds it to 1e-8, and the basis
   sums to 1e-9. The 0-step and 1-step mutations both fail T-A2.
3. **Basis and arms.** `_entries` adds both arms of every estimate that has `components`.
   `_mapped` rebuilds the arms with the same linear map and re-attaches them with
   `with_components`. The least-squares map is linear in its target, so the difference identity
   holds exactly. MOVER is kept. Leaving the arms out raises, as T-A13 requires.
4. **Variance rebuild.** `_rebuilt` calls `make_estimate` and carries `scale`, `log_psi`,
   `bounds`, `rule_widened`, `covariance_rule` and `inference`. It refuses an estimate with
   `policy`, `node`, `jackknife` or `switched` set. The band is rebuilt by the new
   `_with_simultaneous`, and T-A10's mutation fails it. `rr` equals `ratio("ey1","ey0")` to 1e-12.
5. **Case-control math.** The design I weights are `n q0/n1` and `n(1-q0)/n0`. The design II
   control weight is `(1-q(m))/(q(m) J_s)`, which I checked against Definition 1:
   `P(m|1) qbar(m) = (1-q0) P(m|0)`. The scale `s_y` reproduces `V-hat` exactly. T-B2 checks it at
   1e-12, and `test_in_sample` catches a source mutation that drops `sqrt((n-1)/n)`. The prevalence
   term follows the plan: `a0` comes off the uncentred curve, `u` is centred with unit ddof-1
   variance, and each estimate gains `sigma^2 a0^2`. A mutation that reads `a0` without dividing by
   the weights fails T-B3. Design II's variance equals the cluster fit at 1e-12.
6. **Retarget.** `retarget_design` retargets with `state.estimands`, recomputes the map, and
   filters by stem. Mutating it to skip the augmentation fails the two-phase truncation test. The
   case-control `truncation_curve` reproduces the fit's SE, and the "shipped retarget" control
   differs from it.
7. **Dispatch.** `_fit_single`, `_plan_single` and `_retarget_detailed` dispatch when
   `_design_pass` is false. `refuse_design` runs before and after `_preflight_fit_configuration`.
   I tested the method routes through `CausalStudy`:
   - CTMLE, DRTMLE and AdaptiveIPTW refuse with `ESTIMATOR_REFUSAL` (X7).
   - EP, ATMLE and IPSI refuse on their own estimand rules.
   - `cluster_variance="jackknife"` and `stratify_folds` are refused by existing rules.
8. **Persistence.** `serialize.dumps/loads` and `save/load` keep `two_phase`, `case_control` and
   `nuisance.design`. A refit after loading reproduces psi exactly, and `truncation_curve` runs.
9. **Refute adapters.** The placebo permutes among phase-2 rows (two-phase), within outcome strata
   (design I), or within sets (design II). The random common cause joins the record's `V`
   (`causal_data.py` `with_phase_one_column`). The subset draw takes cohort units, cases and
   controls at one rate, or whole sets. Generated-outcome, bootstrap and bound rows refuse with X7.
10. **Docstrings and docs map.** numpydoc's GL06/GL07/PR01/PR02/PR04 checks report nothing on the
    public objects of `two_phase.py`. `CaseControl` documents its fields under `Parameters` and has
    an example. The module joins the "point-treatment TMLE" area (`tests/docs_map.py:333`).

### The implementer's deviations

| # | deviation | judgement |
| --- | --- | --- |
| 1 | the tilt iterates past the `sigma/(sqrt n log n)` rule until the scores stop moving, at most 25 steps | Accept. The plan's rule is still the refusal test, and settling only tightens it. State the rule in the plan's step 3 and in S3's tolerance (nit 4). |
| 2 | `sigma` is std(C/pi_n) for the constant direction and the std of the pass-1 curve for each basis direction | Accept. Each is the natural scale of its score. |
| 3 | regimes, interventions and vector-treatment classifier routes refused under OPTION and CLASSIFIER | Accept refusing them. The texts are wrong for these cases (minor 7). |
| 4 | the fill is the lower median | Accept. It is a recorded value, so a treatment fill stays a declared arm. The T-A7 witness must not be chosen the same way (major 2). |
| 5 | the certainty column cannot be the outcome column | Accept. The error should say to copy the outcome (nit 2). |
| 6 | `plan_design` counts len(estimands) + 2 phase-one fits, an upper bound | Accept. Measured: three arms, basis rank 3 against 6 counted; two shifts, rank 2 against 4. |
| 7 | the weights plot refuses on both designs | Accept. It refuses on every point family in `EXPECTED`. Plan Section 6's row is wrong (nit 3). |
| 8 | new rule names `sampling_design` | Accept. |
| 9 | T-A4 compares against the ordinary weighted fit on the phase-2 rows | Accept as deletion equivalence. It cannot see a curve that is not weight times curve when the ordinary path shares the defect, so close that gap with the cheap enumerated checks (minor 10). |
| 10 | T-A7 on the default library runs in sample only | Accept, once the law carries a continuous phase-2 covariate (major 2). |

## Majors

**M1. Fill values reach the fit warnings, the truncation curve, the summary and the `validate()`
verdict.** In this test the fill is a phase-2-only continuous `W2`, set out of range; everything else is
unchanged. On `law.dose_cohort(1200, 4)` with a binary `A`, I swapped `_fill_value` for "max + 50".
The estimates, curves, bands, `positivity.truncated`, nuisance metrics, scores, influence and
plots stay identical, but these change:

- `fit_warnings` gains two `PositivityWarning`s, "56.7% of units have an estimated treatment
  probability outside the truncation bounds" (`tmle.py:6684`, which reads
  `nuisance.propensity.truncate(...).fraction` on all n rows). Each warning is emitted once per pass.
- `truncation_curve().to_frame()["truncated_fraction"]` moves by 0.567
  (`sensitivity/positivity.py:1910`, `_clipped_fraction`, on all rows).
- `summary()` gains "cleverly limited the estimated treatment probabilities ... for 680 of 1,200
  rows".
- `validate()` goes from "passed" to "needs attention". The support row reads the
  `group_score_load` `clipped_fraction` (`positivity.py:1123` `_group_score_load`, read at
  `assessment.py:4675`). It also states "197.3/1200 ... mask rows", which is a cohort count.

These rows are predictions at fill-valued covariates on rows the fit gives weight zero. The plan
(Section 3, "Readers of the filled rows") requires each such reader to be weight-aware or
restricted. **Fix:** restrict to the positive-weight rows on a two-phase fit in these readers:
`_warn_on_positivity`, `_clipped_fraction`, `_group_score_load` (fraction and denominator),
`_mechanism_overlap` and `_composed_excluded`. Warn from pass 2 only. Add `validate()`, the summary
text, `truncation_curve()` and every `PositivityReport` field to `_reports` in T-A7.

**M2. T-A7 and T-A7b cannot fail on the central rule that the learners see phase-2 rows only.**
I set `train = recorded` in `fit_nuisances` (`_nuisance.py:2593`), which hands g and Q every row
with zero weights. All 9 `TestFillInvariance` and `TestDeletion` tests pass. Two things blind the
tests:

- The law has one phase-2 covariate, `W2`, and it is binary.
- The second fill, `_fill_numbers` (`test_two_phase.py:447`), is the recorded maximum.

So no binning, scaling or split can see the fill. On the M1 frame (continuous `W2`, out-of-range
fill) with the booster, the same mutation moves the ATE: -0.04097 against -0.04056, and the SE
0.04940 against 0.04874. The unmutated code gives identical results. T-A7b compares only psi and
`support().n`, on unpenalised logistic learners that are invariant to zero-weight rows. The density
route was caught (the mutation of `fit_mask=phase_two` fails 2 of 8) only because its bins read
the continuous dose. **Fix:**

- Give the T-A7 law a continuous phase-2-only covariate. `law.dose_cohort` already has one.
- Use a second fill outside the recorded range, such as max + 10 × range, and for a treatment a
  recorded arm other than the median.
- Run the booster and default-library cells on that law.
- In T-A7b, compare pass 2's nuisance predictions (`nuisance.propensity.values` and the outcome
  predictions on phase-2 rows) with the phase-2-only fit, using learners that read every row (the
  booster).
- Name the `train = recorded` mutation as the control.

**M3. The user-weight composition (admitted, experimental) has an untested augmentation.** For
`G`, I replaced `_full_data` in `fit_two_phase` (`two_phase.py:1575-1577`) by a division by the
whole pass weight `C u/pi_n`. That regresses `D^F_w` instead of `(u/u_bar) D^F_w`, which breaks
the chain rule of Section 2.1. All 73 tests of `test_two_phase.py` pass. T-A4's `user_weights`
family checks only pass 2's `IC/w`, and T-A1 has no weights. **Fix:** add a T-A1 cell with a
phase-2 user weight `u(X)` on the enumerated law. `observed_functional` becomes the u-tilted
functional, normalised by `E u`. Compare the reported curve with its Gateaux derivative, with the
above mutation as the control.

**M4. `targeting_scheme="fold"` runs on a two-phase fit, unrefused and untested.** On
`law.cohort(2000, 5)` with `cross_fit=True`, `targeting_scheme="fold"` reports ATE 0.23405 (SE
0.03746) against 0.22701 pooled. The library documents this scheme's variance as "centred within
folds" (`tmle.py:1702`), and for `att` and `atc` it uses fold-specific arm shares (`tmle.py:7420`
ff.). So the reported curve is not shown to be the globally normalised weight times a curve at the
tilted law, which Section 1 requires. The admitted list covers the stacked CV-TMLE only, and no
T-A4 family runs the fold scheme. CLAUDE.md says an unsupported composition must refuse.
**Fix:**

- In `design_refusal` (`two_phase.py:962-976`), add `estimator.targeting_scheme != "pooled"` and
  `estimator.cross_fit` to the OPTION conditions.
- Add it to `REFUSALS`, which also gives preview parity.
- `target_weights=True` also runs unrefused with no T-A4 family. Either add it as a T-A4 family or
  refuse it the same way.

## Minors

1. **T-B2's score witness vanishes at the truth** (`test_case_control.py:110`). I deleted the
   `+ float(values.mean())` term in `case_control_estimates` (`two_phase.py:1850`). All 32
   case-control tests pass, because a targeted curve's mean is about 1e-15. **Fix:** apply
   `case_control_estimates` to a report whose curves have a nonzero mean (shift each curve by a
   constant, or fit at `max_iter=0`). Assert the score is kept and the variance is unchanged.
2. **The derived risk ratio of `evalue` is untested on both designs.** With the augmentation
   removed from `retarget_design`, `test_evalue_reads_the_augmented_ratio`
   (`test_two_phase.py:949`) and `test_the_evalue_reads_the_rebuilt_ratio`
   (`test_case_control.py:287`) still pass. Both call `evalue("rr")`, which reads the reported
   `rr`; only `evalue("ate")` retargets (`_derived.py:50`). The mutation moves
   `evalue("ate").limit` from 1.9783 to 1.9723. **Fix:** test `evalue("ate")` against
   `ratio("ey1","ey0")` of a full retarget at the fit's bound, as T-A13 states. Add a mutation that
   passes the caller's `estimands` in place of `state.estimands`.
3. **T-A8 does not check that the sampling model is the stated mixture.** I set `fit_mask=None` in
   `_fit_sampling` (`two_phase.py:1186`), which fits the model on the certain rows as well. The
   certainty, equation and fold tests pass. **Fix:** spy on the sampling learner's training rows
   and assert that they are the rows not certain. Or compare `state.initial` on controls with a
   logistic fit on the controls alone.
4. **T-B2's expectation identity is missing.** It should show, on the enumerable law, that
   E[stratified variance] equals the set-curve variance, with an i.i.d.-row mutation that fails
   the identity. T-B3's finite-difference check of `d/dpsi P0 D_q0 = -1` also leaves out the MTP
   mean family, which Section 2.2 admits. **Fix:** add both. The enumerated `curve` helper in
   `test_the_derivative_in_psi_is_minus_one` extends to a shift on a discrete dose.
5. **Case-control does not refuse a learner without `sample_weight`.** `design_refusal` checks it
   only for two-phase (`two_phase.py:984-986`). A `KNeighborsClassifier` outcome learner fits a
   case-control sample silently and unweighted, with no warning. When both nuisances ignore the
   design weights, the estimate converges to the case-control law's functional. That defeats "the
   weights are built from the design, so a user cannot get them wrong" (Section 1, Part B).
   **Fix:** apply `SAMPLE_WEIGHT_REFUSAL` to both designs, with wording that covers design
   weights, and add a test.
6. **A declared `pi` below 1 on a declared-certain row is overwritten to 1**
   (`two_phase.py:1568`). **Fix:** in `prepare_two_phase`, refuse `certain & (declared < 1)` as an
   inconsistent declaration.
7. **Some refusal texts do not describe the composition they refuse** (deviation 3).
   - Regimes and `interventions=` get the OPTION text about fold-normalised weights and
     projections (`two_phase.py:968`).
   - A vector treatment on the density route gets "This density-ratio route fits its classifier on
     every row" (`two_phase.py:978-979`).
   - A case-control fit with DRTMLE gets "The two-phase correction needs ...".

   **Fix:** give regimes and vector treatments their own `_gap` texts (for example, "No T-A4
   identity test covers ..."), and word ESTIMATOR_REFUSAL for both designs.
8. **The discrete-treatment `ratio="classifier"` refusal is untested.** This is the first row of
   Section 1's table. Neither `REFUSALS` nor T-A12 has it, so it has no fit test and no preview
   test. **Fix:** add a multi-valued discrete MTP with `ratio="classifier"` to `REFUSALS`.
9. **T-A11 is partial.** `test_refute_refits_go_through_the_design` (`test_two_phase.py:869`)
   asserts only that three rows come back. Three checks are missing:
   - each refit's curve is nonzero on C = 0 rows;
   - a fixed-weight refit control fails;
   - `truncation_curve` at a second bound equals a pass-2 refit at that bound with `G_n` and `pi*`
     held.

   **Fix:** add all three. A spy on `fit_two_phase` that counts calls per refute replicate covers
   the first.
10. **T-A4 cannot see a shared curve defect** (deviation 9). The ordinary weighted path is checked
    from first principles only for the binary estimands in sample (`test_weighted_estimand.py`).
    `att` and `atc` under weights are covered by that file, but not inside the two-phase engine,
    and nothing covers the declared target law. **Fix:** extend T-A1's enumerated Gateaux check to
    `att`, `atc` and `treatment_probabilities=` with `mechanism_law="target"`. The law module
    already has the oracles.
11. **The plan's Result items are missing.**
    - The summary prints no design line (Section 3, "Result").
    - The summary calls `C/pi*` "Weights: weights; effective sample size 798", as if they were user
      weights.
    - `CausalData.to_frame` (`causal_data.py:2318`) writes the fill values of the phase-2-only
      columns as recorded data on C = 0 rows.

    **Fix:** add the design line (cohort n, n2, certain count, sampling route). Write NaN in the
    `record.filled` columns off phase 2 in `to_frame`.

## Nits

1. `test_plotting_result_matrix.py:596-598`: `_DESIGN_EXPECTED` sits between the `#:` comment
   "The pinned outcome of each plot on each family" and `EXPECTED`, so the comment now documents
   the wrong object. Move `_DESIGN_EXPECTED` above the comment, with its own comment.
2. Deviation 5: the clash error names `certain` as an analysis column. For a case-cohort study,
   tell the user to copy the outcome into a separate 0/1 column and list it in `phase_one=`, as the
   tests do with `case`.
3. Deviation 7: correct plan Section 6's weights row to "refuses: weights() is longitudinal-only".
4. Deviation 1: state the "solved and settled" stopping rule in plan Section 2.1 step 3, and as the
   rule S3 compares against `txshift`'s `sigma/(sqrt n max(10, log n))`.

## Remediation

Commits on `claude/project-thread-w0dhq8`, after b83e1a9: 41087cb (readers of the fill), a89ec34
(refusals), e4c94f8 (tests). Each new check was run against its source mutation in a worktree;
the scratch mutation scripts are the reviewer's `m_*.py` plus the implementer's own.

| finding | fix | commit | control |
| --- | --- | --- | --- |
| M1 | Positivity warning from pass 2 only, over phase-two rows; `group_clipping`, `_group_score_load` (fraction and n), `_clipped_fraction` and the capped note read phase two. The stronger T-A7 also found the dose-support, isolated-cluster and summary dose-range readers; they read phase two now. `_mechanism_overlap` and `_composed_excluded` unchanged: they need missingness or an observation mechanism, which the designs refuse. T-A7 adds `validate()`, the full summary, `truncation_curve()`, every `PositivityReport` field and the warning texts. | 41087cb, e4c94f8 | reverting positivity.py, the tmle warning restriction, the pass-1 filter, or any dose reader fails T-A7 |
| M2 | `mixed_cohort` (continuous W2, binary A); fill `max + 10 x range` or the other recorded arm; glm, booster and default-library cells on it; T-A7b compares the booster's propensity and outcome predictions (tolerance 1e-6, measured 5e-9). | e4c94f8 | `train = recorded` fails T-A7 and T-A7b; `fit_mask=None` on the dose fails the dose cells |
| M3 | T-A1 cell with `u(W) = 1 + 0.4 W1 + 2 W2` on phase two; `observed_functional(weighted=True)` tilts and normalises by `E u`. | e4c94f8 | reviewer's `m_full.py` fails all three weighted cells; a monkeypatched copy is in the suite (0.19 and 0.20 off phase) |
| M4 | `TARGETING_REFUSAL` (X7) for `targeting_scheme != "pooled"` or `target_weights`, both designs, fit and preview. | a89ec34, e4c94f8 | removing the check fails the REFUSALS, preview and case-control cells |
| minor 1 | Shifted-curve witness: score kept at the shift, variance unchanged. | e4c94f8 | `m_centre.py` fails it |
| minor 2 | `evalue("ate")` equals `evalue("rr")` (the reported rr, which is `ratio("ey1","ey0")`) on both designs. | e4c94f8 | `m_retarget.py`, the caller-estimands mutation and a skipped case-control rebuild each fail it |
| minor 3 | Spy: the sampling learner trains on the free rows, with their C share. | e4c94f8 | `m_samp.py` fails it |
| minor 4 | `E[V-hat]` equals the enumerated stratified variance over 4000 draws (ey1, ey0); the i.i.d.-row variance misses by more than 20 MC SE. T-B3 derivative and root for a shift on a three-level dose. The ATE was not used for the identity: its between-stratum term is 1e-3 of the within one. | e4c94f8 | the i.i.d. variance in the test; the unweighted share in the T-B3 test |
| minor 5 | `SAMPLE_WEIGHT_REFUSAL` on both designs, reworded. | a89ec34, e4c94f8 | restricting it to two-phase fails the KNN case-control cells |
| minor 6 | `CERTAIN_PROBABILITY_REFUSAL` (invalid declaration) in `prepare_two_phase`. | a89ec34, e4c94f8 | removing it fails the fit and preview cells |
| minor 7 | `REGIME_REFUSAL`, `VECTOR_REFUSAL`; `ESTIMATOR_REFUSAL` worded for both designs; case-control DRTMLE tested. | a89ec34, e4c94f8 | mapping regimes back to OPTION, or the density route back to CLASSIFIER, fails |
| minor 8 | Discrete three-level MTP with `ratio="classifier"` in REFUSALS and preview. It needs `treatment_kind="discrete"`: without it the 0/1/2 column is a dose and fails the atom check, so the scratch `e_disc.py` never reached the refusal. | e4c94f8 | removing the discrete classifier check fails it |
| minor 9 | Spy on `fit_two_phase` in the refute test (at least 2 refits per test, each nonzero off phase two), the fixed-weight control, and truncation at bound 0.3 against a pass-2 refit augmented with G and pi* held. | e4c94f8 | `m_retarget.py` fails the second-bound test; the control shows a zero curve off phase two |
| minor 10 | T-A1 for att and atc (own cell) and the declared target law (ate, ey0). | e4c94f8 | the existing augmentation mutations |
| minor 11 | Design line for two-phase, case-control and matched; weights labelled as design weights; `to_frame` writes NaN off phase two in `filled` columns. | 41087cb, e4c94f8 | removing the design line or the NaN fails `TestReport` |
| nit 1 | `_DESIGN_EXPECTED` has its own comment, and the `#:` comment sits above `EXPECTED`. | e4c94f8 | n/a |
| nit 2 | The clash error names the case-cohort remedy when `certain` is in the clash. | a89ec34 | n/a |
| nit 3 | Plan rev 6.2 Section 6 weights row: refuses on both designs. | plans | n/a |
| nit 4 | Plan rev 6.2 Section 2.1 step 3 and S3 state the "solved and settled" rule. | plans | n/a |

Gates: 4741 passed on test_two_phase, test_case_control and the files of the touched modules
(positivity, summary, policy/MTP, truncation, ratio route, causal data, capability predicates);
60 passed on the design cells of the plot matrix, sweep and sweep coverage; ruff format and check
clean over the tree; mypy clean on the seven touched source modules.
