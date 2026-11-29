# X11 (n2) registration re-review: learned-rule-ovb-limits

Reviewer: fresh narrow re-reviewer. Worktree `/home/user/cleverly-tmle-n2s`, branch
`claude/x11-n2-study`, head `ddbfc3299`, previous reviewed head `d7482738a`. Scope: the one
commit `ddbfc3299`, checked against the findings and remediation table of
`registration-review-n2.md`. The worktree was not touched. Mutations and probes ran on an
archived copy of `ddbfc3299` in the session scratchpad (`r2/`, `mut.sh`, `probe.py`,
`probe2.py`), with bytecode writing off after one stale-`.pyc` incident, which I caught and redid.

## What I ran

- On the copy of HEAD, unmodified:
  - `test_learned_rule_ovb_limits_registry.py`, `test_check_summaries.py` and `test_sensitivity_limit_coverage_registry.py`: 244 passed.
  - The same files plus `test_learned_rule_bound_limits.py`, `test_omitted_variable_part_g.py`, `test_omitted_variable_repeats.py`, `test_sensitivity_summaries.py` and `test_optimal_rule_sensitivity.py`: 536 passed.
  - `test_refutation_gate.py`, `test_refuter_calibration_point_registry.py`, `test_marginal_bound_limit_registry.py`, `test_missingness_tilt_interval_registry.py` and `test_evalue_part_g.py`: 240 passed.
  - `test_documentation_prose.py` and `test_documentation_links.py`: 5745 passed.
  - `test_method_evidence.py -k "ovb-limits or ovb_limits or grid"`: 1783 passed, 182 skipped.
- Mutation runs, one at a time, against the 536-test set or the registry and check-summary pair (table under N2).
- Probes on the declared S1, S5, S6 and S7 fits: the robustness value on the bound and on `robustness_value()`, and the limit's standard error as a function of the multiplier B.

## Prior findings

### M1: rows licensed compositions no cell measured

| check | result |
| --- | --- |
| Five axes added correctly | Yes. `FitConfiguration` gains `rule_learner`, `intermediate_learner`, `weighted`, `targeting` and `strength` (`_interpretation.py:184-224`). `fit_configuration` reads them off the fit (`:341-373`). The intermediate fallback to `treatment_learner` matches `tmle.py:2395-2399` and `:6024-6029`. `weighted` reads `CausalData.is_weighted`, which is true for any weights that are not all 1, constant ones included. That errs toward descriptive. `targeting` reads `TMLE.targeting_scheme`. |
| Eight rows narrowed correctly | Yes (`:1845-1852`). `rule_learners={"plug_in"}`, `weighted={False}` and `targeting_schemes={"pooled"}` on all eight. `intermediate_learners` is `{_LR_TREATMENT}` on `intermediate+learned_rule` and `{None}` elsewhere. `strength_max=0.27386` (cf_y 0.3, cf_d 0.2, rho 1). The declared fit of every cell still reads licensed (`test_each_row_covers_...`, `test_the_declared_fit_prints_licensed_limits`). Fresh fits confirm the review's probes: blip learner, fold targeting, weights and a forest q learner all print descriptive. |
| Other registry rows unchanged | Yes. Every new `CalibrationScope` field defaults to `None` (unrestricted). Only `_lr_rows` sets them, and the new `FitConfiguration` fields only add values that no other scope reads. The neighbouring registry suites pass (240 tests). |
| Fit with no strength | Safe. `strength=None` lies outside a restricted `strength_max` (`:801-804`, `:2417-2420`). Rows with no cap ignore it. The marginal-bound and E-value `_limit_reading`s are separate functions and do not change. |
| Strength at each call site | `omitted_variable_bounds` passes its multiplier (`omitted_variable.py:3618`). `robustness_value` passes `abs(rho)*rva/sqrt(1-rva)` (`:4525-4529`), which inverts `equal_share` exactly (`:3824-3838`). The bound's own robustness value is the exception: see N1. |
| Docs passages | All four (page `:325-344` and Limitations, user guide `:289-294`, roadmap `:1099-1100`, validation-methods `:1441-1456`) now name the keyed axes and the unkeyed law, split count and n above 2,000, and they match the code. The page's strength argument is overstated (N3). |

Status: fixed, apart from N1 and N3.

### M2: mutation controls

| check | result |
| --- | --- |
| Floor None, known {T,F}, arms {2,3}, covariates None, estimands None | Caught: `test_every_binary_outcome_row_has_an_event_floor`, the 13-widening matrix, `test_the_optimal_row_covers_a_known_mechanism_only` (S9), and the reporting test's mismatch independent of the cap |
| New axes widened to None or to a set admitting the value | Caught. I also confirmed three of them: strength None treated as covered (18 failed), `weighted` forced False (1 failed), `targeting` forced "pooled" (1 failed) |
| Widening the strength cap below 0.9 | **Not caught** (N2) |
| The `robustness_value` call site's strength | **Not caught** (N2) |
| Shared-test edits | Legitimate. The `test_check_summaries.py` additions extend `AXIS_WORDS` with one plain word per new axis, in an order where `"rule learner "` is matched before `"learner "`. They add two cases so the witness test reaches every axis. Each word does appear in its plain phrase (`_interpretation.py:2375-2420`), and nothing weakens an assertion. The `test_sensitivity_limit_coverage_registry.py` edit passes the new positional `strength=None` and changes nothing else. |

Status: mostly fixed. The strength axis keeps two gaps (N2).

### m1 to m5, nits

| item | status | evidence |
| --- | --- | --- |
| m1 split-mean sentence | fixed | `_interpretation.py:1754-1756` says the study ran five splits and that another count was not measured. The Limitations row gives the T38 argument. |
| m2 S10 split stated as measured | fixed | page `:358-363`: S7's draws split the bias. At S10 it is 0.17 SD, matching the published optimism, and "the committed columns do not split it" |
| m3 diagnosis cushion | fixed | `exact-endpoint-diagnosis.md:20-25` names S4_s0 (0.9795) and S4_s2 (0.9730) and says what "exact = declared" does not explain. `:88` notes the known g. |
| m4 grid headline | fixed | `validation-grid.md:192`: "primary phase on six gated cells: worst standardized bias 0.0540, lowest coverage 0.9455". The grid tests pass. "eight declared limits" matches the eight Limitations rows. |
| m5 event floor wording | fixed | validation-methods: "at least 390 outcomes of each kind in each arm", plus the covariate cap (0.001, or 0.0015 on the strata law) |
| n1 future tense | fixed | page `:81-82` |
| n2 two-sided 0.933 | fixed | "0.933 to 0.935" |
| n3 tutorial | accepted, no change | the reason given in the remediation is sound |

## New findings

### N1 (major): the bound's own robustness value is licensed at the user's strength, not at its own

`src/cleverly/sensitivity/omitted_variable.py:3618` reads `limit_reading` at the user's
multiplier. `SensitivityBounds` also stores `robustness_value_ci` (`:3586-3605`). The summary
prints it as the "95% limit" robustness value (`_summaries.py:405-408`) and `to_dict()` exports
it, both under that one reading. The remediation moved `robustness_value()` to the RVa's own
multiplier (`:4522-4529`), but not the bound. The two surfaces now disagree on the same number.

Failure scenario (probe on the declared S1 fit, `probe.py`): `omitted_variable_bounds(result,
name)` at the default cf_y = cf_d = 0.03 (multiplier 0.030) reads `limit_reading.licensed ==
True`, prints no descriptive note, and prints "Evidence for the limits: The 95% limits of this
bound covered at the nominal level". Its table prints the 95% limit robustness value 0.575, whose
multiplier is 0.575/sqrt(0.425) = 0.883, 3.2 times the cap. `robustness_value(result, name)` on
the same fit returns `rva 0.575, limit_licensed False`, with "differs on strength 0.883 (above
0.2739)". The RVa's guarantee needs the limit to cover at every strength below it, so it rests
on strengths that no cell measured. This is the over-licence M1 targeted, on a printed number.

Fix: give the bound's RVa its own reading at `abs(rho)*rva/sqrt(1-rva)`, the same as
`robustness_value()`. Mark it descriptive in the summary and `to_dict()` when that reading is
unlicensed, and add a test on the declared S1 fit at the default strengths.

### N2 (major): the strength axis has no control on its value or on the RV call site

`tests/unit/test_learned_rule_ovb_limits_registry.py:223-236` widens strength only to 0.9 and
None. `test_a_stronger_confounder_prints_descriptive_limits` uses cf 0.9/0.9 (multiplier 2.85).
No test compares `row.scope.strength_max` with `CALIBRATION_STRENGTH`, although the file defines
that constant for the purpose (`:44-46`). No test reads `robustness_value()`'s limit licence on a
learned-rule fit. Mutation results on the 536-test set:

| mutation | result |
| --- | --- |
| `_LR_STRENGTH` x 2.5 (0.685) | 536 passed |
| `_LR_STRENGTH` x 3.2 (0.876), registry and check-summary pair | 214 passed |
| `robustness_value` reads at strength `0.0` | 536 passed |
| `robustness_value` reads at `float(rva)`, the inversion dropped | 536 passed |
| `omitted_variable_bounds` reads at `0.0` | 1 failed (caught) |
| strength None treated as covered | 18 failed (caught) |

Scenario: a later edit sets the cap to the RVa's equal-share value, or drops the inversion. Every
fit up to a multiplier of about 0.88 then reads licensed with no failing test. Fix: assert
`row.scope.strength_max == pytest.approx(CALIBRATION_STRENGTH)` on every row. Add a widening just
above the cap (for example `CALIBRATION_STRENGTH * 1.01`). Add a `robustness_value()` test on the
declared S1 fit with a null that puts the RVa's multiplier below the cap (licensed) and one that
puts it above (descriptive). In my probe, null 0.515 gives RVa 0.049 (licensed), and null 0 gives
RVa 0.575 (descriptive).

### N3 (minor): "a weaker confounder stays licensed" is an interpolation, not a consequence

`docs/technical-reference/method-evidence/learned-rule-ovb-limits.md:337-341`, the row sentence
at `_interpretation.py:1857-1858` and the comment at `:1700-1702`. The argument is that the
scale's error enters each limit times B, and that at B = 0 the limits are the estimate's
interval. Both premises are true. They do not make coverage monotone in B. Under the normal
approximation, write a lower limit's error as e_θ − B e_S and its standard deviation as
SD(B) = sqrt(v_θ − 2Bc + B²v_S).

- The standardized bias μ(B) = (b_θ − B b_S)/SD(B) has a linear numerator and a convex
  denominator. With c = 0 its supremum over B is sqrt(μ_θ² + μ_S²), the two components in
  quadrature, at B* = (μ_S/μ_θ)(sd_θ/sd_S). When B* < 0.274 this exceeds both endpoints by up to
  a factor √2.
  - Example: μ_θ = 0.05, μ_S = 0.15, B·sd_S = sd_θ. The ends read 0.05 and 0.141, the interior
    peak 0.158.
- With c > 0 and c/v_S inside (0, 0.274), SD(B) also dips in the interior, which widens the gap.
- Draw by draw, the miss function e_θ − B e_S − z·SE(B) is concave in B, because SE(B) is a norm.
  So a draw can cover at B = 0 and at B = 0.274 and miss in between.

At the cells' laws the effect is second order. On fresh declared fits (`probe2.py`), SE(B) rises
monotonically over [0, 0.274] on S1, S5 and S6, both sides, and on S7's lower end. The fitted
correlation is −0.37 to −0.64, so the dip route is absent. S7's upper (sup) side is the exception:
SE falls by about 5%. The quadrature route remains, and it is unmeasured. The asymptotic theory
(Theorem 4) holds pointwise at every B, so the licence is defensible. The text states it as
following from the two premises, though.

Scenario: a statistician reads "a smaller multiplier carries less of it than the cells measured"
as a monotone-coverage guarantee and relies on a limit at B = 0.15 that was never measured. Fix:
reword the page to "intermediate strengths are licensed on the pointwise theory and the two
measured ends (the estimate at zero, the cells at 0.274), not measured. Coverage need not be
monotone in the strength." Optionally, add a property cell at an intermediate strength, such as
cf_y = cf_d = 0.1 (multiplier 0.105).

### N4 (nit): the zero-strength witness is at level 0.975

Page `:337-338` says that at zero strength the limits "equal the estimate's own interval (checked
exactly in `tests/unit/test_learned_rule_bound_limits.py`)". The witness (`:254-263`) runs at
`level=0.975`. At the default `level=0.95` the zero-strength limits are the ends of the 90%
interval. They carry the same standard error, so the licence argument (SE calibration) is
unaffected. Write "the estimate's own interval at the matching level".

### N5 (nit): a fit with no strength is called a stronger confounder

`_interpretation.py:2417-2420` and `:801-804`. When `robustness_value()` finds no RVa below one,
`at_rva` is `None`, and the descriptive sentence reads "a stronger confounder than studied" and
"strength None (above 0.2739)". Reading this as descriptive is right, because no strength reaches
the null, so the claim spans all strengths. The phrase is slightly off. A `None` branch could say
"no single strength".

Verdict: needs fixes

## Remediation

| item | fix | evidence |
| --- | --- | --- |
| N1 | `SensitivityBounds` gains `rva_reading` (and `rva_descriptive`), read by `_limit_reading` at `_rva_strength(rva, rho)` = abs(rho) rva / sqrt(1 - rva), the helper `robustness_value()` now shares. It stays separate from `limit_reading` at the user's strength. The summary adds the descriptive note "No validation study licenses the robustness value of the 95% limit ..." and, in full detail, its evidence sentence; `to_dict()` adds `rva_limit_licensed` and `rva_limit_sentence` | `test_the_bound_reads_its_robustness_value_at_its_own_strength`: declared S1 fit at the default cf, limits licensed, RVa 0.575 descriptive in the reading, summary and `to_dict()`, equal to `robustness_value()`'s rva, licence and sentence |
| N2 | `test_each_strength_cap_is_the_calibration_strength` (approx, rel 1e-12, every row); a widening at 1.01 x the cap; `test_a_fit_just_inside_or_outside_the_cap` on the S1 fit (cf_y 0.3, cf_d 0.195 licensed at 0.270, 0.205 descriptive at 0.278); `test_the_robustness_value_licence_reads_its_strength` at RVa near 0.05 (licensed), 0.25 (rva below the cap, multiplier 0.289 above: descriptive) and 0.575 (descriptive), on `robustness_value()` and on the bound's `rva_reading` | source mutations, restored by sha256: `_LR_STRENGTH` x 2.5 fails 18, x 3.2 fails 19, `robustness_value` at strength 0 fails 3, inversion dropped (strength = rva) fails 2, the bound's RVa read at the bound's strength fails 3 |
| N3 | The [0, cap] licence kept. Page, row sentence, `_LR_STRENGTH` comment and validation-methods now say: the cells measured 0.274, zero is the estimate's own interval at the matching level, strengths in between rest on the pointwise theory (Theorem 4 at every fixed strength) and were not measured, and coverage need not be monotone in the strength | |
| N4 | "the estimate's own interval at the matching level" on the page, in the row sentence and in validation-methods | |
| N5 | A fit with no strength now reads "strength None (no single strength)" and, in plain words, "no single confounder strength" | `_WIDENINGS` pins the new text |
| checks | the re-review's sets: 7308 passed; `test_method_evidence -k "ovb-limits or ovb_limits or grid"` 1783 passed, 182 skipped; nox -s docs, prose (no unjudged finding, ledger unchanged) and docs_impact PASS | |
