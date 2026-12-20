# Independent G10 challenge and preflight

**Release the fixed three-call probe.** The source supports S3 for incorrect attribution of an efficiency limitation. Confirmation of what a user actually receives awaits the worker output. I reviewed [the candidate and brief](D-supplement-challenge.md), [probe](../probes/D/scope_g10.py) and [dispatcher](../briefs/short.sh) at plans `3715371aa9bcc62c055667dc2318c842e6b8037c` against library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. No fits or runs were made in this review.

## Attempt to refute the attribution

The two keys cite the same study and both mention `interval_calibration`. That leaves room for a shared caveat only if the measurement applies to both laws. The [method page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/longitudinal-modified-treatment-policies.md#L177-L188) and `docs/technical-reference/method-evidence/red-cells.md:136,222` identify just the six-level minus-one contrast. The earlier continuous density-bin failure was addressed in a previous run (`tests/studies/canonical_longitudinal_mtp.py:63–81`). Its history cannot identify this cell. The current categorical coverage is 0.9430.

* At n = 2,000 and 2,000 replicates, `tests/canonical/longitudinal_mtp/properties.csv:8` gives coverage bounds 0.9283–0.9555, SE ratio bounds 0.9432–1.0214 and empirical and reported efficiency bounds 1.0746–1.1643 and 1.0948–1.1006. Both efficiency intervals exceed the 1.10 upper limit at their upper endpoints. Line 23, the continuous up contrast, passes with efficiency bounds 0.9418–1.0213 and 0.9955–1.0041. The corresponding primary tests both pass at 1,000 replicates (`performance-tests.csv:3,9`). The categorical efficiency result says nothing adverse about the continuous fit's coverage.
* All four pairs on the categorical line match `tests/studies/evidence/support_dispositions.py:552–560` and `src/cleverly/_support_rows.py:2973–2979`. Both assign them to `G10.continuous`. The package adds measured limits by row ID at lines 3453–3465 and separates the two treatments at lines 5443–5473. Contrast support delegates to the row lookup at `src/cleverly/longitudinal/estimator.py:5692,5939–5941` and `src/cleverly/_support.py:3503–3511`. The [expanded rows](../runs/D/grid_rows.jsonl) agree. Keep the independent continuous policy-variance note at `_support_rows.py:3194–3198`. A remedy must associate both the disposition and the measured Wald limit with the six-level row and check both keys.
* The stream name `categorical_mtp__correctly_specified` is an identifier. The method page's line 125 says both nuisances are correct, whereas lines 184–188 explicitly describe misspecified outcome regressions. The categorical branch uses a quasi-binomial GLM, linear regression and cell probabilities (`canonical_longitudinal_mtp.py:373–379`). The law sets a probability linear in dose at `longitudinal_mtp_common.py:347–356`. Avoid claiming the categorical outcome regressions are correct. This separate wording problem does not change which law supplied the measured numbers.

I found no duplicate in the prior review findings. X157-F10 concerns the binary tilt parameter. EFA-028, EFA-029 and EFA-052 have analogous errors in other row assignments. None addresses this categorical property. The study page discloses the finite-sample limitation. The conflict concerns where the public result puts it.

## Design, implementation and dispatch

The categorical primary and calibration share a fit (`tests/studies/longitudinal_mtp_properties.py:298–299,735–736,776–779`). The continuous property uses `both_correct` with two plans and reads up versus natural (lines 220–225,490–496,824–827). The separate primary uses the full plan set and primary learners on a repeat draw with the identical seed. `canonical_longitudinal_mtp.py:382–430` fixes one fold, pointwise intervals, fit seed zero and the continuous flags. `longitudinal_mtp_common.py:106–117,289–302,487–490,606–625` confirms local seeded draws and the known dose hazard for both continuous calls. These controls test attribution in both directions. The calls supply no additional estimate of coverage or efficiency.

Release `bash briefs/short.sh support-g10 "$REV"` on a fresh worker following the brief. The launcher checks the revision, isolated output paths, one native thread, 3 GiB available-memory floor, 300-second cap, process-group cleanup, checkpoint upload, exit, stderr and library cleanliness (`briefs/short.sh:3–40,61–122,197–202`). The probe catches exceptions per call. A zero exit alone cannot validate any arm.

Require three distinct complete records with seed 712 and n = 2,000. Check levels, finite estimates, issued 95% intervals, warnings, reasons, evidence and full limit text. Reading `.ci` raises for withheld inference (`src/cleverly/inference/influence.py:2552–2568`), so a read error stays unresolved. Compare the numerical text directly as the probe's marker tests only a substring.

| Record | Expected supported row | Correct placement of categorical numbers | Predicted defect |
| --- | --- | --- | --- |
| categorical-property-and-primary | G10.categorical, 6/6 | present | absent |
| continuous-property | G10.continuous, both nodes continuous | absent | present |
| continuous-primary | G10.continuous, both nodes continuous | absent | present |

Require `longitudinal-mtp` among citations. Other continuous citations and the policy-variance caveat are compatible with this check. A refusal, experimental label, wrong row, failed read or missing output leaves the corresponding public claim unverified. A correct caveat placement on a returned arm refutes that part of the prediction. Preserve all observations without changing seeds.
