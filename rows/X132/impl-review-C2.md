# X132 Part C, families PR: repeat implementation review (C2)

**Verdict: merge after fixes** (no blocker, no major; MA1 is closed).

Narrow repeat review (guide/process.md, "Repeating a review") of cleverly-tmle
`git diff a0c21e02..c604abf4 -- src tests/unit/test_balance_over_time_continuous_bands.py docs`
against `impl-review-C.md`'s remediation table and plan C rev C5. The P0-C pilot harness
(`tests/studies/*families*`, `test_inverse_weight_calibration_families_design.py`) is out of scope.
Reviewer: Opus, 2026-12-06.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 0 |
| minor | 3 |
| nit | 1 |

## Verified, no finding

- **Runs:** `test_balance_over_time_continuous_bands.py`, `test_weight_calibration_cl.py`,
  `test_weight_calibration_survival.py`: 18 passed (`-n 2`). Ruff check and format, and mypy, are
  clean on the changed files.
- **MA1 (b):** `_IPCW_FORM` is per row kind; each `_Candidate` carries its kind, and `usable()`
  drops a descriptive kind from the pool, so that kind leaves the Bonferroni family, gets no band
  and no finding, and keeps its SE. The other kind keeps its bands, and the confounding rows are
  untouched (they are not IPCW candidates). The note names the descriptive kind only when that kind
  has candidates, and `IPCW_INDEPENDENT_CENSORING` still prints only when the pool is non-empty. The
  new test monkeypatches the dict and asserts banded `{confounding, joint}`, finite censoring SEs, no
  censoring findings and the note, so dropping the kind check from `usable()` would fail it. (a) Plan
  C rev C5 5.2 has the heavy-censoring band row, per row kind. MA1 is closed.
- **mi1:** `step_runs_bytes` counts `min(pairs, PAIR_CAP) + 2 segments + n + 1` whenever a bound is
  given, and `longitudinal_memory` multiplies it by `R` regimes (`units // R = n`). That is the worst
  case per regime. Fixed.
- **mi2:** plan 5.2 has the CL endpoint row (cap patched, tail gate). The tail gate is B 5.2 (ii),
  which has a lower bound (`0.4 alpha'`). So the conservative endpoint reference the smoke showed (null
  mean 3-4 times the exact redraw's) fails that gate instead of passing for the wrong reason.
- **Later change (1), CL `ABOVE_CAP_FORM`:** `_weight_cl.py` now owns its constant and both branches
  read the local name. It is exported, and the survival constant no longer governs CL. Shipping
  `"endpoint"` as the candidate until P0-C decides is what plan 2.2/2.4 and 5.2 prescribe, and P0-C
  runs before the PR merges (plan section 7), so the smoke is input to that decision, not a defect
  in this diff. See mi-b for what the switch still lacks.
- **mi3:** `censoring_steps` (record and `_Initial`) and `step_runs` are required fields. No
  `is None`, `is not None` or `or ()` reader is left in `src` or `tests`. The survival family now
  always builds `cumulative[arm]`.
- **mi4:** validation-methods says that the joint and censoring rows' eligibility and floored share
  read the arm and who was censored, and why a label-free rule needs `S_c(tau-)` on rows censored
  before `tau`. Declared.
- **mi5:** the mutation test exec's `joint_form` with `g = np.zeros(n)` (it first asserts the shipped
  line occurs exactly once). `_ipcw_candidates` resolves `joint_form` as a module global, so the patch
  reaches it. The test asserts row 0's sd of z above 1.2 (shipped 0.99). Row 3 is not asserted
  because the mutant leaves it at 1.00, as the comment says. Fixed.
- **n1:** the `inverse_weight_calibration` Raises section, the `_weight_refusals` module and
  function docstrings and the scope-and-refusals row now match the routing. Fixed, apart from nit
  n1 below.
- **Docs, factual check:** the validation-methods band derivation matches `_balance_time_ipcw.py`
  (centre, both variances, the 5% rule, the family). The family table matches the member names, the
  references and the omission texts. Roadmap, user guide and family pages say "unit-tested only,
  study pending" and claim no size.
- **Later change (2), family reports without `weight_calibration`:** acceptable as documented, with
  minor mi-a. Plan C 2.2, 2.4 and 2.5 name the family as X130 Part D's (`cs_propensity_report`,
  `cl_propensity_report`, `atmle_nuisance_report`). Those are the inputs of `learners()`'
  calibration check, not what `nuisance_models()` returns. 2.1's "the mediation calibration family
  of `nuisance_models()`" with "its pseudo-regression slopes" also describes the check's family: the
  pseudo slopes have never been in `nuisance_models()`. The implementation matches that intent, and
  so does section 1's "covered". For CS, CL and ATMLE, `nuisance_models()` returns its own report
  type with no slope family, so no Bonferroni divergence arises. Part B's finding 6 differs: there
  the longitudinal report already carried the reading and only its summary was silent. Here nothing
  is lost, but one surface is still silent (mi-a). Plan 2.1's wording should be amended in the next
  plan revision ("the calibration check's family, X130 Part D").

## Findings

### mi-a (minor): a mediation fit's `nuisance_models()` is silent about the members and its frame error says "none was built"

- **Where:** `src/cleverly/assessment.py:4224-4227` (returns `mediation_nuisance_report` with
  `weight_calibration=None` and `weight_calibration_omission=None`), `validation/nuisance.py:741-745`,
  `_nuisance_summary.py:339`.
- **State (probe, `fit_mediation_natural`):** `nuisance_models().weight_calibration_frame()` raises
  "this fit has no inverse-weight reading: none was built", and `summary()` has no line about
  inverse weights. Meanwhile `inverse_weight_calibration(result)` returns four members in a family
  of 10, against the report's `_family_size` of 3. The user guide's
  "Read an inverse-weight finding" sends a reader to `nuisance.weight_calibration_frame()`. On a
  mediation fit that call fails with a reason that is false, because the reading exists.
- **Fix:** set `weight_calibration_omission` on the mediation report (in `assessment.py`'s
  mediation branch) to a pointer: "read by `inverse_weight_calibration(result)` and the calibration
  check of `diagnostics.learners()`, in one family with the pseudo-regression slopes". The summary
  and the frame error then name the surface. Add one line to that user-guide subsection naming the
  families whose reading lives there. The CS, CL and ATMLE report types have no such field and need
  nothing.

### mi-b (minor): the above-cap fallbacks P0-C may select are untested, and the endpoint note does not follow the switch

- **Where:** `src/cleverly/validation/_weight_cl.py:214-227, 414-417`;
  `_weight_survival.py:269-292, 487-488`; `IW_ENDPOINT` (`_weight_survival.py:64-68`).
- **State:** the CL module has no above-cap test. No test in `test_weight_calibration_cl.py`
  reaches `endpoint_redraw`. Neither module tests the `"chi_square"` or `"no_p_value"` branches.
  Both modules append `IW_ENDPOINT` whenever `omega is None`, whatever `ABOVE_CAP_FORM` says. So once
  P0-C sets either constant to a fallback, the reading prints "redraw each run's censorings as a
  Poisson process", which is false, beside a chi-square or blank p-value. `IW_ENDPOINT` also says
  the approximation's size is one "the docs report"; no page reports it yet.
- **Fix:** gate the note on `ABOVE_CAP_FORM == "endpoint"`, and add a matching sentence for
  `chi_square` and for numbers only. Add a CL twin of
  `test_above_the_cap_the_member_uses_the_endpoint_redraw` (replace `omega=None` on one regime's
  `StepRuns`), parametrized over the three forms on both modules (assert `reference` and the note).
  After P0-C, put the measured size in validation-methods, or say there that it is pending, so the
  note's claim holds.

### mi-c (minor): the CL endpoint smoke is not in the progress log

- **Where:** `rows/X132/progress.md` (last entry is the review C remediation).
- **State:** the smoke behind later change (1) is recorded nowhere in the row: the law, the cap,
  the counts, and the null mean 3-4 times the exact redraw's. P0-C's CL endpoint row and its fallback
  choice will rest on it.
- **Fix:** add a progress entry with the smoke's law, `n`, replicates and both means. If the
  failure stands, record that P0-C should expect the CL fallback.

### n1 (nit): the new `_learner_assessment` comment misplaces the cache

- **Where:** `src/cleverly/validation/_learner_assessment.py:974-975`: "A family fit's members are
  read from its family report, which caches its inverse-weight reading".
- **State:** the reading comes from `family_weight_reading(result)` and is cached on the fit
  (`diagnostics.family_weight_calibration`). The family report carries none, as validation-methods
  says.
- **Fix:** "A family fit's members are read by `family_weight_reading`, cached on the fit."

## Remediation (2026-12-06, tmle 07438ce9)

| finding | fix |
| --- | --- |
| mi-a | `MEDIATION_WEIGHTS` set as the mediation report's `weight_calibration_omission`; the frame error and the summary's details name `inverse_weight_calibration(result)` and the learners check; user guide "Read an inverse-weight finding" names the families whose reading lives there. Test in `test_a_mediation_fit_reads_its_members_in_the_calibration_family`. |
| mi-b | `above_cap_note(form)` in `_weight_survival.py`, with `IW_ABOVE_CAP_CHI_SQUARE` and `IW_ABOVE_CAP_NUMBERS`; both modules print the note of their own form. `IW_ENDPOINT` now says its size is pending its study. Parametrized tests over the three forms on both modules (reference, missing p-value, note). The measured size goes into validation-methods after P0-C. |
| mi-c | progress.md entry for the CL endpoint smoke. |
| n1 | comment fixed. |

No major, so no further repeat review.
