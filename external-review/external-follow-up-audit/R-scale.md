# Regression of earlier fixes · scale and resource costs

- Auditor: Codex, workstream R, 2026-12-19
- cleverly-tmle commit: `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`
- PyPI version checked: none for this packet
- Machine: source inspection only. GCP machine and package evidence must come from each worker.
- Time spent: preparation checkpoint

## Summary

I screened the 115 blockers and majors in [R](R.md) against the [original findings](../library-audit-2026-12-06/findings/).
The inventory below includes 45 scale, guard, cost or avoidable-fit cases plus two
adjacent cases about empty contrasts after unnecessary fitting (X156-F1 and X157-F1).
All 47 have a row. No newly executed results are claimed. The [first assignment](briefs/R-scale.md)
is for independent design review. No release is implied.

**Already covered or assigned elsewhere.** X151-F11 is an adjacent crash when retaining
learners. Its separate [fixed comparisons](R-continuation.md) completed. The [historical
batch](briefs/historical.md) owns exact X151 replays plus X152-F1 and X156-F1.
[Odds](briefs/R-odds.md) owns X157-F1. [Recovered](briefs/R-recovered.md) covers
X154-F6 and X155-F4, different defects from the size guards here. X155-F2 has a
related unit witness in [R](R.md), and B2's candidate-order finding addresses X160-F1.
The completed [H pilot](runs/H-ladder-pilot/) concerns other settings. No historical
scale row is cleared by a nearby test, a remediation record on another pin, or a
smaller cold pilot. Historical originals and variants remain unverified until their
named outputs have been read. No EFA IDs assigned here.

## Sources

All revision pins here refer to **plans**. Use the current library pin above for import
throughout. `E/` means `external-review/library-audit-2026-12-06/evidence/` at
`1ca15c3b195c08bf4dbd2c10f4dee542cc291330`, tree
`4bfedbdaa808f88b0d17cab3f6467f6ef558c580`. Its sibling [harness](../library-audit-2026-12-06/harness/)
is tree `2808241835cafd6e3df3a1ae3a1b819f316c310c`. X153, X157 and X160
have harness tree `31c66cef6cc03a31b28d92ddc6444747ba901156`, differing only
in HOWTO.md. X154 has the same tree as E's sibling. For X155, tree
`9447180db4d57d32a5aa0ce753a5493765ad6a6d` differs in HOWTO, cell, routes
and worker. The first assignment imports only its unchanged data and learners.
Recheck those differences for the later X155-F5 route. The original shared
data and learners blobs used here are `004dd2ce8158eb89e95024d7553e4c9f62f179c1`
and `181d06b7af1f27d0e1655ef7ea2d40f71a145a49`. The
[dispatcher](probes/R/scale.sh) lists each first-assignment blob, exact path
and revision. [The driver](probes/R/scale.py) shows every selection and override.

Outside E, resolve paths in the table relative to `rows/X<number>/` at the
following parent of archival. Probe stems are under `probes/` with extension
`.py` unless a different path is given. X158 uses X142's relocated files.

| Row | Plans source commit |
| --- | --- |
| X142 | `e1bc7d417b8c7ab3fcac0dd10cd060809bebd1bf` |
| X152 | `e2b419737f913130ea5f384d7ad322b08d76e279` |
| X153 | `60939826475143c485255da6332b1eeef252d1ea` |
| X154 | `880616fc8e7a652db32836902ae1c9bfd5c7a03b` |
| X155 | `deb020c5374078171ab786c46465987ce01db3ba` |
| X157 | `91ae30153a9cf41ca9b97fb9d60c9f5478e7baa7` |
| X159 | `42bd97e279ee541610e2651f2a07c89757e949d7` |
| X160 | `9483864e1310d6a519e15d8166fc281c4ffe4d29` |
| X161 | `ae78ed630063842123e283504b3d272c70344c41` |
| X163 | `cf4ad48e9469d3e993e39036222e8761661f31dc` |
| X164 | `778d1171348a096761655f646b39b4fef8f806c3` |
| X167 | `a1ec91c863147bcce9f325903dde37f98fe37710` |
| X169 | `579b79c8eb1e24bb0e1f2115a9c87e05c73381c0` |
| X170 | `3b49d2bad7b3adad1c8da6cda6f9cab484b20eb9` |
| X171 | `6be4b1c572abcf3934aeef1783d6c581fbd01fdf` |
| X175 | `38b2c9ee0a3216efd9d1e6171be9ecc8c4bf1a51` |
| X176 | `79d694a8330d0dad68c04386e439529fc579a974` |
| X177 | `a353890ec5d720699895c3cfbe6f35e0d0b57b51` |
| X178 | `29284bb4318cf66d9d3ba0c7940e3d4d8c79a401` |
| X181 | `07b7407047a8bcd3debbd7d3939e7e1321b93b11` |

## Regression of earlier fixes

“First” names an unrun case in the brief. “Fixed” means a fixed-input check.
“Preflight” means sizing, a refusal or stopping before a learner, without
timing a fit. “Long” needs a pilot and a later reviewed release. In each
pair keep the law, seed, learners, folds and other options fixed except the stated
dimension. Compare variants to their specific matched original. The [old ladder](../library-audit-2026-12-06/harness/ladders.py)
uses 10k, 30k, 100k, 300k at p=100 and p=20,100,300 at n=100k. R0 is 100k × 100
L0 and R1 the same with CatBoost. Preserve these for regression separately from H.

| Earlier ID | Original witness and work outstanding | One-dimensional variant and observation |
| --- | --- | --- |
| X150-F8 | Long. E/X136/X150-scale/R1-jobs4-ate.json, CatBoost one thread | Jobs 4→1, same learner threads. Compare tree memory per encoded design. |
| X152-F1 | Fixed elsewhere. p07_ey_obs_fits, complete outcomes | Add weights. Check exact mean and zero learner fits. |
| X153-F1 | First cache and mutant, p06_greedy_cache at 5k × 20. Long remaining 20k × 20,40 and bounded probes/scale/specs/R0-greedy-insample.json | Enable cross-fitting at matched width. Inspect eviction vs accepted positions and peak. |
| X153-F2 | First price and warn. p09_cost_warning and R0-greedy-default preflight. Finish probes/scale/plan_counts p=100,300 across strategies | First order, only strategy changes. Match count and warning to actual threshold. No multi-day fit. |
| X153-F8 | First cache path fields only. Long p10_memory_attribution 20k × 40 and R0-ordered | Toggle cross-fitting within each strategy. Measure reachable arrays and cache sharing separately from peak RSS. |
| X154-F1 | First basis and wide. p02_dictionary_width and results/atmle-n10k-p100-L0.spec.json preflight | Replace category dtype with codes. Compare plan bytes and guard timing, then pilot admitted work before completion. |
| X154-F2 | First solver at 600 × 10. Long results/atmle-n1000-p20-L0.spec.json | Codes only at 1k × 20. Split learner and solver time and compare cost statement. |
| X155-F1 | First mean, p01_long_oom. Tiny input with dangerous tensor expansion | First contrast. Expect R-D4 at plan and estimate. Require a narrow positive control before clearance. |
| X155-F2 | First tensor, p02_user_dictionary_size tensor under 6 GB address cap | First sieve wraps the same basis. Check declared-dictionary text at plan and fit. Follow with a small admissible width. |
| X155-F5 | Long. route_riesz:riesz, direct linear, point binary L0 n ladder. Original /tmp/audit-X155/run_r0.sh absent from row archive, reconstruct from finding | Change only categorical encoding. Inspect levels retained per fold against 72-column design. |
| X156-F1 | Fixed elsewhere. E/X182/X156-repros/p02_refusals C01/C02 | Add second policy. Confirm early refusal vs usable contrast. |
| X157-F1 | Fixed elsewhere. p01_single_incremental | Add horizon to single tilt. Compare mean and valid contrast controls. |
| X157-F6 | First ipsi smaller serial pilot with explicit budget. Long ipsi_route:build, longitudinal codes, R0,n,p groups, three tilts | Remove one tilt. Measure widest history and growth in peak above data. |
| X157-F7 | First tiny vs ipsi at 10k. Long scale/guard_default, guard_15, guard_30.spec.json at 100k, four jobs | Change budget only, then jobs alone at 15e9. Compare explicit refusal with admitted same fit's peak including children. |
| X158-F9 | Long. X142/X158-scale/dose_routes and specs/R0-curve-direct-b17-mem, MSM R0 with 17 bins. Include both defaults | Vary only bins per route. Check named guards, actual admitted costs and learner split. |
| X159-F5 | Long. routes:build, scale/proj-inter30-R0 and proj-inter70-R0 | Replace interactions by linear at 70 modifiers. Separate build, fit, band and test. |
| X160-F2 | First p08_many_candidates 20k × 20 at m=25,50. Long E/X136/X160-scale/R0-rank100.json | Toggle keep_fits only at each m. Compare fit counts, estimates, retained bytes and transient planning peak. |
| X161-F1 | Long. rule_routes, scale/specs/L0-plugin-n300k and L0-ate-n300k | Switch target only, plug-in vs ATE. Compare duplicates on matched frames. |
| X162-F2 | Long. E/X136/X162-scale/mediation_route:build, multi mediator natural n ladder | Binary mediator only. Compare bytes per row above input. |
| X163-F9 | Long. ltmle_route:build, longitudinal codes R1 and threads. Also external-review/library-audit-2026-12-06/evidence/X137/X163-scale/ltmle_route.py at E revision | Jobs 1 vs 4 with CatBoost one thread in both. Report peaks and effective threads. |
| X163-F10 | Long. Same route, default group, smaller ladder plus R0 cost preflight | Replace default library by L0. Inspect pre-fit warning separately from learner time. |
| X164-F6 | Long. sdr_route:build, five nodes, repeated=true n ladder | Disable repeated outcomes. Compare bytes per widest history. |
| X165-F11 | Long. E/X165/scale/run_r0.sh defines SNMM, blip and learned-regimen calls. Extract individually | Vary nodes alone per route. Keep original censoring flag. Report fit and design bytes. |
| X166-F1 | Fixed attribution E/X166/probes/scale/p11_gformula_memory 1500 100. Long baseline_route:build parametric_gformula 20k × 100 | Vary nodes alone. Count simultaneous projections, preserving ten draws. |
| X166-F8 | Fixed. E/X166/probes/p14_mtp_memory_guard 20000 10 1 glm | Change GLM to logistic. Compare prediction with whole-call peak in same units. |
| X166-F9 | Long. E/X166/probes/scale/baseline_route:build, longitudinal ipw R0 | Reduce nodes only. Inspect retained arrays per mechanism. |
| X167-F1 | Fixed guard p07_memory_guard 2000. Long p06_memory_trace 5000 and scale/n30k.spec.json with torch CPU | Change budget at 2k, jobs alone at 3k. Check guard against training and evaluation peaks. |
| X168-F5 | Long. E/X168/probes/survival_route:build hazard, discrete codes, n_truth=100k, R0,n,p | Toggle pooling. Record pooled design bytes separately. |
| X168-F6 | Same route, eight intervals pooled R0. Preflight at one byte plus admitted peak | Vary budget alone. Compare guard and measured peak. |
| X168-F7 | Fixed E/X168/probes/p22_drift_memory. Long same route drtmle n,p | Change intervals only. Attribute memory retained across targeting. |
| X169-F1 | Fixed p01_cost 2000 20 10 1 0, selection counts | Halve horizons. Compare candidate pairs, target solves, plan and warning. |
| X169-F2 | Long. p04_g2_memory 100000 100 1, pooled retention fit | Reduce n only at fixed intervals. Normalize to active stacked training matrix. The censoring candidate stays pooled under both hazard settings. |
| X170-F3 | Long. probes/scale/x170_route and coverage.md 10k,30k pilots, R0 preflight | Bin event grid only. Check advance price for n × grid, respecting the documented threshold amendment. |
| X170-F4 | Long. Same pilots with default budget | Set 1e9 only. Compare wall, cache and outputs. Record available RAM before call. |
| X171-F5 | Long. p09_scale_cell continuous 500,1k,2k,4k, p=3. R0 preflight | Day-recorded times at matched n. Check serial price before learner and grid cardinality. |
| X171-F6 | Long. Same continuous runs, 500 and 2k | Set 80 MB and 400 MB respectively vs default. Compare cache and variances. |
| X171-F8 | Long. p14_nuisance_phase 10k,30k,100k × 100 | Change baseline width only. Stop before continuation and walk. Count visit rows and largest design. |
| X173-F5 | Long. E/X143/x173/specs/R0-reassign.json, refute_route, 20 draws | Change only category encoding. Observe expansion during initial propensity fitting. No level verdict. |
| X175-F2 | Fixed p11_calibration_memory 20000 100. Long probes/scale/specs/R0-calibration-k1 | Omit benchmark covariate only. Separate calibration from simulated fit. |
| X176-F2 | Long. p01_quantile_lp_cost 8000x100 16000x100 20000x355 and E/X143/X176-scale/p02_scale 10000 100 continuous L0 marginal_g2 | Change n only at fixed width. Isolate quantile stage and fit. |
| X176-F4 | Long. Same p02_scale 100000 100 binary L0 missingness tipping | Remove missingness only. Compare search work, tilt and original fit. |
| X177-F4 | Long. E/X143/X177-probes/p07_redraw_timing 1 and probes/review1/f4, f4b, f4k | Change arm count alone at fixed draws. Check cost text against redraw work. |
| X178-F2 | Fixed p06_drtmle_evalue on point-drtmle | Toggle include_refits. Count reduced fits, inspect execution class and cache. |
| X179-F1 | Long. E/X179/probes/p01_learners_cost 500 | Supply explicit alternatives only. Compare swap plan, warning and measured refits. |
| X179-F4 | Fixed. E/X179/probes/p05_memory 100000 100 history | Toggle plan_only. Inspect basis construction and memory. |
| X179-F7 | Long. E/X179/scale/specs/R0-ltmle-history.json | Change node count only. Check printed price and history time against fit. |
| X181-F4 | Long. E/X143/X181-scale/p03_scale long and long_balance_split 100000, p11_balance_time_profile 20000 | Vary n only at fixed history. Separate table, plot and fitted baseline. |

## Scale-envelope and coverage limits

The first packet is insufficient for a scale verdict. For each subsequent release
use fresh isolated processes, capped below 60 min per cell and 3 GiB host headroom,
with the same pinned files and immediate private snapshots. Never run the old
three-to-five-hour timeouts or whole shell suites. Preserve one cold and at least
three warm observations for timing claims. Separate fitting, reporting and
prediction work, and account for concurrent learner intervals by their union.
Record RSS summed over descendants, and PSS separately for historical parallel
comparisons. Count incremental memory above frame and pre-fit baselines as well as
absolute peak. Divide by the actual encoded, stacked or basis design in scope.
Avoid treating a sampled RSS ratio as a count of independently allocated objects.

Before clearing a result require a planted failure of the measurement, including
retained design copies for memory and injected counted calls for refit checks.
Check documentation and named refusals against the audit pin. Distinguish raw
allocation failures under an artificial process ceiling from actual machine OOM.
Use the original alarm alongside §7 of the follow-up. A change to a documented
cost does not establish numerical equivalence. Where direct targets are unsafe,
fit log resource on log n or p on completed matched rungs and label extrapolations
with their observed sizes. No current extrapolation or clearance.
