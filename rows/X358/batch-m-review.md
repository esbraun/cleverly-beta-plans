# Independent review of batch M

**Verdict — Changes required.** The six repairs address the reported examples, but the batch does not satisfy the revised plan’s preservation and correctness requirements.

| Severity | Count |
|---|---:|
| Blocker | 3 |
| Major | 6 |
| Minor | 2 |
| **Total** | **11** |

I reviewed `ecfaa552..eafb35a9`, excluding `tests/canonical`, against the revised batch plan and all six scopes. I verified both worktree revisions and the Python import locations when comparing implementations.

The most consequential findings are a wrong balance calculation on an admitted weighted fit, a collision that silently removes a fitted policy, and an incomplete preview parity gate.

Some findings expose existing defects through the newly repaired paths. I distinguish those from regressions introduced by this batch.

---

## Findings

### 1. Blocker — X367, X370 — A zero-weight categorical cell changes the mixed-node balance ratio

**Locations**

- `src/cleverly/validation/_learner_longitudinal.py:762–772, 796–802, 1483`
- `src/cleverly/validation/_weight_longitudinal.py:1497–1503`
- `src/cleverly/interventions/joint_density.py:501–503`
- `src/cleverly/longitudinal/sequential.py:3546–3575`

**Failing input.** A cross-fitted LTMLE or SDR with a categorical modified policy followed by a fitted joint policy shifting a dose by 0.1. The second visit contains a categorical component `B` and dose `D`. Give every row with `B == 0` weight zero.

I reproduced this with 180 rows, three folds, eight density bins, and both two and three observed categories.

**Evidence.** The fitted joint density constructs its cell vocabulary from rows at risk. `_mixed_factor` reconstructs that vocabulary from rows at risk **with positive weight**. Those populations need not contain the same cells.

With two categories, the mechanism retained two probability columns. The diagnostic saw one category and treated its probability as one.

| First three positive-weight rows | Balance ratio | Fitted node ratio |
|---|---:|---:|
| 1 | 1.02941746 | 1.02944646 |
| 2 | 0.87329372 | 0.87333684 |
| 3 | 1.22086286 | 1.22090327 |

Both estimators produced these discrepancies. The fitted probabilities for the positive-weight category were close to one, but were unequal to one. The diagnostic silently dropped that factor.

With three categories, both `balance_components` and `longitudinal_members` stopped with:

```text
AssertionError: mixed node 2: 2 observed cells but 3 fitted cell probabilities
```

This is an existing defect in the shared factor reader. It directly invalidates the newly available fitted-policy balance on these inputs and prevents the promised mixed-cell calibration checks.

**Confidence:** High. Reproduced on both estimators.

**Smallest fix.** Recover the cell vocabulary and column order from the same population used by the fitted joint density, preferably retaining the fitted encoding. Apply positive-weight and risk restrictions when forming moments. Test a cell represented exclusively by zero-weight rows with two and three observed cells.

---

### 2. Blocker — X367 — Distinct declarations can collapse into one policy and one balance row

**Locations**

- `src/cleverly/longitudinal/regimen.py:1590–1593, 2622–2635`
- `src/cleverly/validation/_learner_longitudinal.py:1413–1425`
- `src/cleverly/longitudinal/sequential.py:3563–3575`

**Failing input.** Declare two regimens:

- `x`, with a fitted policy returning `Shift(0.1, cap=None)`.
- `x, fold average`, with an ordinary `Shift(-0.4, cap=None)`.

Use the same continuous treatment node, three folds and otherwise valid data.

**Evidence.** Declaration validation accepts the distinct labels. Resolution then appends `", fold average"` to the first, giving the two plans the same final label.

I obtained the following on both LTMLE and SDR.

| Declaration order | Resolved plans | Reported estimates | Balance rows | Reported mean dose change |
|---|---:|---:|---:|---:|
| Fitted, ordinary | 2 | 1 | 1 | −0.4 |
| Ordinary, fitted | 2 | 1 | 1 | +0.1 |

The recipe retains both plans. The dictionary at line 1413 keeps the last one. The mechanism and estimate dictionaries also use the colliding label.

The collision predates this repair. The new diagnostic now silently reports the surviving plan on an input for which the user requested two. The claim that every fitted policy gets its own balance calculation is therefore false.

**Confidence:** High. Reproduced in both declaration orders on both estimators.

**Smallest fix.** Check uniqueness of final parameter labels, including the fold-average suffix, before fitting any tuner or learner. Share the check with preview. Reject a collision explicitly. Add a test with both declaration orders.

---

### 3. Blocker — X375 — The changed preview gate passes despite an unlisted deferred refusal

**Locations**

- `src/cleverly/longitudinal/estimator.py:9435–9443, 9812–9846`
- `src/cleverly/longitudinal/regimen.py:1553–1558, 1599–1602, 1770–1813`
- `tests/unit/test_planned_fits_parity.py:378–382, 523–545, 705–723, 734–744`

**Failing input.** A two-visit regimen with a `Shift` capped by `DoseQuantile(0.9)`, `target="population"`, at a categorical first treatment, followed by an ordinary continuous shift.

**Evidence.** At the reviewed revision:

- `_planned_fits` returned a plan.
- Its `unpreviewed` list contained neither `_resolve_tuned_plan` nor `_tuner_source`.
- `fit` raised `CapabilityError` because the first treatment was not a continuous dose.

`plan_tuned_fits` skips `_tuner_source` for finite-dimensional tuners. Actual resolution calls it for every tuned node.

There is an important distinction in the pinned-list change. `_resolve_tuned_plan` no longer directly raises the two declaration refusals moved into `_check_tuned_declarations`. Removing it from a list of **directly refusing functions** is justified. That change does not establish preview parity for the checks reached through it.

The profiler fixtures exercise a learner-backed boundary or a fitted callback. They do not establish coverage of this finite-dimensional path. The gate can pass while `PlannedFits.unpreviewed` omits an actual refusal.

**Confidence:** High. Reproduced against both worktrees and traced the profiler.

**Smallest fix.** Validate tuner sources for every tuned map during declaration preflight, including finite-dimensional caps. Extend the parity fixtures with a finite-dimensional cap and an invalid treatment node. Keep the profiler’s exact-set assertions.

---

### 4. Major — X375 — The new declaration pass changes earlier refusal precedence

**Locations**

- `src/cleverly/longitudinal/regimen.py:1423–1452, 1497–1504, 1599–1602`
- `src/cleverly/longitudinal/estimator.py:9430–9454, 12337–12369`
- `tests/unit/test_fitted_policy.py:955–989`

**Failing inputs and evidence.** I compared identical inputs on the two revisions.

| Input | `ecfaa552` fit | `eafb35a9` fit |
|---|---|---|
| Positive weights, first regimen tunes a categorical treatment, later population tuner reads the outcome | Invalid treatment node | Outcome-reading tuner |
| Zero-weight fold, fold-average cap on a categorical treatment | `CapabilityError`, invalid treatment node | `DataError`, zero fold weight |
| Zero-weight fold, valid fold-average dose cap and `n_bootstrap=5` | `CapabilityError`, bootstrap composition | `DataError`, zero fold weight |

The first example is particularly important. It contains no fold-average target and no zero-weight fold. The batch changes a refusal outside the defect being repaired.

The new declaration pass finishes target consistency, outcome access and one-fold checks across all regimens. It leaves source validity and composition refusals later. Consequently it implements only part of the plan’s declaration-first requirement.

The added tests establish priority for the two selected later-declaration failures. They do not cover earlier source and composition failures.

**Confidence:** High. Direct base/head comparison.

**Smallest fix.** Organize the checks into a shared, ordered preflight that includes tuner-source validity and applicable composition refusals before checking validation mass. Preserve existing order among independent failures. Where the requirement to refuse before callbacks conflicts with a previous callback-dependent error, define and test that exception explicitly.

---

### 5. Major — X375 — Positive subnormal input weights can trigger the zero-mass refusal

**Locations**

- `src/cleverly/data/validate.py:622–632`
- `src/cleverly/learners/crossfit.py:536–545`
- `src/cleverly/estimators/_tuned_policies.py:887–893`
- `src/cleverly/longitudinal/regimen.py:1451–1452`
- `tests/unit/test_fitted_policy.py:907–952`

**Failing input.** Use 180 rows, `owner = arange(180) % 3`, and a fold-average tuned cap. Give every row in fold 1 weight `np.nextafter(0., 1.)`. Give the other rows weight 4.

**Evidence.** All three previews raised the new zero-weight `DataError`. Changing the other weights from 4 to 1 made all three previews return.

The reason is normalization in `check_weights`:

```python
arr * (n / total)
```

In the first case the multiplier is 0.375. Every positive subnormal in fold 1 rounds to zero. The fold’s original total is positive.

The new `bincount` itself uses an exact zero comparison and handles representable positive subnormals correctly. The information has already disappeared when it receives the weights.

This normalization behavior predates the batch. The new refusal describes the original fold as weightless, which fails the acceptance condition for positive subnormal weights.

**Confidence:** High. Reproduced on TMLE, LTMLE and SDR.

**Smallest fix.** Preserve the original positive-mass information through validation and address normalization underflow explicitly. A check using the original support alone would still leave an undefined numerical weighted mean downstream. Use a numerically adequate within-fold normalization or give a distinct numerical-range refusal if that cannot be represented. Add tests on both sides of the underflow boundary.

---

### 6. Major — X358 — The record allowance is not an upper bound for the actual bootstrap design

**Locations**

- `src/cleverly/inference/bootstrap.py:735–745, 793–800, 827–844, 994–1051`
- `src/cleverly/estimators/_memory.py:879–889`
- `src/cleverly/longitudinal/_memory_guard.py:2119–2128`
- `tests/unit/test_point_memory_guard.py:1611–1623`
- `tests/unit/test_longitudinal_memory_guard.py:2444–2458`

**Failing input.** A cluster bootstrap with 10,000 singleton clusters, 500 draws and two short coefficient keys.

**Evidence.** I measured the real `_bootstrap_design` and `_run_draws` with freshly allocated names and float pairs, without learner costs, on Python 3.13.

| Draws | Coefficients | Design | Measured peak, bytes | New record allowance, bytes |
|---:|---:|---|---:|---:|
| 2,500 | 2 | IID | 3,382,052 | 4,395,000 |
| 2,500 | 16 or more, example with 64 | IID | 45,108,772 | 61,415,000 |
| 500 | 2, each name extended by 4,096 characters | IID | 4,763,080 | 4,975,000 |
| 500 | 2 | 10,000 clusters | 2,906,540 | 879,000 |

The clustered design’s retained `members` tuple and its arrays alone occupied **1,280,040 bytes**, measured with `sys.getsizeof`. This exceeds even the record allowance multiplied by 1.35, before counting any seed, draw, dictionary, pair or output array.

The allowance scales with replicates and coefficients. The retained cluster-member arrays scale with the number of rows and clusters independently.

Small IID bootstraps also have fixed overhead. For five draws and one coefficient, the isolated peak was 10,983 bytes against 6,955 before margin.

For a warmed real point fit using the new test’s 120-row counting-learner fixture, I measured:

| Bootstrap draws | Forecast including margin | Traced peak |
|---:|---:|---:|
| 5 | 71,982 | 315,501 |
| 100 | 298,728 | 572,102 |

There is existing whole-fit overhead beyond the record issue. These measurements do not attribute all of that shortfall to the new term. They rule out treating the resulting forecast as a general peak bound.

**Confidence:** High for the measured objects and Python 3.13. The whole-fit consequence varies by design and other workspace allowances.

**Smallest fix.** Account for the fixed design overhead and cluster-member storage separately from the per-replicate term. Check whether any existing workspace term already covers those same live allocations before adding them. Keep the separate terms for worker concurrency and parent records.

---

### 7. Major — X358 — The memory tests cannot establish that the chosen allowance is correctly sized

**Locations**

- `tests/unit/test_point_memory_guard.py:1614–1634`
- `tests/unit/test_longitudinal_memory_guard.py:2445–2466`
- `src/cleverly/inference/bootstrap.py:793–800`

**Failing input.** Any actual record layout whose size exceeds the chosen constants, including the clustered example above. A greatly inflated forecast is another counterexample.

**Evidence.** Both minimum-increase assertions use:

```python
10 * (1024 + 320 * width)
```

These are the same constants used by the production helper. The tests establish that the increment is included and continues beyond worker saturation. They provide no independent evidence that it covers the objects.

The budget tests use the implementation’s own forecast as the acceptance boundary. A forecast doubled accidentally could still satisfy those assertions. Changing the synthetic width also leaves the original coefficient-name accounting in place.

I confirmed that excessive forecasts can change admission even at an ordinary numerical budget. With the point counting fixture, 20 draws, one 700,000-character term and a 16 MiB limit:

- Traced peak with the limit raised was 16,355,757 bytes.
- Forecast was 19,007,703 bytes.
- The 16 MiB fit raised `PointMemoryError`.

That example deliberately stresses the name length. The difference is consistent with applying the requested safety margin. It provides no evidence of a widespread new false refusal for ordinary term names.

**Confidence:** High for the test gap. Moderate for generalizing budget effects.

**Smallest fix.** Add an independent allocation check:

1. Warm the bootstrap machinery.
2. Build the real design and collect real outcomes using fresh coefficient strings, float pairs and dictionaries.
3. Measure retained and peak allocations independently with `tracemalloc`, including the cluster-member objects.
4. Compare the growth between two replicate counts beyond worker saturation against the forecast’s growth.
5. Test several coefficient widths, fresh Unicode and long names, and clustered designs. Run the check on Python 3.11–3.13.
6. Include a calibrated upper tolerance on representative ordinary cases to catch excessive charging.

A deliberately reduced or inflated production allowance must fail an independent check. The existing exact-budget tests should remain as enforcement tests.

---

### 8. Major — X367 — The balance reader accepts another fit’s recipe without checking its identity

**Locations**

- `src/cleverly/validation/_weight_longitudinal.py:702–709`
- `src/cleverly/validation/_learner_longitudinal.py:1412–1425`
- `src/cleverly/longitudinal/estimator.py:1730–1750, 1773–1797, 8928`

**Failing input.** Fit the same data and regimen label twice, with fitted shifts of 0.1 and 0.4. Replace the first repeat’s replay recipe with the second fit’s recipe, keeping its original mechanism and configuration.

**Evidence.** The original and modified first result produced:

| Result | Configuration fingerprint prefix | First two ratios | Mean mapped dose change |
|---|---|---|---:|
| First fit | `72c3aaa3` | 1.01491, 1.39230 | 0.1 |
| Second fit | `8e051e8c` | 1.59512, 1.12504 | 0.4 |
| First fit with second recipe | `72c3aaa3` | 1.01491, 1.39230 | 0.4 |

The third calculation silently combines the first fit’s ratios with the second fit’s assignments.

The result already records plan fingerprints that include dose targets. The reader never checks them. A missing label or missing carried target also reaches a silent `continue`.

I found no ordinary fitting path that spontaneously exchanges two results’ recipes. This finding concerns inconsistent replaced results and the unchecked assumptions of the newly shared reader. It is distinct from the genuine declaration collision in finding 2.

**Confidence:** High for replaced results. No evidence of cross-fit contamination in untouched results.

**Smallest fix.** Validate the recipe’s plan-label mapping and recorded fingerprints against the corresponding draw before using it. Refuse missing or inconsistent required maps and branch shapes explicitly. Keep the categorical skip and intentional absence of dose components.

---

### 9. Major — X371 — Reattaching an unstable survival bootstrap leaves stale attached intervals and a band

**Locations**

- `src/cleverly/survival/result.py:763–776`
- `tests/unit/test_continuous_survival_bootstrap.py:318–356`

**Failing input.** Begin with a result that has a successful bootstrap and simultaneous band. Make the same partial replacement used in the changed test:

```python
replace(in_sample, bootstrap=None, bootstrap_status=None)
```

Then attach outcomes with two failures out of 100, or all 100 failures.

**Evidence.** I reproduced the following:

| Failures | Recomputed interval withheld | Attached estimate bootstrap still present | Previous band still present |
|---:|---|---|---|
| 1 | No | Yes | Yes |
| 2 | Yes | Yes | Yes |
| 100 | Yes | Yes | Yes |

The unstable return replaces the raw bootstrap and status but leaves `estimates` and `bootstrap_band` untouched. The changed test checks the new raw marks and warning count. Its fixture already carries old summaries and a band, so it can pass while the two interval readers disagree about the current result.

Fresh unstable fits start without attached summaries and do behave correctly. The stale-state problem existed in the attachment helper before this change.

**Confidence:** High. Reproduced with real survival estimates and synthetic refit outcomes.

**Smallest fix.** Clear existing attached bootstrap summaries and the band on the unstable return. Test both a fresh result and a previously bootstrapped replacement, checking absence of attached intervals and the band as well as the raw marks and failure counts.

---

### 10. Minor — X370 — Two omission reasons are broader than the computation requires

**Locations**

- `src/cleverly/validation/_weight_longitudinal.py:142–144, 918–926, 1115–1127, 1690–1694`
- `tests/unit/test_weight_calibration_longitudinal.py:869–885`
- `docs/technical-reference/validation-methods.md:918–923`

**Failing inputs.**

1. A single continuous dose decision with no censoring or competing event.
2. A categorical modified policy followed by an exactly constant tilt whose stored level matrix is absent.

**Evidence.**

For the first input, both estimators reported that the cumulative treatment moment duplicates the arm member’s moment. The same report explicitly states that the treatment is a density ratio. There is no arm member to duplicate.

For the second, `_collect` checks the matrix before recognizing an identity tilt. `cumulative_rows` recognizes an exactly constant tilt before reading its matrix. Consequently an identity factor with no matrix can suppress an otherwise calculable categorical descriptive product.

Using the same kind of missing-matrix substitution as the added test, I obtained an empty cumulative member with `IW_NO_LEVELS`. The corresponding calculation with the identity tilt skipped produced five groups with nonzero moments.

The second case is a constructed missing-matrix condition. I did not establish that a normal current fit produces it.

For a held mixed visit, the actual control flow is sound. The `held` branch records `IW_HELD`, and line 912 skips the visit before cumulative blocking. Censoring at that visit remains eligible.

**Confidence:** High for the one-step text and control-flow mismatch. Moderate for the practical reachability of the identity-tilt case.

**Smallest fix.** Use a dose-specific one-step explanation. Recognize an exactly constant tilt before requiring its matrix, matching the cumulative calculation. Qualify the documentation’s missing-matrix statement to apply to factors whose calculation requires that matrix.

---

### 11. Minor — X376 — The refusal documentation omits conditions and precedence

**Locations**

- `src/cleverly/estimators/ctmle.py:3295–3297, 3327–3345`
- `docs/technical-reference/scope-and-refusals.md:116`
- `docs/technical-reference/collaborative-tmle.md:1422`
- `tests/unit/test_causal_study.py:2819–2828`

**Failing input.** The coincident-missingness example with cross-fitting enabled and two folds.

**Evidence.** The new refusal-table row describes the whole-sample failure as `invalid_declaration` without qualifying the earlier refusal for cross-fitted missing treatment. The changed test correctly expects `implementation_gap` in that case.

The collaborative reference also describes the requirement using `delta=`. The code actually requires `data.has_missing_outcome`. A declared observation indicator containing only observed outcomes does not enter this branch.

The private preflight docstring continues to describe only `ValueError`, despite the new explicit `CapabilityError` branch.

**Confidence:** High.

**Smallest fix.** State that the sample-level `invalid_declaration` applies when the missing-outcome model is needed and earlier composition checks admit the design. Explicitly retain the cross-fitted missing-treatment precedence and distinguish sample from training-complement failures in the docstring.

---

## Test review

### Existing assertions that became weaker

I found **no existing numerical equality, numerical tolerance, rejection assertion or warning-count assertion that was weakened**.

The reduction in pinned coverage is specific and identifiable:

| Location | Change | Assessment |
|---|---|---|
| `test_planned_fits_parity.py:705–723` | Removed `_resolve_tuned_plan` from the longitudinal expected deferred set | Affects LTMLE, SDR and the derived longitudinal fitted-policy fixture. Justified for the direct raises moved out of that function. Incomplete as a parity guarantee, as demonstrated in finding 3. |
| `longitudinal/estimator.py:9812–9828` | Removed the same function from `unpreviewed` construction | Consistent with the narrower direct-raise interpretation. Leaves an actual finite-dimensional tuner-source refusal unnamed. |

The three exact profiler assertions at `test_planned_fits_parity.py:741–744` remain intact.

The former `pytest.raises(ValueError)` in `test_causal_study.py` became a stronger specific exception and refusal comparison. `CapabilityError` subclasses `ValueError`. The new test distinguishes them correctly.

The categorical fitted-policy test preserves its old unequal-probability case and adds an equal-probability case. The survival failure loop preserves its previous cases and adds complete failure.

### New assertions that can pass with wrong behavior

These are additional evidence gaps, including the ones underlying the findings above.

| Test | What can still go wrong |
|---|---|
| `test_point_memory_guard.py:1614–1634` and `test_longitudinal_memory_guard.py:2445–2466` | Incorrect record sizes, excessive charging and omitted fixed storage. The minimum uses the proposed calibration, and the admission boundary comes from the same forecast. |
| `test_restricted_mean_estimand.py:1490–1512` | Every input gets the same draw perturbation and diagnostic flag. Wrong risk combinations can cancel in differences. The raw comparison reads the very same derived draws. The final comparisons check the original summary against itself or its serialized copy. There is no independent arithmetic witness for the difference or a mixed-mark witness. |
| `test_continuous_survival_bootstrap.py:321–356` | Old attached summaries and a band survive a new unstable result. |
| `test_fitted_policy.py:823–838, 889–902` | The new dose assertions use fully observed, positive-weight rows. They cannot catch the mixed-cell weighting failure, a mismatched recipe, or a label collision. |
| `test_fitted_policy.py:907–989` | The split is injected. It establishes behavior on that realized assignment, but does not establish generated cluster-split behavior, several empty folds, or preservation of original subnormal mass. |
| `test_outcome_adaptive_per_arm_extensions.py:1635–1637` | Finiteness alone permits changed estimates and intervals. My independent base/head comparison supplied stronger evidence for this fixture. |
| `test_bootstrap_intervals.py:885–898` | The ordinary cases exercise the fitted interval kind. A mutant applying flags only to the original method or level could evade these assertions. The sparse cases exercise the default percentile reader. |

The reflection test’s nonlinear square is a useful witness. Although reflection preserves the square of the dose, evaluating the square **after averaging the mapped doses** gives a different result for negative doses at intermediate probabilities. The assertion can therefore detect that mistake.

---

## What was sound

### X371 — Bootstrap interval marks

The primary implementation is well placed.

- `inference/results.py:2803–2825` captures the finished estimate-level flags, after the existing status and floor decisions.
- `inference/bootstrap.py:209–220` creates a replacement record and preserves the raw object.
- `inference/bootstrap.py:398–451` applies the marks to the insufficient-draw, withholding-reason, BCa and percentile returns.
- `longitudinal/estimator.py:11469–11480` extends the marks alongside the restricted draws.
- `survival/result.py:763–776` marks every unstable raw name, including names with no surviving draws.

The support decision is excluded from the saved flags. A new interval does not inherit evidence for a different method or confidence level.

I independently checked a shown and withheld point estimate together, both fitted interval kinds, recomputation at two significance levels, cross-method recomputation, both one-sided limits, standard errors, deep copying and in-memory joblib serialization. All agreed with the raw numerical calculation and retained the expected marks.

For a four-node survival result, I separately checked RMST, RMTL and their differences with independently perturbed risk draws, under percentile and BCa, after in-memory serialization. The marks survived. The largest difference between attached and recomputed endpoints was approximately `2.8e-17`, consistent with the separate matrix arithmetic.

The derived contrast path at `inference/results.py:2408–2486` constructs a fresh raw distribution and decides the derived estimate’s flags separately. Its existing treatment of boundary nodes, an input’s withholding, and the derived estimate’s own inference status is preserved. The transformed-scale and BCa curve calculations were not changed.

I found no new copying of support across interval kinds or ordinary names.

### X367 — Ordinary fitted-policy balance

The revised branch arithmetic at `validation/_learner_longitudinal.py:1427–1476` is correct for a consistent recipe and a correctly encoded mechanism.

- Deterministic fitted shifts read the stored assignments.
- Randomized policies average the evaluated functions with the row-specific probabilities.
- Stitched absent branches carry zero mass.
- The categorical skip is preserved.
- `balance_test` still applies observation weights and cluster codes on the risk mask.
- The result’s `mechanism` and `replay_recipe` properties both select the first repeat. They do not independently select different repeats.

The density route’s population-target tuner intentionally uses the full-sample map. The classifier’s training assignments can instead depend on fold-specific tuners. These must remain distinguished when interpreting the diagnostic. The documentation should make that distinction clear for population-tuned policies. I observed a population-tuned classifier example in which the full-sample and held-out mapped doses differed on eight rows.

The validation reader no longer reruns the fitted callback on an ordinary intact result.

### X370 — Cumulative calibration

`block_cumulative` correctly lets an actual missing factor supersede `IW_MTP` and preserves an earlier blocking reason.

For non-held visits:

- A continuous dose blocks the cumulative product.
- A mixed node with categorical cell members uses the mixed explanation.
- A classifier mixed node uses the density-ratio explanation.
- A categorical modified policy can retain descriptive moments.

Held treatment visits are skipped before the new block. The code continues to collect censoring masks separately. The change does not indiscriminately remove the other visit-level checks.

The new nonidentity categorical witness and the trap preventing `cumulative_rows` from running on an omitted product are useful tests.

### X375 — Ordinary fold-mass checks

For the prepared weights, `Folds._check_validation_mass` checks validation assignments directly, includes every fold through `minlength`, and reports every zero-mass index. There is no arbitrary positive tolerance, redraw or dropped fold.

Population-only targets skip this particular check. Repeated fold-average targets retain their earlier composition refusal. The existing restrictions on cross-fitted replicate-weight refits continue to apply. Linearized replicate variance does not turn every replicate column into a new realized validation split.

The remaining concerns are the demonstrated refusal-order changes and the normalization boundary.

### X376 — Per-arm outcome-adaptive C-TMLE

The shared sample refusal is correctly reused by listing and fitting. The split-only `ValueError` remains distinct.

I independently reconstructed the new admitted 600-row, two-fold fixture and ran both revisions. The three estimates `ate`, `ey0` and `ey1` had identical floating-point representations for:

- Point estimate.
- Plug-in standard error.
- Both plug-in interval endpoints.

The inference status and support label also agreed.

The existing cross-fitted missing-treatment refusal precedes the new sample condition. That is the expected exception to literal listing/fit parity for the coincident-missingness example.

### X358 — Dispatch and coefficient accounting

The point guard dispatches projections before the new record calculation. Ordinary non-working-model fits have zero coefficients. The longitudinal guard adds records only for `msm`, and uses the bootstrap count independently of replicate-weight refit counts.

I checked the point fixture with and without baseline strata. The forecast’s coefficient-name byte totals matched the actual reported names exactly, **104 bytes without strata and 458 bytes with three strata**.

The longitudinal coefficient count correctly multiplies terms by causes. The working model pools the regimen/horizon grid, so multiplying the record count again by every regimen and horizon would overcharge these coefficients.

The isolated large-IID examples support the usefulness of the new allowance. They do not establish the universal bound claimed in the question.

---

## Shared-code preservation

| Shared file | Assessment |
|---|---|
| `inference/bootstrap.py` | Numerical interval algorithms, replicate sampling and collection are unchanged. The added flags affect reporting on marked distributions. The memory helper has the limitations in findings 6–7. |
| `inference/results.py` | The change stores existing decisions after summary construction. No new estimate, variance or support calculation was introduced. |
| `survival/result.py` | Fresh unstable fits receive the intended raw marks. Reattachment can leave stale summaries and a band. |
| `longitudinal/estimator.py` | Restricted-name marks are extended correctly. The changed deferred-check list does not cover every remaining refusal. |
| `longitudinal/regimen.py` | **Preservation fails.** Moving declaration checks across regimens changed refusal precedence, including a population-only case with positive weights. |
| `learners/crossfit.py` | The new helper has narrow, explicit callers. It does not change fold generation or the assignment itself. Its input can already have lost positive mass through normalization. |

I found no change to the numerical targeting, learner fitting algorithms, influence-curve formulas, quantile algorithms or random-number generation in the reviewed diff.

The universal claim about preserving every result, warning and refusal outside the six repairs cannot be accepted because of the demonstrated population-only refusal change.

---

## What could not be checked

- Python 3.11 and 3.12 were unavailable. The memory measurements establish behavior on the supplied Python 3.13 environment only.
- I did not run the 2,500-refit full estimators, the suite, any validation study or parallel worker workloads. The large-replicate measurements used the actual bootstrap design and collection with short synthetic refit callbacks.
- Filesystem save/load tests requiring temporary directories could not run in the read-only sandbox. I exercised `cleverly.estimators.serialize.dumps` and `loads` in memory instead.
- I did not exhaust every estimator composition, censoring design, replicate-weight scheme, cause layout, transformed contrast or repeated-split combination. Assertions about those paths beyond the reported probes are based on source inspection.
- I did not inspect the excluded builder reports, the `tmp` folder or canonical diffs.

**Recommendation:** Hold the batch for the weighted mixed-node calculation, final-label uniqueness, and preview/refusal-order repairs. Add independent memory calibration and the missing negative controls before treating the batch as meeting its acceptance criteria.
