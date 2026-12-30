# X380 exposure of the registered studies

At `3447345d`. Paths below start at `tests/studies/` unless specified. Run the scripts
from the parent of the two checkouts with one numerical thread. No registration took place.

## Two complete sets of committed property rows

[thin3.py](probes/thin3.py) with 0 and 1 streams the parquet parts and pairs each scalar
with its own first-order reading on the same replicate. The fit counts sum the declared
kept sizes. The first screen counts reported SEs above ten times the term median, the
second counts B > K F in individual terms. Neither identifies activation. One needs the
off-diagonals and T as well. Joint tests have no scalar to screen.

| Study | Groups | Property rows | Kept fits | Paired scalar SEs | >10 | >30 | >√K times first order |
| --- | --- | --- | --- | --- | --- | --- | --- |
| projection-thin-cells | 42 | 9,580,000 | 1,890,000 | 4,550,000 | 18 | 0 | 27 |
| replicate-thin-projections | 9 | 4,036,000 | 704,000 | 1,868,000 | 0 | 0 | 0 |

Refit replicates 0–11 in every group and each group's two worst by the above ratios
where available, deduplicated. Use each study's own attempts and controls
(`projection_thin_cells.py:369-405,527-591`, `replicate_thin_projections.py:232-280,331-387`).
Refit again with the guard when any call activates, including intermediate calls.
A move means a relative change above 1e−9 in a matched, stored scalar target.
Compare main with the archive at relative tolerance 1e−6, absolute 1e−10.

| Study | Refit | Activations | Main matches / checked | Moved | Attempt changed | CPU s for first pass |
| --- | --- | --- | --- | --- | --- | --- |
| projection-thin-cells | 583 | 2 | 1,432 / 1,437 | 2 | 0 | 176.84 |
| replicate-thin-projections | 124 | 0 | 290 / 290 | 0 | 0 | 182.48 |

Also ran `thin3.py 0 tail` for **all** 45 flags (overlap with that sample).
In 18 `packed_ratio` fits no guard activated. These are large errors already relative
to the term median, with a largest corrected/first-order ratio in the group of just 1.36.
The guard targets the correction. It leaves such jumps possible. Historical replay
differs for 17 of 20 readings here, including 4.146 stored versus 1.230 on main
for V at 17453. All comparisons of the fix use paired current fits.

In 15 `packed_blip` fits two activated, with no stored target change. In 12
`regimen_gap` fits two activated. At 985 V moved .8323 → 1.0748 and d_V 1.3182 → 1.2260.
At 2310 the changes were .7332 → .7921 and .7461 → .7182. All 54 replayed terms in
these two groups matched on main. This extra screen took 12.83 CPU s for the first pass.
Only diagnostic targets moved. The gated `packed_blip` V_1 and R_2 coverage intervals
were [.9510,.9554] and [.9526,.9570], SE-ratio intervals [1.0133,1.0310] and
[1.0131,1.0303] (`tests/canonical/projection_thin_cells/gates.csv`).
No projection of a failed verdict. Both **stand** under the rerun rule. Preserve
`projection_thin_cells.py:62-79` and `replicate_thin_projections.py:49-69` including
the joint, width, lost attempt and negative controls. No claim of exhaustive replay.

## Few clusters

[few3.py](probes/few3.py) with `point` and `panel` counts the committed `properties.csv`
cells and `property-timing.csv` rows. Counts are summary rows across arms.
`git ls-files -t` marks both studies' audit rows, moments and replicates and the panel
study's looks and lost draws S. Original draw-level change counts are unavailable.

| Study | Rows | Positive | Timing rows | Historical CPU h | Refits | Active | Supplied | Moved | Over 10% | Lost / new | Label changes | First pass CPU s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| few-cluster-point-estimands, MSM and projection | 20,552 | 4,130 | 315 | 326.30 | 2,618 | 9 | 8,091 | 23 | 18 | 0 / 0 | 0 | 531.78 |
| few-cluster-longitudinal-msm | 64,770 | 32,385 | 6,050 | 786.35 | 384 | 30 | 2,209 | 124 | 56 | 2 / 0 | 0 | 201.78 |

Point draws 0 and 1 in all 1,309 applicable configurations
(`few_cluster_point_estimands.py:73-83,436-449,605-639`). All fit. Nine activations in
stacked working fits, three each on identity, log and logit. Example, estimated logit,
unequal informative sizes, nine clusters, draw 0, W1 .6652 → 1.1034, experimental.
Zero on the conditional projections, including DR. No indication of a failing floor at
a shipped count. **Stands**. The sample cannot certify each rare-event rate.

Panel draws 0–7, both mechanisms and fit families and all three links on unequal clusters.
`k3_l2_censored_survival` at 12, `k2_l3_none_survival` at 20, `k3_l3_censored_end`
at 12 and `k3_l2_none_competing` at 20. Sixty attempts refused. Among the 324 fitted,
no in-sample change. In cross-fitting, 54 of 456 shown errors moved on survival and
70 of 162 on end, the latter also losing two intervals. None of 496 moved on competing
risks in this sample. Survival draw 1 at 12 clusters, estimated identity, W1_s
.2679 → .0789. **Rerun** the pending S-l3 counts. The tail affects its ratio gate
directly, and lost draws can carry the largest error. A short negative screen cannot
clear those counts (X54 `rerun2-l3-brief.md:9-20`).

### Size of the pending run

[cost3.py](probes/cost3.py) reads positive shares in the two
`rows/X54/diag/l3-rerun{,2}/timing.csv` files. The first lists 1,842 and the second
2,896 configurations, giving 4,738 distinct entries over 534 keys. X54's progress note
reports 4,680 actual configurations. The actual W and V shard outputs and the branch
with the rerun registry were unavailable here. Budget for the larger set. Reconcile
the discrepancy from X54's saved key lists before launching. Use the union and the
same declared exclusions, preserving the step keys and streams
(`few_cluster_longitudinal_designs.py:721-738,871-903,953-954`).

Timed draw zero on a simple random sample of 96 of the 4,738 configurations, seed 380.
All 96 ran the guarded fit through `few_cluster_longitudinal_msm.py:230-275`,
including draw and reading, in 27.0625 CPU seconds versus 12.5454 at pilot rates.
Multiplying each rate by 2.1572 and by 8,000 gives **2,873 CPU-h** before early stops.
The ratio includes hardware, draw and reading costs. It does not measure guard overhead
alone. Reserve 3,200 CPU-h including primary, assembly and slack, counted once with X54.
This is a planning estimate. Repeat timing on the study host before distributing work.

A whole key can cost 33.50 CPU-h. Keep the keys under five hours intact. For the 200
larger keys split the work by fit configuration with identical underlying draw streams.
Maximum configuration 4.44 CPU-h. Pack largest first, first bin with room up to five CPU-h.
578 serial shards, up to four per four-core host, five hours projected plus three hours
headroom. Stream one configuration's draws and moments at a time. Require the runner
smoke to verify peak memory below 3 GiB per process, with 2 GiB left on a 14 GiB host.
Check joins of split keys against an unsplit pilot including lost fits and all arms.
No changes to looks, multiplicity, controls, exclusions or seeds. If smoke overruns,
repack before launch, using look boundaries for a single long configuration.
This checkout does not contain the second rerun's runner state. No shard was launched.

## Registry disposition

[registry3.py](probes/registry3.py) reads all 248 entries
(`evidence/registry.py:610`), X319's recorded paths, runner and declared study sources,
committed summary and property cell names. It flags 66 by name, declaration or history.
This overcounts shared utilities and matching names. It cannot prove non-reachability
through dynamic calls. The four studies above are the direct checks. **Three** have
observable movements in sampled published targets. Only the pending S-l3 run has a
verdict in question. No new study. The other 62 flags have no committed replicate
parquet here. For clarity these are all the names, grouped by disposition.

**Stand** for X319's other recorded paths. No paired or theoretical evidence of a
changed verdict. Keep previous recorded dates for their other changes.

- canonical-stratified-incremental-msm, canonical-stratified-msm-identity, point-msm,
  composite-missing-drtmle, conditional-projection, projection-compositions,
  projection-evidence, projection-methods, score-assessment, score-assessment-compositions
- blip-projection, blip-projection-ladder, hazard-msm, longitudinal-repeated-crossfit,
  longitudinal-sdr, stochastic-categorical-ltmle, longitudinal-incremental-dropout,
  longitudinal-msm, cross-fitted-longitudinal-msm, long-horizon-ltmle, ovb-limit-coverage

**Stand** also for possible exposure through a fit, common adapter, comparison or band.
No evidence of invalidation. Treat this as an upper list for checking movement when
the full archive is available. An unchanged or unreachable reading needs no note.

- composite-tmle-targets, outcome-floor-targeting, working-model-few-events, hazard-multinode,
  targeting-curves, small-sample-wald, asymmetric-wald, longitudinal-mtp,
  longitudinal-incremental, long-horizon-categorical-ltmle, long-horizon-sdr,
  in-sample-design-width-longitudinal, cumulative-bound-omission, ovb-limit-default-level,
  ovb-limit-plain, inverse-weight-calibration-families, default-simultaneous-bands,
  band-t-reference, band-t-reference-held-out, band-t-reference-stochastic
- ep-cate, ep-crr, ep-outcome-types, ep-assessment, survival-ctmle, survival-dr-tmle,
  continuous-time-survival, continuous-survival-functionals, continuous-survival-variance,
  continuous-survival-early-interval, continuous-survival-causes, continuous-survival-bootstrap,
  continuous-survival-bootstrap-cross-fitted. Shared sources or contrasts can flag these even
  where the fitted estimator itself has no such correction.

**Unaffected** for names of blips or shared code alone in learned-rule-cvtmle-boundary,
learned-rule-fold-covariance, learned-rule-learners, learned-rule-ovb-limits,
categorical-incremental, structural-nested-mean, structural-nested-mean-repeated and
few-cluster-longitudinal-designs. The last uses the panel runner but S-l3 supplies
the projection fits separately. No path identified for the other 182. Check the
classification against actual call traces when regenerating any of them. Only a
failed gate projection, a defect the verdict depends on or a verdict being repaired
can justify a rerun (`docs/development/method-benchmarking.md:681` and following).
