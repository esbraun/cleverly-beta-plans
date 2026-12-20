# B2 wide marketing journey · 1,000,000 customers × 300 features

**GO for the single `auto refute` assignment at a 300,000-row reference.
HOLD the 1M reference.** All five primary stages completed at 1M. Rebuilding
that ATE before the sampled tests would exceed the time gate by 85.21 s
after the required allowance. The tests will evaluate **2,000 customers**
from the largest eligible reference. Only cost previews ran at 1M.

Two interpretation issues remain. The ATE assessment again cites four
model findings without details in the record. The amended gain curve's
joint band is wider than the pointwise interval at every interior grid
point, but the first band and the AUTOC interval miss their population
targets. One synthetic dataset cannot settle model adequacy or coverage.
The [hold on earlier curve uncertainty](reviews/B2-gain-challenge.md)
continues at every affected size.

## Refutation decision

Applying the [declared gate](briefs/B2-wide-release.md#advancement-and-the-largest-refutation)
to the saved ATE stages gives the following **forecasts** for assignment d.
The worker's own precheck must confirm this selection before fitting.

| Reference ATE | Measured setup s | Projected total s | With 10% margin s | Peak allowance GiB | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| [1M](runs/B2-wide/release/b2-wide-c/ate-post.json) | 408.47 | 3,213.83 | 3,535.21 | 11.79 | Hold on time |
| [300k](runs/B2-wide/release/b2-wide-b/ate-post.json) | 166.74 | 2,972.09 | 3,269.30 | 4.68 | Largest eligible |
| [100k](runs/B2-wide/release/b2-wide-a/ate-post.json) | 84.38 | 2,889.73 | 3,178.71 | 2.70 | Smaller eligible |

Setup retains the original analysis, input checks and both previews.
Subtract only diagnosis, E-value, omitted-confounding bounds, forest and
save/load from cold ATE wall time. Add 459.894563 × 61 / 10 = 2,805.36 s
from the [10k pilot's sampled step](runs/B2-wide/10000-refute.jsonl).
Use unrounded values for the gate. The larger of the ATE and pilot
refutation peaks plus 1 GiB stays below 22 GiB at all sizes. The time limit
is 3,450 s. The 30k fallback has no checkpoint and is unnecessary.
The extrapolation assumes comparable refit times across workers, sample
draws and different baseline fractions. The 300k margin leaves 180.70 s
under the limit. Completion is uncertain.

Both 1M previews forwarded 917313 for 2 vs 0. The full preview counted
60 refits and up to 240 learner calls. The sampled preview counted 61
refits and up to 244 calls. Neither preview made a learner call. Under the
[amendment](briefs/B2-streams.md), dispatch on a fresh assigned worker
with the coordinator's reviewed SHA from the audit directory.

```bash
bash briefs/short.sh b2-wide-d "$sha" 13900 auto refute
```

Keep the original reference seed 119. Require the same digest as the
[300k records](B2-wide-300k-results.md) and compare arm estimates by
label within 1e−10 absolute error. Use 917313 for
both cost previews and the sampled call. Verify the returned root and tagged
sample seed. Require one new sampled baseline, 20 placebo, 20 random common
cause and 20 subset draws, zero failed draws and 248 total learner calls
including the four original fits. Keep all partials and the once-only rule.

## 1M evidence and controls

Reviewed deposit `972fcfdba8eba6b91641bbf3cc652373b551bfdb`.
The [worker](runs/wave-b2-wide-c.txt) used plans
`06c28e4d6f25a563613bf54394dd81fdb3116998` and source
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` on Debian 12, 8 CPUs,
31.35 GiB RAM, Python 3.13.18 and CatBoost 1.2.10. The
[controls](runs/B2-wide/release/b2-wide-c/controls.json) passed the
amended driver hashes, six pilot and ten earlier primary records,
original mutations and all 21 seed substitutions.

For 32 reconstructed positions the mean x was 0.015173. The old seed
pair reproduced the affine identity and all 16 bottom-half positions,
with mean −0.571793. The new pair broke the identity and selected nine
bottom-half positions among 16, with mean −0.012282. This checks the
known failure mechanism on a small example. The million-row mask is
unobserved. The control cannot establish independence or calibration.

The five digests matched (`9015bb59…9878d88b`). Counts for arms 0, 1
and 2 were 333,477, 333,562 and 332,961. The bounded experiment clipped
243 t(3) disturbances at ±20. Its observed outcome range [−21.057, 22.725]
lay inside the declared [−22, 23]. All sign-flip controls detected mutation
and all final input checks passed. Seed 119 governed generation and
CatBoost constructors with 500 iterations, depth six and eight threads.
The fit previews and calls recorded two folds and one worker. The ATE,
EP, fold-evaluated rule and ranking fits retained seed 119.

## Cost and resource checks

The [gate records](runs/B2-wide/release/b2-wide-c/) use the [pilot](B2-pilot-results.md),
[100k](B2-wide-results.md) and [300k](B2-wide-300k-results.md) stages for
the prechecks. All five launched. The 32 CatBoost starts and finishes
matched the plans and terminal counts. Plans did zero fits. Every stage
and gate status was zero. There were no failed checks, captured Python
warnings, stderr output or swaps. The gain and ranking in-flight records
are partial snapshots of their completed stages.

| Stage | Planned / actual fits | Forecast s | Cold wall s | CatBoost fit s | Main call less fit s | Forecast GiB | Tree peak GiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Arm ATE](runs/B2-wide/1000000-ate.jsonl) | 4 / 4 | 476.56 | 504.63 | 323.37 | 48.83 | 11.10 | 10.79 |
| [EP](runs/B2-wide/1000000-ep.jsonl) | 8 / 8 | 406.96 | 387.45 | 344.61 | 18.88 | 8.35 | 7.55 |
| [Learned rule](runs/B2-wide/1000000-rule.jsonl) | 4 / 4 | 352.13 | 458.91 | 322.31 | 24.50 | 11.19 | 10.42 |
| [Gain](runs/B2-wide/1000000-gain.jsonl) | 4 / 4 | 552.38 | 673.22 | 326.32 | 323.67 | 8.38 | 7.60 |
| [Exposure ranking](runs/B2-wide/1000000-rank.jsonl) | 12 / 12 | 632.78 | 795.01 | 665.65 | 92.67 | 8.36 | 7.53 |

Rule, gain and ranking took about 30%, 22% and 26% longer than forecast.
The rule's save/load step alone took 89.16 s. Gain's main call outside
CatBoost fitting rose from 92.25 s at 300k to 323.67 s, including
prediction and resampling. Every sampled peak stayed below its forecast.
The governor samples every 20 ms and can miss short peaks. For example,
[GNU time](runs/B2-wide/1000000-rule.time) recorded 11,004,056 KiB for
the rule. These are individual cold processes. They cannot establish a
warm timing envelope or the memory needs of retaining all models together.

## Analyst-facing checks

- **Arm effects.** Raw-outcome planning and fitting both refused before
  learning for missing `q_bounds`. On the bounded law, 1 vs 0 gave
  0.399346 and 2 vs 0 gave 0.803396 against 0.4 and 0.8. Both rows and
  forest notes were experimental. The ambiguity refusal for E-value was
  expected. For 2 vs 0, zero-strength bounds equaled the estimate.
  At 0.05 on both axes they widened to [0.593421, 1.013371]. The table,
  summary and n survived replay and the altered estimate broke the match.
- **Diagnostics.** Zero propensities were capped. The equation check
  passed. Three checks ran and 14 were skipped. The assessment still
  read `needs attention` for outcome and treatment models, as at 100k
  and 300k. The transcript lacks the underlying nuisance report.
- **EP.** Two treatment fits and six arm-specific outcome fits used
  the declared 300 features. With 12 terms per component, predictions
  at x = −0.9, −0.4, 0, 0.5 and 0.9 were −1.010, 0.006, 0.807, 1.817
  and 2.605 against −1, 0, 0.8, 1.8 and 2.6. Reversal broke alignment.
  The interval request refused as expected. The experimental plot notes
  disclosed no interval and at most 20,000 rug ticks.
- **Learned rule.** The two fold rules assigned 305,370, 9,151 and
  685,479 customers to arms 0, 1 and 2. The experimental value estimate
  was 0.977036. Assigned conditional means averaged 0.979229 versus the
  same-covariate oracle 0.979891 and population optimum 0.98. The row
  bounds, table and action replay passed. Reversed actions broke the
  match. This evaluates rules trained on half the customers each.
- **Ranking.** Both calls used multiplier seed 917312. The result confirmed
  10,000 draws and that seed. All four adjustment sets matched 300 names
  before truncation. Missing-row and missing-column controls worked.
  Both experimental native contrasts matched ATE exactly by label.
  Email and SMS gave −0.001347 and −0.001624 against zero. Each row
  read supported and both adjusted p-values were 0.8797. The joint
  adjustment read experimental. This fixed candidate order and explicit
  adjustment do not retest the [default ordering issue](B2-continuation.md).

### External score and uncertainty

Both the [gain preview and call](runs/B2-wide/1000000-gain.jsonl) used
917311. The score was the fixed function x, with no training on any rows.
The external route's generic summary describes a score fitted elsewhere.
The seed changes the embedded folds as well as the 2,000 half-samples,
so the curve's 0.804028 average need not equal the primary 2 vs 0 ATE.
The gain identity held within 1e−10 and reversed gains broke it.
Plot notes distinguish gap intervals from the table's gain intervals.
Both plots and all table rows remained experimental.

| Top fraction | Population TOC | TOC | Pointwise 95% | Joint 95% | Gain |
| ---: | ---: | ---: | --- | --- | ---: |
| 0.2 | 1.6 | 1.578766 | [1.562198, 1.595335] | [1.557998, 1.599535] | 0.476559 |
| 0.4 | 1.2 | 1.193393 | [1.183426, 1.203360] | [1.180899, 1.205887] | 0.798968 |
| 0.6 | 0.8 | 0.796332 | [0.789598, 0.803065] | [0.787891, 0.804772] | 0.960216 |
| 0.8 | 0.4 | 0.397054 | [0.392983, 0.401125] | [0.391951, 0.402157] | 0.960866 |
| 1.0 | 0 | 0 | Fixed | Outside band | 0.804028 |

The reported joint critical value was 2.46 across the four interior
points. At q = 0.2 the joint upper limit fell 0.000465 below 1.6.
AUTOC was 0.991010 with interval [0.982803, 0.999217] against 1.
Qini was 0.331115 with interval [0.328734, 0.333497] against 1/3.
The gain(1) SD was 0.004274, giving n × SD² about 18.27 compared with
169.95 in the compromised 300k run. This is consistent with removal of
the planted selection effect. Different sizes and folds preclude a
controlled attribution. No earlier intervals are rehabilitated.
