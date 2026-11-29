# X7 implementation review 2 (two-phase and case-control sampling)

**Verdict: fix then re-review.** 0 blockers, 1 major, 1 minor, 3 nits.

This is a narrow repeat review. It covers the remediation commits 41087cb, a89ec34 and e4c94f8
on `claude/project-thread-w0dhq8` (head e4c94f8), checked against review 1, its Remediation
table and plan rev 6.2. I worked in a worktree of e4c94f8 and confirmed that the worktree copy of
`cleverly` was the one imported. I ran targeted tests only. At head,
`tests/unit/test_two_phase.py` and `test_case_control.py` pass 153/153. For each mutation I
applied it in the worktree, ran those two files, and restored `src` with `git checkout`; the tree
was clean at the end. My scratch scripts and probes are in `/tmp/claude-0/x7impl2/scratch/` and
`/tmp/claude-0/x7impl2/probe/`.

## Review-1 findings: each fix checked

### Reviewer mutations, re-run

| mutation | review-1 finding | fails now |
| --- | --- | --- |
| `m_a0` (`a0` read without dividing by the weights) | T-B3 | `TestPrevalence::test_the_covariance_adds_the_prevalence_term` |
| `m_centre` (drop `+ values.mean()`) | minor 1 | `TestStratifiedVariance::test_a_nonzero_score_is_kept[0.3, -0.2]` |
| `m_full` (divide by the whole pass weight) | M3 | `TestExactLaw::test_the_curve_is_the_gateaux_derivative[weighted-ate, -ey1, -ey0]` |
| `m_mask` (`train = recorded`) | M2 | `TestDeletion::test_the_nuisance_predictions`, `TestFillInvariance::test_two_fills_agree[booster]`, `test_the_default_library` |
| `m_mask2` (`fit_mask=None` on the dose) | M2 | `test_the_dose_routes[*-density]`, `TestCurveIdentity::test_recovered_curve[shift_density-*]` |
| `m_retarget` (skip the augmentation in the retarget) | minors 2 and 9 | `TestRefits::test_truncation_curve_at_a_second_bound`, `test_truncation_curve_at_the_fit_bound`, `TestArms::test_evalue_of_the_ate_retargets_through_the_design` |
| `m_samp` (sampling model fitted on certain rows) | minor 3 | `TestCertainty::test_the_sampling_model_trains_on_the_rows_not_certain` |

Before the remediation, M2, M3, minor 1, minor 3 and the `evalue` half of minor 2 went undetected.
Every one of these mutations is now caught.

### Reverts of the remediation's own changes

| revert | finding | fails now |
| --- | --- | --- |
| `_clipped_fraction` reads all rows | M1 | `test_two_fills_agree[booster, glm]`, `test_the_default_library` |
| `group_clipping` reads all rows | M1 | `test_two_fills_agree[glm]`, `test_the_default_library` |
| positivity warning reads all rows (`tmle.py`) | M1 | `test_one_positivity_warning`, `test_two_fills_agree[glm]`, `test_the_default_library` |
| `_first_pass` passes on pass-1 positivity warnings | M1 | `test_one_positivity_warning` |
| `_treatment_fact` dose range over all rows | M1 | `test_the_dose_routes[*]` (4) |
| isolated-cluster doses over all rows | M1 | `test_the_dose_routes[*-classifier]` |
| `recorded_dose_rows` returns every row | M1 | 4 dose-route cells, 4 `test_recovered_curve[shift_*]` cells |
| `_group_score_load` keeps every row | M1 | **nothing** (minor 1) |
| `_capped_note` counts the cohort | M1 | **nothing** (minor 1) |
| `share_fact` dose mean over all rows (`_summary/_data.py`) | M1 | **nothing** (minor 1) |
| TARGETING check removed | M4 | REFUSALS, preview and case-control cells for `fold_targeting` and `target_weights` (8) |
| `target_weights` dropped from it | M4 | the 4 `target_weights` cells |
| SAMPLE_WEIGHT back to two-phase only | minor 5 | `test_case_control.py::TestRefusals::test_shared_with_two_phase[*-sample_weight]` |
| CERTAIN_PROBABILITY check removed | minor 6 | `test_refused_before_any_learner[certain_below_one]`, its preview cell |
| REGIME mapped back to OPTION | minor 7 | the 4 `regimes` cells (fit, preview, both case-control designs) |
| VECTOR mapped back to CLASSIFIER | minor 7 | the `vector_density` fit and preview cells |
| discrete classifier check removed | minor 8 | the `discrete_classifier` fit and preview cells |
| `to_frame` NaN removed | minor 11 | `TestReport::test_to_frame_writes_no_fill` |
| design line removed | minor 11 | `TestReport` design-line tests on both designs (4) |
| design-weights label removed | minor 11 | `TestReport::test_the_design_line_and_the_weights` |

### Other checks, no finding

- **Refusals.** TARGETING, REGIME and VECTOR are `IMPLEMENTATION_GAP` with the X7 roadmap anchor.
  CERTAIN_PROBABILITY and SAMPLE_WEIGHT are `INVALID_DECLARATION`. Each text describes the
  composition it refuses. `refuse_design` runs on the fit and the preview paths, and every new
  row has a fit cell and a preview-parity cell. The check order is sound: OPTION, then REGIME
  and TARGETING (both designs), then the two-phase route checks, then SAMPLE_WEIGHT (both
  designs). Under it, a regime beside a fold scheme gets the REGIME text, and the remediation
  agrees.
- **Ordinary fits.** The changes to `policy.py` are identities on an ordinary fit, because
  `recorded_dose_rows` returns all-True there. `_design_fact` returns `None`, the weights label
  and `_capped_note` take their old branch, and the positivity warning computes
  `float(units.mean())`, which is what `.fraction` returned when K > 0. The exception is
  `_group_score_load` (major 1).
- **`to_frame`.** No internal caller round-trips `CausalData.to_frame()`. I searched every
  `to_frame()` call under `src/`: the refute adapters use `with_phase_one_column`, and the study
  and assessment readers call `to_frame` on report objects. The dummy columns of an encoded
  phase-two-only covariate map back through `enc.generated`, so they are NaN off phase two as
  well. On `law.mixed_cohort(1200, 8)`, `A` and `W2` each carry 679 NaN, and `Y`, `W1`,
  `weights` and `C` carry none.
- **Summary design line.** On the same fit, the full summary prints "Design: two-phase; cohort
  1,200, phase two 521; sampling probability fitted" and "Weights: C / pi* (two-phase design);
  effective sample size 419". The capped note reads "50 of 521 rows". The case-control line
  prints the prevalence and its SE, and drops the SE when it is zero, that is, for a declared
  prevalence.
- **`_treatment_fact`.** The dose mean is still averaged over every row, but on a two-phase
  result `data.weights` is `C u / pi*`, which is zero off phase two, so the mean is correct.
- **`_first_pass`.** It keeps every pass-1 warning except `PositivityWarning`, which pass 2
  re-raises at `pi*`. The other warnings are re-raised through `warn_explicit`, so the caller's
  filters still apply.

## Majors

**M1. `_group_score_load` changes the support report and `validate()` of ordinary fits whose
score mask is smaller than n.** `positivity.py:1163` now passes `loads.shape[0]` as `n_total` on
every fit, not only on a two-phase one. On an ordinary fit the loads are the score-mask rows
(`absolute_score_weights` keeps `mask` rows only, `fluctuation/_score.py:117-120`). On a fit with
a missing outcome these are the observed rows. `validate_score_loads` documents `n_total` as "rows
in the fitted data", and before this change the caller passed `result.data.n`. The fit is not
byte-identical.

Probe: an ordinary binary TMLE, n = 800, with 30% of outcomes missing under `delta=` (script in
`/tmp/claude-0/x7impl2/probe/p4.py`). The `validate()` support row reads:

- at b83e1a9: "229.9/564 Kish-equivalent mask rows (40.8%; **28.7% all**; ...)"
- at e4c94f8: "229.9/564 Kish-equivalent mask rows (40.8%; **40.8% all**; ...)"

`PositivityReport.group_score_load[...]["n_total"]` and `total_ratio` move the same way, from 800
to 564. No test catches this. The positivity, overlap-summary, multi-arm, regime and
assessment-battery tests that read `group_score_load` all pass.

Fix: keep `result.data.n` on an ordinary fit, and use the phase-two count on a two-phase one:

```python
n_total = result.data.n if design is None else int(np.count_nonzero(design))
```

Then pass `n_total` to `score_load_row`. Add an ordinary missing-outcome cell that pins
`n_total == data.n`. The `test_post_fit_assessment_battery.py` group-load fixture is the natural
home.

## Minors

1. **Three of the remediated readers have no test that fails without them.** Their outputs do not
   depend on the fill, so T-A7's two-fill comparison cannot see them. Only the count or the mean
   is wrong. The Remediation table's "reverting positivity.py ... fails T-A7" is true of
   `_clipped_fraction` and `group_clipping`, but not of `_group_score_load`.
   - `_group_score_load` (`positivity.py:1158-1161`). Without the restriction, the two-phase
     `validate()` reads "190.8/**1200** ... (15.9% ...)" where the fix gives "190.8/521 ...
     (36.6% ...)".
   - `_capped_note` (`_point_summary.py:662`). Without the restriction it reads "50 of
     **1,200** rows".
   - `share_fact` (`_summary/_data.py:162`), the preview's dose fact. Without the restriction,
     the dose mean includes the fill (the lower median) on every C = 0 row.

   **Fix:** in `TestReport`, assert the phase-two denominator in the `validate()` support text,
   or in `support().group_score_load[...]["n_total"]`, and in the capped note. Also assert the
   preview summary's dose mean on a dose cohort against the phase-two weighted mean.

## Nits

1. `_clipped_fraction` (`positivity.py:1916-1919`) no longer goes through `Truncation.fraction`,
   so a mechanism with no arms gives 0.0, not `nan`. Its docstring still says "the share is
   `nan` there rather than a claim that the bound moved nothing". The `nan` case is not reachable
   today, because `truncation_curve` refuses a continuous or vector dose. Keep `.fraction` when
   `rows is None`, or keep the guard.
2. TARGETING_REFUSAL's `alternative` is the shared `_ALTERNATIVE`. That text lists the admitted
   options but does not say `targeting_scheme="pooled"` or `target_weights=False`, which are the
   remedy for this refusal. Add them to its alternative.
3. The summary now labels the weights "C / pi* (two-phase design)". Note [7] of the same summary
   still says "The estimate describes the population that the observation weights represent"
   (`_summary/vocabulary.py:617`). On a design fit, say "design weights", or name the cohort.

## Accepted, not reopened

- The implementer's choice of `evalue("ate") == evalue("rr")` for minor 2, in place of a direct
  `ratio("ey1","ey0")` retarget, is equivalent: the reported `rr` is that ratio, and
  `m_retarget` fails the test.
- `_mechanism_overlap` and `_composed_excluded` are left unrestricted. Both need missingness or an
  observation mechanism, and the designs refuse both.

## Remediation

Commits on `claude/project-thread-w0dhq8`, after e4c94f8: c7e8352 (source), 4361c87 (tests).
Each new test was run against the revert of its fix in a worktree, which has since been removed.

| finding | fix | commit | control |
| --- | --- | --- | --- |
| M1 | `n_total = result.data.n`, or the phase-two count on a two-phase fit, passed to `score_load_row`. New ordinary missing-outcome test in `test_post_fit_assessment_battery.py`: `n_total == data.n == 800`, `n_targeted == 564`, `total_ratio = effective / n`, and the `validate()` text "229.9/564 ... (40.8%; 28.7% all;". | c7e8352, 4361c87 | passing the loads' own row count fails it |
| minor 1 | `TestReport::test_the_group_load_and_the_capped_note_count_phase_two` pins `n_total`, `total_ratio` and the capped note to the phase-two count. `test_the_study_preview_reads_the_recorded_doses` pins the `CausalStudy` preview's dose fact to the phase-two mean and range, under the far fill. With the shipped fill a revert is invisible: the weights are zero off phase two and the lower median is inside the range. | 4361c87 | unrestricted loads, the cohort count in `_capped_note`, and the unrestricted `share_fact` each fail one of them |
| nit 1 | `_clipped_fraction` uses `Truncation.fraction`, so a mechanism with no arms gives nan, except on a two-phase fit with arms. No test: the nan path cannot be reached, because `truncation_curve` refuses a dose. | c7e8352 | n/a |
| nit 2 | TARGETING_REFUSAL's alternative names `targeting_scheme='pooled'` and `target_weights=False`. | c7e8352, 4361c87 | asserted |
| nit 3 | `vocabulary.WEIGHTED_POPULATION_DESIGN`: the two-phase note names the cohort and C / pi*, and the case-control note names the source population at the declared prevalence. Tested on both designs. | c7e8352, 4361c87 | the plain note fails the test |

Gates: 5011 passed on test_two_phase, test_case_control and the positivity, support and summary
test files; ruff format and check are clean over the tree; mypy is clean on positivity,
`_point_summary`, two_phase and vocabulary.

Not changed, and noted: the `CausalStudy` preview still prints "Design: one treatment decision"
and "Weights: weights" for a two-phase study. Review 1's minor 11 asked only about the result
summary.
