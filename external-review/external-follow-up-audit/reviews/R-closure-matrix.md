# R regression coverage at the audit pin

Read-only reconciliation of plans `06b50b1ec891426adfdbddb565a4eb77c09e08fc` and library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. This is a snapshot. Later runner packets need separate verification. No reruns or new statistical judgments here.

## Denominator

[Findings](../../library-audit-2026-12-06/findings/) contains 292 Markdown files. Removing README leaves 291 X-prefixed files, including the X176 bibliography. The 290 numbered records comprise 289 severity headers (33 blocker, 82 major, 161 minor, 13 nit) and [X150-F5](../../library-audit-2026-12-06/findings/X150-F5.md), an alarm explicitly confirmed as X151-F1. Count it once under X151. X145 has no numbered record.

**Audit 116 IDs.** The [compiled table](../../external-follow-up-audit-findings.md#regression-of-earlier-fixes) at this snapshot contains 115 distinct IDs, exactly the header blockers and majors, including the linked X158-F2. [X148-F7 lines 11–14](../../library-audit-2026-12-06/findings/X148-F7.md#L11-L14) expressly promotes the clustered case to major. Counting each ID at its highest settled severity gives 33 blockers, 83 majors, 160 minors and 13 nits. [inventory.py](../probes/R/inventory.py) stops at the first match. X153-F7, X167-F2 and X179-F3 discuss contingent changes without announcing a promotion. X180-F1 points to the already counted X156-F1 and X157-F1. X165-F1 records a decision to keep major.

The original [TSVs](../runs/R/) have 686 distinct passing selectors mapped to 85 of the 115 header IDs. They do not measure replay completion. The compiled rows contain 57 “Related checks” and 11 “Unrun” first cells, plus 47 with other evidence, including pilots. Preserve those historical test totals separately. Do not transfer the 85/115 fraction to the expanded audit.

Explicit duplicate X146-F7 / X148-F6 and partial overlap X148-F8 / X149-F4 are below scope. “Also seen” annotations add no IDs. Keep the classifier siblings X154-F6, X156-F6, X163-F7/F8 and X172-F1 separate. X157-F3 and F10 share a fix but test different interventions. X172-F10 absorbs F6(b). The X147-F5 and X160-F1 extensions (EFA-011, 017) concern minors.

## How to read the matrix

B and M are earlier severities. **Observed** names the evidence actually read, including reconstructions and smaller cells. **Queued** names an assignment with no verified readout here. **Held** requires additional release or design. **Gap** marks a missing witness. The last column states the changed dimension and any residual limit. A queued variant inherits the status of its probe. A non-alarm applies only to the tested denominator.

* Data and sampling use [primary results](../R-primary-results.md), [continuation](../R-continuation.md) and [variants](../runs/R/variants.txt). Policy uses [R-policy results](../R-policy-results.md). Task names in those results identify the output directly.
* Fixed queues are [recovered](../R-recovered.md) under [odds-plus](../briefs/R-odds.md), [historical](../briefs/historical.md), [long](../R-long.md) and [final](../R-final-slice.md). Odds alone excludes recovered. In historical, p07/p09/p16 pair with their v suffix. Earlier “undrafted” or “unrun” statuses in design files yield to later readouts.
* Resource evidence comes from [cold pilots](../R-scale-pilot-results.md) and [warning pair](../R-search-results.md). [Original targets](../R-scale.md) map to [early](../briefs/R-res-early.md), [early expansions](../briefs/R-res-early-large.md), [mid](../briefs/R-res-mid.md) and [late](../briefs/R-res-late.md). Early fixed, mid and late pilot groups are queued here. Subsequent early groups and expansions are held. An admission stop tests the guard or disclosure only. All large or warm comparisons beyond the named packets remain open.

| Earlier ID | Level | Original or closest witness | Variant and remaining scope |
| --- | --- | --- | --- |
| X146-F1 | M | Observed data named selectors. Queued recovered slots | Index controls, grid search and weights. EFA-019 is separate |
| X146-F2 | M | Observed data 1/2 labels. Queued labels, reach | 1/3, 0/2 and swapped probabilities |
| X146-F3 | M | Observed data NaN. Queued nan | Infinity and clean mask |
| X146-F8 | M | Observed data two atoms. Queued atoms, shift, levels | Different upper atom and regression reference |
| X146-F9 | M | Observed data p12 zero-weight level | Positive weights and reversed outcome |
| X147-F1 | B | Observed data p10 twin. Queued roles | Add W2 or duplicate strata |
| X147-F2 | M | Observed data p11 RR, OR, EY. Queued att | Single means and mismatched target |
| X147-F3 | M | Observed data p20/p25. Queued ids | Nullable, array and longitudinal IDs |
| X148-F7 | M | Gap in compiled ledger and queue. Clustered fold covariance | Reconstruct V=4 vs 5 below |
| X149-F1 | M | Observed [band repair](../runs/evidence/bands-only.jsonl). Queued bands p03 | Grouped vs missing and coarser codes. EFA-045/046 are adjacent |
| X150-F8 | M | Held early parallel CatBoost 10k | Jobs 4 vs 1. R1 open |
| X151-F1 | B | Observed giant90 withheld | giant70 withheld, equal issued experimental. No supported coverage |
| X151-F2 | B | Queued historical f2 JK1 as BRR | 32 vs 16 PSUs and split toggle |
| X151-F4 | M | Observed mix6att pooled no alarm | att6 omits IDs, pooled alarm. Supported subset no alarm |
| X151-F5 | B | Observed mix6 ATE no alarm | mix6no, mix30. Original arm means only one supported each |
| X151-F6 | B | Observed ct40 EY0 no alarm | ct100 only 45 eligible. Fixed treated count unchecked |
| X151-F11 | M | Observed continuation retention. Queued historical f11 | Split, estimated sampling, 16 PSUs |
| X151-F12 | B | Queued historical f12 two-phase weights | Duplication, rescaling and folds. Check licence separately |
| X151-F15 | M | Observed att6 [24,32) no alarm | att15. ATT only, no ATC conclusion |
| X151-F16 | M | Observed tail10 supported ATT alarm | tail15 confirmed on fresh 4R. Known limit |
| X151-F17 | M | Observed rare 635 eligible, no alarm | mix30 .02 ATE 1161/1230 and EY1 1155/1230, neither alarmed. rare20 descriptive only |
| X151-F18 | M | Observed scale supported ATE and EY1 alarms | scaleno same, known propensity pooled. Known limit |
| X152-F1 | M | Queued historical p07 learner counts | Unequal weights vs empirical mean |
| X152-F2 | B | Observed variants signed CDE. Queued historical p09 | Weighted recoding observed. Non-unit and reversed strings queued |
| X152-F4 | B | Queued historical p16 missing arm | Within-stratum and zero-weight respondents |
| X153-F1 | B | Observed cache 5k × 20 and eviction mutant | Held early search cross-fit pair. R0 open |
| X153-F2 | M | Observed seed-1 greedy vs ordered warning. Queued early fixed counts100/300 | Strategy change. Seed-0 warn failed import. EFA-047 concerns width |
| X153-F8 | M | Observed small path fields only | Held early search p10 split toggle and larger attribution |
| X154-F1 | B | Observed wide guard 10k × 100 | Numeric widths observed, early fixed widecodes entry queued |
| X154-F2 | M | Observed solver 600 × 10 | Held early trial codes vs category and 1k × 20 |
| X154-F6 | M | Queued recovered trial p04 with reconstructed integer outcome | Scaler pipeline, continuous Y and regressor |
| X155-F1 | B | Observed wide mean and contrast refusal | Queued early fixed mean/contrast narrow controls |
| X155-F2 | M | Observed tensor and sieve refusal | Queued early fixed tensor/sieve with two factors |
| X155-F4 | B | Queued recovered point and keys p10/p10b | RR and regime vs penalty, sieve and fold settings |
| X155-F5 | M | Held early light riesz 10k reconstruction | Codes vs categories. Original launch spec missing |
| X156-F1 | M | Queued historical quick C01/C02 | Scale, valid policy pair |
| X156-F6 | M | Queued historical quick classifier | Pipeline and binary control |
| X156-F8 | B | Queued historical map and shift | Direction, magnitude, bins, folds. Separate D evidence does not replace this |
| X157-F1 | M | Queued odds p01 single tilt | Horizon, mean and two tilts |
| X157-F2 | M | Queued odds p04 labelled weights | Three arms and positional reversal |
| X157-F3 | B | Queued odds p06 T23 first draw | Extreme ratios vs boundary. No smoke coverage or all-row clearance |
| X157-F6 | M | Observed serial 10k only | Held early parallel two vs three tilts. R0 open |
| X157-F7 | M | Observed tiny vs 15 GB serial 10k | Held early parallel four jobs and budget ladder |
| X157-F10 | B | Observed continuation G10.rr_tilt | 0.249 and 1.001 outside. Label only |
| X158-F1 | B | Observed policy dosemsm p10 and calibration records | Links and splitting. Learners differ, no coverage inference |
| X158-F2 | M | Observed [MSM p06](../R-dose-F2-results.md) and fresh spread screens | Uneven and fine grids. Experimental, fine decimal reconstruction |
| X158-F6 | M | Observed [a2 confirmation](X158-a2-challenge.md) after a2/a4/contrast main | Milder W1 slope. Hold pending remaining confirmations, seals and recount |
| X158-F7 | B | Observed policy floor p15 | Just below 60. EFA-044 display only |
| X158-F8 | B | Observed policy floor p15 kernel change | Uniform at 200 vs matched Epanechnikov |
| X158-F9 | M | Held early dosecheck then dose | Default vs 17 bins, direct and study routes. 100k admission alone insufficient |
| X159-F1 | B | Observed policy ep p04 | Rescale Y and bounds, binary log ratio |
| X159-F3 | B | Observed policy schedule p13 | Alter one schedule value at 1,500 or 2,000 |
| X159-F4 | B | Observed policy collision p14 plus variants | Binary Y, triple interaction and rename |
| X159-F5 | M | Held early projection 10k | Linear vs interactions at 70 modifiers |
| X159-F6 | M | Observed policy withheld harness and x1 reconstruction | One and three splits, TMLE control |
| X160-F2 | B | Observed keep/drop 25 and 50 | Held early rank 100 candidates. R0 open |
| X161-F1 | M | Held early light plugin | ATE on same frame. 300k open |
| X161-F5 | B | Observed policy frozen p11 | Changed W1, reversal and binding mutant |
| X162-F1 | B | Observed policy derived p02 | Interventional without Z and direct helpers fail, EFA-041/042 |
| X162-F2 | M | Held early light multi | Binary mediator. Million-row extrapolation open |
| X162-F9 | M | Observed policy positivity p08 | Incremental and milder slope |
| X163-F1 | M | Queued long categories and views | String, Arrow, L2 and panel roles |
| X163-F4 | M | Queued long separate and hazard | Three folds, unmodified A1 and survival |
| X163-F6 | M | Queued long separate summary | Two repeats. Require multiple inverse-weight breaches |
| X163-F7 | M | Queued long classes pseudo learner | Forest vs logistic and declared linear pseudo model |
| X163-F8 | M | Queued long classes count outcome | CatBoost, alternate estimators and binary Y |
| X163-F9 | M | Queued mid cat cat1/cat4 | Jobs at 2k and 50 iterations. R1 open |
| X163-F10 | M | Queued mid cat default/cheap | L0 vs default, 100k entry only |
| X164-F1 | M | Queued long trim SDR and LTMLE | 0.8 vs 0.9 and untrimmed substitution |
| X164-F3 | B | Queued long identity and bca | Disable step search and remove bound |
| X164-F5 | M | Observed [q05](../R-long-X164-results.md) old .01 diagnostic miss at 32k | Auto and numeric equivalent. Experimental, 128k open. EFA-083 is wording |
| X164-F6 | M | Queued mid panel sdr/end | End-only vs repeated at 10k |
| X165-F1 | M | Observed continuation_blip p03d reconstruction. Gap p03c | Shifted baseline fails, EFA-016. Binary archival complement below |
| X165-F2 | M | Queued long blip 10 clusters | 39 vs 40 and bands off |
| X165-F10 | M | Observed [original 200 refusals and fresh misses](../R-long-X165-results.md) | c=4 and [GLM extension](../R-sn-main-results.md). EFA-048 coverage, EFA-016 coding |
| X165-F11 | M | Queued mid panel snmm5/3, blip5/3, learned2/3 | Nodes only at 10k per route |
| X166-F1 | B | Queued mid fixed gf5/gf3 p11 | Nodes at 1,500. Larger retention open |
| X166-F8 | M | Queued mid fixed glm/logistic p14 | Treatment learner only |
| X166-F9 | M | Queued mid panel ipw5/ipw3 | Nodes at 100k, direct fields only |
| X167-F1 | B | Queued mid deep guard, admit, trace, deep1/4 | Budgets at 2k and jobs at 3k. Larger deep fit open |
| X168-F4 | M | Queued long hazard | Cross-fitting and restored A |
| X168-F5 | M | Queued mid hazard hazard/pooled, iter/iterpool | Pooling at 10k |
| X168-F6 | M | Queued mid hazard tiny8/node8, pool8/nodefit8 | One byte vs automatic at 100k |
| X168-F7 | M | Queued mid fixed drift20/25 and hazard dr20/25 | Intervals at fixed horizons, 30k trace and 10k pilot |
| X169-F1 | M | Queued mid choice search and h10/h5 | Horizon location changes. Count stays one. R0 price only |
| X169-F2 | M | Queued mid choice g10/g30/g100 | Sample size at fixed intervals, g2 stage only |
| X170-F3 | B | Queued mid walk grid/binned and exact10/tied10 | Ties in same engine. 100k entry only |
| X170-F4 | M | Queued mid walk exact10/budget10 | 1 GB vs default at 10k |
| X171-F5 | M | Queued mid visits ctprice/dayprice, ct/day500 and 1000 | Resolution change. Larger ladder open |
| X171-F6 | M | Queued mid visits ct500/low500 | 80 MB vs default. 2k open |
| X171-F8 | M | Queued mid visits nu100/nu50 | Width at 10k, before continuation |
| X172-F1 | M | Queued long control | Boosting and explicit control learner |
| X172-F2 | M | Queued long placebo | 40% vs 60% and original within-Y mutant |
| X172-F10 | M | Observed [G alias](../runs/G/alias.txt) only. Gap p14 and offers | 2W vs 2W+3A, EFA-012 explanation. Original two routes below |
| X172-F11 | M | Queued long keys | Polars, value, name and index changes |
| X173-F1 | M | Queued final bands | n=400 and loose plasmode bands, gate mutation |
| X173-F5 | B | Queued late reassign/codes/small | R0 encoding switch at entry, only 1k × 10 runs through |
| X175-F1 | M | Observed continuation benchmark reconstruction. Gap p07 | Binary and weighted controls. Original guide_fit below |
| X175-F2 | B | Queued late separate/benchmark/anchor | 20k separation, benchmark toggle at 10k. R0 open |
| X176-F1 | B | Queued final gamma | Mixed grid with 1.500001 |
| X176-F2 | M | Queued late lp100/lp355 and gamma | Width at 2k, selected solver at 3k. Historical sizes open |
| X176-F3 | M | Queued final tips | OR vs RR, null 0 vs 1 |
| X176-F4 | M | Queued late tilt/complete | Missingness at 10k. R0 open |
| X177-F4 | M | Queued late redraw/arms/matched | K=3 vs 5 same stream. Full redraw pricing open |
| X178-F1 | M | Queued final cache | Edit and restore same Series |
| X178-F2 | M | Queued late dr/drminus/drplus | include_refits off vs on |
| X178-F3 | M | Queued final units | Cross-fitting at fixed span and omitted-span mutant |
| X179-F1 | M | Queued late swapglm/swapentry | Explicit alternatives vs default entry. Default timing open |
| X179-F4 | M | Queued late pointplan/point | Plan vs execute at 100k |
| X179-F7 | M | Queued late five/three | Visits at 5k. R0 open |
| X181-F4 | M | Queued late trace/split/long | Operation split at 10k. Matched n change and R0 held |
| X182-F5 | B | Observed [p13 history](../R-bounds-next-history-results.md) and [fresh draws](../R-bounds-next-main-results.md). Queued final propensity p12 | No supported intervals. Upper-only and boundary label checks queued |
| X182-F7 | M | Queued final missing p15 | 0.010001 vs 0.01. Verify intermediate scope separately |
| X182-F10 | B | Queued final walk q03 | Halve step bound |
| X182-F13 | M | Queued final clusters reconstruction | Equal and intermediate imbalance. No archived script |
| X182-F18 | M | Queued final assessment | 799 vs 800 and move one row |

## Closure priorities

1. **X148-F7 (major)**. Plans `3fc1353fc3cf4f8e45a870898e4ce3a24f758929`, `rows/X148/fixes/F7/review-1.md:3–9` and `plan.md:46–63` identify p4 as scratch. The header’s family_roundtrip command exercised the minor case. Reconstruct the clustered case using pinned `tests/unit/test_cv_targeting.py:879–948`, 40 clusters, four folds, then five. Check the covariance diagonal, equality of the arm-mean contrast variance and ATE variance, and a mutation using global cluster centering. State reconstruction explicitly.
2. **X165-F1, X172-F10 and X175-F1 (major)**. Preserve existing results. Supplement with the cited binary p03c, the two original negative-control calls (p14 and offers), and the original stratum benchmark p07. The existing G probe establishes a related explanation defect only. Binary p03c differs from Gaussian p03d on multiple dimensions.
3. **X158-F6 (major)**. Replace the stale related-test row with the first confirmation and its [qualification](X158-a2-challenge.md). The old law lacks a uniform positive density bound. Do not attribute failure to the former targeting implementation. The [scope](../R-dose.md#coverage) excludes the full A1 diagnostic battery. Keep EFA-031/032 separate.
4. **Evidence boundaries**. Do not infer a new issue from earlier known limits X151-F5/F18 or the measured X151-F16 shortfall. EFA-030 concerns documentation. Do not use X165-F10’s conditional coverage as a rate over all attempts. EFA-043 concerns survival documentation, outside the X162-F1 label variants. Keep price checks, smaller fits and projected memory distinct from completion at historical scale.
