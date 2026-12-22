# X239 implementation review 2

**Verdict: merge after fixes.** Both majors have a small, mechanical fix. No third review is needed if the new assertions
named below are added and pass.

Counts: 0 blockers, 2 majors, 2 minors, 1 nit. Reviewed `a709846e...HEAD` (`5fdbad78`) in cleverly-tmle, 2026-12-22.

## Verified, no finding

- **M1, the two named functions.** On the guarded three-arm fit, `smooth_contrast` and `ratio_contrast` went from supported to
  experimental, for a measured and an unmeasured pair. On G11.nodes4 patched to declare a supported level, a direct
  `smooth_contrast` did the same. No shipped longitudinal row has two supported Wald inputs and the `derived` kind, so that gap
  was latent. The third helper is M1 below.
- **Labels unchanged.** 401 records are identical at `a709846e` and HEAD: label, reason, row, limits, value, variance,
  interval and bootstrap label. They cover `contrast()`, `ratio()` (RR and OR), `rmst()`, `rmtl()` and reported estimates of G11,
  G11.nodes4 (with and without a bootstrap), G12.nodes4, G14.survival, G44.law_s (3 draws), G61.levels and G01, plus
  `ContinuousSurvivalResult` `contrast()` and `ratio()` under both variances. Not run: `ContinuousLongitudinalResult`, which
  shares that `_contrast` code.
- **M2.** 68 tests pass. Dropping the name or passing `"att"` at each of the four `tmle.py` callbacks, one at a time, fails 1 or 2
  cases. A constant at each of the four `replicate.py` sites and the jackknife site also fails. The frame check is not vacuous:
  if no call came from a lambda, `seen` would be empty and the last assertion would fail. One residue is n1.
- **M1 and m1 tests.** Restoring either `False` default, or removing the E-value line, fails a test.
- **m1, E-value.** The other branches do not read the baseline or already combine it. With the baseline record given another limit,
  another evidence id or an experimental label, the result is experimental, which is conservative. The limits and evidence of
  a supported record come from the fit's one row, so a real fit cannot differ there. Both records supported on one row
  gives the old label (T01.binary and D10.outcome_treatment).
- **`inference.md` passage, `option-outcome-by-arm.md` reflow.** True as written.
- **Tools.** Ruff check and format are clean on the changed files, mypy on the three changed inference, support and E-value modules.
  `test_measured_targets`, `test_support_reason_text` and `test_contrast_conveniences` pass.
  Not run: the docs build, the fast suite.

### Internal callers

| caller | case |
| --- | --- |
| `estimators/base.py` `contrast()` (2 calls) | passes `False`, then `_target_checked` |
| `estimators/base.py` `ratio()` (2) | passes `True`, then `_target_checked` |
| `longitudinal/estimator.py` `contrast()` (2) | passes `False`, then `with_target_check(None)` |
| `longitudinal/estimator.py` `ratio()` (2) | passes `True`, then `with_target_check(target)` |
| `longitudinal/estimator.py` `linear_functional` in `_restricted_estimates`, and `_linear` for `_restricted` and the stored means | passes `True`, then `_qualify_restricted` |
| `inference/results.py` `linear_functional` | passes its own default, `False`: M1 below |
| `survival/result.py` `_contrast`, `_ratio` | default, and the caller then replaces the support. Its records name no row |
| `longitudinal/blip.py`, `structural.py` (2), `atmle_result.py` | default. Their rows declare no targets |
| `mediation.py` (5) | default. Records name no row, and all but `ratio()`'s last return replace the support |

## Major

### M1. `linear_functional` and `derived_bootstrap` still read supported on a declaring row
`src/cleverly/inference/results.py:2046` and `:1856` (`own_target: bool = False`).

- **Fails on:** the guarded three-arm fit at `reference="high"`:
  `linear_functional(r.estimates, {"ey[low]": 1.0, "ey[mid]": -1.0}, n=r.n, name="q", scale="difference")` is `supported`.
  `smooth_contrast` of the same function is now experimental. On G11.nodes4 patched to one declared level it is supported too.
- **Second case, on a shipped row with no patched declaration:** the 200-refit G11.nodes4 fit of `test_measured_targets.py`, with that
  module's sparse-arm floors off. `derived_bootstrap(r.estimates, r.bootstrap, ["risk_regimen[always @ t=3]", "risk_regimen[always @ t=2]"],
  lambda p: p[0] - p[1], alpha=0.05)` is `supported`. `result.contrast()` of it has an experimental bootstrap label.
- **Why it matters:** this is review 1's M1 through the other public helpers. Both are in the module's `__all__`.
  `False` now means "the caller checks it next", so their default states something no direct caller does, and the
  docstring of `linear_functional` says "as for `smooth_contrast`". No docs page names either one.
- **Smallest fix:** default `own_target` to `None` in `linear_functional` and pass it through. Do the same in `derived_bootstrap`,
  with `unchecked_derived` on its record. Keep `False` in `with_derived_bootstrap`, whose callers all check. Add both calls to
  `TestDirectCalls`.

### M2. The commit fails the fast tier's prose test
`docs/technical-reference/point-treatment-tmle.md:322`.

- **Fails on:** `pytest tests/unit/test_documentation_prose.py`: `test_every_finding_carries_a_judgment` reports
  `paragraph-length ... 7 sentences`, with no recorded judgment. The m2 edit took the paragraph from 5 sentences to 7.
- **Why it matters:** the fast suite is the handoff gate, and `.claude/rules/documentation.md` sets a limit of six sentences.
- **Smallest fix:** start a new paragraph at "So each support row of the table below". Rerun that test.

## Minor

- **m1. The two scope sentences still cover fits that match no declaring row.** `point-treatment-tmle.md:327-329` and
  `reading-output.md:341-347` name a `TMLE` or `DRTMLE` "with a missing treatment". Every D10 row with a missing treatment is
  keyed on a missing outcome as well, and all are binary-outcome rows. An in-sample `TMLE` with a complete outcome and
  only the treatment missing reads "No registered study covers this configuration" for `ate`, `ey1` and `ey0`. So "its study
  measured some of them" and "a reason that names the measured ones" are false there, and the advice to request
  `ATE()` does not help. Also, the `DRTMLE` study with only a missing outcome measured all five functionals, not
  "some". Fix: say "a yes/no outcome, with both the treatment and the outcome missing for some rows", and "all or some of them".
- **m2. Two user-guide sentences are hard to read.** `reading-output.md:343-344`, "`DRTMLE` when only the outcome is and the treatment
  was not randomized", leaves out "missing". `:355-356`, "`result.ratio(...)` of two arms reads whether the study measured that
  ratio", does not say what the label is. Fix: "`DRTMLE` when only the outcome is missing and ...", and "`result.ratio(...)` of two
  arms is `supported` only when the study measured that ratio, even if both averages are `supported`".

## Nit

- **n1.** `test_point_measured_targets.py:588` compares a set, so swapping `ey1` and `ey0` in the `retarget` callback
  (`tmle.py:8934`) passes all six routes. The same swap at the other three callbacks fails. Fix: also assert the order,
  `seen == list(estimates)`, on the `retarget` route.

## Remediation (2026-12-22)

| finding | fix |
| --- | --- |
| M1 | `linear_functional` and `derived_bootstrap` default to `own_target=None`; `with_derived_bootstrap` keeps `False`. Tested in `TestDirectCalls` and `test_a_direct_bootstrap_summary_of_measured_risks_is_experimental` |
| M2 | the paragraph is split; the prose tests pass |
| m1, m2 | both passages name the binary outcome and what must be missing; the two sentences are rewritten |
| n1 | the `retarget` route also checks the order of the names |
