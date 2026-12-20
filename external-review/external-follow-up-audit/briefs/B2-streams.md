# B2 · stream amendment before 1M and sampled refutation

**Hold for independent preflight and coordinator release.** This amends only
the unstarted assignments c and d in [B2-wide-release](B2-wide-release.md).
Retain its source pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, host,
eligibility calculations, limits, declarations, tolerances and recovery rules.
All earlier primary sizes are closed. The last reviewed checkpoint deposit
is `75cf206e7cdfe0eeca8eb1ad5b60d1a659927050`.

## Evidence held

The [gain challenge](../reviews/B2-gain-challenge.md) traces a probe error.
Restarting 119 for half-sampling reuses the uniforms that generated the
external score. The first mask selects the bottom half by score. Later
masks can also overlap the data stream. Hold **all** uncertainty based on
those draws at 10k, 100k, 300k and the affected small walkthrough. This
includes SDs, intervals, joint bands, areas, group effects and tests.
Keep the original records, descriptive point estimates, algebra, timing
and memory evidence. Neither a larger multiplier nor removal of draw one
can clear those records. No library band failure has been established.
Earlier ranking adjustments share the data root without the demonstrated
row identity. Retain native estimates and withhold independence claims.
Keep pilot refutation evidence limited to its original scope.

## Options fixed before dispatch

| Operation | Forwarded settings |
| --- | --- |
| Customer law, CatBoost constructors | Data seed 119, CatBoost random_seed 119, 500 trees, depth 6, 8 threads |
| Unbounded refusals, bounded ATE, EP, learned rule, original refutation reference, candidate fits | random_state 119, n_folds 2, n_jobs 1, learned rule retains fold_evaluation |
| Gain arm-fit preview and external targeting curve | random_state 917311, n_folds 2, n_jobs 1, 2,000 half-samples |
| Ranking plan and ranking | multiplier_seed 917312, default max-t adjustment with 10,000 draws |
| Full and sampled cost previews in both ATE and refutation, sampled refutation call | random_state 917313 for 2 vs 0, sample_limit 2,000 and n_replicates 20 only on sampled calls |

The public curve shares one seed between its embedded fit and masks.
Its folds change with the draws. Do not require equality of its ATE with
the primary ATE or attribute any across-size change solely to n. The
ranking change affects multipliers only. Refutation derives its sample
seed from the tagged child of 917313 and uses the new root for its
sampled baseline and perturbations. The four original reference fits
retain 119. Require matching customer digests and the original native
ATE arm comparisons across ATE, ranking and refutation within 1e−10.
The 60 full refits remain preview only. Require one sampled baseline and
20 draws for each of the same three tests, 61 sampled refits and 248
total learner calls. Interpret these tests on the sampled 2,000 only.

## Independent preflight and GCP checks

Review [the child](../probes/B2/wide_cell.py), [ATE wrapper](../probes/B2/wide_preview.py)
and [gate](../probes/B2/wide_gate.py) together. The wrapper calls the
same refit preview helper as the refutation stage. This supersedes the
prior child byte-identity requirement for these two assignments only.
The governor hash remains unchanged. The previous child SHA-256 was
`540947ec8410500495d61b6a471cdf033fd7e41a42e5b386fe2938e7305f3166`.
The gate pins and reports the exact amended child and wrapper hashes.
The supervisor still copies the reviewed files unchanged to scratch.

1. The existing GCP controls run before any cell. Require all six pilot
   records and all ten 100k and 300k primary records to validate under
   their original event contracts and cross-checks. Require prior
   mutations to fail. The law's options always describe the common
   defaults, including 119. The new `forward` rows report actual settings
   at the public call boundary. Require the complete ordered sequence
   immediately after the matching starts, including both gain calls,
   both ranking calls, both pairs of refit previews and the sampled call
   in their respective stages. On synthetic call records, require rejection
   of all 21 individual seed substitutions, including the smaller original
   size case for refutation.
2. Independently read the four child declarations without importing the
   driver. Reconstruct 32 positional scores and first-mask keys with
   NumPy, without calling the library or fitting. For 119 versus 119 require
   exact x = 2U − 1 and all 16 selected positions in the bottom half.
   For 119 versus 917311 require both identities to break. Save roots,
   affine checks, overlaps and full, bottom-half and selected means in
   `runs/B2-wide/release/<job>/controls.json`. These are small reconstructed
   masks. The public curve does not return the actual million-row mask.
   Breaking this identity cannot establish independence or coverage.
3. Require the returned ranking seed and draw count, the resolved
   refutation root and the sample seed derived independently from the
   first child of NumPy SeedSequence([917313, 5]) at the source pin.
   Preserve every warning, support label and printed table. Read the
   pointwise and joint columns and reported multiplier together without
   imposing a floor or making a coverage claim. A mismatch stops release.

## Separate assignments

Use the reviewed pushed SHA for each job on
`external/follow-up-audit-2026-12-19`. Sol runs from the audit folder on
fresh dedicated 8-vCPU, 32-GiB GCP workers. No local runs. Start d only
after c's ATE ladder decision and checkpoint review. The original gate
chooses the largest qualifying reference size for the single attempt.

```bash
bash briefs/short.sh b2-wide-c "$sha" 13900 1000000 ate,ep,rule,gain,rank
bash briefs/short.sh b2-wide-d "$sha" 13900 auto refute
```

Keep the 3,450 s internal and 3,570 s outer limits, 24 GiB tree stop
and 5 GiB reserve. Sol stays active with foreground sleep and checks every
few minutes through completion. Preserve and push every delivered terminal
and partial checkpoint through the coordinator as it arrives, including
controls, pre and post records, statuses, logs and in-flight prefixes.
After interruption reconcile workers, snapshots, checksums and branch
records before reassigning any unstarted work under a fresh suffix.
No reruns of started stages. Preserve failures for adjudication.
Never export model files or customer rows.
