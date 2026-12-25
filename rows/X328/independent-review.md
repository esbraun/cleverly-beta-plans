_Independent review, 2026-12-25 (UTC). Row X328, cleverly-tmle 467d1647...8978dd6f. The text below is unedited._

# Verdict — Request changes

**4 blockers · 2 major · 2 minor**

The numerical caps agree with the committed study designs. The principal problems are that the column counter can license a substantially wider model than the one it inspected, and that the documentation claims more protection from bias than the evidence establishes.

## Findings

### 1. Blocker — A search can replace a tree with an arbitrarily wide linear model

`src/cleverly/_design_width.py:546–555`

**Input.** A ten-fold missingness tilt at \(n=1,000,\ p=2\), with ordinary logistic outcome and treatment regressions and this response learner:

```python
GridSearchCV(
    Pipeline([("model", RandomForestClassifier())]),
    {"model": [
        make_pipeline(PolynomialFeatures(4), LogisticRegression())
    ]},
)
```

`_countable` examines the search's template. The template ends in a forest, so its count is `None`. The search branch returns that `None` even though the only candidate replaces the forest with a polynomial logistic regression.

The response model receives treatment and two covariates. Even accounting for repeated powers of the binary treatment, it builds 23 distinct covariate terms. Its squared width over \(n\) is **0.529**, against a cap of **0.025**. The reported maximum can be just two.

The same escape applies to searches that change a pipeline's final model or turn a nonlinear network into a linear one. The existing search tests cover a fixed forest and an initially linear pipeline. Neither tests replacement of the supposedly column-free candidate.

**Confidence:** High.

**Smallest fix.** Return infinity for searches whose parameter space can replace an estimator or change whether it builds columns, unless every candidate can be bounded. Add the forced-replacement example as a regression test, with a fixed forest search as its control.

### 2. Blocker — The licence follows a mutable learner template after fitting

`src/cleverly/validation/_interpretation.py:471–473,543–545`  
`src/cleverly/estimators/tmle.py:4285–4295,5224`

**Input.** Fit the wide polynomial cross-fitted tilt from `tests/unit/test_crowded_fits_registry.py:300–325`. Retain the original pipeline and change its polynomial degree to one with `set_params` after fitting. Request `missingness_tilt` again, or save the result after the change and reload it.

The ordinary estimator is retained by reference. `fit_configuration` derives the column count afresh from its current learner templates. The fitted predictions and influence curves retain their original values, while the recorded width changes from the degree-four design to the main-terms design.

Consequently an interval previously classified as descriptive can become licensed without any refit. The reverse mutation withdraws a legitimate licence. The pickle tests exercise unchanged templates and cannot detect this.

**Confidence:** High from the retained-reference and configuration paths. I could not execute the reproduction.

**Smallest fix.** Record the derived nuisance-column count when the fit is completed and use that immutable value in subsequent readings. Test both mutation directions and a save/load round trip.

### 3. Blocker — The central cap-reproduction test uses a fictitious study size

`tests/unit/test_crowded_fits_registry.py:236–248,260–288`

**Input.** The committed `missingness_tilt_inference` scenario `in_sample_4k`.

`_tilt_fit` constructs every scenario with exactly 1,000 rows. The committed summary has 15 rows for `in_sample_4k`, all measured at **4,000**. The test additionally asserts that the *maximum* sample size equals the row's minimum.

| Quantity | Committed 4k cell | Test's reconstructed cell |
|---|---:|---:|
| \(p/n\) | 0.0005 | 0.002 |
| \(p^2/n\) | 0.001 | 0.004 |
| \(d^2/n\) | 0.00625 | 0.025 |

The actual maxima are correct because the same rules also have 1,000-row cells. But the test would still endorse those maxima if those smaller cells disappeared from the relevant citation and only the 4,000-row cell remained. Its purported independent reconstruction therefore passes for the wrong reason.

The in-sample OVB helper similarly supplies a hard-coded 2,000 rather than reading the committed size, although that value currently agrees with every cited cell.

**Confidence:** High.

**Smallest fix.** Join each citation to its committed passing result, construct its fit at the recorded size, and compare the minimum observed \(n\) with `scope.n_min`. Include a control retaining only a 4,000-row tilt citation and require the existing cap to fail.

### 4. Blocker — The documentation promises a bias bound that the caps do not establish

`docs/technical-reference/method-evidence/learned-rule-ovb-limits.md:369–373`  
`docs/technical-reference/validation-methods.md:2246–2265`

**Input.** The plan's own weak-overlap learned-rule fit at \(n=3,000,\ p=2\), with main-terms outcome and degree-two treatment regression.

The treatment model has five columns. Both caps pass:

\[
p^2/n=0.00133<0.002,\qquad
d^2/n=0.00833<0.0125.
\]

Rev 7, section 2, reports drift of **0.15 SE (0.02)** against **0.05–0.06 SE** in the cell. The passing coverage measurements do not make those biases equal.

The documentation nevertheless says the caps hold bias at the size it had in the cells. It also infers mild drift from opposite signs of two remainder terms. Opposite signs do not ensure similar magnitudes. The allocation of columns between nuisance models, overlap, and the relevant prediction errors all matter.

The optimal-rule claim also needs the boundary regularity discussed in the independent plan review. Dimension and correct specification alone do not establish the stated regret rate uniformly.

**Confidence:** High.

**Smallest fix.** Describe the caps as controlling the dimensional factor in a second-order approximation under stated regularity conditions. Report the weak-overlap exception and distinguish measured coverage from measured drift. Remove the guarantee of cell-sized bias.

### 5. Major — A restricted treatment regression is charged for covariates it never receives

`src/cleverly/_design_width.py:492–495`  
`src/cleverly/data/causal_data.py:1253–1280`

**Input.** A cross-fitted tilt at \(n=5,000\) with four adjustment covariates, `treatment_covariates=["W1", "W2"]`, main-terms outcome and response regressions, and a degree-two polynomial logistic treatment regression.

The actual treatment design uses `data.mechanism_covariates`. The counter instead uses the entire adjustment set.

| | Actual | Counted |
|---|---:|---:|
| Treatment inputs | 2 | 4 |
| Polynomial columns | 5 | 14 |
| Widest model's \(d^2/n\) | 0.005 | 0.0392 |

The tilt cap is 0.025. The adjustment cap also passes, since \(16/5000=0.0032\). This otherwise eligible fit loses its licence solely through an incorrect count.

The restriction is expressly supported by `TMLE.fit` and by the omitted-variable bound. The response and intermediate models correctly retain the full adjustment set.

**Confidence:** High.

**Smallest fix.** Count the treatment learner using the retained mechanism covariate names, with the empty-subset and randomized intercept conventions. Keep the full set for the other models. Test a restricted polynomial treatment learner beside an unrestricted control.

### 6. Major — The per-step exemption is documented as an established monotonicity result

`docs/technical-reference/method-evidence/longitudinal-calibration.md:241`  
`tests/unit/test_crowded_fits_registry.py:56–65`

**Input.** A fitted hazard with increasing systematic prediction error in a covariate available to the held-out residual regressor.

The documentation says more nuisance error makes the per-step test reject less. The committed study actually demonstrates that predictable nuisance error can make it reject much more often. On continuous-time survival, CF1 rejected **43/3,000** and CF2 rejected **888/1,000**.

Those cells concern different specifications, so they do not answer the narrower question about increasing dimension under correct specification. That distinction is precisely what the sentence omits. Rev 7 treats the per-step exemption as an analogy, without a growing-dimension experiment on these rows.

`test_every_row_without_a_cap_has_a_reason` checks instrument names. It would also pass if every reason were false or empty.

**Confidence:** High.

**Smallest fix.** Qualify the exemption as an assumption about estimation noise under correct specification, supported indirectly for per-step tests. Avoid asserting monotonicity. Retain the current licences pending evidence specific to these tests.

### 7. Minor — The survival calibration scope still states the old sufficient conditions

`docs/technical-reference/method-evidence/survival-calibration-continuous.md:141–147`

**Input.** A ten-fold, otherwise eligible survival fit with \(n=20,000,\ p=10\).

The main registry-description paragraph admits the fit because \(p/n=0.0005\). Its squared ratio is **0.005**, above **0.0045**. The limitations table at line 228 correctly describes the new restriction.

Readers following the main scope description receive a different answer from the registry.

**Confidence:** High.

**Smallest fix.** Add the squared cap to the main description and test both the nine-covariate boundary and the ten-covariate refusal.

### 8. Minor — The polynomial end-to-end witness describes the wrong width

`tests/unit/test_crowded_fits_registry.py:311–312`

**Input.** The degree-four polynomial outcome learner with one binary treatment and two covariates.

The comment says 33 columns remain after removing treatment. That is the unreduced raw expansion. The implementation collapses repeated treatment powers. There are 14 nonconstant covariate monomials through degree four and nine treatment interactions through covariate degree three, giving **23** counted columns.

Both counts exceed the threshold, so the end-to-end assertion succeeds without distinguishing them.

**Confidence:** High.

**Smallest fix.** Correct the comment and assert the actual recorded width before testing refusal.

## Checked and found sound

### Cap arithmetic — no finding

I recomputed the ratios using committed summary, property, performance and gate tables, with the input dimensions and basis definitions from the corresponding study implementations.

| Rows | \(p\) | \(n\) | \(d\) | \(p^2/n\) | \(d^2/n\) |
|---|---:|---:|---:|---:|---:|
| In-sample O1, O3, O4 | 2 | 2,000 | 5 | .002 | .0125 |
| In-sample O2 | 2 | 2,000 | 9 | .002 | .0405 |
| Dose O5 | 2 | 2,000 | — | .002 | — |
| Learned S1–S3, S6, S7 | 2 | 2,000 | 5 | .002 | .0125 |
| Strata S4 | 3 | 2,000 | 9 | .0045 | .0405 |
| Intermediate S5 | 2 | 2,000 | 9 | .002 | .0405 |
| Tilt maxima | 2 | 1,000 | 5 | .004 | .025 |
| Tilt 4k | 2 | 4,000 | 5 | .001 | .00625 |
| Censored global PIT | 3 | 2,000 | — | .0045 | — |
| Panel global PIT | 7 | 2,000 | — | .0245 | — |
| Continuous death global PIT | 3 | 4,000 | — | .00225 | — |
| Continuous censoring global PIT | 3 | 8,000 | — | .001125 | — |

The continuous-time path rows correctly take the more restrictive maximum across the size and power groups. All 81 tilt performance rows passed. S5's evidence is present in the property tables even though it is absent from the primary summary.

### Denominators and compositions — no additional finding

- Total sample size agrees with the registry convention. The relevant studies and rows fix their fold counts. Five-fold and ten-fold training fractions therefore agree within each comparison.
- Clustered fits are excluded from the affected scopes. S4 fits its nuisance models on the pooled training sample before evaluating the strata. Repeats do not multiply sample size.
- The intermediate, outcome-observation and treatment-observation input layouts agree with the nuisance-fitting code, subject to finding 5.
- Ordinary factor expansion, readable polynomial and spline bases, recognized regularized regressions, fixed tree and network learners, and explicit Super Learner candidates behave consistently with the declared counting policy. Unreadable linear expansions are generally refused.
- The dose and global calibration rows deliberately lack fitted-column caps. The known wide-hazard failure remains a substantive limitation, openly identified in rev 7. I found no arithmetic justification for adding an invented column threshold to those rows.

### Readers and numerical invariance — no additional finding

I traced the omitted-variable limits, robustness values, tilt readings, summary notes, figure notes, tipping assessment, global calibration diagnostics and nuisance reports. The new tilt cause reaches the relevant reporting paths. The width override still withdraws the licence when it suppresses a duplicate column explanation.

The diff changes no estimation equation, targeting update, standard-error calculation, interval endpoint, study implementation or committed study artifact. I found no evidence of a changed numerical result or committed study verdict.

## What I could not check

The review was static apart from short standard-library calculations on the committed tables. I could not import the library, exercise the learner examples, verify runtime serialization and plotting, or reproduce the planning simulations. I ran no tests or studies and changed no files. The study tables do not independently record every expanded design width, so those counts also required inspecting the declared learner implementations.