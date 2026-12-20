# Longitudinal bootstrap, blip bands and refutation checks

Fixed inputs only. [Source and controls](R-long.md), [dispatcher](briefs/R-long.md),
[driver](probes/R/long.py) and [environment](runs/wave-long-all.txt) at
library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. The worker supplied all
12 terminal records and its environment through 41c65037d17. All
processes exited zero. The records retain internally caught failures,
and some historical scripts suppress warnings. This note covers seven
parts. It makes no claim about calibration or performance.

```bash
bash briefs/short.sh long-all aafd64606630fabbc2c7f0a25ada24eee5810dc2 categories,views,separate,hazard,classes,trim,identity,bca,blip,control,placebo,keys
```

## X164-F1 and F3

**Trimming.** In [trim](runs/R-long/trim.jsonl), SDR and LTMLE
avoided the shortcut at 0.9 and 0.8. Dropping the trim gave discrepancies
of .05644 and .06646 for SDR and .05135 and .06696 for LTMLE, all above
the 1e−6 control. Four draws at default and Markov order one had maximum
discrepancy 3.331e−16. The original heading “fast path” on the 60-draw
SDR comparison denotes ordinary dispatch. The trimmed replicate function
was unavailable. Compared with forced materialization, all nine sets of
draws and SEs had maximum difference zero, with zero failures. The six
printed percentile summaries matched, including high minus low .104421
with range [−.003453, .206268], experimental.

**Step bound.** The [identity](runs/R-long/identity.jsonl) shortcut
matched the reported LTMLE points within 2.220e−16 at default and a
bound of .0001 with and without step search. Ignoring the bound changed
points by .028315 and .028352 in the two controls. Preserve the
[25 convergence warnings](runs/R-long/identity.stderr) on the bounded
path. The relative scores remained above 1e−10 at 20 iterations. These
comparisons check that both computations honor the request, without
asserting successful targeting. For [BCa](runs/R-long/bca.jsonl) the
archived code suppresses warnings. All three 60-draw sets matched
materialized refitting within 5.56e−16 for points and 2.78e−17 for
SEs against the declared 1e−10 tolerance. Neither side lost a draw.
Both tables give .112625 [.001747, .271280] for the contrast, experimental.

## X165-F2

[Blip](runs/R-long/blip.jsonl) printed finite SEs and experimental
labels with 10 clusters and no band. At n = 1,200, seed 3, requested
bands were absent at 39 and present at 40. Disabling simultaneous
inference at 40 removed the band. All four cases had finite SEs.
Only band presence, label and SE finiteness were recorded.

## X172-F1, F2 and F11

**Control outcome.** [The classifier replay](runs/R-long/control.jsonl)
uses the original 400 rows, data seed 7 and fit seed 1, with placebo
listed first. For logistic, histogram boosting and CatBoost, preview
and execution both refused before any counted classifier fit,
named the continuous control and requested a regression learner.
The literal zero-fit expectation failed six times. Each call made
two LinearRegression fits. The [two-fold residual check](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/refute.py#L5404-L5433)
fits exactly these regressions to test whether the control is essentially
determined by adjustment. This auxiliary check is separate from
a placebo or TMLE refit. No evidence here that a placebo ran first.
With an explicit linear control learner all three calls returned
20 placebo draws and a finite control statistic, with 14 linear and
410 classifier fits counted per call. This includes preflight work.
No zero-computation claim for planning follows.

**Case-control.** [Placebo](runs/R-long/placebo.jsonl) used control
sampling fractions .6 and .4 (917 and 705 rows). All 20 draws in each
case matched the independently copied generator's pooled permutation.
None preserved the observed treatment counts within outcome. The old
within-outcome mutation preserved all 20 and matched zero pooled draws
in each case. The means −.0099 and .0055 are descriptive. The exact
permutations settle the mechanism check.

**Checkpoint identity.** [Keys](runs/R-long/keys.jsonl) separated
the archived series, arrays and frames. A changed middle value
collided under the old printed representation on pandas and polars
series and frames but changed all four current keys. Copies matched.
Renaming or editing the index alone changed the key in each check.
