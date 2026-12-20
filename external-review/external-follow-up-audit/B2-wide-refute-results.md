# B2 wide · sampled refutation of arm 2 versus arm 0

**The single main attempt completed. All three tests returned no pass
or fail.** The [report](runs/B2-wide/300000-refute.jsonl) compares each
perturbation with a new fit on **2,000 customers** sampled from 300,000.
The clearest sensitivity appeared when adding an irrelevant column.
All 20 estimates fell below the sampled baseline. The experiment gives
no verdict on the full 300k or 1M fit. The full-data tests were costed
only. This closes the [declared assignment](briefs/B2-wide-release.md).

## What the tests measured

The report's **sampling warning** matters. The software drew a simple
random sample of 2,000 units and 2,000 rows with seed 2909809624. Each
test recorded the same sampled reference estimate **0.672178**, with
baseline standard error 0.150537. The original 300k estimate **0.795037**
was displayed for context only. The sample record lists no departures.
The report contains this warning even though every step captured zero
Python warnings and the refit warning collection was empty.

| Test | Successful draws | Mean | SD | Reported comparison |
| --- | ---: | ---: | ---: | --- |
| Shuffled treatment | 20 | 0.009 | 0.095 | Expected near zero. t = 0.415, p = 0.6825. Mean standard error divided by refit SD = 1.651. |
| Added noise column | 20 | 0.614 | 0.027 | Expected near 0.6722. Mean shift = −0.389 baseline standard errors. SD of shifts = 0.182 in the same units. |
| Random subsamples | 20 | 0.610 | 0.108 | Expected SD about 0.09857 at the 0.7 fraction. Spread ratio = 1.094, p = 0.4971. |

All 60 estimates were finite, all failure lists were empty and each
`passed` field was null. The report distinguishes the three readings.

- Shuffling checks behavior under an artificial null. It cannot establish
  the effect or rule out confounding in the original data.
- Adding a pure-noise column leaves the intended target unchanged. The
  individual estimates ranged from 0.553972 to 0.653856. This consistent
  downward movement describes sensitivity of the fitted procedure on
  one sample. The draws share that sample and baseline. The report
  supplies no reference law for a verdict on the shift.
- Random subsampling compares spread with a standard-error reference.
  The subset test has pilot evidence on other laws and gives no verdict
  here. The difference between the subset mean and the sampled baseline
  cannot diagnose bias.

Neither the printed p-values nor a successful process exit changes those
limitations. Both original ATE rows and their simultaneous bands remained
experimental. This stage did not repeat the model assessment, so the four
unspecified nuisance findings in the [300k review](B2-wide-300k-results.md)
remain unresolved. The [earlier curve uncertainty exclusion](reviews/B2-gain-challenge.md)
also stands.

## Selection and resources

The [worker precheck](runs/B2-wide/release/b2-wide-d/refute-pre.json)
matched the [1M review's decision](B2-wide-1M-results.md#refutation-decision).
It added the same 2,805.36 s forecast for 61 sampled refits to each
validated ATE record's setup cost. That forecast scaled the
[10k pilot](runs/B2-wide/10000-refute.jsonl) from ten sampled refits
including its baseline. Eligibility required 110% of the projected
wall time within 3,450 s and peak memory at most 22 GiB.

| Original rows | Setup s | Forecast s | With margin s | Peak allowance GiB | Decision |
| ---: | ---: | ---: | ---: | ---: | --- |
| 1,000,000 | 408.47 | 3,213.83 | 3,535.21 | 11.79 | Held on time |
| 300,000 | 166.74 | 2,972.09 | 3,269.30 | 4.68 | Largest eligible, selected |
| 100,000 | 84.38 | 2,889.73 | 3,178.71 | 2.70 | Eligible, smaller |

The [postcheck](runs/B2-wide/release/b2-wide-d/refute-post.json) recorded
**2,808.82 s** cold wall time, 163.27 s below the pre-margin forecast.
The sampled step took 2,655.93 s. The remaining 152.89 s included the
140.37 s original ATE call, of which 126.14 s was spent in its four
CatBoost fits. The reported `fit_s` covers those four calls only.
The governor recorded 115,719 samples, a 3.07 GiB process-tree peak
and over 27.5 GiB available throughout sampling. Neither the 24 GiB
stop nor 5 GiB reserve was reached. [GNU time](runs/B2-wide/300000-refute.time)
reported 46 min 49.12 s, maximum RSS 3,219,996 KiB, zero swaps and exit
zero. This one cold run cannot establish a timing guarantee or justify
reopening the prospectively held 1M reference.

## Reproduction and controls

Reviewed deposit `097a23e20190b6faa5e9617fb5b4cdb2f834ac8d`. The
[worker record](runs/wave-b2-wide-d.txt) identifies plans
`972fcfdba8eba6b91641bbf3cc652373b551bfdb` and source
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The environment matched
the earlier 8-CPU, 31.35 GiB Debian 12 workers with Python 3.13.18 and
CatBoost 1.2.10. The coordinator verified nine transfers, including
four byte-matched [in-flight prefixes](runs/B2-wide/release/b2-wide-d/).
These are snapshots of the same attempt. Control, precheck, stage and
postcheck statuses were all zero and all four stderr files were empty.

- The [controls](runs/B2-wide/release/b2-wide-d/controls.json) passed
  the driver hashes, historical record and mutation checks, including
  the missing draw and 21 seed substitutions. The small positional
  control reproduced the old affine identity with 16 bottom-half
  overlaps and broke it with nine under the amended gain seed.
- The recreated table retained 300 features and seed 119. Its digest
  `70c9255f…ddc35ba5` matched the other 300k stages. Arm counts were
  99,703, 100,703 and 99,594. The sign-flip control detected the change
  and the final input digest was unchanged. The original two-fold,
  one-worker analysis retained CatBoost seed 119, 500 iterations, depth
  six and eight threads. Arm effects 0.4000525614747327 and
  0.7950372428954575 matched [ATE](runs/B2-wide/release/b2-wide-b/ate-post.json)
  and [ranking](runs/B2-wide/release/b2-wide-b/rank-post.json) exactly
  by label, within the 1e−10 absolute tolerance.
- The two previews and sampled call forwarded 917313 for 2 vs 0.
  The result returned that root and the [gate](probes/B2/wide_gate.py)
  confirmed the seed from the first child of `SeedSequence([917313, 5])` under the
  [stream amendment](briefs/B2-streams.md). Only sampled calls specified
  the 2,000-unit limit and 20 replicates per test.
- All plans made zero learner calls. The full preview counted 60 refits
  and up to 240 learner calls. The sampled preview counted 61 refits
  including the new baseline, with up to 244 learner calls. The sampled
  step used 244, giving **248 calls** with the four original fits.
  The meter logged the first 12 and every tenth thereafter through 240.
  Recorded shapes changed from 150,000 training rows per original fold
  to 1,000 for the sampled baseline, gained one column in the added-noise
  draws and had roughly 700 training rows in the subset draws. All
  scheduled starts and finishes matched. No completion checks failed.
