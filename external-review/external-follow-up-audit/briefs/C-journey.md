# C fixed journey follow-through

**Hold for independent preflight.** These checks address the outstanding [post-fit questions](../C-postfit-results.md#interrupted-panel-comparison-and-remaining-gaps) at library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. They add fixed comparisons to the [earlier journey evidence](../C-postfit.md#earlier-evidence-by-journey). They cannot establish estimator calibration, power, large-data behavior, or general readiness. There is one synthetic sample per numbered journey. The noise draws and bands exercise public interfaces. No study, pilot, registered simulation or full test suite.

## Worker

The coordinator uses the [VM guide](../../../guide/study-vm.md) and a fresh private eight-vCPU, 32 GiB GCP worker with a one-hour lease. Check slots, spend, preview, clean remote prefix and the reviewed plans revision first. From the audit directory at that revision run

```bash
bash briefs/short.sh journey-checks "$REV"
```

Use the locked dev environment, Python 3.13, Agg, one native thread, library source only. The dispatcher invokes five isolated processes in order. Each imports [journey_common.py](../probes/C/journey_common.py) from its own directory and loads only its own temporary artifacts.

```bash
one journey-hospital runs/C/journey-hospital 480 -I probes/C/journey_hospital.py "$root"
one journey-uplift runs/C/journey-uplift 480 -I probes/C/journey_uplift.py "$root"
one journey-visits runs/C/journey-visits 480 -I probes/C/journey_visits.py "$root"
one journey-event runs/C/journey-event 480 -I probes/C/journey_event.py "$root"
one journey-dose runs/C/journey-dose 480 -I probes/C/journey_dose.py "$root"
```

Estimated total under ten minutes for these small fixed calls. Maximum 2,400 s across the five timeouts. Keep the 3 GiB free-memory stop, orphan process-group cleanup and nonzero statuses. Stay active with foreground checks every few minutes until termination. Verify all six private packets and checksums, clean library state and no surviving processes. Keep `runs/wave-journey-checks.txt` and the five `runs/C/journey-*` sets of JSONL, status, stderr and timing files. The coordinator pushes each verified checkpoint and preserves partials. On interruption reconcile prior deposits, resume only unstarted work under a separate reviewed instruction and retain the original outcomes. No changes to inputs, extra draws, repeated calls to improve an outcome, saved models or row data. Confirm worker and disk removal.

## Inspect each record

Each JSONL starts with revision, seed, size and top-level cases and ends with all attempted names and inspection flags. Read all observations, nested calls, warning texts, exceptions, and control differences. A status of zero only confirms the script returned. Inspect incomplete cases even when an outer call returns. Treat any absent comparison, nonfinite value, failed prerequisite, unexpected refusal or insensitive control as inconclusive for that part. Inspect refusal **reasons** even when type and text fragment match. Compare serialized fields marked exact without tolerance. Other numerical flags use absolute tolerance 1e−10 plus 1e−9 times the absolute reference, for finite arrays with identical shapes. A negative control must differ beyond the same tolerance. These flags call for inspection, never automatic findings. Compare any suspect behavior to the pinned code, prior IDs and documented limits before adjudication.

### B1 hospital

[48001, 3,600 rows](../probes/C/journey_hospital.py), three arms with reference 1, unequal weights, 90 sites and outcome observation depending on treatment and x. On the in-sample logistic fit require inactive bounds and matching arm order. Prime the arm 0 versus 1 sensitivity calculation. Switch to 2 versus 1 after loading and separately query the live fit. For each arm j compute the row representer as the observation indicator times the difference of the two arm indicators divided by the respective fitted treatment and response probabilities. The plug-in second moment averages its square over all rows with the original weights. Dropping the mask, the response factor, the weights or unobserved rows, or changing the arm must separate. The bare ATE should refuse. Compare the loaded and live directed missingness tilt for the new alias, its zero anchor and the opposite direction. Direction is a diagnostic plant. No independent tilted solver is assumed. See `src/cleverly/sensitivity/omitted_variable.py:1826–1834,1963–1967,2050–2092,2766–2806` and `sensitivity/missingness.py:703–810` under the same package.

### B2 uplift

[48002, 1,500 rows](../probes/C/journey_uplift.py), clipped symmetric heavy-tailed errors, treatment 2 versus 0, three folds and five new customers. The locked dev comparison uses linear outcomes by arm and logistic treatment. It does not extend the CatBoost scale evidence. Read the distinction in `docs/user-guide/conditional-effects.md:121–126,192–213` and `docs/user-guide/results-assessment.md:142–145`.

* EP returns a curve directly. Compare the saved coefficients, fixed sieve and predictions with a three-cosine design on [0, 2], scaled by the declared outcome width 13. Check prediction via its retained EP fit separately. Expect no band, no covariance on the EP model, and an interval refusal. Both curve types should reject an out-of-domain prediction and preserve order under reversal.
* For the linear TMLE projection compare coefficients and covariance to the parent, then means and standard errors to the design matrix and its covariance quadratic forms. Removing the off-diagonal must matter. Check the saved grid, labels, limits and width against the retained critical value on this default single draw. One standard error should fail as the band half-width.
* Compare each retained fold's arm-model scores and maximizing actions on new rows, using the original rows to verify all fold decisions and the held-out selection. A shuffled set must differ. There is no assumption of one deployable rule. Compare resampled frozen actions with source positions, then replay unchanged data and require changed covariates to refuse. See `docs/user-guide/learned-rules.md:97–110`, `methods-learners.md:1033–1076` in that directory, and `src/cleverly/interventions/learned.py:634–744,798–858`. This changes covariate values at fixed positions, distinct from X161-F5's reordered replay.

### B4 visits

[48004, 1,800 rows](../probes/C/journey_visits.py), two decisions and an intermediate confounder. Select the SDR both-minus-none mean and the identity MSM intercept plus twice the treated-duration coefficient, using reordered keys. Verify values, curves, covariance propagation, table labels and a reversed-input control. Compare the SDR mean ratio and log curve. The MSM coefficient ratio should refuse with a working-model explanation. Record the actual exception type against `src/cleverly/longitudinal/estimator.py:2865–2915,2942–2949`. Treat withheld spreads as diagnostics.

For each loaded method request only descriptive added-noise refutation, selecting the both level or the duration slope. At seed 48304 draw a baseline vector then an n by 2 node matrix twice, in sequence. Independently declare the augmented columns in new studies with the same folds and learner configuration. Match both points and plug-in spreads, report and test aliases, seed, original and L0 with no verdict. Require wrong alias, no perturbation, omitted node columns and an SDR-to-TMLE substitution to separate. See `src/cleverly/validation/refute.py:6010–6025,7035–7054,7256–7287`. This tests the selected public routes. It does not re-evaluate a dynamic closure, establish refutation power or cover a longer censored panel.

### B5 event

[48005, 1,800 rows](../probes/C/journey_event.py). On the same tied event times run exact and four-node routes with two competing causes and with the collapsed event. Use RegimeMean for the grid to expose the two levels. Compare derived ratios at distinct times 2 and 4 with the named risks and log curves. Wrong time, cause, reversed order and wrong view must matter. A competing-cause complement should refuse. Compute event-free probability as one minus both incidences by smooth contrast. Separately check the single-event survival ratio, and the continuous route's cross-cause refusal. No equality across separately fitted routes or collapsed laws is required. See `src/cleverly/survival/result.py:1471–1505,1834–1885` and `src/cleverly/longitudinal/estimator.py:2942–2967,3020–3038`. This does not reopen EFA-014.

### B6 dose

[48006, 1,800 rows](../probes/C/journey_dose.py), uniform dose, binary outcome and a shift of .5 held at the original dose if it would exceed 4. Inspect classifier and explicit density routes separately. Verify shifted assignments, ratio arrays at observed and assigned doses, initial and targeted outcome probabilities on both policies, equality on held rows and mean targeted difference. Distinguish clamping, switched policies and switched evaluation doses. For the density route compare stored bins and new density evaluations. At dose v, the moved contribution is g(v−.5)/g(v) up to 4, and the held contribution is one above 3.5. Require positive denominators and detect an omitted held contribution. See `docs/user-guide/policies.md:53–89` and `src/cleverly/interventions/policy.py:1948–1981,4344–4398`. Classifier odds are compared across serialization only.

For all six dose and bandwidth combinations compare loaded key, query, support row, estimate, influence curve and band to the corresponding live fields. The other bandwidth should give a different curve. An undeclared pair should raise KeyError per `src/cleverly/estimators/dose_response.py:632–706`. This checks the association of values and labels, without adjudicating the previously reported support and band warnings.
