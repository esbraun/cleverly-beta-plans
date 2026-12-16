# X166-F1 fix plan: build the g-formula curve one stacked model at a time

Finding: [X166-F1](../../../../external-review/library-audit-2026-12-06/findings/X166-F1.md)
(blocker, extrapolated: about 13 GB at R0). Mechanical: the arithmetic stays the same and only
its order changes, so this file is the whole plan. It needs no plan review (plan section 6).

## Change (cleverly-tmle branch `claude/x166-f1-projection-memory`)

- `FittedModel.curve_terms(x, n, D)` returns `projection(x, n) @ D` for a `(P, k)` block of
  derivative columns as `scores @ solve(information, D)`. The information is symmetric. The
  Gaussian model's variance column is added as an outer product. Only the `(n, P)` scores are
  held, and only for the call.
- `run_gformula` simulates every plan first, keeping `phi`, `psi`, the copy variances and the
  derivatives, and drops the non-reference copies as before. It then walks `book.stacked` once:
  one `curve_terms` call per model, over every plan and cell column, added to the curves.
  `ModelBook.projection` no longer caches (the `_projection` field is removed); tests still
  read it.
- Peak: from `8 n sum_m P_m` (every projection held) to `8 n max_m P_m` (one model's scores)
  plus the simulation's chunk tables, which `_CHUNK_ELEMENTS` bounds.

## Checks

- Identity: `TestCurveMemory.test_the_curve_terms_are_the_projection_product` on law R
  (Gaussian, multinomial and outcome models; rtol 1e-9).
- Deliberate mutation: `test_a_fit_builds_no_projection` monkeypatches `FittedModel.projection`
  to raise. It fails on main and passes here.
- The existing g-formula suites (`test_parametric_gformula*.py`, `test_gformula_rule_support.py`):
  185 pass.
- Harness law at 1,500 x 100: the estimate and SE are identical to 12 digits; the traced peak goes
  from 497 to 305 MB. A 20,000 x 100 cell compares the RSS with the pre-fix 4.0 GB.
- Docs: PG "Assessment and run size" states the remaining peak.
- study moved: none. G29's study reads the same numbers to rounding, and the arithmetic is
  reordered, not changed.
