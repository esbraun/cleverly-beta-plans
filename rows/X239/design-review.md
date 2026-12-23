# X239 study design review: `composite-tmle-targets`

Reviewed at cleverly-tmle `270dd639` (2026-12-22), before any run. Read only; no study cell was run.

**Verdict: queue after fixes.** One blocker (the driver stops before the first fit), two should-fix (both are
declaration text), five nits. No law, learner, cell, size, seed or margin needs to change.

## Numbers

Counts are the expected smallest `(w, a)` cell at n = 3,000: rows, then the rarer outcome. "Pass" is the smallest
probability of one cell's checks, and "miss" its complement.

| family | setting | smallest pass, pilot values | smallest pass, best estimate | control power | smallest count |
| --- | --- | --- | --- | --- | --- |
| `interval_calibration` | `tables`, two arms | > 0.999 | > 0.999 (SE ratio 0.995 to 0.996) | untargeted 1.00 (ratio 5.0 to 9.6); shrunken SE and noise 1.00 | 108 / 21.6 |
| `interval_calibration` | `tables`, three arms | 0.998 (`mid`, 0.968) | > 0.999 (0.993 to 0.997) | untargeted 1.00 (5.6 to 11.1); shrunken SE and noise 1.00 | 81 / 17.2 |
| `interval_calibration` | `drift`, both laws | > 0.999 | > 0.999 (0.991 to 0.995) | none of its own | as above |
| `interval_calibration` | `saturated`, both laws | > 0.999 | > 0.999 (0.994 to 0.998) | none of its own | as above |
| `interval_calibration` | `guarded` | > 0.999 | pilot only (1.017 to 1.019) | none of its own | 81 / 17.2 |
| `target_bias` | all four | > 0.999 | > 0.999 (at most 0.04 SD) | untargeted `drift` 1.00 (smallest gap 1.60 SD, `ey[mid]`; margin 0.25) | as above |
| `corrected_mar_inference` | `outcome_drift` | > 0.999 | > 0.999 | `both_wrong` 1.00 (smallest gap 2.05 SD) | 81 / 17.2 |
| `corrected_mar_inference` | `mechanism_drift` | 0.982 (`rr`, coverage 0.9325) | 0.987 (`rr`, both pilots pooled, predictive) | same control | 81 / 17.2 |
| primaries, R = 2,000 | `tables`, `guarded` | > 0.999 | > 0.999 | none | as above |

**All gated cells together:** 0.969 at the pilot's values (union bound, reproduced), above 0.999 for a calibrated method,
and about 0.98 with my SE ratios and the uncertainty of the `mechanism_drift` pilot kept. All clear 0.90.

**The low `mid` ratios are noise.** I wrote a separate vectorized fit from cell counts. It agrees with the package on 18
paired comparisons (3 samples by 3 settings by 2 laws): estimates to 3e-6 SE, standard errors to 5e-4. On 600,000 fresh draws a
setting and law, `tables` reads 0.9947 for `ey[mid]`, 0.9947 for `ate[mid vs high]`, 0.9952 for the risk ratio and
0.9942 for the odds ratio. The pilot read 0.968 to 0.969, about 1.9 of its Monte Carlo SEs lower, on shared draws. Over 60
blocks of 10,000 draws, no calibration or bias cell of the three TMLE settings missed. So 0.969 is honest and slightly
pessimistic. The true ratios would also pass at R = 6,000 (miss 3e-5 for the lowest); R = 10,000 costs time only.

## Findings

### Blocker

**B1. The declared run stops before the first fit.** `tests/canonical/regenerate.py:1015` reads `study.PRIMARY_N`.
`canonical_composite_tmle_targets.py` defines `N` and no `PRIMARY_N`, so the run and its smoke both raise
`AttributeError`. I reproduced it with `--replicates 2`. No fits are lost, but a runner may not edit code.
*Fix:* add `PRIMARY_N = N`, and a design test that builds the driver's arguments (`regenerate._arguments`) for the study.
*Declaration:* no declared value changes; the commit to run does.

With that one name patched in a scratch script, the whole path ran: `publish_run`, primaries, properties, accounting,
manifest and copy, at 25 replicates a group. No step reads `registered()` or `descriptions.py` for this unregistered study.

### Should fix

**S1. The declared reading does not cover the primaries.** `regenerate.py` lists what a target needs (calibration, bias,
one-wrong cells, controls) and how each red family is read. It never mentions the primary truth gates, which are gated
and which the pass probability counts. Plan section 4 item 5 requires *all* gated cells of a target to pass. A red
primary would therefore be read after the result is known. The same gap holds for a cell turned red by failure accounting.
*Fix:* add two bullets. A target also needs its primary row to pass (`tables`, and `guarded` for the guarded pair), and a
red primary is a defect suspect. A cell red by failure accounting is diagnosed as a failed fit, and its target stays undeclared.
*Declaration:* yes, text only.

**S2. The `mechanism_drift` cells mostly score fits that the label calls sparse.** The wrong mechanism lowers the arm
count: 32 of 40 fresh fits at n = 3,000 carry `sparse_arm_plugin`, against 0 of 40 with correct tables and 0 of 20 with
`outcome_drift`. The plan's question is calibration "where the label applies", and `regenerate.py` makes these cells a
condition for declaring the guarded pair. The intervals scored are the ones reported (`ci` equals `plugin_interval` on all
100 fits), so the cells are valid as a robustness check, but they do not show it above the floor.
*Fix:* say so in the module docstring, in the "What a result licenses" paragraph and later in the row's limits. A larger n is not needed.
*Declaration:* yes, text only.

### Nits

- **N1.** The plan says at least 95% of fits read supported at n = 3,000. `saturated` on three arms gives 283 of 300 (94.3%);
  on two arms 295 of 300. Say "about 94% or more". No declaration change.
- **N2.** The `tables` untargeted controls sit at SE ratios of 5 to 11, so they show that a dropped fluctuation is caught, not
  that the band is sharp. The shrunken-SE and noise controls (ratio 0.70 and 0.71) carry the sharpness. Say it on the evidence page.
- **N3.** The `drift` untargeted rows publish `empirical_se` 0 beside a `standardized_bias` read on the targeted SD. The
  evidence page should name the scale.
- **N4.** A fit that does not converge is scored, not dropped, so it cannot leave a verdict. It is also not counted. All 48 guarded
  fits I checked converged (12 a configuration).
- **N5.** `mechanism_drift` is the weakest gate. Its 800-draw pilot alone gives a predictive pass of 0.87 for `rr`; pooled with
  the plan's 300 draws (coverage 0.967) it is 0.987. No change needed.

## What was checked and holds

1. **Law.** Truths and all 17 efficiency SDs match an independent enumeration of the observed support to 2e-15. The smallest
   composite probability is 0.0825 (two arms) and 0.07 (three arms), above the 0.01 bound. The smallest arm has 320 rows and 127 events.
2. **Controls.** `_scale_untargeted_bias` rewrites the margin, the standardized bias and both verdict columns before
   `bias_role_verdicts` reads them, and the accounting reads the same margin. In the scratch run the margins equal 0.25
   targeted SD, and a control at 0.1 SD fails (design test).
3. **Something to measure.** Targeting moves the median estimate by at least 0.65 SE on `tables` and 1.55 on `drift`. `saturated` alone
   would not show the fluctuation, which the plan states. Truths come from the law tables, and I recomputed them separately.
4. **Failures.** One planted failure a group was recorded against every fitted and derived cell. Above the bound every cell
   turned red; within it, worst cases applied. The declared rules and the study's verdicts agree on every row.
5. **Seeds.** The 74,800 property, 4,000 primary and 19,200 pilot seeds are distinct and share none with the parent's primaries. The
   parent's property streams use another root (20262301 and 20262302); I did not enumerate them.
6. **Readiness.** The guard accepts only `--output`, `--jobs` and `--fresh`; `HEAD` equals its upstream; the module list is
   complete for `test_study_provenance.py`; one R = 10,000 bootstrap takes 0.7 s and 0.3 GB. The design test passes (68).
7. **Nuisances.** No cell gates or labels a learner.

The scratch files were deleted.

## Remediation (cleverly-tmle cce94bbf, 2026-12-22)

| finding | fix |
| --- | --- |
| B1 | the study module names its size `PRIMARY_N`; `test_the_driver_reads_its_sizes` builds the driver's arguments; a 20-replicate smoke of the declared driver finished |
| S1 | the reading covers the primary rows and the cells that are red through the failure accounting |
| S2 | the driver docstring and the property module say that the one-wrong cells read robustness and that most `mechanism_drift` fits carry the sparse-arm status; the row's limits follow at registration |
| N1 | the plan says "about 94% or more" |
| N2, N3 | for the evidence page |
| N4, N5 | no change |
