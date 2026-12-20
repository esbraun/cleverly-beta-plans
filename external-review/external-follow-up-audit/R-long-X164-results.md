# R · X164-F5 after the cumulative-bound change

**The historical diagnostic reproduces under the old numeric bound.
The same diagnostic shortfall did not recur with the automatic
bound at the tested 32,000-person setting.** At 32,000 people, the never-regimen plug-in
coverage was .924–.926 under the old bound and .954–.956 under auto.
Every horizon-five result was experimental. Auto issued too few never
and contrast intervals at 8,000 to estimate their public coverage.
There is no supported coverage verdict and no clearance of the original
large-sample plateau.

**The numeric variant changes access to inference as documented.** Entering
the resolved auto bound as numbers left all points and diagnostic SEs and
limits identical. It exposed many more experimental intervals. On the
8,000-person law, auto improved diagnostic coverage for never and contrast
relative to the old bound, at a small, measurable cost in RMSE. This
misses the earlier finding's RMSE objective. The registered study uses a
different gate. A separate [documentation finding](#r-x164-01-the-cumulative-bound-page-misidentifies-the-learners-tested)
concerns which learners that study actually tested.

## Evidence and scope

- Library [e42b72ba6b8aea7dde178f4c02ab8eb85654a62e][pin], source checkout.
  [Declaration](R-long-sampling.md), [excluded pilot and scope decision](R-long-sampling-results.md),
  [assignments](briefs/R-long-sampling-x164.md), [readout brief](briefs/R-long-read164.md).
  The [audit probe](probes/R/long_sampling.py#L208-L287) follows the
  [historical law][law] and [q05 driver][q05].
- Worker plans `89e12e53d3abb79a8ae1d79d8271e8552b6fa438`, readout plans
  `5e62803be7d57e08c4b5be6909236a4e9c0ad4bf`, deposit
  `dd81304a3761f7c9ff820a507b5c566c497b3c17`.
  [GCP environment](runs/wave-long-read164.txt) on Debian 12 x86_64,
  eight vCPUs, 31 GiB reported, Python 3.13.18, cleverly 0.2.11,
  NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1 and scikit-learn 1.9.1.
  Native pools used one thread each.
- The coordinator verified all eight workers and packets. The
  [reader](probes/R/long_sampling_read164.py) reconciled both digest
  ledgers, 40 commands, 1,800 chunks, 3,800 paired frames and 45,600
  attempts. Every attempt returned. Zero refusals, crashes, inventory
  holds, failed controls or unexpected labels. See [status](runs/R-long-x164/read164.status)
  and [full summary][read], lines 1–11 and 1039. No new fits or tests
  enter this interpretation.
- The [pre-outcome scope decision](R-long-sampling-results.md#main-design-for-review-only)
  retained historical q05 and the 8k numeric variant. It omitted the
  independent 32k and 128k ladder and the rare, dense and 2k coverage
  experiments because the five-node key is ineligible. The dense pilot
  exercised both favored regimes and the rare pilot reached inverse
  weights over 1,000. Neither supplies calibration evidence. There was no
  allocation of unused tests to experimental or diagnostic results.

| Stream | n | Frame and fit seeds | Paired bound arms | Frames | Fits |
| --- | ---: | --- | --- | ---: | ---: |
| Historical q05 | 32,000 | 220000…220799 | auto, old, small | 800 | 9,600 |
| Fresh numeric twin | 8,000 | 30300000…30302999 | auto, old, explicit | 3,000 | 36,000 |

Each frame crosses LTMLE and SDR with one fold (in sample) and five
folds. Both regimes use the same data and split within an arm comparison.
This is the A1 law, a repeated nonabsorbing binary outcome with time-varying
confounding and dropout. The [fit](probes/R/long_sampling.py#L257-L287)
uses `Repeated(Y1…Y5)`, W at baseline, L at each visit, C for retention,
never as reference, logistic regressions with max_iter=1000 for outcome,
treatment and censoring, linear pseudo-outcome regression and no simultaneous
band. Only the **bound** is left at its default in auto. Old is (.01,1),
small is (1e−6,1), and explicit supplies the exact pair
(min(.01,5/(√n log n)),1).

Under intervention and retention through visit five, the truth for always
is .7534770399362374, never .5611915527797886 and always minus never
.19228548715644878. The reader cross-checked enumeration and forward
recursion by independent backward recursion and quadrature. Deleting the
Y lag moves never to .4422038787169275. The old four-million-draw truth
has simulation error. This replay checks the historical pattern using
the original seeds and independently evaluated targets. It makes no
claim of bitwise identity across library revisions.

| Stream and regimen | Uncensored followers, min / median / max | Median true share below .01 | Largest true inverse, min / median / max |
| --- | --- | ---: | --- |
| q05 always | 1615 / 1739 / 1852 | .00171 | 85.95 / 139.08 / 596.03 |
| q05 never | 636 / 743 / 826 | .05710 | 194.37 / 362.53 / 1939.88 |
| Twin always | 373 / 434 / 507 | .00212 | 53.27 / 100.77 / 866.00 |
| Twin never | 140 / 185 / 233 | .05585 | 104.07 / 242.66 / 2288.54 |

True follower probabilities include treatment and retention. The status
reads **fitted** cumulative probabilities on scored rows.

## Eligibility and interval selection

The [support key][key] carries one treatment arity per node. The nearest
rows were G27 for in-sample LTMLE, G02 for five-fold LTMLE and
G38.in_sample or G38.cross_fitted for SDR. [G27][g27] and [G38][g38]
require three binary decisions. G02 also differed on family. The
[cumulative-bound study][nolabel] licenses no support row. Each
supported-issued denominator was zero, a gap of 500. The .0002
primary screen therefore had no eligible comparison. No near-line
request, 4R confirmation or pooling applies.

The [documented rule][trunc-doc] and [implementation][trunc] withhold
when more than 5% of any relevant scored node is clipped (T1). Auto
alone adds T2 when a bounded prefix is below .01 and the relative SD
of the estimated variance exceeds .125. The [contrast][inherit] also
inherits either blocked level. The reader classifies in order T1, T2,
then inheritance alone. Each withheld estimate had
`truncated_cumulative_plugin` status and a fit-level `PositivityWarning`.
All issued estimates had `influence_curve` status. The levels used
`range_logit` and the contrast used `mover`. The [probe](probes/R/long_sampling.py#L114-L149)
checked public CI and SE against stored diagnostics on issuance, and
`CapabilityError` on both public accesses when withheld.

| Stream across all arms | T1 | T2 | Inheritance alone | Issued | False issuances if every diagnostic were counted |
| --- | ---: | ---: | ---: | ---: | ---: |
| q05 | 5,124 | 1,198 | 775 | 21,703 | 7,097 |
| Twin | 16,176 | 24,298 | 4,363 | 63,163 | 44,837 |

These are parameter records. The three estimates of one fit are dependent.
The [readout][read] preserves warning events by class and state, exact
mask membership counts, issued and withheld diagnostics, and common-arm
intersections separately. For each rate the tables use hits/m, fraction
(Monte Carlo SE) and 95% exact Clopper–Pearson limits unless indicated.
Coverage uses inclusive unrounded endpoints. Below 500, give m and the
gap to 500 only. Even above 1,600 the experimental label prevents a
supported verdict.

Paired coverage and issuance changes use the sample SD of within-frame
indicator differences divided by √m. Other paired errors and intervals
are bootstrap SDs and 99% percentile limits, using 10,000 whole-frame
resamples per stream, seeds 2220000 and 32300000, common indices and
masks reapplied. The [performance and paired records][read] include
the full bias, bias MCSE, SD, mean SE, SE ratio, signed standardized
bias, RMSE, bootstrap uncertainties and mutation results on every
eligible mask. An SE ratio is mean SE divided by empirical SD. Changes
between differently selected marginal groups have no paired interpretation.

## Historical 32k replay

The [earlier finding](../library-audit-2026-12-06/findings/X164-F5.md)
and [original 800-draw output][old800] reported in-sample never
coverage .92625 under the then-default .01 for both estimators, with
SE ratios .914 and .915. Today's diagnostic readings under that same
numeric bound are .92375 (.00938) for LTMLE and .92625 (.00924) for
SDR, with corresponding ratios .91399 and .91505. Under small, the
replay gives .95250 (.00752) and .95375 (.00743), matching the earlier
rates. Under auto they are both .95375 (.00743). The old numeric arm now
issues only 164 of 800 in-sample never intervals, 336 short of a public
coverage reading. Treating all 800 diagnostics as issued would recreate
the historical comparison under the wrong status.

For the [historical 400-frame five-fold LTMLE slice][old400], all fits
returned. Counts below are for fidelity alone. Even a full set of 400
is 100 short. The 800-frame five-fold comparisons below include those
frames and are descriptive.

| Bound | Always issued / withheld | Never issued / withheld | Contrast issued / withheld |
| --- | ---: | ---: | ---: |
| Auto | 359 / 41 | 306 / 94 | 274 / 126 |
| Old | 400 / 0 | 89 / 311 | 89 / 311 |
| Small | 400 / 0 | 400 / 0 | 400 / 0 |

### Did the bound matter?

In **every** estimator and fold setting, old clipped at least one scored
never prefix in all 800 fits. Small clipped none on either regime.
The old-minus-small diagnostic SE-ratio deficit for never exceeded two
paired MCSE in every setting. Always had no paired coverage change and
negligible SE-ratio changes. Under the old bound the never point estimator
also had lower RMSE. The controlled comparison implicates the bound on
this law. It cannot isolate a particular influence-curve term or establish
a plateau as n increases.

| Estimator, folds, target | Old − small coverage (MCSE) | SE-ratio change (MCSE) [99%] | RMSE change (MCSE) [99%] |
| --- | ---: | --- | --- |
| LTMLE 1 always | 0.00000 (0.00000) | 0.00013 (0.00200) [-0.00492, 0.00545] | -0.00010 (0.00002) [-0.00016, -0.00004] |
| LTMLE 1 never | -0.02875 (0.00689) | -0.10201 (0.01206) [-0.13494, -0.07293] | -0.00150 (0.00027) [-0.00219, -0.00080] |
| LTMLE 1 contrast | -0.02375 (0.00644) | -0.07749 (0.01087) [-0.10616, -0.05046] | -0.00142 (0.00028) [-0.00214, -0.00069] |
| LTMLE 5 always | 0.00000 (0.00000) | -0.00017 (0.00204) [-0.00538, 0.00526] | -0.00010 (0.00002) [-0.00016, -0.00004] |
| LTMLE 5 never | -0.03125 (0.00710) | -0.10256 (0.01234) [-0.13582, -0.07286] | -0.00164 (0.00028) [-0.00233, -0.00091] |
| LTMLE 5 contrast | -0.02625 (0.00667) | -0.07751 (0.01112) [-0.10711, -0.05021] | -0.00156 (0.00029) [-0.00229, -0.00081] |
| SDR 1 always | 0.00000 (0.00000) | 0.00026 (0.00200) [-0.00476, 0.00557] | -0.00010 (0.00002) [-0.00016, -0.00004] |
| SDR 1 never | -0.02750 (0.00723) | -0.10082 (0.01194) [-0.13352, -0.07236] | -0.00155 (0.00027) [-0.00223, -0.00085] |
| SDR 1 contrast | -0.03000 (0.00653) | -0.07620 (0.01073) [-0.10449, -0.04983] | -0.00147 (0.00028) [-0.00218, -0.00076] |
| SDR 5 always | 0.00000 (0.00000) | 0.00003 (0.00205) [-0.00516, 0.00546] | -0.00010 (0.00002) [-0.00017, -0.00004] |
| SDR 5 never | -0.03000 (0.00700) | -0.10028 (0.01223) [-0.13325, -0.07110] | -0.00172 (0.00028) [-0.00241, -0.00100] |
| SDR 5 contrast | -0.03000 (0.00677) | -0.07545 (0.01100) [-0.10444, -0.04853] | -0.00164 (0.00029) [-0.00237, -0.00091] |

On the same frames, auto improved never and contrast diagnostic
coverage over old. Few frames received a public interval under both
bounds. The last column shows coverage of the diagnostics the old arm
**withheld**, a separate selection from the common issued sample.

| Estimator, folds, target | Auto − old diagnostic coverage (MCSE) | RMSE change (MCSE) | Common issued | Old withheld diagnostics, coverage (MCSE) [95%] |
| --- | --- | --- | ---: | --- |
| LTMLE 1 never | 0.03000 (0.00677) | 0.00095 (0.00022) | 139, gap 361 | 588/636 0.92453 (0.01047) [0.90118, 0.94383] |
| LTMLE 1 contrast | 0.02750 (0.00630) | 0.00090 (0.00023) | 127, gap 373 | 592/636 0.93082 (0.01006) [0.90824, 0.94929] |
| LTMLE 5 never | 0.03000 (0.00700) | 0.00104 (0.00023) | 128, gap 372 | 596/645 0.92403 (0.01043) [0.90081, 0.94327] |
| LTMLE 5 contrast | 0.02750 (0.00655) | 0.00100 (0.00024) | 118, gap 382 | 601/645 0.93178 (0.00993) [0.90950, 0.95000] |
| SDR 1 never | 0.02750 (0.00723) | 0.00099 (0.00022) | 140, gap 360 | 589/636 0.92610 (0.01037) [0.90294, 0.94520] |
| SDR 1 contrast | 0.02875 (0.00642) | 0.00094 (0.00023) | 129, gap 371 | 591/636 0.92925 (0.01017) [0.90647, 0.94793] |
| SDR 5 never | 0.03000 (0.00677) | 0.00111 (0.00023) | 127, gap 373 | 597/645 0.92558 (0.01033) [0.90254, 0.94462] |
| SDR 5 contrast | 0.02750 (0.00630) | 0.00107 (0.00024) | 117, gap 383 | 602/645 0.93333 (0.00982) [0.91125, 0.95134] |

### Historical repair criteria under auto

“Inside” requires the 95% coverage interval to be wholly at least .935.
The SE-ratio and signed bias/SD bands are [.93,1.07] and [−.1,.1].
**Both band checks are unresolved on every row below.** Each 99%
interval overlaps a boundary. All-return coverage clears its descriptive
line while issued coverage straddles it. On the selected issued samples,
absolute standardized bias point estimates exceed .1. The 800 original
frames cannot clear the 1,600 requirement. The 128k benchmark remains
unmeasured in this audit.

| Estimator, folds, target | Denominator | m | Coverage ≥.935 | SE ratio (MCSE) [99%] | Signed bias/SD (MCSE) [99%] |
| --- | --- | ---: | --- | --- | --- |
| LTMLE 1 never | all | 800 | inside | 1.02379 (0.02620) [0.96007, 1.09540] | -0.08324 (0.03567) [-0.17523, 0.01040] |
| LTMLE 1 never | issued | 637 | unresolved | 1.00411 (0.02806) [0.93492, 1.08463] | -0.11603 (0.04014) [-0.22161, -0.01333] |
| LTMLE 1 contrast | all | 800 | inside | 1.01239 (0.02668) [0.94870, 1.08707] | 0.09914 (0.03580) [0.00823, 0.19381] |
| LTMLE 1 contrast | issued | 574 | unresolved | 0.99866 (0.03029) [0.92574, 1.08521] | 0.15163 (0.04237) [0.04595, 0.26378] |
| LTMLE 5 never | all | 800 | inside | 1.03507 (0.02648) [0.97094, 1.10736] | -0.07635 (0.03564) [-0.16779, 0.01670] |
| LTMLE 5 never | issued | 617 | unresolved | 1.01112 (0.02828) [0.94364, 1.08927] | -0.11410 (0.04080) [-0.21928, -0.00931] |
| LTMLE 5 contrast | all | 800 | inside | 1.02055 (0.02689) [0.95623, 1.09583] | 0.09367 (0.03577) [0.00166, 0.18748] |
| LTMLE 5 contrast | issued | 551 | unresolved | 1.00454 (0.03146) [0.92955, 1.09400] | 0.14855 (0.04323) [0.04094, 0.25873] |
| SDR 1 never | all | 800 | inside | 1.02355 (0.02621) [0.95965, 1.09528] | -0.08357 (0.03567) [-0.17570, 0.01063] |
| SDR 1 never | issued | 637 | unresolved | 0.99969 (0.02798) [0.93116, 1.07996] | -0.12014 (0.04016) [-0.22724, -0.01712] |
| SDR 1 contrast | all | 800 | inside | 1.01185 (0.02667) [0.94781, 1.08635] | 0.09956 (0.03581) [0.00818, 0.19414] |
| SDR 1 contrast | issued | 574 | unresolved | 0.98799 (0.03037) [0.91582, 1.07610] | 0.15376 (0.04236) [0.04777, 0.26376] |
| SDR 5 never | all | 800 | inside | 1.03591 (0.02652) [0.97182, 1.10916] | -0.07636 (0.03565) [-0.16751, 0.01738] |
| SDR 5 never | issued | 613 | unresolved | 1.00884 (0.02821) [0.94151, 1.08656] | -0.11519 (0.04092) [-0.22066, -0.00991] |
| SDR 5 contrast | all | 800 | inside | 1.02137 (0.02692) [0.95714, 1.09682] | 0.09365 (0.03579) [0.00188, 0.18722] |
| SDR 5 contrast | issued | 547 | unresolved | 1.00331 (0.03146) [0.92778, 1.09264] | 0.14730 (0.04337) [0.03922, 0.25835] |

<details>
<summary>32k coverage by arm and target, including always</summary>

The first coverage, SE ratio and RMSE use every returned diagnostic.
The last column uses only issued experimental intervals. Parentheses
give MCSE. For old and small the SE-ratio and signed-bias benchmarks
on never and contrast also remain unresolved wherever estimable.
Old diagnostic coverage overlaps .935 throughout. Small clears it
except for in-sample LTMLE contrast, which overlaps it.

| Estimator, folds, target | Bound | Diagnostic coverage [95%] | SE ratio | RMSE | Issued coverage [95%] |
| --- | --- | --- | --- | --- | --- |
| LTMLE 1 always | auto | 757/800 0.94625 (0.00797) [0.92828, 0.96083] | 1.01523 (0.02657) | 0.01123 (0.00029) | 683/721 0.94730 (0.00832) [0.92837, 0.96244] |
| LTMLE 1 always | old | 757/800 0.94625 (0.00797) [0.92828, 0.96083] | 1.01529 (0.02659) | 0.01113 (0.00029) | same, all issued |
| LTMLE 1 always | small | 757/800 0.94625 (0.00797) [0.92828, 0.96083] | 1.01517 (0.02656) | 0.01123 (0.00029) | same, all issued |
| LTMLE 1 never | auto | 763/800 0.95375 (0.00743) [0.93681, 0.96723] | 1.02379 (0.02620) | 0.02203 (0.00055) | 605/637 0.94976 (0.00865) [0.92982, 0.96539] |
| LTMLE 1 never | old | 739/800 0.92375 (0.00938) [0.90313, 0.94118] | 0.91399 (0.02247) | 0.02108 (0.00051) | m=164, gap 336 |
| LTMLE 1 never | small | 762/800 0.95250 (0.00752) [0.93538, 0.96617] | 1.01600 (0.02624) | 0.02258 (0.00058) | same, all issued |
| LTMLE 1 contrast | auto | 762/800 0.95250 (0.00752) [0.93538, 0.96617] | 1.01239 (0.02668) | 0.02501 (0.00065) | 544/574 0.94774 (0.00929) [0.92623, 0.96446] |
| LTMLE 1 contrast | old | 740/800 0.92500 (0.00931) [0.90451, 0.94228] | 0.92810 (0.02352) | 0.02412 (0.00061) | m=164, gap 336 |
| LTMLE 1 contrast | small | 759/800 0.94875 (0.00780) [0.93111, 0.96297] | 1.00560 (0.02666) | 0.02553 (0.00067) | same, all issued |
| LTMLE 5 always | auto | 758/800 0.94750 (0.00789) [0.92969, 0.96190] | 1.02247 (0.02703) | 0.01124 (0.00029) | 680/717 0.94840 (0.00826) [0.92957, 0.96341] |
| LTMLE 5 always | old | 758/800 0.94750 (0.00789) [0.92969, 0.96190] | 1.02222 (0.02702) | 0.01114 (0.00029) | same, all issued |
| LTMLE 5 always | small | 758/800 0.94750 (0.00789) [0.92969, 0.96190] | 1.02239 (0.02702) | 0.01125 (0.00029) | same, all issued |
| LTMLE 5 never | auto | 764/800 0.95500 (0.00733) [0.93824, 0.96829] | 1.03507 (0.02648) | 0.02223 (0.00056) | 587/617 0.95138 (0.00866) [0.93131, 0.96696] |
| LTMLE 5 never | old | 740/800 0.92500 (0.00931) [0.90451, 0.94228] | 0.92402 (0.02285) | 0.02119 (0.00052) | m=155, gap 345 |
| LTMLE 5 never | small | 765/800 0.95625 (0.00723) [0.93968, 0.96934] | 1.02658 (0.02644) | 0.02283 (0.00058) | same, all issued |
| LTMLE 5 contrast | auto | 764/800 0.95500 (0.00733) [0.93824, 0.96829] | 1.02055 (0.02689) | 0.02525 (0.00065) | 522/551 0.94737 (0.00951) [0.92528, 0.96447] |
| LTMLE 5 contrast | old | 742/800 0.92750 (0.00917) [0.90728, 0.94449] | 0.93570 (0.02388) | 0.02425 (0.00061) | m=155, gap 345 |
| LTMLE 5 contrast | small | 763/800 0.95375 (0.00743) [0.93681, 0.96723] | 1.01320 (0.02684) | 0.02581 (0.00068) | same, all issued |
| SDR 1 always | auto | 757/800 0.94625 (0.00797) [0.92828, 0.96083] | 1.01447 (0.02653) | 0.01124 (0.00029) | 684/722 0.94737 (0.00831) [0.92847, 0.96249] |
| SDR 1 always | old | 757/800 0.94625 (0.00797) [0.92828, 0.96083] | 1.01467 (0.02655) | 0.01114 (0.00029) | same, all issued |
| SDR 1 always | small | 757/800 0.94625 (0.00797) [0.92828, 0.96083] | 1.01441 (0.02652) | 0.01124 (0.00029) | same, all issued |
| SDR 1 never | auto | 763/800 0.95375 (0.00743) [0.93681, 0.96723] | 1.02355 (0.02621) | 0.02203 (0.00055) | 604/637 0.94819 (0.00878) [0.92801, 0.96407] |
| SDR 1 never | old | 741/800 0.92625 (0.00924) [0.90590, 0.94339] | 0.91505 (0.02250) | 0.02105 (0.00051) | m=164, gap 336 |
| SDR 1 never | small | 763/800 0.95375 (0.00743) [0.93681, 0.96723] | 1.01586 (0.02619) | 0.02259 (0.00058) | same, all issued |
| SDR 1 contrast | auto | 763/800 0.95375 (0.00743) [0.93681, 0.96723] | 1.01185 (0.02667) | 0.02502 (0.00065) | 544/574 0.94774 (0.00929) [0.92623, 0.96446] |
| SDR 1 contrast | old | 740/800 0.92500 (0.00931) [0.90451, 0.94228] | 0.92898 (0.02354) | 0.02408 (0.00061) | m=164, gap 336 |
| SDR 1 contrast | small | 764/800 0.95500 (0.00733) [0.93824, 0.96829] | 1.00518 (0.02662) | 0.02555 (0.00067) | same, all issued |
| SDR 5 always | auto | 758/800 0.94750 (0.00789) [0.92969, 0.96190] | 1.02245 (0.02698) | 0.01125 (0.00029) | 680/717 0.94840 (0.00826) [0.92957, 0.96341] |
| SDR 5 always | old | 758/800 0.94750 (0.00789) [0.92969, 0.96190] | 1.02239 (0.02699) | 0.01115 (0.00029) | same, all issued |
| SDR 5 always | small | 758/800 0.94750 (0.00789) [0.92969, 0.96190] | 1.02236 (0.02698) | 0.01125 (0.00029) | same, all issued |
| SDR 5 never | auto | 765/800 0.95625 (0.00723) [0.93968, 0.96934] | 1.03591 (0.02652) | 0.02224 (0.00056) | 584/613 0.95269 (0.00857) [0.93276, 0.96809] |
| SDR 5 never | old | 741/800 0.92625 (0.00924) [0.90590, 0.94339] | 0.92705 (0.02294) | 0.02114 (0.00052) | m=155, gap 345 |
| SDR 5 never | small | 765/800 0.95625 (0.00723) [0.93968, 0.96934] | 1.02733 (0.02640) | 0.02286 (0.00058) | same, all issued |
| SDR 5 contrast | auto | 765/800 0.95625 (0.00723) [0.93968, 0.96934] | 1.02137 (0.02692) | 0.02526 (0.00065) | 519/547 0.94881 (0.00942) [0.92687, 0.96572] |
| SDR 5 contrast | old | 743/800 0.92875 (0.00909) [0.90867, 0.94559] | 0.93856 (0.02395) | 0.02419 (0.00061) | m=155, gap 345 |
| SDR 5 contrast | small | 767/800 0.95875 (0.00703) [0.94255, 0.97144] | 1.01401 (0.02682) | 0.02584 (0.00067) | same, all issued |

</details>

## Fresh 8k numeric variant

The auto and explicit arms matched **exactly** in resolved bounds,
point, diagnostic SE and diagnostic endpoints for every pair. Explicit
alone issued on 28,661 target records, 24,298 classed T2 and 4,363
inherited only. None changed the other way. In-sample LTMLE never, for
example, went from 70 to 2,992 intervals on the same 3,000 datasets.
By [design][trunc], manually copying the numbers removes the auto-only
test. To reproduce the inference policy, retain the original
`g_bounds_spec` as well as the [resolved pair][config]. The availability change follows the documented
rule even though the underlying data and estimates stay fixed.

Each row below has 3,000 attempts with both fits returned, so the
all-attempt and both-returned changes coincide. The final column is
explicit minus auto (paired MCSE) with the exact 95% limits for the
explicit-only fraction. Those limits describe that discordant cell.
The reverse cell was observed zero times.

| Estimator, folds, target | Both issued | Explicit only | Auto only | Neither | Issuance change (MCSE) [explicit-only 95%] |
| --- | ---: | ---: | ---: | ---: | --- |
| LTMLE 1 always | 1766 | 1234 | 0 | 0 | 0.41133 (0.00899) [0.39365, 0.42919] |
| LTMLE 1 never | 70 | 2922 | 0 | 8 | 0.97400 (0.00291) [0.96766, 0.97940] |
| LTMLE 1 contrast | 43 | 2949 | 0 | 8 | 0.98300 (0.00236) [0.97771, 0.98732] |
| LTMLE 5 always | 1656 | 1344 | 0 | 0 | 0.44800 (0.00908) [0.43010, 0.46601] |
| LTMLE 5 never | 50 | 2941 | 0 | 9 | 0.98033 (0.00254) [0.97470, 0.98500] |
| LTMLE 5 contrast | 32 | 2959 | 0 | 9 | 0.98633 (0.00212) [0.98150, 0.99018] |
| SDR 1 always | 1780 | 1220 | 0 | 0 | 0.40667 (0.00897) [0.38902, 0.42449] |
| SDR 1 never | 74 | 2918 | 0 | 8 | 0.97267 (0.00298) [0.96618, 0.97820] |
| SDR 1 contrast | 47 | 2945 | 0 | 8 | 0.98167 (0.00245) [0.97620, 0.98616] |
| SDR 5 always | 1669 | 1331 | 0 | 0 | 0.44367 (0.00907) [0.42578, 0.46166] |
| SDR 5 never | 52 | 2939 | 0 | 9 | 0.97967 (0.00258) [0.97396, 0.98441] |
| SDR 5 contrast | 32 | 2959 | 0 | 9 | 0.98633 (0.00212) [0.98150, 0.99018] |

### Historical 8k trade-off

On all 3,000 frames per comparison, auto minus old never and contrast
diagnostic coverage improved. No target's coverage deteriorated by
more than two paired MCSE. **RMSE increased by more than two paired
MCSE in every all-return comparison**, including always. This misses
the old X164-F5 objective. The common issued samples for never and
contrast remain too small for either comparison. The estimable
always intersections show no such deterioration. The last column
gives common issued m, coverage change (MCSE), RMSE change (MCSE),
or the gap.

| Estimator, folds, target | All diagnostic coverage change (MCSE) | All-return RMSE change (MCSE) [99%] | Common issued only |
| --- | ---: | --- | --- |
| LTMLE 1 always | 0.00033 (0.00033) | 0.00007 (0.00002) [0.00001, 0.00013] | 1766, 0.00000 (0.00000), -0.00003 (0.00001) |
| LTMLE 1 never | 0.02033 (0.00298) | 0.00066 (0.00012) [0.00036, 0.00096] | m=52, gap 448 |
| LTMLE 1 contrast | 0.01400 (0.00261) | 0.00063 (0.00012) [0.00032, 0.00094] | m=34, gap 466 |
| LTMLE 5 always | 0.00033 (0.00033) | 0.00008 (0.00003) [0.00001, 0.00014] | 1656, 0.00000 (0.00000), -0.00003 (0.00001) |
| LTMLE 5 never | 0.02067 (0.00303) | 0.00091 (0.00013) [0.00059, 0.00125] | m=37, gap 463 |
| LTMLE 5 contrast | 0.01733 (0.00261) | 0.00088 (0.00013) [0.00054, 0.00122] | m=22, gap 478 |
| SDR 1 always | -0.00067 (0.00082) | 0.00007 (0.00002) [0.00001, 0.00013] | 1780, -0.00056 (0.00056), -0.00003 (0.00001) |
| SDR 1 never | 0.02133 (0.00299) | 0.00066 (0.00011) [0.00037, 0.00096] | m=56, gap 444 |
| SDR 1 contrast | 0.01333 (0.00248) | 0.00064 (0.00012) [0.00033, 0.00094] | m=37, gap 463 |
| SDR 5 always | 0.00067 (0.00067) | 0.00008 (0.00003) [0.00002, 0.00015] | 1669, 0.00000 (0.00000), -0.00002 (0.00001) |
| SDR 5 never | 0.01733 (0.00281) | 0.00100 (0.00013) [0.00068, 0.00134] | m=38, gap 462 |
| SDR 5 contrast | 0.01767 (0.00258) | 0.00096 (0.00013) [0.00062, 0.00130] | m=22, gap 478 |

The [registered C4 gate][gates] compares in-sample coverage, SE ratio
and bias. Its [relative lines][c4] allow losses up to the larger of
three paired MCSE or .005 for coverage, two paired MCSE or .01 for SE ratio,
and two paired MCSE or .02 SD for bias. The [RMSE ratio][ratio-reading] is a
separate descriptive reading. The pinned [C4 artifact][prior-rmse]
already reports auto/old RMSE ratios around 1.015–1.020. The
[1.1000 margin][external] is for external comparisons. A detectable
increase alone cannot establish inferiority at a specified margin.
Read [“on every metric”][every] in the context of those named gates.
There is no contradiction of the published C4 verdict here. These
audit data also do not validate the selectivity of the few intervals
shown at 8k. The original study itself describes that limitation.

<details>
<summary>8k marginal diagnostics and issued experimental intervals</summary>

The experimental explicit intervals for never and contrast use nearly
all frames. Their marginal coverage ranges from .92647 to .94283. The
old arm issues less often and has readings as low as .89688 for never.
Coverage among auto-issued never and contrast intervals remains unknown.
Always is an internal comparator on the same A1 frames, distinct from
the excluded dense-law controls.

| Estimator, folds, target | Bound | Diagnostic coverage (MCSE) [95%] | SE ratio (MCSE) | RMSE (MCSE) | Issued coverage (MCSE) [95%] |
| --- | --- | --- | --- | --- | --- |
| LTMLE 1 always | auto | 2833/3000 0.94433 (0.00419) [0.93552, 0.95227] | 0.98279 (0.01340) | 0.02290 (0.00031) | 1660/1766 0.93998 (0.00565) [0.92787, 0.95060] |
| LTMLE 1 always | old | 2832/3000 0.94400 (0.00420) [0.93516, 0.95196] | 0.97905 (0.01324) | 0.02283 (0.00031) | same, all issued |
| LTMLE 1 always | explicit | 2833/3000 0.94433 (0.00419) [0.93552, 0.95227] | 0.98279 (0.01340) | 0.02290 (0.00031) | same, all issued |
| LTMLE 1 never | auto | 2780/3000 0.92667 (0.00476) [0.91675, 0.93574] | 0.92732 (0.01261) | 0.04423 (0.00059) | m=70, gap 430 |
| LTMLE 1 never | old | 2719/3000 0.90633 (0.00532) [0.89534, 0.91653] | 0.86074 (0.01170) | 0.04358 (0.00058) | 948/1057 0.89688 (0.00935) [0.87695, 0.91456] |
| LTMLE 1 never | explicit | 2780/3000 0.92667 (0.00476) [0.91675, 0.93574] | 0.92732 (0.01261) | 0.04423 (0.00059) | 2772/2992 0.92647 (0.00477) [0.91653, 0.93557] |
| LTMLE 1 contrast | auto | 2784/3000 0.92800 (0.00472) [0.91816, 0.93700] | 0.92690 (0.01222) | 0.05052 (0.00066) | m=43, gap 457 |
| LTMLE 1 contrast | old | 2742/3000 0.91400 (0.00512) [0.90339, 0.92379] | 0.87565 (0.01154) | 0.04989 (0.00065) | 957/1057 0.90539 (0.00900) [0.88613, 0.92236] |
| LTMLE 1 contrast | explicit | 2784/3000 0.92800 (0.00472) [0.91816, 0.93700] | 0.92690 (0.01222) | 0.05052 (0.00066) | 2776/2992 0.92781 (0.00473) [0.91794, 0.93683] |
| LTMLE 5 always | auto | 2844/3000 0.94800 (0.00405) [0.93944, 0.95567] | 1.00851 (0.01382) | 0.02300 (0.00031) | 1568/1656 0.94686 (0.00551) [0.93494, 0.95717] |
| LTMLE 5 always | old | 2843/3000 0.94767 (0.00407) [0.93908, 0.95536] | 1.00432 (0.01366) | 0.02293 (0.00031) | same, all issued |
| LTMLE 5 always | explicit | 2844/3000 0.94800 (0.00405) [0.93944, 0.95567] | 1.00851 (0.01382) | 0.02300 (0.00031) | same, all issued |
| LTMLE 5 never | auto | 2817/3000 0.93900 (0.00437) [0.92983, 0.94730] | 0.97623 (0.01312) | 0.04514 (0.00059) | m=50, gap 450 |
| LTMLE 5 never | old | 2755/3000 0.91833 (0.00500) [0.90795, 0.92789] | 0.90461 (0.01215) | 0.04423 (0.00058) | 855/933 0.91640 (0.00906) [0.89676, 0.93336] |
| LTMLE 5 never | explicit | 2817/3000 0.93900 (0.00437) [0.92983, 0.94730] | 0.97623 (0.01312) | 0.04514 (0.00059) | 2808/2991 0.93882 (0.00438) [0.92962, 0.94714] |
| LTMLE 5 contrast | auto | 2823/3000 0.94100 (0.00430) [0.93196, 0.94916] | 0.97046 (0.01271) | 0.05136 (0.00066) | m=32, gap 468 |
| LTMLE 5 contrast | old | 2771/3000 0.92367 (0.00485) [0.91358, 0.93292] | 0.91482 (0.01194) | 0.05048 (0.00065) | 860/933 0.92176 (0.00879) [0.90263, 0.93817] |
| LTMLE 5 contrast | explicit | 2823/3000 0.94100 (0.00430) [0.93196, 0.94916] | 0.97046 (0.01271) | 0.05136 (0.00066) | 2814/2991 0.94082 (0.00431) [0.93176, 0.94901] |
| SDR 1 always | auto | 2828/3000 0.94267 (0.00424) [0.93374, 0.95072] | 0.98026 (0.01341) | 0.02295 (0.00031) | 1671/1780 0.93876 (0.00568) [0.92660, 0.94945] |
| SDR 1 always | old | 2830/3000 0.94333 (0.00422) [0.93445, 0.95134] | 0.97648 (0.01324) | 0.02288 (0.00031) | same, all issued |
| SDR 1 always | explicit | 2828/3000 0.94267 (0.00424) [0.93374, 0.95072] | 0.98026 (0.01341) | 0.02295 (0.00031) | same, all issued |
| SDR 1 never | auto | 2780/3000 0.92667 (0.00476) [0.91675, 0.93574] | 0.92483 (0.01261) | 0.04425 (0.00059) | m=74, gap 426 |
| SDR 1 never | old | 2716/3000 0.90533 (0.00534) [0.89429, 0.91558] | 0.85833 (0.01171) | 0.04359 (0.00058) | 950/1057 0.89877 (0.00928) [0.87899, 0.91630] |
| SDR 1 never | explicit | 2780/3000 0.92667 (0.00476) [0.91675, 0.93574] | 0.92483 (0.01261) | 0.04425 (0.00059) | 2772/2992 0.92647 (0.00477) [0.91653, 0.93557] |
| SDR 1 contrast | auto | 2783/3000 0.92767 (0.00473) [0.91781, 0.93668] | 0.92492 (0.01222) | 0.05053 (0.00066) | m=47, gap 453 |
| SDR 1 contrast | old | 2743/3000 0.91433 (0.00511) [0.90374, 0.92411] | 0.87372 (0.01155) | 0.04990 (0.00065) | 956/1057 0.90445 (0.00904) [0.88511, 0.92150] |
| SDR 1 contrast | explicit | 2783/3000 0.92767 (0.00473) [0.91781, 0.93668] | 0.92492 (0.01222) | 0.05053 (0.00066) | 2775/2992 0.92747 (0.00474) [0.91759, 0.93651] |
| SDR 5 always | auto | 2845/3000 0.94833 (0.00404) [0.93980, 0.95598] | 1.00835 (0.01387) | 0.02306 (0.00031) | 1579/1669 0.94608 (0.00553) [0.93413, 0.95642] |
| SDR 5 always | old | 2843/3000 0.94767 (0.00407) [0.93908, 0.95536] | 1.00419 (0.01369) | 0.02298 (0.00031) | same, all issued |
| SDR 5 always | explicit | 2845/3000 0.94833 (0.00404) [0.93980, 0.95598] | 1.00835 (0.01387) | 0.02306 (0.00031) | same, all issued |
| SDR 5 never | auto | 2821/3000 0.94033 (0.00432) [0.93125, 0.94854] | 0.98019 (0.01317) | 0.04518 (0.00059) | m=52, gap 448 |
| SDR 5 never | old | 2769/3000 0.92300 (0.00487) [0.91288, 0.93229] | 0.90940 (0.01225) | 0.04418 (0.00059) | 860/933 0.92176 (0.00879) [0.90263, 0.93817] |
| SDR 5 never | explicit | 2821/3000 0.94033 (0.00432) [0.93125, 0.94854] | 0.98019 (0.01317) | 0.04518 (0.00059) | 2812/2991 0.94015 (0.00434) [0.93105, 0.94839] |
| SDR 5 contrast | auto | 2829/3000 0.94300 (0.00423) [0.93410, 0.95103] | 0.97426 (0.01276) | 0.05139 (0.00066) | m=32, gap 468 |
| SDR 5 contrast | old | 2776/3000 0.92533 (0.00480) [0.91534, 0.93449] | 0.91915 (0.01203) | 0.05043 (0.00065) | 863/933 0.92497 (0.00862) [0.90616, 0.94105] |
| SDR 5 contrast | explicit | 2829/3000 0.94300 (0.00423) [0.93410, 0.95103] | 0.97426 (0.01276) | 0.05139 (0.00066) | 2820/2991 0.94283 (0.00425) [0.93390, 0.95088] |

</details>

## Warnings and controls

Fit warnings accompany the whole panel, including earlier horizons and
other parameters. A warned subgroup therefore says a warning occurred
on that fit. It does not establish that the text named the particular
estimate. The [sparse-influence check][sparse] reads estimates supplying
inference. At 8k, explicit never and contrast issued with a
`SparseInfluenceWarning` on 2,969–2,978 fits per setting. Only 13–23
of those issued fits were quiet. No adequate quiet denominator supports
an inference about silent failure there. At 32k the auto quiet subsets
for never and contrast have 537–565 frames each, with coverage
.94681–.95035. Neither these selected results nor the near-zero overlap
of the auto and old public sets at 8k establishes improved calibration
through withholding.

<details>
<summary>Issued and withheld flow, warning strata for never and contrast</summary>

P and S are issued fits with PositivityWarning and SparseInfluenceWarning
respectively. A dash means the class did not occur in the arm.
Classes may overlap. Every withheld fit had P. The [full flow][read]
also gives events by issuance, always, withheld diagnostics, separate
with/without-class strata, exact limits on frequencies and all gaps.

**32k**

| Route | Arm | Issued | Withheld | P | S | Issued with any warning, coverage (MCSE) [95%] | Quiet issued coverage (MCSE) [95%] |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| LTMLE 1 never | auto | 637 | 163 | 72 | — | m=72, gap 428 | 536/565 0.94867 (0.00928) [0.92711, 0.96536] |
| LTMLE 1 never | old | 164 | 636 | 0 | 0 | m=0, gap 500 | m=164, gap 336 |
| LTMLE 1 never | small | 800 | 0 | 0 | 304 | m=304, gap 196 | m=496, gap 4 |
| LTMLE 1 contrast | auto | 574 | 226 | 9 | — | m=9, gap 491 | 536/565 0.94867 (0.00928) [0.92711, 0.96536] |
| LTMLE 1 contrast | old | 164 | 636 | 0 | 0 | m=0, gap 500 | m=164, gap 336 |
| LTMLE 1 contrast | small | 800 | 0 | 0 | 304 | m=304, gap 196 | m=496, gap 4 |
| LTMLE 5 never | auto | 617 | 183 | 76 | — | m=76, gap 424 | 513/541 0.94824 (0.00952) [0.92606, 0.96534] |
| LTMLE 5 never | old | 155 | 645 | 0 | 0 | m=0, gap 500 | m=155, gap 345 |
| LTMLE 5 never | small | 800 | 0 | 0 | 318 | m=318, gap 182 | m=482, gap 18 |
| LTMLE 5 contrast | auto | 551 | 249 | 10 | — | m=10, gap 490 | 513/541 0.94824 (0.00952) [0.92606, 0.96534] |
| LTMLE 5 contrast | old | 155 | 645 | 0 | 0 | m=0, gap 500 | m=155, gap 345 |
| LTMLE 5 contrast | small | 800 | 0 | 0 | 318 | m=318, gap 182 | m=482, gap 18 |
| SDR 1 never | auto | 637 | 163 | 73 | — | m=73, gap 427 | 534/564 0.94681 (0.00945) [0.92493, 0.96383] |
| SDR 1 never | old | 164 | 636 | 0 | 0 | m=0, gap 500 | m=164, gap 336 |
| SDR 1 never | small | 800 | 0 | 0 | 306 | m=306, gap 194 | m=494, gap 6 |
| SDR 1 contrast | auto | 574 | 226 | 10 | — | m=10, gap 490 | 536/564 0.95035 (0.00915) [0.92905, 0.96676] |
| SDR 1 contrast | old | 164 | 636 | 0 | 0 | m=0, gap 500 | m=164, gap 336 |
| SDR 1 contrast | small | 800 | 0 | 0 | 306 | m=306, gap 194 | m=494, gap 6 |
| SDR 5 never | auto | 613 | 187 | 76 | — | m=76, gap 424 | 510/537 0.94972 (0.00943) [0.92769, 0.96661] |
| SDR 5 never | old | 155 | 645 | 0 | 0 | m=0, gap 500 | m=155, gap 345 |
| SDR 5 never | small | 800 | 0 | 0 | 324 | m=324, gap 176 | m=476, gap 24 |
| SDR 5 contrast | auto | 547 | 253 | 10 | — | m=10, gap 490 | 510/537 0.94972 (0.00943) [0.92769, 0.96661] |
| SDR 5 contrast | old | 155 | 645 | 0 | 0 | m=0, gap 500 | m=155, gap 345 |
| SDR 5 contrast | small | 800 | 0 | 0 | 324 | m=324, gap 176 | m=476, gap 24 |

**8k**

| Route | Arm | Issued | Withheld | P | S | Issued with any warning, coverage (MCSE) [95%] | Quiet issued coverage (MCSE) [95%] |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| LTMLE 1 never | auto | 70 | 2930 | 33 | 24 | m=50, gap 450 | m=20, gap 480 |
| LTMLE 1 never | old | 1057 | 1943 | 0 | 961 | 853/961 0.88762 (0.01019) [0.86593, 0.90689] | m=96, gap 404 |
| LTMLE 1 never | explicit | 2992 | 8 | 0 | 2972 | 2752/2972 0.92598 (0.00480) [0.91597, 0.93513] | m=20, gap 480 |
| LTMLE 1 contrast | auto | 43 | 2957 | 6 | 20 | m=23, gap 477 | m=20, gap 480 |
| LTMLE 1 contrast | old | 1057 | 1943 | 0 | 961 | 864/961 0.89906 (0.00972) [0.87826, 0.91738] | m=96, gap 404 |
| LTMLE 1 contrast | explicit | 2992 | 8 | 0 | 2972 | 2757/2972 0.92766 (0.00475) [0.91775, 0.93672] | m=20, gap 480 |
| LTMLE 5 never | auto | 50 | 2950 | 25 | 19 | m=37, gap 463 | m=13, gap 487 |
| LTMLE 5 never | old | 933 | 2067 | 0 | 867 | 790/867 0.91119 (0.00966) [0.89025, 0.92928] | m=66, gap 434 |
| LTMLE 5 never | explicit | 2991 | 9 | 0 | 2978 | 2795/2978 0.93855 (0.00440) [0.92932, 0.94691] | m=13, gap 487 |
| LTMLE 5 contrast | auto | 32 | 2968 | 7 | 15 | m=19, gap 481 | m=13, gap 487 |
| LTMLE 5 contrast | old | 933 | 2067 | 0 | 867 | 797/867 0.91926 (0.00925) [0.89909, 0.93652] | m=66, gap 434 |
| LTMLE 5 contrast | explicit | 2991 | 9 | 0 | 2978 | 2802/2978 0.94090 (0.00432) [0.93182, 0.94910] | m=13, gap 487 |
| SDR 1 never | auto | 74 | 2926 | 33 | 25 | m=51, gap 449 | m=23, gap 477 |
| SDR 1 never | old | 1057 | 1943 | 0 | 954 | 848/954 0.88889 (0.01017) [0.86721, 0.90813] | m=103, gap 397 |
| SDR 1 never | explicit | 2992 | 8 | 0 | 2969 | 2749/2969 0.92590 (0.00481) [0.91588, 0.93507] | m=23, gap 477 |
| SDR 1 contrast | auto | 47 | 2953 | 6 | 21 | m=24, gap 476 | m=23, gap 477 |
| SDR 1 contrast | old | 1057 | 1943 | 0 | 954 | 856/954 0.89727 (0.00983) [0.87624, 0.91581] | m=103, gap 397 |
| SDR 1 contrast | explicit | 2992 | 8 | 0 | 2969 | 2753/2969 0.92725 (0.00477) [0.91731, 0.93633] | m=23, gap 477 |
| SDR 5 never | auto | 52 | 2948 | 27 | 20 | m=39, gap 461 | m=13, gap 487 |
| SDR 5 never | old | 933 | 2067 | 0 | 871 | 799/871 0.91734 (0.00933) [0.89703, 0.93476] | m=62, gap 438 |
| SDR 5 never | explicit | 2991 | 9 | 0 | 2978 | 2799/2978 0.93989 (0.00436) [0.93075, 0.94816] | m=13, gap 487 |
| SDR 5 contrast | auto | 32 | 2968 | 7 | 15 | m=19, gap 481 | m=13, gap 487 |
| SDR 5 contrast | old | 933 | 2067 | 0 | 871 | 804/871 0.92308 (0.00903) [0.90334, 0.93989] | m=62, gap 438 |
| SDR 5 contrast | explicit | 2991 | 9 | 0 | 2978 | 2808/2978 0.94291 (0.00425) [0.93397, 0.95098] | m=13, gap 487 |

</details>

Every evaluated control passed. Halving interval distances gave hits
at or below the exact .0002 lower-tail threshold. Halving SEs put the
99% upper SE-ratio limit below .93. A fixed upward shift of half the
observed subset SD moved absolute standardized bias beyond .1, with
its 99% limits outside [−.1,.1], and increased RMSE. Doubling auto
errors worsened paired RMSE by more than two of its own MCSE.
For example, on 8k in-sample LTMLE never, all diagnostics, the half-width
control gave 1940/3000, .64667 (.00873) [.62926,.66379], below the
2,805-hit cutoff. The half-SE upper limit was .48046, shifted standardized
bias .51237 (.01949) [.46233,.56432], RMSE change .00547 (.00037)
[.00450,.00641], and doubled-auto RMSE minus old .04489 (.00062)
[.04333,.04649]. These controls test the ability to detect deterioration.
Their numerical cutoffs generate no experimental findings.

## Findings

### R-X164-01: The cumulative-bound page misidentifies the learners tested

- **Severity:** S3
- **Confidence:** confirmed by source and committed manifest
- **Lens:** seam
- **Area:** DOCS
- **Component:** LTMLE and SDR, evidence for `g_bounds="auto"`
- **Location:** [Rate-based cumulative bound, What was tested][fits-doc] line 21,
  [Accuracy against known truth][accuracy] line 46 and [Limitations][limitations] line 272.
  The generated description starts at [tests/studies/evidence/descriptions.py:18668–18671][gen].

**What is wrong.** The page says “`LTMLE` and `SDR` with the default learners”
and repeats that claim in its primary accuracy row and limitations.
The shipped defaults select Super Learner. The registered study explicitly
selects logistic and linear regression. The page correctly identifies the
default **bound**, but assigns the resulting evidence to the wrong learner
configuration.

**Why it is wrong.** The [study module][local] calls its own logistic and
linear choices the “default stack” and spells them out in parentheses.
That is a plausible study-local meaning. The public page drops the
definition, uses “default learners” without qualification and simultaneously
says flexible learners remain untested. A reader following the
[estimator reference][rule] to this page can reasonably read “default”
as the package's documented [default learner][learner]. The
[historical fix plan][fix] itself identifies that default as Super Learner.

| Check at the pin | Actual path |
| --- | --- |
| Leaving learner slots unset | [LTMLE][ltmle] and [SDR][sdr] take `None`. The [outcome][outcome] and [mechanism][mechanism] paths pass those slots to [resolve_learner][resolve], whose empty fallback reaches `return SuperLearner(`. [LTMLE pseudo-outcomes][pseudo] use the same resolver. [SDR][sdr-pseudo] explicitly selects an unclipped regression Super Learner. |
| Study arms and primary accuracy row | Both the [arm loop][arms] and [primary row][primary] call the [same fit function][fit-code]. It passes `outcome_learner=LogisticRegression(max_iter=1000)`, the same type for treatment and censoring, and `pseudo_learner=LinearRegression()`. The [committed manifest][manifest] independently records all four choices. |

**Reproduction.** The claim is about which arguments the study supplies.
This deterministic inspection from the library Git root needs no random
draw, trained learner or MCSE. Read the pinned blobs even in a sparse
checkout. The public row implies omitted learner arguments or an equivalent
Super Learner configuration. The actual fit supplies four explicit
regressions, and the manifest agrees.

```bash
rev=e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
git show "$rev:docs/technical-reference/method-evidence/cumulative-bound-rate.md" | grep -n 'default learners'
git show "$rev:tests/studies/cumulative_bound_rate.py" | sed -n '18,20p;485,506p;689p;740p'
git show "$rev:tests/canonical/cumulative_bound_rate/manifest.json" | sed -n '89p'
git show "$rev:src/cleverly/longitudinal/estimator.py" | sed -n '7525,7534p;9678,9686p;9745,9757p;11888,11894p;12231,12237p;12337,12350p'
git show "$rev:src/cleverly/learners/super_learner.py" | sed -n '927,943p'
```

**Impact.** Someone leaving the learners unset could cite this study
as calibration evidence for a flexible ensemble. The measured behavior
of clipping, sparse influence and coverage belongs to the specified
regressions. The study licenses no support row and its numbers need no
change on this evidence. There is no test here of how Super Learner
would perform.

**Suggested fix.** Name the logistic and linear learners in the setup,
generated accuracy description and limitations, reserving “default”
for the bound and explicitly excluding the default Super Learner from
the measured scope.

**Related.** X164-F5 motivated this study. [EFA-061][efa61] concerns a
different six-level modified-policy study, its specification claims and
separate description entries. [X182-F15][x182] concerns long-horizon
pages and declared mechanisms. [X163-F10][x163] concerns the cost of
the genuine defaults. None corrects the cumulative-bound study page.

## Regression of earlier fixes

| Earlier ID | Still reproduces? | Close variant fails? | EFA ID |
| --- | --- | --- | --- |
| X164-F5 | Old .01 plug-in shortfall reproduced at 32k. No supported intervals under auto. Five-node returns experimental, 128k plateau untested. At 8k RMSE rose beyond two paired MCSE despite improved never and contrast diagnostic coverage. | Numeric twin matched all points and diagnostics. More intervals issued under the documented auto-only T2 rule. No status discrepancy. | — for estimator recurrence. R-X164-01 for study wording only. |

## Confidence scorecard

| Family or tool | High-stakes ready? | Validity | Seams | Scale envelope reached? | Decisive findings |
| --- | --- | --- | --- | --- | --- |
| LTMLE and SDR, repeated binary outcome at five decisions on A1 | No for relying on nominal intervals here | Experimental. Few 8k auto intervals and unresolved 32k repair bands. | Numeric specification changes inference policy as documented. Study page misstates learner scope. | No, sampling through 32k only | X164-F5 diagnostic evidence, R-X164-01 |

[pin]: https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
[read]: runs/R-long-x164/read164.jsonl
[law]: https://github.com/esbraun/cleverly-beta-plans/blob/778d1171348a096761655f646b39b4fef8f806c3/rows/X164/probes/_law5.py
[q05]: https://github.com/esbraun/cleverly-beta-plans/blob/778d1171348a096761655f646b39b4fef8f806c3/rows/X164/probes/q05_a1_gbounds.py
[old800]: https://github.com/esbraun/cleverly-beta-plans/blob/778d1171348a096761655f646b39b4fef8f806c3/rows/X164/probes/results/q05-n32000.txt
[old400]: https://github.com/esbraun/cleverly-beta-plans/blob/778d1171348a096761655f646b39b4fef8f806c3/rows/X164/probes/results/q05-cf5-n32000.txt
[fix]: https://github.com/esbraun/cleverly-beta-plans/blob/778d1171348a096761655f646b39b4fef8f806c3/rows/X164/fixes/F5/plan.md#L62-L66
[efa61]: ../external-follow-up-audit-findings.md#efa-061-the-six-level-longitudinal-policy-study-misstates-the-nuisance-models-it-tested
[x182]: ../library-audit-2026-12-06/findings/X182-F15.md
[x163]: ../library-audit-2026-12-06/findings/X163-F10.md
[key]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L2573-L2620
[g27]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L5837-L5844
[g38]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L6102-L6126
[nolabel]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L9123-L9127
[trunc-doc]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L161-L169
[trunc]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L5336-L5421
[inherit]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L5648-L5670
[config]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L143-L146
[gates]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/cumulative_bound_rate.py#L195-L206
[c4]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/cumulative-bound-rate.md#L19-L37
[ratio-reading]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/cumulative_bound_rate.py#L107-L117
[prior-rmse]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/cumulative_bound_rate/readings.csv#L921-L1373
[external]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/cumulative-bound-rate.md#L257
[every]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/cumulative-bound-rate.md#L183-L201
[sparse]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L8151-L8166
[fits-doc]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/cumulative-bound-rate.md#L15-L25
[accuracy]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/cumulative-bound-rate.md#L41-L46
[limitations]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/cumulative-bound-rate.md#L268-L276
[gen]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/evidence/descriptions.py#L18653-L18672
[local]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/cumulative_bound_rate.py#L14-L23
[rule]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L130-L146
[learner]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/nuisance-learners.md#L78-L85
[ltmle]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L11882-L11899
[sdr]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L12226-L12241
[outcome]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L9678-L9686
[mechanism]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L9745-L9757
[resolve]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/super_learner.py#L887-L942
[pseudo]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L7525-L7534
[sdr-pseudo]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L12337-L12352
[arms]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/cumulative_bound_rate.py#L681-L691
[primary]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/cumulative_bound_rate.py#L736-L745
[fit-code]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/cumulative_bound_rate.py#L479-L506
[manifest]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/cumulative_bound_rate/manifest.json#L85-L92
