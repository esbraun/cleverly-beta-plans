# Post-fit confidence scorecard

This supplements the [main scorecard](../external-follow-up-audit-findings.md#confidence-scorecard) for library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. EFA numbers refer to [the findings](../external-follow-up-audit-findings.md#findings). **With stated caveats** permits the narrow use described in that row. **No** means I would withhold high-stakes clearance, including when verification is insufficient. A diagnostic or illustration alone cannot validate the fitted effect. Exposure ranking, targeting curves and learned rules are covered separately.

### How to read the scale column

* **Pilot** means a [fresh operation at 10,000 × 100](H-post-pilot-results.md) on both a five-column learner (L0) and CatBoost (L1), unless qualified. **Extended** adds [numeric L0 measurements](H-post-run-b-results.md#numeric-results) through 100,000 × 300. It does not imply L1 extension. The two survival plots use two times. The [operation list and inputs](probes/H2/post.py#L21-L103) distinguish binary outcomes, missingness, repeat fits, plots and prepared inputs.
* Ratios below are [medians of three warm paired wall-time ratios](H-post-pilot-results.md#comparisons-with-the-paired-fit) on numeric pilot inputs. A ratio above one means the tool took longer than its paired fit on that fixture. Refitting ratios divide by actual full refits first. Plot clocks include drawing. A cost comparison at one size establishes no growth rate. Broader checks on [hospital data](../external-follow-up-audit-findings.md#b1-hospital-outcomes) are functional evidence on a different design.
* **No** in the scale column means the full requested envelope remains unverified. The [disposition review](H-post-disposition-review.md) reports 124 measured keys, 131 deferred, four forecast holds and 285 blocked. The latter three classes give no observed runtime. [Earlier sequential timings](../external-follow-up-audit-findings.md#point-timing-and-memory) include reused results. A call inside a battery does not acquire a separate timing.

## Assessment, validation and diagnostics

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Combined assessment · `assess()` | with stated caveats | Triage only. Inspect members and deferred checks. | A trial model inventory can read as passed. The introductory example omits a deferred check. | No. L0 pilot 6.23× fit. Separate [100k review](reviews/H.md) also exceeded fit. | EFA-006, 008, 065 |
| Quick validation · `validate()` | with stated caveats | [Three checks ran](runs/B2/native_uplift.txt#L86-L100) and one needed attention. | Distinguish the quick report from all available diagnostics and sensitivity analyses. | No standalone ladder | [Quick-check scope][quick] |
| Diagnostics · `run_all()` | with stated caveats | [Pilot membership](H-post-pilot-results.md#returned-work) matched the diagnostics in the combined assessment. | Nuisance warning inside the report despite empty Python warning counts. Refutations and learners deferred. | No. L0 pilot 5.79× fit. | [Pilot](H-post-pilot-results.md) |
| Positivity · `support()` | with stated caveats | Check estimated weights and arm counts on included covariates. Hospital adjustment omitted the weak-site indicator. | Distinguish a positivity report from an interval support label. Check the unrounded floor and whether an arm count exists. | No. Extended. | [Hospital analysis][hospital], EFA-032, 044, 119 |
| `nuisance_models()` | with stated caveats | Inspect flagged models individually. No calibration guarantee from report completion. | Model availability and warnings depend on the estimator. | No. L0 pilot 5.69× fit. | [Returned work](H-post-pilot-results.md#returned-work), EFA-008 |
| Inverse-weight calibration | no | No independent level or power assessment of the individual tests here. | Aggregate nuisance records omit the per-member readings. | No isolated ladder | [Pilot limits](H-post-pilot-results.md#diagnostic-reconciliation) |
| Influence · `influence()` | with stated caveats | [Fixed score and variance checks](F-core-results.md) support selected calculations. The tail-loss prediction lacks general validation here. | Inspect this separately from the default battery. | No. Extended. | [Quick-check scope][quick], EFA-001 |
| `score_equations()` | with stated caveats | [32 comparisons](R-final-slice-results.md) across 26 fits recovered the reported scale. The omitted-span control changed decisions. | A solved equation gives no coverage verdict. | No. Extended. | [Unit checks](runs/R-final-slice/units.jsonl) |
| `corrections()` | no | No applicable positive case in the ordinary pilot. | A skipped correction check supplies no assurance about drift. | No isolated ladder | [Pilot membership](H-post-pilot-results.md#returned-work) |
| `tuning()` | no | No independent check of selected tuning histories here. | Inspect the retained fits before interpreting a selection. | No isolated ladder | [Diagnostic API][api] |
| `truncation_curve()` | with stated caveats | Compare a fixed target and inspect the fraction changed. Adaptive IPTW can change the target. | A stable sweep does not clear a binding bound or repair a rounded reason. | No. Eight pilot rows, L0 1.82× fit. | [Guide][quick], [bound comparisons](reviews/R-threshold-rendering.md), EFA-122 |
| Point covariate balance | with stated caveats | Hospital weighted contrast agreed with separate arithmetic. Use for measured covariates only. | Redraw reference and feature count matter. Reusing a table avoids repeating the calculation. | No. Pilot 320.31× L0 and 1.97× L1. | [Hospital][hospital], [redraws](R-res-late-pilot-results.md#x177-f4--balance-redraws) |
| Balance over time | no | A five-visit replay returned a table. Its full repeated reference remains unverified. | Keep table generation separate from rendering. | No. [Cold 10k × 100](R-res-late-pilot-results.md#x181-f4--plots-over-time). | X181-F4 remains open at the original size |
| Conditional effect heterogeneity test | no | Reusing the first intercept tuple preserved the result on the checked basis. | Repeated scans can dominate the fit. | No. [466-term warm comparison](reviews/R-projection-result.md) 2.69× fit. | EFA-116 |
| Registered study verdicts and replication summaries | no | [Eight studies](F-continuation.md#coverage) had 92 checked primary truths. One of 62 controls failed to distinguish the matched positive. | Read actual tolerances, failed cells and the specific target. | No independent study-run ladder | EFA-025–027 |

### Learner checks

The [learner guide][learners] distinguishes nine checks. The base report can defer the entire group. A warning count or successful call does not estimate power.

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| `learners()` report | no | No complete validation across learner classes. | One supported SNMM fit recommends a check unavailable for that GLM. | No battery ladder | EFA-050, 065, 108 |
| Calibration | with stated caveats | Inspect slopes and inverse weights as descriptive signals. | The separate [warning control](R-swap-warning-results.md) addresses output behavior only. | No isolated ladder | EFA-108 |
| Overfit gap | no | No independent sensitivity check for the gap here. | Small movement cannot exclude bias. | No isolated ladder | [Learner guide][learners] |
| Drift | with stated caveats | Use training-share changes as a stress check. | The same extrapolation warning appeared 20 times on one dose call. | No. [Fixed dose comparison](R-swap-warning-results.md). | EFA-108 |
| Swaps | with stated caveats | Comparing fits cannot establish which learner is correct. | The warning appeared six times on the explicit swap call. | No. Default-library cost remains open. | [Swap review](R-swap-warning-results.md), EFA-108 |
| Density calibration | no | No independent check of local detection across dose laws. | A density diagnostic does not license a policy shift. | No isolated ladder | [Learner guide][learners], EFA-033, 035 |
| Ratio balance | no | No planted imbalance check for the full family of functions. | Check which directions the reported balance uses. | No isolated ladder | [Learner guide][learners] |
| History calibration | with stated caveats | Verified a projection on the point input. Detection power remains open. | Preview used a synthetic calibration basis. It avoided projecting the analyst's data. | No. [100k point check](R-res-late-pilot-results.md#x179-f4-and-f7--history-costs) and smaller panels. | X179-F4, F7 |
| Subsample ladder | no | The single-fraction subset experiments do not calibrate this ladder. | Verify eligibility and the design used to draw subsets. | No isolated ladder | [Subset guidance][subset] |
| Learner reassignment | no | The related refutation experiment had only ten untied nulls. | Separate selection of the reference mechanism from evidence against the analyst's fit. | No. [Cold planning checks](R-res-late-pilot-results.md#x173-f5--reassignment). | [Reassignment evidence][tie] |

## Sensitivity analyses

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Sensitivity · `run_all()` | with stated caveats | Five members returned payloads on the complete point input. | Benchmark, simulation and continuous marginal bounds were deferred. Missingness checks did not apply. | No. [Grouped runs](H-post-run-b-results.md#grouped-results) include 30k × 100 on both learners and 100k × 20 on L1. | [Membership](H-post-pilot-results.md#returned-work) |
| E-value | with stated caveats | [Published conversions][exact] agree. Distinguish equal from unequal confounder associations. | Verify the selected ratio. A DR-TMLE call can require refits. | No. Extended for ordinary point TMLE. [DR-TMLE replay](R-res-late-pilot-results.md#x178-f2--dr-tmle-e-value) separate. | EFA-004, 009 |
| Sensitivity elements | with stated caveats | [Binary example][exact] checks residual and representer moments. | Confirm outcome scale and target before reuse. | No. Extended. | [Exact calculations][exact] |
| Omitted confounding | with stated caveats | Zero axes and ordered strength grid agreed. The [401(k) SE](G-pension-results.md) remains discrepant across recipes. | Distinguish fixed-fit arithmetic from study replication. | No. Pilot. | [Exact calculations][exact] |
| Robustness value | no | No independent root verification for every requested null and interval here. | A returned dictionary gives no evidence of solver stability across fits. | No. Pilot. | [Pilot limits](H-post-pilot-results.md#diagnostic-reconciliation) |
| Contour table | with stated caveats | Inspect directions against the [binary bounds][exact]. | The 400-row pilot count alone does not check every vertex. | No. Extended. | [Pilot membership](H-post-pilot-results.md#returned-work) |
| Benchmark omission | with stated caveats | A separate regression confirmed the denominator and implied strength. | The guide mistakes residual gain relative to remaining variance for the share explained. | No. One pilot omission and [hospital][hospital] use. | [Review](reviews/G.md), EFA-005 |
| Marginal bounds | with stated caveats | [Binary grid and catheterization][worked] support selected endpoints. The latter uses archived predictions. | Use exact gamma and per-row frame flags when printed rows coincide. | No. Extended for binary. [Cold continuous check](R-res-late-pilot-results.md#x176-f2-and-f4--quantiles-and-missing-outcomes) separate. | EFA-121 |
| Missingness tilt | no | Zero and direction checks passed. The positive license extends beyond tested shifts and levels. | A table can lose the descriptive qualification. | No. Eleven pilot rows, L0 1.31× fit. | [Tilt review](reviews/G-tilt-scope-challenge.md), EFA-098, 099, 103 |
| Tipping gamma | with stated caveats | [Independent bisections](FG-cross-check-results.md) reproduced the interval searches. Ratio defaults matched explicit one. | Read the chosen null and the parent tilt's limitations. | No. No crossing on the pilot, L0 5.51× fit. | [Root checks](R-final-slice-results.md), EFA-103 |
| Simulated confounding | no | [Point anchor][exact] and three refits in a four-cell pilot. | Exact-time survival can enumerate impossible ties. | No. Binary pilot only for the paired comparison. | [Tie review](H2-continuation.md), EFA-020 |
| Observed-confounder calibration | no | A selected strength returned. No general independent calibration check. | Account for benchmark work when names are supplied. | No. [Cold check](R-res-late-pilot-results.md#x175-f2--calibration-with-a-benchmark). | X175-F2 |

## Refutation and planning

The [refutation study][g] reports denominators, Monte Carlo errors, exact intervals and alarm rules. Counts below apply to the specified laws and do not establish error-rate ceilings. A stale shuffle, planted bias or corrupted standard error tests detection of that change only. The [SDR fits](G-results.md#evidence-and-scope) were experimental even when their placebo and negative controls issued calibrated decisions. **Battery only** refers to the default call below. There are no per-test wall times from that call.

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| `planned_refits()` | with stated caveats | The default point preview matched 60 refits and bounded the 240 model fits. | A fit count does not determine runtime or establish availability of a verdict. | No. [Paired previews](H-post-R1-results.md#what-was-measured) and [hospital][hospital] calls. | [Count review](H-post-R1-results.md) |
| Default `refute()` | with stated caveats | All three default tests delivered 20 finite values each on the timed inputs. | Read the selected target and whether each decision is descriptive. Hospital calls were descriptive. | No. [Grouped L0](H-post-run-b-results.md#grouped-results) reached 30k × 100 raw. [L1](H-post-R1-results.md) reached 10k × 100 raw. Hospital journey 200k × 150. | [Four L1 forecast holds](H-post-disposition-review.md#four-immediate-holds) |
| Placebo · point and sequential | with stated caveats | On clean continuous and binary point inputs each rejected 25/500. SDR rejected 22/500. Stale controls separated. | A valid shuffle cannot rule out hidden confounding. | No. Battery only. | [Null screens][g], [controls][plants] |
| Placebo · exact-time survival | with stated caveats | 32/500 clean rejections on one cause and horizon. | Distinguish the .05 decision from the .122 gross-error reference. | No dedicated ladder | [Survival comparison][g] |
| Placebo · band permutation and band Markov | no | Classifier routes rejected 66/1,250 and 69/1,250 clean trials. Each detected 100/100 stale assignments. | A density route received an unwarranted calibrated pass. The null descriptions conflict. | No dedicated ladder | [Band study](G-band-main-results.md), EFA-079–082 |
| Random common cause | with stated caveats | Leaking outcome information into noise changed the estimate in the planted examples. | Descriptive. Longitudinal summary omits the added visit columns. | No. Battery only. | [Controls][plants], EFA-100 |
| Subset | with stated caveats | Exact-time survival rejected 23/500 clean trials. The spread controls reacted to changed SEs. | Point and panel readings were descriptive. Check sampling design before interpreting spread. | No. Battery only. | [Null screens][g], [subset limits][subset] |
| Negative control outcome | with stated caveats | Continuous point, binary point and SDR had 24, 30 and 17 clean rejections per 500. The hidden-cause plant separated. | Check the actual control contrast. A treatment alias can be described as zero. | No dedicated ladder | [Controls][plants], EFA-012 |
| Future treatment | with stated caveats | SDR displayed p below .05 in 27/500. A later-control plant moved the reading. | Descriptive only. No validated accept/reject decision follows. | No dedicated ladder | [Descriptive checks](G-results.md#descriptive-readings) |
| Dummy outcome | with stated caveats | 41/500 clean joint failures. The 99% upper endpoint .11874 exceeds .10. | Use the joint rule. The generated coverage statistic concerns the simulation. | No dedicated ladder | [Null screens][g], [controls][plants] |
| Simulated outcome | with stated caveats | 23/500 clean joint failures. Bias, SE and coverage plants each detected 100/100. | Requires a defensible generating process and sufficient replicates. | No dedicated ladder | [Null screens][g], [controls][plants] |
| Plasmode | with stated caveats | 32/500 clean joint failures. All three large plants separated. | Results depend on the frozen model. | No dedicated ladder | [Null screens][g], [controls][plants] |
| Reassignment | no | Zero confident failures in 500 nulls, only ten untied. The 100 interaction plants were all untied and detected. | No power estimate for tied alternatives. Silence cannot certify the analysis. | No. [Planning checks](R-res-late-pilot-results.md#x173-f5--reassignment) separate from production. | [Tie analysis][tie] |
| Bootstrap stability | with stated caveats | Positive spread and agreement with zero added error in the descriptive experiment. | A bootstrap rank tail provides no hypothesis test here. | No dedicated ladder | [Controls][plants] |
| Bootstrap measurement error | with stated caveats | Zero error matched stability. The large-error plant increased the mean in the tested law. | Scenario analysis only. | No dedicated ladder | [Controls][plants] |

## Plots and annotations

The [plot inventory][plots] and [timed calls](H-post-pilot-results.md#returned-work) have different scopes. Every pilot figure drew data. Axis counts do not verify numerical coordinates, annotations or uncertainty. Read the notes and check the underlying result before publication.

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Forest | no | Hospital examples retained experimental notes. | Some reference methods read as TMLE and a custom ratio reads as a difference. | No. Extended. | [Reference estimators](C-auxiliary-results.md), EFA-062, 084 |
| Curve | with stated caveats | Selected [survival](B5.md) and [dose](C-journey-results.md#b6-dose) outputs checked. | Verify time keys and compare band status separately. | No. Extended on two-time survival only. | EFA-014, 021–023 |
| Sensitivity | with stated caveats | Check coordinates against the prepared eight-row truncation table. | The rendering cost excludes preparing that table. | No. L0 pilot 2.67× fit. | [Prepared plots](H-post-pilot-results.md#refitting-work-and-separate-input-clocks) |
| Confounding | with stated caveats | The E-value curve allows unequal associations in the checked example. | The quickstart's exclusion rule can mislead. | No. Prepared E-value, L0 pilot 1.43× fit. | [Independent check](reviews/A.md), EFA-004 |
| Overlap | with stated caveats | Read the distribution of fitted probabilities only. | A displayed overlap cannot establish support within omitted groups. | No. Extended. [Cold draws](H-post-run-b-results.md#numeric-results) sometimes exceeded fitting. | [Hospital][hospital] |
| Weights | with stated caveats | Inspect by time against the fitted weight vectors. | Two-time performance cannot settle long-history costs. | No. Extended on two-time survival. | [Plot measurements](H-post-run-b-results.md#numeric-results) |
| Balance | with stated caveats | Point and [longitudinal](R-res-late-pilot-results.md#x181-f4--plots-over-time) calls built figures. | A plot from a fit may recompute the table. | No. Pilot 320.53× L0 and 2.00× L1. | [Paired comparison][paired] |
| Calibration | no | No independent check of all displayed slopes or curve values. | Verify which predictions and observations enter each plot. | No. L0 pilot 6.86× fit. | [Paired comparison][paired] |
| Influence | with stated caveats | Check flagged units against the underlying influence report. | Rendering and computing the diagnostic are distinct calls. | No. Extended. | [Pilot](H-post-pilot-results.md), [extension](H-post-run-b-results.md) |
| Repeated splits | with stated caveats | Two splits in the measured input. | The plot cannot establish validity of a repeated-split band. | No. Extended. | [Pilot](H-post-pilot-results.md), EFA-046 |
| Learners | no | No independent validation of plotted selection or weights here. | Distinguish selection weights from predictive validity. | No separate ladder | [Plot inventory][plots] |
| Bootstrap | no | No independent check of the plotted distribution here. | Inspect the target and number of usable refits. | No separate ladder | [Plot inventory][plots], EFA-024, 104 |
| Zipper | no | No independent check of plotted study hits and misses here. | Check study truth and denominator separately. | No separate ladder | [Plot inventory][plots] |
| Plot notes | no | Survival notes distinguished point and band status in one journey. | The dose plot omitted the experimental band warning. | No isolated ladder | [Survival](B5.md), [band replay](B6-review.md), EFA-021 |

## Results, transformations and persistence

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Summary | with stated caveats | Compare displayed values to unrounded result fields. | A rounded gamma can merge opposing licenses. An auxiliary summary can name the wrong adjustment. | No isolated ladder | [Threshold review](reviews/R-threshold-rendering.md), EFA-063, 121, 122 |
| Table and dictionary export | no | Point estimates may survive while qualifications change. | Check band status, tilt evidence and printed warnings alongside the export. | No isolated ladder | EFA-022, 054, 087, 089, 099 |
| Contrast | no | Selected [linear and ratio calculations](C-journey-results.md#b4-visits) agreed. | Support can extend to unmeasured functions or quantities. | No isolated ladder | [Point review](reviews/C-derived-review.md), EFA-042, 088 |
| Named survival ratio | with stated caveats | [Ten ratios](C-journey-results.md#b5-event) agreed with named levels at separated times. | Verify cause, scale and distinct time keys. Some documented helpers are unavailable. | No isolated ladder | EFA-014, 043 |
| Scalar transformations | no | Check transformed nulls explicitly. | A doubled trial projection retained the original interval description. | No isolated ladder | [Scalar checks](C-postfit-results.md), EFA-085, 086 |
| Covariance | with stated caveats | Selected [panel matrices and variances](C-journey-results.md#b4-visits) agreed on stored and restored objects. | Preserve key order and any leverage correction. | No isolated ladder | [Contrast review](reviews/C-derived-review.md) |
| Simultaneous bands | no | Scope depends on the tested family and reference law. | Duplicate members, changed families and missing export status affect interpretation. | No isolated ladder | [Band checks](DG-reproduction.md), EFA-045, 046, 105 |
| Percentile bootstrap intervals | no | Three usable refits can still receive support. The arm-specific targets lack the ATE study's validation. | Inspect refit count, target and method separately. | No general ladder | [Count review](reviews/D-bootstrap.md), EFA-024, 104 |
| Save and load | with stated caveats | [Seven scalar fits](C-postfit-results.md) and [five additional journeys](C-journey-results.md) preserved measured fields. | One order control was invariant. Unmeasured metadata and dtype identity remain open. | No isolated ladder | [Journey checks](C-journey-results.md) |
| Named refit replay | with stated caveats | Six scalar pairs and four sequential refits reproduced on checked inputs. | Preserve feature identities, seeds and requested target. | No isolated ladder | [Scalar](C-postfit-results.md) and [sequential](C-journey-results.md) checks |

[quick]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/assessment.md#run-one-check-at-a-time
[api]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/assessment.py#L4402-L4451
[learners]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/methods-learners.md#L658-L683
[subset]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/refutation.md#L70-L98
[plots]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/plotting/__init__.py
[hospital]: ../external-follow-up-audit-findings.md#b1-hospital-outcomes
[exact]: G.md#areas-that-look-sound
[worked]: ../external-follow-up-audit-findings.md#sensitivity-calculations-and-controls
[g]: G-results.md#false-alarms-on-the-12-l2-verdicts
[plants]: G-results.md#planted-defects-and-decision-controls
[tie]: G-results.md#reassignment-and-the-propensity-tie
[paired]: H-post-pilot-results.md#comparisons-with-the-paired-fit
