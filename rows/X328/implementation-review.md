# X328 implementation review

**Verdict: merge after fixes.** 0 blockers, 2 majors, 6 minors, 0 nits.

Reviewed: `git diff 467d1647...d17551ff` against plan rev 6. No interval past a cap was found that still reads licensed.

## Verified, no finding

- **Caps equal the cells.** `test_each_cap_is_the_largest_of_its_cells` recomputes them for the 30 coverage rows, and the calibration modules do so for the 6 PIT rows. No cell gains a "per row" mismatch, apart from CF1 of the continuous-time study, which was already refused.
- **Unchanged rows.** `path_step`, `censored_pit_local`, `evalue_limit`, `msm_bound_limit` and the refuters carry no new axis. The cap sits at the `ovb_limit` call and not in `_sg_scope`, which `evalue_limit` shares. Each has a reason in the test's table.
- **Bound limits, exhaustive grid.** 18,720 combinations over the 13 capped `ovb_limit` rows (n at 1, 4 and 25 times `n_min`; 0 to 20 covariates; no, 5, 9, 60 and uncountable columns; width none, wide, unread; supported or not; a studied and an unstudied level and strength). `read_limits(...).licensed` equals the direct reading of the scope, the width and the support in every one.
- **Tilt, real fits.** In-sample and cross-fitted fits with a basis of degree 3 or 4 in the outcome or response model, a forest, a `ColumnTransformer`, a Super Learner, too many covariates, gamma 5 and .5 at 90%, `outcome_by_arm`, and `ey_obs`. `licensed` equals "no cause" for every reading of a fit with a studied row.
- **Who else calls `fitted_columns`.** Only `fit_configuration`. The two rows of X326 (`PLAIN_BOUND`, `PLUGIN_BOUND`) refuse missing data and have no intermediate, so the wider count changes no license that the plan does not name.
- **Mutations.** Eleven mutants of the library ran against the eight affected test modules. Nine fail: the tilt p^2/n cap dropped, the tilt d^2/n cap raised by 1%, O2's column cap, the learned-rule p^2/n cap raised by 1%, a cap added to `path_step`, the PIT cap raised, `without_columns` made to keep or always to drop the count, and the fallback learner lost. Two survive (finding 5).
- **Shared-test edits.** Each is needed. The control in `test_missingness_tilt_interval_registry.py` that asserted a license for 83 columns becomes the opposite assertion with its cause. `test_dropping_the_width_is_seen` drops the second cap and keeps its first claim. `tests/tiers.py` adds one module. No check is weakened.
- **Numbers in the docs.** Every covariate count per n and every cap (.002, .0045, .004, .0125, .0405, .025, .0245, .00225, .001125) recomputes. The .88, .90 and .03 agree with the plan's evidence.
- **Nuisance standard.** No learner class or name enters a verdict through this diff.
- **Tools.** `tests.docs_impact` passes with the PR body. Ruff check and format pass. `test_crowded_fits_registry.py` and `test_design_width.py`: 303 passed.

## Findings

### 1. Major. `fitted_columns` counts the intermediate variable in models that never read it

`src/cleverly/_design_width.py:493` and `:497`.

`_input_columns` counts Z as a covariate, which is right for the outcome model only. The engine fits the treatment model on `W`, and the response and intermediate models on `[A, W]` (`estimators/_nuisance.py:3498-3560`; `CausalData.missingness_design` says that Z stays out). The new code passes the count with Z to both added models. The existing line for the treatment model does the same, and matters only now, because no row with an intermediate had a column cap before.

With 2 covariates and main terms elsewhere (the last column of the intermediate model is the count of the same basis on the `[A, W]` design):

| model | basis | built | counted |
| --- | --- | ---: | ---: |
| treatment | degree 2 | 5 | 9 |
| treatment | degree 3 | 9 | 19 |
| intermediate | degree 2 | 7 | 12 |
| intermediate | degree 3 | 14 | 28 |

**Failing input.** The in-sample `ate` at a level of Z, n = 8,000, 2 covariates, treatment model of degree 3. The cap .0405 allows 18 columns and the model builds 9, but the fit counts 19 and its limits read descriptive, for "a model with more columns for this number of rows than studied". That is false. A degree-3 intermediate model (14 built, 28 counted) fails the same way. The error only withdraws licenses. It affects the `intermediate` and `intermediate+learned_rule` rows, and makes the documented meaning of d wrong there.

The model of a recorded treatment (`pi_a`) reads `W` alone and is counted with A too. No licensed row reaches that case.

**Fix.** Count these models without Z: subtract `bool(data.has_intermediate)` from the columns at both places, and use no treatment column for the recorded-treatment model. Add a test with an intermediate in which only the treatment model, and then only the intermediate model, has products, and assert the exact count. The present test asserts only `> narrow`, which the wrong count passes.

### 2. Major. The registry sentences still license any other learner

`src/cleverly/validation/_interpretation.py:3111` (`_sg_rows`), the sentence of `_lr_rows` above `:3467`, and `:3882` (`_tilt_rows`).

They say "Another learner in the Donsker classes is covered under the rate condition" or "Another nuisance learner is covered under the rate condition". Since this change a learner with more columns than the cap, or with columns that cannot be counted, is not covered. The added clause names the covariates only, so nothing in the sentence says so. X326's plain rows carry the exception (`:3625-3633`). The sentence is what a licensed reading prints, and is documented as the only interpretation text it may print.

**Fix.** Add to `_crowding`, for the rows with a column cap, a sentence such as X326's: a model with more columns than its rows allow, or whose columns cannot be counted, is not covered. Leave it out of `shift`, which has no such cap.

### 3. Minor. The public docstrings list the reasons and omit the new one

`src/cleverly/sensitivity/missingness.py:59-64` (module) and `:544-552` (`missingness_tilt`). Both enumerate what makes a tilted interval descriptive: gamma, level, `arm_gamma`, and the width of an in-sample outcome model. Neither names covariates or columns. **Fix:** one clause in each.

### 4. Minor. A crowding cause can be left out while the note claims every cause

`_crowding_fault` (`_interpretation.py:4540`) returns one cause, and a width hides the columns of every model, not only of the outcome model.

- Cross-fitted, 12 covariates at n = 3,000 and an uncountable outcome model: only the covariates are named.
- In sample, a wide outcome model and a response model of degree 4: only the outcome model is named. The docstring of `without_columns` speaks of the outcome model alone.

The reading is descriptive either way. A user who fixes the named cause then meets the next one. `_descriptive_tilt_notes` says "every cause that holds prints". **Fix:** return both causes, or state in the two docstrings that the first one stands for the rest.

### 5. Minor. The rule that a width hides the columns but not the covariates has no test

`StudiedTilts.causes` (`_interpretation.py:4509`). Replacing the expression by `self.crowding`, or by `self.crowding if self.width is None else None`, leaves all 790 tests of the eight modules passing. The first mutant prints two notes about the same outcome model, and the second drops the covariate cause. **Fix:** two assertions on `StudiedTilts(..., width="wide", crowding=...)`, one with `"columns"` and one with `"covariates"`.

### 6. Minor. The learned-rule page contradicts itself on learners

`docs/technical-reference/method-evidence/learned-rule-ovb-limits.md`, Limitations, the row "One law, size, strength and learner per cell": "Each row needs the cell's learners". The diff correctly removed that claim from the paragraph on the keyed axes of the same page and from `validation-methods.md`, because no axis keys a learner. **Fix:** remove "learners" from the row, and say that they must be within the column cap.

### 7. Minor. "A cross-fitted fit has no such limit" now misleads

`docs/technical-reference/validation-methods.md`, "The width", in the section on the limits of the bound. It is true of the in-sample width, but a cross-fitted fit now has the cap on d^2/n. **Fix:** add "but its row caps the columns too", with a link to the new section.

### 8. Minor. The clause for the optimal rule is hard to read

`_crowding(..., optimal=True)` ends "because the bias that the standard error leaves out grows with them, and the loss of the learned rule against the optimal one with it". **Fix:** "So does the loss of the learned rule against the optimal one." as a sentence of its own.

## Remediation

All eight are fixed in cleverly-tmle `8978dd6f`.

| finding | fix |
| --- | --- |
| 1 | Only the outcome model counts the intermediate, and the model of a recorded treatment counts no treatment column. The test asserts exact counts |
| 2 | `_crowding` says that a model past the column cap, or one that cannot be counted, is not covered. The dose row says that its columns are not counted. A test reads both |
| 3 | Both docstrings name the cause |
| 4 | The docstring of the notes says which cause stands for the rest |
| 5 | `test_a_width_hides_the_columns_and_not_the_covariates` |
| 6, 7, 8 | Text corrected |

The 15 affected test modules pass (9,080 tests), and mypy, ruff and the documentation checks are clean.

## Repeat review of the fixes

2026-12-25. Read: cleverly-tmle `d17551ff..8978dd6f`, plan rev 7 against rev 6, `rows/X344/`, `pit-basis.csv`.

**Verdict: accept. 0 blockers, 0 majors, 4 minors, 1 nit.** All eight findings of this file and all six of the plan review are closed, except that the change to X341 is only asked for.

### Verified, no finding

- **The count.** 288 real in-sample `TMLE` fits (3 covariates; 2 and 3 arms; with and without an intermediate, missing outcomes, missing treatments and `outcome_by_arm`; degree 1, 2 or 3 in one learner at a time) with the design of every logistic fit captured. `fitted_columns` equals the largest number of distinct columns beside the treatment's in all 288. The square of a binary intermediate in the outcome model counts although it repeats the column: that is older than this diff and errs on the safe side. The engine refuses an intermediate with a missing treatment (the other 96).
- **Nothing else moved.** Old and new count on data without an intermediate, 2 to 4 arms, 7,200 learner settings, half with a declared mechanism: equal, except 474 with a missing treatment, all lower. Those are the recorded-treatment fix.
- **The new tests can fail.** Seven mutants, each killed: Z counted again; the recorded-treatment model given a treatment column; the intermediate or the response model given none; `causes` returning `crowding` always, or never beside a width; the dose row said to be counted. The two modules pass unmutated (308).
- **Sentences.** Every row with a column cap from this change says that a model past it, or one that cannot be counted, is not covered. The dose row and the six global calibration readings say that they count no columns. The rates .15 and .18 of 387 fits match `pit-basis.csv`.
- **The stopping rule and its table agree.** From the two drift files, 5 of the 39 ends at the column cap pass 2 errors: the four at .274 that the plan names (.014 to .020 SE, 2.8 to 4.5 errors) and `ey_regime`, lower, at .0305 (.006, 2.1). None is near .1 SE, so rule (a) as written passes every line, and the plan says that it was written after the fits.

### Leaving the column count of the calibration tests to X344

Acceptable. It is not a deferral to save study time. A cap at the cells' 3 columns takes the verdict from the default library, whose interaction model has 6 for 3 covariates, and a wider cap needs cells that no study has. `docs/architecture-invariants.md` ("Support labels do not track nuisance learners") also puts a learner failure in the row's limits as information and not in a gate. The fault is a false alarm on a correct model, it is disclosed, and no interval depends on it. Findings 1 and 2 make the disclosure reach the reader who needs it.

### Findings

1. **Minor. The row sentences do not state the rate.** `src/cleverly/validation/_interpretation.py:2465`. `_crowding_of_a_test` says that such a model "can fail this test". The 15% and 18% are in `validation-methods.md` only, while the remediation of finding 2 in `plan-review.md` says that they are in the row sentences. **Fix:** for the two `censored_pit` rows add "in simulations with 45 columns at n = 2,000, 15% to 18% of correct fits failed". The `path_pit` rows were not run, so they keep the general clause.
2. **Minor. The combined report omits the caveat exactly on a rejection.** `src/cleverly/assessment.py:5125`, the survival nuisance row: a non-rejection prints "not rejected; see its scope_sentence and caveats", and a rejection prints "rejected". The new clause matters only on a rejection. **Fix:** "rejected; see its scope_sentence".
3. **Minor. The reason given for the calibration tests is wrong.** `docs/technical-reference/validation-methods.md:2267`, "Two kinds of row cap p^2/n and count no columns, because the count is defined for a treatment with arms". The calibration rows require a discrete treatment with 2 arms. **Fix:** "because the count is defined for the models of a point treatment with arms, and not for a dose or for the hazard models of a survival or longitudinal fit".
4. **Minor. X341 does not yet own the learned-rule and tilt rows.** `rows/X341/scope.md` still names the plain `ovb_limit` rows only; the plan says that its owner "was asked". **Fix:** add the two groups to that scope before X328 closes.
5. **Nit. Module docstring.** `src/cleverly/sensitivity/missingness.py:63`: "So does every row of a fit" includes gamma = 0, which is the estimate itself. The function's docstring says "every nonzero `gamma`". **Fix:** use the same words. In `plan.md`, "None of the probed fits stops the row" lacks a comma between two file links.

**Remediation.** All four minors and the nit are fixed, in cleverly-tmle `39071355` and in the scope of X341.
