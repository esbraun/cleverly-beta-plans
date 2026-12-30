# X385 rev 5 checks at `3447345d`

The [declaration](cases-declared.md) preceded the first run by 185 seconds. No replacement seeds or refusals. [challenge.py](challenge.py) calls the review's `fparts` on fits captured in memory. With the library source then root on the import path, bytecode off and one numerical thread, run without arguments for twins and boundaries, with `frozen` for the resumable 26 cases and two attacks, and with `review` to compare centred.py and rest.py to their archived output. [checks.csv](checks.csv) resumes by case and index. Use a fresh copy without that CSV for new draws. The eight fields after the index are declared flat, old block flag, new flag, shown, hit, base flag, expected base and empty site. For the two opposite cases the five fields are shown, hit, whole-block flag, slope flag and intercept flag.

## Findings

- Across 40 draws per code, 21 flat differences were shown and none covered. In order V, V+1, V−.3, V−mean(V), standardised V, .1V the exact catches were 21, 21, 0, 3, 3, 0. The revision caught 21 each with two groups throughout and zero flags on the 19 varying draws per code. Both review outputs matched. The helper recovered 300/300 known random partitions. At high mass 10⁸ it kept ten low intercepts and flagged ten slopes. Only identity omitted the middle slope loading on the three-point design. Both two-line codes omitted both middles.
- Of 1,560 draws in the [original table](../rev4/results.md), 659 were algebraically flat on a read group. The revision flagged 627, with no false or unrelated base flags. Only `small` changed, keeping 32 shown intervals with 31 hits. The first ten cost cases had 310 flags, sites 33 and 35, survival 40 in each of three cases and competing risks 43 in each of three. All 420 smooth intervals stayed (400 hits). Both additional opposite-predictor attacks kept 60/60 slopes (56 hits each) and flagged 60/60 intercepts each.
- Each of the six twin designs gave six flat flags, no varying flags, no low flags and both terms shown before the check on all 12 fits. Maximum scaled condition numbers were 4.64 for ordinary and rescaled lines, 9.95 for quadratic, 153 for spline, 9,313 and 93,128 for the two near-collinear lines. Re-fitting ordinary lines to restore the scored rows gave the same answers. All 24 helper checks passed across 12 decades of column scales and eight each of observation and projection weights.
- The same 24 nonsingular transformations were fitted on both twins. Both unchanged coefficients matched the original flags in every fit (96/96 comparisons), with two groups matching V. The maximum absolute discrepancies were 3.74 × 10⁻¹³ for low and 6.07 × 10⁻¹³ for the difference. The largest over all four coefficients mapped back was 7.86 × 10⁻¹³. The largest scaled condition was 60.64.

## Boundary

At τ = 10⁻⁹ the second-group read was absent at zero and .99τ and present at 1.01τ. At nominal equality the computed ratio was 1.000000082τ, so the read survived. The bridge joined only at 1.01τ, including with the declared near-parallel pair. Column scaling maps the declared pair (1,0),(1,.0001) to (1,0),(1,1), leaving τ at the minimum. The first implementation used (1,1),(1,1.0001) instead. The corrected run with the declared pair and this extra case gave identical decisions. A second extra pair (1,1),(1,1.00001) activated the condition term. At τ ≈ 8.88183 × 10⁻⁹ the bridge stayed split at .99τ and τ and joined at 1.01τ.

A small real read rounded away can miss a flat level and leave a bad interval shown. Dropping a real bridge can invent independent groups and remove a good interval. Above the cutoff the nonzeros here are real and correctly retained. A numerical artifact above it could instead add a spurious read or hide a flat group by merging blocks. Exact equality of computed magnitudes is zero. These checks test masks. They establish no coverage guarantee.

## Replay check

2026-12-30, separate from the declared partition checks. [replay_check.py](replay_check.py) checks the designs study's property stream, `k2_l2_none_survival`, `equal40`, 10 clusters, in-sample known mechanism, replicates 0 through 19. Run from the workspace root with one numerical thread. For each revision use its own `src`, `tests/__init__.py`, `tests/parallel.py` and `tests/studies`, with source and root first on the import path. Pass the tree root and the same temporary Parquet filename, initially absent, starting with `3d1c9e1f` from `property-run.json`. The script checks both imports, saves the first fit table for comparison and reads the relevant audit part in batches. It treats a missing trigger as empty.

Python 3.13.7, NumPy 2.5.5. All four trees generated identical frame digests and matched all 560 audit keys (28 per draw). Counts below are unequal values against the committed table, then against the local study fit. Each triple gives estimate, cluster standard error and independent-observation standard error. The other nine fields matched.

| tree | exact differences from record | absolute differences above 1e-10 from record | exact differences from local study fit |
| --- | --- | --- | --- |
| study `3d1c9e1f` | 203, 259, 96 | 0, 0, 0 | 0, 0, 0 |
| first parent `0bee25ff` | 203, 259, 96 | 0, 0, 0 | 0, 0, 0 |
| merge `15be3f69` | 212, 264, 103 | 12, 12, 12 | 12, 12, 12 |
| main `3447345d` | 212, 264, 103 | 12, 12, 12 | 12, 12, 12 |

Maximum absolute differences from the record at the study commit were 3.33e-16, 5.55e-17 and 1.39e-17. Exact reproduction here failed at rounding scale. The record lists NumPy 2.5.4, which was not tested here. Across the merge the maxima were 2.237e-4, 2.225e-4 and 3.803e-5. The merge changes longitudinal targeting to use `node_floor` from follower outcomes in `longitudinal/sequential.py`. The two pre-merge fit digests agree, as do the two post-merge digests. This comparison isolates the merge as a whole. The 1e-10 split describes this sample only and sets no replay tolerance.
