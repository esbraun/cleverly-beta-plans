# X11 (n2) PR 1 implementation re-review (claude/x11-n2, 7128e98...a31fa5c)

Verdict: merge after fixes (no blocker or major remains; the fixes below are minor and need no
further review).

Counts: 0 blockers, 0 majors, 3 minors, 2 nits. All seven earlier findings are resolved.

Scope: `git diff 7128e98 06e3cc8` and `06e3cc8..a31fa5c`. a31fa5c only re-wraps the M1 note
string, and the text is byte-for-byte the same once joined. Run at 06e3cc8 in a detached
worktree (`cleverly.__file__` under the worktree): `test_optimal_rule_sensitivity.py`,
`test_learned_rule_bound_settings.py`, `test_learned_rule_split_mean.py` and
`test_omitted_variable_refusals.py` give 234 passed.

## Previous findings

### B1: resolved

- Side assignment: `omitted_variable.py:1953` sets `sup_side = -1.0 if parameter.versus == 0.0`.
  `LEARNED_RULE_CODE = 0.0` (`targets/builtin.py:742`), and the flipped contrast is built as
  `(code, LEARNED_RULE_CODE)` (`builtin.py:865`). So `versus == 0` means comparator minus rule.
  The value has `versus=None`, which gives `+1`. The reversed natural course takes the same path.
- Consumers: the bound's lower end (`:3122`, `_side_scale(..., -1)`) and upper end (`:3127`),
  `_side_scale` (`:3192`), the point robustness value (`_robustness_values`, `:3308`, via
  `_side_scale`), the robustness value's reported side, scale and estimator (`:3952`), the
  contour's scale (`:4081`) and its `nu2`/`nu2_estimator` (`:4060`), the bounds summary
  (`_summaries.py:443`), the elements summary (`:633`) and the robustness summary (`:559`) all
  read `sup_side`. `_split_mean_elements` and `_combined_elements` use `replace(first, ...)`, so
  `sup_side`, `natural_course` and `nu2_upper_estimator` carry through. `to_dict` emits `sup_side`
  when it is negative.
- Failing input, re-run (`_composition_pairs("reference")`, `ate_optimal_rule[always 1 vs learned
  rule]`, cf_y 0.05, cf_d 0.04, rho 0.9): lower 0.0122, psi 0.0538, upper 0.0650, which matches the
  "correct" column of the first review. The point robustness value is 0.05168, equal to the
  equal-share root at `|psi| / max_bias_upper` computed by hand. It reports side `lower`,
  `sup_scale`, max_bias 1.014 and plug-in. The full summaries print "Bias scale of the lower
  side ... 1.014". `contour_data(bound="upper")` reads 0.272 and the learned-rule estimator.
- Witness: `TestTheReversedContrast::test_the_wide_side_is_the_lower_side` pins
  `psi - lower = S sqrt(sigma2 nu2_upper)`, `upper - psi = S max_bias` and the lower contour's
  scale. `TestEachSetting` now branches on the order of the name, so the gate that used to pin the
  wrong side cannot pass that way any more.
- Mutation control: run. It passes, and it does fail the witness (the monkeypatched old
  `_side_scale` misses the lower side by more than 0.01). My own mutation `sup_side = 1.0` fails
  both `test_the_wide_side_is_the_lower_side` and `TestEachSetting[reference]` (2 failed).
- Docs: validation-methods.md's known-regimes row, both `max_bias_upper` docstrings, and
  point-treatment-tmle.md's optimal row are correct now. Gaps remain in the side-reporting
  outputs (m5) and in leftover prose (m6, n2).

### M1: resolved

The new note `optimal_rule_bound_natural_course` (`vocabulary.py:4406`) is keyed on
`natural_course`. The bound, elements and robustness summaries use it. The docstrings
(`SensitivityElements.natural_course`, `SensitivityBounds.max_bias_upper`) and
point-treatment-tmle.md:2435 state the narrower class: every deterministic rule and the fold
rules' average regime. The wording is accurate. At a random regime equal to the short model's
natural course the short representer is 0, so only a treatment share of 1 holds, and "no limit
short of the largest strength would hold" says exactly that. The vertex of the convex moment is
deterministic, so "the largest bias any fixed rule can carry" is right.
`test_the_natural_course_contrast_prints_its_narrower_class` pins the note on the bound and the
elements, and its absence on the value. There is one leftover sentence in validation-methods.md
(m6). Nit n3: in "a random rule could copy it", "it" refers back to "current practice" across a
clause. "could copy current practice" reads better.

### m1: resolved, one leftover

The settings lines name "the largest second moment over regimes in the parameter's setting" and
the estimator from `nu2_upper_estimator`. The `nu2_upper` docstring is updated. Leftover, minor
m6: the limits refusal text `OPTIMAL_RULE_LIMITS` (`interventions/learned.py`, used at
`omitted_variable.py:2120`) still prints "The upper side reads nu^2_sup = E[max_a 1/g(a | W)] ...
and the lower side is the learned-rule point bound". That is printed in `limit_refusal` on every
optimal parameter, and on the reversed contrast it states the wrong sides (seen in the probe
output above).

### m2: resolved

`test_a_stratum_contrast_reads_the_restricted_difference` fits beside `Static(0)`. It asserts
that the restricted difference is nonzero on more than 5% of rows in every stratum, checks
`1{S=s}(g*-K)/(g p_s)` longhand through `_assert_reads`, and requires nu2 > 0.05.

### m3: resolved

`test_a_zero_estimate_on_a_nonzero_representer_still_refuses` patches `_m_alpha` to
`alpha^2/2`, so the doubly robust mean `2m - alpha^2` is exactly 0 on a nonzero representer,
and expects "returned 0". Dropping the second clause of the guard makes it pass the guard, so
the test fails. No finding.

### m4: resolved

`test_learned_rule_split_mean.py:21-22` says the bound runs as one draw and points to W1/W14.
No finding.

### n1: resolved

validation-methods.md says "a contrast's vertex differs from the value's", as the test checks.
No finding.

## New findings

### m5 (minor): the reported side of the robustness value and the contour is not pinned on the reversed contrast

- `omitted_variable.py:3952`: mutation `if side == "upper":` (the old side test) makes the
  robustness value on the reversed contrast report `max_bias` 0.272 and drop `sup_scale`, while
  `rv` is still solved at 1.014. `test_optimal_rule_sensitivity.py` gives 61 passed.
- `omitted_variable.py:4060`: mutation `sign > 0.0` (ignoring `sup_side`) makes
  `contour_data(bound="lower")` report the learned-rule `nu2` and estimator beside the sup
  `max_bias`. 61 passed.

The numbers are right at 06e3cc8 (probe above). Only the gate is missing.

Smallest fix: in `TestTheReversedContrast` assert
`robustness_value(optimal, REVERSED)` has `side == "lower"`, `sup_scale`, and
`max_bias == elements.max_bias_upper`, and that its `rv` equals the equal-share root at
`|psi|/max_bias_upper`. Assert `contour.nu2 == elements.nu2_upper` for `bound="lower"`.

### m6 (minor): leftover side wording after B1 and M1

- `OPTIMAL_RULE_LIMITS` (printed refusal text): "The upper side reads nu^2_sup ... the lower side
  is the learned-rule point bound". Say "the side the rule's value pushes reads nu^2_sup, the
  largest second moment over regimes in the parameter's setting, ... and the other side is the
  learned-rule point bound".
- validation-methods.md:1255: "The summaries print a note that the strengths hold for every rule,
  random rules included". The natural-course contrast now prints the narrower note. Add "except
  the contrast with the natural course, whose note names deterministic rules and the fold rules'
  average regime".
- validation-methods.md:1252 (strata row) and hard-stop-review.md:180 still say "lower side ...
  upper side". Change them to "one side ... the side the rule's value pushes", or cite
  `sup_side`.

### n2 (nit): `SensitivityBounds.bias` docstring

`omitted_variable.py:2845` says "the larger bias of its upper side". On the reversed contrast it
is the lower side's bias. The value is right (0.04167, which is `S * max_bias_upper`). Say "of
its side `sup_side`".

### n3 (nit): see M1. Prefer "could copy current practice" over "could copy it".

Also noted, no finding: `sup_side` keys on the literal `0.0` rather than `LEARNED_RULE_CODE`.
Importing the constant would make the dependency explicit.
