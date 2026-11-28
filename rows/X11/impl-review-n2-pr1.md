# X11 (n2) PR 1 implementation review (claude/x11-n2, 57f3010...7128e98)

Verdict: merge after fixes (blocker B1 needs a re-check of its fix and witness, not a full review).

Counts: 1 blocker, 1 major, 4 minor, 1 nit.

## Verified, no finding

- Plan conformance (check 1): every PR 1 item of plan section 8 is built. `_learned_rule_gap`, the
  contrast refusal, `_OPTIMAL_RULE_KNOWN_REGIMES_GAP` and `_optimal_rule_gap` are gone. The split mean
  is one draw, the stacked weights come from `LearnedRuleSplit.fold_weights`, strata, three arms, the
  intermediate and both contrast kinds have representers, and the optimal value runs in every setting
  and beside known regimes. New refusal 1 matches the 1.2 text, with the majorant clause held back
  until PR 2 (recorded decision). The F27 row, the (n2) row narrowed to limits and benchmark, and the
  notebook and example-notebooks sentences are done. Nothing outside the plan changed. The limits
  still refuse, and the benchmark still refuses.
- Representers and signs (check 2), traced on fits: stacked `sum_v (W_v/W) 1{a=d_v}/g` (unequal
  masses 0.51/0.25/0.24); split mean `gbar*/g_r` per split, nu2 the mean of per-split Lemma 3 scores,
  centred at the reported mean; stratum `1{S=s} g*/(g p_s)` with the pooled share; three arms over
  every arm position; level z `1{Z=z} g*_z/(g q_z)`; known-K contrast `(g*-K)/g`; natural course
  `g*/g - 1` with `m = sum_a g* alpha(a) - alpha(A)`. `vertex_moments` is right in every setting:
  sum_a (pi-K)^2 c_a is convex, so the vertex is `sum K^2 c + max_b (1-2K_b) c_b`. The natural course
  gives `max_a c_a - 1`, with intermediate `c_a = 1/(g q_z)` (E[1{Z=z}pi(A)/(g q)] = 1). A stratum
  divides by p_s^2.
- The implementer's natural-course sign fix is correct. The reversed contrast negates both the
  functional and the representer, so m(O, alpha) is unchanged
  (`omitted_variable.py:2384-2395`). Mutation run: negating m for the reversed order makes
  `test_the_flipped_contrast_reads_the_negated_representer` fail (the DR nu^2 goes to -2.10 and
  refuses). Mutation run: dropping the natural course's -1 in `vertex_moments` fails
  `test_the_natural_course_contrast_subtracts_one`.
- Known-mechanism DR nu^2_sup (W11): exact on the laws (rel 1e-12). It refuses when g or an
  intermediate is estimated. Missing outcomes cannot reach it, because every learned-rule fit refuses
  `delta=` (F27).
- Tests (check 3): `test_learned_rule_bound_settings.py` and `test_optimal_rule_sensitivity.py`
  give 77 passed. Each setting has a law witness, a fit witness on rows where g* is not one-hot, and
  a mutation with a declared displacement.
- Sweep and plots (check 7): `test_sweep_coverage.py` and `test_plotting_result_matrix.py` give
  1212 passed, and the diff adds no exemption. Narrowing the `repeats` kinds to `nuisance_models`,
  `score_equations` and the bound rows is needed. Support, `truncation_curve` and the refute tests
  that hold rules refuse a fit of several splits by the shipped refusal (`learned.py:779`,
  `point-treatment-tmle.md:2702-2705`). Adding those kinds to M2/M3 `fails_on`, with the
  "reads the rules of its one split" signature, adds detection: with the gate removed, the row reads
  available and the call declines. That is not gaming.
- Docs impact (check 8): PASS. All four waivers are true. estimands.md and policies.md name no
  omitted-variable bound. sensitivity.md states no learned-rule setting. index.md quotes neither
  changed support sentence.
- The rules (check 5): no compatibility code. `_rule_bound.py` is covered by the `sensitivity/*`
  glob in `tests/docs_map.py`. The numpydoc forms are right. The rel 1e-10/1e-12 pins compare one
  computation with its own longhand, not across library versions. There is no 3.11 to 3.13
  difference: `zip(strict=)` and `cast` are fine.

## Findings

### B1 (blocker): the reversed optimal-value contrast puts the sup scale on the wrong side

`src/cleverly/sensitivity/omitted_variable.py:1919-1927`, read by `_side_scale` (`:3132-3139`).

`nu2_upper` and `max_bias_upper` are set for every `ate_optimal_rule` parameter, and every reader
puts that scale on the upper side. The theory of plan 2.6 gives
`theta_opt - Psi_K in [psi - B(g*-K), psi + B_sup,K]`. So the reversed contrast `Psi_K - theta_opt`
(the name a fit with `reference="learned rule"` reports) lies in `[psi_r - B_sup,K, psi_r + B(g*-K)]`.
The large scale belongs on its lower side.

Failing input: `tests.unit.test_learned_rule_optimal_compositions._pairs("reference")`, estimand
`ate_optimal_rule[always 1 vs learned rule]`, with cf_y 0.05, cf_d 0.04, rho 0.9:

| side | printed | correct |
| --- | --- | --- |
| psi | 0.0538 | 0.0538 |
| lower | 0.0427 (learned-rule scale, nu^2 0.298) | 0.0121 (sup scale, nu^2_sup 4.14) |
| upper | 0.0955 (sup scale) | 0.0650 (learned-rule scale) |

The printed lower end is anti-conservative by 0.031, about three times the learned-rule half-width.

The gate passes for the wrong reason. `TestEachSetting` runs the `"reference"` setting and asserts
`y.upper - y.psi == S*sqrt(sigma2*nu2_upper)` for every name, so it pins the wrong side.
`validation-methods.md:1241` (row "known regimes beside the rule") and the `max_bias_upper`
docstring (`:2594-2600`) state it the same way.

Pattern: every consumer of `max_bias_upper` or `nu2_upper` shares the error.

- `SensitivityBounds.upper` and `lower` (`:2798`)
- `_side_scale` (`:3132`), and through it the bound and the robustness value
- the robustness value's side choice (`:3896-3899`)
- the contour `bound=` side (`:4001-4022`)
- the summaries (`_summaries.py:404`, `:597-615`)

The natural course read in the reversed order (`ate_optimal_rule[natural course vs learned rule]`)
takes the same path. I did not run it.

Smallest fix:
- Record which side the sup scale bounds, for example `sup_side = +1` when `parameter.arm == 0.0`
  and `-1` when the rule is `versus`. Have `_side_scale`, the robustness value, the contour and the
  summary read it.
- Add a witness on the `"reference"` fit: `psi - lower == S*sqrt(sigma2*nu2_upper)` and
  `upper - psi == S*max_bias`. Add a mutation control that keeps the current side assignment and
  fails that witness.
- Correct the validation-methods row and the docstring.
- If that is not wanted in PR 1, refuse the reversed optimal contrast by name instead.

### M1 (major): the natural-course optimal contrast's narrower class is not stated where the plan requires

Plan 2.6: over every stochastic regime the natural-course contrast's c_D is degenerate (at
pi = g_s the short representer is 0). The parameters are read over deterministic rules and g* only,
and "the summary, the docstring and validation-methods.md state the narrower class".

Only `validation-methods.md` says it ("read over deterministic rules"). Three places still claim a
uniform reading over random regimes for every optimal-value bound, this contrast included:

- the printed note `optimal_rule_bound`, "hold for every rule, random rules included"
  (`src/cleverly/_summary/vocabulary.py:4401`)
- the `max_bias_upper` docstring, "stochastic included" (`omitted_variable.py:2594-2600`)
- `point-treatment-tmle.md:2435` ("with the strengths read uniformly over every regime")

The printed condition can never hold with c_D < 1 for this estimand.

Fix: a natural-course variant of the note (key on the comparator code), and one clause in the
docstring and the table row. A summary test should pin the variant.

### m1 (minor): stale nu^2_sup formulas in printed text and docstrings

- `_summaries.py:423-424` prints "nu^2_sup = E[max_a 1/g(a | W)] by plug-in" for every optimal
  parameter. It also prints this for contrasts, levels and strata, where the scale is a different
  vertex moment. "By plug-in" is false under `nu2_estimator="doubly_robust"` with a known
  mechanism.
- The same formula appears in `_summaries.py:533`, the `SensitivityElements.nu2_upper` docstring
  (`omitted_variable.py:854-858`, "the plug-in") and `max_bias_upper` (`:2596`).

Plan 7 lists the `SensitivityElements` docstring for this PR.

Fix: say "the largest second moment over regimes in the parameter's setting", and name the
estimator from `bounds.nu2_estimator`.

### m2 (minor): the stratum-contrast composition witness is degenerate

In `_composition_pairs("known_regimes_strata")` the learned rule equals `Static(1)` at every row.
So `ate_learned_rule[learned rule vs always 1]` and both stratum aliases have a representer that is
identically 0 and nu^2 = 0 (probe output). W15/W9 on that setting therefore checks the stratum
contrast's lower side only at zero. No fit witness reads a nonzero stratum-restricted `(g*-K)/g`.
The pieces are each tested (W3 strata, W6 contrast), so this is not a blocker.

Fix: add one fit where the rule differs from K inside a stratum, and assert the representer
`1{S=s}(g*-K)/(g p_s)` longhand.

### m3 (minor): the new zero-nu^2 guard has no test of its refusing branch

`omitted_variable.py:1828`: `nu2 < 0 or (nu2 == 0 and np.any(representer != 0.0))`. The admitting
branch is exercised (m2's fit), so a revert to `<= 0` fails. No test checks that a zero estimate
with a nonzero representer still refuses, so dropping the second clause would pass.

Fix: a monkeypatched `m_alpha` that makes the DR mean exactly 0 on a nonzero representer, with an
assertion that it raises.

### m4 (minor): stale module docstring

`tests/unit/test_learned_rule_split_mean.py:21-22` still says the bound of the mean over splits
"refuses as an implementation gap (X11 (n2)). Its remedy, repeats=1, runs." Fix: say it runs as
one draw, and point to W1/W14.

### n1 (nit): a claim the tests do not check

`validation-methods.md:1249-1252` says the tests check that "the vertex differs from the fold rules
on some rows". The test (`test_the_contrast_s_vertex_differs_from_the_value_s`) checks that the
contrast's vertex differs from the value's vertex. Reword to match the test.

## Remediation (claude/x11-n2, commit 06e3cc8)

| finding | fix | commit |
| --- | --- | --- |
| B1 | `SensitivityElements.sup_side` and `SensitivityBounds.sup_side` record the side the sup scale bounds (`-1` when the rule is `versus`). `_side_scale`, the bound's two ends, the robustness value's side and scale, the contour's `bound=` side and the summaries read it. `TestTheReversedContrast` on the `"reference"` fit asserts `psi - lower == S sqrt(sigma2 nu2_upper)`, `upper - psi == S max_bias` and the lower contour's scale; its control monkeypatches the old upper-side `_side_scale` and misses the lower side by more than 0.01. `TestEachSetting` now pins the side by the name's order. validation-methods.md's known-regimes row and the docstrings are corrected | 06e3cc8 |
| M1 | `natural_course` flag on elements and bounds; note text `optimal_rule_bound_natural_course` (fixed rules and the fold rules' average regime), used by the bound, elements and robustness summaries; the `max_bias_upper` and `natural_course` docstrings and point-treatment-tmle.md's optimal row state the narrower class. `test_the_natural_course_contrast_prints_its_narrower_class` pins it | 06e3cc8 |
| m1 | The full summary prints "nu^2_sup the largest second moment over regimes in the parameter's setting", estimated by plug-in or doubly robust at the known vertex, from the new `nu2_upper_estimator`; the robustness value and contour report that estimator too. `nu2_upper` docstring updated | 06e3cc8 |
| m2 | `test_a_stratum_contrast_reads_the_restricted_difference`: a stratified fit beside `Static(0)` whose rule differs from it in each stratum reads `1{S=s}(g*-K)/(g p_s)` longhand, with nu2 > 0.05 | 06e3cc8 |
| m3 | `test_a_zero_estimate_on_a_nonzero_representer_still_refuses` makes the DR mean exactly 0 on a nonzero representer and expects the refusal | 06e3cc8 |
| m4 | `test_learned_rule_split_mean.py` docstring says the bound runs as one draw, pointing to W1/W14 | 06e3cc8 |
| n1 | validation-methods.md says a contrast's vertex differs from the value's, as the test checks, and lists the B1 witness | 06e3cc8 |

A follow-up commit a31fa5c wraps the M1 note text, whose line exceeded the 100-character limit (ruff E501).

## Remediation of the re-review (claude/x11-n2, commit 4003d86)

Findings from `impl-review-n2-pr1-r2.md`.

| finding | fix | commit |
| --- | --- | --- |
| m5 | `TestTheReversedContrast::test_the_robustness_value_and_the_lower_contour_report_the_wide_side` asserts `side == "lower"`, `sup_scale`, `max_bias == max_bias_upper`, `rv` equal to the equal-share root at `abs(psi)/max_bias_upper` computed by hand, and the lower contour's `nu2`/`nu2_estimator` equal to the sup side's (the upper contour reads the learned-rule `nu2`). Control `test_control_an_upper_sup_side_moves_the_reports` forces `sup_side = +1` and sees the reports move. Both source mutations named in the review (`if side == "upper":` and `sign > 0.0`) were applied to a copy-checked file and each fails the witness; the file was restored (sha256 verified) | 4003d86 |
| m6 | `OPTIMAL_RULE_LIMITS` and `OPTIMAL_RULE_DOUBLY_ROBUST_NU2` say "the side the rule's value pushes reads nu^2_sup, the largest second moment over regimes in the parameter's setting ... the other side is the learned-rule point bound"; the `limits_withheld_optimal_rule` note likewise. validation-methods.md's strata row names `sup_side`, and the summary-note sentence names the natural-course exception. hard-stop-review.md:180 and scope-and-refusals.md:116 name the side by `sup_side`. The in-sample refusal pin is updated to the new text | 4003d86 |
| n2 | `SensitivityBounds.bias` docstring: "the larger bias of its side `sup_side`" | 4003d86 |
| n3 | Natural-course note: "a random rule could copy current practice" | 4003d86 |
| (noted) | `sup_side` now keys on `LEARNED_RULE_CODE` imported from `cleverly.targets.builtin`, not the literal `0.0` | 4003d86 |
