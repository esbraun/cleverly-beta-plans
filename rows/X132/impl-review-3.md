Verdict: **merge after fixes**. One major (a stale results paragraph on the re-rendered evidence page) and four minors. None needs a change of design or a new measurement. The redraw reference itself is correct.

# X132 Part A, implementation review 3

I reviewed `git diff f903dcbae0..HEAD` (4a80645aa0, f75857f8bb, cab833f93f) on `claude/project-thread-nzzhpp`, against plan rev 13, the remediation tables of plan reviews 9 to 12, and `impl-notes-rev13.md`.

Counts: **0 blocker, 1 major, 4 minor, 4 nit**.

Tests run (targeted only):
- `test_weight_calibration.py` + `test_inverse_weight_calibration_design.py`: 114 passed, 2 skipped (P0 not run).
- `test_assessment_cache_budget.py`: 73 passed. This includes W1 on all SUBSET kinds with the reading in the sweep.
- `test_assessment_guide_findings.py` + `test_learner_assessment.py -k "calibration or guide or finding"`: 6 passed.
- `test_method_evidence.py -k calibration_slope`: 58 passed, 15 skipped.

All mutations ran in the worktree and were restored with `git checkout`. The sha256 of each file matched afterwards, and `git status` is clean.

## What holds

**The exact redraw reference** (`_weight_calibration.py:326-588`, `:1105-1128`):
- **p-value and ties.** `p = (1 + k)/(B + 1)`. `_exceedances` counts `W* >= W(1 - 1e-9)`, so a tie counts.
- **Finding rule.** The finding is the integer rule `20 m (1 + k) < B + 1`. `_INVERSE_ALPHA · CALIBRATION_FAMILY_ALPHA == 1` is asserted in 32(b).
- **Default B and cap.** The default is `B = max(2000, 400 m)`. `_IW_DRAW_CAP = 2·10^9` is a count of drawn indicators. Above the cap, B is reduced to `cap // work_rows` while that is at least `200 m`. Below that, the reading falls back to `chi_square_large`. For a binary fit at m = 4 the reduction starts at n = 5·10^5 and the fallback at n = 1.25·10^6, as the plan says.
- **Work count.** The work count sums the grouped rows of every member that draws. That includes untested in-sample and selected members, which also draw, as they printed chi-square p-values before.
- **Batching.** Batches are sized at 2^28 / (32 n). `rng.random((b, n))` consumes the stream row-major, so the p-values do not depend on the batch size.
- **Same statistic on draws and data.**
  - On independent rows, `_wald` uses the diagonal `Σ M_g² / v_g`. `_drawn_statistics` computes the same thing from `w/s` on the drawn rows minus the group weight. So the centring, the weights and the variance are identical.
  - The redraws draw from the same unclipped score the groups read.
  - 32(j) checks that both routes agree on the observed vector, and 32(a) checks the result against the 64-vector enumeration.
- **Seeding.**
  - `resolve_assessment_seed` runs only when `reference == "redraw" and work_rows > 0`, so neither chi-square reference and not the skip form resolves a seed or notes entropy (32(d), (e), (k)).
  - Streams are `SeedSequence([seed, IW_TAG, crc32(name)])`.
  - `nuisance_models()` stays argument-free. `learners()` reads the cached facade answer, and the counter in 32(c) shows one reading.
  - An unseeded fit's entry is pinned and a seeded fit's entry is evictable, as 32(c) shows. W1 recomputes bit for bit.
- **Family.** The family is fixed by a label-free pass before any statistic. `_family_size` reads `len(tested)`, which is decided before the statistics and so agrees with the family. A binary fit gives family 4.

**Mutations I ran.** Each one fails a test:
- the stream keyed by a constant in place of the name: `test_moments_variance_and_wald…[unclustered, weighted]` fail;
- `redraw_finding(..., 1)` in place of `family`: 32(b) fails;
- `family=1` passed from `members` to `member`: 32(e) fails, through the `200 m` fallback edge.

**The M1 seam.** `_observed_moment` is called only for the observed statistic. The study patches it through `laws.arm_one_mutation()` (`inverse_weight_calibration.py:623`), and the redraws stay shipped. 32(g) shows both sides: the mismatch is a finding with `k = 0`, and the same mutation in both the statistic and its draws is not a finding. The design test does the same on L0. M1 can show its target failure.

**The S1N cell and the P0-d gate.**
- `large_call()` patches the cap to 1 and the form to `"gated"`, so the chi-square p-value is read whichever form ships. `read_alone` asserts `chi_square_large`.
- `gate_reference` derives S1N's form from the fallback's 99% upper bound with the plan's edges (0.01875 and 0.04), and its test covers all three branches.
- `s1n_form` gives the plan's R values.

**Docs.**
- The validation-methods table rows (reference, cost and cap, large-call fallback, clustered, seed) match the code.
- The user guide's "p 0.0005 by 2,000 redraws" is pinned by `test_assessment_guide_findings.py`.
- The cross-fitting notebook's "by the chi-square reference" is correct, because that finding is on the team (clustered) fit (`tutorial_semantics/cross_fitting.py:386`).

## Declared deviations (impl-notes-rev13)

| # | judgement |
| --- | --- |
| 1 (32(k) stand-in) | **Accepted as a fit-free stand-in, but its 4-member half is tautological** (minor 3). A 3-arm fit with missingness is a real 4-member fit, so the plan's restated item can name it. |
| 2 (`_iw_draws` for `_iw_reference`) | **Accepted.** `LearnerCheck.values` holds floats, and the line names the reference. NaN draws do not tell `chi_square_clustered` from `chi_square_large` (nit 3). |
| 3 (`_LARGE_CALL_FORM="descriptive"`, rate None, `S1N_ADMISSION=None` until P0-d) | **Accepted on the merits.** "Descriptive, rate not yet measured, no finding" is the honest default before measurement, and the note says so. Three constants in two packages must move together, and nothing checks that they do (minor 2). |
| 4 (`PROVISIONAL` L2 0.2 against the fixed 0.18) | **Not acceptable as a silent leftover.** `DECLARED = dict(laws.PROVISIONAL)` feeds the declaration, so a declared run would use c = 0.2 against the plan's fixed c = 0.18 (minor 4). |
| 5 (`FLOORS = (10,)`) | **Accepted.** Rev 8's P0 fixed the floor at 10 (plan 2.2/2.3), and only P0-c and P0-d rerun. A second floor would be an unbudgeted redraw cost that answers a question already settled. Copying the `_f10` fields from the main reading is exact, because the main reading runs at `IW_FLOOR = 10`. |
| 6 (C4 split into C4, C4__cluster, C4__learned) | **Accepted.** The plan's C4 row names three readings on three fit sets (oracle redraw on S1's fits, clustered chi-square on S3's, learned redraw on F1's). Three READING cells encode that faithfully, and each reads a column its group records. The plan's C4 row should be restated as three cells. |

## Major

### M1: the calibration-slope-warning page's Result paragraph still quotes the K = 2 numbers and a claim that is now false

`docs/technical-reference/method-evidence/calibration-slope-warning.md:75-77`.

- **State.** cab833f93f re-rendered the generated table and the Measured values. `calibrated_strong__rule` is now 0.0256, with 99% interval 0.0217 to 0.0300. The hand-written Result paragraph still says: "The `calibrated_strong` rate, 0.0539, is the largest of the five positive cells. Its 99% interval, 0.0482 to 0.0600, contains the family level of 0.05. The rate of a finding on either tested model is therefore consistent with 0.05."
- **Why it is wrong now.** Both numbers are stale. The conclusion is now false: the interval excludes 0.05. At K = 4 the two slopes are held to 0.0125 each, so the rate of a slope finding is about half the family level, as expected. The 58 `test_method_evidence` checks pass because they compare only the generated blocks and the Measured values, not prose.
- **Fix.** "The `calibrated_strong` rate, 0.0256, is the largest of the five positive cells (99% interval 0.0217 to 0.0300). Each fit's family holds four tests, the two slopes and the two arms' inverse weights, so the two slopes share 0.025 of the 0.05 level. A slope-finding rate near 0.025 is what a rule that holds its level gives. The study bounds it at the type-I ceiling of 0.10." Also re-read line 22 and the Limitations rows for the same staleness. I found none.

## Minor

### m1: the descriptive large-call form has no witness that it suppresses a finding

`tests/unit/test_weight_calibration.py:1445` (32(e)), covering `_weight_calibration.py:1122`.

- **Failing mutation.** I replaced `gated = reference == "chi_square_clustered" or _LARGE_CALL_FORM == "gated"` with `gated = True`. All of `test_weight_calibration.py` and the design test still pass (114 passed).
- **Why.** 32(e) draws `d ~ Bernoulli(s)`, so its chi-square p-values are not small. "No finding under descriptive" and `finding == (p < 0.0125)` under gated both hold vacuously. This is the component that keeps the pre-P0 default honest, and CLAUDE.md asks for a nonzero witness.
- **Fix.** Run the descriptive and gated assertions of 32(e) on a miscalibrated score, for example `_member(d, s**0.5, ...)` or the `1 - s` score of `test_the_arm_one_denominator_is_its_own_score`. Assert `p < 0.0125`, then `not finding` under descriptive and `finding` under gated.

### m2: nothing ties the library's large-call constants to P0-d's admission

`src/cleverly/validation/_weight_calibration.py:99-103`; `tests/studies/inverse_weight_calibration.py:262`.

- **Scenario.** After P0-d, someone sets `S1N_ADMISSION = 0.05`, so the study declares the no-gate reading and the docs say the fallback does not hold 0.05. But `_LARGE_CALL_FORM` stays `"descriptive"`, and the library keeps printing chi-square p-values above the cap. Or the reverse: S1N is admitted as gated and registered as a grid row, while the shipped path stays descriptive and the grid validates a finding path that never fires. `_LARGE_CALL_RATE` can likewise stay `None` while the docs quote a rate. Impl note 3 records this as a manual step.
- **Fix.** Add a design-test assertion:
  - `S1N_ADMISSION is None` implies `iw._LARGE_CALL_FORM == "descriptive"` and `iw._LARGE_CALL_RATE is None`;
  - otherwise `iw._LARGE_CALL_FORM` equals `{"gated", "descriptive", "no_p_value"}` chosen by `s1n_form(S1N_ADMISSION)`, as `gate_reference` names it, and `_LARGE_CALL_RATE` is not None.

  Factor the form name out of `gate_reference` into a study function so both read one rule.

### m3: 32(k) does not test what the plan intended in two places

`tests/unit/test_weight_calibration.py:1603-1655`.

- **The 4-member half is tautological.** It compares `whole.family_size == bare.family_size`. In both modes `members` computes `family_size` from the same `statistics=False` pass (`_weight_calibration.py:1401-1402`), so the equality holds whatever the full pass does. `NuisanceDiagnostics._family_size` reads `len(weight_calibration.tested)` from the *full* tests, and that is the quantity the slope critical value uses. It also calls `iw.members` directly rather than `nuisance_diagnostics(..., _weight_reading=False)`.
- **The mutation control is inert.** `dropped = replace(skip, weight_calibration=None)` builds the mutated object inside the test. It is not a mutation of the code. The plan's control goes through the slope study's `read`, and no test exercises `read`. I reverted `read` to the full reading, and separately reverted `_overfit_gap_check` to `nuisance_diagnostics(result)` / `(refitted)`. Both survive the targeted suites. Only cost and entropy change, but that is what the skip form exists for.
- **Fix.**
  - In the 4-member half, assert `len(whole.tested) == len(bare.tested) == 4`, and `replace(report, weight_calibration=whole)._family_size == whole.family_size`.
  - Use a real 3-arm fit with missingness (the `multi_arm` builder with a response mechanism) through `nuisance_diagnostics(..., _weight_reading=False)`.
  - Replace the `dropped` lines with a monkeypatched `_with_weight_calibration` that drops the reading when `statistics=False`. Assert that `calibration_slope_warning.read(fit).tested` falls from 4 to 2 and `rule_covers` changes half-width (2.4977 to 2.2414).
  - Add one assertion that `_overfit_gap_check` makes no `_member_draws` call. A counter around a `learners(checks=("overfit_gap",))` call on a small in-sample fit is enough, if its refit is affordable in the fast tier. Otherwise patch `nuisance_diagnostics` in `_learner_assessment` and assert both calls pass `_weight_reading=False`.

### m4: `PROVISIONAL` still declares L2's c = 0.2 although rev 13 fixes c = 0.18

`tests/studies/_inverse_weight_laws.py` (`PROVISIONAL`), read by `DECLARED = dict(laws.PROVISIONAL)` (`inverse_weight_calibration.py:110`).

- **Scenario.** P0's remaining reruns (P0-c, P0-d) pass, someone clears `DECLARATION_PENDING`, and the declared run fits B3 at c = 0.2. B3's pass probability was set at P0-f's measured power at 0.18.
- **The note's reason.** "Changing it would move committed readings." But no declared reading is committed (the study is undeclared), and P0's own groups take c from their ladders and decisions.
- **Fix.** Set `L2_interaction` to 0.18 in `PROVISIONAL`, or better, in `DECLARED` from P0-f's recorded decision. Alternatively, add `"the L2 interaction is 0.2 against P0-f's 0.18"` to `DECLARATION_PENDING`, and have the design test assert `DECLARED["L2_interaction"] == 0.18` once pending is cleared.

## Nit

1. **Contradictions under `draws=0` and under the descriptive form give a finding** (`_weight_calibration.py:1124-1126`). Under `draws=0` a contradiction sets `p = 0` and `finding = eligible`, but the docs and docstring say `draws=0` gives "the statistics with no p-value". The descriptive large-call note says "with no finding", yet a contradiction is still a finding. A contradiction is a certain falsification, so the finding is defensible. Say so in the `draws=` docstring and in the large-call note ("no finding except a row the score rules out"), or keep `p` NaN under `draws=0`.
2. **The M1 control doubles the redraw cost of the study** (`inverse_weight_calibration.py:623`). `read_inverse_weight` runs the mutated `members` on every group with `inverse_weight=True`, but only F1's fits feed M1. That is about another 0.6 CPU-hours on top of the declared 9.3 of 12. It is within budget, but undeclared. Gate it on the group (`group.name == "L1_logit"`, or whichever F1 reads), or add the cost to plan section 6.
3. **The learner check's values cannot tell the two chi-square references apart.** `_iw_draws` is NaN under both `chi_square_clustered` and `chi_square_large` (`_learner_assessment.py:722`), and `_reference_words` prints "by the chi-square reference" for both. Print "by the chi-square reference above the redraw cap" for the large form, so the line says what the reading's note says.
4. **Public names outside `__all__`.** `default_draws`, `forced_seconds`, `redraw_finding`, `iw_large_note`, `IW_REDRAW` and `IW_CLUSTERED` are public names used by tests but missing from `__all__`, while `draw_plan` and `iw_stream` are listed. List them all, or prefix the helpers with `_`.

## Remediation

| finding | fix | needs re-review |
| --- | --- | --- |
| M1 | rewrite the Result paragraph at K = 4 | no (docs) |
| m1 | miscalibrated witness in 32(e) | no |
| m2 | design-test consistency assertion between `S1N_ADMISSION` and `_LARGE_CALL_FORM`/`_LARGE_CALL_RATE` | no |
| m3 | 32(k): real 4-member fit, `len(tested)` comparison, a real mutation through `read`, and an overfit-gap witness | no |
| m4 | L2 c = 0.18, or a pending reason and an assertion | no |
| deviations 1, 6 | restate 32(k) and the C4 row in the plan | plan only |

## Remediation (implementation, commit b3fbc97fc4)

| finding | action | commit |
| --- | --- | --- |
| M1 | Rewrote the Result paragraph of `calibration-slope-warning.md` at K = 4: rate 0.0256, 99% interval 0.0217 to 0.0300, the two slopes share 0.025 of the 0.05 level. Prose is not checked by the evidence tests, so the paragraph points to the Measured values rows (rate and upper endpoint), which are. No other stale 0.0539 or K = 2 claim about this study was found in `docs/`. | b3fbc97fc4 |
| m1 | 32(e) adds a witness on the score `sqrt(s)`. It asserts a chi-square p-value below 0.0125, no finding under descriptive, and a finding under gated. Checked by mutation: `gated = True` now fails 32(e). | b3fbc97fc4 |
| m2 | `large_call_form(admission)` in the study is the single rule, and the pilot's `gate_reference` now calls it. A new design test asserts: with `S1N_ADMISSION is None`, the form is `"descriptive"` and the rate is `None`; otherwise `_LARGE_CALL_FORM` equals the admitted form and the rate is set. | b3fbc97fc4 |
| m3 | 32(k) now runs on a real binary fit (2 tested members) and a real 3-arm fit with missingness (4 members, family 9). It checks `len(tested)` on both readings, `_family_size == whole.family_size`, that the full reading draws and the skip form does not, and that no entropy is noted. The inert `dropped` lines are removed. A new design test runs `calibration_slope_warning.read` on a study fit: it asserts no draw, `tested == 4`, and z = 2.4977. A patched `_with_weight_calibration` that drops the skip reading gives `tested == 2`, z = 2.2414, and a changed `rule_covers`. A new learner-assessment test counts `_member_draws` under `learners(checks=("overfit_gap",))`. Checked by mutation: the full reading in `read` fails the design test, and the full reading in either `_overfit_gap_check` call (each line separately) fails the overfit-gap test. All restored. | b3fbc97fc4 |
| m4 | `PROVISIONAL["L2_interaction"]` set to 0.18, with the law-table docstring and the design assertion updated. No seed changed. | b3fbc97fc4 |
| nit 1 | Kept the finding, because a contradicting row is a certain falsification. Documented in the `draws=` docstring of `inverse_weight_calibration`, in the large-call note ("no finding except a row the score rules out"), and in the validation-methods row. | b3fbc97fc4 |
| nit 2 | `read_inverse_weight(result, *, mutation)`. `key_record` passes `mutation=group.name == CELLS["M1"].group` (L0_logit, F1's group, which pilot P0-h's `fit-L0-logit` reuses). Other groups record `iw_mut_any` as NaN. A design test asserts this. | b3fbc97fc4 |
| nit 3 | `WEIGHT_BY["chi_square_large"]` now reads "by the chi-square reference above the redraw cap". The learner check's line reads `WEIGHT_BY`, and its measured text and the nuisance-learners row name both chi-square cases. | b3fbc97fc4 |
| nit 4 | `__all__` of `_weight_calibration.py` now lists every public name: the reviewer's six, plus `members`, `IW_NO_TREATMENT`, `IW_DRTMLE`, `IW_CLIPPED` and `IW_WEIGHTED`. | b3fbc97fc4 |
| deviations 1, 6 | Plan-only: restate 32(k) and the C4 row. Not edited (plans repo). | n/a |

Tests:
- `test_weight_calibration`, the design test, `test_learner_assessment`, `test_assessment_guide_findings`, `test_covariate_balance_bands`, `test_study_provenance` and `test_calibration_slope_rule`: 453 passed, 2 skipped.
- `test_assessment_cache_budget`: 73 passed.
- `test_method_evidence -k "inverse or slope or weight_calib"`: 58 passed, 15 skipped.
- `test_documentation_prose`, `test_docs_map` and `test_test_tiers`: 42 passed.
- ruff format and check over the tree: clean.
- mypy on the changed src files: clean.
- `docs_impact --worktree`: PASS with the existing waivers.
