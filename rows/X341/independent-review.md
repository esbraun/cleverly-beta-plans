# X341 independent review

# Verdict — Changes required before merge

**2 blockers · 4 major · 2 minor**

The basic statistical distinction is sound. I reproduced two ways an uncounted treatment model can retain a licensed bound, and found problems with the evidence used to justify the change.

## Findings

### 1. Blocker — Isotonic calibration passes the column-count gate

`src/cleverly/_design_width.py:647–658`

**Input.** `CalibratedClassifierCV(LogisticRegression(), method="isotonic")` as the treatment learner, five folds, 2,200 observations, one covariate, continuous outcome and ATE.

The wrapper inherits the column count of its linear estimator. The fitted isotonic regression adds a data-dependent step function whose complexity is unrelated to that count.

I reproduced the following through the public API.

| Treatment learner | Recorded columns | Uncounted models | Bound licensed |
|---|---:|---|---|
| Isotonic-calibrated logistic | 1 | Empty | Yes |
| Random forest | 1 | Treatment | No |

The forest's recorded column is the outcome regression's. Both readings survived `dumps` and `loads`.

This defeats the statistical purpose of the gate. An isotonic regression can have squared error of order \(n^{-2/3}\), even when its input is a single score. The nominal one-column parametric calculation gives no corresponding finite-sample check.

**Confidence — High.**

**Smallest fix.** Recognize isotonic calibration as an uncounted component, preserve the underlying model's readable width, and add public-API tests for isotonic and sigmoid calibration on both sides of the gate.

### 2. Blocker — An older saved fit can regain a license after its estimator changes

`src/cleverly/validation/_interpretation.py:529–534`  
`tests/unit/test_uncounted_learner_limits_registry.py:243–268`

**State.** A result created before this change has `fitted_columns` but lacks `uncounted_models`. Its retained estimator has subsequently been changed from a forest to logistic regression.

The fallback rereads both fields from the mutable estimator. It even discards the old result's recorded width.

I fitted a forest at the base revision, changed its retained treatment learner, serialized the result there and loaded it at HEAD.

| Reading | Lower bound | Lower limit | Licensed |
|---|---:|---:|---|
| Fresh forest at HEAD | 0.8918711071 | 0.8215362381 | No |
| Reloaded older forest | 0.8918711071 | 0.8215362381 | Yes |

The new test explicitly accepts the reversed classification when the record is unread. That control enshrines the problem.

**Confidence — High.**

**Smallest fix.** Preserve independently recorded width information. Recover the original model classification from immutable fit metadata where possible. Where the original classification cannot be established, withhold the affected license and explain why. Add an older-artifact regression test.

### 3. Major — The learned-rule diagnostic measures the wrong endpoint displacement

`tests/diagnostics/x341_uncounted_learners/lr_probe.py:49–59`  
`tests/diagnostics/x341_uncounted_learners/rule_probe.py:149–159,188–202`  
`docs/technical-reference/validation-methods.md:2351–2352`

**Input.** Cross-fitted learned rules whose recommendations differ across folds.

The package distinguishes two scales. The point bound uses the norm of the combined regime. Its confidence limit uses the mean of the fold-specific norms. See `src/cleverly/sensitivity/omitted_variable.py:2239–2249,4017–4023`.

Both diagnostics read `b.lower` or `b.upper` as the point to compare against a fold-norm target. The S1 diagnostic also calls the distance from that point to the reported limit, divided by 1.645, a standard error.

These quantities differ even with perfect nuisance functions. For two equally weighted folds recommending opposite arms under equal randomization, the combined norm is 1 and the mean fold norm is \(\sqrt 2\). The diagnostic will attribute an inward displacement of \(0.4142s\sigma\) to an endpoint even with zero nuisance error.

The second-law diagnostic also uses a single aggregate norm derivative in `phi_b` where the fold-norm functional requires fold-specific denominators.

The reported coverage indicators are separate calculations. This finding concerns the interpretation of the reported **0.15–0.26 SE movements**.

**Confidence — High.**

**Smallest fix.** Compare the actual limit-scale centers with their matching targets and use their corresponding influence curves. Report the combined-regime versus fold-norm gap separately. Recompute or withdraw the displacement figures.

### 4. Major — The plain diagnostic does not isolate the bias added by the bound

`tests/diagnostics/x341_uncounted_learners/tree_probe.py:149,167–174`  
`tests/diagnostics/x341_uncounted_learners/summarize.py:45–48`  
`docs/technical-reference/validation-methods.md:2305–2310`

**State.** The oracle estimate and oracle endpoint have different standard errors.

The diagnostic computes

\[
\frac{\widehat B-B_{\rm oracle}}{\mathrm{SE}_{B}}
-
\frac{\widehat\psi-\psi_{\rm oracle}}{\mathrm{SE}_{\psi}}.
\]

It describes that difference as the bias the bound adds. It contains an extra contribution from the estimate whenever the denominators differ.

For example, identical endpoint and estimate displacements of 0.01, with respective standard errors 0.02 and 0.01, give **−0.5 SE of apparent added bias** when the bias term has not moved at all.

There is an additional complication for bounded means. The package uses transformed limits, so dividing their distance from the point by 1.645 does not generally recover the endpoint standard error.

This particularly affects the interpretation of cases where the estimate itself moves substantially.

**Confidence — High.**

**Smallest fix.** Subtract the two displacements on their original scale, then divide once by a specified reference standard error. Alternatively, describe the existing quantity precisely and withdraw claims that it isolates the bound's bias.

### 5. Major — The optimal-rule regret statement needs a stronger condition

`docs/technical-reference/validation-methods.md:2269–2273,2297`  
`src/cleverly/validation/_interpretation.py:3509–3510`

**Input.** An outcome error concentrated close to the treatment decision boundary.

Let the true treatment contrast be \(X\sim U(0,1)\). Set the fitted contrast to \(-X\) for \(X\leq\epsilon\) and leave it correct elsewhere. The contrast has bounded density at zero.

Then

\[
E[(\widehat\Delta-\Delta)^2]=4\epsilon^3/3,
\qquad
\operatorname{regret}=\epsilon^2/2.
\]

Their ratio is \(3/(8\epsilon)\), which diverges. At \(\epsilon=0.01\), regret is 37.5 times the squared contrast error.

Thus a bounded density at the decision boundary alone does not establish the stated general squared-error order. The familiar \(d/n\) result requires additional control of prediction errors near that boundary, such as appropriate regular parametric behavior.

The outcome model remains the correct model to name. The upper optimal-value limit is vulnerable because regret lowers the estimated value. Its supremum representer scale also differs from the learned-rule scale.

**Confidence — High.**

**Smallest fix.** Qualify the regret claim with the required prediction-error and margin assumptions. Distinguish the optimal upper scale from the realized-rule lower scale.

### 6. Major — The tests do not establish the promised numerical invariance or evidence conditions

`tests/unit/test_uncounted_learner_limits_registry.py:200–226`  
`tests/unit/test_crowded_fits_registry.py:631–643`  
`tests/unit/test_x341_uncounted_learners_reading.py:35–84`

**State.** A change moves numerical output independently of the registry mutation, or a diagnostic uses the wrong statistical quantity but produces the committed CSV.

The principal numerical control compares two executions of the new implementation after changing the registry. It verifies the two confidence limits of one bound. A common numerical regression in both executions passes. It does not establish the promised equivalence of estimates, standard errors, bound endpoints, robustness values and tilted intervals against the base revision.

The diagnostic reading tests compare published text with the committed summary. They cannot detect either statistical error in findings 3 and 4. The default-strength test checks the CSV minimum without requiring the page to state it.

I independently compared small base and HEAD fits and found matching numerical results. The missing protection is in the committed evidence.

**Confidence — High.**

**Smallest fix.** Add fixed before-change numerical witnesses, plus hand-calculated controls for unequal standard errors and unequal fold norms. Require the published default-strength figure and its conditions in the reading test.

### 7. Minor — The documentation omits consequential selection and refusal conditions

`docs/technical-reference/validation-methods.md:2315,2325,2346–2355`  
`tests/diagnostics/x341_uncounted_learners/__init__.py:13–16,62–79`  
`tests/unit/test_x341_uncounted_learners_reading.py:53–70`

**State.** Readers interpret the listed draw count as the denominator of each coverage.

The committed data give:

| Reported result | Actual observations contributing |
|---|---:|
| Continuous boosting, ATC | 3,998 of 4,000 |
| Nonlinear boosting, ATC | 599 of 600 |
| S1 learned-rule coverage | 1,499 paired draws |
| Second learned-rule law | 874 of 1,160 |

The last exclusion is substantial. There were 284 withheld limits and two refused bounds. The documented 0.923 and 0.930 concern the remaining 75.3% of draws.

The default-booster test also infers universal negative-\(\nu^2\) refusal from absent bound rows and 150 available estimate rows. The probe catches `CapabilityError` generically, and the summary does not preserve the reason for completely absent groups. Another refusal could pass that assertion.

**Confidence — High.**

**Smallest fix.** State the conditional denominators, retain refusal reasons and counts for every target, and check those reasons directly.

### 8. Minor — The polynomial test accepts a changed count for an excluded form

`tests/unit/test_design_width.py:1557`

**Input.** `PolynomialFeatures(1, include_bias=True)` followed by a two-knot linear spline on ten covariates.

I obtained a recorded count of 20 and a matrix rank beside the intercept of 10. The test accepts any count at least 10. A mutation that incorrectly skips this bias-bearing transform and changes the count from 20 to 10 passes.

The production skip predicate itself is correct for the specified forms.

**Confidence — High.**

**Smallest fix.** Pin the previous count for excluded forms, including bias-bearing steps and `(0, 1)`. Retain the rank checks for the two intended identity forms.

## Checks with no finding

| Check | Result |
|---|---|
| Cross-fitted ordinary bound | **No finding.** At a fixed strength and target, the outcome squared-error term widens the bound and the representer squared-error term narrows it. The estimate's own product remainder can still cost coverage. |
| ATT, ATC, arm means, fixed weights and strata | **No finding.** The weighting and conditioning factors change the norm and its influence terms. I found no additional uncounted model required by these rows. |
| Missing outcomes and intermediate mechanisms | **No finding.** O1 correctly names the response mechanism. Held-intermediate rows correctly name the intermediate mechanism. |
| Tilt remainder | **No finding.** With \(Q=.3,\pi=.6,g=.4,\gamma=2\), changing \(Q\) to .31 gave a positive remainder of \(7.29\times10^{-5}\). At gamma −1 it was negative. Changing either mechanism alone with exact \(Q\) gave zero to numerical precision. Changing both to .7 and .5 gave −0.00920, consistent with the product term. |
| Ordinary learner traversal | **No finding** for direct trees, forests, boosting, networks, pipelines, ordinary searches, mixed Super Learners, constants, known mechanisms, declared widths, unread widths, per-arm outcome fitting and the two fallback mechanisms. Calibration is the exception above. |
| Downstream routes | **No finding** in the paths inspected for robustness values, benchmarked strengths, contrasts, tipping qualifications, combined reports, repeated splits or plot-warning propagation. They inherit the underlying classification errors identified above. |
| Cause ordering | **No finding.** The ordering follows the declared precedence, including the generic configuration cause and width suppression. |
| Unrelated support rows | **No finding.** I found no new learner-count restriction on E-values, marginal bounds, PIT instruments or ordinary estimate rows. |
| Polynomial production change | **No finding.** Both intended no-bias forms gave 10 columns and rank 10. The bias-bearing forms and `(0,1)` retained their earlier behavior. |

## Verification and limits

I compared the requested diff with the two permitted intent files. I used small fits and direct calculations only.

For the forest ATE example, both revisions returned the following identical values.

| Quantity | Value |
|---|---:|
| Estimate | 0.9521203766458708 |
| Standard error | 0.042677046883565176 |
| Lower bound | 0.8918711070539715 |
| Upper bound | 1.01236964623777 |
| Lower limit | 0.8215362380968966 |
| Upper limit | 1.0827688858382798 |
| Confidence-limit robustness value | 0.3558973797035212 |

The ten-fold missing-outcome tilt also retained its estimate, standard error and interval exactly. Its warning changed as intended.

I did not run test suites, studies, notebooks or rendered plots. I could not independently recompute the published simulation results from raw draws because those draws are not committed. The downstream routes beyond the small fits were reviewed statically.

**Commit read**, from `git rev-parse HEAD`:

`3669e165e6eb599de6ea03d3f671e535ca3d6b50`

The final `git status --short` was empty.

## Commands and tools

The complete command history, including Python source, arguments, shell functions, failed attempts and retries, is in `/dev/shm/X341-shell-history.txt`. Repository account components are redacted.

The command inventory was:

- One persistent `bash --norc --noprofile -i` shell, accessed through `functions.exec`, `exec_command` and `write_stdin`.
- `cd`, `pwd`, `ls`, `stty`, `export`, `echo`, `printf`, `history`, `fc`, `builtin`, `unset`.
- `git clone`, `git fetch`, `git sparse-checkout init`, `git checkout`, `git rev-parse`, `git --no-pager diff`, `git merge-base`, `git show`, `git status`.
- `cat`, `wc`, `sed`, `grep`, `rg`, `head`, `tail`, `nl`, `awk`, `mkdir`, `cp`.
- `python -c`, `python -` and `python -m pip install --target=/dev/shm/pkg --no-deps` for the missing `narwhals` and `cloudpickle` dependencies.
- Shell functions `d` for the pinned diff and `compare_fits` for numerical comparisons.

No app, connector, `gh`, external posting, push or additional agent was used. All working files and dependency installations were confined to `/dev/shm`.