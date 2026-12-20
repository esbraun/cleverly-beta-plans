# D · Does the default cross-fitted band cover a larger family?

**Hold for independent preflight and coordinator release.** One fixed [probe](../probes/D/band_targets.py), library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, clean approved plans revision. The operating question is what the public band itself claims when the user adds an unmeasured member. No calibration estimate, registered study regeneration or historical sample.

## Evidence to distinguish

* The guide `docs/user-guide/inference.md:244–272` gives the band its own evidence label. The T02.binary mapping in `src/cleverly/_support_rows.py:366–374,9344–9348` identifies `default_fit`. `tests/studies/default_bands.py:57–59,97–104,313–322,335–365` names its seven members, sample size, default multiplier and public estimator. `tests/studies/default_band_properties.py:187–198` distinguishes the ten-member **in-sample** ordinary fit. Their respective pointwise-control and joint checks are `tests/canonical/default_bands/properties.csv:14–15,36–37`. The seven-member joint calibration recorded 0.951667 coverage at n = 1,000 over 2,400 samples. The in-sample cell measures a different fit.
* The ten individual CV targets at `tests/canonical/tmle3_cvtmle/summary.csv:2–11` include the observed mean, population attributable risk and population attributable fraction. `tests/studies/canonical_cvtmle.py:47–48,134–139,177,203–221` uses fixed propensity bounds and simultaneous intervals off. Its marginals cannot establish calibration of the maximum over a larger set. The fit configuration in this probe retains the default automatic bounds throughout.
* See `src/cleverly/_support.py:1903–1915,4757–4809`, `estimators/tmle.py:1796–1806,1823–1830,5086–5181` and `inference/multiplier.py:406–409,950–974`. P4 adds new components to the simultaneous statistic. The membership given to the multiplier routine can change while the support check sees only a collection of individually supported records, their fit classification and the option and shape checks. Examine any additional cited evidence or qualification before judging. A valid asymptotic argument for a larger family would be distinct from a registered measurement.
* [EFA-088 and 089](../../external-follow-up-audit-findings.md#efa-088-point-contrasts-receive-measured-support-for-two-unmeasured-functions-of-arm-risks) used post-fit functions and table export on a three-fold pair of means. The independent T01 comparison changed multiplier kind. [EFA-045 and 046](../Band-results.md) concern the direct repeated-band helper. EFA-021–023 concern dose, EFA-027 a study control, and PJ1/LJ1 placebo randomizes treatment. This comparison uses the fitted T02 joint support record at the studied draw count and default reference. There is no custom function, table-based label inference or repeated-split helper.

## Fixed cases and controls

Use one fresh n = 1,000 binary sample from `default_bands.draw_from_seed`, seed 78037. Match `default_bands.fit_cleverly` with two logistic learners, C = 1e6, lbfgs, max_iter = 2,000, fit seed 0, ten pooled folds, automatic bounds, alpha .05, Mammen multipliers, logit band scale and normal reference. Preserve all defaults except the stated changes.

| Case | Requested family | Draws | Expected scope |
|---|---|---:|---|
| default | ate, att, atc, ey1, ey0, rr, or | 10,000 | Measured positive anchor, supported |
| plus_ey_obs | Original seven plus ey_obs | 10,000 | Inspect the grant after adding only the observed mean |
| plus_par | Original seven plus par | 10,000 | Inspect the grant after adding only the attributable difference |
| plus_paf | Original seven plus paf | 10,000 | Inspect the grant after adding only the attributable fraction |
| plus_three | Original seven plus all three P4 members | 10,000 | Inspect the combined grant |
| draw_control | Original seven | 9,999 | Experimental on the draw count, with individual labels unchanged |

Require the measured anchor and the draw-only withdrawal to distinguish the options. The draw control is a separate case. It contributes no evidence that extending the family changes the label. All four membership comparisons use exactly 10,000 draws on both sides. Require one complete ten-fold partition, identical assignments, the seven matching point estimates, SEs and pointwise interval endpoints within absolute 1e−10, and a passed shifted-fold discriminator. Require exact requested names in the points and joint endpoints and rejection of a synthetic family missing the last requested member. Check influence-curve status, individual T02.binary support, finite ordered intervals, band settings and positive finite critical values. Inspect both summaries, reasons, limits, stored and emitted warnings and any error. Missing, refused, separately qualified or experimental members cannot prove a silent extension. A failed control or changed common point fit requires separate adjudication.

Read the critical-value difference and maximum displacement of common band endpoints against the anchor. For a claim of changed displayed inference require a common endpoint difference above 1e−8. The membership itself determines which questions the simultaneous statement covers, even if its rounded critical value is unchanged. One draw of the data gives no estimate of coverage, and wider bands alone are expected. An affirmative unsupported extension merits independent challenge under §§2.3 and 6 before assigning a finding.

## Mechanical capsule

After review use the [VM guide](../../../guide/study-vm.md), one fresh private eight-vCPU, 32 GiB GCP VM, one-hour lease, clean unused prefix, preview, slot and spend checks. From this audit directory at the approved revision run

```bash
bash briefs/short.sh support-band-targets "$REV"
```

The coordinator adds process-group cleanup and this single dispatcher arm before release

```bash
one band-targets runs/evidence/band-targets 600 -I probes/D/band_targets.py "$root"
```

Use the support job's test fixtures and locked dev Python 3.13 environment, one native thread and 3 GiB available-memory guard. Expect minutes, 600-second probe timeout. Stay active and poll in the foreground every few minutes until termination. Verify both archived packets and hashes, status zero, empty stderr, eight JSONL records (start, six fits, end), clean library tree and no surviving processes. Inspect every fit regardless of exit code. Preserve `runs/wave-support-band-targets.txt` and `runs/evidence/band-targets.{jsonl,status,stderr,time}`. The coordinator commits and pushes all verified checkpoints including partials to the audit branch. On interruption reconcile deposits first, with only unstarted work eligible for separately reviewed resumption. Keep every observation and seed fixed. Verify VM and disk retirement.
