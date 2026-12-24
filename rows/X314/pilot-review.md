Queue after fixes. 0 blockers, 1 should-fix, 0 nits.

## X314 independent pre-queue review

Reviewed plan rev 2, brief and script at plans 939d17f9fc5e and library db64d09b1447..970ca1e5a8f. Scope is two smoke draws and 400 fresh pilot draws per setting, with no scientific pass or registration at either size. Static review and deterministic arithmetic only. No tests, fits, generated samples or runs.

### Prospective checks

These are design alternatives for later registration, conditional on numerical reports and paired audit success. Smallest counts are expected training counts in the smallest relevant arm by covariate cell, or arm alone for L. Repeated views share draws. The pass bound includes control power for controls.

| Proposed gate | R or admitted rows | Smallest training count | Pass or control power |
|---|---:|---:|---:|
| S EY1 detection and increment | 4400 | 29.12 | >.999999 |
| S ATE detection and increment | 4400 | 29.12 | >.999999 |
| SW EY1 detection | 4400 | 29.12 | >.999999 |
| SW ATE detection | 4400 | 29.12 | >.999999 |
| D EY1 yield | 4400 | 480 | >.999999 |
| D ATE yield | 4400 | 480 | >.999999 |
| W EY1 yield | 4400 | 480 | >.999999 |
| W ATE yield | 4400 | 480 | >.999999 |
| D EY1 all | 4400 | 480 | >.9969 |
| D ATE all | 4400 | 480 | >.9969 |
| W EY1 all | 4400 | 480 | >.9969 |
| W ATE all | 4400 | 480 | >.9969 |
| D EY1 unlabelled | 4373–4400 | 480 | >.9967 |
| D ATE unlabelled | 4373–4400 | 480 | >.9967 |
| W EY1 unlabelled | 4373–4400 | 480 | >.9967 |
| W ATE unlabelled | 4373–4400 | 480 | >.9967 |
| Dprimary EY1 | 1200 | 480 | >.99998 |
| Dprimary ATE | 1200 | 480 | >.99998 |
| Dnegative EY1 | 1200 | 480 | >.99999 |
| Dnegative ATE | 1200 | 480 | >.99999 |
| L ATE | 3200 | 2000 | >.99999 |

Independent binomial tails give 4373 at .99 and 2286 at .50, misses 4.64e-14 and 4.13e-139 under .999 and .70. Nominal coverage accepts 4095–4286 at 4400. Checking all 28 admitted denominators gives the worst miss 1.167e-8 at 4373, accepting 4070–4260. Dprimary requires 1107 successes, nominal miss 1.772e-5. Dnegative allows 1078, miss about 7e-12 at .830. Scaling the covariance by .49 preserves correlation, narrows both reports and exercises the nonzero covariance term. L at −.60 has over 15 normal SDs of separation after the critical value and spread correction.

For tau .80, order 50 of 10000 and the conservative beta-tail grid in the sizing module, approximate individual ratio misses are .001532 and .001625 at full and minimum admitted size. Union lower bounds are about .9747 for both the calibration family and all gates together. This uses no independence across targets, subsets or summaries. No expected red exemption, sequential looks or comparator claim. Re-evaluate with pilot dispersions and observed departures before declaring. Even 400 of 400 successes has exact 99% lower endpoint .9868, so the pilot alone cannot establish .99 yield or detection.

### Verified, no finding

- S uses the historical mix, C1 fits, no cluster or weights passed. Gaussian linear predictor variance is .89 + .16a² with mean −.4 + .7a. The separate tensor integral and 120/180-node checks cover this. S4000 and S16000 are descriptive, with expected low treated counts 18.2 and 72.8, outer 16.38 and 65.52, inner 14.56 and 58.24. Small counts are the intended stress. The pooled logistic model has the other arm and mixture component available.
- Table truth is .7(.2) + .3(.8) = .38 in both arms, ATE zero. SW expects 5.824 low treated events per inner training set. D, W, DA and D controls have at least 96 expected minority outcomes there. SW fixes allocation, so avoid generalizing its coverage to random mixtures. W and SW keep the wrong mechanism with the g guard. Residual regressions read the fitted indices. W's main-only perturbation probes the double repair. DA is descriptive. L's outcome index variance is five and its offset direction is orthogonal to the outcome index but aligned with treatment. Both arms have positive probability almost surely. This is a live estimated-index non-H1 control.
- Checked the public fit calls, folds, reduced roles, stored mechanism, ordinary leverage capture and paired bypass against the library. The warning oracle reconstructs the signed correction and unit-weight isotonic pooling independently, reads the raw ordering and bounded shape separately, and checks both labels and the additional reason. Raw counts, both floors, excess sensitivity, original and matched scales, paired bootstrap reselection, within-group SD and nonconverged numerical exits are accounted for.
- The primary, phase, draw, fold and bootstrap streams are separated. Tests cover historical states, collisions, mutated denominators, wrong scales, selection and covariance. Both ONCE additions in tests/tiers.py are needed for declaration tests. No exclusion or threshold relaxation. The driver rejects failed, wrong-provenance, duplicate and corrupt checkpoints and verifies smoke before pilot. Publication and red-cell diagnosis are specified in plan §5.

### Should-fix 1. Make the final backup status unambiguous

At the reviewed plans commit, rows/X314/pilot.sh:68–78 maps wait exits 0 and 10 to shell success and 11 and 12 to shell failure, while pilot-brief.md:35–37 describes four exits. In tools/wait_run.py:147–157 a failed terminal upload changes ckpt to failed but leaves finished at 10. The wrapper can then print an older snapshot. Independent count verification in the brief protects the evidence, but following the documented exit codes can cause repeated polling or miss a needed manual backup.

Give the operator separate, explicit process and backup outcomes. Require a newly confirmed successful terminal snapshot before accepting either phase. Document how to recover a failed upload for both phases without restarting the fit, and align the brief with the wrapper's actual exit codes. Recheck the corrected runner before dispatch. No change to scientific declaration, draws, gates or library required.

## Remediation

| Finding | Decision | Change |
| --- | --- | --- |
| Terminal upload | Adopted | c56b13c97cbf distinguishes process outcome from transfer outcome and requires a fresh receipt. ba37fe31ec80 documents the exit codes and both phases. Scientific declaration unchanged. |

Offline tests used synthetic records and a stub transport. Three cases passed, including failed terminal uploads and stale receipts. Synthetic Git checks preserved LF and rejected missing or changed prior records. No study ran.
