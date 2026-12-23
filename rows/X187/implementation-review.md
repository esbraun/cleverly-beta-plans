**Verdict: merge after fixes.** The fixes are local; no second review is needed.

Diff `bd9cb302...b1ee6ce86`, against plan rev 3 (part A).
Counts: 0 blockers, 1 major, 3 minors, 1 nit.

## Verified, no finding

- **Plan conformance.** Every section 4 edit is built, and no source file outside it changed. Test gaps: findings 2 and 4.
- **Traces.** Clustered ATT and ATC, tuple treatment and named regime all pass the resolved *code* from
  `tmle.py:9057` to `_conditional_centring`. An unkeyed direct fit on 0/1, 1/2, -1/0 and (0,0)/(1,1), each arm as
  reference, printed the right arms for `ate`, `att`, `atc`, `ey0`, `ey1` and `par`.
- **`_fill`.** Key `None`, PAR and PAF, and stratum are right. The 0/1 text is unchanged: keys hold `arm_label` output,
  so `str(key.value)` is the string that `_arm_text` returned.
- **`arm_code`.** bool, `np.bool_`, int, `np.int64`, `np.float32`, datetime, tuple and ordered categorical resolve. NaN, `NaT`, `None`,
  `"10"` on 10, a `datetime64` and a list for a tuple raise `DataError`. `pd.NA` raises `TypeError` and a longer array
  `ValueError`; the replaced loops compared with `==` in the same way.
- **No longitudinal number moves.** No longitudinal module calls `treatment_arms`, `_reference_arm`,
  `_conditional_centring`, `arm_code` or `_resolve_arm_code`. `_support.py:916` calls `treatment_arms` for a `CausalData` only.
- **Mutations.** The new module passes (61). Swapped ATT and ATC masses fail 10 tests, the old label-as-code `_fill`
  fails 2, and a broken `_level_arm_code` fails 1. One mutant survives: finding 2.
- **Shared test edits.** Both are needed and drop no assertion on real behaviour. The merged stand-in in
  `test_effective_clusters.py` loses nothing, because the code reads only `has_arms`.
- **Docs-waivers.** All six reasons are true of their pages. `data-design.md:91-95` describes the effective count
  in general terms that still hold. `docs_impact` passes with the draft body.
- **Project rules.** `ruff check` passes on `src` and the three changed test files, and `ruff format --check` on `src`, the new
  module and two of the changed doc paths. No syntax specific to one of Python 3.11 to 3.13.

## Findings

### 1. Major: `arm_effects=` still matches a label or a code

`src/cleverly/validation/outcome_processes.py:115-119` keeps the rule this row removes (`if level == arm or code == arm`, then
`matches[0]`). The documentation says the mapping is by arm label (`validation-methods.md:4796`). The code predates the
branch, but plan scope item 1 covers "the readers that took a label or a code", the PR body says that how the arms are
written "no longer changes a result", and the new architecture rule says "never accept either one for the other".

`refute(result, tests=("simulated_outcome",), simulated_outcome=BernoulliAdjustmentOutcome(arm_effects=...))` on one ATE sample:

| levels | `arm_effects` | result |
| --- | --- | --- |
| 0, 1 | `{0: 0, 1: .5}` | runs, declared effect .10200 |
| -1, 0 | `{-1: 0, 0: .5}` | `CapabilityError: arm_effects gives no effect for the declared arm(s) [0.0]`, although it names both arms |
| 10, 20 | `{0: 0, 1: .5}` | runs: codes accepted as labels |

`arm_term` also raises on 0, .5, 1 with a full mapping. A complete mapping written in labels never gives a wrong effect:
a collision leaves an arm without an effect, and the call raises. So this is a false refusal, not a wrong number.

**Fix.** Match `level == arm` only. Test `arm_term` on -1/0 and 0/.5/1 (each label gets its own effect) and
on 10/20 with codes (raises). Add the operation to the PR body.

### 2. Minor: the unkeyed branch of `_fill` has no test on levels that are not codes

`src/cleverly/estimators/_point_summary.py:220-226` was rewritten. The new summary test fits through `CausalStudy`, so it
always has a key. Swapping the two entries of `_UNKEYED_ARM` leaves all 61 tests of the new module passing. I did not
run other modules on that mutant. Plan test 10 also asks for -1/0/1, which the summary test omits.

**Fix.** Assert `_meaning` for `ate`, `ey1`, `ey0` and `par` on a direct `TMLE` fit on 1/2 and -1/0, with the upper arm as
reference. Add a three-arm -1/0/1 case to the keyed test.

### 3. Minor: the study sentence in the PR body is false as written

"Every registered study uses levels equal to their codes, or text levels on an unclustered fit."
`point_vector_categorical` (`tests/studies/canonical_vector_mtp.py:18`) is a point fit with treatment `(A1, A2)`,
so its levels are tuples. The conclusion holds: plan review 2 found no cluster in that study, so F4 does not reach it.

**Fix.** Write: "No registered study's number moves: each explicit `reference=` is a level equal to its code, or text on an
unclustered fit, and the one categorical vector point fit is unclustered."

### 4. Minor: the PAR and PAF branch without a key value is untested

`src/cleverly/validation/refute.py:3478-3482` now reads `config.reference_arm`. Plan test 11 asks for all three unkeyed
branches, with the upper arm as reference. The new test covers `_level_arm_code` alone, so restoring `arm_codes[0]`
fails nothing in the new module. `_contrast_codes` (`refute.py:3759-3763`) keeps that same fallback to arm 0 for a
missing `key.reference`. `CausalStudy` keys always carry both, so no such fit is reached today.

**Fix.** Test the PAR branch with a key whose value is `None` and the upper arm as reference. Give `_contrast_codes` the
fitted reference code, or drop its fallback.

### 5. Nit: garbled message on a continuous treatment

`src/cleverly/estimators/tmle.py:7856-7859` prefixes every `DataError` with `reference=`, so a direct `_reference_arm`
call on a continuous treatment says "reference=a is continuous and has no arms". A public `fit` refuses earlier with
a clear message.

## Pattern search: label and code confusion left in `src`

| place | state |
| --- | --- |
| `validation/outcome_processes.py:118` | wrong, finding 1 |
| `validation/refute.py:3759` | assumes arm 0 for a missing reference; not reached, finding 4 |

Label only, so right: `sensitivity/_parameters.py` (`_level_code`), `sensitivity/missingness.py` (`arm_gamma`),
`effect_modification.py` (`_resolve_pair`), `estimators/mediation.py` (`_codes`), `study.py`,
`sensitivity/_simulated_confounding_request.py`, and `CausalData.intermediate_code`. `effect * code(a)` reads the code by its documented definition.

## Not checked

The full suite, `mypy`, the `-W` docs build and Python versions other than the venv's were not run. The study sentence was checked by
reading and grep on top of the scans in the two plan reviews, not by running study builders.

## Remediation (`42408342d`)

| finding | answer |
| --- | --- |
| 1 | fixed: `arm_term` matches labels only, with a test on -1/0 and 10/20 |
| 2 | fixed: tests of keyless fits on 1/2 and text, and of -1/0/1 row meanings |
| 3 | fixed in the PR body |
| 4 | fixed: `_reference_code` serves PAR, PAF and `_contrast_codes`, and falls back to the fitted reference. Tested with the upper arm |
| 5 | left: no public path reaches it |

The 23 neighbouring test modules passed on the first commit (5,226 tests). After the fixes, the four modules they touch pass.
