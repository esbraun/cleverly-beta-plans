<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq5g2q1zXGXvQZfFNqYNaV9d)_

## Summary

Audit fix X155-F1 (blocker). The default `riesz_tmle` (direct representer) on a longitudinal
`RegimeMean` or `RegimeContrast` ran out of memory before it could refuse: the R-D4 size guard
read `Tensor.n_terms`, which named every term of the default dictionary's nested cosine tensor,
`J**d_c` strings (about 10^9 at n = 600 with ten baseline covariates). `planned_fits` never ran the
guard, so it returned a plan for a fit that refuses.

- `Tensor.n_terms` is the product of its factors' counts (`terms` emits one name per pair, so the
  count is unchanged).
- `RieszLTMLE._preflight` sizes every draw's, regimen's and node's default dictionary, so the fit
  and `planned_fits` refuse R-D4 before any learner, also when only a later regimen is too wide.
- The point engine's `_plan_extras` runs the same sizing, so point `planned_fits` refuses R-D4 too.

## Tests

- `test_a_wide_default_dictionary_is_sized_without_naming_its_terms` and
  `test_an_oversized_regimen_dictionary_is_refused_before_any_learner`: `Tensor.terms` is patched
  to raise, learners raise if fitted; plan and fit refuse with the same R-D4 record. Both fail on
  main.
- `test_a_later_regimen_too_wide_alone_is_refused_before_any_learner`: only the second regimen's
  node dictionary is over the limit; plan and fit refuse it before the first regimen's learners
  (fails if the preflight checks only the first regimen).
- `test_an_oversized_default_dictionary_is_refused_before_any_learner` now also checks
  `planned_fits`.
- Targeted: `tests/unit/test_riesz_*.py`, `tests/unit/test_bases.py`.

study moved: none (no estimate changes: a count and an earlier refusal).

Implementation review: one major (no witness for a later regimen being the only wide one), fixed with the test above; minor waiver wording fixed.

## Docs impact

`docs/technical-reference/riesz-tmle.md`: the R-D4 sentence now says `planned_fits` refuses too,
at any stage or node.

Docs-waiver: docs/technical-reference/scope-and-refusals.md: its R-D4 row (trigger, code, remedy) still holds; the refusal text is unchanged and only fires earlier, in planned_fits too
Docs-waiver: docs/user-guide/capabilities.md: no capability, label or refusal text changed
Docs-waiver: docs/user-guide/data-design.md: `Tensor` behaviour and terms unchanged; only its count is computed without naming the terms
Docs-waiver: docs/user-guide/estimands.md: `Tensor` behaviour and terms unchanged; only its count is computed without naming the terms

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Zr2xouBuqxgKzK2C7
