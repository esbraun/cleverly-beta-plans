Verdict: **merge after fixes**. No blocker, major or minor finding is open. The two nits below are optional and need no further review.

# X132 Part A, implementation review 2

I reviewed `git diff ee73b3da 45a5f41b`, which also contains the notebook commits 9b283591..e4d12737, in a detached worktree at 45a5f41b. I checked it against plan rev 8 and the remediation table of review 1. Unchanged code was not re-reviewed.

Counts: **0 blocker, 0 major, 0 minor, 2 nit**.

## Review-1 findings

| finding | status | how I checked |
| --- | --- | --- |
| M1 | fixed | I re-ran the mutation on a hashed copy of `_weight_calibration.py`, replacing `test.tested and test.omission is None` with `test.omission in (None, IW_SELECTED, IW_IN_SAMPLE)`. Both `test_an_untested_member_is_never_a_finding[selected]` and `[in_sample]` fail at `not any(t.finding ...)`. I restored the file and the sha256 matched. The test also asserts that the same score as a tested member gives `passed is False`, so the data alone cannot be what keeps the member out. |
| M2 | fixed | I re-ran the mutation on a hashed copy of `_weight_refusals.py`, deleting the `parameter_axis == "effect_modification"` branch. `test_each_refusal_raises_with_its_record[point effect modification]` fails, and so does `test_a_projection_fit_is_refused_by_its_parameter_axis` (a real `fit_projection()`, family `"point"`). I restored the file and the sha256 matched. I confirmed the remediation's claim: `covariate_balance(fit_projection())` raises `CapabilityError` (no arm-weighted estimand) before any band is built, so there is no `band_note` to assert. |
| M3 | resolved in plan rev 8 | No code was needed. The study code has not been written yet. |
| m1 | fixed | I re-ran `null_form(lay, treatment, None)` at `_balance_bands.py:935`. `test_a_clustered_fit_passes_its_clusters_to_the_null_form` fails. Restored, sha256 OK. |
| m2 | fixed | I re-ran `np.random.default_rng(seed)` at `_balance_bands.py:980`. `test_the_shipped_draws_use_the_tagged_stream` fails. Restored, sha256 OK. |
| m3 | fixed | `test_assessment_guide_findings.py` passes (4 tests, under 1 s). On a hashed copy of the guide I changed `65.2` to `61.2`, and `[propensity[0]]` fails. Restored, sha256 OK. The module is in the ONCE tier, and `test_test_tiers.py` passes. |
| m4 | fixed | The wording matches what the code does. The anchor `#covariate-balance-and-its-null-bands` exists (`validation-methods.md:213`). |
| m5 | fixed | `assessment.py:4169-4171`. "A point TMLE report" is accurate, because `_with_weight_calibration` attaches the reading only to TMLE-family point fits and records the refusal text otherwise. |
| n1 | fixed (docs) | `validation-methods.md:747`. |
| n2 | fixed | `validation-methods.md:243`. |

Other checks:

- `test_weight_calibration.py` and `test_covariate_balance_bands.py`: 99 passed.
- The 19 pilot and twins tests of `test_documentation_runtime.py` (fast tier, `-k "pilot or twins"`) pass.
- Ruff check and format are clean on the changed files.

## Notebook readings

### Randomized pilot (`draw-check-reading`, summary at the top): honest, no finding

- **The flag is a chance imbalance.** `make_randomized_pilot` draws `offer = rng.random(n) < chance`, with chance set by risk group only, and `medication_burden` is unused by the law (`datasets/pilot.py:156-159`). So the reading that the flag is a chance imbalance and "does not mean the weights are wrong" is true of these data.
- **The band and level.** "Middle 98.8%" matches the band rank: B=3200, m=4 gives rank 20, which leaves 98.75% between the ends. "At most once in 20 pilots" is the Bonferroni bound of an exact randomization test under declared chances.
- **The numbers.** -0.112, 0.113, 0.0100 and 0.0125 are printed in the same section. The scoped-narration test passes. Dropping the stale `"0.8"` entry from `NARRATION_SOURCES` is accepted by the stale-entry check.
- **The probe.** Its 5 of 200 counts the largest gap over four covariates, so a family-level p of about 2.5% is consistent with a per-row p of 0.010.
- **The callback can fail.** `_check_draw` asserts that the only finding is `medication_burden`, that the other three lie inside their bands with p > 0.0125, that the reference is randomization and that there are 3,200 draws.
- **Mutation 1: band ignores the family.** I patched `band_rank(chosen, 1)`. The callback alone survived it, but the same test's stored-output reproduction gate failed on the moved band ends. A gate does catch it, so this is no finding.

### Twins (static-only, `balance` cell and reading): honest, no finding

- **What the reading says matches the printed output.** The printed output is "null bands at 99.9%, reference: normal_large" and "2 of 71 mother_birth_region = 0 residence_region = 0", from `balance.findings`.
  - 99.9% is 1 - 0.05/71.
  - "Below the 0.1 rule of thumb" is pinned by `after == 0`.
  - The regions are in the adjustment set (cell line 189).
  - The balance figure's PNG was regenerated.
- **`check_stored` can fail.** On a hashed copy of the notebook, I changed the stored line to "1 of 71 mother_birth_region = 0", and `test_every_static_only_notebook_keeps_its_pinned_outputs[twins-causal-inference]` fails (`twins_causal_inference.py:379`). Separately, I changed the reference to `randomization`, and it fails at :377. Restored, sha256 OK.
- **A limit of the design.** The twins page is static-only, so these assertions pin committed text and cannot see a library change that would move the flags. That is how static-only notebooks work, not something this row introduced.

## New findings

### n1 (nit): the pilot's "Medication burden belongs in the adjustment set" overstates

`docs/examples/randomized-pilot.ipynb`, `draw-check-reading`, "Two things follow."

- **State.** In these data medication burden is unused by the outcome law, so adjusting for it protects nothing here. It is in the set because the protocol lists it.
- **Smallest fix.** "Medication burden is in the adjustment set, as the protocol requires, so the outcome model can account for it."

### n2 (nit, pre-existing code, seen while testing the callbacks): `compute_bands` computes a `finding` array that nothing reads

`src/cleverly/sensitivity/_balance_bands.py:987-998`.

- **Failing input.** I changed `is_finding(..., family)` there to `is_finding(..., 4 * family)`. The pilot semantic test still passes.
- **Why.** `CovariateBalance.findings` uses `_is_finding` in `balance.py:350`, which compares the SMD with the band ends. The two rules agree by construction, so no result is wrong.
- **Smallest fix.** Drop the field, or have `findings` read it and add an assertion that it agrees with the band comparison.

## Scratch

All mutations ran on copies under `/tmp/claude-0/x132-ir2/`, and each restored file matched its recorded sha256. `git status` was clean afterwards. The worktree and scratch directory were removed at the end.
