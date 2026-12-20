# External follow-up audit findings

- Auditor: Codex (GPT-6), Astra 6.3 high reviewers, Sol 6.2 documentation runner
- Date: 2026-12-19–20
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: 0.2.11 in A. All other probes used the pinned 0.2.11 source.
- Machine: Windows 11 build 26300, 10 cores / 16 logical processors, 31.7 GiB RAM. Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, scikit-learn 1.10.0, CatBoost 1.2.10, LightGBM 4.7.0, PyArrow 26.0.1, polars 2.2.0, matplotlib 3.11.2. Native BLAS, MKL and OpenMP threads set to 1.
- Continuation: Debian 12 x86-64, eight vCPUs, 32 GiB, one thread per numerical library except for the declared [thread controls](external-follow-up-audit/H-threads-results.md). See [independent replay](external-follow-up-audit/runs/wave-hospital.txt), [hospital environment](external-follow-up-audit/runs/B1-1/packages.txt) and [pages](external-follow-up-audit/runs/wave-pages.txt) for separate package versions.
- Workstreams: A, B1–B6, C–G, H1, H2 and R. The coordinator and in-session reviewers used GCP workers for the continuation. See [coverage](#coverage) for departures from the original assignments.
- Time spent: about 1.5 hours for the initial pass, then 18 hours 47 minutes through 10:54 Pacific on December 20. The coverage table records which checks are complete and where work remains.

## Summary

**126 confirmed findings** include 26 critical, 8 major, 76 moderate and 16 minor issues.

I would require independent validation before using a supported result for a high-stakes decision. In two randomized cost examples with a true increase of 0.25, nominal 95% intervals covered only 64% and 74% of the time, with no inference warning on any miss. Coverage was 95.6% for the Gaussian comparison. Other randomized examples showed undercoverage with many predictors (74.38%) and benefits concentrated in a few sites (90.04%). The high-dimensional fit warns about narrow intervals in print, but its exported table retains support without that warning. A survival analysis reported 12% relapse where its own fitted risk was 8%, and recoding a feature could yield a supported effect modifier for a subgroup with no treatment variation. Support also extended beyond the targets, settings and refit counts that the cited studies evaluated. Two sensitivity explanations could make confounding look less plausible than the calculations justify. The point influence curve, fold separation, selected sensitivity formulas and several explicit refusals behaved as expected on the checked examples.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| EFA-001 | S1 | confirmed | validity | POINT | Supported point ATE intervals can reverse the sign of a rare-cost effect |
| EFA-002 | S1 | confirmed | validity | SUPPORT | The logistic correction can use a much tighter probability bound than the cited study |
| EFA-014 | S1 | confirmed | validity | SURV | Two distinct event times can return the same supported risk and interval |
| EFA-016 | S1 | confirmed | validity | LONG | Adding one to a binary blip feature bypasses the SNMM identification refusal |
| EFA-024 | S1 | confirmed | validity | SUPPORT | Three refits suffice for a supported percentile 95% interval |
| EFA-033 | S1 | confirmed | validity | SUPPORT | T21 presents a larger capped dose shift as checked by the smaller-shift study |
| EFA-034 | S1 | confirmed | validity | SUPPORT | Per-arm outcome fits label unmeasured risk and odds ratio intervals supported |
| EFA-035 | S1 | confirmed | validity | SUPPORT | A three-bin density approximation keeps T21's calibration label |
| EFA-036 | S1 | confirmed | validity | SUPPORT | Restricting treatment covariates leaves unmeasured ratio intervals labelled supported |
| EFA-037 | S1 | confirmed | validity | SUPPORT | A visit-5 RMST check also licenses the visit-4 difference |
| EFA-038 | S1 | confirmed | validity | SUPPORT | Survival contrasts license unmeasured arm risks and earlier visits |
| EFA-041 | S1 | confirmed | validity | MED | Interventional risk ratios without an intermediate confounder inherit calibration from a different design |
| EFA-048 | S1 | confirmed | validity | LONG | Two supported SNMM intervals undercover when a rare cell just clears the information floor |
| EFA-054 | S1 | confirmed | validity | POINT | A supported in-sample ridge ATE interval covers 74.38% at 250 covariates and 500 rows |
| EFA-055 | S1 | confirmed | validity | POINT | Supported intervals cover 90.04% when treatment benefits are concentrated in a few sites |
| EFA-056 | S1 | confirmed | validity | SUPPORT | Composite TMLE inherits support for arm means and ratios measured under DR-TMLE |
| EFA-057 | S1 | confirmed | validity | SUPPORT | Design I case-control odds ratios receive the risk ratio's validation label |
| EFA-081 | S1 | confirmed | seam | REFUTE | Band placebo checks can pass using a density method excluded by their calibration study |
| EFA-088 | S1 | confirmed | validity | SUPPORT | Point contrasts receive measured support for two unmeasured functions of arm risks |
| EFA-090 | S1 | confirmed | validity | SUPPORT | Derivative C-TMLE grants ATE evidence to arm means and direct ratios |
| EFA-091 | S1 | confirmed | validity | SUPPORT | Fold-targeted CV-TMLE grants both arm means the ATE study's support |
| EFA-093 | S1 | confirmed | validity | SUPPORT | Empty survival guard gives ordinary hazard risks the corrected engine's validation |
| EFA-103 | S1 | confirmed | validity | SENS | Missingness tilt licenses intervals beyond the measured γ values and confidence level |
| EFA-104 | S1 | confirmed | validity | SUPPORT | The point ATE's bootstrap evidence is applied to both arm risks |
| EFA-105 | S1 | confirmed | validity | SUPPORT | The seven-target cross-fitted band grants support to larger joint families |
| EFA-107 | S1 | confirmed | validity | POINT | Supported pointwise dose intervals under-cover near the boundary |
| EFA-003 | S2 | confirmed | seam | POINT | Clustered point fits can crash or change intervals when arm labels change |
| EFA-004 | S2 | confirmed | seam | DOCS | The quickstart rules out confounding that its own E-value plot allows |
| EFA-005 | S2 | confirmed | seam | DOCS | The guide credits W1 with explaining 99.5% of residual variation when it explains about 50% |
| EFA-006 | S2 | confirmed | scale | DIAG | The first default assessment takes longer than a lightweight point fit |
| EFA-019 | S2 | confirmed | seam | LEARN | Treatment pipelines crash under screening or user nesting, even without sampling weights |
| EFA-020 | S2 | confirmed | scale | SENS | Continuous-time confounding replay enumerates impossible ties across all causes |
| EFA-113 | S2 | confirmed | scale | POINT | A declared direct Riesz basis keeps every fold's unused sorted history |
| EFA-116 | S2 | confirmed | scale | COND | Repeated intercept scans make one heterogeneity test cost more than the fit |
| EFA-007 | S3 | confirmed | seam | DOCS | Capabilities promises support for a Riesz ATE that reports experimental |
| EFA-008 | S3 | confirmed | seam | DIAG | The adaptive trial assessment calls a model inventory a passed check |
| EFA-009 | S3 | confirmed | seam | SENS | A survival E-value prompt offers a risk difference as the only choice for two risks |
| EFA-010 | S3 | confirmed | seam | MED | The continuous-dose refusal recommends a keyword the mediation design rejects |
| EFA-011 | S3 | confirmed | seam | DATA | An unused integer column bypasses the column-label refusal |
| EFA-012 | S3 | confirmed | seam | REFUTE | A negative-control estimate of +3 is described as zero by construction |
| EFA-015 | S3 | confirmed | seam | DOCS | The trial guide links to conflicting accounts of selective enrollment |
| EFA-017 | S3 | confirmed | seam | COND | Candidate order still moves CatBoost estimates and adjusted p-values |
| EFA-018 | S3 | confirmed | seam | STUDY | The selective-enrollment record names the wrong outcome weighting method |
| EFA-021 | S3 | confirmed | seam | PLOT | Dose plot notes omit the experimental band warning |
| EFA-022 | S3 | confirmed | seam | RESULT | The dose table exports band bounds with only the pointwise support label |
| EFA-023 | S3 | confirmed | seam | SUPPORT | The dose band credits a pointwise tail scenario with measuring simultaneous coverage |
| EFA-025 | S3 | confirmed | validity | STUDY | The survival evidence table omits a bias tolerance larger than the relapse effect |
| EFA-026 | S3 | confirmed | seam | DOCS | Four survival pages mark calibration thresholds as unused despite a binding failure |
| EFA-027 | S3 | confirmed | validity | STUDY | The joint-coverage control can pass with zero gain from the band |
| EFA-028 | S3 | confirmed | seam | SUPPORT | The unweighted survival label quotes the weighted calibration failure |
| EFA-029 | S3 | confirmed | seam | SUPPORT | The binary cross-fitted survival row quotes the three-arm efficiency failure |
| EFA-030 | S3 | confirmed | seam | DOCS | The inference reference says clustered ATT has never been measured with individual treatment |
| EFA-031 | S3 | confirmed | seam | DOCS | The dose-response reference quotes the previous estimator's registered coverage |
| EFA-032 | S3 | confirmed | seam | SUPPORT | The dose interval’s support reason denies any measurement below the floor |
| EFA-039 | S3 | confirmed | seam | SUPPORT | Both learned third-arm point rows cite only a deliberately wrong probability control |
| EFA-040 | S3 | confirmed | seam | SUPPORT | G30's secondary study citation names a different targeting algorithm |
| EFA-042 | S3 | confirmed | seam | MED | Lower-level contrast functions upgrade unmeasured mediation quantities to supported |
| EFA-043 | S3 | confirmed | seam | DOCS | The survival reference points to unavailable contrast helpers |
| EFA-045 | S3 | confirmed | seam | RESULT | Duplicating a leverage-corrected family narrows the direct helper's band |
| EFA-046 | S3 | confirmed | seam | SUPPORT | The repeated-band helper labels an unmeasured G44 t band supported |
| EFA-047 | S3 | confirmed | scale | DOCS | The C-TMLE cost guide counts the reference level as a search column |
| EFA-049 | S3 | confirmed | seam | SUPPORT | A pooled CV-TMLE result cites a study that targets separately within each fold |
| EFA-050 | S3 | confirmed | seam | LONG | A supported SNMM interval directs GLM users to an unavailable learner check |
| EFA-051 | S3 | confirmed | seam | SUPPORT | D08 lists a bias control and diagnostic as passing evidence for missing outcomes |
| EFA-052 | S3 | confirmed | seam | SUPPORT | A binary missing-outcome result inherits the wrong three-arm coverage figure |
| EFA-053 | S3 | confirmed | seam | DOCS | The DR-TMLE results table disagrees with the measurements it cites |
| EFA-058 | S3 | confirmed | seam | DOCS | The case-control evidence summary still reports all checks passing |
| EFA-059 | S3 | confirmed | seam | DOCS | The case-control study gives inconsistent per-control weights |
| EFA-060 | S3 | confirmed | seam | SUPPORT | The six-level policy efficiency warning appears on continuous treatment |
| EFA-061 | S3 | confirmed | seam | DOCS | The six-level longitudinal policy study misstates the nuisance models it tested |
| EFA-062 | S3 | confirmed | seam | PLOT | A forest plot labels three longitudinal reference estimators as TMLE |
| EFA-063 | S3 | confirmed | seam | RESULT | The adaptive IPTW adjustment summary assigns the final propensity to the one-step estimate |
| EFA-064 | S3 | confirmed | seam | RESULT | A post-fit message suggests cross-fitting without its outcome-bound prerequisite |
| EFA-068 | S3 | confirmed | seam | DATA | The adjustment error suggests adding an indicator while the original gap remains invalid |
| EFA-072 | S3 | confirmed | seam | DOCS | The documented targeting group causes an untyped Riesz planning error |
| EFA-075 | S3 | confirmed | seam | SUPPORT | Pooled DR-TMLE limits quote superseded uncertainty measurements for cells that still fail |
| EFA-076 | S3 | confirmed | seam | SUPPORT | Four support rows retain warnings for cells that now pass |
| EFA-077 | S3 | confirmed | seam | DOCS | Five method pages give earlier readings as current results |
| EFA-079 | S3 | confirmed | seam | REFUTE | The longitudinal band placebo narrative understates the rejection count |
| EFA-080 | S3 | confirmed | seam | REFUTE | The validation reference incorrectly promises a descriptive reading after a classifier change |
| EFA-082 | S3 | confirmed | seam | REFUTE | The band placebo report describes treatment as both independent of covariates and dependent on them |
| EFA-083 | S3 | confirmed | seam | DOCS | The cumulative-bound page misidentifies the learners tested |
| EFA-084 | S3 | confirmed | seam | PLOT | A forest labels the guide's custom risk ratio as a difference |
| EFA-086 | S3 | confirmed | seam | RESULT | A doubled trial projection still claims an interval for the original projection |
| EFA-087 | S3 | confirmed | seam | LONG | The longitudinal table drops simultaneous limits that the point table exports |
| EFA-089 | S3 | confirmed | seam | RESULT | The point table exports simultaneous limits without their separate support label |
| EFA-092 | S3 | confirmed | seam | SUPPORT | T11 points arm-mean users to a study of the difference |
| EFA-094 | S3 | confirmed | seam | LONG | The method list offers five incompatible estimators for a fixed continuous regimen |
| EFA-095 | S3 | confirmed | seam | RESULT | The methods table omits settings needed to start a valid plan |
| EFA-096 | S3 | confirmed | seam | POINT | A clustered C-TMLE refusal overlooks the derivative strategy |
| EFA-098 | S3 | confirmed | seam | DOCS | The public tilt docstring still says every nonzero tilt reuses the original spread |
| EFA-099 | S3 | confirmed | seam | SENS | An exported tilt interval loses its descriptive qualification |
| EFA-101 | S3 | confirmed | seam | SUPPORT | The few-cluster explanation denies recorded survival checks and misstates the reference df |
| EFA-102 | S3 | confirmed | seam | DOCS | Two generated clustered evidence descriptions call a longitudinal level a point-treatment ATE |
| EFA-106 | S3 | confirmed | seam | DOCS | The clustered standard-error range omits which variance rule was measured |
| EFA-108 | S3 | confirmed | seam | DIAG | Drift and swap checks repeat the same dose warning throughout a single call |
| EFA-109 | S3 | confirmed | scale | POINT | The adaptive trial plan counts a full grid for every final lasso path |
| EFA-111 | S3 | confirmed | seam | POINT | The dose-response memory error suggests changes that cannot reduce the density cost |
| EFA-112 | S3 | confirmed | scale | DOCS | The published longitudinal worker equation omits a fixed memory term |
| EFA-114 | S3 | confirmed | scale | POINT | A direct Riesz plan calls the full penalty grid an exact solve count |
| EFA-115 | S3 | confirmed | scale | COND | The point TMLE memory check omits conditional projection width |
| EFA-117 | S3 | confirmed | seam | DATA | A Fay refusal tells users their unadjusted jackknife weights were adjusted |
| EFA-118 | S3 | confirmed | validity | POINT | Two sample sizes decide whether a declared Riesz sieve qualifies for an interval |
| EFA-119 | S3 | confirmed | seam | RESULT | Direct Riesz reports a below-floor arm count when the count is unavailable |
| EFA-120 | S3 | confirmed | seam | SURV | Direct continuous-time survival fitting raises a raw error without naming the text covariate |
| EFA-121 | S3 | confirmed | seam | SENS | A marginal-bounds summary gives the same gamma to licensed and descriptive rows |
| EFA-123 | S3 | confirmed | scale | DOCS | The LTMLE guide promises a runtime estimate and warning unavailable in 0.2.11 |
| EFA-124 | S3 | confirmed | scale | SURV | The continuous-time price describes quadratic growth even on a fixed time grid |
| EFA-125 | S3 | confirmed | scale | LEARN | The CatBoost thread advice omits the separate prediction setting |
| EFA-126 | S3 | confirmed | seam | POINT | Foldwise DR advises collecting rare-level observations when BRR permits only two folds |
| EFA-013 | S4 | confirmed | seam | DOCS | Two examples print an outdated upper confidence limit |
| EFA-044 | S4 | confirmed | seam | SUPPORT | Rounding makes a dose support floor appear smaller than itself |
| EFA-065 | S4 | confirmed | seam | DOCS | The introductory assessment omits a deferred learner check |
| EFA-066 | S4 | confirmed | seam | DOCS | The reading guide places the settings indicator in the wrong table |
| EFA-067 | S4 | confirmed | seam | DOCS | The methods overview gives the wrong default for trials with external data |
| EFA-069 | S4 | confirmed | seam | DATA | A missing mapped assignment probability loses its column name |
| EFA-070 | S4 | confirmed | seam | DATA | The duplicate panel key refusal omits both input column names |
| EFA-071 | S4 | confirmed | seam | LEARN | The bound-plan refusal says every label points to a different unit |
| EFA-073 | S4 | confirmed | seam | RESULT | The identified-effect return annotation still omits the exact-time result |
| EFA-074 | S4 | confirmed | seam | DOCS | The quickstart understates symmetric interval coverage by one saved case |
| EFA-078 | S4 | confirmed | seam | DOCS | The foldwise DR-TMLE guide points to a retired pilot note on the pooled row |
| EFA-085 | S4 | confirmed | seam | DOCS | The technical reference omits the explicit null needed to match log-transform p-values |
| EFA-097 | S4 | confirmed | seam | DOCS | The refusal reference sends readers to the wrong object |
| EFA-100 | S4 | confirmed | seam | REFUTE | The longitudinal noise summary omits the added visit columns |
| EFA-110 | S4 | confirmed | scale | COND | The exposure ranking plan leaves its per-candidate memory note unlabelled |
| EFA-122 | S4 | confirmed | seam | SUPPORT | The missingness reason prints a floor of 0.01 above 0.01 |

**Finding map**

E-001 → EFA-001 · D-001 → EFA-002 · C-001 → EFA-003 · A-003 → EFA-004 · G-001 → EFA-005 · H2-001 → EFA-006 · A-001 → EFA-007 · B3-001 → EFA-008 · B5-001 → EFA-009 · B6-001 → EFA-010 · C-002 → EFA-011 · G-002 → EFA-012 · A-002 → EFA-013 · B5-201 → EFA-014 · B3-201 → EFA-015 · R-101 → EFA-016 · B2-101 → EFA-017 · B3-101 → EFA-018 · C-101 → EFA-019 · H2-101 → EFA-020 · B6-101 → EFA-021 · B6-102 → EFA-022 · B6-103 → EFA-023 · D-002 → EFA-024 · F-001 → EFA-025 · F-002 → EFA-026 · F-003 → EFA-027 · D-004 → EFA-028 · D-006 → EFA-029 · R-102 → EFA-030 · R-103 → EFA-031 · R-104 → EFA-032 · D-003 → EFA-033 · D-005 → EFA-034 · D-007 → EFA-035 · D-008 → EFA-036 · D-009 → EFA-037 · D-010 → EFA-038 · D-011 → EFA-039 · D-012 → EFA-040 · R-105 → EFA-041 · R-106 → EFA-042 · R-107 → EFA-043 · R-108 → EFA-044 · R-109 → EFA-045 · R-110 → EFA-046 · R-111 → EFA-047 · R-112 → EFA-048 · D-013 → EFA-049 · R-113 → EFA-050 · D-014 → EFA-051 · D-015 → EFA-052 · D-016 → EFA-053 · E-002 → EFA-054 · E-003 → EFA-055 · D-017 → EFA-056 · D-018 → EFA-057 · D-019 → EFA-058 · D-020 → EFA-059 · D-021 → EFA-060 · D-022 → EFA-061 · C-102 → EFA-062 · C-103 → EFA-063 · E-004 → EFA-064 · A-101 → EFA-065 · A-102 → EFA-066 · A-103 → EFA-067 · C-104 → EFA-068 · C-105 → EFA-069 · C-106 → EFA-070 · C-107 → EFA-071 · A-104 → EFA-072 · A-105 → EFA-073 · A-106 → EFA-074 · D-023 → EFA-075 · D-024 → EFA-076 · D-025 → EFA-077 · D-026 → EFA-078 · G-003 → EFA-079 · G-004 → EFA-080 · G-005 → EFA-081 · G-006 → EFA-082 · R-X164-01 → EFA-083 · C-108 → EFA-084 · C-109 → EFA-085 · C-110 → EFA-086 · C-111 → EFA-087 · C-112 → EFA-088 · C-113 → EFA-089 · D-027 → EFA-090 · D-028 → EFA-091 · D-029 → EFA-092 · D-030 → EFA-093 · D-031 → EFA-038 · A-108 → EFA-094 · A-109 → EFA-095 · A-110 → EFA-096 · A-111 → EFA-097 · C-114 → EFA-098 · C-115 → EFA-099 · C-116 → EFA-100 · D-032 → EFA-101 · D-033 → EFA-102 · G-007 → EFA-103 · D-034 → EFA-104 · D-035 → EFA-105 · R-114 → EFA-106 · R-115 → EFA-107 · R-116 → EFA-108 · R-117 → EFA-109 · R-118 → EFA-110 · R-119 → EFA-111 · R-120 → EFA-113 · R-121 → EFA-114 · R-122 → EFA-112 · R-123 → EFA-115 · R-124 → EFA-116 · R-125 → EFA-117 · R-126 → EFA-118 · R-127 → EFA-119 · R-128 → EFA-120 · R-129 → EFA-121 · R-130 → EFA-122 · R-131 → EFA-123 · R-132 → EFA-124 · R-133 → EFA-125 · R-134 → EFA-126

## Confidence scorecard

The [76 tool-level decisions](external-follow-up-audit/H-tool-readiness.md) separate individual diagnostics, sensitivity analyses, refutations, plots and result operations. A timing for a combined call applies only to that call.

A “no” with insufficient evidence means I would withhold clearance. A journey is one synthetic analysis and gives no coverage guarantee. The scale column names the largest relevant check, with “no” where the requested envelope is unverified.

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Point TMLE, continuous ATE | no | coverage .640 and .740 with skew. At p/n=.5, .7438 in the supported ridge case and [.706](external-follow-up-audit/probes/E/main-5.json) with experimental status and a positivity warning | printed guidance omits bound requirement, width warning absent from export | 1M × 300 numeric L0 | EFA-001, EFA-054, EFA-064 |
| Point TMLE, binary ATE | with stated caveats | .950 coverage on rare binary law, [X182-F5](external-follow-up-audit/R-bounds-next-main-results.md) .83900–.96650 entirely experimental | verify correction bound and percentile refit count | partial | EFA-002, EFA-024, EFA-104 |
| Point CV-TMLE and DR-TMLE | no | identities and controls only | T03.binary cites a fold-targeted study. D08 misstates the role of a study and D10 misplaces a failed result | no | F, R, EFA-049, EFA-051, EFA-052, EFA-053, EFA-075–078, EFA-091–092, EFA-105 |
| Risk and odds ratios, population summaries | no | option studies evaluated ATE | RR and OR can inherit ATE support | no | EFA-034, EFA-036 |
| ATT, ATC and clustered point fits | no | ATT .92875 and .93719 in steep tails, ATE .9004 with 26 unequal sites. [att6 without cluster ID](external-follow-up-audit/R-primary-results.md) .90143 experimental and .93257 supported | text reference can crash, historical SE range lacks context | no | EFA-003, EFA-030, EFA-055, EFA-106, X151-F16 |
| Missing outcomes and sampling weights | no | B1 experimental, X151 risk remains | ordinary composite support exceeds measured targets | 200k × 150 core fits | B1, EFA-056 |
| Two-phase, case-control and replicate designs | no | targeted regression and fixed ratio checks | Design I OR support, two evidence-page defects and misleading jackknife weight explanation | no | R, EFA-057, EFA-058, EFA-059, EFA-117, EFA-126 |
| Collaborative TMLE | no | no independent coverage | search warning correct, width misdescribed, stale limits | partial | EFA-047, EFA-076, EFA-077, EFA-090 |
| Adaptive TMLE, trial augmentation | with stated caveats | single shifted control law, experimental | model inventory, S6 learner and transformed interval wording | 600 × 20 cold, path lengths overstated | EFA-008, EFA-015, EFA-018, EFA-086, EFA-109 |
| Conditional and EP learners | with stated caveats | one arm pair, experimental | explicit pair needed | linear contrast 1M × 100 and 100k × 1,000 L0, EP 1M × 300, interaction costs at 10k × 100 | B2, EFA-115, EFA-116 |
| Riesz estimation | no | arm count unavailable on checked call | guide conflicts with result and planning call | 10k × 100 cold, 8.91 designs retained on a separate 1k case | EFA-007, EFA-072, EFA-113, EFA-114, EFA-118, EFA-119 |
| Stochastic, shift and incremental policies | no | shift pilot and fixed policy comparisons | shift range on both density routes, bin count on T21 | shift and incremental 1M × 100 and 100k × 1,000 L0 | EFA-033, EFA-035 |
| Exposure ranking | no | candidate order changes CatBoost estimates and adjusted p-values | budget note lacks candidate scope | 3,000 × 100 cold, 2,000 fits | EFA-017, EFA-110 |
| Learned rules and targeting curves | no | fold value and score checks, earlier gain uncertainty excluded through 300k | experimental rule and gain results, unresolved nuisance flags | 1M × 300 | [B2](external-follow-up-audit/B2-wide-1M-results.md) |
| Dose-response and continuous MSM | no | [Fresh confirmation](external-follow-up-audit/R-dose-F6-results.md) 93.28% and 94.01% coverage of supported pointwise 95% intervals | warnings name other points, band labels and historical figures can mislead | 100k guard, misleading remedy | EFA-021–023, EFA-031, EFA-032, EFA-107, EFA-111 |
| Mediation | no | matched blocks and ratios under two registered laws | inconsistent ratio labels and invalid recovery advice | 1M × 100 and 100k × 1,000 L0 | EFA-010, EFA-041, EFA-042 |
| LTMLE, longitudinal contrasts and SDR | no | B4 truncation, experimental five-node intervals | memory refusal worked, study learners misidentified and default runtime unpriced | 50k × 6 visits, LTMLE 1M × 300 L0 and L1 at two visits | B4, EFA-083, EFA-123 |
| Longitudinal MSM, blip and structural methods | no | unidentified blip and conditional undercoverage | recoding bypasses refusal, sparse risk absent at fit | no | EFA-016, EFA-048, EFA-050, B4 |
| Longitudinal policies, pooled and deep models | no | fixed policy contrasts and scope table | misplaced efficiency warning, learner description and worker formula | 10k IPSI | D, EFA-060, EFA-061, EFA-112 |
| Discrete survival and competing risks | no | horizon and weighted target checks | selection advice fails, evidence overextended | 1M × 300 numeric L0 and L1 at two times | EFA-009, EFA-037, EFA-038, EFA-093 |
| Continuous survival, competing risks and RMST | no | two supported risks can collapse to the later one | duplicate time keys and unnamed text covariate on direct fit failure, unqualified quadratic cost | 100k × 1, four event times | EFA-014, EFA-073, EFA-120, EFA-124 |
| Auxiliary IPW, adaptive IPTW, g-computation, parametric g-formula | no | fixed comparisons only | incorrect forest labels and one-step explanation | no | A, EFA-062, EFA-063 |
| Ingestion, learners and execution options | with stated caveats | checked changes of representation | label failures, misleading refusals and nested pipeline crashes, separate CatBoost prediction limit | no | EFA-003, EFA-011, EFA-019, EFA-068–071, EFA-125 |
| Registered evidence, eight studies | no | 92 primary values agree within numerical precision, 61 of 62 controls distinguish the matched positive | survival table omissions and stale threshold notes | outside this check | EFA-025, EFA-026, EFA-027 |
| Support and interval status | no | misses outcome tails, correction setting, bootstrap count and target or level restrictions | [misassigned survival limits](external-follow-up-audit/reviews/D2.md) and rounded missingness floor | no | EFA-122, EFA-001, EFA-002, EFA-024, EFA-028, EFA-029, EFA-033–040, EFA-044, EFA-103–105, EFA-107 |
| Diagnostics, validation and assessment | no | no overall clearance from model inventory | first call can dominate, learner checks repeat extrapolation warnings | exceeded fit | EFA-008, EFA-006, EFA-108 |
| Balance, positivity and influence | with stated caveats | descriptive in pilots | check effective sizes | no | B1 |
| E-value | with stated caveats | worked examples agree | equal-strength claim misleading | fresh L0 through 100k × 300, plus cached reads | EFA-004, EFA-009 |
| Omitted-variable benchmarking | with stated caveats | exact center, grid and 401(k) point bounds agree within fit | wrong denominator in guide | no | EFA-005 |
| Marginal sensitivity | with stated caveats | exact examples and catheterization crossings | neutral settings agree, printed gamma can hide the boundary, consult the frame and warning | no | G, EFA-121 |
| Missingness tilts | no | validation extends beyond measured signed shifts and levels | descriptive warning lost in export and docstring misstates interval spread | no | EFA-098, EFA-099, EFA-103 |
| Simulated confounding, tipping and other sensitivity | no | incomplete coverage | impossible tie sets | exponential table before refits | EFA-020 |
| Refutation and negative controls | no | [12 screens and controls](external-follow-up-audit/G-results.md), only 10 untied null reassignments. [Band placebos](external-follow-up-audit/G-band-main-results.md) .0528 and .0552 clean rejection rates | density route gets a calibrated pass, conflicting null explanations | hospital default draws completed | EFA-012, EFA-079–082 |
| Plots and annotations | no | checked arm direction and selected status notes | reference method and custom quotient labels | six fresh L0 plot series and additional pilots | EFA-004, EFA-021, EFA-062, EFA-084, B1, B5 |
| Summaries, tables and persistence | with stated caveats | selected numeric round trips | control wording, E-value, adaptive form and cross-fitting advice | no | EFA-012, EFA-004, EFA-063, EFA-064 |
| Contrasts, covariance and bands | no | fixed band and covariance comparisons | joint bounds or status lost in tables, transformed label and null problems | no | EFA-021–023, EFA-045, EFA-046, EFA-084–089 |
| Documentation and installed package | no | consequential interpretation errors | partial runtime parity | no | EFA-007, EFA-013, EFA-004, EFA-005, EFA-015, EFA-065–067, EFA-074 |

## Findings

Run commands from the plans root unless stated otherwise. Short paths starting with `probes/`, `briefs/`, `runs/` or `reviews/` are relative to [the audit directory](external-follow-up-audit/). Use the checkout interpreter for source probes and the clean interpreter for wheel checks. The local equivalents of the setup paths are sibling directories `efa-src`, `efa-env` and `efa-wheel`.

### EFA-001: Supported point ATE intervals can reverse the sign of a rare-cost effect

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** POINT
- **Component:** Ordinary point TMLE with an unbounded continuous outcome, in-sample linear outcome and logistic treatment fits, skew-widened 95% interval.
- **Location:** `src/cleverly/_support_rows.py:72,342-345` defines `CONTINUOUS` as `("gaussian", "unbounded")` and maps it to `point_row("T01", ["canonical-tmle"], ...)`. `src/cleverly/_support.py:1992` assigns `"unbounded"` when no bounds are provided. `src/cleverly/inference/influence.py:2085-2096` invokes `skew_widened_ci` using the sample curve's df and acceleration.

**What is wrong.** The lognormal-shock cell covered in 370/500 draws (.740, MCSE .0196, one-sided exact p=5.50×10⁻⁵⁵). The rare-cost mixture covered in 320/500 (.640, MCSE .0215, p=1.54×10⁻¹⁰¹). All 1,000 intervals read supported. No population subgroup, rare treatment, sparse arm weights or model misspecification are needed. The support reason says “Row T01.continuous covers this configuration” and mentions nuisance convergence. The returned limits tuple is empty. All 310 misses occurred without an inference warning.

**Why it is wrong.** [Read the support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#read-the-support-label) says a supported setup has passed a similar simulation. The [licensing study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/canonical-point-treatment-tmle.md#accuracy-against-known-truth) measured a **bounded** continuous law. The [quickstart](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/getting-started/quickstart.md#what-the-result-means) acknowledges the gap. [Asymmetric intervals, Limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/asymmetric-wald-intervals.md#limitations) reports 0.922 coverage for lognormal skewness 11.2 in a subgroup of about 200. The added evidence is much greater loss for the whole population at n=2,000, without the caveat reaching the result.

**Reproduction.**

```python
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE

def draw(cell, r):
    s = np.random.SeedSequence([20261219, cell, r])
    g = np.random.default_rng(s)
    w = g.normal(size=2000)
    a = g.binomial(1, .5, 2000)
    y = w + .25*a + .1*g.normal(size=2000)
    if cell == 1:
        y += a*(np.exp(3*g.normal(size=2000)-4.5)-1)
    if cell == 10:
        y += 1000*a*g.binomial(1, .001, 2000)-a
    d = PointTreatment(outcome="Y", treatment="A", adjustment=("W1",))
    f = pd.DataFrame(dict(W1=w, A=a, Y=y))
    e = CausalStudy(f, design=d).identify(ATE(reference=0)).estimate(
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(C=np.inf, max_iter=1000),
        cross_fit=False, random_state=int(s.generate_state(1)[0]))["ate"]
    return e.support.label, e.psi, *e.ci

for i in (0, 1, 10):
    draws = [draw(i, r) for r in range(500)]
    print(i, sum(label == "supported" for label, *_ in draws),
          sum(lo <= .25 <= hi for _, _, lo, hi in draws))
```

Run `../efa-env/Scripts/python.exe -B external-review/external-follow-up-audit/probes/E/stress.py main 0 1 10` from the plans root with the thread settings in the header. Expected coverage is about 475/500. Cell 1, r=4 gives −.325 with interval [−.489, −.121] against truth +.25. Cell 10, r=0 gives −.748 [−.757, −.740]. The Gaussian comparator covered in 478/500. In cell 10, no treated shock appeared in 180/500 draws and none of these 180 intervals covered (descriptive subgroup).

The truth is .25 in all three cells. The shock has conditional mean zero. Completing the square gives exp(3z−4.5)φ(z)=φ(z−3), integrating to 1, with half the mass above z=3. The binary shock has expectation 1000 × .001 − 1 = 0. The probability of observing no treated binary shock is (1−.5 × .001)^2000 ≈ .368. In those draws the observed treatment contrast is centered near −.75. No estimator can infer the size of this unobserved component just from those samples. This finding concerns the confidence communicated by the interval label.

**Impact.** A cost analysis can report a statistically significant saving even though the intervention increases expected cost. The example uses randomized treatment and correctly specified low-dimensional models.

**Suggested fix.** Limit the support claim to measured outcome regimes and explain rare-cost risk where the estimate is displayed. An empirical skewness check alone cannot detect a component that was never sampled.

**Related.** X151-F5 and X151-F18 concern arm-weight concentration. Here each row has propensity .5 and the rare component is in the outcome.

---

### EFA-002: The logistic correction can use a much tighter probability bound than the cited study

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Point TMLE, binary ATE, Targeting.submodel_alpha
- **Location:** `src/cleverly/_support.py:2209-2221,3496-3511` (point options, then `"Row {row.id} covers this configuration."`), `src/cleverly/_support_rows.py:337-355` (`point_row("T01", ["canonical-tmle"], families=_ALL_ARM`), `src/cleverly/methods.py:1918-1923` (`"alpha": targeting.submodel_alpha`), `src/cleverly/estimators/tmle.py:1452-1455,1806`.

**What is wrong.** Changing the correction's starting probability limits from [0.0005, 0.9995] to [0.35, 0.65] changes the interval. The estimate still says that T01.binary covers the configuration and lists no limits. This is a setting of the estimator itself, distinct from a user-supplied learner, the treatment propensity bound or the significance level.

**Why it is wrong.** [Read the support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#read-the-support-label) asks whether a simulation checked coverage for this kind of interval and fit. The [settings table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/settings.md#L104) describes the logistic correction bound. The binary primary uses the engine default (`tests/studies/canonical_tmle.py:239-260`), as does the property estimator (`tests/studies/canonical_properties.py:453-467`). The committed binary ATE at n=1,000 has coverage 0.950625 in 1,600 draws (reported SE 0.00542, `tests/canonical/tmle3/summary.csv:3`). No bound sweep appears in that declaration or `tests/canonical/tmle3/properties.csv:1-13`. The other T01.binary references address a bootstrap and a simultaneous band. Neither was requested. The code keys the fluctuation family but omits this numerical bound. The estimator options table at `docs/technical-reference/point-treatment-tmle.md:843-852` treats this as the same estimator. That distinction is reasonable at the method level. It does not establish that the study ran the changed finite-sample procedure, and the result gives no indication that it did not.

**Reproduction.** Run `python -B external-review/external-follow-up-audit/probes/D/grid_fit.py` with the pinned checkout installed. The short form uses the same seeded data.

```python
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
rng = np.random.default_rng(712)
x = rng.normal(size=(1000, 2))
a = rng.binomial(1, 1 / (1 + np.exp(-.3*x[:,0])))
y = rng.binomial(1, 1 / (1 + np.exp(-.4*x[:,1]-.3*a)))
d = pd.DataFrame(x, columns=["x0","x1"]).assign(A=a,Y=y)
q = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A",
    adjustment=("x0","x1"))).identify(ATE(reference=0))
for b in (.9995, .65):
    e = q.estimate(outcome_learner=LogisticRegression(C=np.inf),
        treatment_learner=LogisticRegression(C=np.inf), random_state=712,
        cross_fit=False, g_bounds=(.01,.99), submodel_alpha=b)["ate"]
    print(b, e.support, e.ci)
```

Expected a scope warning or experimental label for .65. Observed supported with empty limits twice. The intervals are [0.043786, 0.164989] and [0.043567, 0.165179]. As a control, changing only `g_bounds` to (.35, .65) from the baseline gave experimental and named that bound. See `runs/D/grid_fit.txt`. These are individual fits. S1 follows the audit's unmeasured-configuration rule, with no assertion of a coverage failure.

**Impact.** A user limiting extreme predictions can quote the primary study as validation for a correction whose strength the study never tested.

**Suggested fix.** Carry the actual logistic correction bound into the support decision and label departures beyond measured values experimental until validated.

**Related.** X147-F7 distinguishes parameter names. X150-F1 concerns malformed settings. The setting here is valid. X151-F5/F18 concern arm leverage and do not explain this difference.

---

### EFA-014: Two distinct event times can return the same supported risk and interval

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SURV
- **Component:** Continuous-time survival, competing risks, horizon keys and curve selection
- **Location:** `src/cleverly/survival/result.py:856-857,877-879` (`return f"{time:g}"`), `:1091-1104` (`out[name] = build(name, psi[p], ...)`), `:1358,1392-1396` (`estimate = self.estimates[name]`), `:1704-1733` (curve contract). [Exact event times](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/survival-exact-times.md#L165-L173).

**What is wrong.** The printed time becomes the dictionary key. Both 1,209,600 and 1,209,601 format as `1.2096e+06`. The later risk overwrites the earlier one. The curve still displays two distinct time values, but both rows read the later estimate and interval. Filtering for the earlier time alone gives the same wrong answer.

**Why it is wrong.** The method promises “one row per arm, cause and time”. At the first time the treated arm has four relapses per 50 observations, followed by another two at the second time. No censoring occurs before either time. The correct cumulative incidences are therefore 0.08 and 0.12. Changing only the spacing between ordered times preserves the risk sets. It should not change the first estimate.

**Reproduction.** Run `python -B external-review/external-follow-up-audit/probes/B5/adjacent_status.py`. The following short form uses the finite population defined in the companion `journey.py`. Run it from `probes/B5/`.

```python
from journey import patients, study, target, DAYS
f = patients(2000)  # shuffle seed 51219
for gap in (10, 1):
    ts = (604800, 1209600, 1209600 + gap, 2419200)
    g = f.assign(time=f.time.replace(dict(zip((*DAYS,35), (*ts,3024000)))))
    r = study(g).estimate(target(ts[1:3]), cross_fit=False, random_state=51219)
    c = r.curve()
    print(c.parameter.nunique(), c.loc[(c.arm=="treated") & (c.cause=="relapse"),
          ["time","psi","ci_lower","ci_upper","support"]])
```

| spacing in seconds | distinct keys for 12 curve rows | earlier treated risk and 95% interval | later treated risk and 95% interval |
| --- | --- | --- | --- |
| 10 | 12 | 0.080032 [0.064758, 0.098529] | 0.119964 [0.101248, 0.141595] |
| 1 | 6 | 0.119964 [0.101248, 0.141595] | 0.119964 [0.101248, 0.141595] |

All rows read supported. There were no warnings. The first risk difference also moved from −0.079953 to −0.120045. The [default variance output](external-follow-up-audit/runs/B5/adjacent-status.txt) includes the single-time filter. [An additional run](external-follow-up-audit/runs/B5/lead-adjacent.txt) used `python -B external-review/external-follow-up-audit/probes/B5/journey.py 1000` with influence-curve variance and reproduced the collision. This is a deterministic reporting error. A single interval excluding the earlier risk is not a coverage study.

A fresh reviewer [captured each estimate as it was built](external-follow-up-audit/reviews/B5-adjacent/observe.py), using `python -B external-review/external-follow-up-audit/reviews/B5-adjacent/observe.py`. Within the **same one-second fit**, the two treated estimates were 0.080032 and 0.119964 before storage. Key lookup returned the second object. This isolates the fault to reporting, independently of any assumptions about time rescaling. Both estimates carried support under the [in-sample rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L1152-L1155).

**Impact.** An analyst measuring elapsed follow-up in seconds can report 12% relapse by day 14 instead of 8%, even with a supported interval and even when explicitly selecting day 14. The second event is after the requested cutoff.

**Suggested fix.** Use an exact time or a unique horizon index internally, check keys for uniqueness and round only for display.

**Related.** CDR-004 was a similar identity problem in dose lookup. X157-F5 involved rounded incremental factors. X159-F4 concerned duplicate modifier names. This defect originates in survival key construction.

---

### EFA-016: Adding one to a binary blip feature bypasses the SNMM identification refusal

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** LONG
- **Component:** StructuralNestedMean, discrete treatment, numeric blip modifier
- **Location:** `src/cleverly/longitudinal/structural.py:2844-2864,2868-2873,2902-2911,3076-3107,3444-3485`, `src/cleverly/_support_rows.py:6907-6914`. [Structural dynamic effects, Status and Refusals](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#refusals), lines 221–226 and 497–500.

**What is wrong.** The same data and linear blip model trigger an identification error for a 0/1 modifier and give a `supported` coefficient and SE with only a generic nuisance-rate caveat for a 1/2 modifier. The latter sends no warning. The `G42.two_nodes` reason says “Row G42.two_nodes covers this configuration.” The historical A1 indicator is now refused correctly.

**Why it is wrong.** The docs do specify 0/1 cells, but say “the identification ratio's warning covers what the cells cannot see.” This is a two-valued feature. The per-feature check uses `_product(data, feature.factors) != 0.0`. With codes 1 and 2 both levels contribute, so the pooled rows show both treatments. The separate cell check drops the feature because `_is_discrete_factor` requires `(values == 0.0) | (values == 1.0)`. Finally, the warning checks the ratios for the individual columns, missing the unidentified direction Z − 1.

Here is an exact counterexample. Let B indicate W > 0 and Z = 1 + B. A2 is always 1 when B = 1. The fitted blip has an intercept and slope on Z. Replacing the slope by slope + h, the intercept by intercept − h and the untreated outcome regression by itself − h B changes observed Y by h B (A2 − 1), exactly zero on every possible observed row. It changes the blip for B = 1 by h. Thus the slope is arbitrary, irrespective of the example's chosen value 0.7. This conclusion needs no simulation or assumption about coverage.

**Reproduction.**

```python
import warnings, numpy as np, pandas as pd
from cleverly.longitudinal import StructuralNestedMean
from sklearn.ensemble import HistGradientBoostingClassifier as C, HistGradientBoostingRegressor as R
rng = np.random.default_rng(0)
n = 4000
w = rng.normal(size=n)
a = rng.binomial(1, 1/(1+np.exp(-w)))
l = w+a+rng.normal(size=n)
b = (w>0).astype(int)
t = rng.binomial(1, 1/(1+np.exp(-.5*l)))
t[b==1] = 1
y = w+l+a+(.5+.7*b)*t+rng.normal(size=n)
for offset in [0,1]:
    df = pd.DataFrame(dict(W=w,A1=a,L2=l,A2=t,Y=y,Z=b+offset))
    sn = StructuralNestedMean({"a":1,"n":0}, reference="n", blip_features={1:[],2:["Z"]},
        outcome_learner=R(max_iter=100,random_state=0), treatment_learner=C(max_iter=100,random_state=0),
        n_folds=5, random_state=0)
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            fit = sn.fit(df,outcome="Y",treatment=["A1","A2"],baseline=["W","Z"],
                         time_varying=[[],["L2"]],family="gaussian")
            p = fit.estimates["blip[A2:1:Z]"]
            print(offset,p.psi,p.std_error,p.support.label,len(seen))
        except Exception as err:
            print(offset,type(err).__name__,str(err)[:100])
```

Run `../efa-env/Scripts/python.exe -B external-review/external-follow-up-audit/probes/R/continuation_blip.py ../efa-src` from plans. [Full probe](external-follow-up-audit/probes/R/continuation_blip.py) and [output](external-follow-up-audit/runs/R/continuation_blip.txt). The controls set the first k observations in B = 1 to untreated before constructing Y. Each comparison changes only the offset.

| untreated in B = 1 | expected both codings | Z = B | Z = 1 + B |
| --- | --- | --- | --- |
| 0 | refuse missing level | DataError | 53.17060, SE 89.42930, supported, no warning |
| 3 | refuse below floor 5 | DataError, about 3.0 effective | 0.57002, SE 0.58434, supported, no warning |
| 200 | fit and agree | 0.57293917, SE 0.08380508 | same within 2e-14 |

**Impact.** An analyst using ordinary survey codes 1 and 2 can report an effect modification coefficient that the data cannot determine, even with the library's strongest support label. The issue is identification, independent of the visibly large SE in this example. The three-row case also bypasses the protection added for X165-F10. No coverage claim is made about that variant.

**Suggested fix.** Include all two-valued factors in the cell rank and information checks, preserving the declared design span and coefficient meanings, and exercise shifted indicators in the full sample and training folds.

**Related.** X165-F1 and X165-F10, incomplete fixes. Prior X165-F1 used major severity. This variant receives S1 under section 9 of the follow-up because an unidentified coefficient reads supported without warning.

**Independent review.** On Linux run `python -B reviews/R/recoding.py` in the audit directory. The [reviewer’s six cases](external-follow-up-audit/reviews/R/recoding.txt) found 1,947 rows in the affected group. With no untreated rows, adding h B (A2 − 1) changes zero observed outcomes for any h. The two node-2 ratios were 0.6350 and 0.2581, both above the 0.01 warning threshold. With three untreated rows the cell information is 3 × 1,944 / 1,947, below five. With 200, the slopes and SEs agree to 1e−14. The [earlier Linux replay](external-follow-up-audit/runs/R-cloud/results.txt) includes the historical modifier. The Windows results stand separately.

---

### EFA-048: Two supported SNMM intervals undercover when a rare cell just clears the information floor

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** LONG
- **Component:** StructuralNestedMean, single five-fold split, G42.two_nodes
- **Location:** `src/cleverly/longitudinal/structural.py:517–610,3075–3110,3363–3392,3444–3486`, `src/cleverly/_support.py:1552–1555`, `src/cleverly/_support_rows.py:6795–6816,6906–6914`. [Conditions on inference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L221-L226).

**What is wrong.** When very few people decline the second treatment after taking the first, the model can give overly precise intervals for both the first treatment's effect and its interaction with the second. The shortfall persists in a separate experiment in which all nuisance means have the specified form. Every issued interval read `supported` with a learner-rate caveat. No fit warned about the weak cell. Only about 7 in 10,000 ordinary samples under either extreme law would issue an interval.

**Why it is wrong.** The fit checks a residual identification ratio for its warning. Line 3461 computes `ratio = np.where(denominator > 0.0, numerator / denominator, np.nan)`. A rare cell can pass that check and barely clear the information minimum. The published [five-fold results](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L302-L325) already include coverage as low as .934. Their decision rule allowed a 99% interval inside [.92,.98]. The closest cases tested one second-node coefficient with the opposite rare level or a different stratum. This residual risk extends to the first blip and is missing beside the issued intervals.

**Reproduction.** With correctly specified nuisance means, the [prospective design](external-follow-up-audit/R-sn-correct.md) uses binary W, treatment probabilities .25 or .75 by W at the first decision and .5 or .998971699 at the second by first treatment. For n=2,000 the sampler draws from the original law conditional on at least six people taking the first treatment and declining the second. Issuance requires this event, so conditional coverage among issued intervals needs no reweighting. [Derivation, truth and seeds](external-follow-up-audit/R-sn-main-results.md) and [worker commands](external-follow-up-audit/briefs/R-sn-main.md) specify separate checkouts.

The first tail draw illustrates the call in [the worker](external-follow-up-audit/probes/R/sn_main.py#L37-L86). The remaining draws increment both seeds by the trial index. Only the full experiment estimates coverage.

```python
# From probes/R in the worker environment
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean
from sn_correct import frame

f = frame("tail", 73165000, 74165000)
model = StructuralNestedMean(
    {"a": 1, "n": 0}, reference="n", blip_features={1: [], 2: ["A1"]},
    outcome_learner=GLM(family="gaussian"),
    treatment_learner=GLM(family="binomial"),
    n_folds=5, random_state=74165000,
)
result = model.fit(f, outcome="Y", treatment=["A1", "A2"],
                   baseline=["W"], time_varying=[[], ["L2"]], family="gaussian")
print(result.to_frame())
```

The [first draw](external-follow-up-audit/runs/R-sn-main/main/tail/00000.json.gz) had six people in the rare group. Both intervals covered, [1.0894, 2.5787] for 2 and [0.1159, 1.5694] for 0.7. Both read `supported`. The full runs used the following commands.

```bash
bash briefs/short.sh rmain-x165-glm-a "$REV" 6600 80 dense tail
bash briefs/short.sh long-sn-read "$DEPOSIT" "$REV"
```

**Observed and expected.** Among 15,995 supported intervals per target, the nominal 95% interval covered the first blip of 2 on 14,922 draws (.93292, MCSE .00198) and the effect modifier of .7 on 14,908 (.93204, MCSE .00199). Both counts fell below the prespecified direct-alarm boundary of 15,068. Neither triggered a repeat. Five training complements lacked a treatment level. The dense comparison gave .947 and .951 on 2,000 draws. The points showed little signed bias. Mean reported SE was about 87% of empirical SD for both sparse targets.

**Historical workflow.** All 200 original samples now refuse. See the [law, seed ranges, derivation and exact commands](external-follow-up-audit/R-long-X165-results.md), [main brief](external-follow-up-audit/briefs/R-long-sampling-x165.md) and [confirmation brief](external-follow-up-audit/briefs/R-long-confirm165.md). From the audit directory at each brief's frozen worker revision the calls were `bash briefs/short.sh rmain-x165-a "$REV" 6600 80 weak tail milder dense` and `bash briefs/short.sh rmain-x165-confirm-a "$REV" 6600 80 tail`. For a read-only recount of those draws on the audit worker use `bash briefs/short.sh long-recount165 4cba4dfbb686f4c9b00c61e55fb493faa19764ed` at that plans revision. The n=2,000 law uses c=+6.4. The sampler conditions on at least six people with A1=1 and A2=0, necessary for issuance with this coding. Conditioning on issuance then gives the same coverage as among issued intervals in ordinary sampling.

**Separate historical-law results.** The first counts were 3,748 and 3,743 of 3,998 against the exact lower cutoff 3,747. Both required a fresh fourfold confirmation. Among 15,997 supported intervals per target, nominal 95% coverage for truth 2 was 14,970/15,997 (.93580, MCSE .00194) and for truth .7 it was 14,997/15,997 (.93749, MCSE .00191). Both crossed the prespecified lower binomial cutoff of 15,097 at .0002. The other three fresh attempts lacked a treatment level in a training fold. All refusals remain in the inventory. Milder overlap produced no primary alarm.

**Impact.** The first effect can look well informed on its own while depending on a sparse later decision. Section 6 makes supported undercoverage critical. The severity applies to the observed workflow and the absence of a specific warning. The historical Gaussian learner misses nonlinear outcome means. That limitation cannot explain away the separate correct-mean result. Correct model classes do not guarantee accurate nuisance estimates in a sparse sample. This finite-sample evidence leaves the mechanism and asymptotic performance open. The prior study used a different acceptance rule.

**Suggested fix.** Make the limiting cell and the scope of calibration visible for both effects. Test support near the boundary in both directions with correctly specified nuisance models before selecting a new rule.

**Independent review.** The [refutation](external-follow-up-audit/reviews/X165-refute.md) checked targets, conditioning, refusals and the prior evidence. Its [independent recount](external-follow-up-audit/runs/R-long-confirm165/recount.jsonl) reproduced all four counts and both cutoffs from the saved attempts. The [first review](external-follow-up-audit/reviews/X165-first.md) explains the nuisance objection. For the second law, a [fresh reviewer](external-follow-up-audit/reviews/SN-glm-refute.md) verified the mean specifications and selection argument. The [independent GCP recount](external-follow-up-audit/runs/R-sn-main/recount.jsonl) matched both decisions on the saved sample. The two laws have separate declarations. No estimates or draws were pooled.

**Related.** [X165-F10](library-audit-2026-12-06/findings/X165-F10.md), residual risk after the floor. EFA-016 covers a different coding that bypasses identification checks.

The [fixed public replay](external-follow-up-audit/reviews/R-serious-result.md) returned seven rows, including the four archived estimates. All four estimates, SEs and intervals agree at six printed decimals. The comparator incorrectly required exactly four rows and exited 1. Full-precision checks and mutations for this draw did not run.

---

### EFA-024: Three refits suffice for a supported percentile 95% interval

- **Severity:** S1
- **Confidence:** confirmed
- **Scope:** label only.
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Point TMLE, binary ATE, full-refit percentile bootstrap
- **Location:** `src/cleverly/estimators/tmle.py:2260–2261` (`n_bootstrap must be 0 or at least 2`), `src/cleverly/inference/bootstrap.py:336–377` (`np.quantile(finite, [alpha / 2.0, 1.0 - alpha / 2.0])`), `src/cleverly/inference/results.py:1992–2037` (`support_for(classification, estimate.inference, estimate.reference_df, kind=kind)`), `src/cleverly/_support_rows.py:339–354` (`kind_families=(("bootstrap", frozenset({"P1"})),)`).

**What is wrong.** Three usable refits can yield a percentile 95% CI that reads `supported` with empty limits. The summary prints the number used but gives no indication that the study used 200 or that three draws cannot resolve 2.5% tails. The ATE's own influence-curve interval is a separate result.

**Why it is wrong.** The [technical reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1397-L1405) says that a registered cell measured the percentile interval “for that configuration.” The [study's settings](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/full-refit-bootstrap-and-derived-contrasts.md#what-was-tested) and `tests/studies/canonical_full_refit_bootstrap.py:48–50,91` specify 200 refits per sample. The positive `boot_ate_point_tmle__correctly_specified` row at n=1,000 reports coverage 0.93775 across 4,000 samples using that choice (`tests/canonical/full_refit_bootstrap/properties.csv:6`). The [user guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/inference.md#change-the-level-or-add-a-bootstrap) recommends a few hundred and says 20 keeps its example fast. That guidance does not reach this interval's status, printed notes or warnings. Failed refits do trigger a warning (`bootstrap.py:897–909`). All three succeeded here.

The issue is visible in the arithmetic. For sorted draws a, b, c, the implemented linear quantiles are 0.95a + 0.05b and 0.05b + 0.95c, strictly inside the range when the draws are distinct. As a benchmark, take an ideal symmetric location experiment with independent identically distributed continuous errors E0 through EB. Observe an estimate θ + E0 and ideal refits θ + E0 + Ei for i = 1 through B. Covering θ requires −E0 to lie between the smallest and largest Ei. By symmetry and independence, all B + 1 positions of −E0 in the sorted list have the same probability. Only B − 1 are interior. Thus even using the full range gives at most 2/4 at B=3 and 19/21 at B=20. This is an elementary bound in that specified experiment. The fitted TMLE's finite-sample coverage is unknown from this probe. The label discrepancy alone meets §9.

**Reproduction.** Run `python -B probes/D/scope_variants.py` from the audit directory in the pinned environment. Short form of the observed fit follows.

~~~python
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
rng = np.random.default_rng(712)
x = rng.normal(size=(1000,2))
a = rng.binomial(1,1/(1+np.exp(-.3*x[:,0])))
y = rng.binomial(1,1/(1+np.exp(-.4*x[:,1]-.3*a)))
d = pd.DataFrame(x,columns=["x0","x1"]).assign(A=a,Y=y)
q = CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",
    adjustment=("x0","x1"))).identify(ATE(reference=0))
for b in (3,20):
    r = q.estimate(outcome_learner=LogisticRegression(C=np.inf),
        treatment_learner=LogisticRegression(C=np.inf),n_jobs=1,
        g_bounds=(.01,.99),cross_fit=False,random_state=712,n_bootstrap=b)
    e = r["ate"]
    print(e.ci,e.bootstrap.ci,e.bootstrap.support,r.summary())
~~~

Expected a diagnostic label, warning about insufficient refits or refusal. Observed `T01.binary` supported on the bootstrap itself for both counts, no scope warning. At B=3 it gave [0.108, 0.145] around an ATE estimate of 0.105 and at B=20 [0.065, 0.147]. The separate Wald interval stayed [0.044, 0.165]. See `runs/D/scope_variants.txt`. Exclusion of the point estimate alone is no test of validity.

**Independent check.** [The reviewer’s probe](external-follow-up-audit/reviews/D-bootstrap.py) drew one fresh sample of 1,000 observations with seed 18633 and used the study's cell-mean learners with fit seed 18634. On this sample, three usable refits gave [0.269295, 0.336320] and 200 gave [0.260555, 0.374235]. Both results exported `bootstrap_support='supported'` and had no limits, failures or diagnostic flag. The summary's warning about reusing training rows was identical in both runs. It did not address refit counts. The analytical interval for the three-refit call was [0.251, 0.371]. An independent family control in [the fixed options probe](external-follow-up-audit/runs/evidence/options.jsonl) correctly labelled the three-refit risk ratio experimental. These are single-sample scope checks. The two intervals' different widths are not a coverage test.

**Impact.** A user economizing on refits can cite the registered coverage for a confidence interval whose tails depend on just two extrema.

**Suggested fix.** Check the usable count for each percentile interval against its measured setting and flag or withhold inadequate intervals without changing the Wald label.

See the [independent review](external-follow-up-audit/reviews/D-bootstrap.md) and [fixed reference comparison](external-follow-up-audit/runs/evidence/bootstrap-review.jsonl).

**Related.** X164-F1 and X164-F3 concern longitudinal bootstrap shortcuts that ignored `ratio_trim` and `step_bound`, respectively. X181-F3 concerns a different level argument. Here three successful ordinary refits use the default 95% level.

---

### EFA-033: T21 presents a larger capped dose shift as checked by the smaller-shift study

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Point TMLE with an additive shift under known or learned treatment density
- **Location:** `src/cleverly/_support_rows.py:695–705,3270–3288,3318–3323` (`cells=["continuous_modified_policy"]`), `src/cleverly/_support.py:4319–4320` (`if isinstance(policy, Shift) or is_identity_policy(policy): return "shift"`).

**What is wrong.** On the study's own dose scale, doubling the positive shift from 0.5 to 1 at the same upper cap of 3 leaves both the shifted mean and its contrast with the natural course supported. The limit discusses the type of map and says any cap keeps the label. It omits the tested shift sizes.

**Why it is wrong.** [Read the support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#read-the-support-label) describes simulation checks for the analyst's question. The [shift study's primary table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/continuous-modified-treatment-policies.md#L15-L26) measures natural course, +0.25 uncapped and +0.5 capped at 3. The committed contrast at +0.5 has coverage 0.96625 across 800 draws at n=2,000 (reported Monte Carlo SE 0.00638, `tests/canonical/lmtp_shift/summary.csv:3`). The property adapter targets +0.5 and its cap-removal control, with the same list of shifts (`tests/studies/canonical_shift_policies.py:32–51,133–137,221–235` and `tests/studies/shift_policy_properties.py:60,86–115`). Changing the shift changes which doses cross the cap and which outcome predictions enter the contrast. The +1 study for a learned density used cross-fitting, bounded outcomes and 40 bins on another row (`_support_rows.py:719–742`). The [map rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L3062-L3070) explains which transformations are admitted. It gives no calibration range for T21.

**Reproduction.** `python -B reviews/D2.py "$LIB"`, first two settings of `shifts()`. The model uses the study's own bin probabilities and quadratic outcome regression.

~~~python
from tests.studies import canonical_shift_policies as s
f, _ = s.draw_from_seed(s.SCENARIO, 2000, 191221)
law = s.shift_dgp(curvature=s.PRIMARY_CURVATURE)
edges = tuple(s.bin_edges(f.A.to_numpy(), 320))
for d in (0.5, 1.0):
    r = s.TMLE(policies=(*s.shifts()[:2], s.Shift(d, cap=3., name="capped")),
        density_bins=320, ratio="density", cross_fit=False, simultaneous=False,
        treatment_learner=s.OracleShiftDensity(law, edges),
        outcome_learner=s.QuadraticShiftOutcome(), max_iter=100, tol=1e-10,
        random_state=0).fit(f, outcome="Y", treatment="A",
                            covariates=list(law.covariate_names)).single()
    for k in ("ey_policy[capped]", "ate_policy[capped vs natural course]"):
        print(k, r[k].ci, r[k].support)
~~~

Expected a qualification or experimental label at +1. Observed T21 supported with influence-curve inference throughout. At +0.5 the contrast was 0.303217 [0.279587, 0.326608]. At +1 it was 0.454578 [0.417234, 0.491658] and the mean was 3.261205 [3.160422, 3.362351]. The warning concerned the separate uncapped +0.25 policy (`runs/evidence/independent.jsonl`). In `python -B probes/D/resolve_options.py "$LIB"`, removing that additional policy and drawing seed 712 left +1 and +2 supported without warnings. A scale map correctly read experimental (`runs/evidence/options.jsonl`).

**Learned-density application.** The same map check governs
`T-point-shift-learned-density` (`_support_rows.py:719–747,3281–3288`,
`_support.py:4449–4466`). Its limits give the positive shifts, three
folds and 40 bins. They omit the numeric cap while explicitly retaining
“a Shift with any cap”. The [study law](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/_point_shift_learned_density_law.py#L68-L125)
used cap 5. The [primary means](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_shift_learned_density/summary.csv#L5-L8)
include +0.5 capped there (coverage 0.95417 over 1,200, reported
Monte Carlo SE 0.00604). The 19,600-draw checks concern contrasts.

Use the [historical A command](external-follow-up-audit/R-historical-a-results.md)
at plans `67c7414a7e3162917920186228e28b691654cf0f`, part `shift`.
With the [driver's](external-follow-up-audit/probes/R/primary_policy.py#L75-L107)
seed-8 frame of 3,000 rows, quadratic outcome model, regularized
density classifier and padded bounds, the essential comparison is

~~~python
for d, cap, folds in [(.5, 1.5, 10), (.5, None, 3), (-.5, None, 3), (3., None, 3)]:
    r = study.estimate(ModifiedTreatmentPolicy([Shift(d, cap=cap)]), **learn,
                       q_bounds=bounds, random_state=4, ratio="density",
                       density_bins=40, n_folds=folds)
    print(next(iter(r.estimates.values())).support)
~~~

The [recorded reasons](external-follow-up-audit/runs/R-fixed/shift.jsonl)
say the row covers the configuration, subject to learner convergence.
At cap 1.5 the policy mean was 0.220874 (SE 0.032442) without a warning.
That case used ten folds and a different law. It demonstrates reachability.
At three folds, changing only the uncapped shift from +0.5 to −0.5
or +3 preserved support. The +3 extrapolation warning flagged 13.5%
of rows. No warning addressed study scope. Expect an explicit
qualification or demotion outside the measured interventions.
The [independent challenge](external-follow-up-audit/reviews/R-learned-density-scope.md)
and [adjudication](external-follow-up-audit/reviews/R-learned-shift-adjudication.md)
supersede the initial narrower reading. No matched cap-5 estimate on
this frame or conclusion about actual coverage follows.

**Impact.** An analyst deciding how far to increase a dose can mistake validation for the smaller intervention for validation of a larger one.

**Suggested fix.** State the tested policy grid at use and qualify departures unless a validated range accounts for treatment scale and support.

See the [independent review](external-follow-up-audit/reviews/D2.md) and [fit log](external-follow-up-audit/runs/evidence/independent.jsonl).

**Related.** X156-F8 closed a gap for non-shift maps and mentioned a negative learned-density shift. That map restriction works. The first witness changes positive magnitude at fixed cap on T21. The second extends the same finding to learned density. EFA-035 holds the shift fixed.

---

### EFA-034: Per-arm outcome fits label unmeasured risk and odds ratio intervals supported

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Point TMLE with `outcome_by_arm=True`, T53.in_sample.binary and T53.stacked.binary
- **Location:** `src/cleverly/_support_rows.py:4479–4525` (`families = ("P1", "P2")`), `src/cleverly/_support.py:1903–1915` (`"rr": "P2"` and `"or": "P2"`).

**What is wrong.** Direct risk-ratio and odds-ratio requests both receive supported intervals with the sole evidence `option-outcome-by-arm`. That study never evaluated either ratio interval.

**Why it is wrong.** [Per-arm outcome regression, Evidence](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L1258-L1268) explicitly includes “the risk ratio and the odds ratio.” The [study's limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/option-outcome-by-arm.md#limitations) also include ratios. The declaration is `ESTIMANDS = ("ey1", "ey0", "ate")` (`tests/studies/_option_by_arm_law.py:75,342–363`). The three primary rows are those means and their difference (`tests/canonical/option_outcome_by_arm/summary.csv:2–4`). The calibration target is the ATE (`tests/studies/option_outcome_by_arm_properties.py:76,229`). The binary in-sample and stacked positives used 6,400 draws each at n=2,000 (`properties.csv:4,10` in that same folder). The exact-law witness that per-arm fitting actually occurs and the caveat about the pooled fit address model fitting. Neither would detect an error confined to a ratio interval.

**Reproduction.** `python -B probes/D/point_scope.py "$LIB"`, with each target requested separately.

~~~python
from tests.studies import _option_by_arm_law as law
for setting in ("binary_in_sample", "binary_stacked"):
    for target in ("ate", "rr", "or", "att"):
        model = law.estimator(law.SETTINGS[setting], estimands=(target,),
                              random_state=712, n_jobs=1)
        e = model.fit(law.draw("LB", 2000, 712), outcome="Y", treatment="A",
                      covariates=list(law.COVARIATES)).single()[target]
        print(setting, target, e.ci, e.support)
~~~

Expected supported ATE, experimental RR, OR and ATT unless the study measured them. ATE and ATT behaved as expected. Both ratios were supported without warnings. In sample RR was 1.182598 [1.065208, 1.312925] and OR was 1.331633 [1.114930, 1.590455]. Stacked RR was 1.179776 [1.062159, 1.310416] and OR was 1.326210 [1.109479, 1.585280] (`runs/evidence/point-scope.jsonl`). An independent joint request at seed 191253 confirmed the same labels and available intervals for both splits (`python -B reviews/D2.py "$LIB"`, `runs/evidence/independent.jsonl`).

**Impact.** A user fitting separate response models can cite a per-arm simulation as evidence for relative-effect coverage. The label does not disclose that extrapolation.

**Suggested fix.** Remove P2 from these per-arm rows pending direct ratio calibration and update the evidence statement.

See the [independent review](external-follow-up-audit/reviews/D2.md) and [fit log](external-follow-up-audit/runs/evidence/independent.jsonl).

**Related.** EFA-036 concerns a separate option and study. X149-F3 involved replicate weights. This check uses independent unweighted rows and requests ratios at fit time.

---

### EFA-035: A three-bin density approximation keeps T21's calibration label

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** In-sample density-ratio point TMLE, `density_bins` with known bin probabilities
- **Location:** `src/cleverly/_support.py:2254–2275` (`options["density_bins"] = density_bins_reading(estimator)` appears only in the out-of-fold branch), `src/cleverly/_support_rows.py:697–704` (`"density_learner_family": "known"`).

**What is wrong.** At fixed policy, sample, learner and law, reducing the density resolution to three core bins changes the reported interval. T21 still reports supported with a limit concerned only with policy maps.

**Why it is wrong.** The [study limits](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/continuous-modified-treatment-policies.md#limits) specify 320 bins in the primary comparison and 20 or 320 in property fits. See `tests/studies/canonical_shift_policies.py:49–84,221–235` and `tests/studies/shift_policy_properties.py:92–110`. The oracle gives exact conditional probabilities for the specified bins. The estimator still reconstructs a density within them. The [density-route description](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L3144-L3159) warns how coarse bins affect the ratio. That general caution and the separate study page leave the user with an unqualified statement that the reported configuration is covered. Both resolutions use the same oracle class and probability law. Each fit rebuilds the bin edges for its grid.

**Reproduction.** `python -B reviews/D2.py "$LIB"`, first and third settings of `shifts()`.

~~~python
from tests.studies import canonical_shift_policies as s
f, _ = s.draw_from_seed(s.SCENARIO, 2000, 191221)
law = s.shift_dgp(curvature=s.PRIMARY_CURVATURE)
policies = (*s.shifts()[:2], s.Shift(.5, cap=3., name="capped"))
for bins in (320, 3):
    edges = tuple(s.bin_edges(f.A.to_numpy(), bins))
    r = s.TMLE(policies=policies, density_bins=bins, ratio="density",
        treatment_learner=s.OracleShiftDensity(law, edges),
        outcome_learner=s.QuadraticShiftOutcome(), cross_fit=False,
        simultaneous=False, max_iter=100, tol=1e-10, random_state=0).fit(
            f, outcome="Y", treatment="A", covariates=list(law.covariate_names)).single()
    e = r["ate_policy[capped vs natural course]"]
    print(bins, e.psi, e.ci, e.support)
~~~

Expected an explicit scope limit or experimental label at three bins. Both read supported, with contrast 0.303217 [0.279587, 0.326608] at 320 bins and 0.300653 [0.276739, 0.324307] at three. The capped mean also read supported. The only warning concerned the uncapped +0.25 policy. See `runs/evidence/independent.jsonl`. Seed 712 with just the natural course and capped policy at four bins gave 0.334402 [0.311261, 0.357336], supported without warnings (`probes/D/resolve_options.py`, `runs/evidence/options.jsonl`).

**Impact.** An analyst coarsening the density grid to fit a memory budget sees no indication on the result that the cited study used substantially finer approximations.

**Suggested fix.** Include core bin resolution in the in-sample decision and disclose which resolutions the relevant interval study evaluated.

See the [independent review](external-follow-up-audit/reviews/D2.md) and [fit log](external-follow-up-audit/runs/evidence/independent.jsonl).

**Related.** EFA-033 concerns shift magnitude. X156-F8 addressed the map type on shift-only rows. The learned-density row already keys bin count, and this example does not rely on that route.


---

### EFA-036: Restricting treatment covariates leaves unmeasured ratio intervals labelled supported

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Point TMLE with `treatment_adjustment`, T54.in_sample and T54.stacked
- **Location:** `src/cleverly/_support_rows.py:4558–4599` (`declared = {"treatment_adjustment": True}` and `families = ("P1", "P2")`), `src/cleverly/_support.py:1903–1915` (`"rr": "P2"` and `"or": "P2"`).

**What is wrong.** When the treatment model uses fewer covariates than the outcome model, both directly requested risk and odds ratios receive supported intervals. The sole cited study tested the arm means and ATE, including on the law where the covariate restriction is correct.

**Why it is wrong.** [Treatment-mechanism covariates, Evidence](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L1427-L1433) names “the risk ratio and the odds ratio.” The [study's limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/option-treatment-adjustment.md#limitations) likewise include ratios. Yet `tests/studies/_option_adjustment_laws.py:69,323–355` declares `ESTIMANDS = ("ey1", "ey0", "ate")`, and `tests/canonical/option_treatment_adjustment/summary.csv:2–4` records only those three. `tests/studies/option_treatment_adjustment_properties.py:87,255` gives `TARGET = "ate"`. The two positive calibration cells at n=2,000 used 6,800 draws each (`tests/canonical/option_treatment_adjustment/properties.csv:12,15`). Computing a ratio from the same means does not check coverage of its interval. These cells would miss a change confined to ratio limits.

**Reproduction.** `python -B probes/D/point_scope.py "$LIB"`. On the study's LDA law the treatment mechanism uses W1 and W2 only. The outcome regression also reads Z. The following uses the low-level equivalent of the study's `treatment_adjustment`.

~~~python
from tests.studies import _option_adjustment_laws as law
for setting in ("lda_in_sample", "lda_stacked"):
    for target in ("ate", "rr", "or", "att"):
        model = law.estimator(law.SETTINGS[setting], 2000, estimands=(target,),
                              random_state=712, n_jobs=1)
        e = model.fit(law.draw("LDA", 2000, 712), outcome="Y", treatment="A",
            covariates=list(law.COVARIATES),
            treatment_covariates=list(law.SUBSET)).single()[target]
        print(setting, target, e.ci, e.support)
~~~

Expected an experimental label or scope qualification for the ratios. Observed supported in-sample RR 1.217985 [1.117927, 1.326998] and OR 1.473671 [1.245757, 1.743283]. Stacked RR was 1.216546 [1.115807, 1.326380] and OR was 1.469555 [1.240749, 1.740556], again supported. Both ATE controls read supported and both ATT controls experimental. No warnings. The limits explain the risks when the restriction is false. They do not address the absence of ratio calibration (`runs/evidence/point-scope.jsonl`). Joint requests at seed 191254 confirmed the labels and available influence-curve intervals (`python -B reviews/D2.py "$LIB"`, `runs/evidence/independent.jsonl`).

**Impact.** An analyst who correctly restricts the treatment model can treat the resulting relative risks or odds ratios as having passed an interval study on that restricted model.

**Suggested fix.** Limit these two rows to P1 until the study measures ratio intervals directly, and narrow the evidence pages accordingly.

See the [independent review](external-follow-up-audit/reviews/D2.md) and [fit log](external-follow-up-audit/runs/evidence/independent.jsonl).

**Related.** EFA-034 concerns a different option. X147-F1 concerned a duplicate treatment covariate. Neither a duplicate nor a false restriction is used here.

---

### EFA-037: A visit-5 RMST check also licenses the visit-4 difference

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Held baseline treatment, in-sample iterated-mean LTMLE, `result.rmst(..., versus=...)`, G14.survival
- **Location:** `src/cleverly/_support_rows.py:5545–5553` (`cells=["survival_t5", "rmst_5"]`), `src/cleverly/longitudinal/estimator.py:3195–3225` (`support_kind="restricted_mean" if key[1] is None else "restricted_mean_difference"`), `src/cleverly/_support.py:291–310` (`if kind not in row.kinds`).

**What is wrong.** On a fixed five-visit analysis, asking for the difference in restricted mean survival time through visit 4 keeps the support of the difference through visit 5. The calculation uses the requested horizon. The support decision only distinguishes a single arm's restricted mean from a difference.

**Why it is wrong.** The [point-treatment survival study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival.md#L203-L208) says `rmst_5` is the only licensing cell. It explicitly calls `result.rmst("arm1", 5, versus="arm0")` (`tests/studies/point_survival_properties.py:125–134,301–305,519–529`). The committed positive at n=2,000 covers 0.94896 across 9,600 draws (`tests/canonical/point_survival/properties.csv:17`). The primary outcomes are risks and risk differences, and the simultaneous-band check uses the risks and contrasts in the fit. Neither evaluates the visit-4 restricted mean difference.

The [restricted-mean table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L2331-L2357) explains the linear combination and lists support by design. On the unit grid the visit-5 difference sums the signed risk differences from visits 1–4. The visit-4 difference sums visits 1–3 (`longitudinal/estimator.py:3125–3136,3227–3241`). Equal and opposite errors at visits 3 and 4 cancel in the former sum and survive in the latter. The linear identity explains the calculation. It does not measure finite-sample coverage at the shorter horizon.

**Reproduction.** `python -B reviews/D2.py "$LIB"`, unweighted branch of `held()`.

~~~python
from tests.studies import point_survival_properties as s
f = s.draw("survival_t5", 2000, 191214)
r = s.fit_label("survival_t5", f)
for e in (r.rmst("arm1", 5, versus="arm0"),
          r.rmst("arm1", 4, versus="arm0"), r.rmst("arm1", 5)):
    print(e.name, e.psi, e.ci, e.inference, e.supplies_inference, e.support)
~~~

Expected supported for the visit-5 difference and experimental for the unmeasured visit-4 difference and visit-5 level. The measured difference was 0.261188 [0.127541, 0.394835], supported. The visit-4 difference was 0.151706 [0.055151, 0.248261], also supported by G14.survival. The level was 4.037767 [3.943129, 4.132404], experimental as expected. The probe recorded usable influence-curve intervals and no warnings (`runs/evidence/independent.jsonl`). The row's numerical caveat concerns another weighting configuration and gives no restriction-horizon qualification.

**Impact.** A clinician selecting a shorter follow-up window after fitting the full survival curve can report the shorter RMST contrast as validated at that time.

**Suggested fix.** Include the restriction horizon when resolving support for a restricted-mean difference and qualify horizons beyond those measured, for both stored and post-fit estimates.

See the [independent review](external-follow-up-audit/reviews/D2.md) and [fit log](external-follow-up-audit/runs/evidence/independent.jsonl).

**Related.** EFA-028 concerns the wrong numerical caveat on this row. X182-F15 concerned decision count and known mechanisms. The analysis here always has the same five visits and treatment assignment.

---

### EFA-038: Survival contrasts license unmeasured arm risks and earlier visits

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Held baseline treatment, fixed weights, five-visit iterated-mean LTMLE G15 and hazard fits G31.weighted and G31.weighted_per_horizon
- **Location:** `src/cleverly/_support_rows.py:5033,5134,5590–5599` (`weighting="fixed"` and `cells=["weighted_t5"]`), `src/cleverly/longitudinal/estimator.py:5927–5941` (`support_for(classification, status, reference_df, policy=policy)`).
- **Frozen check for the weighted hazards:** From the audit directory in the [GCP environment](external-follow-up-audit/runs/wave-support-new-targets.txt), set LIB to the pinned checkout with its src directory on PYTHONPATH and run `python -u -B probes/D/new_targets.py "$LIB"` at [plans 555cbe5](external-follow-up-audit/D-new-targets-results.md#deposit-and-decision-rule).

**What is wrong.** The arm-0 risk at visit 5 is labelled supported by G15. Its one cited weighted cell evaluates only the difference between arm risks at that visit. G15 does state a finite-sample shortfall, but never says the arm-level interval was unmeasured.

**Why it is wrong.** The [calibration table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival.md#L176-L201) specifies a single estimand per label. `tests/studies/point_survival_properties.py:164–177,276–286,301–305,519–529` uses `common.contrast_name("arm1", "arm0", 5)` for `weighted_t5`. It weights by 1 + W1 / 2 and records just the selected estimate. Its joint calibration branch operates only for unweighted `survival_t5`. The primary arm risks are unweighted, and `clustered_t5` measures a different design. Even though both arms are fitted, an equal error in the two weighted risks cancels in their difference. Coverage of that difference cannot check either absolute-risk interval on its own.

The positive weighted contrast recorded coverage 0.956875 over 1,600 draws at n=2,000, with the upper SE-ratio confidence limit 1.07625 exceeding the 1.07 band (`tests/canonical/point_survival/properties.csv:26`). The study reports that outcome and a follow-up diagnostic. This finding makes no claim of undercoverage or a missing warning about that failed test. It concerns the different question answered by the reported arm risk.

**Reproduction.** `python -B reviews/D2.py "$LIB"`, weighted branch of `held()`. The study helper assigns its fixed weights internally.

~~~python
from tests.studies import point_survival_properties as s
f = s.draw("survival_t5", 2000, 191214)
r = s.fit_label("weighted_t5", f)
for e in (s.estimate_of(r, "weighted_t5"), r["risk_regimen[arm0 @ t=5]"]):
    print(e.name, e.psi, e.ci, e.inference, e.supplies_inference, e.support)
~~~

Expected the stated-limit disposition for the measured contrast and experimental or an explicit lack-of-evidence qualification for the arm risk. Observed the weighted difference −0.125839 [−0.174370, −0.076437] and arm-0 risk 0.571438 [0.536480, 0.605698] both supported, both with influence-curve inference and no warning (`runs/evidence/independent.jsonl`). G15's recorded limit reads “The fixed-weight cell reads a finite-sample shortfall.” See `runs/D/grid_rows.jsonl` and `runs/evidence/aliases.jsonl`.

**Extension to unweighted cross-fitted hazard estimates.** The same target check also misses G32.survival_per_horizon. The [arm-specific review](external-follow-up-audit/D-arm-results.md#d-031-cross-fitted-per-horizon-hazard-ltmle-gives-absolute-risks-the-differences-support) distinguishes the one-step study from the iterative method. Only the iterative visit-5 risk difference has a matching calibration cell. Both absolute risks carry support under native hazard LTMLE at [n=4,000](external-follow-up-audit/runs/evidence/guard-scope.jsonl#L3) and [n=1,000](external-follow-up-audit/runs/evidence/guard-review.jsonl#L1-L4). Keep the native issue separate from EFA-093, which changes the support engine through the guard argument.

**Four additional rows.** [Seven fixed calls](external-follow-up-audit/D-survival-results.md) yielded 16 more supported Wald intervals outside the scored targets. Run `python -u -B -I probes/D/survival_scope.py "$root"` from the audit directory. At seed 78024 both four-node routes, G11 and G12, labelled the two risks and their difference supported at visit 4. G11 gave 0.468293 [0.432783, 0.504128] for never treating. The four matching restricted-mean controls had their own evidence. The additional percentile checks do not license a Wald interval. At seed 78026 G31.competing and G32.competing did the same for four incidences and the relapse difference per fit. Both scored death differences were supported. Cause order affects the sequential risk sets, so exchanging the names cannot establish the other contrast. Sparse warnings concerned earlier visits. The [independent check](external-follow-up-audit/reviews/D-survival-challenge.md) reproduced all seven records exactly, including the 45 clustered experimental intervals at seed 78025. EFA-101 addresses the reason for that status. These checks establish scope only.

**Impact.** An analyst using population weights to quote absolute event risk can cite the validation of a between-arm difference as assurance for that population's baseline risk.

**Suggested fix.** Check weighted support at the individual estimand and visit before applying the contrast's label to other estimates, or validate the weighted arm risks separately.

See the [independent review](external-follow-up-audit/reviews/D2.md) and [fit log](external-follow-up-audit/runs/evidence/independent.jsonl).

**Weighted hazard fits.** Both G31 rows have their own passing calibration cells. Their common defect with G15 is the assignment of support to every reported target. `src/cleverly/longitudinal/estimator.py:5614–5621,5686–5693,5927–5941` calls `_support_of(classification, status, reference_df)` for both levels and differences without passing the arm or horizon. `src/cleverly/_support_rows.py:5713–5736` separates the algorithms and names `weighted_t5` and `weighted_t5_per_horizon`.

**Measurement.** The [two registered weighted cells](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-survival-curve.md#L153-L154) each evaluate the arm-1 minus arm-0 risk at visit 5 with weight 1 + W1 / 2. `tests/studies/point_survival_curve_properties.py:223–230,304–326,662–676,696–718` looks up this one name from `point_survival_properties.py:164–170`. Only the unweighted survival cell runs the joint checks. The primary study really does test all 15 names, but its fit uses `LAW.container(frame)` without weights (`canonical_point_survival_curve.py:99–115,233–246`, `tests/canonical/point_survival_curve/performance-tests.csv:2–16`). The [weighted calibration rows](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_survival_curve/properties.csv#L17-L18) passed with coverage 0.95229 and 0.94625 over 4,800 draws each at n = 2,000. G15's separate shortfall does not apply here.

**Reproduction.** See [records 20–21](external-follow-up-audit/runs/evidence/new-targets.jsonl#L20-L21).

~~~python
from tests.studies import point_survival_curve_properties as c
f = c.draw("weighted_t5", 2000, 712)
for label in ("weighted_t5", "weighted_t5_per_horizon"):
    r = c.fit_label(label, f.copy())
    for name, e in r.estimates.items():
        print(name, name == c.ESTIMAND[label], e.psi, e.ci, e.inference, e.support)
~~~

| Weighted hazard fit | Measured visit-5 difference | Visit-5 arm 0 | Visit-4 difference |
| --- | --- | --- | --- |
| One step | −0.155617 [−0.203831, −0.106323] | 0.570267 [0.535364, 0.604486] | −0.113444 [−0.160047, −0.066142] |
| Iterative per horizon | −0.155617 [−0.203832, −0.106323] | 0.570267 [0.535363, 0.604487] | −0.113444 [−0.160047, −0.066142] |

All 15 outputs of each fit read supported with empty limits, `point-survival-curve` evidence and no warning. Each registered difference is a positive control. The other 14 outputs per method comprise ten levels and the four earlier differences. Even close numerical agreement between targeting methods on one dataset gives no separate interval check. A common error in the two risks can cancel in their difference, and an error at visit 4 can leave visit 5 untouched.

**Impact and disposition.** An analyst can cite validation for the weighted target population's baseline risk or an earlier treatment benefit even though the weighted study scored only the final difference. Preserve support for the measured target. Require evidence for the reported functional and visit before extending it to another output. EFA-037 concerns the restriction time of an unweighted RMST, EFA-040 concerns a different targeting algorithm's citation, and X182-F15 concerns the treatment design. None adjudicates these weighted hazard outputs.

**Independent check.** The [fresh GCP replay](external-follow-up-audit/runs/review-D-new-targets/targets.jsonl) reproduced all 33 original records byte for byte. The [independent review](external-follow-up-audit/reviews/D-new-targets-challenge.md) reconciles the measured outputs and negative controls. These are fixed-sample label checks with seed 712, without a new coverage estimate.

**Related.** EFA-028 concerns placement of the contrast's numerical shortfall. Moving it will leave the arm-level evidence gap. EFA-037 concerns a different functional of an unweighted curve.

---

### EFA-041: Interventional risk ratios without an intermediate confounder inherit calibration from a different design

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** MED
- **Component:** `InterventionalMediation(scale="ratio")` and `MediationResult.ratio()`
- **Location:** `src/cleverly/estimators/mediation.py:127–134,584–596,1411–1424`. The scale table includes `"interventional": frozenset({"difference", "ratio"})`. Neither lookup conditions on `data.has_confounder`.

**What is wrong.** On a design with no intermediate confounder Z, a request for
interventional risk ratios returns three `supported` intervals. Their
reason says “The registered mediation-static study measures this configuration”.
The corresponding natural ratios on the same data read `experimental` because the
study has no ratio calibration for the branch without Z.

**Why it is wrong.** [Estimate the interventional effects](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/mediation.md#L36-L86)
makes Z optional and offers risk ratios. [How much to trust the interval](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/mediation.md#L166-L181)
reserves support for calibrated block ratios. The [study declaration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/mediation_static.py#L517-L525)
adds ratio cells only for law S, which has binary Z. Its [calibration table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/mediation_static/properties.csv#L11-L64)
shows the three S ratio rows at lines 50, 56 and 62. S0, the branch without Z,
has blocks and differences only at lines 11–28. The [study report](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/mediation-effects.md#L450-L454)
confirms the same scope.

The two estimands have [different causal assumptions](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/mediation.md#L67-L73).
That distinction leaves the statistical calculation identical here. The [study engine](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/_mediation_static_law.py#L945-L975)
selects the natural route without Z. The library records the requested class and Z
separately at `src/cleverly/study.py:6676–6689`, and both classes call the same
static estimator at `src/cleverly/estimators/mediation.py:1135–1154`. Removing Z
changes the calculation itself. The [pseudo-outcome](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_mediation_targeting.py#L368-L375)
loses its mixture over Z and the [influence curve](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_mediation_targeting.py#L603-L615)
loses a term. Calibration with Z therefore does not measure the implementation without Z.

**Reproduction.** Run `python -I reviews/R-mediation.py` from the audit directory
in the pinned editable environment. The [independent witness](external-follow-up-audit/reviews/R-mediation.py)
reduces to the following comparison.

~~~python
import numpy as np
import pandas as pd
import cleverly as c
from sklearn.linear_model import LinearRegression, LogisticRegression

rng = np.random.default_rng(819)
w = rng.binomial(1, .5, 2000)
a = rng.binomial(1, .45 + .1*w)
m = rng.binomial(1, .25 + .35*a + .1*w)
y = rng.binomial(1, .15 + .1*a + .35*m + .1*w)
study = c.CausalStudy(pd.DataFrame(dict(W=w, A=a, M=m, Y=y)),
    design=c.MediatedTreatment(outcome="Y", treatment="A",
                               mediators=("M",), adjustment=("W",)))
def fit(target):
    return study.estimate(target(scale="ratio"), random_state=819,
        outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
        pseudo_learner=LinearRegression())

natural, inter = fit(c.NaturalMediation), fit(c.InterventionalMediation)
for x, z in [("nde_rr", "ide_rr"), ("nie_rr", "iie_rr"), ("nte_rr", "ite_rr")]:
    u, v = natural[x], inter[z]
    print(x, u.support.label, z, v.support.label, v.psi, v.ci,
          np.max(np.abs(u.influence_curve - v.influence_curve)))
print(inter.ratio("ey_med[a=1,m=1]", "ey_med[a=1,m=0]").support.label)
~~~

Expected `experimental` for all ratios without Z. [Observed](external-follow-up-audit/runs/R-policy/medreview.jsonl)
identical point estimates, standard errors, endpoints and influence curves for each
pair, with different labels.

| effect | natural | interventional | estimate | 95% interval |
| --- | --- | --- | ---: | --- |
| direct | experimental | supported | 1.391422 | 1.232204–1.571214 |
| indirect | experimental | supported | 1.297155 | 1.224379–1.374256 |
| total | experimental | supported | 1.804890 | 1.611090–2.022002 |

The interventional result method also labelled the indirect ratio supported.
A [second witness](external-follow-up-audit/runs/R-policy/medscope.jsonl) used the registered S0 sampler
and truth learners once at n = 2,000, seed 440062. Run
`python -I probes/R/mediation_scope.py /path/to/efa-src/tests/studies` with the pinned
library checkout. The total ratio was 1.679727 (1.523033–1.852541) and had the
same label discrepancy. Maximum numerical difference across the matched sets was zero.
Reversing effect order produced a gap above 0.00001. The S control retained support
for the three calibrated ratios and marked the odds ratio experimental.

**Impact.** An analyst can cite a study-backed interval for a direct, indirect or
total risk ratio on a design the study omitted. The tests establish false assurance.
Actual coverage on this branch remains unknown.

**Suggested fix.** Require Z for the interventional ratio license at fit time and
in `result.ratio()` until a registered calibration covers the branch without Z.
Preserve the measured block labels.

**Related.** X162-F1. Its original result-method reproductions now behave correctly.
This variant affects even the fit’s own reported ratios.

---

### EFA-054: A supported in-sample ridge ATE interval covers 74.38% at 250 covariates and 500 rows

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** POINT
- **Component:** T01.continuous, unbounded continuous outcome, estimated propensity, in-sample ATE
- **Location:** `src/cleverly/_support.py:1317–1363,1396–1415,1696–1711` checks `all(donsker(learner) for learner in gated)`. `src/cleverly/_support_rows.py:342–345` supplies the evidence row.

**What is wrong.** The same support decision covers a narrow adjustment set and one with as many predictors as half the sample size. In the latter case 1,281 of 5,000 supported nominal 95% intervals missed. A user relying on the exported table gets a supported interval without the printed warning.

**Why it is wrong.** The [quickstart](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/getting-started/quickstart.md#L297-L305) directs users with no known outcome range to in-sample fitting. The learner classification invokes fixed dimension. It does not assess the uncertainty of using many regressors relative to the number of rows. The [cited experiment](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/canonical-point-treatment-tmle.md#what-was-compared) uses a bounded continuous outcome. Here every individual effect equals .25, assignment is independent with probability .5, and outcomes have Gaussian errors. Ridge fits the correct linear form. This isolates a different risk from the rare tails in EFA-001.

**Reproduction.** The [frozen law and sampling rule](external-follow-up-audit/E-stress-plus.md) and [runner](external-follow-up-audit/briefs/E-stress-plus-main.md) specify 5,000 attempts per cell with paired random streams, stage 1, block 0 for w250. One public call from the audit directory under the pinned environment is

```python
from probes.E.plus_pilot import generate, solve
fit = solve(generate("w250", 1, 0))
print(fit["ate"].support, fit["ate"].ci)
print(fit.summary(), fit.to_frame())
```

**Observed and expected.** At n=500 and p=250, 3,719/5,000 covered (.7438, MCSE .00617, exact 99% interval .72757–.75956). The root mean square reported SE was .5752 times the empirical SD. Reducing p to 125 gave .8714 (.00473). Doubling n at p=250 gave .8682 (.00478). The stronger penalty gave .9208 (.00382) and bias −.01220 (.00124). All four crossed the declared coverage threshold. All 5,000 intervals in each width cell were issued and supported with no Python fit warning. These checks establish finite-sample behavior on these laws. They do not determine a safe dimension cutoff.

**What a user sees.** On [separate fixed examples](external-follow-up-audit/runs/E-plus-display/display.jsonl#L2-L6), both printed summaries warn of overly narrow intervals and suggest cross-fitting. Without known outcome bounds this alternative is unavailable. The exported estimates retain support without the caution. The estimate's rate condition does not describe this width effect. The S1 assessment concerns the supported interval and its unqualified export. The summary does warn.

**Impact.** A user can exclude scientifically important values too often.

**Suggested fix.** Qualify support by the evidence for high-dimensional in-sample inference and carry the caution through exported results. Recommend only alternatives available for the outcome scale.

**Review.** [Complete measurements](external-follow-up-audit/E-stress-plus-main-results.md), [independent challenge](external-follow-up-audit/reviews/E-plus-challenge.md) and [no-fit recount](external-follow-up-audit/runs/E-plus-main/recount.jsonl). The recount agreed on all 251 records, including all controls. Only the 25-covariate comparison triggered a fresh sample.

**Separate confirmation at 25 covariates.** At the first stage, 4,704/5,000 covered (.9408, MCSE .00334). Its lower-tail probability .001970 met the [confirmation rule](external-follow-up-audit/briefs/E-plus-confirm.md). On the [independent sample](external-follow-up-audit/runs/E-plus-confirm/read.jsonl) 18,798/20,000 covered (.9399, MCSE .00168, exact 99% interval .93544–.94415). All 20,000 were supported and issued. No Python warning was recorded. The exact lower-tail probability under .95 was 1.0753 × 10⁻¹⁰, below .001. The RMS reported SE was .9593 times the empirical SD. The [review](external-follow-up-audit/reviews/E-plus-confirm-challenge.md) keeps this smaller shortfall separate from the four direct alarms. An [independent GCP recount](external-follow-up-audit/runs/E-plus-confirm/recount.jsonl) matched all 16 reader records and checked both sides of the 18,902-hit decision cutoff. The stages were kept separate and the bias decision was confined to stage one.

The [fixed replay](external-follow-up-audit/reviews/R-serious-result.md) matched the archived first draw and confirmed the distinction between the printed warning and the export.

**Related.** None in the earlier audits for this width comparison. EFA-001 concerns rare outcomes. EFA-064 covers the printed advice.

---

### EFA-055: Supported intervals cover 90.04% when treatment benefits are concentrated in a few sites

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** POINT
- **Component:** T11.in_sample, binary ATE with clustered inference and independent patient randomization
- **Location:** `src/cleverly/_support_rows.py:483–503,3344–3346,3388–3390` assigns `dependence="t"`. The cluster and arm checks in `_inference_status.py:289–297,707–749` admit the 26-site example.

**What is wrong.** All 5,000 intervals received support. Only 4,502 contained the population effect .06. The current count and imbalance checks allow a sample with relatively few independent opportunities to observe a treatment response.

**Why it is wrong.** A site independently has a 10% chance of responding. A patient's risk under control is .10 and under treatment is .70 at responsive sites and .10 elsewhere. Site type is independent of the fixed site sizes, so the patient-average population effect is .10 × .60 = .06. Conditioning on sampled site types changes the estimand. In 350 of the 5,000 samples, no responsive site appeared. Only 61 of those 350 intervals covered. With at least one responsive site, 4,441/4,650 covered. These are descriptive subgroups. The overall root mean square SE exceeded the empirical SD, so uniform SE underestimation cannot explain the result.

**Reproduction.** Use the [predeclared site law](external-follow-up-audit/E-stress-plus.md) and [stage-one command](external-follow-up-audit/briefs/E-stress-plus-main.md). Stage 1 block 3 uses 26 sites with 1,092 patients, fixed sizes 30–140, independently randomized treatment and logistic nuisance models.

```python
from probes.E.plus_pilot import generate, solve
fit = solve(generate("sites26", 1, 0))
print(fit["ate"].support, fit["ate"].ci, fit.summary())
```

**Observed and expected.** At nominal .95, coverage was .9004 (MCSE .00424, exact 99% interval .88901–.91102). No fit warning, refusal, convergence hold or experimental label explains the deficit. The 13-site cell gave 4,602/4,998 (.92077, .00382). Its one convergence warning on a covered interval remains in the denominator and blocks a favorable bias conclusion. The constant-effect comparison also has a convergence hold. Neither cell supplies clearance.

**What a user sees.** The [fixed site rendering](external-follow-up-audit/runs/E-plus-display/display.jsonl#L9) explains t widening. The limits disclose that the [licensing study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/clustered-few-cluster-tmle.md) used 2–18 rows per site and a rerun is pending. The [technical reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L793-L820) emphasizes imbalance. Those limits do not warn that rare response patterns may be entirely absent even with over 1,000 patients.

**Impact.** Analysts may overstate precision for the effect across a population of sites.

**Suggested fix.** Qualify the support claim and validate the interval across distributions of site-level effect heterogeneity. Preserve the existing size caveats. These experiments identify no replacement numerical floor.

**Review.** The [study report](external-follow-up-audit/E-stress-plus-main-results.md), [independent challenge](external-follow-up-audit/reviews/E-plus-challenge.md) and [recount](external-follow-up-audit/runs/E-plus-main/recount.jsonl) distinguish this failure from cluster-level treatment assignment and dominant-cluster defects. No additional site sample was triggered.

The [fixed replay](external-follow-up-audit/reviews/R-serious-result.md) matched the first draw, including the few-cluster explanation. Its interval covers .06. The coverage decision uses the registered study.

**Related.** X182-F13 and X182-F14 concern cluster size and count. X150-F5 concerns a dominant cluster and X151-F6 concerns cluster-level assignment. Here treatment was randomized by patient.

---

### EFA-056: Composite TMLE inherits support for arm means and ratios measured under DR-TMLE

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Ordinary in-sample TMLE with missing outcome and treatment, D10.tmle_outcome_treatment and D10.tmle_three_arm
- **Location:** `src/cleverly/_support_rows.py:2248–2262` gives each row `families=("P1", "P2")`. `src/cleverly/_support.py:1902–1909` groups levels with ATE and puts both ratios in P2.
- **Frozen check:** From the audit directory in the [GCP environment](external-follow-up-audit/runs/wave-support-new-targets.txt), set LIB to the pinned checkout with its src directory on PYTHONPATH and run `python -u -B probes/D/new_targets.py "$LIB"` at [plans 555cbe5](external-follow-up-audit/D-new-targets-results.md#deposit-and-decision-rule).

**What is wrong.** The two ordinary TMLE rows support every returned level, risk ratio and odds ratio, plus the low versus high difference. Both cite only `composite-missing-drtmle` and give empty limits. The study evaluated two ordinary arm contrasts across these laws. A user reading the remaining results can easily attribute the guarded estimator's evidence to the ordinary fit.

**Why it is wrong.** The [point-treatment reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L271-L289) admits the composite arm means and contrasts. The [study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/observational-missing-data-dr-tmle.md#L25-L35) distinguishes the two estimators. In `tests/studies/canonical_composite_drtmle.py:93–103,227–275,301–332`, the default guard fits DR-TMLE and scores the full set. The separate `guard=(), request=("ate",)` fit constructs TMLE and submits only `estimands=(source,)`. Its two reported names are `tmle_ate` and `tmle_ate_mid`. Getting both contrasts back from a three-arm ATE request does not put both in the study.

The [primary tests](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/drtmle_composite/performance-tests.csv#L2-L22) at n = 2,000 pass those two rows at lines 7 and 22. Recorded coverage over 800 draws was 0.93875 and 0.95000. The unprefixed names belong to the guarded fit. `tests/studies/composite_drtmle_properties.py:108–109,369–425` confirms that the low contrast's corrected-inference check uses the guard. The four ordinary targeting rows in `tests/canonical/drtmle_composite/properties.csv:23–26` score the same two contrasts, a rule and an MSM. The latter two have different requests. The high-arm interval audit is attached to the guarded primary. Neither the separate adaptive IPTW nor per-arm C-TMLE study uses this ordinary estimator.

**Reproduction.** See [records 1–18](external-follow-up-audit/runs/evidence/new-targets.jsonl#L1-L18). Guarded and ordinary fits use the same frame, law-table learners and individual requests, with simultaneous inference off.

~~~python
from tests.studies import canonical_composite_drtmle as c
for key in (c.BINARY, c.THREE_ARM):
    frame, _ = c.draw_from_seed(key, 2000, 712)
    for target in c.laws.REQUESTS[c.LAW_KEYS[key]]:
        for guard in ((), ("Q", "g")):
            r = c.fit_cleverly(frame.copy(), c.LAWS[key], guard=guard,
                               request=(target,), simultaneous=False)
            for e in r.estimates.values():
                print(guard, e.name, e.psi, e.ci, e.inference, e.support)
~~~

| Ordinary TMLE target | Estimate and 95% interval | Corresponding guarded estimate and interval | Ordinary primary |
| --- | --- | --- | --- |
| Binary ATE | 0.16844 [0.09319, 0.24094] | 0.15827 [0.07299, 0.24017] | Scored |
| Binary arm 0 | 0.40151 [0.34870, 0.45672] | 0.41231 [0.34909, 0.47855] | Absent |
| Binary RR | 1.41950 [1.20801, 1.66802] | 1.38386 [1.15245, 1.66173] | Absent |
| Binary OR | 1.97547 [1.45518, 2.68180] | 1.89388 [1.34118, 2.67435] | Absent |
| Mid versus high ATE | −0.06863 [−0.15479, 0.02161] | −0.05911 [−0.14254, 0.02708] | Scored |
| Low versus high ATE | −0.19761 [−0.28997, −0.09952] | −0.19435 [−0.28822, −0.09527] | Absent |
| High arm | 0.62429 [0.54886, 0.69414] | 0.62456 [0.55634, 0.68817] | Absent |
| Low versus high RR | 0.68347 [0.56737, 0.82334] | 0.68882 [0.56633, 0.83780] | Absent |
| Mid versus high OR | 0.75258 [0.51865, 1.09203] | 0.78221 [0.54736, 1.11783] | Absent |

All five binary and nine indexed ordinary estimates were supported, including binary arm 1, low and mid levels, mid versus high RR and low versus high OR omitted from the table. Expect support for the two measured ordinary contrasts and an experimental label or explicit lack-of-evidence qualification elsewhere. The paired results demonstrate why a transfer requires evidence. Their numerical differences are not an accuracy test.

**Impact.** An analyst can quote a marginal treatment-specific risk or ratio as validated for the composite fluctuation when the cited check used additional drift corrections. In three arms, even the two differences in one result have different validation histories.

**Suggested fix.** Match the estimator and reported target, including the actual arm pair, or score the additional outputs on the ordinary fits. Removing P2 alone would leave the P1 levels and extra contrast.

**Related.** EFA-052 concerns a misplaced numerical limit on guarded DR-TMLE. EFA-034 and EFA-036 concern different option rows. X152-F4 concerns an arm without observed outcomes. The present comparison uses the canonical missing-data laws.

**Independent check.** The [fresh GCP replay](external-follow-up-audit/runs/review-D-new-targets/targets.jsonl) reproduced all 33 original records byte for byte. The [independent review](external-follow-up-audit/reviews/D-new-targets-challenge.md) reconciles the measured outputs and negative controls. These are fixed-sample label checks with seed 712, without a new coverage estimate.

---

### EFA-057: Design I case-control odds ratios receive the risk ratio's validation label

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** TMLE with independent cases and controls and exactly declared prevalence, T-case-control.design-i
- **Location:** `src/cleverly/_support_rows.py:4880–4918` lists `targets = ("ey1", "ey0", "ate", "rr")` but grants `families=("P1", "P2")`. `src/cleverly/_support.py:1908–1909` assigns both RR and OR to P2.
- **Frozen check:** From the audit directory in the [GCP environment](external-follow-up-audit/runs/wave-support-new-targets.txt), set LIB to the pinned checkout with its src directory on PYTHONPATH and run `python -u -B probes/D/new_targets.py "$LIB"` at [plans 555cbe5](external-follow-up-audit/D-new-targets-results.md#deposit-and-decision-rule).

**What is wrong.** A direct odds ratio receives `supported` and the reason “Row T-case-control.design-i covers this configuration.” The attached limit accurately lists the targets measured “for the arm means, the ATE and the risk ratio”. A careful reader can spot the omission. The limit never identifies the requested OR as unmeasured. It explicitly excludes an estimated prevalence, which this fit did not use.

**Why it is wrong.** The [sampling reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L787-L794) says the rows cover arm means and contrasts. The [output guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L253-L279) describes an experimental label for a ratio without interval evidence. It also explains where limits appear. An all-supported summary has no experimental note. The probe read the support object directly. The limitation is visible there and available in the exported table, so a claim that the package hides the measurement list would be wrong. The defect is the affirmative coverage statement for a question outside that list.

`tests/studies/_case_control_known_prevalence_law.py:64–70,155–157,258–287` defines the four targets, truths and fit. `case_control_known_prevalence.py:130–140,265–292` registers four targets per design but copies P2 into the expected support mapping. The [primary tests](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/case_control_known_prevalence/performance-tests.csv#L2-L13) pass all twelve rows at 1,200 replicates each. Design I RR is at lines 5 and 9. Its calibration rows at `properties.csv:23,35` pass at 3,600 draws per design (`case_control_known_prevalence_properties.py:144–151`). Neither set includes OR. The smaller 500-case study licenses no configuration (`_support_rows.py:9111–9115`). The log odds ratio includes the log complements of both risks as well as their log ratio. An interval error confined to those terms would leave the RR check unchanged.

**Reproduction.** See [records 25–29](external-follow-up-audit/runs/evidence/new-targets.jsonl#L25-L29). Each fit requests only one ratio. The study's direct estimator settings preserve the warning stream.

~~~python
from cleverly.estimators import TMLE
from tests.studies import _case_control_known_prevalence_law as c
for design in ("design_i_j1", "design_i_j3"):
    f = c.draw(design, 2000, 712)
    for target in ("rr", "or"):
        b = c.estimator(712)
        m = TMLE(outcome_learner=b.outcome_learner, treatment_learner=b.treatment_learner,
                 cross_fit=False, simultaneous=False, random_state=712, estimands=(target,))
        e = m.fit(f.copy(), **c.arguments("case_control", design)).single()[target]
        print(e.psi, e.ci, e.inference, e.support)
~~~

| Design I at 2,000 cases and prevalence 0.10 | Measured RR | Unmeasured OR |
| --- | --- | --- |
| One control per case | 2.87033 [2.45915, 3.35025] | 3.17936 [2.69001, 3.75773] |
| Three controls per case | 2.69611 [2.38546, 3.04722] | 2.96585 [2.59978, 3.38346] |

Expected the RR alone to read supported. Both ratios cited `case-control-known-prevalence` without a warning. The planted negative changed only prevalence SE to 0.01 on the first RR. It read experimental with no matching row, explicitly naming the estimated prevalence, and issued 2.87033 [2.44771, 3.36591]. This demonstrates sensitivity to the prevalence option but leaves the endpoint mismatch intact.

**Impact.** A case-control analyst reporting a marginal odds ratio can reasonably treat the stated support as validation of its interval on the study's own design, size and population.

**Suggested fix.** Restrict the design I row and its declared counterpart to the measured targets or register OR measurements using the design-specific variance.

**Related.** EFA-034 and EFA-036 involve different assignments of P2. X151-F5 concerns sparse-arm inference. X182-F13 and F14 concern cluster imbalance and count. The demonstrated design I fits are independent and both issued ordinary influence-curve intervals.

**Independent check.** The [fresh GCP replay](external-follow-up-audit/runs/review-D-new-targets/targets.jsonl) reproduced all 33 original records byte for byte. The [independent review](external-follow-up-audit/reviews/D-new-targets-challenge.md) reconciles the measured outputs and negative controls. These are fixed-sample label checks with seed 712, without a new coverage estimate.

---

### EFA-081: Band placebo checks can pass using a density method excluded by their calibration study

- **Severity:** S1
- **Confidence:** confirmed
- **Basis:** independent reproduction.
- **Lens:** seam
- **Area:** REFUTE
- **Component:** Band-rank placebo verdict, point and three-node longitudinal shifts
- **Location:** [Study limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/refuter-calibration-band.md#L149-L152). The density reading “stays descriptive”. See `src/cleverly/validation/_interpretation.py:386–452,539–595,1000–1026,1694–1736,3067–3082` and `src/cleverly/validation/refute.py:4600–4613,5069–5097,6981–7014`.

**What is wrong.** The two 20-refit checks returned `passed=True` with a scope sentence describing classifier calibration. Their parent fits report `actual_route="density"` and experimental effect estimates.

**Why it is wrong.** Neither band study cell measured the density route. The registry sets `replicates=frozenset({20})` and `placebo_draws=frozenset({draw})`, but the configuration used to resolve the verdict leaves out the ratio method. The placebo null target of zero does not on its own assign an error rate to the t decision. The public result warns against interpreting the check as evidence against confounding, but does not identify this exclusion.

**Reproduction.** Use the [fixed probe](external-follow-up-audit/probes/G/band_fixed.py) with the library root and its src on PYTHONPATH, as specified by the [brief](external-follow-up-audit/briefs/G-band-fixed.md). Run `python -B probes/G/band_fixed.py` from the audit directory with that import path, then `python -B probes/G/density_review.py` for the [independent comparison](external-follow-up-audit/briefs/G-density-review.md). The central calls reduce to

~~~python
for name, n, draw in (("PJ1", 2000, fixture.draw_point), ("LJ1", 3000, fixture.draw_panel)):
    data = draw(n, seed=7)
    fit = build(name, data.copy(deep=True), "density")  # fit seed 8
    for count in (20, 4):
        t = refute(fit, estimand=fixture.CELLS[name].estimand, tests=("placebo",),
                   n_replicates=count, random_state=11)["placebo"]
        print(fit.config.ratio_route.route, t.rung, t.verdict, t.passed)
~~~

Expected descriptive output at both counts. Observed L2 passed at 20 and L0 descriptive at four. See [point](external-follow-up-audit/runs/evidence/g-band-fixed.jsonl#L6-L7) and [longitudinal](external-follow-up-audit/runs/evidence/g-band-fixed.jsonl#L12-L13). The point fit warned about extrapolation. The longitudinal fit warned about sparse influence. Similar refit warnings occurred. Neither message addressed the eligibility of the placebo verdict.

**Independent reproduction.** On [new point and longitudinal samples](external-follow-up-audit/runs/evidence/g-density-review.jsonl) with 2,400 and 2,800 rows, the density p-values were .136114 and .400321 at 20 refits. Both short and full summaries said passed. So did the test, table, report and Boolean conversion. At 19 refits the identical prefixes yielded descriptive reports, `passed=None` and a TypeError on Boolean conversion. Both classifier controls on each design received decisions. A [fresh reviewer](external-follow-up-audit/reviews/G-density-refute.md) checked the settings, registry, prior findings and warnings. The [independent probe](external-follow-up-audit/probes/G/density_review.py) matched all 158 refits to their reported estimates and standard errors. All 78 density refits used conditional density and all 80 classifier refits used classification. Neither experimental parent status nor the positivity and sparse-influence warnings on refits explained the missing calibration. The public [reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L5339-L5382) reserves decisions for measured configurations or an exact reference. The [user guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/refutation.md#L364-L376) recommends branching on the report field.

**Impact.** Users can treat a descriptive result as having passed a calibrated test. The point or longitudinal treatment effect, its standard error, the effect of confounding and the operating characteristics of either placebo test are outside this comparison.

**Suggested fix.** Include the actual ratio route in decision matching and restrict these two verdicts to the measured classifier method. Keep descriptive output and a precise explanation on unsupported routes.

**Related.** EFA-080 concerns a change within the classifier method. EFA-012 concerns the meaning of a different negative control.

---

### EFA-003: Clustered point fits can crash or change intervals when arm labels change

- **Severity:** S2
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** POINT
- **Component:** PointTreatment, explicit ATE, ATT or ATC reference, cluster, optional sampling weights
- **Location:** `src/cleverly/estimators/tmle.py:8965,10692-10715` (`code = 0.0 if reference is None else float(reference)`), [arm labels in the estimands guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/estimands.md#L47-L56).

**What is wrong.** The clustered variance calculation tries to turn the original user label into a float. It does so before it checks whether any requested target needs conditional centring. The ATE needs none.

**Why it is wrong.** The guide accepts an explicit reference and preserves original labels. Relabelling the same binary intervention from 0/1 to no/yes leaves the unclustered answer unchanged. A clustered fit reaches the variance calculation before throwing a raw conversion error. This is a routine input, with no unsupported method requested.

**Reproduction.** Run `python -B external-review/external-follow-up-audit/probes/C/labels.py`. The short form shows the failing pair.

```python
import numpy as np, pandas as pd, cleverly as c
from sklearn.linear_model import LogisticRegression
g=np.random.default_rng(669)
x=g.normal(size=2000)
a=g.binomial(1,1/(1+np.exp(-.4*x)))
y=g.binomial(1,1/(1+np.exp(-.9*x-.5*a)))
for labels,ref in [(a,0),(np.where(a,'yes','no'),'no')]:
    f=pd.DataFrame(dict(x=x,A=labels,Y=y,h=np.arange(len(x))%80))
    d=c.PointTreatment(outcome='Y',treatment='A',adjustment=('x',),cluster='h')
    q=c.CausalStudy(f,design=d).identify(c.ATE(reference=ref))
    print(q.estimate(outcome_learner=LogisticRegression(),
          treatment_learner=LogisticRegression(),cross_fit=False,random_state=669)['ate'])
```

The numeric estimate is 0.0811963909, supported. The identical text-coded fit should give that result but raises `ValueError: could not convert string to float: 'no'`. With weights the numeric comparator is 0.0719256528 (experimental) versus the same error. Removing only clustering restores exact equality with and without weights.

An integer reference outside 0/1 does convert to float, but the centring mask compares it to encoded treatment codes. This makes the same defect silent on ATT and ATC. Both read experimental here. See the conditional centring specification in `docs/technical-reference/inference.md:694-721` and the stated invariant “the codes are an encoding detail” in `src/cleverly/estimators/tmle.py:7385-7391`. Compare the treatment code lookup in `src/cleverly/estimators/tmle.py:7379-7419` to the masks at `10708-10714`. Reproduce with `python -B external-review/external-follow-up-audit/probes/C/centring.py` and the same command with `--balanced`.

```python
import numpy as np, pandas as pd, cleverly as c
from sklearn.linear_model import LogisticRegression
g=np.random.default_rng(669)
x=g.normal(size=4000)
h=np.arange(len(x))%80
a=g.binomial(1,np.where(h<10,.93,.2))
y=g.binomial(1,1/(1+np.exp(-.9*x-.5*a)))
for ref,treated in [(0,1),(10,20)]:
    f=pd.DataFrame(dict(x=x,h=h,a=np.where(a,treated,ref),y=y))
    d=c.PointTreatment(outcome='y',treatment='a',adjustment=('x',),cluster='h')
    q=c.CausalStudy(f,design=d).identify(c.ATT(reference=ref))
    e=q.estimate(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
                 cross_fit=False, random_state=669)['att']
    print(e.psi,e.ci,e.support.label)
```

Expected identical intervals. The experimental ATT point estimate remained 0.0994634183883361, but [0.06905464, 0.12987220] became [0.06915697, 0.12976987]. ATC also changed. A second example with 120 equal clusters and independent allocation reproduced smaller changes. These are small interval errors. No frequency of wrong decisions is inferred.

**Impact.** A user may discard the cluster specification to get an answer, changing the uncertainty analysis. Numeric relabelling can silently change reported uncertainty even when the point estimate is identical. The failure occurs after nuisance estimation.

**Suggested fix.** Skip conditional centring for other targets and resolve each needed reference through the fitted treatment encoding.

**Related.** X157-F4 concerned RiskRatioTilt. This is ordinary clustered point TMLE.

---

### EFA-004: The quickstart rules out confounding that its own E-value plot allows

- **Severity:** S2
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Quickstart, sensitivity interpretation and short assessment
- **Location:** [Check the fit and its sensitivity](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/getting-started/quickstart.md#L253-L257), `docs/getting-started/quickstart.md:253-257`, `README.md:128-129` (Quick start), `src/cleverly/_summary/vocabulary.py:4539-4543`

**What is wrong.** The guide says the two associations would need to be about 3.5 each, then concludes “If no plausible unrecorded factor is that strongly tied to both, the conclusion stands.” The short assessment also says a confounder “would need a risk ratio of 3.52 with both”. A user could accept the estimate even when a plausible asymmetric pair lies on the package’s own explain-away curve.

**Why it is wrong.** The E-value is the equal-strength point. [Sensitivity analysis, The E-value](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md#L200-L216) correctly allows a stronger association to compensate for a weaker one. [Ding and VanderWeele, section 2, result 1, equation (1)](https://arxiv.org/pdf/1507.03984#page=7) give the joint factor `xy/(x+y−1)`. At (3, 4.5) this is 2.077, exceeding the example’s converted 2.0515, although 3 is below 3.52. As a control, (3, 3) gives 1.8, too low. The conversion for the continuous score is approximate. This checks the guide’s logic on that scale, without asserting a real confounder exists.

**Reproduction.** Run `python -B probes/A/reading.py`. This uses the quickstart’s seeded data before the cosmetic renaming of its columns.

```python
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate
from sklearn.linear_model import LinearRegression, LogisticRegression
import numpy as np
df, _ = make_linear_ate(n=2000, seed=7)
e = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A",
                adjustment=("W1","W2","W3","W4"))).identify(ATE(reference=0))
r = e.estimate(outcome_learner=LinearRegression(),
               treatment_learner=LogisticRegression(C=np.inf, max_iter=1000),
               cross_fit=False, random_state=7)
v = r.sensitivity.evalue()
line = v.plot(max_strength=8).axes[0].lines[0]
x, y = line.get_data()
i = np.argmin(abs(x-3))
print(v.point, v.risk_ratio, line.get_label(), x[i], y[i])
print(r.assess().summary())
```

Observed `3.520173 2.051475 Could explain the estimate away 3.002088 4.320616`. The estimate curve itself contradicts the guide’s condition. The expected reading is that the equal-strength case requires 3.52 apiece, while plausible unequal strengths require a joint check.

**Impact.** A reader following the instructions for reporting a program effect can mistakenly treat it as robust. The curve and calculation are consistent. The error lies in the decision rule given to the reader.

**Suggested fix.** Replace the reassurance and qualify both short summaries with the equal-strength assumption, directing readers to the trade-off curve for unequal associations.

**Related.** None. X176-F11 concerns the standardizing SD.

---

### EFA-005: The guide credits W1 with explaining 99.5% of residual variation when it explains about 50%

- **Severity:** S2
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** omitted-variable benchmark
- **Location:** [docs/user-guide/sensitivity.md:151-179, Compare with a covariate you recorded](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md#compare-with-a-covariate-you-recorded), `src/cleverly/sensitivity/omitted_variable.py:4050-4062,4112-4121,4635-4640`, `docs/technical-reference/validation-methods.md:2062-2068`

**What is wrong.** The advice on presenting the comparison to a manager says “W1 explains almost all the outcome variation the others leave (0.995)”. That number is the proxy used to model a hypothetical additional confounder. It overstates the observed fraction explained by W1 by about 49.6 percentage points.

**Why it is wrong.** Write S and L for residual variances without and with W1. The actual fraction removed by W1 is (S−L)/S. The code computes `self.sigma2_short / self.sigma2_long - 1.0`, or (S−L)/L. [Chernozhukov et al., Appendix E.5, equation 29 and Remark 8](https://arxiv.org/pdf/2112.13398#page=66) use this latter gain as a proxy for a hypothetical strength under the equal-gain assumption. The technical reference preserves that distinction. For gain G the fraction removed is G/(1+G).

**Reproduction.** Run `python -B probes/G/benchmark.py` from the audit directory. See `runs/G/benchmark.txt`.

```python
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
from cleverly.datasets import make_linear_ate
df, _ = make_linear_ate(1000, seed=1)
design = PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"))
f = CausalStudy(df, design=design).estimate(ATE(), outcome_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=1)
b = f.sensitivity.benchmark(covariates=("W1",), random_state=1)
print(b.cf_y, 1-b.sigma2_long/b.sigma2_short)
```

Observed proxy 0.995486, actual fraction 0.498869. The residual variance falls from 1.969323 to 0.986889. The printed bound at the proxy strengths is [1.205, 1.721], as expected.

**Impact.** The guide encourages users to judge the plausibility of omitted confounders by comparison with observed variables. Calling a variable that halves residual variance an almost perfect predictor can make the benchmark look implausibly demanding. The example’s numerical bounds can stay as computed.

**Suggested fix.** Say that W1 removes about half the remaining variance, then explain how an equal absolute gain from an additional variable would remove nearly all the variance still left.

**Related.** None. X175-F3 concerns a different calibration for simulated confounding.

---

### EFA-006: The first default assessment takes longer than a lightweight point fit

- **Severity:** S2
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** DIAG
- **Component:** Point TMLE, default assessment, inverse-weight calibration
- **Location:** `src/cleverly/estimators/base.py:1361-1419` (`include_refits: bool = False`), `src/cleverly/assessment.py:6535-6544`, `src/cleverly/validation/_weight_calibration.py:1217-1234` (`drawn = rng.random((size, n)) < lay.score`). [Run the slower checks before you report](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/assessment.md#run-the-slower-checks-before-you-report), line 139.

**What is wrong.** At 100,000 rows and 100 features the first no-flag assessment on each new fit took 30.84 seconds versus 13.70 seconds for study creation through estimation, using separate warm medians. A fresh review measured 21.85 versus 8.33 seconds. Assessment was slower on every paired repeat in both processes, including the first run.

**Why it is wrong.** The guide says the call “fits no new model, so it is fast.” The first clause held. The implied cost ordering failed the requested no-refit diagnostic threshold. At n=10,000, profiling recorded zero additional fits and attributed 3.62 of 5.17 seconds to two calls to `_member_draws`, which draws a fresh Bernoulli indicator per observation and redraw. The technical reference [discloses redraw cost and caching](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L1005-L1009). The assessment guide gives readers no reason to budget for this cost when the underlying model is cheap.

**Reproduction.** From the plans root run `python -B external-review/external-follow-up-audit/probes/H1/point.py 100000 100`. The abbreviated probe uses the same seeded setup and learner wrappers from that file.

```python
from pathlib import Path
import sys
p = Path("external-review/external-follow-up-audit/probes/H1/point.py")
sys.argv = [str(p), "100000", "100"]  # default_rng(402), seed 402, native threads 1
exec(p.read_text().split("for i in range(4):")[0])
for i in range(4):
    learner, counts = 0, []
    t = time.perf_counter()
    r = cl.CausalStudy(f, design=cl.PointTreatment(
        outcome="y", treatment="a", adjustment=tuple(cols)
    )).identify(cl.ATE(reference=0)).estimate(**params)
    u = time.perf_counter()
    before = len(counts)
    r.assess()
    print(i, u-t, time.perf_counter()-u, len(counts)-before)
    del r
```

Expected assessment to cost less than the fit. See [primary timing records](external-follow-up-audit/runs/H1/L0-100000-100.jsonl), [fresh review](external-follow-up-audit/reviews/H.jsonl) and [profile](external-follow-up-audit/runs/H2/profile.txt) from `python -B external-review/external-follow-up-audit/probes/H2/inspect_assess.py`. Wall times are host-specific. This compares a complete battery with a cheap L0 fit. It establishes neither superlinear growth nor a slowdown on repeated reads from the cache.

**Impact.** Reporting across many cohorts or outcomes can more than triple the time budget relative to running the fits alone. This does not affect the statistical results.

**Suggested fix.** Show the calibration redraw workload before the first assessment and distinguish it from reading cached diagnostics.

**Related.** X177-F4 concerned balance redraws. X178-F2 concerned actual refits in DR-TMLE.

---

### EFA-019: Treatment pipelines crash under screening or user nesting, even without sampling weights

- **Severity:** S2
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** LEARN
- **Component:** Point-treatment TMLE, `treatment_learner`, `screen_treatment=True`, scikit-learn `Pipeline`
- **Location:** `src/cleverly/learners/_fitting.py:297–301,305–331,687–709` (`name, step = estimator.steps[-1]`, then `return step, name`), `src/cleverly/learners/screeners.py:649`, `src/cleverly/estimators/_nuisance.py:1503–1504,2116–2123`, `src/cleverly/data/validate.py:620–621`.

**What is wrong.** A treatment pipeline of `StandardScaler` followed by `LogisticRegression` fits until screening is enabled. Screening puts that pipeline inside another pipeline. A user who nests a pipeline in the final step encounters the same error with screening off. Both paths raise `ValueError: Pipeline.fit does not accept the sample_weight parameter.` This happens even when the analyst supplies no weights.

**Why it is wrong.** [Learner choices, lines 380–394](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/methods-learners.md#L380-L394) accepts an “sklearn-compatible estimator object” in every nuisance slot, explicitly “screened (`screen_treatment=True`) or not.” [What a learner must provide, lines 10–34](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/nuisance-learners.md#L10-L34) describes forwarding observation weights. The classifier here accepts them, and neither step selects named columns.

The point fit sends `weights[rows]` on every fold. Missing design weights become an array of ones. The screen adds an outer step called `model`. The router stops at the inner pipeline, counts its variadic fit arguments as accepting weights, and sends `model__sample_weight`. The screened example needs `model__classifier__sample_weight`. The unscreened nested example needs `classifier__lr__sample_weight`. The inner pipeline receives a bare keyword in both failures.

**Reproduction.** From the plans root with the pinned source installed, run `python -B external-review/external-follow-up-audit/reviews/C/screen.py`. This is the unweighted part of the [independent replay](external-follow-up-audit/reviews/C/screen.py).

```python
import cleverly as cl
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression as LR
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(7139)
x = rng.normal(size=800)
a = rng.binomial(1, np.where(x > 0, .64, .36))
y = rng.binomial(1, .20 + .16*a + .27*(x > 0))
design = cl.PointTreatment(outcome="y", treatment="a", adjustment=("x",))
q = cl.CausalStudy(pd.DataFrame(dict(x=x, a=a, y=y)), design=design).identify(cl.ATE())
for screen, last in [(False, LR()), (True, LR()), (False, Pipeline([("lr", LR())]))]:
    model = Pipeline([("scale", StandardScaler()), ("classifier", last)])
    try:
        fit = q.estimate(outcome_learner=LR(), treatment_learner=model,
                         screen_treatment=screen, n_folds=2, random_state=7139)
        print(fit["ate"].psi)
    except ValueError as error:
        print(error)
```

The [screening floor](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L1465-L1476) retains the sole covariate. The three models should fit and return the same ATE within each design. A screened bare classifier only needs to fit because it omits scaling.

**Linux independent replay.** The [transcript](external-follow-up-audit/runs/review1/screen.jsonl) records a single two-fold draw with metadata routing disabled. Direct scikit-learn fits with the full parameter paths gave a maximum absolute probability difference of 0.0 between flat and nested pipelines in each design.

| Design | Flat, screen off | Bare, screen on | Flat, screen on | Nested, screen off |
| --- | --- | --- | --- | --- |
| No weights | 0.1499456502 | 0.1499452644 | ValueError | ValueError |
| Sampling weights 1 or 2 | 0.1501515763 | 0.1501528032 | ValueError | ValueError |

All four errors pass through `_fitting.py:709`. The [warning](external-follow-up-audit/runs/review1/screen.stderr) concerns whole-number sampling weights that could represent counts. It cannot explain the unweighted failures. The [process exited normally](external-follow-up-audit/runs/review1/screen.status) because the probe catches each exception.

**Windows original probe.** Run `python -B external-review/external-follow-up-audit/probes/C/continuation_cv.py --parallel` with the pin installed. The [probe](external-follow-up-audit/probes/C/continuation_cv.py) uses seed 101, 600 rows and three folds. Its [transcript](external-follow-up-audit/runs/C/continuation_cv.txt) shows a single unweighted draw changing from an ATE of 0.1777032666 to the same error when screening is enabled. With three repeats, both failing configurations crashed across four designs covering plain, weighted, clustered and weighted clustered data. The flat unscreened and bare screened controls fit in all four. Direct weighted nested fitting succeeded. These are fixed-input checks with different data on each machine. No simulation or coverage claim is involved.

**Impact.** Analysts using ordinary preprocessing cannot combine their treatment pipeline with the documented screen. Removing sampling weights cannot restore the fit. The exception advises passing a step-qualified keyword, but cleverly controls that call. No estimate returns in the failing cases.

**Suggested fix.** Follow the final estimator recursively when checking weight support and construct the full step path when passing the weights. Test both nesting routes with unit and nonconstant weights.

**Related.** [X146-F1](library-audit-2026-12-06/findings/X146-F1.md) concerned column-name selection on an unnamed matrix. The present failure requires no column selection. The two forms of nesting share one cause.

---

### EFA-020: Continuous-time confounding replay enumerates impossible ties across all causes

- **Severity:** S2
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** SENS
- **Component:** `ContinuousSurvivalResult.sensitivity.simulated_confounding`, competing risks
- **Location:** [src/cleverly/sensitivity/_simulated_confounding_continuous.py:491–508](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/_simulated_confounding_continuous.py#L491-L508), `masks = range(1 << len(others))`, `weights = np.zeros((len(masks), m))`. See also lines 470–475, 551–569, 1075–1086, 1172–1189 and 1224–1228.

**What is wrong.** Before evaluating any grid cell, the replay draws which other causes could have tied with the observed event. It groups all m people who had a given cause and allocates a row for every subset of the other J − 1 causes in the study. The table has 2^(J − 1) × m float64 entries even when no two causes share an event time. A cumulative sum adds a second table of the same size. The analysis reaches this step before the estimator can check the next refit's memory use.

**Why it is wrong.** The package's [Continuous-time survival replay, Latent times](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L3238-L3248) gives each included competitor a probability factor p = 1 − exp(−h). A zero hazard jump h at that time makes every set containing that competitor impossible. With A positive jumps including the recorded cause, at most 2^(A − 1) sets can have weight. When A = 1 the answer is deterministic. All 24 causes here have observed events. The [fit rejects absent declared causes](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/engine.py#L1000-L1018).

[The sensitivity guide, Sensitivity analysis of a time-to-event fit](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md#L670-L675) says “seconds at a few hundred people”. [Assessment](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L614-L621) counts one refit per non-anchor cell. That count omits the exponential work done once per surface. [Memory](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L938-L939) says every refit uses the fit's budget. The defect is in the preparation before those refits. The [evidence table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/evidence.md#L589) discloses the lack of statistical validation for four or more causes but gives no warning about this resource cost.

**Reproduction.** From the audit directory with the pinned environment, run `python -u -B reviews/H2-ties.py`. The [independent probe](external-follow-up-audit/reviews/H2-ties.py) uses public calls and observes local arrays with a Python trace. This short version keeps the first cause's two small controls and the explicit-budget stop. Keep the trace in place for 24 causes.

```python
import sys
import numpy as np
import pandas as pd
import cleverly as cl
from cleverly.sensitivity import ConfounderStrengthGrid

def observe(frame, event, arg):
    if frame.f_code.co_name != "_tied_sets":
        return None
    d = frame.f_locals
    if event == "line" and "masks" in d and "weights" not in d:
        h = d["h"]
        size = 8 * len(d["masks"]) * h.shape[1]
        print("active, table bytes", np.unique((h > 0).sum(axis=0)), size)
        if size > 2**20:
            raise SystemExit("probe stopped before allocation")
    if event == "return" and d["k"] == 0:
        w = d["weights"]
        print("allocated, positive per person", w.nbytes, np.unique((w > 0).sum(axis=0)))
    return observe

for J, shared in [(4, False), (4, True), (24, False)]:
    rng = np.random.default_rng(81723)
    e = np.r_[np.ones(200, int), 2 + np.arange(300) % (J-1), np.zeros(100, int)]
    t = np.where(e == 0, J+1, e)
    if shared:
        t[e == 2] = 1
    df = pd.DataFrame(dict(a=rng.integers(2, size=600), w=rng.normal(size=600), t=t, e=e))
    study = cl.CausalStudy(df, design=cl.TimeToEvent(time="t", event="e", treatment="a",
        baseline=("w",), grid="continuous", causes={i: f"c{i}" for i in range(1, J+1)}))
    fit = study.estimate(cl.RegimeContrast({"on": 1, "off": 0}, reference="off", horizons=(J,)),
        random_state=81723, cross_fit=False, n_jobs=1, variance="influence_curve",
        max_memory_bytes=256 * 2**20)
    key = next(k for k in fit.estimates if k.startswith("ate_regimen[") and ", c1 " in k)
    sys.settrace(observe)
    try:
        fit.sensitivity.simulated_confounding(estimand=key,
            grid=ConfounderStrengthGrid((0.,), (0., .05)), random_state=81723)
    finally:
        sys.settrace(None)
```

[Independent results](external-follow-up-audit/runs/review1/ties.jsonl) for the 200 people with cause 1 follow. The control moves only cause 2's events to cause 1's time. Expected the replay to skip impossible sets or refuse excessive work before allocating.

| Causes observed | Fit budget | Expected possible sets per person | Observed |
| --- | --- | --- | --- |
| 4, disjoint times | 256 MiB | 1 | 8 × 200, measured 12,800 bytes. One positive entry per column. Both cells completed. |
| 4, two causes share a time | 256 MiB | 2 | 8 × 200, measured 12,800 bytes. Two positive entries per column. Both cells completed. |
| 24, disjoint times | 1 MiB | fit should refuse | `ContinuousSurvivalMemoryError` as expected. Fit predicted 90,391,056 bytes. |
| 24, disjoint times | 256 MiB | 1 | Fit retained its budget. Trace stopped just before the call for 8,388,608 × 200. |
| 24, disjoint times | default | 1 | Fit completed. Trace stopped before the same call. |

The [original probe](external-follow-up-audit/probes/H2/continuation_ties.py), seed 1219, intercepted the replay's NumPy allocation request directly. Run `python -B probes/H2/continuation_ties.py 24` with its safety stop intact. At [10 causes](external-follow-up-audit/runs/seams/ties-10.jsonl) the largest weight table was 512 × 200 and both cells completed in all four calls. At [18](external-follow-up-audit/runs/seams/ties-18.jsonl) and [24](external-follow-up-audit/runs/seams/ties-24.jsonl) the probe stopped the first request before allocation at 209,715,200 and 13,421,772,800 bytes respectively. The latter is **12.5 GiB**, 50 times the explicit fit budget. The weights and their cumulative sum together would require 25 GiB by shape. Neither large table was allocated. These are exact array sizes, with no measured large-case peak or observed crash.

**Impact.** A competing-risk analysis that fits comfortably can face an unexpected memory demand before its first sensitivity refit, even with just one nonzero cell and no ties between causes. This is an S2 scale defect. No estimate or interval was shown to be wrong.

**Suggested fix.** Group event rows by the causes with positive jumps at their times, return deterministic sets directly, and stream or guard genuinely large shared sets while preserving exact posterior probabilities and seeded draw order.

**Related.** New cause. [X175-F2](library-audit-2026-12-06/findings/X175-F2.md) concerned a separation program for optional benchmark covariates, absent here. [X170-F3](library-audit-2026-12-06/findings/X170-F3.md) and [X170-F4](library-audit-2026-12-06/findings/X170-F4.md) concerned targeting time and retained blocks in the original fit.

---

### EFA-007: Capabilities promises support for a Riesz ATE that reports experimental

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Choosing an estimator for the ATE
- **Location:** [Quickstart, Other methods for the same question](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/getting-started/quickstart.md#L372-L374), `docs/getting-started/quickstart.md:372-374` and `docs/user-guide/capabilities.md:151-155` (Weights learned without a treatment model)

**What is wrong.** The capabilities page says that a default direct cross-fitted binary ATE without weights or clusters “reads supported”. The quickstart gives the opposite label for the wrong reason. It says “No validation study covers it yet, so its results read experimental”. It follows examples with both continuous and binary outcomes.

**Why it is wrong.** The linked [capabilities page, Weights learned without a treatment model](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/capabilities.md#L147-L161) lists four studies and explicitly covers certain binary ATEs. `docs/technical-reference/riesz-tmle.md:309-326` names those studies and reports cell counts.

**Reproduction.** Run `python -B probes/A/catalog.py /workspace/cleverly-tmle` from the audit directory.

```python
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_binary_outcome
from sklearn.linear_model import LogisticRegression
df, _ = make_binary_outcome(n=2000, seed=11)
e = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A",
                adjustment=("W1","W2","W3"))).identify(ATE())
r = e.estimate(method="riesz_tmle", outcome_learner=LogisticRegression(max_iter=1000),
               random_state=7)
s = r.estimates["ate"].support
print(s.label, s.row)
```

The capabilities page predicts `supported`. The probe returned `experimental RZ01`. The [arm leverage correction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L377-L379) explains why. Without an arm propensity the final label is `sparse_arm_plugin`, even when a study row matches. See also `tests/unit/test_riesz_direct.py:1151-1160`, which disables the leverage check for its supported-label assertion. This is a documentation conflict, distinct from the known X151 leverage work.

**Impact.** A reader could promise a supported result after reading the catalog or rule out a studied estimator based on the introductory comparison.

**Suggested fix.** Distinguish the matched study row from the final label in both pages, including the no-arm-count override.

**Related.** X147-F11 concerned the count in the same guide. The Riesz evidence statement is separate. The leverage override is part of X151-F5.

---

### EFA-008: The adaptive trial assessment calls a model inventory a passed check

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DIAG
- **Component:** Adaptive TMLE, result.assess().summary()
- **Location:** `src/cleverly/assessment.py:5010-5019` (`return AssessmentItem(operation, AssessmentStatus.PASSED, detail)`), [What each status means](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/assessment.md#what-each-status-means).

**What is wrong.** The summary prints “the three prediction models   passed”. This branch collects the number of selected terms and names the learners. It never checks a prediction or compares a performance measure with a criterion.

**Why it is wrong.** The guide reserves passed and failed for “checks with a pass or fail rule” and offers “completed” for an analysis without one. Even allowing for that distinction in the guide, counting terms has no pass rule. The result also conflicts with the audit’s fail-only rule for diagnostics. This is distinct from checking that a numerical equation was solved.

**Reproduction.** Run `python -B external-review/external-follow-up-audit/probes/B3/trial.py` from the plans checkout. The same example in short form follows.

```python
import numpy as np, pandas as pd, cleverly as c
from sklearn.linear_model import LinearRegression, LogisticRegression
g = np.random.default_rng(19)
t = np.arange(2200) < 200
a = g.binomial(1,.5,2200)*t
w = g.normal(size=(2200,3))
y = w[:,0]-.25*w[:,1]+.75*a+.5*(1-t)+g.normal(size=2200)
cols = ('risk','age','visits')
f = pd.DataFrame(w,columns=cols,index=g.permutation(2200)+2200)
f = f.assign(score=y,program=a,trial=t.astype(int))
d = c.TrialWithExternalData(outcome='score',treatment='program',
                            adjustment=cols,source='trial')
m = c.ModelSpec(outcome_learner=LinearRegression(),
                treatment_learner=LogisticRegression(max_iter=1000))
q = c.CausalStudy(f,design=d).identify(c.TrialATE(population='trial'))
r = q.estimate(method=c.AdaptiveTMLEMethod(models=m,runtime=c.Runtime(random_state=19)))
print(r.assess().summary())
```

Observed “the three prediction models   passed”. Expected an inventory with no success verdict. The decision is unconditional for this report type, so a different seed or a worse learner cannot make this branch fail.

**Impact.** An analyst can read a positive assessment of model adequacy where the report only identifies the fitted models. This matters when judging whether to borrow external controls. The estimate itself correctly reads experimental.

**Suggested fix.** Present the model inventory as descriptive and reserve diagnostic alerts for observed failures.

**Related.** X179-F3 addressed other nuisance diagnostics. The adaptive trial assessment constructs its own status.

---

### EFA-009: A survival E-value prompt offers a risk difference as the only choice for two risks

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SENS
- **Component:** Discrete TimeToEvent, RegimeContrast, sensitivity.evalue
- **Location:** `src/cleverly/sensitivity/evalue.py:591-612,696-703` (`sorted(getattr(result, 'parameter_index', None) or {})`), [Sensitivity analysis of a time-to-event fit](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md#L646-L653).

**What is wrong.** The call asks the user to pick two risks from a list that contains only contrasts. It reports the operation as deferred and implies a different argument can complete it on the same fit.

**Why it is wrong.** The API needs “two reported risks at one time”. A contrast-only result cannot supply either. Its index contains differences, and the selector prints the index without filtering it for risks. A second call that names the two actual arm risks then refuses them because neither is reported.

**Reproduction.** Run `python -B external-review/external-follow-up-audit/probes/B5/selection.py`.

```python
import numpy as np, pandas as pd, cleverly as c
from sklearn.linear_model import LogisticRegression as G, LinearRegression as Q
g=np.random.default_rng(11)
a=g.integers(2,size=750)
t=g.geometric(.25-.1*a)
f=pd.DataFrame(dict(a=a,t=np.minimum(4,t),j=(t<=4).astype(int),x=g.normal(size=750)))
s=c.CausalStudy(f,design=c.TimeToEvent(time='t',event='j',treatment='a',
    baseline=('x',),grid=(1,2,3,4)))
r=s.estimate(c.RegimeContrast({'treated':1,'control':0},reference='control',horizons=(4,)),
    outcome_learner=Q(),pseudo_learner=Q(),treatment_learner=G(),
    censoring_learner=G(),random_state=11,cross_fit=False)
r.sensitivity.evalue(None)
```

Observed “choose them as estimand=(numerator, denominator) from ['ate_regimen[treated vs control @ t=4]']”. Expected a direction to request `RegimeMean`. Switching only the question to the two means lets the named pair run. The competing-risk example in `ties.py` also directed the reader to differences.

**Impact.** The analyst can keep trying contrast names on a result that cannot answer the question. No erroneous bound was returned.

**Suggested fix.** Offer only risk pairs from the same cause and time or name the mean fit the user needs to request.

**Related.** None.

---

### EFA-010: The continuous-dose refusal recommends a keyword the mediation design rejects

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** MED
- **Component:** MediatedTreatment, shared treatment-level validator
- **Location:** `src/cleverly/data/validate.py:447-450` (`pass treatment_kind='continuous'`), [MediatedTreatment declaration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/study.py#L1160-L1223).

**What is wrong.** The validator recommends setting a treatment kind that this design does not accept. The design expects a discrete treatment, as its docstring says.

**Why it is wrong.** Moving from a continuous dose to a mediated analysis is a real change of question. The public refusal should make the limitation explicit. A shift of a continuous dose cannot silently replace an interventional mediation analysis.

**Reproduction.** Run `python -B external-review/external-follow-up-audit/probes/B6/dose.py 1250`. The core calls are below.

```python
import numpy as np, pandas as pd, cleverly as c
g=np.random.default_rng(119)
x=g.uniform(-1,1,1250)
a=g.uniform(0,5,1250)
m=.25*a+x+g.uniform(-1,1,1250)
f=pd.DataFrame(dict(x=x,a=a,m=m,y=.5*a+.4*m+x+g.uniform(-1,1,1250)))
kw=dict(outcome='y',treatment='a',adjustment=('x',),mediators=('m',))
for opt in [{},{'treatment_kind':'continuous'}]:
    try:
        c.CausalStudy(f,design=c.MediatedTreatment(**kw,**opt))
    except Exception as e: print(type(e).__name__,e)
```

The first call says “pass treatment_kind='continuous'”. The second raises `TypeError: MediatedTreatment.__init__() got an unexpected keyword argument 'treatment_kind'`. Expected a single, accurate discrete-treatment refusal.

**Impact.** Readers may try a different treatment analysis under the mistaken impression that it will still decompose the effect.

**Suggested fix.** In this design, name the discrete exposure restriction and omit the inapplicable continuous keyword.

**Related.** None.

---

### EFA-011: An unused integer column bypasses the column-label refusal

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DATA
- **Component:** CausalStudy ingestion, unused columns
- **Location:** `src/cleverly/study.py:7181,9816` (`native = frame.select(unused).to_native()`), [X147-F5](library-audit-2026-12-06/findings/X147-F5.md).

**What is wrong.** A frame with valid string names in all model roles fails while copying an unused column into the study.

**Why it is wrong.** The earlier label fix explicitly refused integer role names. A user still gets an internal expression parser error for a column outside every role. The audit requires a named input error here.

**Reproduction.** Run `python -B external-review/external-follow-up-audit/probes/C/unused.py`.

```python
import numpy as np, pandas as pd, cleverly as c
g=np.random.default_rng(669)
f=pd.DataFrame(dict(x=g.normal(size=100),a=g.integers(2,size=100),y=g.integers(2,size=100)))
for k in ('unused',1):
    c.CausalStudy(f.assign(extra=1).rename(columns={'extra':k}),
        design=c.PointTreatment(outcome='y',treatment='a',adjustment=('x',)))
```

The string case succeeds. The other raises `InvalidIntoExprError` and suggests `nw.col`. Expected either successful treatment as unused or a CleverlyError naming column 1.

**Impact.** An exported spreadsheet can block study setup despite all declared roles being valid.

**Suggested fix.** Validate the full frame's labels before selecting unused columns, or handle those columns with backend-native label semantics.

**Related.** X147-F5, incomplete on an unassigned column.

---

### EFA-012: A negative-control estimate of +3 is described as zero by construction

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** REFUTE
- **Component:** negative-control outcome summary and detail
- **Location:** `src/cleverly/validation/refute.py:5364-5387,7444-7451,7477-7483`, [docs/user-guide/refutation.md:282-291, Test a control outcome the treatment cannot affect](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/refutation.md#test-a-control-outcome-the-treatment-cannot-affect), `docs/technical-reference/validation-methods.md:5216-5228`

**What is wrong.** On a candidate control that encodes treatment, the report shows 3.0000 and states “the adjustment set determines the control, so its contrast is 0 by construction”. The detail repeats the causal explanation. The report appropriately withholds a Wald test.

**Why it is wrong.** The guide explicitly says a nonzero estimate can flag an invalid control. The check `std_error < _ROUNDING_SE * spread` cannot distinguish a function of W alone from a perfect fit by A and W. In this balanced example, conditional on W the two equally likely values are 2W and 2W+3. Their variance is 2.25. The conditional contrast is exactly 3 everywhere.

**Reproduction.** Run `python -B probes/G/alias.py` from the audit directory. See `runs/G/alias.txt`.

```python
import pandas as pd
import numpy as np
from cleverly import CausalStudy, PointTreatment, ATE
from sklearn.linear_model import LinearRegression, LogisticRegression
a,w,u=np.indices((2,2,250)).reshape(3,-1)
df=pd.DataFrame(dict(A=a,W=w,Y=a+w+u%3))
f=CausalStudy(df,design=PointTreatment(outcome="Y", treatment="A",adjustment=("W",))).estimate(
    ATE(),outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
    random_state=1776,cross_fit=False)
z = f.diagnostics.refute(tests=("negative_control_outcome",),
    negative_control_outcome=2*w+3*a, random_state=1776)
print(z.summary(), z.tests[0].detail)
```

Observed +3, SE 2.88e-16 and the claim above. Expected +3 with a warning that the SE cannot support a Wald statistic. The W-only control 2W is correctly refused. Adding balanced noise to the treatment-contaminated control retains +3 and gives p below 0.0001.

**Impact.** The exact estimate is visible, but someone checking a suspected treatment leak gets a contradictory explanation that could lead them to dismiss it.

**Suggested fix.** Describe the small SE and withhold the statistic. Only attribute degeneracy to the adjustment set when established separately.

**Related.** X172-F10. The original false alarm is fixed. The new explanation overgeneralizes the guard.

---

### EFA-015: The trial guide links to conflicting accounts of selective enrollment

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Adaptive TMLE for trials with external controls, study evidence
- **Location:** [Study A, Limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/adaptive-tmle-trial.md#limitations), `docs/technical-reference/method-evidence/adaptive-tmle-trial.md:219` (“has no result yet”), and [Adaptive TMLE, Studies](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/adaptive-tmle.md#L648-L661), lines 651 and 656.

**What is wrong.** The limitations table says the selective-enrollment study has no result. The companion page reports its results, including an exception to the bias criterion. The technical page also gives two ranges of coverage for the same 16 gated Study A scenarios.

**Why it is wrong.** The [selective-enrollment report](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/adaptive-tmle-selective.md#L51-L65) and committed records show that the cross-validated form missed the bias criterion. The upper endpoint 0.03657 exceeded the margin 0.03557. Study A's technical table correctly reports 0.9325 to 0.9550, but the preceding sentence says 0.931 to 0.953.

**Reproduction.** Run `python -B external-review/external-follow-up-audit/probes/B3/read_gates.py ../efa-src` from the plans checkout. The short form below reads the pinned library checkout as the current directory.

```python
import csv, random
random.seed(1912)
def rows(study):
    with open(f"tests/canonical/adaptive_tmle_{study}/performance-tests.csv") as f:
        return list(csv.DictReader(f))
x = [float(r["coverage"]) for r in rows("trial") if r["reported"] == "False"]
print(len(x), min(x), max(x))
s = next(r for r in rows("selective") if r["scenario"] == "s6_cv")
print(s["replicates"], s["coverage"], s["passed"])
```

[Observed](external-follow-up-audit/runs/B3/read-gates.txt) 16 gated rows, 0.9325 to 0.9550. The selective row reports 2,400 replications, 0.94375 coverage and a false pass flag. Expected both pages to report the same completed record and explain the exception. This checks consistency of published results, with no new simulation.

**Impact.** A reader deciding whether to borrow external observations can miss the existing evidence about selection bias. The method retains its experimental qualification.

**Suggested fix.** Link the limitations table to the selective-enrollment exception and use the same committed range throughout the technical page.

**Additional evidence.** The [artifact comparison](external-follow-up-audit/B3-continuation.md) traces the completed run to `65a9ed7f`. The 16 gated Study A scenarios range from 0.9325 to 0.9550. The prose and K2, K3 and K5 control summaries retain earlier numbers. All 16 primary gates still pass. The S6 solver description is a separate problem (EFA-018).

**Related.** X148-F11 prompted a study rerun. The discrepancy here is in the accompanying prose.

---

### EFA-017: Candidate order still moves CatBoost estimates and adjusted p-values

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** COND
- **Component:** `rank_exposures`, default mutual adjustment and max-T
- **Location:** [src/cleverly/exposure_ranking.py:1373–1378](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/exposure_ranking.py#L1373-L1378), `chosen.extend(name for name in candidate_names if name != candidate)`. See also lines 1521–1522 and 1672–1675.

**What is wrong.** The list order sets the order of the adjustment columns handed to the learners. Reversing the same list changes the fitted effects, raw p-values and adjusted p-values before the analyst changes any statistical setting. The library sorts the labels when drawing multipliers, after the learner has seen columns in a different order.

**Why it is wrong.** [Rank candidate exposures, The adjusted p-values](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/rank-exposures.md#the-adjusted-p-values) promises “the same p-values, whatever order the candidates are listed in”. [Exposure ranking, lines 5819–5826](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L5819-L5826) repeats the claim. A seeded learner can depend on column position. The outer function controls that position.

**Reproduction.** From the plans root with the pinned environment, run `python -B external-review/external-follow-up-audit/probes/B2/native_uplift.py`. See the [script](external-follow-up-audit/probes/B2/native_uplift.py) and [observations](external-follow-up-audit/runs/B2/native_uplift.txt). Minimal comparison with the same thread limits:

```python
import numpy as np, pandas as pd
from catboost import CatBoostRegressor, CatBoostClassifier
from cleverly import rank_exposures
from cleverly.estimators import TMLE
g = np.random.default_rng(119)
n = 600
x, a = g.uniform(-1,1,n), g.integers(3,size=n)
f = pd.DataFrame(dict(x=x, a=a, email=g.integers(2,size=n),
    sms=g.integers(2,size=n), w=g.normal(size=n),
    y=a*(.4+x)+np.clip(g.standard_t(3,n),-20,20)), index=100+g.permutation(n))
k = dict(iterations=12, depth=4, thread_count=1, allow_writing_files=False,
         verbose=False, random_seed=119)
m = TMLE(outcome_learner=CatBoostRegressor(**k), treatment_learner=CatBoostClassifier(**k),
         n_folds=3, q_bounds=(-22.,23.), random_state=119, n_jobs=1)
names = ["a","email","sms"]
for cols in (["x","w"], ["x","w",*names]):
    for order in (names, names[::-1]):
        t = rank_exposures(f, candidates=order, covariates=cols, outcome="y", estimator=m)
        print(t.to_frame().sort_values(["candidate","parameter"]))
```

Expected the same adjusted p-values keyed by candidate and parameter. For a=1 vs 0, observed 0.0275 then 0.0353, effect 0.537413 then 0.510951. The maximum absolute raw p change was 0.002391. For a=2 vs 0 the effect moved from 0.879493 to 0.898289. Explicitly naming the same other candidates in a fixed covariate order makes both full tables identical after sorting, preserving the adjustment sets. Disabling mutual adjustment also restores equality but changes the models. This is a deterministic comparison of two calls on one frame, with the same default seed 0 and 10,000 adjustment draws. No error-rate claim.

**Impact.** Analysts who reorder a campaign list cannot exactly reproduce the advertised numbers. No 5% decision changed here. The underlying estimates move too, so increasing the multiplier draw count cannot address the cause.

**Suggested fix.** Append the other candidates in a canonical order before preparation and test the whole call with a seeded column-order-sensitive learner.

**Related.** X160-F1, incomplete for this learner. That finding concerned the draw order with invariant raw p-values. Its draw fix is present.

---

### EFA-018: The selective-enrollment record names the wrong outcome weighting method

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** STUDY
- **Component:** Adaptive TMLE, S6 flexible outcome regression in both forms
- **Location:** [What was tested](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/adaptive-tmle-selective.md#L26), “the outcome uses NNLS”. `tests/studies/adaptive_tmle_selective.py:101–106` and `tests/canonical/adaptive_tmle_selective/manifest.json:40` both say “NNLS for the outcome”. The constructor in `tests/studies/_atmle_laws.py:801–806` reads `SuperLearner(library("regression"), task="regression", random_state=seed)`.

**What is wrong.** The estimator used the automatic regression setting. It selects constrained least squares (`cc_ls`), which enforces the sum of the weights during fitting. The advertised `nnls` fits nonnegative weights first and rescales them afterward. The library distinguishes them explicitly at `src/cleverly/learners/super_learner.py:22–36,289,604–620`.

**Why it is wrong.** The [fixture replay note](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/adaptive_tmle_selective/README.md#L30-L39) anticipates this objection and says the committed run predates the change in default. That explanation no longer fits the available artifacts. The [run log](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/adaptive_tmle_selective/run.log#L1-L4) and manifest lines 9, 94–98 identify a clean rerun at `65a9ed7fe5c720d8af54b15e8d00fc79b4af69de`. The study modules there match the recorded hashes. Both cells use `learners="flexible"` (selective study lines 52–53, 130). The driver passes those learners through `tests/studies/adaptive_tmle_trial.py:261–263,283–297` and `tests/studies/_atmle_laws.py:121,364–387,801–806,906` for a Gaussian outcome. The [rerun’s own constructor](https://github.com/esbraun/cleverly-tmle/blob/65a9ed7fe5c720d8af54b15e8d00fc79b4af69de/tests/studies/_atmle_laws.py#L801-L806) omits the meta-learner option. The [rerun’s combiner](https://github.com/esbraun/cleverly-tmle/blob/65a9ed7fe5c720d8af54b15e8d00fc79b4af69de/src/cleverly/learners/super_learner.py#L595-L611) already selects `cc_ls` for regression with the line-289 default.

**Reproduction.** From plans, run `python -B external-review/external-follow-up-audit/probes/B3/check_s6_weights_101.py ../efa-src` with the source repository history available. The short witness below runs from the pinned library root with the audit environment. It supplies a fixed prediction matrix to the actual study learner without fitting any study cell.

```python
import numpy as np
from tests.studies import _atmle_laws as laws
m = laws.flexible_learners(laws.selective_law(), seed=19)["outcome"]
z, y = np.eye(3), np.array([.8, .5, .2])
risk = np.mean((z - y[:, None])**2, axis=0)
for method in (m.meta_learner, "cc_ls", "nnls"):
    m.set_params(meta_learner=method)
    print(method, m._combine(z, y, np.ones(3), risk, m.task))
```

Observed automatic and explicit `cc_ls` weights of (0.633333, 0.333333, 0.033333). Expected the documented `nnls` weights, which the deliberate switch produced as (0.533333, 0.333333, 0.133333). This distinguishes the named solvers even though both yield weights summing to one.

**Impact.** An analyst following the [trial guide’s learner advice](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/trial-with-external-data.md#L94-L104) could assign S6's evidence to the wrong regression recipe. The result remains experimental. The check establishes a configuration mismatch only, with no claim of an erroneous numeric estimate or of any change in the bias exception.

**Suggested fix.** Correct the published recipe and replay note, preserve the historical manifest with a linked correction and check future manifest descriptions against the resolved learner settings.

**Related.** X148-F11 triggered the rerun for fold centering. Its finding concerned degrees of freedom. B3-201 concerns the study status and figures. Neither addresses the choice of outcome solver. X154-F2 and F3 concern the working-model lasso, a different optimization.

**Independent review.** The original implementation at `c6f9e51c` used NNLS for automatic regression weights. The later one at `65a9ed7f` used constrained least squares. The statement in `tests/studies/evidence/red_cells.py:196–201` that the learner was unchanged needs qualification. The selective run log records reuse of the Python phase. The cache checks in `tests/canonical/regenerate.py:399–403,456–466,1165–1186` include the commit, so reuse alone does not establish that the earlier solver ran. For the identity matrix in this witness, projecting y onto the simplex subtracts 1/6 from every component. Rescaling y instead divides by 1.5.

---

#### Shared reproduction for EFA-021 through EFA-023

Run `python -u -B reviews/B6-band.py` from `external-review/external-follow-up-audit/` with the pinned checkout installed. The [independent replay](external-follow-up-audit/reviews/B6-band.py) uses seed 61871. The [transcript](external-follow-up-audit/runs/review1/band.jsonl) records four fits and one comparison. The [original journey](external-follow-up-audit/runs/seams/dose.jsonl#L86-L105) used seed 61219 and a different binary outcome. To reproduce an individual finding, run this setup followed by its snippet.

```python
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
os.environ["MPLBACKEND"] = "Agg"
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly as c
import cleverly.plotting as plots
from cleverly.dose_response import DoseResponse

seed = 61871
g = np.random.default_rng(seed)
w = g.integers(2, size=4000)
a = g.uniform(0, 5, len(w))
y = g.binomial(1, 1 / (1 + np.exp(1 - .3*a - .4*w)))
data = pd.DataFrame(dict(w=w, a=a, y=y))
design = c.PointTreatment(outcome="y", treatment="a", adjustment=("w",),
                          treatment_kind="continuous")

def fit(draws, kernel="epanechnikov", n=4000):
    curve = DoseResponse(doses=[1., 2.5, 4.], bandwidths=[.8, 1.2],
                         support=(.5, 4.5), kernel=kernel)
    question = c.CausalStudy(data.iloc[:n], design=design).identify(c.DoseResponseCurve(curve))
    return question.estimate(outcome_learner=LogisticRegression(max_iter=500),
                             treatment_learner=LogisticRegression(max_iter=500),
                             density_bins=10, n_folds=5, n_multiplier=draws,
                             random_state=seed, n_jobs=1)
```

### EFA-021: Dose plot notes omit the experimental band warning

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** PLOT
- **Component:** `plotting.curve(DoseResponseResult)` and `plotting.notes`
- **Location:** `src/cleverly/plotting/_curves.py:1754,2066–2094,2111–2122` (`found += _support_notes(list(estimates), "estimate")`, then “The band holds for every drawn point at once”).

**What is wrong.** The dose plot takes support notes from the individual estimates and never checks `result.band.support`. It recommends the band for choosing a bandwidth after seeing the plot even when the band is experimental. It repeats the same advice when `band="none"` hides the band.

**Why it is wrong.** [Read the notes before you publish](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/plots.md#read-the-notes-before-you-publish) says the notes “also say when the estimate or its band is *experimental*.” The figure itself intentionally omits caveats. The [notes contract](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/plotting/_core.py#L864-L871) promises the same support statements as the summary.

**Reproduction.** Use the shared setup and compare [replay rows 1, 2 and 4](external-follow-up-audit/runs/review1/band.jsonl#L1-L4).

```python
for r in (fit(10_000), fit(2_000), fit(10_000, "triweight")):
    print(r.band.support.label, "experimental" in str(r.summary()).lower())
    for mode in (None, "none"):
        fig = plots.curve(r, band=mode)
        fig.canvas.draw()
        print(fig.axes[0].get_legend_handles_labels()[1], plots.notes(fig))
        plt.close(fig)
```

At 10,000 and 2,000 draws the band labels were respectively `supported` and `experimental`. Only the latter summary flagged experimental inference. Both default plots labelled a 95% simultaneous band and returned identical notes with no warning. Hiding the band removed its legend entry but left the notes unchanged. The triweight control printed “The estimate is experimental.” Expected a band-specific warning at 2,000 draws and a clear distinction between displayed intervals and any hidden band.

**Impact.** A reader who follows the guide and checks only the notes before sharing the plot can present a bandwidth chosen after inspecting the data without the caveat the summary supplies.

**Suggested fix.** Use the existing `_band_note` helper for the dose band and reserve the bandwidth-selection advice for a visible band with its status explained.

**Related.** X158-F4 fixed the short summary (`src/cleverly/estimators/_dose_response_summary.py:115–121`). X181-F2 covered diagnostic figures that display no estimates. Neither covered this dose plot.

---

### EFA-022: The dose table exports band bounds with only the pointwise support label

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** `DoseResponseResult.to_frame()`
- **Location:** `src/cleverly/estimators/dose_response.py:684–705` (`self.estimates[support.name].to_dict()`, followed by `columns["band_lower"]` and `columns["band_upper"]`).

**What is wrong.** Each row contains the pointwise label and both kinds of limits. An exported table alone cannot tell a recipient that the simultaneous band is experimental. The pointwise labels and numerical band bounds are correct.

**Why it is wrong.** [A curve over a continuous dose](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/policies.md#L341-L359) directs analysts to the exported bounds to “read the band when you compare bandwidths or pick one after seeing the results.” The [support table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#support-label) distinguishes the two labels. The frame docstring accurately lists its columns. The defect is loss of that distinction when handing off the table.

**Reproduction.** Use the shared setup and compare [replay rows 1–4](external-follow-up-audit/runs/review1/band.jsonl#L1-L4).

```python
tables = []
for r in (fit(10_000), fit(2_000), fit(10_000, "triweight")):
    t = r.to_frame()
    tables.append(t)
    print(r.band.support.label, set(t.support), list(t))
    print(np.allclose(t[["band_lower", "band_upper"]],
                      [r.band.bands[k] for k in t.estimand]))
x, z = tables[:2]
cols = ["psi", "ci_lower", "ci_upper", "support"]
print(x[cols].equals(z[cols]), x.band_lower.equals(z.band_lower))
```

All three exports matched the stored bands. Changing only the draws gave `True, False` for the final comparison. Both tables showed only `supported`, with identical columns and zero low-support pairs, although the second band was experimental. Triweight changed the point labels to `experimental` and added their reasons. Expected a separate band label and its reason alongside the bounds.

**Impact.** A recipient filtering rows on `support == "supported"` keeps all six experimental band intervals and cannot recover the draw-count caveat from the file.

**Suggested fix.** Preserve the pointwise fields and add distinct band support, reason and limits columns drawn from `result.band.support`.

**Related.** X148-F2 added the missing pointwise support column. That fix holds. EFA-021 concerns the independent plotting path.

---

### EFA-023: The dose band credits a pointwise tail scenario with measuring simultaneous coverage

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** `dose_response_support()`, supported band reason and limits
- **Location:** `src/cleverly/estimators/dose_response.py:1150–1158,1274–1286,1299–1310` (`("binary", "logistic", False): "binary, tail"`, then `f"The registered {DOSE_RESPONSE_STUDY} study measures this band (scenario "`).

**What is wrong.** The band inherits the pointwise scenario names and study-wide sample-size range. Its reason explicitly credits both `binary` and `tail` with measuring the band. Only `binary` supplied the joint-coverage check.

**Why it is wrong.** The [band estimator in the study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/dose_response_properties.py#L263-L265) calls `study.fit(frame, study.BINARY)`. The [committed band cell](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/dose_response/properties.csv#L9-L10) evaluated 15 pairs at n = 4,000 over 8,000 replicates. The [tail scenario](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/dose_response.py#L21-L26) measured one pointwise interval at n = 1,000 (`tests/canonical/dose_response/summary.csv:28`). The n = 8,000 scenario used strata, for which bands read experimental.

**Reproduction.** Use the shared setup and compare [replay rows 1 and 5](external-follow-up-audit/runs/review1/band.jsonl#L1-L5).

```python
for n in (4000, 800):
    s = fit(10_000, n=n).band.support
    print(n, s.label, s.reason, s.limits)
```

Both returned `supported`, “measures this band (scenario binary, tail)” and “Sample sizes 1,000 to 8,000.” Expected the band reason to name only `binary` and distinguish its n = 4,000 from the full study range. The [support rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#L390-L397) explicitly omits sample size and pair count. The [evidence limits](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/dose-response.md#L265-L266) disclaim smaller sizes. The six-pair fit at n = 800 illustrates this disclosed extrapolation. The inaccurate citation persists at n = 4,000.

**Impact.** A reader checking the evidence for joint inference in a sparse tail can mistakenly cite the n = 1,000 tail check as validation of a simultaneous band.

**Suggested fix.** Give the band its own evidence description naming the binary 15-pair declaration at n = 4,000 and label any broader range as study-wide.

**Related.** X182-F2 addressed citations in `_support_rows.py`. Dose-response constructs its reasons separately. X158-F6 covered interval behavior and X158-F8 covered kernel eligibility. Neither reported this attribution.

---

### EFA-025: The survival evidence table omits a bias tolerance larger than the relapse effect

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** STUDY
- **Component:** Held point-treatment survival, competing events, relapse at visit four
- **Location:** `tests/studies/evidence/document.py:35–45,193–210`, `tests/studies/evidence/inference.py:272–296`, `tests/studies/evidence/performance.py:171–236`, `tests/studies/evidence/comparison.py:218–239,365–376`. [Accuracy against known truth](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival.md#accuracy-against-known-truth), lines 55–67.

**What is wrong.** The accuracy table prints `_interval(row.bias_ci_lower, row.bias_ci_upper)` and a pass without the truth or the absolute margin. For the difference in relapse incidence the allowed bias is ±.005129 against an effect of +.003378. A reader cannot see from the table that the tolerance exceeds the entire effect.

**Why it is wrong.** [How to read these studies](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/how-to-read.md#the-verdict-rules) defines the SD-based rules honestly. The page lists 0.25 empirical SD for bias and 0.15 pooled SD for agreement. Neither value tells a reader the resolution for this specific contrast. The [benchmarking guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/development/method-benchmarking.md#independent-statistical-evidence) asks for a practical equivalence margin. A change of .0028 fits inside both margins. The paired margin .003077 is smaller than the target. The stated rules do not promise relative accuracy or establish the sign of the effect.

**Reproduction.** Run `python -B probes/F/evidence_replay.py "$SRC"` from the audit directory with the pinned checkout at `$SRC`. [Full probe](external-follow-up-audit/probes/F/evidence_replay.py) and [gate output](external-follow-up-audit/runs/evidence/verdicts.jsonl). The core operation on the six committed implementation-by-estimand rows per draw for visit-four relapse is

```python
# STUDY.resampling_seed = 2026106001. Start each shift from the same records.
for delta in (0., -.0028, -.010):
    rows = cell.copy()
    for prefix, k in (("ate_regimen", 1.), ("cif_regimen[arm0", -.5), ("cif_regimen[arm1", .5)):
        sel = (rows.implementation == "cleverly") & rows.estimand.str.startswith(prefix)
        for key in ("estimate", "inference_estimate", "ci_lower", "ci_upper"):
            rows.loc[sel, key] += k * delta
    rows["covered"] = ((rows.ci_lower <= rows.truth) & (rows.truth <= rows.ci_upper)).astype(int)
    perf = independent_performance_tests(rows, record=STUDY, n_jobs=1)
    pair = equivalence(rows, summarize(rows), perf, record=STUDY, n_jobs=1)
    print(perf.passed.all(), pair.passed.all())
```

| Contrast shift | Mean | 99% bias interval | Coverage (MCSE) | All six accuracy / three paired gates pass |
| --- | ---: | --- | --- | --- |
| 0 | .002430 | [−.002271, .000375] | .94625 (.00564) | yes / yes |
| −.0028 | −.000370 | [−.005071, −.002425] | .94500 (.00570) | yes / yes |
| −.010 | −.007570 | [−.012271, −.009625] | .91188 (.00709) | no / no |

The 1,600 fixed draws at n = 2,000 retain the same bias MCSE of .000513. As expected, the original passes and the larger corruption fails. With the small shift, the coverage lower bound .928633 clears .90 and the SE-ratio interval [.94558, 1.03247] lies inside [.80, 1.20]. The paired difference interval [−.002804, −.002794] fits inside ±.003077. The RMSE ratio upper 1.0233, coverage difference lower −.0100 and excess calibration upper .000246 clear 1.10, −.025 and .05 respectively. The two arms still subtract to the contrast. The R estimates are unchanged.

**Impact.** The table's pass cannot establish accuracy at the scale of this small clinical contrast. The negative shifted mean is within one MCSE of zero. This is a deterministic test of the verdict's resolution, with no claim of a reversed population sign or a defect in the original fit.

**Suggested fix.** Show the target and absolute tolerance beside each accuracy row and flag contrasts whose tolerance spans the null. Use a separately declared, better resolved contrast for any claim about direction.

**Related.** None. The [deep review](codex-deep-review-findings.md#L954) discusses the general margins. This check tests a concrete change to both arms and the paired verdict.

---

### EFA-026: Four survival pages mark calibration thresholds as unused despite a binding failure

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Point-treatment survival, ordinary, cross-fitted, policy and hazard studies
- **Location:** [Ordinary, Measured values](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival.md#measured-values), lines 231–235. [Cross-fitted, Measured values](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/cross-fitted-point-treatment-survival.md#measured-values), lines 113–117. [Policies, Measured values](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival-policies.md#measured-values), lines 144–148. [Hazard, Measured values](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-survival-hazard.md#measured-values), lines 203–207.

**What is wrong.** All four pages say “No cell of this study reads it” for each endpoint of the coverage and SE calibration bands.

**Why it is wrong.** `tests/studies/point_survival_properties.py:644–661` and `point_survival_crossfit_properties.py:295–301` both call the shared rule, as do `tests/studies/point_survival_policies_properties.py:286` and `tests/studies/point_survival_hazard_properties.py:549`. The table refresh at `tests/studies/evidence/document.py:1753–1765` copies the old source description with `match.group('source')` when updating the numeric values. In `tests/studies/evidence/property_verdicts.py:1517–1533` positives read `ratio.within(*margins.calibration_se_ratio)` and coverage containment. Joint coverage also reads the coverage band at lines 967–975.

**Reproduction.** From the library root run `rg -n 'weighted_t5__correctly_specified|No cell of this study reads it' docs/technical-reference/method-evidence/point-treatment-survival.md`. Compare `tests/canonical/point_survival/properties.csv:26` with the declared bounds in `tests/studies/evidence/registry.py:55–59`. Deterministic check, no sampling:

```python
from random import seed
seed(417)
print(.92 <= .942058 <= .968892 <= .98, .93 <= .980745 <= 1.076249 <= 1.07)
print(.90 <= .929985 <= 1.020392 <= 1.10, .90 <= .999952 <= 1.001453 <= 1.10)
```

Expected if unused, removing the SE-ratio check leaves the decision unchanged. Actual results are `True False` and `True True`. Only that upper endpoint turns the cell red. The ordinary page itself explains this at lines 190–201. The cross-fitted page applies the same bands at lines 55–62.

**Impact.** Readers get contradictory accounts of why the weighted cell failed. Its documented owner `X13-finite-sample` and verdict stand.

**Suggested fix.** Derive threshold-use statements from each declared property rule and check them against the study's actual verdict path.

**Related.** None for the text error. The recorded red cell is already owned.

---

### EFA-027: The joint-coverage control can pass with zero gain from the band

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** STUDY
- **Component:** Ordinary survival-curve LTMLE, all reported parameters
- **Location:** `tests/studies/evidence/property_verdicts.py:919–925,967–975,3180–3194`, `tests/unit/test_method_evidence.py:2064–2080`, `tests/canonical/ltmle_survival/properties.csv:41–42`. [Theory properties](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/ordinary-survival-curve-longitudinal-tmle.md#theory-properties), lines 113–116, 168–183.

**What is wrong.** The rule says the control shows the band's wider critical value “does work on these laws”. Its control accepts `coverage.high < 1.0 - margins.alpha`. Its positive accepts containment in [.92, .98]. The rules overlap.

**Why it is wrong.** The same coverage record can satisfy both sides. Neither clause measures improvement over the other. This matters to the control's explanatory claim even with fully correct implementation of both marginal tests.

**Reproduction.** Run `python -B probes/F/evidence_laws.py "$SRC"`. The [transcript](external-follow-up-audit/runs/evidence/laws.jsonl) reports `CONTROL EXCEPTION simultaneous_coverage all_reported__pointwise_joint_control True True`. This is the equivalent check on the exact published endpoints:

```python
import csv, random
random.seed(417)
with open("tests/canonical/ltmle_survival/properties.csv") as f:
    for r in csv.DictReader(f):
        if r["cell"].startswith("all_reported__"):
            lo, hi = float(r["coverage_ci_lower"]), float(r["coverage_ci_upper"])
            print(r["role"], .92 <= lo <= hi <= .98, hi < .95)
```

Observed `control False True` and `positive True True`. A control meant to establish added benefit should lose that verdict when given the positive band's own outcomes. Copying the positive outcomes into both roles gives identical intervals [.92389, .93734] and zero gain, yet both clauses hold. This is an exact counterexample to the two decision rules, independent of file integrity checks.

**Impact.** The actual 9,600 paired fits at n = 2,000 show .93083 joint band coverage (MCSE .00259) versus .72292 for the pointwise control (MCSE .00457, 99% interval [.71099, .73462]). The observed improvement is clear. The control rule alone cannot guarantee it. The page already explains the shortfall from .95 and the switch to 10,000 Mammen multipliers. This finding concerns the control's ability to reject a zero gain.

**Suggested fix.** Require a positive lower bound on the paired coverage gain if claiming added coverage, or describe only the two separate coverage tests. Isolate the scale before attributing a gain solely to the critical value.

**Related.** The [previous deep review](codex-deep-review-findings.md#L948) covers the former Rademacher band's red cell. No previous ID for the overlapping control.

---

### EFA-028: The unweighted survival label quotes the weighted calibration failure

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** Held baseline treatment, five visits, iterated-mean survival, G14.survival and G15
- **Location:** `src/cleverly/_support_rows.py:2980–2986,5545–5555,5590–5599` (`"G14.survival"` receives `X13-finite-sample`), `tests/studies/evidence/support_dispositions.py:584–593` (`"interval_calibration/weighted_t5__correctly_specified"` mapped to `"G14.survival"`).

**What is wrong.** The unweighted row carries the weighted study's failed standard-error calibration numbers. The fixed-weight row only says “The fixed-weight cell reads a finite-sample shortfall.”

**Why it is wrong.** The [study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival.md#L187-L196) attributes the shortfall to the distribution tilted by 1 + W1 / 2. The treatment and time structure agree, but the estimands and evidence differ. The registered rules use [support limits](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#where-the-label-appears) as the place to read such caveats.

**Reproduction.** `python -B probes/D/reconcile.py LIB` reads the row inventory and matching artifact directly. Minimal deterministic form from the library root follows.

~~~python
import csv, random
from cleverly._support import registered_rows
random.seed(712)
for r in registered_rows():
    if r.id in ("G14.survival","G15"):
        print(r.id, r.key.weighting, r.limits)
with open("tests/canonical/point_survival/properties.csv") as f:
    for v in csv.DictReader(f):
        if v["cell"] in ("survival_t5__correctly_specified","weighted_t5__correctly_specified"):
            print(v["cell"],v["se_ratio_ci_lower"],v["se_ratio_ci_upper"],v["passed"])
~~~

Expected the weighted qualification only on G15. Observed G14.survival with weighting `none` and a stated SE ratio interval of 0.9807 to 1.0762, the weighted result at n=2,000 in 1,600 draws (failed, line 26). The unweighted interval at n=2,000 in 9,600 draws was 0.9774 to 1.0144 (passed, line 20). Both coverage limits and both efficiency-ratio limits also trace to line 26. See [support inventory](external-follow-up-audit/runs/D/grid_rows.jsonl#L273) and `tests/canonical/point_survival/properties.csv:20,26`.

**Impact.** Readers get precise limits for the wrong population in the unweighted report and only a vague warning on the fit affected. The issue is attribution. The evidence page correctly discloses the original failure.

**Suggested fix.** Assign the disposition and numeric limits to G15, then pin the match against cell identity and weighting.

**Related.** X182-F2 concerned names that did not resolve. Here the name resolves and the disposition points to the wrong row.

---

### EFA-029: The binary cross-fitted survival row quotes the three-arm efficiency failure

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** Cross-fitted survival with a held treatment, G17.survival and G17.three_arm
- **Location:** `tests/studies/evidence/support_dispositions.py:595–603` assigns `"interval_calibration/three_arm_t3__correctly_specified"` to `"G17.survival"`. At `src/cleverly/_support_rows.py:2987–2993,5611–5631` this row uses two arms over five visits and carries the limit “empirical efficiency ratio 1.0101 to 1.1085”.

**What is wrong.** The numerical caveat belongs to a different treatment design and time horizon. G17.three_arm carries only the generic shortfall note.

**Why it is wrong.** [Cross-fitted point-treatment survival, Theory properties and Limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/cross-fitted-point-treatment-survival.md#theory-properties) attributes the failed empirical efficiency criterion to the three-arm case. [Reading output](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#where-the-label-appears) directs readers to the fit's support limitations.

**Reproduction.** From the audit directory run the following deterministic comparison with SRC set to the library root. It reads the [recorded support inventory](external-follow-up-audit/runs/D/grid_rows.jsonl) and two committed positive cells, without refitting.

~~~python
import csv, json, os, random
from pathlib import Path
random.seed(712)
for line in Path("runs/D/grid_rows.jsonl").read_text(encoding="utf8").splitlines():
    key, row = json.loads(line)
    if key in ("G17.survival", "G17.three_arm"):
        print(key, row["cells"], row["limits"])
with (Path(os.environ["SRC"]) / "tests/canonical/point_survival_crossfit/properties.csv").open() as f:
    for row in csv.DictReader(f):
        if row["cell"] in ("three_arm_t3__correctly_specified", "survival_t5__correctly_specified"):
            print(row["cell"], row["efficiency_empirical_ci_lower"],
                  row["efficiency_empirical_ci_upper"], row["passed"])
~~~

Expected the failed interval only on the three-arm row. The inventory at lines 280–281 attaches it to the binary row. At n = 2,000, line 6 of the CSV reports [0.98157, 1.02073] over 9,600 draws for the binary case, passing. Line 9 reports [1.01012, 1.10849] over 1,600 draws for the three-arm case, failing. These are the study's recorded uncertainty limits. The mapping check has no sampling error.

**Impact.** Readers evaluating a binary comparison may discount it for a failure observed only in a three-arm analysis. The failure concerns efficiency and does not establish undercoverage.

**Suggested fix.** Move the cross-fitted disposition and numeric limits to G17.three_arm and check agreement with both treatment arity and target visit.

**Related.** EFA-028 affects a separate entry and the weighting dimension. Both belong to the existing X13 finite-sample investigation for the underlying statistical results. The misattributions are new.

---

### EFA-030: The inference reference says clustered ATT has never been measured with individual treatment

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Clustered average treatment effect among the treated (ATT)
- **Location:** [Arm leverage correction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L341-L342), `docs/technical-reference/inference.md:341–342`, says “No registered study measures it where the treatment varies within clusters”.

**What is wrong.** The library has measured that configuration. One primary comparison failed its standard-error criterion. Readers need the failure to understand why the interval remains experimental.

**Why it is wrong.** [Few-cluster point estimands, The X151 regeneration and Accuracy against known truth](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/few-cluster-point-estimands.md#the-x151-regeneration) reports the updated study. `tests/studies/few_cluster_point_estimands.py:1406–1418` selects stacked TMLE with estimated propensity, ATT and ten clusters. The unequal-share law in `tests/studies/few_cluster_point_laws.py:198–199,323–345` draws an independent uniform per row for treatment. The shared cluster variable does not force common treatment.

**Reproduction.** Run this deterministic evidence check from the pinned library root with Python. It reads committed records only.

~~~python
import csv, random
from pathlib import Path
random.seed(151)
root = Path("tests/canonical")
for file in ("summary.csv", "performance-tests.csv"):
    with (root / "few_cluster_point_estimands" / file).open() as f:
        row, = [r for r in csv.DictReader(f)
                if r["scenario"] == "point_estimands_unequal_share_j10"
                and r["implementation"] == "cleverly" and r["estimand"] == "att"]
    print(row["replicates"], row["coverage"], row["se_ratio"], row.get("se_calibrated"))
for line in (root / "sparse_arm_support/registered-report.txt").read_text().splitlines():
    if "cell=iid_equal100 est=att errors=" in line:
        print(line)
~~~

If the reference were accurate, there would be no matching measurement. Both CSVs at line 2 report 3,000 replicates, coverage .98067 (reported MCSE .00251) and SE ratio 1.77955 (99% interval [1.70959, 1.85041], allowed [.8, 1.2]). The calibration flag is false. A second study measured ATT under individual treatment with cluster IDs in `tests/studies/sparse_arm_support.py:376–390`. The registered report at line 111 gives .961 on 7,903 selected fits out of 8,000. Its eligibility mask differs from the public support label. This is descriptive evidence. The original study failed a mutation gate. The amended gate passed.

**Impact.** An analyst could mistake a measured excess in reported uncertainty for a complete absence of data. Neither study warrants a general upgrade to supported. The [independent review](external-follow-up-audit/reviews/X151.md) distinguishes the study gates from the [additional audit comparisons](external-follow-up-audit/R-primary-results.md).

**Suggested fix.** Keep the label experimental, state which designs were measured and where calibration failed, and distinguish that evidence from validation in the inference guide and F44.

**Related.** X151-F4 concerns calibration with few reweighted controls. This finding concerns a separate statement about what the studies measured. X151-F5 and F15–F18 retain their existing owners.

---

### EFA-031: The dose-response reference quotes the previous estimator's registered coverage

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** DoseResponseTMLE, support floor
- **Location:** `docs/technical-reference/dose-response.md:336–345`, [Support](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#L336-L345)

**What is wrong.** The reference introduces a historical pilot and then
says “The registered run repeats both readings.” Its registered numbers
match the previous estimator and label exactly to the printed precision.
The distinction between the pilot and registered run is explicit. The
change of registered run is left implicit. A historical reading of the paragraph is possible, but the linked [method-evidence page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/dose-response.md#L17-L24) dates the regenerated run to d04af48c.

**Why it is wrong.** [The committed split by floor](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/dose_response/pair-support.csv#L27-L34)
has different denominators and coverage. The reference reports 3 of 4,000
stratified fits below the floor. The current file has zero. The tail cell's
ordering across the floor has also changed.

**Reproduction.** At the pin, read the committed records without running
the study. Include the second revision where its history is available.

~~~bash
for rev in e42b72ba6b8aea7dde178f4c02ab8eb85654a62e 192fddd68bc3192288f54f3862ec18a55142707a; do
    git show "$rev":tests/canonical/dose_response/pair-support.csv |
        grep -E '^tail,|^strata,.*0[.]25.*V=1'
done
~~~

| Pair and group | Reference and 192fddd6, count and coverage | Pin, count and coverage |
| --- | --- | --- |
| (1,0.25), V=1, above floor | 3,997, 0.921 | 4,000, 0.927 |
| (0.5,0.4), tail, above floor | 3,350, 0.922 | 2,354, 0.937 |
| (0.5,0.4), tail, below floor | 650, 0.948 | 1,646, 0.933 |

Counts in the historical column come from its CSV. The discrepancy is
which records the text describes. The [current evidence page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/dose-response.md#L77) independently prints .9273 for the stratified pair. No difference in underlying performance
is inferred from the rounded figures.

**Impact.** A reader checking the current label can attribute the previous
floor's tail split to the new one and overstate how often fits qualify.

**Suggested fix.** Date the previous run and link the current split, or
replace the registered figures with the current CSV counts and rates.

**Related.** X158-F6. This documentation issue is separate from the
pending statistical regression check.

---

### EFA-032: The dose interval’s support reason denies any measurement below the floor

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** DoseResponseTMLE, below-floor intervals
- **Location:** `src/cleverly/_inference_status.py:1604–1633` says “where no registered study measures the interval”. The estimate receives this reason via `src/cleverly/estimators/dose_response.py:1327–1340,2011–2039`.

**What is wrong.** The below-floor interval is shown, marked experimental and described as unmeasured. The registered study reports coverage separately for such intervals. Its subgroup results are descriptive.

**Why it is wrong.** [Dose-response, Support](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#L319-L333) explains the effective size and window tests and the completed acceptance study at 60. The status record’s longer reason still calls the floor provisional pending that study. The [registered split](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/dose_response.py#L517-L544) groups observations by their actual below-floor flags and evaluates interval hits. The designed tail scenario need not fall below the floor in expectation for those observations to exist.

**Reproduction.** From the library root, this deterministic check reads the support constructor and recorded measurements. The matched above-floor call controls for unconditional labelling.

~~~python
import csv, random
from cleverly._support import Support
from cleverly.estimators.dose_response import _pair_support
random.seed(158)
base = Support("supported", "control", ("dose-response",))
for low in (False, True):
    value = _pair_support(base, low)
    print(low, value.label, value.reason)
with open("tests/canonical/dose_response/pair-support.csv") as f:
    for row in csv.DictReader(f):
        if row["scenario"] == "tail":
            print(row["below_floor"], row["replicates"], row["coverage"])
~~~

The false branch returns the supplied control unchanged. The true branch attaches the quoted reason and experimental label. [Lines 33–34](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/dose_response/pair-support.csv#L33-L34) show 2,354 above-floor fits and 1,646 below. Below-floor coverage was .93317 with a reported 99% interval [.91572, .94806]. The claim of no measurement would require zero recorded observations. This discrepancy follows directly from the code and artifacts. No fresh draws or calibration claim are involved.

**Impact.** Users investigating a warning can miss an empirical reading of interval performance. The subgroup supplies no general guarantee and the experimental label remains appropriate.

**Suggested fix.** Explain that the study reports some below-floor intervals descriptively and cannot establish reliable coverage there, and update the acceptance history in the same status record.

**Related.** EFA-031 concerns a different statement in the reference. X158-F6 and X158-F7 concern estimator behavior and eligibility.

---

### EFA-039: Both learned third-arm point rows cite only a deliberately wrong probability control

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** Five-visit, three-arm longitudinal TMLE and SDR, known censoring
- **Location:** `src/cleverly/_support_rows.py:7241–7244,7451–7503` (`"categorical_probability_necessity/third_arm__k5__binary_complement"`, `frozenset({"point"})`).

**What is wrong.** The rows for learned treatment and known censoring cite only the deliberately misspecified binary-complement control. The note limits the claim to a bias check and explicitly excludes intervals. It does not say that the cited check succeeds by detecting bias in the wrong estimator.

**Why it is wrong.** At lines 2–3 of both `tests/canonical/long_horizon_categorical_ltmle/properties.csv` and `tests/canonical/long_horizon_sdr/properties.csv`, the assigned-probability positive and the binary-complement control have distinct roles. The control uses a known oracle behind a learner interface. Its fit stores class labels. The mutation replaces the middle arm probability with one minus the top arm probability at the designated nodes (`tests/studies/long_horizon_common.py:356–411`). The control passes by detecting bias, with intervals of -0.00520 to -0.00501 for LTMLE and -0.01413 to -0.01358 for SDR. The positive supplies both mechanisms (`tests/long_horizon_design.py:822–829,1128–1155,1243–1257`, `tests/studies/long_horizon_common.py:475–503`). The learned-mechanism diagnostic instead learns both treatment and censoring (`tests/studies/long_horizon_properties.py:404–411,576–594`). The support-loss diagnostics use a known oracle through the learner interface (lines 586–600). The support contract requires licensing cells (`_support_rows.py:3–6` and `_support.py:2965–2969`). See the [two control links](external-follow-up-audit/runs/D-3/cases.md#L566-L567). None of these supplies the missing positive for an ordinary treatment learner and known censoring.

**Reproduction.** `python -B probes/D/point_scope.py "$LIB"`, last two classifier cases. The second status is supplied manually.

~~~python
from cleverly._support import support_for
from tests.studies.support_cases import CASES, classification
for c in CASES:
    if c.row in ("G46.tmle.categorical_k5_learned", "G46.sdr.sdr_categorical_k5_learned"):
        for status in ("influence_curve", "constant_node_plugin"):
            print(c.row, status, support_for(classification(c), status))
~~~

Expected experimental for both statuses absent a matching positive. Observed experimental for influence-curve inference and supported for the forced point-only status on both rows (`runs/evidence/point-scope.jsonl`, final eight lines). No public fit returning the latter status was established. There is no demonstrated Wald overclaim.

**Impact.** Readers checking why these rows have point support can mistake successful detection of a bad probability rule for evidence of accuracy with a fitted treatment learner.

**Suggested fix.** Retain the necessity control as a negative test. Require a matching positive before licensing the learned-treatment point row, or mark it experimental.

**Related.** EFA-040 also concerns provenance. Here the cell exists and has the wrong role.

---

### EFA-040: G30's secondary study citation names a different targeting algorithm

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** Held binary treatment, in-sample iterative hazard targeting
- **Location:** `src/cleverly/_support_rows.py:5652–5669` (`[hazard, curve]`, `cells=["survival_t5"]`), `src/cleverly/_support.py:3502–3511` (`row.evidence`), `tests/studies/support_cases.py:1808` (`"survival_t5_per_horizon"`).

**What is wrong.** G30.survival lists two studies. The first has a matching survival case. The unweighted one-fold iterative case specified for the second has no corresponding committed property cell. The broader stem now resolves to G31's one-step fit.

**Why it is wrong.** The curve adapter selects iterative targeting only with the `_per_horizon` suffix (`tests/studies/point_survival_curve_properties.py:123–137,304–319`). The declaration uses the bare survival stem for one-step fits and retains separate weighted and clustered per-horizon cases (`tests/studies/canonical_point_survival_curve.py:86–91,118–145`). Neither of those cases nor the separate cross-fit study measures this row. The calibration result in `tests/canonical/point_survival_curve/properties.csv:14` belongs to the bare stem.

**Reproduction.** `python -B probes/D/reconcile.py "$LIB"` with the retained D and D-2 files. A direct check from the library root follows.

~~~python
import csv
from cleverly._support_rows import LONGITUDINAL_ROWS
r = next(r for r in LONGITUDINAL_ROWS if r.id == "G30.survival")
print(dict(r.key.options)["targeting"], r.evidence, r.cells)
with open("tests/canonical/point_survival_curve/properties.csv") as f:
    cells = [x["cell"] for x in csv.DictReader(f) if x["role"] == "positive"]
for stem in ("survival_t5_per_horizon", "survival_t5"):
    print(stem, [c for c in cells if c.startswith(stem + "__")])
~~~

Expected each study to identify a matching case. Observed the first study resolving, the second unresolved and the first study's separate band link intact (`runs/D-3/cases.md:385–387`). The bare stem has positive cells and the per-horizon stem has none.

**Impact.** An analyst tracing G30 can count an extra simulation of iterative targeting. The first study still supports the row.

**Suggested fix.** Drop the secondary citation and its stale case or link a matching unweighted per-horizon measurement. Check targeting when resolving stems.

**Related.** The [original X182-F2](library-audit-2026-12-06/findings/X182-F2.md) explicitly identified this citation. Its fix is incomplete. A stem matching any listed study passes `tests/unit/test_support_row_citations.py:41–61` even when the targeting method differs in the other study. The primary iterative hazard calibration and band both passed at n=2,000 over 9,600 draws (`tests/canonical/point_survival_hazard/properties.csv:7,17`). See the [matched and unmatched sources](external-follow-up-audit/runs/D-3/cases.md#L385-L387).

---

### EFA-042: Lower-level contrast functions upgrade unmeasured mediation quantities to supported

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** MED
- **Component:** `cleverly.inference.results.smooth_contrast` and `ratio_contrast`
- **Location:** `src/cleverly/inference/results.py:79,86,891,1654` calls `combine_support` for derived quantities. At `src/cleverly/_support.py:294–311` the loop considers only records with `record.row is not None`.

**What is wrong.** The general functions can return a supported interval for the
same natural ratio, odds ratio or mediated proportion that the result methods
mark experimental. Supported mediation blocks have no row identifier. The generic
check finds no row to challenge the derived quantity and returns the input support.
The [result methods](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/mediation.py#L514-L607)
explicitly downgrade unmeasured quantities.

**Why it is wrong.** [Learners and the support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/mediation.md#L380-L391)
requires evidence for derived quantities. The [inference reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L638-L644)
names the shared smooth function, and both functions appear in their module’s
`__all__`. However, the [API guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/index.md#L7-L9) defines
the supported public API by the [object index](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/object-index.rst#L348-L356).
Neither function appears there. This limits the finding to an inconsistency
exposed by direct lower-level calls.

**Reproduction.** Run `python -I reviews/R-mediation.py`. The following excerpt
uses the same seed, fit and block pair.

~~~python
import numpy as np
import pandas as pd
import cleverly as c
from sklearn.linear_model import LinearRegression, LogisticRegression

rng = np.random.default_rng(819)
w = rng.binomial(1, .5, 2000)
a = rng.binomial(1, .45 + .1*w)
m = rng.binomial(1, .25 + .35*a + .1*w)
y = rng.binomial(1, .15 + .1*a + .35*m + .1*w)
study = c.CausalStudy(pd.DataFrame(dict(W=w, A=a, M=m, Y=y)),
    design=c.MediatedTreatment(outcome="Y", treatment="A",
                               mediators=("M",), adjustment=("W",)))
def fit(target):
    return study.estimate(target(scale="ratio"), random_state=819,
        outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
        pseudo_learner=LinearRegression())

from cleverly.inference.results import ratio_contrast, smooth_contrast
r = fit(c.NaturalMediation)
x, z = "ey_med[a=1,m=1]", "ey_med[a=1,m=0]"
div = lambda p: p[0] / p[1]
grad = lambda p: np.array([1/p[1], -p[0]/p[1]**2])
for e in [r["nie_rr"], r.ratio(x, z),
          r.contrast(div, [x, z], scale="ratio", gradient=grad),
          ratio_contrast(r.estimates, x, z, n=r.n, name="rebuilt"),
          smooth_contrast(r.estimates, div, [x, z], n=r.n,
                          scale="ratio", gradient=grad)]:
    print(e.psi, e.ci, e.support.label)
~~~

Expected five experimental labels. The [review](external-follow-up-audit/runs/R-policy/medreview.jsonl)
returned three experimental and then two supported, all at 1.297155
(1.224379–1.374256). Maximum absolute difference from the native log influence
curve was below 9e-16. The smooth helper preserved the experimental label for
an identity map of `nie_rr`. The [historical comparison](external-follow-up-audit/runs/R-policy/derived.jsonl)
also found the upgrade for an incremental risk ratio, interventional odds ratio,
mediated proportion and squared direct effect. The measured interventional risk
ratio with Z remained supported through both routes.

**Impact.** An analyst calling the functions directly can attach an unearned
study claim to a derived estimate. The indexed natural ratio and general
`MediationResult.contrast()` gave the expected experimental labels.

**Suggested fix.** Carry the scope of derived evidence into the shared functions
and default to experimental when it is missing. Retain explicit licenses for
measured ratios.

**Related.** X162-F1, EFA-041. This path depends on the row identifier and applies
even with Z.

---

### EFA-043: The survival reference points to unavailable contrast helpers

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Switched variance in continuous-time survival
- **Location:** `docs/technical-reference/continuous-time-survival.md:352–356`, “The switched variance”, names `cleverly.inference.smooth_contrast` and `ratio_contrast`. See `src/cleverly/inference/__init__.py:1–49` and `src/cleverly/inference/results.py:79,86`.

**What is wrong.** Neither function is available on `cleverly.inference`.
Both are available one module deeper, on `cleverly.inference.results`.

**Why it is wrong.** [The switched variance](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L352-L356)
describes a refusal that explains how to handle the variance matrix. Someone
following the given path cannot reach the refusal. The [inference reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L642)
gives the correct path for `smooth_contrast`.

**Reproduction.** Run `python -I probes/A/contrast_path.py` for the
[deterministic lookup](external-follow-up-audit/probes/A/contrast_path.py). No data or random draws enter.

~~~python
import cleverly.inference as parent
from cleverly.inference import results
for key in ("smooth_contrast", "ratio_contrast", "make_estimate", "absent_probe_control"):
    print(key, callable(getattr(parent, key, None)), callable(getattr(results, key, None)))
~~~

Expected callable helpers on the documented parent. [Observed](external-follow-up-audit/runs/R-policy/imports.jsonl)
`False True` for both, `True True` for the available control and `False False`
for the invented name.

**Impact.** A reader trying to verify the restriction encounters a name lookup
failure before the variance check. This probe makes no claim about switched
variance arithmetic.

**Suggested fix.** Direct users to `ContinuousSurvivalResult.contrast()` and
`.ratio()`. If naming the lower-level functions, use their full submodule path
and identify their API status.

**Related.** EFA-042 concerns the behavior of those functions on other inputs.

---

### EFA-045: Duplicating a leverage-corrected family narrows the direct helper's band

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** `cleverly.inference.multiplier.median_bands` without replicate weights
- **Location:** `src/cleverly/inference/multiplier.py:1686–1703` uses `_band_std_error(estimate)` at line 1693 where the single-family call at line 937 uses `_critical_std_error(estimate)`.

**What is wrong.** With the fitted cluster codes and the same multiplier seed, each copy of one family gives a smaller critical value in the repeated helper than in the fitted band or the indexed single-family function. Both direct bands read experimental. The repeated helper cancels almost all the leverage widening in this example.

**Why it is wrong.** The [repeated-band rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1429-L1435) takes the median of per-split critical values using one seed. [The clustered regression test](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_inference.py#L1092-L1102) explicitly requires equality for duplicate inputs. Separately, [the leverage test](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_arm_leverage.py#L1208-L1229) requires the critical value to stay unchanged when the variance correction is applied.

The correction multiplies variance by m without changing the curve (`src/cleverly/inference/influence.py:3088–3098`). The [critical-value rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/inference/multiplier.py#L1295-L1315) says “the critical value is the uncorrected fit's”. Both paths use the corrected standard error for endpoints (lines 1551–1554). For the same absolute multiplier numerator U and uncorrected SE s, the single path maximizes U/s across members. The repeated path maximizes U/(s√m) (lines 781–798, 1691–1700). Here every m exceeds one, so the second maximum cannot be larger. The empirical quantile and its common floor preserve this ordering. The difference comes before taking the median of two equal values.

**Reproduction.** From this audit directory with the pinned library installed, run `python -B reviews/band-repeat.py` with the library checkout root on `PYTHONPATH`. The first check uses the following fixed inputs.

~~~python
from dataclasses import replace
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression as LR
from cleverly.estimators import TMLE
from cleverly.inference.multiplier import median_bands, simultaneous_bands

rng = np.random.default_rng(149)
c = np.repeat(np.arange(60), 40)
w = rng.normal(size=len(c))
a = rng.binomial(1, expit(.4*w))
y = rng.binomial(1, expit(2.5*rng.normal(size=60)[c] + .5*a + .2*w))
fit = TMLE(outcome_learner=LR(), treatment_learner=LR(), estimands=["ey", "ate"],
           random_state=0, n_multiplier=10000, multiplier_kind="mammen").fit(
    pd.DataFrame(dict(W=w, A=a, Y=y, cl=c)), outcome="Y", treatment="A",
    covariates=["W"], id="cl").single()
fam = {k: fit.estimates[k] for k in fit.simultaneous.bands}
plain = {k: replace(e, variance=e.variance/e.leverage.multiplier, leverage=None)
         for k, e in fam.items()}
for d in (fam, plain):
    one = simultaneous_bands(d, cluster=c, random_state=0)
    two = median_bands([d, d], d, cluster=c, random_state=0)
    print(one.critical_value, two.draw_critical_values, one.bands["ate"], two.bands["ate"])
~~~

[Observed](external-follow-up-audit/runs/R-verify/repeat-band.jsonl) lines 1–3, with agreement expected within relative tolerance 1e−12.

| Family | Single critical value | Each duplicate and median | ATE band, single | ATE band, repeated |
| --- | ---: | ---: | --- | --- |
| As fitted, factors 1.07583–1.07652 | 2.2841219753813253 | 2.201462496962051 | [0.036764, 0.146078] | [0.038758, 0.144124] |
| Control removing only the leverage correction | 2.284121975381325 | 2.284121975381325 | [0.038759, 0.144123] | [0.038759, 0.144123] |

**Impact.** An analyst calling the helper directly can obtain tighter limits from duplicate inputs. This is a constructed identity check on a single fit. The [technical reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1381-L1386) discusses direct calls to both functions and `median_bands` appears in the module's `__all__` at line 376. The [API definition](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/index.md#L7-L9) limits the supported public API to the [object index](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/object-index.rst#L348-L356), which lists `simultaneous_bands` alone of the two. The indexed function agrees with the fit. Ordinary repeated point fits omit or refuse the band. Repeated projections skip arm leverage and learned-rule fits use the single-family path (`src/cleverly/estimators/tmle.py:4879–4896,4911–4928,5131–5167`). No evidence here establishes undercoverage or a wrong fitted band.

**Suggested fix.** Use the single-family critical-value SE rule for each non-replicate draw and add a leverage-corrected family to the duplicate-input test.

Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Both checks use the [reviewed script](external-follow-up-audit/reviews/band-repeat.py), [GCP output](external-follow-up-audit/runs/R-verify/repeat-band.jsonl) and [execution record](external-follow-up-audit/runs/R-verify/repeat-band.time). These are deterministic comparisons on two fixed datasets. The 10,000 draws are the band's internal calculation. Neither check estimates sampling coverage or has a coverage MCSE.

**Related.** [X149-F1](library-audit-2026-12-06/findings/X149-F1.md) remains fixed. Both functions refused absent codes, 30 codes and one code per row in the [original check](external-follow-up-audit/runs/evidence/bands-only.jsonl). This is a new interaction with the correction associated with X151-F5. X150-F3 concerned the timing of a refusal.

---

### EFA-046: The repeated-band helper labels an unmeasured G44 t band supported

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** `cleverly.inference.multiplier.median_bands` with `band_reference="t"`
- **Location:** `src/cleverly/inference/multiplier.py:1704–1716` passes `support=combine_support([estimate.support for _, estimate in items])`. The t-band constructor keeps it at lines 1208–1226.

**What is wrong.** Rebuilding the G44 longitudinal fit's repeated t band from its actual splits reproduces every endpoint and split critical value. The fit reports experimental. The direct helper reports supported and cites `longitudinal-repeated-crossfit`, even though that study measures a different reference distribution.

**Why it is wrong.** [The t reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1488-L1492) explicitly includes `median_bands` and says a repeated t band “reads `experimental` on every row”. The [evidence limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/band-t-reference.md#L273-L279) exclude repeated fits. G44's [band mapping](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L9424) names the default `d_ltmle` band. The [registered cell](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/longitudinal_repeated_crossfit/properties.csv#L59-L60) measured that band at n = 8,000. The [law D study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/longitudinal_repeated_crossfit.py#L338-L360) uses the defaults, including the normal reference (`src/cleverly/inference/multiplier.py:406–409`). The label check below uses the library's smaller [unit fixture](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_longitudinal_repeats.py#L1275-L1285) and compares two reports on that same fit. The reference exclusion holds at every n.

The helper combines only pointwise statuses. [Matching records survive](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L253-L260) without any check of the band configuration. By contrast, the [longitudinal engine](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L10986-L11021) replaces that provisional status after checking options, draw count and fit shape. The [band rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L4784-L4815) explicitly rejects support for repeated t bands.

**Reproduction.** With the pinned checkout root on `PYTHONPATH`, run `python -B reviews/band-repeat.py` from this audit directory. The second check uses three actual cross-fitting splits.

~~~python
from tests.unit._longitudinal_repeats_support import frame, ltmle
from cleverly.inference.multiplier import median_bands

fit = ltmle(frame(n=2000, seed=4601), repeats=3, random_state=11, simultaneous=True,
            multiplier_kind="mammen", band_scale="logit", band_reference="t",
            n_multiplier=10000)
b = fit.simultaneous
fam = {k: fit.estimates[k] for k in b.bands}
rebuilt = median_bands([r.estimates for r in fit.repeats], fam,
    random_state=fit.config.multiplier_seed, cluster=fit.data.cluster,
    alpha=b.alpha, n_replicates=b.n_replicates, kind=b.kind,
    band_scale=b.band_scale, band_reference=b.reference)
print({(e.support.row, e.support.label) for e in fam.values()})
print(b.bands == rebuilt.bands, b.draw_critical_values == rebuilt.draw_critical_values)
print(b.support, rebuilt.support)
~~~

[Observed](external-follow-up-audit/runs/R-verify/repeat-band.jsonl) lines 4–7. All five members were supported on `G44.law_d.tmle`. Both equality checks returned `True`. Expected both band labels to be experimental. The engine control said “No band-t-reference cell measures a repeated t band.” The helper returned `supported` and “Row G44.law_d.tmle covers this configuration.”

**Impact.** A direct caller can mistake pointwise evidence for joint calibration. The [reference describes calling the helper](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1381-L1386), but the [supported API definition](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/index.md#L7-L9) excludes objects missing from the index. Indexed [LTMLE](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/object-index.rst#L134) reaches G44 and reports the correct experimental label. A study retaining all members returns that band, and a narrowed family is explicitly experimental (`src/cleverly/study.py:4402–4409,4430–4440`). The indexed [single-family function](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/object-index.rst#L349-L355) has no per-split input. Its normal, t and replicate paths use the unclassified default (`src/cleverly/inference/multiplier.py:478,938–984,1092–1125,1208`, `src/cleverly/_support.py:215–218`), which reads experimental. I found no indexed path to this false label. The S3 rating reflects this limited exposure, consistent with EFA-042. The comparison establishes a label error alone.

**Suggested fix.** Return unclassified support from the standalone helper until a fit checks the joint band's options, draw count and shape.

Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Both checks use the [reviewed script](external-follow-up-audit/reviews/band-repeat.py), [GCP output](external-follow-up-audit/runs/R-verify/repeat-band.jsonl) and [execution record](external-follow-up-audit/runs/R-verify/repeat-band.time). These are deterministic comparisons on two fixed datasets. The 10,000 draws are the band's internal calculation. Neither check estimates sampling coverage or has a coverage MCSE.

**Related.** EFA-042 is a similar exposure through non-indexed contrast functions. X149-F1 and EFA-045 concern different checks. This check uses actual cross-fitting splits and is independent of leverage correction.

---

### EFA-047: The C-TMLE cost guide counts the reference level as a search column

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** DOCS
- **Component:** Collaborative TMLE, estimating the greedy search size before a fit.
- **Location:** [The search's cost](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/collaborative-tmle.md#the-searchs-cost), lines 110–115, says “a categorical covariate contributes one column per level”. In `src/cleverly/data/causal_data.py:3353–3359` the encoder uses `dropped, kept = levels[0], levels[1:]`. The selector takes `p = len(names)` from the encoded mechanism adjustment in `src/cleverly/estimators/ctmle.py:3514–3515`.

**What is wrong.** Applying the stated counting rule to the archived 100-covariate example gives 365 columns and 1,669,875 planned greedy treatment fits. The actual planner uses 355 columns and 1,579,750. The guide's worked total agrees with the planner, but the explanation of how to count the columns does not.

**Why it is wrong.** One level per categorical is the reference. For mechanism adjustment on all columns, add the numeric count to the sum of the numbers of retained indicators. The guide's own triangular count then gives the search cost. The empty set needs no treatment fit.

**Reproduction.** [Run the seed-1 pair](external-follow-up-audit/briefs/R-search-warning.md) on the audit pin. Compare `all_levels_width` with `reference_dropped_width` in the [greedy record](external-follow-up-audit/runs/R-search-warning/greedy.jsonl). Read the counts before the first learner. The [ordered comparison](external-follow-up-audit/runs/R-search-warning/ordered.jsonl) changes only the strategy. Neither probe needs to finish the search.

The [seed-1 harness](external-follow-up-audit/probes/R/search_warning.py) recorded 90 numeric columns and ten categorical columns with 5 to 50 levels in increments of five. This extracts the discrepancy from those counts and the planner's candidate row. The measured 1,579,775 total also includes 25 outcome fits.

```python
levels = range(5, 51, 5)
for width in (90 + sum(levels), 90 + sum(k - 1 for k in levels)):
    print(width, 25 * width * (width + 1) // 2)
# Guide rule     365 1669875
# Encoded plan   355 1579750
```

```bash
REV=0390efa74a0c731b1832f2aefd92ae5638c79467
bash briefs/short.sh rsearch-pair "$REV" both
```

**Impact.** A reader predicting the cost of a combination of text and numeric columns can budget for substantially more work or expect the search warning below its actual threshold. With 46 two-level categorical inputs and the documented fold multiplier of 25, the written rule gives 92 × 93 × 25 / 2 = 106,950. Reference coding gives 46 × 47 × 25 / 2 = 27,025. These are arithmetic examples on opposite sides of the 100,000-fit warning threshold. Neither is a measured runtime.

**Suggested fix.** State that each categorical input contributes its observed level count minus one and work the reduction through the 355-column example.

**Related.** [X153-F2](library-audit-2026-12-06/findings/X153-F2.md) addressed advance cost disclosure. The remaining discrepancy concerns predicting the encoded width from the guide.

---

### EFA-049: A pooled CV-TMLE result cites a study that targets separately within each fold

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** Binary outcome, cross-fitted point TMLE with fold evaluation, T03.binary
- **Location:** `src/cleverly/_support_rows.py:376–390` adds `"fold-targeted-cvtmle"` to the evidence. `src/cleverly/_support.py:2031–2051,3502–3511` separates the two schemes and returns the row's citations.

**What is wrong.** The second source listed for T03.binary cannot substantiate the pooled update. The registry comment says that study also measured the fold-evaluated fit as its other leg. Both implementations in its binary comparison performed a targeting update inside each validation fold.

**Why it is wrong.** [The pooled study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/fold-evaluated-point-treatment-cv-tmle.md#L3-L14) uses one fluctuation and averages the resulting fold estimates. [The second study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/fold-targeted-point-treatment-cv-tmle.md#L3-L20) tests T04 against zEpid. Fold evaluation is common to both constructions. The fitted updates differ.

**Reproduction.** At the library pin compare the two cases at `tests/studies/support_cases.py:508–527`. Both reference line 181 of `fold_targeted_cvtmle.py`. Only the T04 case supplies `targeting_scheme="fold"`. The default is pooled (`src/cleverly/estimators/tmle.py:1797`). Inspect the registered implementation and its positive property runs with

```bash
git grep -n 'targeting_scheme=' -- tests/studies/fold_targeted_cvtmle*.py
head -3 tests/canonical/zepid_cvtmle/summary.csv
head -3 tests/canonical/cvtmle_fold/summary.csv
```

**Observed and expected.** The first command finds the fold setting on the primary fit and both property entry points. Even the pooled negative control disables fold evaluation (`tests/studies/cvtmle_properties.py:88–99`). The second source reports binary ATE coverage .958125 for the fold-targeted fit and .9575 for zEpid. The separate pooled study gives .9525. These are recorded results for 1,600 replicates each. The [name match](external-follow-up-audit/runs/D-2/links.jsonl) succeeds because both studies use the scenario name `binary`. Only the pooled study should appear on T03.binary.

**Impact.** A reader can mistake the comparison with zEpid for independent validation of the pooled targeting update. The first citation still covers the construction. This is a provenance defect with no demonstrated error in the estimates.

**Suggested fix.** Remove the secondary citation and the mismatched case. Check both targeting and evaluation settings against the registered fits. Retain the T04 comparison.

**Related.** [X182-F2](library-audit-2026-12-06/findings/X182-F2.md), incomplete citation fix. Changing the stem resolved the name lookup. EFA-040 concerns a different survival study.

---

### EFA-050: A supported SNMM interval directs GLM users to an unavailable learner check

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** LONG
- **Component:** StructuralNestedMean, interval support reason and nuisance assessment
- **Location:** `src/cleverly/_support.py:1550–1555,3502–3511`, `src/cleverly/assessment.py:680–716`, `src/cleverly/longitudinal/structural.py:967–971`.

**What is wrong.** The interval tells users that their learner fits must converge fast enough and says “check them with result.assess().” For a structural model with ordinary GLMs the assessment has no held-out nuisance report. It redirects to an empty learner record and a count of constant classifications. Neither shows whether the outcome regressions predict well.

**Why it is wrong.** The [general guidance](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/nuisance-learners.md#L653-L658) repeats that instruction. The [method reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/structural-dynamic-effects.md#L562-L570) accurately documents the redirect. The inconsistency is in the guidance on the interval itself. Predictive checks can reveal problems but cannot certify a convergence rate.

**Reproduction.** On the [fixed balanced panel](external-follow-up-audit/briefs/R-sn-assess.md) with 2,000 observations, fit two treatment nodes with five folds and seed 165404. From the audit checkout at `cfe7b784d25767c2b1d0fadeb103c307d7453608` run `python -B reviews/X165-assess.py` with the pinned library. Compare

```python
result.estimates["blip[A2:1:A1]"].support.reason
result.assess().validation["nuisance_models"]
result.structural_diagnostics.learner_diagnostics
result.structural_diagnostics.n_constant_fits
```

**Observed and expected.** [Records 2–5](external-follow-up-audit/runs/R-sn-assess/assess.jsonl#L2-L5) show the supported G42.two_nodes prompt, an explicit `unavailable` result, zero learner records and zero constant fits. Treatment predictions remain available. The wrapped learner produced ten inner risk records under the same split. The [LTMLE control](external-follow-up-audit/runs/R-sn-assess/assess.jsonl#L10-L13) returned actual held-out losses. All five controls passed. The prompt should name the structural checks and explain which learner checks remain with the analyst.

**Impact.** An analyst following the instruction cannot assess the outcome GLMs there. The assessment explicitly records the omission. It makes no false success claim.

**Suggested fix.** Use a structural-specific rate caveat and align the nuisance guide. Explain the limited diagnostics for plain GLMs and distinguish inner learner risks from an outer validation report.

**Related.** EFA-048 concerns sparse coverage. This interface discrepancy also occurs with balanced treatment histories.

---

### EFA-051: D08 lists a bias control and diagnostic as passing evidence for missing outcomes

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** DR-TMLE with randomized treatment, known mechanism and missing outcome
- **Location:** `src/cleverly/_support_rows.py:2199–2206` lists `cells=["binary_mar_randomized", "mar_q_wrong_pi_slow"]`. The [row definition](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L2955-L2969) describes these as licensing cells or truth rows.

**What is wrong.** The two studies appear together as evidence for a supported fit. Only the first has a positive pass for this case. In the second study, successful detection of arm bias is the intended result, and the ATE has no pass criterion.

**Why it is wrong.** The guide says a study [checked a similar setup and passed](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L230-L243). Both studies concern the right missingness setting. The second is useful evidence of limitations, but the [declared roles](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/drtmle_one_wrong_properties.py#L10-L29) preclude counting it as a second licensing study. The distinction matters when assessing robustness to a misspecified outcome learner.

**Reproduction.** At the pinned commit read the paired ATE cases at `tests/studies/support_cases.py:1170–1193` and run these deterministic selections.

```bash
git grep -n 'binary_mar_randomized' -- tests/canonical/drtmle_mar/performance-tests.csv
git grep -n 'mar_q_wrong_pi_slow' -- tests/canonical/drtmle_one_wrong/properties.csv
```

**Observed and expected.** The first study passes on the package ATE and both arm means at n=2,000 with 800 replicates. The second yields two control rows and a diagnostic at n=4,000 with 1,000 replicates. No matching positive property or truth row appears. See the [artifact comparison](external-follow-up-audit/reviews/D-missing-citations.md). These are role checks on archived records. No new coverage test was conducted.

**Impact.** The first citation still supports D08. A user can mistake the second for positive validation when an outcome model is wrong and the response model converges slowly.

**Suggested fix.** Keep the positive citation and describe the other study separately with its control and diagnostic roles.

**Related.** X182-F2 concerned missing study cells. Here the cited cells exist, but their roles differ.

---

### EFA-052: A binary missing-outcome result inherits the wrong three-arm coverage figure

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** Composite missing-data DR-TMLE, D10.outcome and D10.three_arm
- **Location:** `tests/studies/evidence/support_dispositions.py:501–509` assigns the high-arm result to `"D10.outcome"`. `src/cleverly/_support_rows.py:2956–2958` gives it `"coverage 0.9225"`.

**What is wrong.** The quoted limit belongs to a study of three arms with missing treatment and outcome. Users get it on the binary outcome-missingness row, and the recorded coverage differs from the registered value.

**Why it is wrong.** The [registry](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L2221-L2246) distinguishes these cases. Its [lookup by row ID](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L3440-L3464) attaches the numbers to the binary row. The three-arm row carries a qualitative warning. The [published failure table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/red-cells.md#L207) names the high arm and reports .9263.

**Reproduction.** On the pinned source compare the exact mapping with the archived measurement.

```bash
git grep -n 'composite-high-arm' -- src/cleverly/_support_rows.py tests/studies/evidence/support_dispositions.py
git show HEAD:tests/canonical/drtmle_composite/performance-tests.csv | sed -n '1p;15p'
```

**Observed and expected.** The [failed high-arm row](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/drtmle_composite/performance-tests.csv#L15) reports 741/800 (.92625), versus 738/800 implied by the displayed figure. Its 99% lower limit .89919 falls below .90. The failure stands. The difference in counts cannot be explained by display rounding. The expected location is D10.three_arm. See the [source and artifact comparison](external-follow-up-audit/reviews/D-missing-citations.md).

**Impact.** A reader of the binary fit sees an inapplicable quantitative warning. The reader with the affected three-arm fit gets a general warning without the corresponding numbers. This check establishes a reporting error only.

**Suggested fix.** Key the disposition and numerical limit to the measured scenario and arm, keep the failure visible and check the displayed numbers against that artifact.

**Related.** X182-F2 concerned missing study cells. Here the measurement exists and appears on the wrong row. See also EFA-060.

---

### EFA-053: The DR-TMLE results table disagrees with the measurements it cites

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Evidence for DR-TMLE with one inconsistent nuisance
- **Location:** [Result](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/dr-tmle-one-inconsistent-nuisance.md#L106-L119) reports “SE ratio 1.1908” for the cross-fitted conservative case. [Measured values](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/dr-tmle-one-inconsistent-nuisance.md#L138-L166) reports 1.1822.

**What is wrong.** The page says the second table checks the numbers in the first against committed results. The two tables give different coverage and standard error diagnostics for the same studies.

**Why it is wrong.** The committed [property cells](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/drtmle_one_wrong/properties.csv) agree with the detailed table, including the [arm-0 value](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/dr-tmle-one-inconsistent-nuisance.md#L186). Rounding at the printed precision cannot reconcile these differences. This compares the same archived draws across surfaces, with no new simulation.

**Reproduction.** Compare the two sections at the pinned source with

```bash
git grep -nE 'q_wrong_g_(known__ate__valid|glm_cf__ate__conservative)|mar_q_wrong_pi_slow__ey0__first_order' -- tests/canonical/drtmle_one_wrong/properties.csv
```

| Property cell | Result | Verified measurement |
| --- | --- | --- |
| Known treatment, ATE, 4,000 draws | SE ratio 1.0085, coverage .9500 | 1.0096, .9505 |
| Cross-fitted GLM, ATE, 3,000 draws | SE ratio 1.1908, 99% limits 1.1537–1.2304, coverage .9820 | 1.1822, 1.1457–1.2217, .9813 |
| Missing outcome control, arm 0, 1,000 draws | coverage .920 | .922 |

**Impact.** Readers quoting the effect of estimating the treatment mechanism get different numerical results depending on which table they use. The conservative interpretation and the failed-model control's direction survive these corrections.

**Suggested fix.** Source both displays from the same keyed properties and verify each quoted number at its displayed precision.

**Related.** None in the earlier audits. EFA-051 concerns how the same study is cited.

---

### EFA-058: The case-control evidence summary still reports all checks passing

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Case-control TMLE with known prevalence
- **Location:** In `docs/technical-reference/`, see “Where the repeated-sampling evidence lives” in `evidence.md:105–108`, “Two-phase and case-control samples” in `point-treatment-tmle.md:834–838` and “Result” and “Measured values” in `method-evidence/case-control-known-prevalence.md:137–150,198–206` and its `-small.md` companion at lines 41–45 and 74–76.

**What is wrong.** The overview says the studies “pass every primary row and property cell”. The reference gives 52 property passes. The small study reports 12 primary passes.

**Why it is wrong.** Those counts describe earlier runs. The current artifacts record exceptions in both studies. Several rows labeled as extrema also refer to the wrong cells.

**Reproduction.** At the library root run the [full deterministic recount and history check](external-follow-up-audit/reviews/case-control-docs.md) or the following minimal check.

~~~python
from csv import DictReader
for suffix, table in [("", "performance-tests"), ("", "properties"), ("_small", "performance-tests")]:
    with open(f"tests/canonical/case_control_known_prevalence{suffix}/{table}.csv") as f:
        rows = [r for r in DictReader(f) if r.get("role") != "diagnostic"]
    print(suffix, table, sum(r["passed"] == "True" for r in rows), len(rows))
~~~

**Observed and expected.** All 12 large primary checks passed. Only 49/52 scored properties passed, including all 40 controls. The eight additional diagnostics have no gate. In Design II the SE-ratio upper limits for ATE, treated mean and log RR were 1.0805, 1.0710 and 1.0828 against 1.07. Their point estimates were inside the band. At 500 cases, 11/12 passed. The log RR upper limit of 1.2149 exceeded 1.20. The registered exceptions and limits correctly describe conservative inference. The 500-case study licenses no configuration.

**Impact.** Readers may miss known precision limitations.

**Suggested fix.** Regenerate the summary, companion, extrema and parallel study descriptions from all current rows by role. Date any retained historical results.

**Related.** The registry assigns the conservative intervals after the sparse-arm correction to X151-F5.

---

### EFA-059: The case-control study gives inconsistent per-control weights

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Case-control TMLE with known prevalence
- **Location:** Introduction to “The case-control TMLE with a known prevalence” in `docs/technical-reference/method-evidence/case-control-known-prevalence.md:3–9`, compared with “Two-phase and case-control samples” in `point-treatment-tmle.md:746–749,765–768`. For matched controls, `src/cleverly/estimators/two_phase.py:594–628` uses `(1.0 - q) / (q * controls[sets])` before normalization.

**What is wrong.** The study describes the weight of each control and omits the case weight.

**Why it is wrong.** In the convention of [van der Laan (2008), Definition 1](https://www.degruyterbrill.com/document/doi/10.2202/1557-4679.1114/pdf?licenseType=free#page=12), write q for prevalence, p for prevalence within the matching stratum and J for controls per case. With case weight q, the per-control weight is (1−q)/J for independent controls and q(1−p)/(pJ) for matched controls. The introduction prints q/((1−q)J) and q(1−p)/p respectively.

**Reproduction.** Compare the weighted case share at the same normalization.

~~~python
from fractions import Fraction as F
q, p = F(1,10), F(1,5)
for J, expected, printed in [(3, (1-q)/3, q/((1-q)*3)), (2, q*(1-p)/(p*2), q*(1-p)/p)]:
    print(q/(q+J*expected), q/(q+J*printed))
~~~

**Observed and expected.** The reference gives 1/10 and 1/5. The introduction gives 9/19 and 1/9. A common rescaling preserves the shares. For fixed J one could choose different case weights to recover them, but those weights appear neither here nor in the cited convention. The [independent source and implementation check](external-follow-up-audit/reviews/case-control-docs.md) verifies the package calculation and the matched-set interpretation.

**Impact.** A reader reproducing the method by hand can change the implied population. The package constructs its own weights. This finding concerns the written recipe.

**Suggested fix.** Give both case and per-control weights on one scale and explain the final mean-one normalization.

**Related.** None in the earlier audits. EFA-058 concerns the reported study results.

---

### EFA-060: The six-level policy efficiency warning appears on continuous treatment

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** In-sample longitudinal TMLE, modified treatment policies, G10.categorical and G10.continuous
- **Location:** `tests/studies/evidence/support_dispositions.py:552–560` assigns `categorical_mtp__correctly_specified` to `G10.continuous`. The same assignment appears in `src/cleverly/_support_rows.py:2973–2979` with “empirical efficiency ratio 1.0746 to 1.1643”.

**What is wrong.** The categorical fit omits a measured efficiency limitation that two continuous fits display. Both routes share a study citation. Only one route supplied these measurements.

**Why it is wrong.** The [study explanation](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/longitudinal-modified-treatment-policies.md#L177-L188) identifies the six-level minus-one policy. At n = 2,000 with 2,000 replicates, its empirical and reported efficiency intervals reached 1.1643 and 1.1006 against 1.10. Coverage was .9430 and passed. All four pairs of bounds on the continuous result match [the categorical row at line 8](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/longitudinal_mtp/properties.csv#L8-L23). The continuous up contrast passed at line 23 with efficiency upper endpoints 1.0213 and 1.0041. See the [independent challenge](external-follow-up-audit/reviews/D-g10-refute.md).

**Reproduction.** Run `python -B probes/D/scope_g10.py "$LIB"` in the audit tree with the pinned checkout as LIB and its src on the import path. The [probe](external-follow-up-audit/probes/D/scope_g10.py) uses n = 2,000, data seed 712 and fit seed 0. All [three results](external-follow-up-audit/runs/evidence/scope-g10.jsonl) returned supported. The categorical fit separately emitted a `SparseInfluenceWarning` including the minus-one contrast. The continuous primary emitted that warning for other estimates, and the continuous property fit emitted none. These sample diagnostics do not identify the registered efficiency result. The two continuous calls use the same draw.

With the checkout and its src directory on the Python path, compare expected and observed limit attachment.

```python
from tests.studies import canonical_longitudinal_mtp as s
from tests.studies import longitudinal_mtp_properties as p

for scenario, name, fit, expected in [
    (s.CATEGORICAL, p.CATEGORICAL_NAME, p.categorical_fit, True),
    (s.CONTINUOUS, p.UP, lambda f: p.continuous_fit(f, "both_correct"), False),
    (s.CONTINUOUS, p.UP, lambda f: s.fit(f, s.CONTINUOUS), False),
]:
    frame, _ = s.draw_from_seed(scenario, 2000, 712)
    support = fit(frame)[name].support
    print(support.row, expected,
          any("mtp-longitudinal-limits" in text for text in support.limits))
```

| Fit | Estimate and 95% interval | Expected categorical efficiency limit | Observed |
| --- | --- | --- | --- |
| Six-level primary and property | -0.086980 [-0.108771, -0.064863] | Present | Absent |
| Continuous property | 0.098924 [0.082437, 0.115167] | Absent | Present |
| Continuous primary | 0.098785 [0.082359, 0.114968] | Absent | Present |

**Impact.** Analysts can miss a limitation in six-level analyses or attribute it to a different intervention. These observations establish a labeling error only.

**Suggested fix.** Route both the disposition and the numerical limit to the categorical configuration. Test both keys while preserving the independent continuous policy-variance caveat.

**Related.** X182-F2 concerned missing study cells. Here the categorical measurement exists. EFA-052 describes a similar mapping error.

---

### EFA-061: The six-level longitudinal policy study misstates the nuisance models it tested

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Longitudinal modified treatment policies, six-level categorical minus-one contrast, one fold
- **Location:** [Theory properties](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/longitudinal-modified-treatment-policies.md#L114-L127) at line 125, [What was compared](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/longitudinal-modified-treatment-policies.md#L21-L26) at line 24, and `tests/studies/evidence/descriptions.py:260,5550–5568,5573–5584,5623–5625` (`tested = "both nuisances are correctly specified"`).

**What is wrong.** The “what was tested” column says “both nuisances are correctly specified.” Lines 121–124 use those two categories for the outcome regression and treatment mechanism. Line 24 says the categorical fit uses “the generating probabilities.” In fact the fit estimates treatment probabilities from sample counts within histories. Its two initial outcome regressions cannot represent the corresponding conditional means. The [diagnostic explanation](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/longitudinal-modified-treatment-policies.md#L177-L189) correctly distinguishes the stream name from the misspecified regressions.

**Why it is wrong.** The property declaration does carry `both_correct` at `tests/studies/longitudinal_mtp_properties.py:498–507`. But the categorical branch at lines 735–736 and 776–779 calls `categorical_fit(frame)`, which calls `fit(frame, CATEGORICAL)` at lines 298–299. That branch uses the primary learners. The configuration-specific continuous fit at line 824 never runs for this cell.

* `tests/studies/canonical_longitudinal_mtp.py:24–36,373–379,394–420` supplies `QuasiBinomialGLM(), LinearRegression(), CellProbabilities()`. The last learner calculates weighted sample fractions for each distinct history (`tests/discrete_law_longitudinal_multivalue.py:194–223`). Saturated treatment models can represent the law. The categorical fit still estimates their probabilities. Giving R the same fitted ratio does not supply either implementation with the true probabilities.
* `src/cleverly/longitudinal/sequential.py:3867–3877,3978–3979,4116–4122` concatenates history and categorical arm indicators and selects the outcome and pseudo-outcome learners by node. The quasi-binomial learner adds an intercept and predicts with the logistic link (`tests/studies/fractional_glm.py:291–305,370–375`). Neither design adds interactions. The witnesses below allow a different main effect for every treatment level.

**Reproduction.** From the pinned library root with `src` on the import path, read the law and deterministic policy using `python -B -` with the following input. No random draw or model fit is involved. The law, finite-sum truth and policy are at `tests/studies/longitudinal_mtp_common.py:304–330,337–359,399–413`.

~~~python
from tests.studies.longitudinal_mtp_common import CATEGORICAL_LAW as d, _minus_one

def odds(w, l):
    p = d.q[w, 0, l, 0]
    return p / (1 - p)

def continuation(w, a):
    p = d.p_l2[w, a]
    return sum(prob * d.g2[w, a, l, b] * d.q[w, a, l, _minus_one(b)]
               for l, prob in enumerate((1 - p, p)) for b in range(6))

print(round(odds(0, 0)*odds(1, 1)/(odds(0, 1)*odds(1, 0)), 8))
x, y, z, t = (continuation(w, a) for w in range(2) for a in range(2))
print([round(v, 5) for v in (x, y, z, t)], round(t-z-y+x, 5))
~~~

| Test on positive-probability histories | Required by fitted model | Value from law |
| --- | --- | --- |
| Node 2, fix A1 = A2 = 0 and vary W and L2. An additive logit requires equal W odds ratios across L2. | Cross-product of odds equals 1 | Probabilities 0.15, 0.20, 0.20, 0.25 give (3/17 × 1/3)/(1/4 × 1/4) = 16/17 = 0.94117647 |
| Node 1, conditional mean under the node-2 minus-one policy, varying W and first treatment across 0 and 1. Additive least squares requires equal W differences. | Difference of differences equals 0 | Means 0.335, 0.38775, 0.39775, 0.45150 give 0.00100 |

The first-treatment values used here both survive the minus-one rule unchanged. The second-node sum uses the mapped second treatment and averages over the intervening covariate and natural second treatment conditional on the first. These are restrictions on the initial regression classes. A successful targeting step or agreement of marginal estimates cannot make the classes contain these conditional means.

**Impact.** An analyst could read the efficiency failure as evidence from a fully correctly specified fit with known treatment probabilities. The actual study uses a fitted six-level mechanism with sparse histories. The later explanation mitigates the inconsistency. There is no demonstrated estimator failure or new coverage alarm. In `tests/canonical/longitudinal_mtp/properties.csv:8`, 2,000 draws at n = 2,000 gave coverage 0.9430. Coverage and SE calibration passed, and the upper limits of the empirical and reported efficiency intervals exceeded 1.10. The [red-cell ledger](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/red-cells.md#L222) records the failure under `mtp-longitudinal-limits`. The diagnostic uses the same nuisance classes (`tests/diagnostics/longitudinal_mtp_categorical_efficiency/run.py:17–22`). The discrepancy does not identify a new cause for the efficiency result.

**Suggested fix.** Give this study and categorical arm a specific description through `STUDY_ARM_CELLS` at `descriptions.py:5560–5584`. Say that it estimates saturated treatment probabilities and uses misspecified logistic and least-squares outcome regressions. Correct line 24 to describe fitted cell proportions. Retain the existing cell identifier, independent efficiency-bound description, numerical results and verdict.

**Related.** No earlier finding found for these statements in the deep review, scaling reviews, X145–X183 findings or consolidated follow-up. X157-F10 concerns a binary tilt range and X166-F8 concerns memory. The G10 limit error at `tests/studies/evidence/support_dispositions.py:552–560` affects the public row receiving the numbers. It does not generate this method table.

---

### EFA-062: A forest plot labels three longitudinal reference estimators as TMLE

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** PLOT
- **Component:** `cleverly.plotting.forest` with several longitudinal results and default labels
- **Location:** `src/cleverly/plotting/_forest.py:79–82,110–115,327–331,553` and `src/cleverly/_summary/vocabulary.py:215–234` (`METHOD_SHORT_NAMES.get(fitted_method, METHOD_SHORT_NAMES["tmle"])`). Compare the longitudinal names at `src/cleverly/_summary/vocabulary.py:3359–3370` and their use in `src/cleverly/longitudinal/_summary.py:125–127,1353–1359`.

**What is wrong.** Comparing sequential g-computation, sequential IPW and the parametric g-formula yields nine labels reading “TMLE” across two panels. No TMLE was fitted. The three identical contrast labels conceal which method produced which effect.

**Why it is wrong.** The [forest docstring, lines 202–222](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/plotting/_forest.py#L202-L222) accepts longitudinal results and promises each method's short name for multiple items. The [longitudinal guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/longitudinal-estimators.md#L101-L109) explicitly recommends comparing the reference estimators with a targeted fit. The fit sets the correct identity at `src/cleverly/longitudinal/estimator.py:8128–8139,13089,13327,13610`. The plotting lookup omits these identities and substitutes TMLE.

**Reproduction.** The [fixed GCP probe](external-follow-up-audit/probes/C/auxiliary.py) ran with the pinned installation from the audit directory as `python -u -B -I probes/C/auxiliary.py fe5f6d034ebe9c42f833c966f98e786886b1ca2c`. See the [source check](external-follow-up-audit/reviews/auxiliary.md) and [worker record](external-follow-up-audit/C-auxiliary-results.md).

```python
import matplotlib.pyplot as plt
from cleverly.datasets import make_longitudinal
from cleverly.learners import GLM
from cleverly.longitudinal import SequentialGComputation, SequentialIPW, ParametricGFormula
from cleverly.plotting import forest

frame, _ = make_longitudinal(n=300, seed=0)
roles = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"],
             time_varying=[[], ["L2"]], censoring=["C1", "C2"])
base = dict(regimens={"always": 1, "never": 0}, reference="never", random_state=0)
fits = [model.fit(frame, **roles) for model in (
    SequentialGComputation(**base, outcome_learner=GLM()),
    SequentialIPW(**base, treatment_learner=GLM()),
    ParametricGFormula(**base, covariate_types={"L2": "normal"}, n_draws=20))]
print([fit.fitted_method for fit in fits])
for labels in (None, ["G", "I", "P"]):
    fig = forest(*fits, labels=labels)
    print([[t.get_text() for t in ax.get_yticklabels()] for ax in fig.axes])
    plt.close(fig)
```

[Records 2–5](external-follow-up-audit/runs/C/auxiliary.jsonl) give the summary names, estimates and y-axis tick text. The contrast is always minus never. Each fit contributes that contrast and two plan means.

| Fitted method | Contrast | Expected prefix from summary | Actual prefix on all three rows | Explicit label control |
| --- | ---: | --- | --- | --- |
| `gcomp` | 0.3161611184 | g-computation | TMLE | G |
| `ipw` | 0.3117333970 | IPW | TMLE | I |
| `parametric_gformula` | 0.3124426538 | parametric g-formula | TMLE | P |

All three contrast ticks were `TMLE: ate_regimen[always vs never]`. The six plan-mean ticks used the same false prefix. Changing only `labels=` restored the expected G, I and P on all nine rows. All nine source estimates carry `experimental` support and `influence_curve` inference.

**Impact.** A figure can present three distinct estimates as repeated results of a targeted method and obscure their different model assumptions. The source summaries retain their method names. Explicit labels work for the tested figure.

**Suggested fix.** Use the longitudinal summary's short names for longitudinal results and preserve an unknown method's identity when no short name exists.

**Related.** None with this cause. X180-F1–F7 cover other plotting defects. EFA-021 concerns the experimental band note on a dose plot.

---

### EFA-063: The adaptive IPTW adjustment summary assigns the final propensity to the one-step estimate

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** `result.extra["adaptive_iptw"].summary(detail="full")` for `form="one_step"`
- **Location:** `src/cleverly/estimators/_method_summary.py:908–926,940–951` (“the adjusted estimate uses the treatment model after the last round”). Compare the main result at lines 873–876 and `src/cleverly/estimators/iptw.py:750–763,782–793,1997–2013,2122–2127`.

**What is wrong.** The weight-adjustment record says the one-step estimate uses the final treatment model. Its heading names the one-step form and its adjusted column selects the one-step values. Its Settings sentence describes the targeted form.

**Why it is wrong.** The [adaptive IPTW reference, steps 2 and 5](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/adaptive-iptw.md#L80-L96) distinguishes the initial-model correction from the weighted mean after targeting. The one-step branch explicitly selects `solved.mechanism_initial, solved.regression_initial`. Both forms are computed and stored, so the recorded rounds are legitimate. The unconditional sentence uses the wrong model to explain the selected number.

**Reproduction.** The [fixed GCP probe](external-follow-up-audit/probes/C/auxiliary.py) ran with the pinned installation from the audit directory as `python -u -B -I probes/C/auxiliary.py fe5f6d034ebe9c42f833c966f98e786886b1ca2c`. See the [source check](external-follow-up-audit/reviews/auxiliary.md) and [worker record](external-follow-up-audit/C-auxiliary-results.md).

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.estimators import AdaptiveIPTW

rng = np.random.default_rng(0)
w = rng.normal(size=600)
a = rng.binomial(1, 1/(1+np.exp(-.8*w)))
y = rng.binomial(1, 1/(1+np.exp(-(.5*a+.7*w))))
frame = pd.DataFrame(dict(W=w, A=a, Y=y))
for form in ("targeted", "one_step"):
    result = AdaptiveIPTW(form=form, treatment_learner=LogisticRegression(),
        reduced_outcome_learner=LinearRegression(), estimands=["ey1", "ey0", "ate"],
        cross_fit=False, simultaneous=False, random_state=0
    ).fit(frame, outcome="Y", treatment="A", covariates=["W"]).single()
    record = result.extra["adaptive_iptw"]
    print(form, [result[k].psi for k in ("ey0", "ey1", "ate")])
    print(record.one_step, record.targeted)
    print(result.summary(detail="full"), record.summary(detail="full"))
```

[Records 6–8](external-follow-up-audit/runs/C/auxiliary.jsonl) show seven rounds to tolerance in both fits. Both adjustment records contain identical pairs of candidate arm means. Each result selects its own pair at full precision. The values below are rounded for display.

| Form | Arm 0 | Arm 1 | ATE | Expected mechanism | Settings says |
| --- | ---: | ---: | ---: | --- | --- |
| targeted | 0.5418966816 | 0.5954831916 | 0.0535865100 | final | final |
| one_step | 0.5417568473 | 0.5954462169 | 0.0536893696 | initial | final |

The adjusted arm means round to 0.542 and 0.595 in both printed adjustment summaries. The unrounded records distinguish the two forms. The full main result correctly distinguishes a weighted mean at the adjusted model from a one-step correction. The targeted point estimates read `supported` and the one-step estimates read `experimental`. Both report `estimated_mechanism_plugin`, withhold confidence intervals and p-values, mark the plug-in spread as diagnostic and direct users to TMLE or DR-TMLE for inference.

**Impact.** A reader following the adjustment report would use the wrong propensity to reconstruct or describe the one-step estimate. The numerical selection and the interval warning agree with the declared form in this comparison.

**Suggested fix.** Select the Settings explanation by `fit.form`, naming the initial treatment model and reduced regression for one-step and the last tilted model for targeted.

**Related.** None with this cause. X154-F4 and X154-F8 concern fit counts and run time. X166-F2 concerns the methods named by g-formula configuration refusals.

---

### EFA-064: A post-fit message suggests cross-fitting without its outcome-bound prerequisite

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** Continuous point TMLE in-sample summaries, short and full
- **Location:** `src/cleverly/estimators/_point_summary.py:773–783` adds `in_sample_flexible`. The [message](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_summary/vocabulary.py#L648-L652) suggests “cross-fitting (cross_fit=True, or CrossFitting() in a study method)” without the requirement in `estimators/tmle.py:6051–6089`.

**What is wrong.** The printed advice follows a useful warning about narrow intervals. On this unbounded Gaussian outcome, the option named in the warning cannot be used.

**Why it is wrong.** The [quickstart](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/getting-started/quickstart.md#L297-L306) explains the need for known support. Taking extrema from all observed outcomes would use held-out rows to set each fold's scale.

**Reproduction.** Run `python -B -I probes/E/plus_guide.py d3d163d4713a3d089aa17b710da72e0d8d433e53` at that audit revision with the library installed. The [minimal public calls](external-follow-up-audit/E-plus-guide-results.md#reproduction-and-integrity) use the w25 fixture at stage zero, index 712713, with fit seed 3971449926, 500 observations and 25 predictors.

The following isolates the original outcome on the excluded stage-zero fixture.

```python
from probes.E.plus_pilot import DummyClassifier, Ridge, TMLE, generate

frame, names, _, _, seed, *_ = generate("w25", 0, 712713)
assert seed == 3971449926
for cross in (False, True):
    fit = TMLE(outcome_learner=Ridge(alpha=1),
               treatment_learner=DummyClassifier(strategy="prior"),
               estimands=("ate",), reference=0, random_state=seed,
               simultaneous=False, cross_fit=cross, n_jobs=1)
    r = fit.fit(frame.copy(deep=True), outcome="Y", treatment="A",
                covariates=list(names)).single()
    print(r.summary(), r.summary(detail="full"))
```

**Expected and observed.** The message should state the bound requirement when suggesting this option. On the [same original data](external-follow-up-audit/runs/E-plus-guide/guide.jsonl#L2-L3) the in-sample result reads supported, with the advice in both summaries. Changing only `cross_fit` raises `CapabilityError` naming `q_bounds`. The refusal correctly directs a user without known support back to in-sample fitting. For a [bounded control](external-follow-up-audit/runs/E-plus-guide/guide.jsonl#L4-L6) with outcome 0.5 + arctan(Y)/π and declared bounds (0,1), the in-sample result is experimental and switching to cross-fitting succeeds with ten folds. Omitting only the declaration restores the refusal. This control changes the estimand and tests the prerequisite only.

**Impact.** A user acting on the interval warning can end up back at the fit that prompted it.

**Suggested fix.** Keep the warning and explain when cross-fitting is available. Distinguish bounds known in advance from empirical extrema.

**Related.** X150-F7 concerned the pre-fit methods table, and EFA-054 concerns coverage and the exported interval.

---

### EFA-044: Rounding makes a dose support floor appear smaller than itself

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** Dose-response support reason
- **Location:** `src/cleverly/estimators/dose_response.py:1260–1265` compares `support_floor < DEFAULT_SUPPORT_FLOOR` but formats the values using `{support_floor:g}` and `{DEFAULT_SUPPORT_FLOOR:g}`. The band collects the reasons at lines 1767–1776.

**What is wrong.** A valid floating-point value immediately below 60 displays
as 60 in the explanation of why it is below 60.

**Why it is wrong.** [Support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#L381-L385)
draws a strict distinction between 60 and any lower floor.
`src/cleverly/dose_response.py:83,302,338–339` accepts finite nonnegative
floors. The message hides the distinction that controls the label.

**Reproduction.** The [floor packet](external-follow-up-audit/runs/R-policy/floor.jsonl) uses X158’s
[original fixed frame and estimators](library-audit-2026-12-06/evidence/X158/probes/common.py).
From the audit directory run this excerpt with `python -I -` on the pinned source.

~~~python
import numpy as np
from runpy import run_path

src = run_path("../library-audit-2026-12-06/evidence/X158/probes/common.py")
f = src["law"](1500, 1)
for floor in (60., np.nextafter(60., 0.)):
    curve = src["DoseResponse"](doses=[1., 2.5, 4., 4.4], bandwidths=[.8],
                                support=(.5, 4.5), support_floor=floor)
    r = src["est"](curve=curve).fit(f, outcome="Y", treatment="A",
                                   covariates=["W1", "W2"])
    print(float(floor), r[r.pair_support[0].name].support.label, r.band.support.reason)
~~~

At 60 the first two interior pairs read supported. At 59.99999999999999 all
four correctly read experimental, but the band reason begins “The support floor
is 60, below the 60”. The expected reason should preserve the unequal values.
At zero the same formatter displayed two distinct values.

**Impact.** A user passing a computed threshold near the boundary cannot explain
the downgrade from the displayed numbers. The eligibility comparison is correct.

**Suggested fix.** Show round-trip precision whenever the formatted values would
otherwise coincide, or state that the supplied floor is strictly below 60.

**Related.** X158-F7 concerns eligibility. EFA-032 concerns the evidence described
for low-support pairs. This issue comes from numeric formatting.

---

### EFA-013: Two examples print an outdated upper confidence limit

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Point TMLE, printed confidence interval
- **Location:** [README, Quick start](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/README.md#L102-L116), `README.md:102,116` and [Reading a summary](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L128), `docs/user-guide/reading-output.md:128`

**What is wrong.** The example prose and table give “[1.422, 1.603]”.

**Why it is wrong.** Both installations return an upper limit of 1.6035318140544506, which the library displays as 1.604 at three decimals.

**Reproduction.** Run `python -B probes/A/pages.py /workspace/cleverly-tmle 0/1 README` on each install.

```python
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate
from sklearn.linear_model import LinearRegression, LogisticRegression
df, _ = make_linear_ate(n=2000, seed=7)
e = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A",
                adjustment=("W1","W2","W3","W4"))).identify(ATE(reference=0))
r = e.estimate(outcome_learner=LinearRegression(),
               treatment_learner=LogisticRegression(C=float("inf"), max_iter=1000),
               cross_fit=False, random_state=7)
print(r["ate"].ci, r.summary())
```

Observed `[1.422, 1.604]` versus the published `[1.422, 1.603]`. The ATE prints as 1.513 in both cases.

**Impact.** A reader comparing output sees a last-digit difference, with no change to the example's conclusion.

**Suggested fix.** Refresh the displayed endpoint in the two places, or give the prose at two decimals.

**Related.** None.

---

### EFA-065: The introductory assessment omits a deferred learner check

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Assessment walkthrough
- **Location:** [Run every check at once](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/assessment.md#L32-L41), `docs/user-guide/assessment.md:32–39,70–98,120–124,181–182`, `src/cleverly/assessment.py:1268–1320,3537–3540`.

**What is wrong.** The documented quickstart report says “Not run: 8” and its next steps omit the learner check. Both real headers give nine.

**Why it is wrong.** The point learner capability has `requires_arguments=("checks",)`. This argument is missing even with the slower flags at lines 159–169. The latter text's count of three skipped rows is therefore also suspect. Its full report was not retained, so only the default discrepancy is counted here.

**Reproduction.** Read the saved assessment without a refit from the audit directory with `python -B -` and the following input.

```python
import json, pathlib
for install in ("source", "wheel"):
    line = pathlib.Path(f"runs/A/{install}.jsonl").read_text().splitlines()[8]
    report = json.loads(line)["outputs"][4]
    print([s for s in report.splitlines() if "Not run:" in s or s.startswith("learners ")])
```

Both saved reports say 8 run, 9 skipped, and “learners … needs an explicit checks argument”. A second witness is the additional suggested call to `result.diagnostics.learners()` with checks. No change to the zero attention count.

**Impact.** A reader using the example as a checklist can miss a discretionary set of learner checks. The live summary correctly prompts the reader.

**Suggested fix.** Refresh the two reports and their count descriptions, naming the explicit learner choice.

**Related.** None. EFA-006 concerns latency.

See the [paired reading](external-follow-up-audit/A-narration.md) and [independent check](external-follow-up-audit/reviews/A-narration-preflight.md).

---

### EFA-066: The reading guide places the settings indicator in the wrong table

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Identified question
- **Location:** [The causal question](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L72-L90), `src/cleverly/study.py:7293–7294,8702–8708`, `src/cleverly/_summary/_setup.py:687–706,865–870,890–905,973–983`.

**What is wrong.** The page says identifying a question prints a summary and describes a “yes, see note” entry. Assignment returns the effect. Its summary lists the fitting method names and the note without the fits column.

**Why it is wrong.** For a nonempty set of fitting methods the summary calls `methods_table(fitting or records, fits=not fitting)`. Full detail adds sections and keeps the same choice. The separate availability report requests the fits column. See `_summary/vocabulary.py:2857`.

**Reproduction.** Read the saved evidence with `python -B -` from the audit directory.

```python
import json
from pathlib import Path
for build in ("source", "wheel"):
    lines = Path(f"runs/A/{build}.jsonl").read_text(encoding="utf-8").splitlines()
    page = json.loads(lines[8])
    assert page["page"] == "docs/getting-started/quickstart.md"
    print(build, page["outputs"][0])
```

**Impact.** A reader looking for the indicator can miss where to find the actual condition. The condition itself is present.

**Suggested fix.** Show the explicit print and point readers to `effect.available_methods().summary()` for the fits column.

**Related.** X150-F7. The earlier missing note is fixed.

See the [paired reading](external-follow-up-audit/A-narration.md) and [independent check](external-follow-up-audit/reviews/A-narration-preflight.md).

---

### EFA-067: The methods overview gives the wrong default for trials with external data

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Estimation dispatch
- **Location:** [Methods, learners, and cross-fitting](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/methods-learners.md#L3-L5), lines 3–4 and 326–335, `docs/user-guide/trial-with-external-data.md:83–84`, `src/cleverly/study.py:7345–7347,8804–8806,8974–8976,9170–9182`.

**What is wrong.** The guide calls `"tmle"` the “default for every design”. The guide's trial section correctly identifies `"atmle"` as the only method for that design.

**Why it is wrong.** Omission resolves through `"atmle" if self.functional.axis == "trial" else "tmle"`. Passing the advertised default explicitly changes a valid request into a refusal.

**Reproduction.** Compare the trial dispatch expression at the pinned locations above to the advertised default. The [fixed probe](external-follow-up-audit/probes/A/narration.py) compares the following calls on one newly identified trial effect. The pinned dispatch selects the same trial method for the first two calls. The last requests an unsupported method for this design.

```python
for kw in ({}, {"method": "atmle"}, {"method": "tmle"}):
    print(effect.planned_fits(random_state=72113031, **kw))
```

**Impact.** A user spelling out the advertised default gets stopped. The trial-specific page supplies the right advice.

**Suggested fix.** Qualify the opening sentence with the exception for trials with external data.

**Related.** None. EFA-015 concerns enrollment.

See the [paired reading](external-follow-up-audit/A-narration.md) and [independent check](external-follow-up-audit/reviews/A-narration-preflight.md).

---

### EFA-068: The adjustment error suggests adding an indicator while the original gap remains invalid

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DATA
- **Component:** `CausalStudy`, numeric adjustment in `PointTreatment`
- **Location:** `src/cleverly/data/validate.py:675–686`, “Impute them first, or add an explicit missingness-indicator column”. The matrix comes from `src/cleverly/data/causal_data.py:828,1099–1101,3362–3367`.

**What is wrong.** The refusal correctly identifies `age_z`. It offers adding a missingness indicator as a second remedy. Adding that column alone leaves the original adjustment invalid even when the analyst explicitly includes the new column in the adjustment set.

**Why it is wrong.** The [design guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/data-design.md#L22-L25) rules out silent imputation. The [indicator table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/data-design.md#L302-L309) gives roles for treatment and outcome. The [matrix builder](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/data/causal_data.py#L3362-L3367) copies each numeric input separately. The [validator](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/data/validate.py#L675-L686) takes per-column minima and maxima before screening. An extra finite column cannot change the NaN extrema in `age_z`. This is an exact implication of the code.

**Reproduction.** For this case and EFA-069, use the common setup from [crossings_data.py](external-follow-up-audit/probes/C/crossings_data.py#L141-L157), omitting unrelated roles.

```python
import numpy as np
import pandas as pd
from cleverly import CausalStudy, PointTreatment
from cleverly.exceptions import CleverlyError

g = np.random.default_rng(47503)
age, risk, extra = g.normal(size=(3, 1200))
p = 1 / (1 + np.exp(-.35*age + .2*risk))
a = g.binomial(1, p)
y = g.binomial(1, 1 / (1 + np.exp(-.6*age + .3*risk - .45*a - .8*extra)))
f = pd.DataFrame(dict(therapy=a, recovered=y, age_z=age, risk_z=risk,
                      mass=1+abs(risk), clinic=np.arange(1200) % 80,
                      chance0=1-p, chance1=p))

def ingest(frame, adjustment=("age_z", "risk_z"), **options):
    design = PointTreatment(outcome="recovered", treatment="therapy",
                            adjustment=adjustment, **options)
    try:
        CausalStudy(frame, design=design)
        print("accepted")
    except CleverlyError as exc:
        print(type(exc).__name__, str(exc))
```

Then try the following.

```python
opts = dict(weights="mass", cluster="clinic")
ingest(f, **opts)
bad = f.copy()
bad.loc[0, "age_z"] = np.nan
ingest(bad, **opts)
# Source deduction only. Follow the suggested second remedy literally.
ingest(bad.assign(age_gap=bad.age_z.isna().astype(int)),
       ("age_z", "risk_z", "age_gap"), **opts)
```

[Records 3 and 6](external-follow-up-audit/runs/C/crossings-data.jsonl#L3-L6) show clean acceptance and the quoted advice on the single gap. The last line was not a worker cell. It necessarily encounters the same nonfinite column. Expected guidance would state that the retained numeric adjustment must be finite, even with an indicator.

**Impact.** An analyst following the second option encounters the same refusal and may mistake the outcome or treatment indicator API for a way to model covariate missingness. Ingestion stops safely.

**Suggested fix.** Require finite values in each retained adjustment and explain that a missingness indicator alone cannot fill a gap. Leave the missing-data strategy to the analyst.

**Related.** [X160-F4](library-audit-2026-12-06/findings/X160-F4.md) quotes this message after a candidate exposure is treated as a covariate. Its fix concerns candidate validation order. This input is a genuine covariate and reaches the advice directly. [X147-F6](library-audit-2026-12-06/findings/X147-F6.md) covers other coercion and diagnostic errors.

See the [fixed checks and controls](external-follow-up-audit/C-crossings-results.md).

---

### EFA-069: A missing mapped assignment probability loses its column name

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DATA
- **Component:** `PointTreatment(treatment_probabilities=...)`, mapping from treatment level to frame column
- **Location:** `src/cleverly/data/causal_data.py:872–877,1179–1189` passes `columns=known_columns`. `src/cleverly/data/known_mechanism.py:805–808,835–840` reduces across all entries with `np.all(np.isfinite(values))` and emits a generic error.

**What is wrong.** Changing the location of the gap from the control to the treated probability produces the same message. Neither the mapped name nor the affected arm appears.

**Why it is wrong.** [Protocol §5](external-follow-up-audit.md#L271-L276) requires errors naming the user's column. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/data-design.md#L147-L161) recommends naming one probability column per arm. The [validator](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/data/known_mechanism.py#L805-L840) has those names available.

**Reproduction.** Use the setup in EFA-068.

```python
opts = dict(treatment_probabilities={0: "chance0", 1: "chance1"})
ingest(f, **opts)
for name in ("chance0", "chance1"):
    bad = f.copy()
    bad.loc[0, name] = np.nan
    ingest(bad, **opts)
```

[Records 13–15](external-follow-up-audit/runs/C/crossings-data.jsonl#L13-L15) show clean acceptance and two identical `DataError` messages, “treatment_probabilities must be finite and strictly between 0 and 1”. Expected `chance0` on the first gap and `chance1` on the second. Both messages give the correct validity rule.

**Impact.** The analyst must inspect the mapped columns to locate the defect. The declared design is refused before any fit.

**Suggested fix.** Identify the invalid matrix columns on failure and map their arm levels back to the declared names. Keep the array-only path meaningful when no names exist.

**Related.** None with this cause. [X147-F6](library-audit-2026-12-06/findings/X147-F6.md) concerns other invalid inputs. EFA-011 concerns an unused non-string column.

See the [fixed checks and controls](external-follow-up-audit/C-crossings-results.md).

---

### EFA-070: The duplicate panel key refusal omits both input column names

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DATA
- **Component:** `LongPanel(unit=..., time=..., cluster=...)` when IDs are reused within sites
- **Location:** `src/cleverly/longitudinal/panel.py:292–302,339–348,567`. The duplicate check reports “(unit, decision time) pair(s)” using fixed role names.

**What is wrong.** The message identifies the first offending pair by value and gives a count, but omits both `person` and `visit`. The same reader names each supplied column when it contains a missing key.

**Why it is wrong.** [Protocol §5](external-follow-up-audit.md#L271-L276) requires the user's column names. The [panel guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/longitudinal.md#L234-L246) requires one row per unit and time. The [reader](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/panel.py#L339-L348) enforces that constraint correctly. Clustering does not make a local identifier unique.

**Reproduction.** This reduction keeps the keys from [crossings_data.py:182–203](external-follow-up-audit/probes/C/crossings_data.py#L182-L203) and simplifies the other columns. The worker used the full weighted panel.

```python
import numpy as np
import pandas as pd
from cleverly import CausalStudy, LongPanel

g = np.random.default_rng(47503)
i = np.repeat(np.arange(720), 2)
local = pd.DataFrame(dict(person=i % 10, site=i // 10, visit=np.tile([10, 20], 720),
                          age_z=np.repeat(g.normal(size=720), 2),
                          therapy=g.integers(2, size=1440),
                          recovered=np.repeat(g.integers(2, size=720), 2)))
design = LongPanel(unit="person", time="visit", cluster="site", baseline=["age_z"],
                   treatment="therapy", outcome="recovered")
CausalStudy(local.assign(person=10*local.site + local.person), design=design)
CausalStudy(local, design=design)
```

The [last three observations](external-follow-up-audit/runs/C/crossings-data.jsonl#L46-L48) show “20 (unit, decision time) pair(s) appear on more than one row” and the first pair, unit 0 at 10. Expected the same information with `person` and `visit`. Changing site within one person instead names `site`. Rebuilding globally unique IDs succeeds and reproduces the entire reference fit.

**Impact.** Analysts combining sites have to trace the declared ID and time columns themselves. The library prevents a silent merge of trajectories on this input.

**Suggested fix.** Interpolate the actual `unit` and `time` names alongside the first pair and retain the uniqueness rule.

**Related.** None with this cause. X147-F3 concerns a missing cluster identifier. EFA-014 concerns continuous survival time keys.

See the [fixed checks and controls](external-follow-up-audit/C-crossings-results.md).

---

### EFA-071: The bound-plan refusal says every label points to a different unit

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** LEARN
- **Component:** `SplitPlan` binding validation on a reordered frame
- **Location:** `src/cleverly/learners/crossfit.py:999–1012`, “every label pointing at a different unit”.

**What is wrong.** A changed fingerprint establishes a mismatch. The explanation goes further and says that reordering, replacing a column or adding a covariate changes the unit at every position. Here 80 positions stayed fixed, and every person kept the same grouped fold.

**Why it is wrong.** The [plan contract](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/methods-learners.md#L1213-L1215) binds by position. The [check](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/crossfit.py#L999-L1012) compares two fingerprints. It cannot identify which positions changed.

**Reproduction.** Use the seeded [public-fit helpers](external-follow-up-audit/probes/C/crossings_state.py#L83-L161) from the audit directory.

```python
import numpy as np
from probes.C.crossings_state import inputs, fit
frame, _ = inputs()
anchor = fit("anchor", frame)
bound = anchor[0].split_plan
fit("repeat-bound", frame, anchor, bound=bound)
order = np.arange(1200).reshape(-1, 15)[:, ::-1].ravel()
fit("stale-bound", frame.iloc[order].reset_index(drop=True), anchor, bound=bound)
```

[Unchanged replay](external-follow-up-audit/runs/C/crossings-state.jsonl#L5) succeeds. The [reordered call](external-follow-up-audit/runs/C/crossings-state.jsonl#L14) reports zero generator mismatches and a `DataError` at estimation identifying different fingerprints. Reversing 15 positions preserves the middle position in each of 80 clinics. Expected refusal with a warning that correspondence can no longer be assumed.

**Impact.** A reader could conclude that every validation assignment changed despite unchanged clinic membership. The binding safeguard and advice to verify row identity before deliberate reuse remain appropriate.

**Suggested fix.** Say the fingerprint changed and positional labels may no longer refer to the intended units.

**Related.** [X148-F3](library-audit-2026-12-06/findings/X148-F3.md) concerns provenance collisions. X161-F5 concerns frozen learned-rule replay. Neither describes this explanation.

See the [fixed checks and controls](external-follow-up-audit/C-crossings-results.md).

---

### EFA-072: The documented targeting group causes an untyped Riesz planning error

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** RieszTMLEMethod, Targeting and IdentifiedEffect.planned_fits
- **Location:** [Settings reference, Method options](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/settings.md#L166-L171), lines 7–24,107,168–171, `src/cleverly/methods.py:3958–3963,4083–4084,4119–4172`, `src/cleverly/study.py:8937,8978–8981`, `src/cleverly/riesz/adapters.py:474`.

**What is wrong.** “Each method object takes the five groups above” includes Targeting. A reader moving max_iter from a keyword to that group gets a raw exception during cost planning.

**Why it is wrong.** The Riesz method actually declares `targeting: RieszTargeting = RieszTargeting()`. Construction accepts the generic group. The configuration check then reads `method.targeting.submodel`, which that object lacks. The specialized type is visible in the API, so the issue is misleading general instructions and an unhandled configuration error on a plausible input.

**Reproduction.** For this case and EFA-073, this is the common seeded input from [fresh()](external-follow-up-audit/probes/A/narration.py). Both examples use independent copies.

```python
import random
import pandas as pd
import cleverly as c

seed = 72113031
rng = random.Random(seed)
rows = []
for i in range(1040):
    u, v = rng.randrange(-3, 4), rng.randrange(-2, 3)
    a = int(rng.randrange(100) < 49 + 5*u - 4*v)
    y = int(rng.randrange(100) < 37 + 12*a + 4*u + 3*v)
    k = rng.randrange(10)
    rows.append((u, v, a, y, i % 2, 3+k if k < 3 else 8,
                 1 + int(rng.randrange(4) == 0) if k < 3 else 0))
df = pd.DataFrame(rows, columns=["u","v","offer","response","trial","day","code"])
```

Use these three requests for the same binary ATE.

```python
e = c.CausalStudy(df.copy(), design=c.PointTreatment(
    outcome="response", treatment="offer", adjustment=("u","v"))).identify(c.ATE(reference=0))
for kw in (dict(method=c.RieszTMLEMethod(targeting=c.RieszTargeting(max_iter=23))),
           dict(method="riesz_tmle", max_iter=23),
           dict(method=c.RieszTMLEMethod(targeting=c.Targeting(max_iter=23)))):
    print(e.planned_fits(random_state=seed, **kw))
```

The first two plans agreed on both installations. The third raised `AttributeError: 'Targeting' object has no attribute 'submodel'` outside CleverlyError. A grouped call should either work as advertised or refuse by name with the correct group.

**Impact.** The user cannot obtain a budget through this configuration. Code handling library refusals misses the exception. No wrong estimate was returned.

**Suggested fix.** Document RieszTargeting and representer in the settings guide and reject an incompatible group at construction with a named MethodConfigurationError.

**Related.** X147-F7 concerns the alpha name. EFA-007 concerns the Riesz evidence label.

See the [paired results](external-follow-up-audit/A-narration-results.md).

---

### EFA-073: The identified-effect return annotation still omits the exact-time result

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** IdentifiedEffect.estimate
- **Location:** `src/cleverly/study.py:7320–7338,7359–7365,8780–8799,8810–8815,8857–8860,9513–9524`, [API results](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/results-assessment.md#L53-L65).

**What is wrong.** The identified-effect overload, implementation signature and Returns section omit the exact-time result that the method returns. The direct study route's signature includes the class.

**Why it is wrong.** The method explicitly executes `return self._estimate_continuous(normalized)`. The API reference describes the distinct curve surface. The same Returns paragraph omits MediationResult, which is present in the implementation annotation and branch. The mediation observation is from source alone.

**Reproduction.** Use the EFA-072 input with two event causes and two horizons.

```python
import inspect
design = c.TimeToEvent(time="day", event="code", treatment="offer", baseline=("u","v"),
                       grid="continuous", causes={1:"primary", 2:"other"})
e = c.CausalStudy(df.copy(), design=design).identify(c.RegimeContrast(
    {"active":1, "usual":0}, reference="usual", horizons=(3,5)))
r = e.estimate(random_state=seed, cross_fit=False)
print(type(r).__name__, len(r.curve()))
print([type(r).__name__ in str(inspect.signature(f).return_annotation)
       for f in (c.CausalStudy.estimate, c.IdentifiedEffect.estimate)])
```

Both installations gave `ContinuousSurvivalResult 12` and `[True, False]`, where both annotations should include it.

**Impact.** Users relying on generated signatures or type checkers may miss the actual result's curve API. The fit and curve retrieval succeeded.

**Suggested fix.** Align the identified-effect overload, annotation and Returns section with the result types already described in the API guide.

**Related.** [X148-F1](library-audit-2026-12-06/findings/X148-F1.md), incomplete fix on the delegated entry point. The direct study annotation is corrected.

See the [paired results](external-follow-up-audit/A-narration-results.md).

---

### EFA-074: The quickstart understates symmetric interval coverage by one saved case

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Quickstart, details on evidence for the printed interval
- **Location:** [Quickstart, What each check shows](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/getting-started/quickstart.md#L262-L269), `tests/canonical/tmle3/performance-tests.csv:13`, `tests/studies/point_study_helpers.py:158–177`, `tests/studies/evidence/schema.py:75–76`.

**What is wrong.** Line 268 says the symmetric normal interval covers the continuous ATE in 94.81% of 1,600 draws at n=1,000. That requires 1,517 hits. The symmetric normal interval computed from the cited estimates and standard errors covers 1,518 times, or 94.875%.

**Why it is wrong.** The guide explicitly refers to the symmetric construction. The [linked evidence table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/canonical-point-treatment-tmle.md#L56-L59) reports the stored endpoints instead. Those give a third count, 1,519 (94.9375%). The two calculations differ on exactly one row.

**Reproduction.** The [source-only record](external-follow-up-audit/runs/A-narration/source.jsonl) at line 2 reads pinned Git blob `a7e8f77b46a72292704857a97d87b1f5984c2e6e`. With the library checkout as the pathlib.Path variable root, the probe used the following arithmetic.

```python
from statistics import NormalDist
import pandas as pd
d = pd.read_parquet(root / "tests/canonical/tmle3/replicates.parquet", filters=[
    ("implementation","==","cleverly"), ("scenario","==","continuous"), ("estimand","==","ate")])
assert d.replicate.nunique() == len(d) == 1600 and d.n.eq(1000).all()
assert d.inference_scale.eq("identity").all()
saved = (d.ci_lower <= d.truth) & (d.truth <= d.ci_upper)
normal = (d.estimate-d.truth).abs() <= NormalDist().inv_cdf(.975)*d.std_error
print(saved.sum(), d.covered.sum(), normal.sum(), saved.ne(normal).sum())
```

Observed `1519 1519 1518 1` with z=1.9599639845400536. All saved flags agreed individually. Inverting one flag created exactly one discrepancy. This is deterministic bookkeeping on a fixed record. No Monte Carlo alarm or comparison of interval performance follows.

**Impact.** The advertised symmetric percentage cannot be recovered from the linked rows. The single-case discrepancy does not change the study verdict or validate the unbounded quickstart law.

**Suggested fix.** Derive the symmetric count from the cited artifact or quote the stored count and explicitly describe its interval construction.

**Related.** None. EFA-013 concerns the printed upper endpoint of the example fit.

See the [paired results](external-follow-up-audit/A-narration-results.md).

---

### EFA-075: Pooled DR-TMLE limits quote superseded uncertainty measurements for cells that still fail

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** DR-TMLE with pooled reduced regressions, D01, D02 and D03
- **Location:** [`src/cleverly/_support_rows.py:2923–2947`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L2923-L2947), for example “coverage 0.8864 to 0.9385”. The same figures appear in `tests/studies/evidence/support_dispositions.py:271–319,432–499`.

**What is wrong.** Eleven live property decisions use earlier readings. The decision to retain a limitation stands, but some numbers and even the reason for missing calibration have changed.

**Why it is wrong.** [The register](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L2889-L2892) calls these the measured numbers of red cells. [The output guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L228-L240) directs users to the attached limits. [The decision test](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_support_dispositions.py#L420-L468) requires agreement of text with the row. The same obsolete value in both places satisfies that check.

**Reproduction.** The [seven calls](external-follow-up-audit/probes/D/limits.py) and [full responses](external-follow-up-audit/runs/evidence/limits.jsonl) are preserved. The [shared reproduction](external-follow-up-audit/D-limits-results.md#shared-reproduction-and-all-seven-responses) sets the seed and declares the common data for EFA-075–078.

~~~python
inspect_fit("D01", dr)
inspect_fit("D02", lambda: dr(3), arms=3)
inspect_fit("D03", dr, strata=True)
~~~

Use records 1–3, in particular `inspect_fit("D01", dr)`. Compare the returned limits with the same subject cell before and after regeneration. In the pinned library checkout,

~~~bash
git show eaa39cf35a^:tests/canonical/drtmle/properties.csv | sed -n '11p;16,17p'
git show HEAD:tests/canonical/drtmle/properties.csv | sed -n '11p;16,17p'
~~~

| Canonical property lines and regeneration | Observed attached values, also in regeneration parent | Expected current values |
|---|---|---|
| [D01 lines 11, 16, 17](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/drtmle/properties.csv#L11-L17), `eaa39cf35a` | Treatment-correct rung coverage bounds 0.8864–0.9385. Outcome-only and treatment-only correct SE ratios 0.9888, 0.9671. | 0.8921–0.9428 and 0.9901, 0.9730. Rung coverage still misses the lower floor and both bias checks still fail. |
| [D02 lines 17, 20, 22](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/multi_arm_drtmle/properties.csv#L17-L22), `212cd1ea33` | Treatment-correct ratio 0.9998. Calibration coverage 0.9300–0.9597 and ratio 0.9258–1.0123. n=500 ratio 0.9888. | 1.0022, 0.9321–0.9614, 0.9281–1.0148 and 1.0021. The separate n=4,000 outcome-correct bounds 0.8988–0.9542 and bias 0.000900 still match line 6. |
| [D03 lines 5, 9, 13, 17, 27](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/drtmle_stratified/properties.csv#L5-L27), `150060010d` | Treatment-correct SE ratios for marginal and V=0, 1, 2 ATE are 0.9902, 0.9505, 0.9364, 1.0627. V=2 calibration coverage 0.9069–0.9380, ratio 0.9294–1.0112 and reported efficiency 1.0296–1.0653. | 0.9963, 0.9630, 0.9504, 1.0977. Calibration now gives 0.9372–0.9626, 0.9592–1.0438 and 1.0626–1.0999. Empirical efficiency still reaches 1.1237 above 1.10. The SE-ratio interval now clears 0.93. |

D02's property target is medium vs high. D03's independent paired V=2 ATE warning remains current and underpowered. The D03 fit was experimental and retained the limits through [the matched experimental path](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L3495-L3511).

**Impact.** Users get the wrong size of the misses and may diagnose a small-stratum SE-ratio failure that no longer occurs. This does not overturn those property verdicts.

**Suggested fix.** Derive current figures from each versioned positive cell and verify the displayed values against it as well as checking agreement between strings.

**Related.** [X151-F5](library-audit-2026-12-06/findings/X151-F5.md) addresses sparse-arm coverage. The newer readings followed the X151 F1+F5 regenerations. EFA-052 covers a different mapping to D10. EFA-076 below deals only with decisions removed entirely.

See the [all returned limits](external-follow-up-audit/D-limits-results.md) and [independent source check](external-follow-up-audit/reviews/D-limits-challenge.md).

---

### EFA-076: Four support rows retain warnings for cells that now pass

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** D03, D09, C02.greedy and C10.in_sample
- **Location:** [`src/cleverly/_support_rows.py:2219`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L2219) says “The F4 calibration-draw cell is red.” See also lines 2123, 2919–2922, 2937 and 2949–2954.

**What is wrong.** These rows still carry quantitative limits after the exact decisions that justified them were removed. Two also assert a failed result or failure count that no longer holds.

**Why it is wrong.** Commit `fbfb6c158d` removed the four obsolete decisions from `tests/studies/evidence/support_dispositions.py`. The [row builder](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L3457-L3464) still appends `*MEASURED_LIMITS.get(row.id, ())`. The [test](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_support_dispositions.py#L420-L468) checks all live decisions for missing text but has no reverse comparison of each red-cell note with a live decision. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L236-L240) tells users these limits describe the study.

**Reproduction.** The [seven calls](external-follow-up-audit/probes/D/limits.py) and [full responses](external-follow-up-audit/runs/evidence/limits.jsonl) are preserved. Use records 3–6. The D09 excerpt returns the quoted red-cell message on both contrasts and all three means. At the pin inspect the decisions and the D09 change with

~~~bash
git show fbfb6c158d -- tests/studies/evidence/support_dispositions.py
git show 46be711f33^:tests/canonical/drtmle_mar_multi_arm/properties.csv | sed -n '12p'
git show HEAD:tests/canonical/drtmle_mar_multi_arm/properties.csv | sed -n '12p'
~~~

| Matched key and archived cell | Observed note | Expected interpretation |
|---|---|---|
| D03, [treated mean in V=2](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/drtmle_stratified/summary.csv#L10-L19), `150060010d` | Two red truth cells, coverage 0.9000, SE ratio 0.9388 | Python passes at 0.9400 and 0.9692. R still fails at 0.8925 and 0.9205. Only one of 18 truth tests fails. The experimental fit reason concerns its own score equations. |
| D09, [low vs high MAR calibration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/drtmle_mar_multi_arm/properties.csv#L12), `46be711f33` | Failure with coverage 0.9287–0.9537, ratio 0.9294–1.0000 and reported efficiency 0.9980–1.0008 | Pass at 0.9305–0.9552, 0.9334–1.0043 and 1.0023–1.0051. Empirical efficiency 0.9994–1.0751 is unchanged. The [selected contrast](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/multi_arm_mar_drtmle_properties.py#L95-L97) does not measure every returned target. |
| C02.greedy, [n=500 rung](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/multi_arm_ctmle_selector/properties.csv#L7), `87d158a13e` | Coverage bounds 0.8965–0.9627, plus the appropriate withholding notice | Pass at 0.9118–0.9720. This is the [five-fold discrete selector](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/multi_arm_ctmle_selector_properties.py#L93-L110). It should not be presented as a current measurement of the in-sample greedy fit. Preserve point-only status. |
| C10.in_sample, [declared penalty pair](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/ctmle_derivative/summary.csv#L3-L6), `d04a8f6ef9` | Coverage 0.9263 and ratio 0.9318, the earlier Python reading of 741/800 | Python passes at 743/800 and 0.9365. R covers 742/800 with ratio 0.9318. The [method page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/ctmle-derivative.md#L65-L84) correctly dates the earlier result and says the support note prints the row's numbers. |

**Impact.** These limits tell users of current fits that passing cases remain problematic. The evidence demonstrates propagation through `estimate.support.limits`. It does not warrant expanding the supported envelope, reinstating withheld intervals or overriding a score warning.

**Suggested fix.** Remove retired numerical and qualitative claims together, preserve any explicitly dated history separately and require a current decision for each attached measured-failure entry.

**Related.** EFA-028, EFA-029, EFA-052 and EFA-060 concern different row or target assignments. C02's stale figure and inappropriate selector association involve the same retired entry and are counted once here. The five still-failing D03 properties belong to EFA-075 alone.

See the [all returned limits](external-follow-up-audit/D-limits-results.md) and [independent source check](external-follow-up-audit/reviews/D-limits-challenge.md).

---

### EFA-077: Five method pages give earlier readings as current results

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Method evidence for pooled, stratified and randomized DR-TMLE and selector C-TMLE
- **Location:** `docs/technical-reference/method-evidence/`, pages and headings below. For example, [the randomized missing-outcome page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/randomized-multi-arm-missing-outcome-dr-tmle.md#L98-L99) says “One positive cell is red.”

**What is wrong.** The explanatory paragraphs disagree with the measured tables, sometimes reversing a pass. The passages describe the registered cells in the present tense. Historical comparisons are useful when they identify the earlier run.

**Why it is wrong.** [The evidence writer](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/evidence/document.py#L1716-L1748) updates generated blocks and measured values. The contradictory text sits outside those blocks. The subject results below agree with the pinned canonical files. The old measurements are reproducible in the parent revisions listed in [the source review](external-follow-up-audit/D-residual-results.md#six-rows-retain-earlier-measurements).

**Reproduction.** The [seven calls](external-follow-up-audit/probes/D/limits.py) and [full responses](external-follow-up-audit/runs/evidence/limits.jsonl) are preserved. From the library root at the pin, compare the named headings and the corresponding CSV lines. For example,

~~~bash
git show HEAD:docs/technical-reference/method-evidence/randomized-multi-arm-missing-outcome-dr-tmle.md | sed -n '78p;98,99p'
git show HEAD:tests/canonical/drtmle_mar_multi_arm/properties.csv | sed -n '1p;12p'
~~~

| Page and heading | Observed narrative | Expected from the current table |
|---|---|---|
| [Canonical DR-TMLE, What a red double-robustness cell means here](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/canonical-dr-tmle.md#L341-L345) | 0.9150 coverage at n=1,500 and lower end 0.8864 | [Line 155](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/canonical-dr-tmle.md#L155) and `drtmle/properties.csv` line 11 give 0.9200 and 0.8921. The 800-draw verdict still fails. The later 6,000-draw diagnostic is separate. |
| [Multi-arm DR-TMLE, Limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/multi-arm-dr-tmle.md#L198-L203) | Calibration SE-ratio lower end 0.9258. Three misses described as smaller than the last printed digit. | [Lines 67, 81, 83](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/multi-arm-dr-tmle.md#L67-L83) give 0.9281 against 0.93 and coverage bounds 0.8988 and 0.8965 against 0.90. All three gaps exceed 0.0001. |
| [Stratified DR-TMLE, Repeated-sampling properties](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/stratified-dr-tmle.md#L107-L134) | Seven reds including two treated-mean truth failures at V=2 and a V=2 ATE SE-ratio miss. | [Lines 50–51](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/stratified-dr-tmle.md#L50-L51) and [102](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/stratified-dr-tmle.md#L102) give one R truth failure, four robustness failures and one calibration failure on empirical efficiency. Python covers 0.9400. The separate paired ATE remains underpowered. |
| [Randomized multi-arm missing-outcome DR-TMLE, Repeated-sampling properties](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/randomized-multi-arm-missing-outcome-dr-tmle.md#L98-L105) | Low vs high calibration fails at 0.9294. | [Line 78](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/randomized-multi-arm-missing-outcome-dr-tmle.md#L78) gives lower endpoint 0.9334 and a pass on 2,400 draws. |
| [Selector-based multi-arm C-TMLE, Limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/selector-based-multi-arm-c-tmle.md#L151-L163) | Both the n=500 rung and the null-size check are red. | [Lines 69 and 77](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/selector-based-multi-arm-c-tmle.md#L69-L77) give lower coverage bound 0.9118 and rejection rate 0.0575 respectively. Both pass on 400 draws each. Calibration and selector-necessity failures remain. |

The [derivative page, Accuracy against known truth](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/ctmle-derivative.md#L65-L84) explicitly separates earlier MOVER performance from the later 743/800 result. Its history is correct. The problem there is the current limit returned by the package, covered separately. The RM18 fresh-draw diagnostics likewise answer their own declared questions. No new Monte Carlo estimates enter these comparisons.

**Impact.** A reader using the interpretation to decide whether a check failed gets different answers depending on the section, including the wrong implementation or failing criterion.

**Suggested fix.** Reference the keyed current verdict and measured values in each interpretation, label any earlier version explicitly and test the statements when regenerating the studies.

**Related.** [EFA-053](#efa-053-the-dr-tmle-results-table-disagrees-with-the-measurements-it-cites) concerns the separate one-inconsistent-nuisance study. EFA-058 concerns case-control sampling. Correcting the attached support metadata would leave these paragraphs unchanged.

See the [all returned limits](external-follow-up-audit/D-limits-results.md) and [independent source check](external-follow-up-audit/reviews/D-limits-challenge.md).

---

### EFA-078: The foldwise DR-TMLE guide points to a retired pilot note on the pooled row

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Stratified DR-TMLE, pooled and foldwise reduced regressions
- **Location:** [`docs/technical-reference/method-evidence/dr-tmle-foldwise.md`, Limitations, line 267](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/dr-tmle-foldwise.md#L267) says “Support row `D03` states this limit”. [`tests/studies/drtmle_foldwise_properties.py:69–73`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/drtmle_foldwise_properties.py#L69-L73) repeats the pointer.

**What is wrong.** The reference promises to locate the 200-draw sizing pilot on D03. That row now cites the subsequent study. Neither current row prints the pilot.

**Why it is wrong.** [The pilot constants](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/drtmle_foldwise_properties.py#L330-L339) give marginal and V=1 foldwise biases 0.2905 and 0.3035 SD at n=2,000. Commit `05417fd71d` explicitly replaced this D03 line with the registered study reading. [D03](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L2114-L2129) covers pooled reduction and discusses the later default. [D13](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L2299-L2324) covers the foldwise default with its own registered ladder.

**Reproduction.** The [seven calls](external-follow-up-audit/probes/D/limits.py) and [full responses](external-follow-up-audit/runs/evidence/limits.jsonl) are preserved. Compare responses 3 and 7 in the saved records and inspect the change with

~~~bash
git show 05417fd71d -- src/cleverly/_support_rows.py
~~~

**Observed and expected.** Both notes discuss the later 0.40, 0.27 and 0.20 SD marginal readings. The expected destination for the pilot is `STRATIFIED_TC_PILOT`. For current evidence the [stratified foldwise page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/stratified-dr-tmle-foldwise.md#L3-L13) identifies D13. Simply substituting D13 would still misidentify the pilot.

**Impact.** Readers tracing the sizing decision can mistake the subsequent registered results for the earlier pilot or look under the wrong reduction.

**Suggested fix.** Point directly to the pilot constants and identify D13 separately for the default's registered study.

**Related.** The old pointer predates the X151 regeneration. The pilot and the present D03/D13 routing agree with their own sources.

See the [all returned limits](external-follow-up-audit/D-limits-results.md) and [independent source check](external-follow-up-audit/reviews/D-limits-challenge.md).

---

### EFA-079: The longitudinal band placebo narrative understates the rejection count

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** REFUTE
- **Component:** LJ1 size evidence
- **Location:** docs/technical-reference/method-evidence/refuter-calibration-band.md:73,79, Result

**What is wrong.** The current Result paragraph says “11 (LJ1)” for a count of 12 in the same page’s generated table.

**Why it is wrong.** [Theory properties and Result](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/refuter-calibration-band.md#L68-L84) give 12 and 11 rejections respectively for the same 200 longitudinal trials. The [current property record](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/refuter_calibration_band/properties.csv#L4) has role positive, R=200, zero failed draws and rejection rate 0.06, hence 12/200. The 99% interval is [0.02510, 0.11708]. The parent of the latest change recorded 0.055, hence 11/200. These are separate file versions. The one-count difference within the current page cannot be explained by rounding or Monte Carlo uncertainty.

**Reproduction.** Inspect the pinned library with these commands.

~~~bash
git show HEAD:tests/canonical/refuter_calibration_band/properties.csv | sed -n '1,5p'
git show 589f2dfb60^:tests/canonical/refuter_calibration_band/properties.csv | sed -n '4p'
git show HEAD:docs/technical-reference/method-evidence/refuter-calibration-band.md | sed -n '71,82p'
~~~

The [predeclared cutoffs](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/refuter_calibration_band_properties.py#L1-L20) are at most 20 rejections and at least 38 detections. The [verdict builder](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/refuter_calibration_band_properties.py#L304-L310) uses the corresponding interval endpoints. Both count versions pass. PJ1 is 10/200. The stale-row controls are 49/50 for LJ1 and 50/50 for PJ1. The 1,000-draw primary concerns the PJ1 estimator alone. The empirical rejection rate is misstated in the narrative. The registered gross-miscalibration decision does not change. Source the prose from the keyed property record or refer to the table.

**Impact.** Readers using the prose would infer 5.5% instead of 6% rejection on the registered null. This one-trial difference leaves the gross calibration verdict intact.

**Suggested fix.** Derive the narrative count from the current LJ1 size property or refer readers to that table.

**Related.** EFA-012 concerns negative controls. See the [independent source review](external-follow-up-audit/reviews/G-band-challenge.md).

---

### EFA-080: The validation reference incorrectly promises a descriptive reading after a classifier change

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** REFUTE
- **Component:** Band-rank placebo eligibility
- **Location:** docs/technical-reference/validation-methods.md:4035–4038, The band-rank placebo

**What is wrong.** The reference says switching classifier alone disables the verdict. The implementation deliberately removed learner identity as a requirement.

**Why it is wrong.** [Refutation operations, The band-rank placebo](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L4035-L4038) says that “a banded user fit with another learner stays descriptive.” [Limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/refuter-calibration-band.md#L149-L153) explicitly allows another learner on a cross-fitted fit under the product-rate condition, while explaining that the cells did not measure that learner. Both cells did use `QuadraticLogistic` on the classifier route, recorded in [cells.csv](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/refuter_calibration_band/cells.csv#L1-L3) and [the fit constructors](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/refuter_calibration_band.py#L560-L605). The general reference describes an earlier eligibility rule.

The [configuration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/_interpretation.py#L194-L202) retains learner fingerprints for reporting. The [band-row factory](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/_interpretation.py#L1694-L1736) unpacks `_learners` and leaves them out of the scope. [The comparison](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/_interpretation.py#L1060-L1124) ignores those fingerprints. Its rule learner axis is distinct from the treatment learner. The in-sample adaptivity check cannot distinguish the five-fold arms. Neither fit's product rate is empirically tested by this comparison.

**Reproduction.** Inspect the pinned library with these commands.

~~~bash
git show 1b07c6f440 -- src/cleverly/validation/_interpretation.py
git show b97ccfca6e -- docs/technical-reference/method-evidence/refuter-calibration-band.md
git show HEAD:docs/technical-reference/validation-methods.md | sed -n '4035,4038p'
~~~

The first change removes the learner restriction under X129 PR 4. The second updates the study page, retaining the separate density exclusion. Holding the other scope fields fixed, a changed ordinary classifier alone cannot force a descriptive result. The validation reference should state the conditional extension and its evidence limits. Do not imply a different classifier was tested or its size was measured. The [unmeasured-learner caveat](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/_interpretation.py#L1547-L1553) appended on another family of rows is absent in the band-row sentence. The public result should make any reliance on that extension clear.

**Impact.** An analyst can expect a descriptive check and instead be eligible for a decision that relies on a rate assumption. The study did not measure the replacement learner. Eligibility alone says nothing about its error rate.

**Suggested fix.** Describe the cross-fitted extension and its assumptions in the reference and at the decision. Keep the classifier change distinct from changing the ratio method.

**Related.** EFA-012 concerns negative controls. See the [independent source review](external-follow-up-audit/reviews/G-band-challenge.md).

---

### EFA-082: The band placebo report describes treatment as both independent of covariates and dependent on them

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** REFUTE
- **Component:** Interpretation of a placebo with covariate-dependent treatment bounds
- **Location:** `src/cleverly/validation/refute.py:4981–4994` returns `(_PLACEBO_SENTENCE, extra if extra.endswith(".") else extra + ".")`. See also `src/cleverly/validation/_band_placebo.py:85–90` and `tests/studies/refuter_calibration_band.py:133–136,290–302,312–329`.

**What is wrong.** The shared condition says treatment is “independent of covariates and outcome”. The very next explanation says the placebo dose depends on covariates through the band. The first statement also travels with the calibration scope.

**Why it is wrong.** The [band-rank specification](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L4001-L4029) permutes positions. For PJ1, at a receiver with covariates w, the dose equals w₁ + .5w₂ + (2 + .75w₁)u. Holding w₁ and the distribution of donor positions u fixed, increasing w₂ by one shifts every possible received dose by .5. The intended point check can have a zero policy contrast while the dose still depends on covariates.

**Reproduction.** Run `python -B probes/G/density_review.py` per [the brief](external-follow-up-audit/briefs/G-density-review.md). The [published classifier control](external-follow-up-audit/runs/evidence/g-density-review.jsonl#L1) already shows both statements. Inspect the [longitudinal control](external-follow-up-audit/runs/evidence/g-density-review.jsonl#L5) too. This persists independently of the density verdict. A minimal reading using the probe's helpers is

~~~python
fit = original(True, band.draw_point(2400, seed=4103), "classifier", True, 4201)
report = refute(fit, tests=("placebo",), estimand="ate_policy[up vs natural course]",
                n_replicates=20, random_state=4303)
print(report["placebo"].conditions, report.summary().as_text())
~~~

**Impact.** An analyst may expect the check to remove a dependence the design deliberately retains and misread a rejection. The same summary explains the band, mitigating the error. No numerical discrepancy follows.

**Suggested fix.** Replace the generic independence sentence for banded fits with a description of the position draw, receiving band and relevant null. Preserve the warnings about confounding and model limitations.

**Related.** EFA-081 concerns verdict eligibility. Fixing that gate alone leaves this text on the published classifier.

---

### EFA-083: The cumulative-bound page misidentifies the learners tested

- **Severity:** S3
- **Confidence:** confirmed
- **Basis:** source and committed manifest.
- **Lens:** seam
- **Area:** DOCS
- **Component:** LTMLE and SDR, evidence for `g_bounds="auto"`
- **Location:** [Rate-based cumulative bound, What was tested](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/cumulative-bound-rate.md#L15-L25) line 21,
  [Accuracy against known truth](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/cumulative-bound-rate.md#L41-L46) line 46 and [Limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/cumulative-bound-rate.md#L268-L276) line 272.
  The generated description starts at [tests/studies/evidence/descriptions.py:18668–18671](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/evidence/descriptions.py#L18653-L18672).

**What is wrong.** The page says “`LTMLE` and `SDR` with the default learners”
and repeats that claim in its primary accuracy row and limitations.
The shipped defaults select Super Learner. The registered study explicitly
selects logistic and linear regression. The page correctly identifies the
default **bound**, but assigns the resulting evidence to the wrong learner
configuration.

**Why it is wrong.** The [study module](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/cumulative_bound_rate.py#L14-L23) calls its own logistic and
linear choices the “default stack” and spells them out in parentheses.
That is a plausible study-local meaning. The public page drops the
definition, uses “default learners” without qualification and simultaneously
says flexible learners remain untested. A reader following the
[estimator reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L130-L146) to this page can reasonably read “default”
as the package's documented [default learner](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/nuisance-learners.md#L78-L85). The
[historical fix plan](https://github.com/esbraun/cleverly-beta-plans/blob/778d1171348a096761655f646b39b4fef8f806c3/rows/X164/fixes/F5/plan.md#L62-L66) itself identifies that default as Super Learner.

| Check at the pin | Actual path |
| --- | --- |
| Leaving learner slots unset | [LTMLE](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L11882-L11899) and [SDR](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L12226-L12241) take `None`. The [outcome](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L9678-L9686) and [mechanism](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L9745-L9757) paths pass those slots to [resolve_learner](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/super_learner.py#L887-L942), whose empty fallback reaches `return SuperLearner(`. [LTMLE pseudo-outcomes](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L7525-L7534) use the same resolver. [SDR](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L12337-L12352) explicitly selects an unclipped regression Super Learner. |
| Study arms and primary accuracy row | Both the [arm loop](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/cumulative_bound_rate.py#L681-L691) and [primary row](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/cumulative_bound_rate.py#L736-L745) call the [same fit function](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/cumulative_bound_rate.py#L479-L506). It passes `outcome_learner=LogisticRegression(max_iter=1000)`, the same type for treatment and censoring, and `pseudo_learner=LinearRegression()`. The [committed manifest](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/cumulative_bound_rate/manifest.json#L85-L92) independently records all four choices. |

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

**Related.** X164-F5 motivated this study. [EFA-061](#efa-061-the-six-level-longitudinal-policy-study-misstates-the-nuisance-models-it-tested) concerns a
different six-level modified-policy study, its specification claims and
separate description entries. [X182-F15](library-audit-2026-12-06/findings/X182-F15.md) concerns long-horizon
pages and declared mechanisms. [X163-F10](library-audit-2026-12-06/findings/X163-F10.md) concerns the cost of
the genuine defaults. None corrects the cumulative-bound study page. See the [independent replay](external-follow-up-audit/R-long-X164-results.md).

---

### EFA-084: A forest labels the guide's custom risk ratio as a difference

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** PLOT
- **Component:** `result.contrast` to `plotting.forest`
- **Location:** `src/cleverly/estimators/base.py:1044–1053,1076–1100`, `src/cleverly/inference/results.py:875–900,932–955`, `src/cleverly/plotting/_forest.py:47–63,127–144,200–223`.

**What is wrong.** The [user guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/inference.md#L295-L323) builds the quotient of two risks both directly and with a log transform. For the second construction, the forest prints “Difference” and the same tick label as an actual subtraction. There is no qualifying note on the ordinary fit.

**Why it is wrong.** The [forest contract](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/plotting/_forest.py#L200-L223) distinguishes differences, ratios and means. The function returns the quotient on the reported scale. The transform determines the inference scale. The table stores `scale="difference"`, `interval_scale="log"` and `transform="log"`. The plot uses the default scale label even though the routine only knows the calculation is a smooth contrast. The transform-domain check suppresses an invalid zero reference but does not correct the label. Explicit ratio scale and a transform together are refused.

**Reproduction.** From the audit directory run `python -u -B -I probes/C/postfit_scalar.py 6bb62fc8928806a2ce20b09c33ead45a108a10aa` at that release. The short example uses [the same helpers](external-follow-up-audit/probes/C/postfit_scalar.py) in an ordinary session. [Scalar line 2](external-follow-up-audit/runs/C/postfit-scalar.jsonl#L2), seed 47610, n = 1,200, three folds. The probe supplies the analytic gradient for the guide's function.

```python
from probes.C.postfit_scalar import point, figure, Transform, np
r = point("means")
names = ["ey[1]", "ey[0]"]
logged = r.contrast(lambda x: x[0]/x[1], names, transform=Transform.log(),
                    gradient=lambda x: np.array([1/x[1], -x[0]/x[1]**2]))
diff = r.contrast(lambda x: x[0]-x[1], names, gradient=lambda x: np.array([1., -1.]))
for e in (logged, diff, r.ratio(*names)):
    print(figure(e))
```

| Calculation | Observed axis | Tick | Printed value |
| --- | --- | --- | --- |
| Custom quotient | Difference, linear | contrast(ey[1], ey[0]) | 1.541 [1.305, 1.819] |
| Actual subtraction | Difference, linear | contrast(ey[1], ey[0]) | 0.155 [0.097, 0.212] |
| Built-in RR | Ratio (log scale), log | rr | 1.541 [1.305, 1.819] |

The capped, greedy and two-visit custom quotients also read “Difference” at 1.525, 1.517 and 1.99 respectively, including after loading the parent. The greedy plot properly withholds its interval.

**Impact.** An exported figure can turn a multiplicative comparison into a purported additive effect. The displayed numbers agree with their calculations. The label is the defect. The caller can avoid it with `ratio`.

**Suggested fix.** Use a neutral contrast label when the meaning of a user function is unknown. Show the built-in ratio route for a ratio plot in the example. A log interval alone cannot establish that the quantity is a ratio.

**Related.** EFA-062 concerns the estimator name on a longitudinal reference fit. EFA-021 concerns dose band warnings. Neither addresses the reported quantity of a scalar contrast. See the [independent assessment](external-follow-up-audit/reviews/C-postfit-challenge.md).

---

### EFA-085: The technical reference omits the explicit null needed to match log-transform p-values

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** transformed parameters and default Wald tests
- **Location:** `docs/technical-reference/inference.md:1238–1255`, `src/cleverly/inference/results.py:827–831,865–900`, `src/cleverly/inference/influence.py:2351–2383,2460–2474`.

**What is wrong.** The [technical reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1238-L1255) says `Transform.log()` and `scale="ratio"` give the same p-value “bit for bit”. It omits the explicit common null used for this comparison. The next paragraph gives different defaults.

**Why it is wrong.** A ratio defaults to 1. The transformed difference-scale call defaults to 0, where the log is undefined. The [actual test](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_contrast_conveniences.py#L614-L622) explicitly uses `logged.wald_test(null=1.0)`. The user guide correctly explains this restriction.

**Reproduction.** Continue EFA-084, [scalar line 2](external-follow-up-audit/runs/C/postfit-scalar.jsonl#L2).

```python
declared = r.contrast(lambda x: x[0]/x[1], names, scale="ratio",
                      gradient=lambda x: np.array([1/x[1], -x[0]/x[1]**2]))
print(declared.pvalue, r.ratio(*names).pvalue, logged.wald_test(null=1.).pvalue)
print(logged.to_frame()["p_value"])
print(logged.pvalue)
```

The built-in ratio and explicit-null values are about 7.6307841e−7. The custom table has NaN and the last call raises `ValueError` with explicit-null advice. The worker used the built-in ratio as the numerical comparator. The direct `contrast(..., scale="ratio")` comparison is established here by the source's scale branch and test, without a separate worker call. No last-digit discrepancy is claimed.

**Impact.** A reader expecting interchangeable default p-values can obtain a missing table cell or a failed access. The refusal is correct.

**Suggested fix.** Qualify the p-value equivalence with the explicit common null of 1 in the reference and docstring.

**Related.** C-108 concerns forest meaning. This qualification remains necessary even if plotting changes. See the [independent assessment](external-follow-up-audit/reviews/C-postfit-challenge.md).

---

### EFA-086: A doubled trial projection still claims an interval for the original projection

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** adaptive TMLE smooth contrasts, support reason and forest notes
- **Location:** `src/cleverly/estimators/atmle_result.py:491–532,826–842`, `src/cleverly/inference/results.py:875–899`, `src/cleverly/_support.py:253–311`, `src/cleverly/_inference_status.py:2057–2062`.

**What is wrong.** A transformed estimate inherits the parent sentence “The interval covers the working-model projection of the trial effect.” It also retains the claim about covering the trial effect itself under the approximation condition. Both appear on the doubled contrast in `to_frame().support_reason` and `plotting.notes`.

**Why it is wrong.** The [method](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/atmle_result.py#L491-L532) returns a function of the input with delta-method inference. For a projection θ and h(θ) = 2θ, the interval targets 2θ. It still depends on the selected working model. Copying the original unconditional target description changes the meaning of that interval. The experimental label and `working_model_projection` status themselves are appropriate.

**Reproduction.** From the audit directory run `python -u -B -I probes/C/postfit_scalar.py 6bb62fc8928806a2ce20b09c33ead45a108a10aa` at that release. The short example uses [the same helpers](external-follow-up-audit/probes/C/postfit_scalar.py) in an ordinary session. [Scalar lines 7–8](external-follow-up-audit/runs/C/postfit-scalar.jsonl#L7-L8), seed 19, 200 trial members and 2,000 external controls, trial population for both forms.

```python
from probes.C.postfit_scalar import trial, figure, np
for form in ("cv", "pooled"):
    r = trial(form)
    e = r.contrast(lambda x: 2*x[0], ["ate"], gradient=lambda x: np.array([2.]))
    print(r["ate"].ci, e.ci, e.to_frame()["support_reason"].iloc[0], figure(e)["notes"])
```

| Form | Parent and interval | Doubled and interval |
| --- | --- | --- |
| CV | 0.648495 [0.361314, 0.938872] | 1.296991 [0.722627, 1.877745] |
| Pooled | 0.657964 [0.373243, 0.945737] | 1.315929 [0.746487, 1.891474] |

The identity control preserves the point, curve and variance. Doubling gives twice the point and curve, four times the variance and twice the endpoints. The explanation remains literal for the identity only. This is an algebraic target comparison. It provides no empirical coverage estimate.

**Impact.** A reader given the derived result alone can attribute a rescaled or otherwise transformed interval to the original trial effect. The default tick `contrast(ate)` does not identify the multiplier.

**Suggested fix.** Refer to the specified function of the projection in the derived reason, including the corresponding conditional interpretation for the same function of the trial effect. Retain the experimental status and approximation caution.

**Related.** EFA-008 concerns assessment of the model inventory. EFA-015 and EFA-018 concern selective enrollment evidence. This result concerns neither model checks nor the study law. See the [independent assessment](external-follow-up-audit/reviews/C-postfit-challenge.md).

---

### EFA-087: The longitudinal table drops simultaneous limits that the point table exports

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** LONG
- **Component:** `LongitudinalResult.to_frame()`
- **Location:** `src/cleverly/longitudinal/estimator.py:4041–4080` and `src/cleverly/estimators/base.py:1497–1533`.

**What is wrong.** A three-plan result includes the simultaneous intervals in its summary and band object. The exported frame contains only the pointwise intervals. The corresponding point-treatment export includes both sets.

**Why it is wrong.** The [longitudinal docstring](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L4041-L4080) describes the columns as those a point-treatment fit reports under the same names. It builds rows from individual estimates. The [point implementation](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/base.py#L1525-L1533) also joins the result's simultaneous bounds by estimand. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/inference.md#L244-L272) distinguishes the pointwise and joint readings. Even if the docstring refers only to common column names, this is a sibling export inconsistency.

**Reproduction.** From the audit directory run `python -u -B -I probes/C/postfit_scalar.py 6bb62fc8928806a2ce20b09c33ead45a108a10aa` at that release. The short example uses [the same helpers](external-follow-up-audit/probes/C/postfit_scalar.py) in an ordinary session. [Scalar lines 2, 3 and 5](external-follow-up-audit/runs/C/postfit-scalar.jsonl#L2-L5), seed 47610, `simultaneous=True` on each fit.

```python
from probes.C.postfit_scalar import point, panel
for r in (point("means"), point("truncated"), panel()):
    print(r.simultaneous.bands, r.to_frame(), r.summary())
```

For “always”, `ci_lower` and `ci_upper` are 0.572349 and 0.706380. The experimental simultaneous interval is [0.556340, 0.719702]. Neither `simultaneous_lower` nor `simultaneous_upper` appears on any panel row. Both columns match the band exactly for each point fit, including the experimental one. The difference holds before and after save/load. These data come from the completed scalar snapshot, independent of the trajectory error.

**Impact.** A downstream table reader comparing several plans has no joint limits in the export and may use narrower individual intervals. The individual limits are correctly computed and labelled. The joint limits remain available from `result.simultaneous`.

**Suggested fix.** Carry the band limits by parameter key and distinguish band support from individual support. Document the columns and expected treatment of any excluded row.

**Related.** EFA-022 covers an exported dose band carrying only pointwise support. Here the longitudinal endpoints themselves are absent. EFA-046 concerns the support label of a separately constructed repeated band. See the [independent assessment](external-follow-up-audit/reviews/C-postfit-challenge.md).

---

### EFA-088: Point contrasts receive measured support for two unmeasured functions of arm risks

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** `TMLEResult.contrast()` for two supported binary counterfactual means
- **Location:** `src/cleverly/_support_rows.py:178–180,210–211,356–373` adds `kinds = kinds | {"derived"}`. `src/cleverly/estimators/base.py:1133–1152` calls `smooth_contrast`. `src/cleverly/inference/results.py:795–807,875–899` uses `combine_support((estimates[key].support for key in chosen), kind=support_kind)`. See also `src/cleverly/_support.py:291–324,1902–1915,3503–3511`.

**What is wrong.** The row licenses differences and ratios of arm means because the studies measured those questions. The support check receives the input records and the common kind `derived`. It has no information about the requested function. Both the reciprocal risk difference and the excess fraction relative to the intervention risk return “Row T02.binary covers this configuration.” The only qualification concerns learner convergence. The limits are empty. Both exported estimates read `supported`, and neither summary identifies a gap in the interval evidence.

**Why it is wrong.** [Read the support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L228-L265) asks whether a simulation checked the interval and includes the question in the setup. It expressly includes values computed from other estimates. [Labels of ratios and other derived estimates](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L289-L296) describes the two necessary conditions, supported inputs and a row granting the derived kind. Both conditions hold here. The problem is the scope of that grant. Its [rationale](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L178-L180) relies on a difference or ratio being the same estimand as a measured P1 or P2 quantity. The two functions below fall outside that rationale.

The actual support objects cite exactly two studies.

| Study | Declaration and committed evidence | What the evidence covers |
| --- | --- | --- |
| `canonical-cvtmle` | `tests/studies/canonical_cvtmle.py:84–90` imports the list in `tests/studies/canonical_tmle.py:43–50`. See [binary summary](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/tmle3_cvtmle/summary.csv#L2-L11) and `tests/canonical/tmle3_cvtmle/properties.csv:11`. | ATC, ATE, ATT, both arm means, observed mean, OR, PAF, PAR and RR. The separate [calibration cell](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/stacked-point-treatment-cv-tmle.md#L123-L125) targets an ATE. |
| `default-simultaneous-bands` | `tests/studies/default_bands.py:58–59,232`, [default-fit summary](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/default_bands/summary.csv#L2-L8) and `tests/canonical/default_bands/properties.csv:14–15`. The band cell is mapped at `src/cleverly/_support_rows.py:9344–9347`. | ATC, ATE, ATT, both arm means, OR and RR, with a joint band and pointwise control. |

The measured [population attributable fraction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/targets/builtin.py#L666-L685) divides by the observed mean. Our excess fraction divides by the mean under treatment. The two questions differ even though both report a fraction.

One possible defense is that each function is a re-expression of a measured effect. The [delta-method construction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1229-L1255) explains how to compute a new interval. The actual intervals rule out an appeal to simply relabeling measured confidence sets. The ordinary risk difference interval starts below 0.1 and stays positive. Its reciprocal image ends **above 10**, while the new upper limit is **8.81024**. The RR interval ends below 1.82, so its image under `1 - 1/RR` ends below 0.451. The new upper limit is **0.45856**. Both derived frames explicitly report identity-scale limits. No additional validation of either interval appears in the cited evidence. The severity rests on the affirmative label under audit §§3, 6 and 9. No observed undercoverage is claimed.

**Reproduction.** From the audit directory run `python -u -B -I probes/C/contrast_review.py 3b81765e9029ae4538904b7683f6dccc1543354f` on [this release](external-follow-up-audit/briefs/C-contrast-review.md) or use the example below with the pinned library. The same seeded builder is used in EFA-089.

```python
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
import cleverly as cl

def point(**options):
    seed = 47610
    g = np.random.default_rng(seed)
    w, z = g.standard_normal((2, 1200))
    a = g.binomial(1, expit(.65*w - .4*z))
    y = g.binomial(1, expit(-1 + .75*a + .5*w - .5*z))
    study = cl.CausalStudy(pd.DataFrame(dict(A=a, W=w, Z=z, Y=y)),
        design=cl.PointTreatment(treatment="A", outcome="Y", adjustment=("W", "Z")))
    model = lambda: LogisticRegression(random_state=seed, max_iter=1000)
    return study.estimate(cl.CounterfactualMean(), n_folds=3, simultaneous=True,
        random_state=seed, n_jobs=1, outcome_learner=model(), treatment_learner=model(), **options)

names = ["ey[1]", "ey[0]"]
for r in (point(), point(g_bounds=(.35, .65))):
    for e in (r.contrast(lambda p: p[0]-p[1], names), r.ratio(*names),
              r.contrast(lambda p: 1/(p[0]-p[1]), names,
                         name="number per extra event", scale="level"),
              r.contrast(lambda p: (p[0]-p[1])/p[0], names,
                         name="excess fraction", scale="fraction")):
        print(e.name, e.psi, e.ci, e.support, e.to_frame()["support"].iloc[0])
```

[Ordinary records 2–9](external-follow-up-audit/runs/C/contrast-review.jsonl#L2-L9) give risks 0.442760 and 0.287395. [Capped records 11–18](external-follow-up-audit/runs/C/contrast-review.jsonl#L11-L18) give 0.439653 and 0.288387. Both pairs are positive and separated. The extra functions are smooth in a neighborhood of both fitted pairs.

| Function | Ordinary point and 95% interval | Observed / expected label on ordinary | Capped point and 95% interval | Capped label |
| --- | --- | --- | --- | --- |
| Difference | 0.155365 [0.097372, 0.211783] | supported / supported for this target | 0.151266 [0.099750, 0.201650] | experimental |
| Native RR | 1.540597 [1.305149, 1.818520] | supported / supported for this target | 1.524526 [1.316169, 1.765867] | experimental |
| Reciprocal difference | 6.436464 [4.062687, 8.810241] | supported / experimental | 6.610855 [4.381219, 8.840491] | experimental |
| Excess fraction | 0.350901 [0.243246, 0.458556] | supported / experimental | 0.344058 [0.247662, 0.440454] | experimental |

The controls isolate target eligibility. The tighter propensity cap withdraws support from all seven derived records, including both extra functions, and supplies the truncation reason. On the ordinary fit the reciprocal summary and fraction summary discuss the t reference. Their forest notes contain respectively no note and a note about the off-axis zero. Neither explains the unmeasured interval. No claim here adjudicates other eligibility dimensions such as fold count or sample size.

The [independent check](external-follow-up-audit/reviews/C-derived-review.md) changed the law, seed, fit and function. It asked about at least one event in two independent draws, a difference of risks computed as $(a-b)(2-a-b)$. [The estimate](external-follow-up-audit/runs/C-derived-review/probe.jsonl#L6-L12) was 0.166138 [0.103036, 0.229241] with T01.binary support. Equal differences of 0.2 gave 0.28 and 0.16, so the effect cannot be inferred from an ordinary difference alone.

The first probe captured warnings on the fit, outside the subsequent contrast calls. The [fixed replay](external-follow-up-audit/CD-reproduction.md) matched all 14 contrasts and captured no contrast warning. The independent probe captured those calls too and saw no warning. It reproduced the mechanism on T01.binary without repeating the exact T02.binary fit.

The independent SE diagnostic failed its relative tolerance of $10^{-6}$. Projecting the covariance matrix of the two separately corrected arms gave 0.03208762. The [documented contrast rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L356-L364) instead uses the smaller effective arm count after projection. This reconstructs 0.032093006883 against 0.032093006884 returned. The evidence supports a label defect. It gives no indication here of an error in the corrected standard error.

**Impact.** A recipient can treat the 4.06–8.81 range for people per extra event as simulation-checked. The two studies cited by the estimate give no such evidence. The calculation can be useful with a clear statement about the limits of its validation.

**Suggested fix.** Grant measured support to identified functions and interval constructions with matching evidence. For other callables, return experimental support while preserving evidence about the input estimates separately.

**Related.** X162-F1 and EFA-042 concern lower-level mediation helpers with missing row IDs. The public point route here has a matched row with an overbroad grant. CDR-008 concerned loss of provenance on repeated longitudinal contrasts. The [initial challenge](external-follow-up-audit/reviews/C-postfit-challenge.md) also distinguishes other direct-target and malformed-input cases. No change in theory, learner certification or hard refusal is needed to narrow the claim.

---

### EFA-089: The point table exports simultaneous limits without their separate support label

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** `TMLEResult.to_frame()` with `simultaneous=True`
- **Location:** `src/cleverly/estimators/base.py:1514–1533` builds `rows = [estimate.to_dict() for estimate in self.estimates.values()]` and adds `simultaneous_lower` and `simultaneous_upper`. See `src/cleverly/_support.py:223–243,4765–4800` for band eligibility.

**What is wrong.** A point frame can hold an experimental simultaneous band alongside two `supported` rows. The only support field describes the individual estimates. Nothing in the table or pandas metadata identifies which band has validation evidence.

**Why it is wrong.** The [band guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/inference.md#L244-L272) distinguishes pointwise and simultaneous evidence. The [label inventory](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L274-L281) directs readers to `result.simultaneous.support`. Both the object and summary report the experimental status correctly. The defect is confined to the information available to a table recipient. There is no affirmative stored claim that the identity band is supported.

**Reproduction.** Use the seeded `point` definition and [command](external-follow-up-audit/briefs/C-contrast-review.md) from EFA-088. Compare [ordinary line 2](external-follow-up-audit/runs/C/contrast-review.jsonl#L2), [identity line 10](external-follow-up-audit/runs/C/contrast-review.jsonl#L10) and [cap line 11](external-follow-up-audit/runs/C/contrast-review.jsonl#L11).

```python
for r in (point(), point(band_scale="identity"), point(g_bounds=(.35, .65))):
    f = r.to_frame()
    bounds = f[["simultaneous_lower", "simultaneous_upper"]].to_numpy()
    actual = np.array([r.simultaneous.bands[k] for k in f.estimand])
    print(set(f.support), r.simultaneous.support, list(f), f.attrs)
    print(np.array_equal(bounds, actual), np.array_equal(bounds, actual[::-1]))
    print(r.summary())
```

| Fit | Both point labels | Band object | Exported band for treatment 1 | Separate band label or reason |
| --- | --- | --- | --- | --- |
| Default logit | supported | supported | [0.394308, 0.492326] | absent |
| Identity band only | supported | experimental | [0.393595, 0.491924] | absent |
| Capped propensity | experimental | experimental | [0.395185, 0.485112] | absent |

Changing only the band scale preserved the individual values, intervals and labels exactly. The frame still had the same 15 columns and empty attributes. Its `interval_scale="range_logit"` describes the point interval. The band object cited the unmeasured identity option, and the summary expressly called the bands experimental. Neither fit emitted or retained a warning. The cap control changed both point and band values. It added the point reason and evidence columns, and emitted and retained the same truncation warning for 44.1% of units (529 of 1,200 in the summary). All three exports matched the stored limits by name exactly. The reversed pairing failed all three comparisons. Expected an independent band label beside the exported limits.

The [independent check](external-follow-up-audit/reviews/C-derived-review.md) varied the multiplier on an in-sample T01.binary fit. [Mammen versus Rademacher](external-follow-up-audit/runs/C-derived-review/probe.jsonl#L13-L16) changed the band from supported to experimental while both arm labels stayed supported. The table preserved the endpoints without their separate eligibility.

**Impact.** A table shared without its parent object can make a joint comparison look as well validated as each separate risk.

**Suggested fix.** Export band eligibility and the experimental reason alongside simultaneous limits, identifying excluded rows where necessary.

**Related.** EFA-022 has the same handoff risk in a separate dose implementation at `src/cleverly/estimators/dose_response.py:684–705`. X148-F2 concerned family schemas and absent dose point labels. EFA-087 concerns omitted longitudinal endpoints. EFA-046 concerns support calculation for a separately constructed band.

---

### EFA-090: Derivative C-TMLE grants ATE evidence to arm means and direct ratios

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** `CTMLE(strategy="derivative")`, C10.in_sample, C10.stacked, C10.multi_arm, C10.missing_outcome and C10.clustered
- **Location:** `src/cleverly/_support_rows.py:2552–2598` grants `families=("P1", "P2")` on the three-arm row and `families=("P1",)` on the other four. `src/cleverly/_support.py:1903–1915,1968–1985` puts `"ey": "P1"` with ATE and `"rr": "P2"` with OR.

**What is wrong.** Twelve supported intervals cite only `ctmle-derivative` outside its scored targets. These are ten arm means and the direct RR and OR for arm 1 versus 0. The label omits any target restriction.

**Why it is wrong.** The [derivative adapter](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/ctmle_derivative_properties.py#L180-L181) selects `"ate[1.0 vs 0.0]" if self.law.k > 2 else "ate"`. Lines 326, 340–358 and 392–394 assign and read that estimand. The [primary constructor](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/canonical_ctmle_derivative.py#L278-L295) asks for `estimands=("ate",)` as well. The declared pair and pipeline comparisons are binary in-sample ATE comparisons. The [property rows](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/ctmle_derivative/properties.csv#L2-L13) include the five corresponding designs at n = 2,000, R = 2,400. The multi-arm difference has coverage 0.949583 and SE ratio 0.999049. No second derivative study was located for these levels or ratios.

An error shared by both risks can cancel in the difference while changing both levels, their ratio and the ratio of their odds. Fitting the constituent means and checking the difference cannot establish that the [promised coverage check](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L228-L240) occurred for those other questions.

**Reproduction.** With the library checkout as `$root`, run `python -u -B -I probes/D/arm_scope.py "$root"` from the audit directory. See [the seeded fixtures](external-follow-up-audit/D-arm-results.md#reproduction-conditions) and [records 1–7](external-follow-up-audit/runs/evidence/arm-scope.jsonl#L1-L7). The script reuses the property laws, design, learners, bounds, internal lasso selection and split settings. The target request varies.

~~~python
cells = {c.cell: c for c in props.cells()
         if c.family in ("interval_calibration", "clustered_inference")}
for request in [("ate", "ey"), ("rr",), ("or",)]:
    r = check_derivative(cells["multi_arm"], request)
    for name, e in r.estimates.items():
        print(name, e.psi, e.ci, e.support)
~~~

Expected support for the measured ATE and experimental labels or an explicit lack-of-measurement qualification for the other targets. Observed all five entries below supported with empty limits.

| Three-arm estimate | Estimate [interval] |
|---|---|
| ATE 1 vs 0 | 0.160982 [0.104841, 0.215664] |
| EY0 | 0.414473 [0.377868, 0.452047] |
| EY1 | 0.575455 [0.532187, 0.617597] |
| RR 1 vs 0 | 1.388402 [1.238520, 1.556422] |
| OR 1 vs 0 | 1.914866 [1.524553, 2.405106] |

The four outputs reading arm 2 (its mean and ATE, RR, OR versus 0) are experimental under F44, about 89 effective rows against a 160 floor. No unsupported assurance was observed on those targets. Records 4–7 all issued supported intervals for the following estimates.

| Binary design | ATE | EY0 | EY1 |
|---|---:|---:|---:|
| In sample | 0.151016 | 0.413221 | 0.564238 |
| Stacked | 0.151797 | 0.412321 | 0.564118 |
| Missing outcome | 0.160476 | 0.393439 | 0.553915 |
| Clustered | 0.112545 | 0.451042 | 0.563587 |

**Plausibility and limits.** All seven fits warn about the internal L1 propensity procedure superseding the supplied learner. The existing in-sample and cluster qualifications concern other features. None describes the target gap. These are direct public requests on the calibration laws, without any custom function, post-fit contrast, changed penalty pair or hypothetical third-arm overlap. The finding is about the stated scope of validation. The probes establish no numerical failure.

[Independent C10 challenge](external-follow-up-audit/reviews/D-derivative-review.md). Seed 420613 reversed which pair cleared F44. At that seed the measured 1 vs 0 comparison received an experimental label under F44, so that control failed. Both the directly requested RR and OR for 2 vs 0 were supported. Keep the experimental derived 1 vs 0 ratios separate. The direct constructor alone establishes this issue. See [the fixed replay](external-follow-up-audit/CD-reproduction.md).

**Impact.** Users can report an absolute risk, risk ratio or odds ratio as coverage-checked by the derivative study, including on its own three-arm design.

**Suggested fix.** Limit C10 to the measured contrast for each design until direct evidence is registered for each additional target.

**Related.** EFA-088 concerns arbitrary functions passed to `TMLEResult.contrast()` and the `derived` grant on T02.binary. Here the constructor requests `rr` or `or` alone and C10.multi_arm expressly grants P2. Restricting the custom-contrast route would leave these requests. EFA-034 and EFA-036 concern different ordinary TMLE options. EFA-076 concerns a stale historical reading for C10.in_sample.

---

### EFA-091: Fold-targeted CV-TMLE grants both arm means the ATE study's support

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** T04, two-fold point TMLE with fold targeting and fold evaluation
- **Location:** `src/cleverly/_support_rows.py:393–401`, `families=("P1",)`, `splitting=("fold_targeted_evaluated",)`. `src/cleverly/_support.py:1903–1915,1968–1985` maps both level and difference requests to P1.

**What is wrong.** Both EY0 and EY1 name `fold-targeted-cvtmle` as their sole support. This study scores the ATE.

**Why it is wrong.** The [primary study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/fold_targeted_cvtmle.py#L37-L56) declares `SUPPORTED = ("ate",)`. Its [committed summary](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/zepid_cvtmle/summary.csv#L1-L3) reports Python ATE coverage 0.958125 at n = 1,000 over 1,600 paired draws. The generated-fold property tests use `fold_targeted_cvtmle_properties.py:28–33,45–57`, `cvtmle_properties.py:41–101` and `evidence/properties.py:255` under `tests/studies/`. They use the ATE default, including on the bounded-law and overfitting cells. The other explicit fold-targeting study, `learned_rule_compositions`, reads `ey_learned_rule[learned rule]` through `_learned_rule_compositions_law.py` and `_learned_rule_law.py`. That is a different intervention. A pooled targeting study changes the update. Neither supplies the two fixed-arm checks promised for this fit.

**Reproduction.** With the library checkout as `$root`, run `python -u -B -I probes/D/arm_scope.py "$root"` from the audit directory. See [the seeded fixtures](external-follow-up-audit/D-arm-results.md#reproduction-conditions) and [records 8–9](external-follow-up-audit/runs/evidence/arm-scope.jsonl#L8-L9), n = 1,000.

~~~python
settings = dict(cross_fit=True, cv_evaluation=True, n_folds=2, targeting_scheme="fold")
r = simple(("ate", "ey"), **settings)
for name, e in r.estimates.items():
    print(name, e.psi, e.ci, e.support)
simple(("rr",), **settings)
~~~

Expected support for ATE only or an explicit qualification on the levels. ATE 0.032461 [−0.028580, 0.093501], EY0 0.522077 [0.478499, 0.565323] and EY1 0.554538 [0.510626, 0.597615] all returned supported with empty limits. No warnings. RR raises `CapabilityError` X61 because the nonlinear averaged score is unsolved. That boundary works.

**Plausibility and limits.** The fixture checks the public split and target routing. It does not recreate the zEpid-supplied partition or its law. The ATE can conceal common arm errors. The two estimated levels can be sensible while their separate calibration remains untested.

The [independent study-law reconstruction](external-follow-up-audit/reviews/D-few-review.md) at n=1,000 gave T04 arm risks 0.552650 and 0.342119. Both received support and the separate and joint requests agreed exactly. No warning appeared. See [the fixed replay](external-follow-up-audit/CD-reproduction.md).

**Impact.** A two-fold CV-TMLE analyst can cite an ATE comparison as the validation of either treatment's absolute event risk.

**Suggested fix.** Restrict T04 support by estimand or supply and cite separate fold-targeted arm-mean checks.

**Related.** EFA-049 addresses a pooled result citing a fold-targeted study. Here targeting and evaluation are both within fold and the study's target is the problem. EFA-090 shares the P1 grouping but has separate rows, estimators and study contracts.

---

### EFA-092: T11 points arm-mean users to a study of the difference

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** T11.in_sample, T11.stacked, T11.fold_evaluated arm-mean citations
- **Location:** `src/cleverly/_support_rows.py:483–505` assigns `["clustered-few-cluster-tmle"]` to P1. Lines 8831–8849 describe separate floor-setting studies and say each “licenses none and moves no label”.

**What is wrong.** Five supported level intervals give a reader only the clustered contrast study in `evidence`. The two studies that directly check the arm means in these families are missing from their explanation.

**Why it is wrong.** The [cited adapter](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/clustered_few_cluster_properties.py#L114-L119) selects ATE on all three point paths. Lines 181 and 220–233 read only that estimate. The [support guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L228-L240) promises to name the study checking the user's kind of interval. The contrasts do not answer a level question. There is substantial positive evidence elsewhere.

| Estimated propensity, equal10_arms, J = 30 | [few_cluster_arm_means/properties.csv](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/few_cluster_arm_means/properties.csv), R = 6,000, EY0 / EY1 | [few_cluster_point_estimands/properties.csv](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/few_cluster_point_estimands/properties.csv), R = 8,000, EY0 / EY1 |
|---|---|---|
| In sample | 2021, 2201 · 0.95950 / 0.96233 | 23654, 23969 · 0.95925 / 0.95988 |
| Stacked | 3811, 4031 · 0.96517 / 0.96767 | 73244, 73559 · 0.96413 / 0.96463 |
| Fold evaluated | 1482, 1552 · 0.96550 / 0.96733 | 5845, 5985 · 0.96363 / 0.96350 |

Entries give line numbers and committed coverages. All twelve positive `t_reference` cells passed at n = 300, with five folds where split. Both arms carry the cluster effect in this law. For example, line 4028 of the first file gives coverage 0.73167 on the stacked EY1 IID control against 0.96767 on its clustered positive. The [arm study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/few_cluster_arm_means.py#L11-L40) describes the laws and counts. The [property adapter](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/few_cluster_arm_means_properties.py#L10-L22) explains the gates. The [registry rationale](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L8831-L8849) distinguishes setting `POINT_ESTIMAND_FLOORS` from licensing a support row.

**Reproduction.** With the library checkout as `$root`, run `python -u -B -I probes/D/arm_scope.py "$root"` from the audit directory. See [the seeded fixtures](external-follow-up-audit/D-arm-results.md#reproduction-conditions) and [records 10–12](external-follow-up-audit/runs/evidence/arm-scope.jsonl#L10-L12), 30 clusters of ten.

~~~python
for cross, cv in [(False, False), (True, False), (True, True)]:
    r = simple(("ate", "ey"), clustered=True, cross_fit=cross,
               cv_evaluation=cv, n_folds=5)
    for name, e in r.estimates.items():
        print(name, e.psi, e.ci, e.support)
~~~

Expected level-specific evidence or an explanation of which study sets each floor. All supported levels cite only `clustered-few-cluster-tmle`. No warnings.

| Path | EY0 [interval] | EY1 [interval] | ATE control |
|---|---|---|---|
| In sample | 0.506981 [0.412194, 0.601768] | 0.636425 experimental F44 | 0.129444 experimental F44 |
| Stacked | 0.505449 [0.411312, 0.599586] | 0.637206 [0.551992, 0.722419] | 0.131757 supported |
| Fold evaluated | 0.505449 [0.407047, 0.603851] | 0.637206 [0.546037, 0.728374] | 0.131757 supported |

**Plausibility and limits.** The public fixture tests routing on equal clusters. It does not replay the latent law. The in-sample F44 reason reports about 132 effective rows against 160. The limits do warn that the cited study predates the leverage adjustments and awaits rerun, and describe cluster sizes and imbalance. The stacked limits mention the adaptive learner study. These qualifications leave out the source of the arm-mean evidence. Direct registered checks refute S1 for unmeasured levels on the challenged designs. They do not independently authorize changing the support label or extending it to smaller J.

In the [independent check](external-follow-up-audit/reviews/D-few-review.md), all 35 comparisons matched and all planted changes were detected. At 20 clusters the in-sample check did not reproduce the original supported control-arm label seen at 30. The separate 30-cluster evidence supports the measurements. The concern is how the user can trace them. See [the fixed replay](external-follow-up-audit/CD-reproduction.md).

**Impact.** An analyst trying to verify the supported arm means can find only contrast measurements in the named study, and may miss both the measured levels and the basis of the floors.

**Suggested fix.** Explain the arm-mean floor evidence alongside the row's existing citation, separately identifying its role and the pending rerun.

**Related.** X54 parts (k) and (l) supply the counterevidence. EFA-055 concerns coverage under concentrated treatment benefit, a different question.

---

### EFA-093: Empty survival guard gives ordinary hazard risks the corrected engine's validation

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** `SurvivalDRTMLE(guard=())` with estimated mechanisms, G51.estimated
- **Location:** `src/cleverly/longitudinal/drift.py:1588–1589,1663,1931–1935,2001–2005` fixes `_support_engine` at `("drtmle", "univariate")` even on `return super()._hazard_block(`. `src/cleverly/_support_rows.py:7852–7908` assigns the drift study by engine.

**What is wrong.** Disabling the drift correction leaves both issued ordinary hazard risk intervals supported by the drift-corrected study's coverage, calibration and iteration-limit frequencies. The corrected study directly checks both risks and their difference for its own algorithm. The two uncorrected risk intervals have no corresponding calibration. The difference alone has separate ordinary hazard evidence.

**Why it is wrong.** The [public argument](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/drift.py#L1588-L1589) says “`()` runs hazard `LTMLE`”. The [registered study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/survival_dr_tmle.py#L33-L36) explicitly distinguishes the reported hazard comparison. Lines 208–234 use the same learners and folds. The [primary tests](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/survival_dr_tmle/performance-tests.csv#L8-L10) score the corrected engine on all three targets over 6,000 draws per cell. The [paired table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/survival_dr_tmle/paired-difference.csv#L8-L10) includes the hazard point estimates in RMSE and paired differences. It gives no hazard interval coverage. Such point comparisons cannot justify reporting the corrected fit's calibration as the disabled algorithm's evidence.

**Reproduction.** Run `python -u -B -I probes/D/guard_scope.py "$root"` from the audit directory with the library checkout as `$root`. See [the seeded fixtures](external-follow-up-audit/D-arm-results.md#reproduction-conditions) and [records 1–3](external-follow-up-audit/runs/evidence/guard-scope.jsonl#L1-L3). Same L-S sample, t = 5, estimated nuisance functions, ten folds and study bounds.

~~~python
from tests.studies import survival_dr_tmle as study
data = study.draw_from_seed("both_4k", 4000, 78022)[0]
for guard in [("Q", "g"), ()]:
    panel = study.container(data, treatment=False, censoring=False)
    r = study.SurvivalDRTMLE(study.law.ARMS, guard=guard, **study.settings("both")).fit(panel)
    for e in r.estimates.values():
        print(e.psi, e.ci, e.support)
h = study.fit(data, "both_4k", study.HAZARD)
for e in h.estimates.values():
    print(e.psi, e.ci, e.support)
~~~

Expected the empty guard's evidence to describe ordinary hazard targeting. All nine estimates were supported, with no warnings.

| Fit | Risk a1 | Risk a0 | Difference [interval] | Row |
|---|---:|---:|---|---|
| Full guard | 0.644366 | 0.567095 | 0.077271 [0.053751, 0.100692] | G51.estimated |
| Empty guard | 0.643396 | 0.566395 | 0.077001 [0.053001, 0.100906] | G51.estimated |
| Ordinary hazard | 0.643396 | 0.566395 | 0.077001 [0.053001, 0.100906] | G32.survival_per_horizon |

The empty and ordinary paths agree to the recorded precision on all points and interval endpoints. Both guard settings name `survival-dr-tmle`, including coverage 0.942–0.953 and the drift loop hitting its cap in 10.7% of 1,000-row fits and 2.8% at 16,000. There is no such loop on the empty path. Ordinary hazard names `point-survival-curve-crossfit` with empty limits.

**Plausibility and limits.** G32 supplies separate t = 5 contrast evidence, so the difference has a citation defect only. The initial attribution-only reading overlooked that this defense fails for both risks. Restricting G51 to the targets it actually scored would still admit both hazard risk intervals because the corrected study scores all three names. The empty guard must select the correct engine first. EFA-038 traces the separate failure to distinguish targets even on the native engine. Neither the data nor the limits warn that the displayed level checks concern another algorithm. We make no claim of bad numerical inference or incorrect convergence from one draw. This probe used the respective constructors' defaults where the study supplies no explicit setting. The source branch explains the route independently of numerical equality.

[Records 4–6](external-follow-up-audit/runs/evidence/guard-scope.jsonl#L4-L6) repeat the comparison on `known_4k` with treatment and retention declared and W2 omitted from the hazard model. Full and empty guards cite G51.declared, which expressly states that the drift block is zero with all factors declared. Their differences are 0.061189742 and 0.061190234. The native hazard difference equals the latter and its two risks also agree with the empty path. Native hazard issues all three as experimental, with no row, citing the absent known-treatment and known-censoring qualifiers in nearest G32. The declared route has an explicit equivalence rationale and the small differences preclude claiming bitwise identity with the full guard. No separate invalidity finding follows. [Records 7–9](external-follow-up-audit/runs/evidence/guard-scope.jsonl#L7-L9) reject Q only, g only and the reversed pair with `CapabilityError` X62, consistent with the restriction at `drift.py:112,1832–1833`.

The [independent comparison](external-follow-up-audit/reviews/D-guard-review.md) on 1,000 rows reproduced exact agreement of the empty guard with native hazard LTMLE on point estimates, standard errors and influence curves. Under estimated mechanisms the maximum absolute differences from the corrected result were 0.004228, 0.001050 and 1.85445 respectively. With both mechanisms declared the estimates differed from the corrected result by less than 0.000001. Restrict the finding to estimated mechanisms. See [the fixed replay](external-follow-up-audit/CD-reproduction.md).

**Impact.** A user disabling the correction with all mechanisms estimated can cite passing checks of the corrected risks as validation of two unmeasured ordinary hazard risk intervals.

**Suggested fix.** Derive the support engine from the executed branch, retain any documented declared-factor equivalence explicitly and check each hazard target against its own evidence.

**Related.** EFA-040 concerns a different G30 secondary citation. EFA-038 is independently reachable without this guard option.

---

### EFA-094: The method list offers five incompatible estimators for a fixed continuous regimen

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** LONG
- **Component:** Longitudinal treatment, fixed continuous regimens
- **Location:** [Methods, learners, and cross-fitting](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/methods-learners.md#L11-L13) promises a reason for each method that cannot fit. [Capabilities, Why a request can be refused](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/capabilities.md#L193-L209) says the record is available before fitting. `src/cleverly/study.py:8529–8556,8562–8566,8581–8608` uses `return True, None, True, None, ipsi, ipsi_reason` for ordinary non-tilt regimens without checking the fixed continuous assignment. `longitudinal/regimen.py:1964–2007,2051–2063` later rejects it.

**What is wrong.** The catalog offers five methods that refuse the declared fixed continuous regimen.

**Why it is wrong.** The same declaration already rules these five routes out. Switching to a modified policy changes the question, as the error itself says.

**Reproduction.** [Case details and command](external-follow-up-audit/briefs/A-availability-results.md#reconciliation). Line numbers below refer to the seed 72115197 [checkout](external-follow-up-audit/runs/A-availability-resume/map-source.jsonl) and [wheel](external-follow-up-audit/runs/A-availability-resume/map-wheel.jsonl) maps. Both installations agree on these examples. The four unrelated probe errors are excluded.

Read the saved evidence with `python -B -` from the audit directory.

```python
import json
from pathlib import Path
for build in ("source", "wheel"):
    path = Path(f"runs/A-availability-resume/map-{build}.jsonl")
    rows = {r["case"]: r for r in map(json.loads, path.read_text(encoding="utf-8").splitlines())}
    for case in ("wide_contrast", "wide_dose"):
        o = rows[case]["observed"]
        for r in o["records"]:
            if r["available"]:
                p = o["methods"][r["method"]]["plan"]
                print(build, case, r["method"], r["only"], p.get("total"),
                      (p.get("refusal") or {}).get("code"))
```

Map 56. Use `LongitudinalTreatment(outcome="Y", treatment=("d","d2"), continuous_treatment=("d","d2"), baseline=("u","v"), time_varying=((),("L",)))` and `RegimeContrast({"low": (1.4,1.4), "high": (2.6,2.6)}, reference="low")`. TMLE, SDR, IPSI, g-computation and IPW each list true, no condition, no refusal. All five then raise `CapabilityError(different_estimand)` naming low and d. Parametric g-formula gives four fits as described at `longitudinal-estimators.md:473–477`. The binary fixed contrast at 51 is a positive control.

**Impact.** A reader choosing a method from the table can miss the usable fixed-dose option. The refusal is appropriate. No silent change or wrong fitted answer was observed.

**Other design gates.** Lines 42–43 report all five ordinary arm methods on two-phase and case-control ATE. Only TMLE plans, 70 and 20 fits respectively, or 7 and 2 in sample. The other four raise `implementation_gap`, X7, at `estimators/two_phase.py:140–145` as documented in `scope-and-refusals.md:107`. [X147-F8](library-audit-2026-12-06/findings/X147-F8.md) already records six of these cases, across C-TMLE, DR and adaptive IPTW. Riesz extends the same problem to two more. Line 49 adds adaptive IPTW under BRR. `study.py:8485–8506` accepts the arm target and `inference/replicate.py:222` redirects to a TMLE. These are related availability failures. They have no connection to the X151 sparse-arm coverage problem.

**Suggested fix.** Reuse the deterministic design and regimen gates in the catalog, retaining the method that accepts a fixed dose and exposing the other methods' existing records.

**Related.** The sampling cases from X147-F8 remain unresolved for the three methods listed above.

---

### EFA-095: The methods table omits settings needed to start a valid plan

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** MethodAvailability.only and default planning
- **Location:** [MethodAvailability](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/methods.py#L340-L358) defines `only` as the needed setting and says “None when the default fits.” `study.py:7934–7939` allows a particular configuration to refuse. The gap here concerns the default and an already declared condition. `study.py:8043–8059,8073–8116` handles separable competitors and scale for three point engines, then constructs `MethodAvailability("tmle", tmle, tmle_reason, only=scale_needed if tmle else None)`. It omits the separable requirement.

**What is wrong.** The catalog leaves `only` empty for methods whose defaults refuse.

**Why it is wrong.** The paired examples require a specific setting to plan the same identified effect. The empty field tells readers the default fits.

**Reproduction.** [Case details and command](external-follow-up-audit/briefs/A-availability-results.md#reconciliation). Line numbers below refer to the seed 72115197 [checkout](external-follow-up-audit/runs/A-availability-resume/map-source.jsonl) and [wheel](external-follow-up-audit/runs/A-availability-resume/map-wheel.jsonl) maps. Both installations agree on these examples. The four unrelated probe errors are excluded.

Read the saved evidence with `python -B -` from the audit directory.

```python
import json
from pathlib import Path
for build in ("source", "wheel"):
    path = Path(f"runs/A-availability-resume/map-{build}.jsonl")
    rows = {r["case"]: r for r in map(json.loads, path.read_text(encoding="utf-8").splitlines())}
    for case, alt in (("separable", "hazard"), ("missing_shift", "full")):
        o = rows[case]["observed"]
        offer = next(r for r in o["records"] if r["method"] == "tmle")
        print(build, case, offer["available"], offer["only"],
              o["methods"]["tmle"]["plan"]["message"], o["settings"][alt]["total"])
```

Line 66 uses `TimeToEvent(time="t", event="event", treatment="A", baseline=("u","v"), grid=(1,2,3,4), causes={1:"relapse",2:"death"})` and a contrast between never (0) and `cleverly.longitudinal.Separable(arms={"relapse":1,"death":0}, first="death")` at horizon 4. Only TMLE is listed available, with no setting. Its default redirects to hazard targeting. The same effect with `survival_model="hazard", targeting="one_step"` returns an exact 90-fit plan. [Separable effects](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/survival-competing-events.md#L91-L96) and `longitudinal/separable.py:136–153` name this route.

**Second paired example.** Line 45 on the frame with Y missing when D is zero, continuous d and `missingness="D"`, uses `ModifiedTreatmentPolicyEffect((Shift(0.,cap=None), Shift(.17,cap=2.7)))`. TMLE lists no condition and refuses under X53. `cross_fit=False` plans four fits. Both Riesz paths plan, 40 analytic and 730 direct. This confirms the actual X53 boundary in `capabilities.md:180–185` and `estimators/tmle.py:6022–6023`. The issue is the missing hint.

**Additional flags.** Line 44 missing binary ATE defaults refuse for C-TMLE (X51) and DR (F21), without the per-arm OAT or in-sample guidance in the catalog. See `estimators/tmle.py:6141–6152` and `estimators/drtmle.py:1824`. Line 47 Riesz on a continuous outcome refuses for missing bounds but `riesz/adapters.py:445–447` returns `MethodAvailability("riesz_tmle", True, None)`. [X150-F7](library-audit-2026-12-06/findings/X150-F7.md) concerned the other three methods. Their bounds and no-split fixes now work. Do not transfer the no-split remedy to direct Riesz, which refuses it. The generic targeting issue is already EFA-072. The [supplement](external-follow-up-audit/A-availability-supplement-results.md) reached plans for all three alternatives on different fixtures in both builds. They remain untested on the original inputs.

**BRR qualification.** Line 49 foldwise DR fails the leave-two-out check at `estimators/_strata.py:421–438`. The realized two folds are consistent with the BRR cap at `data-design.md:665–667`. Foldwise DR needs three (`estimators/drtmle.py:891–898`). More observations in the same two PSUs per stratum cannot restore a third fold. A [different paired-PSU declaration](external-follow-up-audit/A-availability-supplement-results.md) produced a pooled plan on both installations. See EFA-126 for the separate refusal text. Retain this as a conditional case, without extrapolating ordinary random fold failures to a catalog defect.

**Impact.** Analysts cannot tell which available path will actually start.

**Suggested fix.** Add the applicable method-specific restrictions to `only` and require each suggested configuration to preview on the same design.

**Related.** X147-F8 covers missing default restrictions and X150-F7 covers continuous outcome bounds. EFA-066 concerns the placement of an existing indicator, a separate problem.

---

### EFA-096: A clustered C-TMLE refusal overlooks the derivative strategy

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** POINT
- **Component:** Clustered collaborative TMLE, strategy selection
- **Location:** [Cluster guard](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/ctmle.py#L4470-L4493) only fires for `self.strategy != "derivative"` but begins “C-TMLE has no clustered result.” It advises dropping the cluster or switching to ordinary TMLE. `study.py:8089–8096` and [Methods, two fold layers](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/methods-learners.md#L1151-L1155) name the exception.

**What is wrong.** The refusal rules out clustered C-TMLE as a whole.

**Why it is wrong.** The refusal applies only to non-derivative strategies. The methods table explicitly offers the derivative strategy for clustered data.

**Reproduction.** [Case details and command](external-follow-up-audit/briefs/A-availability-results.md#reconciliation). Line numbers below refer to the seed 72115197 [checkout](external-follow-up-audit/runs/A-availability-resume/map-source.jsonl) and [wheel](external-follow-up-audit/runs/A-availability-resume/map-wheel.jsonl) maps. Both installations agree on these examples. The four unrelated probe errors are excluded.

Read the saved evidence with `python -B -` from the audit directory.

```python
import json
from pathlib import Path
for build in ("source", "wheel"):
    path = Path(f"runs/A-availability-resume/map-{build}.jsonl")
    rows = {r["case"]: r for r in map(json.loads, path.read_text(encoding="utf-8").splitlines())}
    for case in ("cluster", "replicates"):
        o = rows[case]["observed"]
        method = "collaborative_tmle"
        print(build, case, next(r["only"] for r in o["records"] if r["method"] == method),
              o["methods"][method]["plan"].get("message"),
              o["settings"]["derivative"]["total"])
```

Line 48. `PointTreatment(outcome="Y", treatment="A", adjustment=("u","v"), cluster="psu")`, ATE, `method="collaborative_tmle"`. The table correctly says derivative only. Default planning raises the quoted error, then describes selection. Passing `CollaborativeTMLEMethod(strategy="derivative", lambdas=(.027,.014))` keeps the cluster and plans ten fits. With BRR line 49 it plans two.

**Impact.** The first sentence and suggested alternatives may lead users to discard their cluster structure or overlook the advertised derivative option. This is a misleading refusal. The selector itself should still refuse. No interval was tested.

**Suggested fix.** Name the selected strategy and offer the derivative route where eligible. Retain the ordinary clustered TMLE alternative.

**Related.** X147-F8 concerned the methods catalog. Here the catalog gives the correct condition. EFA-003 is separate.

---

### EFA-097: The refusal reference sends readers to the wrong object

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Scope and refusals, available_methods()
- **Location:** [How to read a refusal](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/scope-and-refusals.md#L35-L39) and “X62. Other DR-TMLE and C-TMLE compositions” in `docs/roadmap.md:1397` name `CausalStudy.available_methods()`.

**What is wrong.** Both pages direct readers to the study object for the method list.

**Why it is wrong.** The identified effect owns the method. The study must first identify the target.

**Reproduction.** [Case details and command](external-follow-up-audit/briefs/A-availability-results.md#reconciliation). At the pin, `git grep -n 'def available_methods' e42b72ba6b8aea7dde178f4c02ab8eb85654a62e -- src/cleverly/study.py` locates the sole definition, `def available_methods(self) -> MethodAvailabilities:`, at 7919 under `IdentifiedEffect` (7402), outside `CausalStudy` (7121). The 62 catalogs used that identified object. The wrong receiver was not executed.

Run from the pinned library checkout.

```bash
pin=e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
git grep -n -E '^class (CausalStudy|IdentifiedEffect)|^    def available_methods' "$pin" -- src/cleverly/study.py
git grep -n -F 'CausalStudy.available_methods' "$pin" -- docs/technical-reference/scope-and-refusals.md docs/roadmap.md
```

**Impact.** Readers looking up a refusal before identification have no such method on the study.

**Suggested fix.** Show `study.identify(target).available_methods()` and note that an error can prefix the method and target to the condition (`study.py:5531–5559`).

**Related.** None in the earlier audits for the receiver. EFA-066 concerns the same method.

---

### EFA-098: The public tilt docstring still says every nonzero tilt reuses the original spread

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** `cleverly.sensitivity.missingness_tilt` and the result's `sensitivity.missingness` facade
- **Location:** `src/cleverly/sensitivity/missingness.py:52–64,523–530,758–780`, `src/cleverly/assessment.py:8233–8251`, `docs/api/sensitivity-validation.md:49` under Sensitivity.

**What is wrong.** The [public function](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/missingness.py#L523-L530) says “At ``gamma != 0`` every parameter reports its spread under ``plugin_std_err``” and describes the original spread centered on the tilted point. This fails for the ordinary TMLE arm contrast in the hospital check.

**Why it is wrong.** The [user guide, When outcomes are missing](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md#L454-L483) distinguishes independently targeted intervals from diagnostic spreads. The [targeted branch](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/missingness.py#L758-L780) writes `"std_err": tilted.std_error` and the tilted interval. Whether a study licenses that interval is a separate question.

**Reproduction.** Run `python -u -B -I probes/C/journey_hospital.py "$root"` from the audit directory with the pinned library installed and `root` its checkout. The [seeded fixture](external-follow-up-audit/probes/C/journey_hospital.py) primes 0 versus 1 before saving and then asks for 2 versus 1. The same setup in an ordinary Python session is

```python
from probes.C.journey_hospital import np, pd, cl, loaded, LogisticRegression
n, g = 3600, np.random.default_rng(48001)
site, x, a = g.integers(90, size=n), g.uniform(-1, 1, n), g.integers(3, size=n)
m = g.binomial(1, .59 + .13*a - .12*x)
y = g.binomial(1, .15 + .1*a + .08*x)
df = pd.DataFrame(dict(site=site, w=(1+(site%4)/3)*(1+.6*x), x=x, a=a, m=m,
                       y=np.where(m, y, np.nan)), index=55+g.permutation(n))
design = cl.PointTreatment(treatment="a", outcome="y", adjustment=("x",),
                           cluster="site", missingness="m", weights="w")
model = LogisticRegression(max_iter=500)
r = cl.CausalStudy(df, design=design).identify(cl.ATE(reference=1)).estimate(
    outcome_learner=model, treatment_learner=model, missingness_learner=model,
    random_state=48001, cross_fit=False, g_bounds=(.001, .999), nuisance_bound=.001, n_jobs=1)
r.sensitivity.elements(estimand="ate[0.0 vs 1.0]", nu2_estimator="plugin")
b = loaded(r)
b.sensitivity.elements(estimand="ate[2.0 vs 1.0]", nu2_estimator="plugin")
t = b.sensitivity.missingness(estimands=("ate[2.0 vs 1.0]",), gamma=(0., .7),
                              arm_gamma={0: 0., 1: 0., 2: 1.})
print(t.descriptive, t.to_frame().to_dict("records"))
```

[Loaded and live](external-follow-up-audit/runs/C/journey-hospital.jsonl#L36-L40) agree. The gamma-zero SE is 0.024341515. Following the function docstring would predict that same value under `plugin_std_err` at .7. Instead the row reports `std_err=0.023967378` with `ci_lower=0.064634947` and `ci_upper=0.158861671`. The opposite direction gives SE 0.024234162. There are no `plugin_` fields.

**Impact.** An analyst following the API reference can look for absent columns or mistake a re-estimated spread for a fixed diagnostic. The observed numbers do not show the earlier numerical defect.

**Suggested fix.** Mirror the module's distinction between targeted intervals, descriptive coverage status and diagnostic plug-in spread in the function docstring.

**Related.** [CDR-001](codex-deep-review-triage.md#L14) changed the implementation in two stages. This text still describes the interim behavior.

[Independent review](external-follow-up-audit/reviews/C-tilt-challenge.md) checked this conclusion against both the saved calls and the implementation.

---

### EFA-099: An exported tilt interval loses its descriptive qualification

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SENS
- **Component:** `MissingnessTilt.to_frame()`
- **Location:** `src/cleverly/sensitivity/missingness.py:576–601,815–836`, `src/cleverly/sensitivity/_objects.py:143–155,521–524`, `src/cleverly/sensitivity/_summaries.py:1354–1357`.

**What is wrong.** The hospital tilt marks the selected contrast descriptive off zero. The exported table includes its interval without this qualification. Live and loaded results lose the same information at export.

**Why it is wrong.** The [evidence page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/missingness-tilt.md#L177-L181) requires two arms. The [object](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/_objects.py#L521-L524) defines descriptive as “the estimands whose interval off ``gamma = 0`` no validation study licenses.” The summary reads this property. The frame uses `return emit_frame(self._payload(), backend=self.backend)`, which emits only stored row fields. The guide describes the summary and figure caveat correctly. The seam is the handoff of the same limits through a table.

**Reproduction.** Use EFA-098's command and fixture. [Lines 36–40](external-follow-up-audit/runs/C/journey-hospital.jsonl#L36-L40) give the two sides of the comparison.

```python
print(t.descriptive)
print(list(t.to_frame()))
```

The recorded property lists `ate[2.0 vs 1.0]`. The record keys are `gamma`, `estimand`, `psi`, `std_err`, `ci_lower`, `ci_upper`, `is_mar` and the three arm gammas. The .7 row should carry the descriptive qualification beside its bounds. `is_mar=False` says the assumption changed. It does not say whether coverage was measured.

**Impact.** A recipient of the table alone can read the interval as having the same validation as a measured tilt. No row explicitly claims calibrated coverage. The object retains the caveat.

**Suggested fix.** Export an interval-status field separating the original fit, licensed or descriptive targeted tilts, and diagnostic spreads. Derive it from the row and the existing reading.

**Related.** CDR-001 concerns interval computation. EFA-022 has an analogous loss in a separate dose-response exporter.

[Independent review](external-follow-up-audit/reviews/C-tilt-challenge.md) checked this conclusion against both the saved calls and the implementation.

---

### EFA-100: The longitudinal noise summary omits the added visit columns

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** REFUTE
- **Component:** `random_common_cause` with `noise_nodes=True`
- **Location:** `src/cleverly/_summary/vocabulary.py:1041,1062–1065`, `src/cleverly/validation/_refute_summary.py:93–104,127–136`, `src/cleverly/validation/refute.py:5103–5136,6010–6024,6505–6508,7266–7284,7310–7321`.

**What is wrong.** The SDR and MSM summaries both say “cleverly adds a column of pure noise to the adjustment set.” The actual perturbation adds one baseline column and a column before each of two decisions. Neither summary identifies the selected option.

**Why it is wrong.** [Longitudinal refutation](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L4916-L4920) distinguishes the two perturbations. The [refit](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/refute.py#L6010-L6024) draws the extra matrix with `rng.normal(size=(data.n, data.n_times))`. The report's generic purpose is keyed by test name and the noise record carries no node option.

**Reproduction.** Run `python -u -B -I probes/C/journey_visits.py "$root"`. The shortened [fixture](external-follow-up-audit/probes/C/journey_visits.py) comparison from the audit directory is

```python
from probes.C.journey_visits import fit, loaded, np, N, NOISE
r = loaded(fit(False))
name = "ey_regimen[both]"
report = r.diagnostics.refute(estimand=name, tests=("random_common_cause",),
    n_replicates=2, noise_nodes=True, random_state=NOISE)
g = np.random.default_rng(NOISE)
u, nodes = g.normal(size=N), g.normal(size=(N, 2))
print(report.summary(), report.tests[0].values[0])
print(fit(False, (u, nodes))[name].psi, fit(False, u)[name].psi)
```

[SDR](external-follow-up-audit/runs/C/journey-visits.jsonl#L14-L20) gives 0.483987164 for both the first reported draw and the three-column refit. One column gives 0.483501958. [MSM](external-follow-up-audit/runs/C/journey-visits.jsonl#L33-L38) gives 0.124838996 versus 0.124853449. Expect the note to identify both the baseline and per-visit columns.

**Impact.** A reader reproducing the test from the note can choose the default perturbation and obtain different values. The result correctly gives no verdict.

**Suggested fix.** Preserve the node option on the test and select a purpose sentence that describes both additions.

**Related.** X174-F1 concerned checkpointing. EFA-082 concerns placebo interpretation. Neither addresses the noise summary.

[Independent review](external-follow-up-audit/reviews/C-tilt-challenge.md) checked this conclusion against both the saved calls and the implementation.

---

### EFA-101: The few-cluster explanation denies recorded survival checks and misstates the reference df

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** X54 reason on `unmeasured_estimand_plugin`, observed on G16, G31.clustered and G31.clustered_per_horizon
- **Location:** `src/cleverly/_inference_status.py:1524–1563` says “J - 2 degrees of freedom” and “no registered study measured this estimate below 40 clusters”. `src/cleverly/_support.py:3486–3502` appends `shown.shown_reason` and retains the row.

**What is wrong.** The experimental status on the visit-5 arm-0 risk comes with a claim that no study measured it below 40 clusters. Each matching row names a study that measured precisely this arm and visit with 25 clusters. The same explanation gives a fixed rule for degrees of freedom that disagrees with the estimate's own `reference_df`.

**Why it is wrong.** The [G16 row](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L5600-L5609) and [G31 rows](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L5735-L5757) specify `clustered_t5` or its per-horizon counterpart. `tests/studies/point_survival_properties.py:92–94,171–177,268–299,540–556` and `point_survival_curve_properties.py:132–135,232–233,304–326,719–735` select arm 0 at 5, once per clustered law, and compare the same curve treated as IID. The [scorer](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/evidence/properties.py#L547-L559) reads the [reported interval](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/evidence/schema.py#L46-L76). The following registered checks all passed their respective criteria.

| Path | Draws at 25 × 80 | Arm-0 coverage | IID control coverage | Source |
|---|---:|---:|---:|---|
| G16, iterated mean | 1,600 | 0.953750 | 0.850625 | [point_survival 2–3](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_survival/properties.csv#L2-L3) |
| G31.clustered, one-step hazard | 4,800 | 0.946250 | 0.847917 | [point_survival_curve 2–3](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_survival_curve/properties.csv#L2-L3) |
| G31.clustered_per_horizon, iterative hazard | 4,800 | 0.950000 | 0.848542 | [point_survival_curve 4–5](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/point_survival_curve/properties.csv#L4-L5) |

The [floor table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_inference_status.py#L646-L658) has no corresponding survival floor. Lines 856–875 use a conservative threshold when a design or kind lacks an applicable floor. This distinction matters. A recorded assessment at one cluster count does not determine a floor across counts, or guarantee that every subsequent variance revision has been tested. The claim of no registered measurement goes further than the floor lookup supports.

The [reference rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L833-L850) uses the effective df count with a lower bound of one on the resulting df. The result takes account of which regimens the estimate reads, even on equal-size clusters. `longitudinal/estimator.py:5277–5333,5699–5711` and `inference/influence.py:949–968` set the individual value before the support callback. The static reason is unchanged. The [definition of J and the arm-specific reductions](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L726-L771) explain why the effective count can decrease even with equally sized clusters.

**Reproduction.** Run `python -u -B -I probes/D/survival_scope.py "$root"` on the pinned checkout, [records 3–5](external-follow-up-audit/runs/evidence/survival-scope.jsonl#L3-L5), seed 78025.

~~~python
from tests.studies import point_survival_properties as m, point_survival_curve_properties as h
for s, label in [(m, "clustered_t5"), (h, "clustered_t5"), (h, "clustered_t5_per_horizon")]:
    r = s.fit_label(label, s.draw(label, 2000, 78025), n_folds=1, simultaneous=False)
    for name, e in r.estimates.items():
        if name.endswith("@ t=5]"):
            print(name, e.psi, e.ci, e.n_clusters, e.reference_df, e.inference, e.support)
~~~

Expected the experimental reason to describe the absent floor accurately and use the effective df shown on each estimate. All nine issued intervals remain experimental with X54 as evidence, no warnings, the matching row and limits requiring equal sizes and at least 25 clusters. All three fits have J = 25, so the printed J − 2 would give 23. Arm 0 and the contrast have df 19.773599. Arm 1 has df 21.270720. Arm-0 results were 0.545265 [0.507988, 0.582542], 0.545265 [0.509201, 0.581329] and 0.545265 [0.509228, 0.581303] respectively.

**Impact.** Analysts can wrongly conclude that no cluster-specific evidence exists for the arm-0 risk, or use the wrong reference df to reconstruct the interval. The original overclaim hypothesis is refuted here. Arm 1 and the difference have no direct check in these cells, and the probe provides no reason to change their status.

**Suggested fix.** Explain the missing or inapplicable floor separately from existing measurements. Use the estimate's actual df or direct readers to that field. Keep conservative eligibility decisions separate from this wording correction.

**Related.** X54. EFA-030 concerns a different clustered ATT statement. EFA-038 concerns supported intervals. Here all challenged intervals remain experimental.

[Independent review](external-follow-up-audit/reviews/D-survival-challenge.md) and [evidence](external-follow-up-audit/D-survival-results.md).

---

### EFA-102: Two generated clustered evidence descriptions call a longitudinal level a point-treatment ATE

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** G16 and G34.clustered, “Theory properties” on the point-treatment survival and longitudinal incremental dropout pages
- **Location:** `tests/studies/evidence/descriptions.py:131,542,3206–3209,5559–5568,5622–5627` joins the plan text to “five-fold point-treatment TMLE with cluster-robust ATE inference”. See `docs/technical-reference/method-evidence/point-treatment-survival.md:139` and `longitudinal-incremental-interventions-dropout.md:92`.

**What is wrong.** A reused caption changes the reported question on two positive study cells. On G16 it also changes the split. The published descriptions conflict with the studies' own more specific passages.

**Why it is wrong.**

- [G16's generated row](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival.md#L139) starts with the visit-5 arm-0 risk and ends with the five-fold ATE description. The [target table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/point-treatment-survival.md#L188) and [scoring branch](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/point_survival_properties.py#L540-L556) agree on arm 0. That branch calls `fit_label(label, frame)` with its one-fold default at lines 268–294.
- [G34's generated row](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/longitudinal-incremental-interventions-dropout.md#L92) follows a three-node odds-doubling mean with the same caption. The [detailed study table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/longitudinal-incremental-interventions-dropout.md#L141) and `tests/studies/longitudinal_incremental_dropout_properties.py:110,141–144,251–254,451–464` identify `ey_regimen[odds x2]` on 800 clusters of ten with **five** folds. The [archived positive](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/longitudinal_incremental_dropout/properties.csv#L3) records coverage 0.955667 over 3,000 draws. The ATE wording misattributes the check.

**Reproduction.** This is a deterministic source and rendered-text comparison. From the library pin, locate both final descriptions and compare the scoring expressions above.

~~~sh
git grep -n -F 'five-fold point-treatment TMLE with cluster-robust ATE inference' HEAD -- tests/studies/evidence/descriptions.py docs/technical-reference/method-evidence/point-treatment-survival.md docs/technical-reference/method-evidence/longitudinal-incremental-interventions-dropout.md
~~~

Expected the scoring targets and split counts in the rendered rows. Both use the same fallback. The [hazard study override](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/evidence/descriptions.py#L4407-L4414) demonstrates the intended single-fold description on the sibling G31 cells. No G34 fit was needed or run. The numerical verdicts are unaffected by the caption.

**Impact.** These descriptions can lead readers to cite the arm-0 or incremental-mean calibration as support for a clustered ATE, and to misidentify whether G16 cross-fitted.

**Suggested fix.** Supply study-specific descriptions for both cells in the source registry and regenerate the two pages, preserving the generic wording where an actual five-fold ATE was tested.

**Related.** EFA-101 concerns the G16 public reason, which is generated independently. EFA-077 concerns earlier numerical readings in other descriptions.

[Independent review](external-follow-up-audit/reviews/D-survival-challenge.md) and [evidence](external-follow-up-audit/D-survival-results.md).

---

### EFA-103: Missingness tilt licenses intervals beyond the measured γ values and confidence level

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SENS
- **Component:** `result.sensitivity.missingness()`, `MissingnessTilt.readings` and `descriptive`
- **Location:** `src/cleverly/sensitivity/missingness.py:566–601,637–700`, `src/cleverly/validation/_interpretation.py:2754–2811,3062–3079`, `src/cleverly/sensitivity/_objects.py:435–437,521–524` and `src/cleverly/sensitivity/_summaries.py:1354–1369`.

**What is wrong.** Ask for only γ = 5. The returned ATE interval is [0.030320, 0.094461]. Its reading says `licensed=True`, rung `L2`, with an empty `descriptive` tuple. Every cited primary cell concerns γ = −1, 1 or 2. The extra calibration cell concerns γ = 2. The same positive reading appears when asking for only γ = −2, and when asking for only an 80% interval at the measured γ = 1. Even the default sweep includes −2 and −1.5 below the smallest measured value.

**Why it is wrong.** The [method page, What was tested](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/missingness-tilt.md#L3-L28) says “Each interval resolves through the evidence registry” and defines a separate target at each γ. The [technical reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L3908-L3915) states the three measured γ values. Changing γ changes the functional of the missing outcomes. Changing the confidence level changes the limits whose coverage needs evidence. The [committed 4,000-row results](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/missingness_tilt_inference/summary.csv#L44-L46) cover the three stated targets. The [interval calibration positive](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/missingness_tilt_inference/properties.csv#L2) supplies no additional γ or confidence level. The [asymmetric interval check](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/asymmetric-refit/missingness-tilt-inference/scope.csv#L44-L46) also names precisely these three ATEs at α = 0.05.

The [constructor](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/missingness.py#L581-L601) stores `level=1.0 - float(result.config.alpha_sig)` and resolves `_tilt_reading(result, targets[name], declared is not None)` once per estimand. The [scope rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/_interpretation.py#L2754-L2811) uses γ to build evidence citations. Neither the requested γ nor the confidence level enters the eligibility conditions. The [object](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/_objects.py#L521-L524) defines `descriptive` as the estimands whose nonzero interval lacks validation.

**Reproduction.** The [predeclared check](external-follow-up-audit/briefs/G-tilt-scope.md) ran with `bash briefs/short.sh g-tilt-scope 9bd50598e52c88960664671684a48a7d90ee7f85`. From the audit directory, with the pinned library installed from its checkout, the isolated command is `python -u -B -I probes/G/tilt_scope.py "$root"` where `root` is the library checkout. The central calls in an ordinary Python session use the [seeded sample and fitting helper](external-follow-up-audit/probes/G/tilt_scope.py#L74-L98).

```python
from probes.G.tilt_scope import sample, fit, figure

df = sample()  # seed 48937, 4000 rows
r95, r80 = fit(df, .05), fit(df, .20)
for r, gamma, direction in [
    (r95, (1.,), None), (r95, (5.,), None), (r95, (-2.,), None),
    (r95, (1.,), {0: 1., 1: 1.}), (r80, (1.,), None)
]:
    t = r.sensitivity.missingness(estimands=("ate",), gamma=gamma, arm_gamma=direction)
    a = dict(t.readings)["ate"]
    print(a.rung, a.licensed, t.descriptive, t.to_frame().to_dict("records"))
    print(t.summary(), t.summary(detail="full"), figure(t)["notes"])
```

Expected an interval-specific qualification outside the evidence, with measured cells still identified in mixed sweeps. The observed singleton results were as follows.

| Request | ATE | SE | Interval | Reading | Short warning and figure note about validation |
| --- | ---: | ---: | --- | --- | --- |
| [95%, γ = 1](external-follow-up-audit/runs/G/tilt-scope.jsonl#L6-L14) | 0.153908 | 0.015728 | [0.122587, 0.184348] | L2, licensed | absent |
| [95%, γ = 5](external-follow-up-audit/runs/G/tilt-scope.jsonl#L15-L23) | 0.062482 | 0.016350 | [0.030320, 0.094461] | L2, licensed | absent |
| [95%, γ = −2](external-follow-up-audit/runs/G/tilt-scope.jsonl#L24-L32) | 0.155789 | 0.012288 | [0.131388, 0.179681] | L2, licensed | absent |
| [95%, γ = 1, explicit equal factors](external-follow-up-audit/runs/G/tilt-scope.jsonl#L51-L59) | 0.153908 | 0.015728 | [0.122587, 0.184348] | L0, descriptive | present |
| [95%, γ = 1, treated arm only](external-follow-up-audit/runs/G/tilt-scope.jsonl#L60-L68) | 0.192608 | 0.014645 | [0.163488, 0.221014] | L0, descriptive | present |
| [80%, γ = 1](external-follow-up-audit/runs/G/tilt-scope.jsonl#L69-L77) | 0.153908 | 0.015728 | [0.133545, 0.173894] | L2, licensed | absent |

The [unsorted sweep](external-follow-up-audit/runs/G/tilt-scope.jsonl#L33-L41) and [default sweep](external-follow-up-audit/runs/G/tilt-scope.jsonl#L42-L50) each returned a single L2 reading. Seven of the ten nonzero default γ values lack a directly measured cell. Even allowing interpolation within the studied range would leave the two lowest default values and γ = 5 outside it. The γ = 0 row reproduced the parent and is excluded from this count.

**Impact.** A report using the public reading to select validated intervals can include an interval with no matching evidence, even when the user supplied no γ grid. The [user guide, When outcomes are missing](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md#L471-L476) directs readers to the summary and figure for the descriptive distinction. The different outputs matter for severity.

- **Metadata.** The positive license is on the tilt object. [Both parent estimates](external-follow-up-audit/runs/G/tilt-scope.jsonl#L2-L5) read `experimental` with influence-curve inference. The [support catalog](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L8944-L8948) assigns tilt eligibility to its own instrument. The exported frames have empty attributes and no license column.
- **Summary.** The short summary reports the correct confidence level and explains the missingness assumption. It gives no evidence warning on the implicit common-direction requests. The full summary correctly says the study assessed 95% intervals at γ = −1, 1 and 2 at n = 1,000 and qualifies other learners, laws and compositions. It also shows the 80% setting when requested. A careful reader can detect the mismatch. Neither summary literally prints “supported” for these tilted ATEs.
- **Figure.** The interval artist labels record the requested confidence level and the plotted endpoints agree with the table. `plotting.notes(fig)` is empty for the six implicit common-direction calls. For both direction controls it contains a descriptive warning. These are [stored notes](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/plotting/_core.py#L842-L883), separate from text drawn on the canvas.

**Severity judgment.** The strongest counterargument is that L2 describes evidence for a family of fits, with the measured cells available in the full summary. The [reading's documented subject](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/_objects.py#L435-L437) is the target's interval. In a singleton request outside the range, there is no measured interval in the result to which the positive license could apply. That affirmative answer and its effect on the default warning justify proposed S1 under audit §9. The γ extrapolation alone supports the proposal. The 80% comparison shows another unchecked dimension of the same rule. No failure of numerical coverage, mistaken confidence level, positive parent support or Boolean refutation decision is claimed.

**Suggested fix.** Resolve evidence per estimand, γ and confidence level, retaining the parent at zero. Mark unmeasured intervals descriptive unless an explicit extension justifies their scope, and identify the affected rows in summaries and figure notes.

**Related.** [X176-F1](library-audit-2026-12-06/findings/X176-F1.md) treated the same type of overbroad positive license as a blocker for marginal sensitivity bounds. Its per-row fix concerns a different method. [CDR-001](codex-deep-review-triage.md#L14) concerned using the wrong spread. [EFA-098 and EFA-099](external-follow-up-audit/C-journey-results.md#findings) concern stale API text and losing an already descriptive reading in the export.

The [independent challenge](external-follow-up-audit/reviews/G-tilt-scope-challenge.md) and [fixed replay](external-follow-up-audit/runs/target-review/tilt.jsonl) checked all 89 records. The [comparison](external-follow-up-audit/DG-reproduction.md) concerns eligibility, with no new coverage study.

---

### EFA-104: The point ATE's bootstrap evidence is applied to both arm risks

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** T01.binary, in-sample TMLE, 95% full-refit percentile bootstrap for `ey0` and `ey1`
- **Location** `src/cleverly/_support_rows.py:346–355` sets `kind_families=(("bootstrap", frozenset({"P1"})),)`. In `src/cleverly/_support.py:1903–1907,3015–3032,3463–3477`, P1 includes both arm means and their difference. `src/cleverly/inference/results.py:2001–2037` reads the draws by name but assigns eligibility with `support_for(classification, estimate.inference, estimate.reference_df, kind=kind)`.

**What is wrong.** Each arm's percentile interval and its separate `bootstrap_support` export read `supported`. Both reasons say “Row T01.binary covers this configuration.” They mention the learner-rate condition and have empty limits. The only point-treatment bootstrap measurement for the row is the ATE. This happens with all 200 refits usable, the count the study used.

**Why it is wrong.** The [bootstrap reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1397-L1405) ties the label to a percentile measurement for the configuration. The [declaration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/canonical_full_refit_bootstrap.py#L81-L91) distinguishes the point cell from the longitudinal cells. The [point branch](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/full_refit_bootstrap_properties.py#L268-L298) explicitly requests `estimands=("ate",)`. Its [committed cell](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/full_refit_bootstrap/properties.csv#L6) reports coverage 0.93775 in 4,000 samples of n = 1,000. A common additive error in the two arm means would cancel in the ATE. Measuring the difference alone cannot detect that error.

The other two citations do not fill the gap. [Canonical TMLE](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/tmle3/summary.csv#L5-L6) measures both risks with analytic intervals. `band-t-reference` concerns a multiplier band (`_support_rows.py:3100–3101`). See the [earlier inventory of the three citations](external-follow-up-audit/runs/C-derived-review/probe.jsonl#L1-L5). The classifier tests at `tests/unit/test_support_review_fixes.py:252–283` demonstrate exclusion of other families. They omit the two other binary P1 targets.

**Reproduction.** `python -u -B -I probes/D/boot_targets.py "$root"` via `bash briefs/short.sh support-boot-targets "$REV"`. [Full probe](external-follow-up-audit/probes/D/boot_targets.py) and [observed requests](external-follow-up-audit/runs/evidence/boot-targets.jsonl#L2-L5).

~~~python
import numpy as np
import pandas as pd
from cleverly.estimators import TMLE
from tests.discrete_law import PROBS, SUPPORT
from tests.discrete_law_longitudinal import CellMeans

i = np.random.default_rng(78035).choice(len(SUPPORT), 1000, p=PROBS.ravel())
f = pd.DataFrame(np.asarray(SUPPORT, float)[i], columns=["W", "A", "Y"])
for name in ("ate", "ey0", "ey1", "rr"):
    r = TMLE(outcome_learner=CellMeans(), treatment_learner=CellMeans(),
             cross_fit=False, estimands=(name,), simultaneous=False, alpha_sig=.05,
             n_bootstrap=200, n_jobs=1, random_state=78036).fit(
                 f.copy(), outcome="Y", treatment="A", covariates=["W"]).single()
    e = r[name]
    print(name, e.psi, e.bootstrap.ci, e.bootstrap.support, e.to_dict()["bootstrap_support"])
~~~

| Request | Point | Percentile 95% interval | Expected bootstrap reading | Object and export |
|---|---:|---|---|---|
| ATE | 0.271440 | [0.220584, 0.332434] | Supported anchor | Supported |
| Risk under arm 0 | 0.369995 | [0.335800, 0.404100] | Experimental, withheld, diagnostic or explicitly qualified | Supported |
| Risk under arm 1 | 0.641435 | [0.598733, 0.687186] | Experimental, withheld, diagnostic or explicitly qualified | Supported |
| Risk ratio | 1.733630 | [1.555356, 1.964134] | Experimental, outside P1 | Experimental |

**Controls and warnings.** Each request returned its one named estimate, supported analytic inference on T01.binary, `influence_curve` and alpha .05. Standardizing the observed within-arm cell means over the empirical W frequencies gave point errors of zero in all four cases, within 1e−8. Reversing arm labels in the comparator gave absolute errors 0.542880, 0.271440, 0.271440 and 1.156806, all above 1e−5. Each interval had 200 usable draws, zero failures, finite ordered endpoints and false diagnostic, boundary-node and below-floor flags. Object and exported labels and endpoints agreed. The RR reason named the P1 restriction. Both summaries explicitly marked the RR bootstrap experimental. On all four requests the summaries warned that in-sample evaluation can narrow intervals with flexible learners. Neither summary identified a gap for either arm risk. No Python warning was captured.

**Impact.** An analyst reporting the absolute risks under treatment and control can cite a positive bootstrap label for each when the registered experiment measured only the effect difference.

**Suggested fix.** Check the named target when attaching percentile support. Keep unmeasured arm intervals experimental until their own refit checks exist.

**Related.** [EFA-024](external-follow-up-audit/reviews/D-bootstrap.md) varies the refit count for ATE. A draw floor would leave both 200-refit arm claims unchanged. EFA-088 concerns a post-fit function. Here each mean was requested directly.

The [independent challenge](external-follow-up-audit/reviews/D-targets-challenge.md) and [fixed replay](external-follow-up-audit/runs/target-review/boot.jsonl) checked all 6 records. The [comparison](external-follow-up-audit/DG-reproduction.md) concerns eligibility, with no new coverage study.

---

### EFA-105: The seven-target cross-fitted band grants support to larger joint families

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** T02.binary, ten-fold pooled TMLE, 95% simultaneous multiplier bands
- **Location** `src/cleverly/_support_rows.py:366–374,9344–9348` maps `"T02.binary": (_band("default_bands", "default_fit"),)`. `src/cleverly/estimators/tmle.py:5151–5181` builds the requested band then passes `(estimate.support for estimate in banded.values())` to `band_support`. `src/cleverly/_support.py:1903–1915,4757–4809` checks the fit, member support, options, draws and shape without comparing the joint membership to the registered seven.

**What is wrong.** Adding the natural-course mean (`ey_obs`), population attributable risk (`par`) or population attributable fraction (`paf`), separately or together, preserves the band's own `supported` label. All four band records cite `canonical-cvtmle` and `default-simultaneous-bands`, state that T02.binary covers the configuration and give the learner-rate condition with empty limits. For the ten-member request both summaries say “The bands cover all 10 rows at once with 95% probability”. Neither mentions that the study's joint check included only seven.

**Why it is wrong.** The [user guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/inference.md#L264-L272) directs the reader to `result.simultaneous.support` and conditions support on a simulation measuring that band. The default study [names seven members](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/default_bands.py#L57-L59) and [checks the returned names](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/default_bands.py#L345-L365). Its [joint result and pointwise control](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/default_bands/properties.csv#L14-L15) record coverage of 0.951667 and 0.866250 over 2,400 samples of n = 1,000.

There are two plausible alternative readings. [The separate ten-member band](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/default_bands/properties.csv#L36-L37) uses the **in-sample** `ordinary_binary` source (`tests/studies/default_bands.py:97–104`, `default_band_properties.py:187–198`, `canonical_tmle.py:239–260`). The [ten cross-fitted targets](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/tmle3_cvtmle/summary.csv#L2-L11) have individual interval readings with fixed propensity bounds and simultaneous intervals off (`canonical_cvtmle.py:47–48,134–139,177,203–221`). Neither measures the enlarged cross-fitted maximum. Joint coverage depends on the member estimates together, and adding a member can change even the original seven intervals.

**Reproduction.** `python -u -B -I probes/D/band_targets.py "$root"` via `bash briefs/short.sh support-band-targets "$REV"`. [Full probe](external-follow-up-audit/probes/D/band_targets.py) and [six observations](external-follow-up-audit/runs/evidence/band-targets.jsonl#L2-L7).

~~~python
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from tests.studies import default_bands as s

f, _ = s.draw_from_seed(s.SCENARIO, 1000, 78037)
def learner():
    return LogisticRegression(C=1e6, max_iter=2000, solver="lbfgs")

base = s.fit_cleverly(f.copy()).simultaneous
print(base.critical_value, base.bands, base.support)
for add in [("ey_obs",), ("par",), ("paf",), ("ey_obs", "par", "paf"), ()]:
    opts = dict(estimands=s.ESTIMANDS + add) if add else dict(n_multiplier=9999)
    b = TMLE(outcome_learner=learner(), treatment_learner=learner(),
             random_state=0, **opts).fit(f.copy(), outcome="Y", treatment="A",
             covariates=[c for c in f if c.startswith("W")]).single().simultaneous
    print(add, b.n_replicates, b.critical_value, b.bands, b.support)
~~~

The seven defaults are `ate`, `att`, `atc`, `ey1`, `ey0`, `rr` and `or`. Expected a supported anchor and an experimental, withheld or explicitly qualified joint reading for each expansion. The last row separately tests the [10,000-draw requirement](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1331-L1335).

| Family | Draws | Critical value | Largest absolute endpoint change among original seven | Joint support |
|---|---:|---:|---:|---|
| Default seven | 10,000 | 2.372622 | Reference | Supported |
| Add ey_obs | 10,000 | 2.455609 | 0.027766 | Supported |
| Add par | 10,000 | 2.381025 | 0.002798 | Supported |
| Add paf | 10,000 | 2.380388 | 0.002586 | Supported |
| Add all three | 10,000 | 2.460021 | 0.029250 | Supported |
| Default seven, draw control | 9,999 | 2.372635 | 0.00000433 | Experimental |

**Controls and warnings.** All six fits had ten folds of 100 with complementary training sets. Assignments matched the anchor row by row and the check detected cyclically shifted labels in all five comparisons. The original seven estimates, SEs and pointwise limits matched exactly, within 1e−10. Every individual record had `influence_curve` status and T02.binary support. Point and band members matched the requested sets. Removing the last requested name from the comparator's band set failed all six membership checks. Every band had a positive finite critical value, finite ordered endpoints, Mammen multipliers, logit band setting, normal reference and alpha .05. The PAF component used the identity scale under the unchanged global setting.

All four expansions exceeded the preassigned 1e−8 endpoint-change threshold. For example, the odds-ratio band moved from [1.445443, 2.633187] to [1.429563, 2.662437] with all three additions. Widening is consistent with taking a larger maximum. The evidence claim is the concern. Only the draw control withdrew support, explicitly citing 9,999 versus 10,000. Both summaries marked that band experimental. There were no stored fit warnings or emitted Python warnings.

**Impact.** A reader deciding which of several risks and effects to report can treat joint protection for an enlarged set as empirically checked, including the new attributable measures and the changed limits on the original seven.

**Suggested fix.** Record the measured joint members for each band configuration and check the actual set before granting band support. Preserve separate pointwise labels.

**Related.** [EFA-088 and EFA-089](external-follow-up-audit/C-contrast-results.md) cover a custom function and loss of a band label on export. Here the fitted object's joint label itself is affirmative. [EFA-045 and EFA-046](external-follow-up-audit/Band-results.md) use the direct repeated-band helper. EFA-027 concerns the sensitivity of a registered control. The present comparison uses a single split plan and the fitted estimator's default band settings for every membership change.

The [independent challenge](external-follow-up-audit/reviews/D-targets-challenge.md) and [fixed replay](external-follow-up-audit/runs/target-review/band.jsonl) checked all 8 records. The [comparison](external-follow-up-audit/DG-reproduction.md) concerns eligibility, with no new coverage study.

---

### EFA-106: The clustered standard-error range omits which variance rule was measured

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Clustered point TMLE, standard errors under cluster-level assignment
- **Location:** [How every method reports uncertainty, The effective number of clusters](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L779-L783), `docs/technical-reference/inference.md:781–783`

**What is wrong.** The page says that at about 40 clusters “the SE is 7% to 17% too large”. It cites X151-F6 without identifying the earlier variance rule. A reader comparing the standard errors returned by the current estimator with the spread of estimates can encounter substantially greater excess on the cited designs.

**Why it is wrong.** The [original comparison](library-audit-2026-12-06/findings/X151-F6.md) used a different calculation. The [same page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L281-L288) separately describes a widening factor. The median widening of an interval and the ratio of root mean estimated variance to empirical standard deviation answer different questions. The earlier range is a historical measurement, with no guarantee across laws.

**Reproduction.** At plans `f169cff412f7ee04363610fc7d7d4dee1651fcdd`, from the audit directory, the [frozen assignment](external-follow-up-audit/briefs/R-F6-worker.md) used `bash briefs/short.sh rmain-f6-main-a f169cff412f7ee04363610fc7d7d4dee1651fcdd 6600 30 pilot=bd67a5e4c0f4ffcfcfdfbf7a1f16d7b0844a2982 fixed cond`. See the [independent arithmetic and seeds](external-follow-up-audit/R-F6-results.md) for the read-only check. For each design there were 1,500 draws of 40 clusters of 50. We reconstructed the older equal-mass statistic on the same fits, replacing only a discarded count read after the old helper requested a removed field.

Read the saved evidence with `python -B -` from the audit directory.

```python
import gzip, json, math, statistics as st, zlib
from pathlib import Path
for cell, law in (("fixed", "ctk20_equal40"), ("cond", "ct_equal40")):
    rows = []
    for j in range(30):
        path = Path(f"runs/R-F6/main/main/{cell}/{j:05}.json.gz")
        with gzip.open(path, "rt") as stream:
            for a in json.load(stream)["attempts"]:
                assert a["seed"] == [zlib.crc32(("fable:" + law).encode()), len(rows)]
                rows.append(a["estimates"]["att"])
    assert len(rows) == 1500
    sd = st.stdev(r["psi"] for r in rows)
    for key in ("historical", "current"):
        v = [r["v3"] if key == "historical" else r["se"]**2 for r in rows]
        print(cell, key, math.sqrt(st.mean(v)) / sd)
```

| ATT, assignment | Historical ratio (MCSE) | Current public ratio (MCSE) | Public pointwise 99% interval |
| --- | ---: | ---: | ---: |
| [Exactly 20 treated](external-follow-up-audit/runs/R-F6/main/logs/rmain-f6-main-a/fixed-summary.jsonl#L12-L14) | 1.14435 (.02226) | 1.27981 (.02607) | [1.21648, 1.34965] |
| [Conditional on a cluster covariate](external-follow-up-audit/runs/R-F6/main/logs/rmain-f6-main-a/cond-summary.jsonl#L12-L14) | 1.03788 (.02444) | 1.35613 (.03354) | [1.27435, 1.44694] |

Only the historical fixed-allocation ATT ratio was primary. Its 99% interval was [1.09076, 1.20456]. The public ratios are descriptive. Uncertainty uses 20,000 whole-attempt bootstrap resamples per design on previously studied seeds.

**Impact.** The distinction matters to analysts assessing precision or planning a cluster study. All estimates in the joint request here were experimental. The comparison cannot establish a coverage or support failure.

**Suggested fix.** Identify the old variance, estimand and design beside the historical range and distinguish the current correction, with a link to current measurements.

**Related.** X151-F6, X151-F4 and X151-F1.

---

### EFA-107: Supported pointwise dose intervals under-cover near the boundary

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** POINT
- **Component:** DoseResponseTMLE, pointwise 95% intervals and support near the boundary
- **Location:** [Pair support](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/dose_response.py#L1274-L1290) and [interval construction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/dose_response.py#L2011-L2040), `src/cleverly/estimators/dose_response.py:1274–1290,1327–1331,2011–2040`. The code assigns `support=_pair_support(configured, below)`.

**What is wrong.** At dose 0.1 and bandwidth 1, the 95% pointwise interval covered the true smoothed mean in 14,925 of 16,000 fresh samples (93.281%, MCSE 0.198 percentage points, exact 99% limits 92.755–93.781%). Every interval was issued as `supported`. The upper endpoint fell below truth 743 times (4.64%) and the lower endpoint exceeded it 332 times (2.08%). At dose 0.25 and bandwidth 0.5 the corresponding coverage was 15,041/16,000 (94.006%, MCSE 0.188 points, exact 99% limits 93.507–94.480%). These are two prespecified points on the same samples.

**What users see.** The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/policies.md#L343-L365) directs readers to the individual intervals and flags. The point says “The registered dose-response study measures this configuration (scenario binary, tail).” The frame says `supported` and `low_support=False`. Both retain general learner and sample-size limits. The short summary prints an ordinary interval. Every fit warned about four **other** pairs below the floor. The separate experimental band also carries a caution. Neither qualifies the two points above. For example, the [public replay at seed 8240000](external-follow-up-audit/runs/R-dose/witness.jsonl#L10) shows 251 rows in the window and node Kish 74.15 for dose 0.1 at bandwidth 1.

**Why it is wrong.** The [technical reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#L327-L334) discloses pooled .936 coverage and asymmetric .925–.94 coverage near the floor under heavy tails. The [earlier acceptance study](library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance/results-reading.txt#L321-L338) saw similar results on this contrast. The gap persists with a conditional density bounded away from zero on the declared dose interval. All 32,000 point readings had node Kish between 60 and 80 with no capped rows. The finite-sample risk is missing where the point is reported. The [registered scenarios](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/dose_response.py#L12-L43) used different sizes and learners. Their acceptance criteria differ from this audit's nominal screen. These results leave the earlier improvement and registered verdict intact.

**Reproduction.** Use [the frozen commands and full result table](external-follow-up-audit/R-dose-F6-results.md) with n = 2,000, the bounded-mean normal contrast law, oracle outcome and binned near-oracle density. Of 4,000 historical draws starting at 60,000, the respective hit counts were 3,762 and 3,768. Both triggered the single declared fourfold confirmation at 8,240,000–8,255,999. Both fresh upper limits were below .948 and the quarter-width controls covered only 5,819 and 5,921 of 16,000. Keep stages separate. [Independent recount](external-follow-up-audit/runs/R-dose/recount.jsonl#L25-L28), [public replay](external-follow-up-audit/reviews/X158-witness-results.md) and [independent challenge](external-follow-up-audit/reviews/X158-final-challenge.md) checked the targets, controls and scope. The other alarm laws lack uniform overlap and do not support the central claim.

Each command below records a separate completed GCP assignment. The two targets share the same confirmation draws.

```bash
REV=9cd9868c5b4e270359dd25323c74a84317434d9c
bash briefs/short.sh rmain-dose-main-a "$REV" 17500 84 a2 a4 contrast milder
bash briefs/short.sh rmain-dose-confirm-contrast-a "$REV" 13900 84 targets=7,12 contrast
bash briefs/short.sh dose-recount 9abc6a760f86144b096f6cb4e98fab2e972b76de
```

Use `python -B -` in the audit directory to inspect the [recount](external-follow-up-audit/runs/R-dose/recount.jsonl#L25-L28). Both confirmation targets use the same 16,000 fresh samples, seeds 8,240,000–8,255,999. Keep the 4,000 historical draws starting at 60,000 separate.

```python
import json
from pathlib import Path
for r in map(json.loads, Path("runs/R-dose/recount.jsonl").read_text(encoding="utf-8").splitlines()):
    if (r.get("event"), r.get("stage"), r.get("cell")) != ("primary", "confirm", "contrast"):
        continue
    if r["index"] in (7, 12):
        c = r["coverage"]
        print(r["index"], r["d"], r["h"], c["hits"], c["m"], c["mcse"],
              c["hi"], r["shortened"]["hits"], r["control_pass"])
```

**Impact.** An analyst using the upper endpoint to rule out an unacceptable risk faces the larger error.

**Suggested fix.** Match the support explanation to the measured scenario and carry the near-floor pointwise risk into the estimate, summary and export. Reassess the support decision against prespecified pointwise checks before broadening it. The experiment does not select a new floor.

**Related.** X158-F6. No evidence of a return of its original targeting error. EFA-021–023 concern bands. EFA-031–032 concern earlier evidence and below-floor wording.

---

### EFA-108: Drift and swap checks repeat the same dose warning throughout a single call

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DIAG
- **Component:** Modified treatment policies, `result.diagnostics.learners()`
- **Location:** [Shared refitter](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/_learner_assessment.py#L694-L708), `src/cleverly/validation/_learner_assessment.py:694–708,1529–1541,1994–2005`. Both loops reach `refitted = estimator.refit(` on the original data.

**What is wrong.** Under the ordinary warning settings, an uncapped shift by 0.5 correctly warns that two of 500 doses exceed the observed maximum. A single drift check emits that identical `PositivityWarning` 20 more times. A swap check adds six more copies, all pointing to `estimators/tmle.py:7799`.

**Why it is wrong.** The [package warning helper](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_warnings.py#L271-L286) anticipates repeated internal work. These loops let the individual warnings through.

**Reproduction.** From the audit directory with the pinned source installed, run `python -I probes/R/swap_warnings.py uncapped` and `python -I probes/R/swap_warnings.py capped` separately. The [fixed probe](external-follow-up-audit/probes/R/swap_warnings.py) uses seeds 21 for the data, 2 for the fit and 0 for diagnostics, with one explicit GLM alternative. Count native headers between stage markers. Expect one useful notice of extrapolation with a count for repeated work. Both checks returned readings. The [uncapped log](external-follow-up-audit/runs/R-swap-warning/uncapped.stderr#L1-L60) contains 20 and six messages, matching the [reported attempts](external-follow-up-audit/runs/R-swap-warning/uncapped.jsonl#L5-L6). Neither preview nor calibration emitted any. With the first cap set to 1, the [control](external-follow-up-audit/runs/R-swap-warning/capped.jsonl#L5-L6) ran 10 and six refits with [no such warning](external-follow-up-audit/runs/R-swap-warning/capped.stderr). The control changes the intervention. It does not establish conditional support. See the [full comparison and recovery record](external-follow-up-audit/R-swap-warning-results.md).

Read the saved evidence with `python -B -` from the audit directory.

```python
from pathlib import Path
for arm in ("uncapped", "capped"):
    counts = {}
    for line in Path(f"runs/R-swap-warning/{arm}.stderr").read_text(encoding="utf-8").splitlines():
        if line.startswith("--- "):
            stage = line.split()[1]
            counts[stage] = 0
        elif "PositivityWarning: policy '+0.5'" in line:
            counts[stage] += 1
    print(arm, {s: counts[s] for s in ("plan", "calibration", "drift", "swaps")})
```

**Impact.** Repetition can hide a new caution or suggest additional support problems.

**Suggested fix.** Preserve the original warning and collect distinct refit warnings with counts. Show one concise summary per check and retain new warnings that arise only during refitting.

**Related.** X172-F9 addressed `refute()` through [a separate refitter](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/refute.py#L6664-L6724). X179-F1 concerns cost. This finding concerns repeated output.

---

### EFA-109: The adaptive trial plan counts a full grid for every final lasso path

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** POINT
- **Component:** `TrialATE`, `AdaptiveTMLEMethod`, `planned_fits().notes`
- **Location:** [src/cleverly/estimators/atmle_result.py:1087–1095](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/atmle_result.py#L1087-L1095) says “penalty paths of 100 penalties each”.

**What is wrong.** Both previews say the solver takes 60 paths of 100
penalties each. Both ran 60 paths. Only the 50 inner-fold calls took 100
grid points each. Every all-row path took between one and seven.

**Why it is wrong.** The [serial solver](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/atmle.py#L2029-L2046)
passes the grid to each inner fold and `grid[: index + 1]` to the
all-row fit after selecting the penalty. Independently, a [zero maximum](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/atmle.py#L597-L604)
gives a singleton grid and skips the serial inner loop. This second case
is a source qualification only.

**Reproduction.** The recorded [trial assignment](external-follow-up-audit/briefs/R-res-early.md)
from the audit directory was `bash briefs/short.sh res-early-trial "$REV" trial` at plans pin
`418d5715d59ff8f35f7aecdbc266e605ee5564fc`. Compare the plan with `resources.path_counts` in
[midcodes](external-follow-up-audit/runs/R-res-early/midcodes.jsonl) and
[midcat](external-follow-up-audit/runs/R-res-early/midcat.jsonl). In order, each group starts with
five 100s. The sixth entries are `4,4,1,3,7,1,3,1,6,1` for codes and
`3,1,1,1,1,2,1,1,1,2` for categories. Those give 5,031 and 5,014 points in total, against the implied 6,000. The [hook](external-follow-up-audit/probes/R/res_early.py#L381-L393)
records the length of the grid passed to each call. The solver slice
independently explains the short entries.

Read the saved evidence with `python -B -` from the audit directory.

```python
import json
from pathlib import Path
for task in ("midcodes", "midcat"):
    lines = Path(f"runs/R-res-early/{task}.jsonl").read_text(encoding="utf-8").splitlines()
    stages = {r["stage"]: r for r in map(json.loads, lines)}
    p, r = stages["plan"], stages["resources"]
    grid = r["path_counts"]
    print(task, p["notes"], p["fits"], r["calls"]["fit_calls"])
    print(len(grid), sum(grid), grid[5::6])
```

**Impact.** A user estimating the work after cross-validation would budget
for a full grid at every final fit. The records establish an inaccurate
solver description. They show no discrepancy in planned learner counts,
no factor-of-two error in total fit count and no effect on the estimate.

**Suggested fix.** State the maximum numbers of paths and grid points,
and say that each all-row path stops at its selected penalty.

**Related.** [X154-F2](library-audit-2026-12-06/findings/X154-F2.md)
concerned an expensive solver with no advance description. A description
now exists. The remaining wording defect can be checked without timing it.

---

### EFA-110: The exposure ranking plan leaves its per-candidate memory note unlabelled

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** COND
- **Component:** `rank_exposures_plan(...).notes` with multiple candidates
- **Location:** [src/cleverly/exposure_ranking.py:1885–1894](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/exposure_ranking.py#L1885-L1894) passes each candidate plan to `builder.absorb`. In [src/cleverly/_planned_fits.py:1822–1824](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_planned_fits.py#L1822-L1824) the rows get a scope but the notes pass through as `self.note(text)`.

**What is wrong.** The 100-candidate plan shows one memory note beginning
“The fit is predicted to need about 13.0 MiB” and describes a check before
the first learner. It never identifies this as one candidate's point fit.
The aggregate plan gives `peak_bytes=None`.

**Why it is wrong.** The [point-fit note](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_memory.py#L740-L760)
describes that fit's own allocations above prepared data. The ranking
planner [omits the retention switch](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/exposure_ranking.py#L1763-L1772)
because it does not change the fit count. The builder [collapses identical notes](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_planned_fits.py#L1733-L1742).
The remaining sentence has lost its scope. The [large-runs guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/rank-exposures.md#large-runs)
separately explains the storage that accumulates across candidates.

**Reproduction.** The recorded [ranking assignment](external-follow-up-audit/briefs/R-res-early.md)
from the audit directory was `bash briefs/short.sh res-early-rank "$REV" rank`
at plans pin `418d5715d59ff8f35f7aecdbc266e605ee5564fc`. Read the `plan`
and `rank` stages of [rank3keep0](external-follow-up-audit/runs/R-res-early/rank3keep0.jsonl) and
[rank3keep1](external-follow-up-audit/runs/R-res-early/rank3keep1.jsonl). Both report 13,624,200
bytes above prepared data for 435 columns and ten folds. The outputs keep
zero versus 100 fits. To verify scope independently of RSS, trace
`engine._planned_fits(candidate_data)` into `absorb` and compare the
candidate-specific rows with the unqualified note. The two arms deliberately
call the same planner. Identical notes alone would be expected.

Read the saved evidence with `python -B -` from the audit directory.

```python
import json
from pathlib import Path
for keep in (0, 1):
    lines = Path(f"runs/R-res-early/rank3keep{keep}.jsonl").read_text(encoding="utf-8").splitlines()
    stages = {r["stage"]: r for r in map(json.loads, lines)}
    plan = stages["plan"]
    print(keep, plan["fits"], plan["peak_bytes"], stages["rank"]["count"])
    print([n for n in plan["notes"] if "13,624,200" in n])
```

**Impact.** Readers can mistake a candidate's check for protection against
the full ranking's peak, especially with default retention. This is an
ambiguity in the public preview. The planner promises fit counts and
reports them correctly. Its note excludes learner workspace, and the RSS
figures do not establish a bad candidate prediction or failed guard.

**Suggested fix.** Label the note as a per-candidate check and say that
the ranking's retained results and joint adjustment require separate memory.

**Related.** [X160-F2](library-audit-2026-12-06/findings/X160-F2.md)
concerned retention of an entire design for every candidate. The present
issue is the scope of the preview, independent of that implementation.

---

### EFA-111: The dose-response memory error suggests changes that cannot reduce the density cost

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** POINT
- **Component:** Dose-response curve preview and direct fitting with a binned treatment density
- **Location:** [src/cleverly/estimators/dose_response.py:1847–1893](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/dose_response.py#L1847-L1893). Both branches say “declare fewer pairs or fewer nodes_per_piece”.

**What is wrong.** The explicit-budget curve preview says the treatment density alone requires 40.41 GiB against 12.11 GiB. Its first two suggested changes affect only the later quadrature work. The same advice appears with automatic budgeting and in the direct fit.

**Why it is wrong.** The [density calculation](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/density.py#L1883-L1919) depends on the treatment, folds, learner, width and bin settings. The guard compares `max(density, after)` with the budget. The pairs and quadrature nodes enter only `after`. Holding the data, folds, classifier and resource settings fixed, even removing all the node work leaves this refusal in place.

**Reproduction.** From the audit directory at plans `418d5715d59ff8f35f7aecdbc266e605ee5564fc`, the [recorded group](external-follow-up-audit/briefs/R-res-early.md) ran `bash briefs/short.sh res-early-dosecheck "$REV" dosecheck`. Use the [curve case](external-follow-up-audit/probes/R/res_early.py#L65-L79) with seeds 0, 100,000 rows, 100 inputs, L0, one job and 13,000,000,000 bytes. The [preview](external-follow-up-audit/runs/R-res-early/curvememgate.jsonl) refused at 93 core bins before any learner. Expect remedies for the density phase alone. The [automatic preview](external-follow-up-audit/runs/R-res-early/curveautogate.jsonl) and [direct fit](external-follow-up-audit/runs/R-res-early/directmemgate.jsonl) repeated the message. With [17 core bins](external-follow-up-audit/runs/R-res-early/curve17memgate.jsonl), the explicit preview counted 20 fits and the probe stopped intentionally at the first learner. The pair and node invariance follows from the formula. No full fit or alternative pair grid was run in this check.

Read the saved evidence with `python -B -` from the audit directory.

```python
import json
from pathlib import Path
for task in ("curvememgate", "curveautogate", "directmemgate", "curve17memgate"):
    lines = Path(f"runs/R-res-early/{task}.jsonl").read_text(encoding="utf-8").splitlines()
    for r in map(json.loads, lines):
        if r["stage"] in ("exception", "plan", "first", "finished"):
            print(task, r["stage"], r.get("phase"), r.get("message"),
                  r.get("fits"), r.get("status"))
```

**Impact.** Analysts can drop scientifically relevant doses or reduce integration accuracy and still receive the same refusal. There is no evidence here of a wrong memory decision or an erroneous fitted value.

**Suggested fix.** Name remedies for each phase that exceeds the budget. Explain the modeling tradeoff in changing the density bins. Reserve reductions in pairs and quadrature for node pressure, and keep the learner workspace caution.

**Related.** [X158-F9](library-audit-2026-12-06/findings/X158-F9.md) concerns cost and earlier budget handling. [X156-F7](library-audit-2026-12-06/findings/X156-F7.md) concerns the existence of a guard. See the [independent challenge](external-follow-up-audit/reviews/R-res-density-challenge.md).

---

### EFA-112: The published longitudinal worker equation omits a fixed memory term

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** DOCS
- **Component:** Longitudinal parallel memory prediction
- **Location:** [What the prediction counts](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L4031-L4056), `docs/technical-reference/longitudinal-tmle.md:4031–4056`, and the [module summary](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/_memory_guard.py#L16-L25) end the parallel fold term with `j WORKER + HELPER`.

**What is wrong.** The equation includes draw shares, 240 MiB for each started worker and 64 MiB for helpers. The [coefficient table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L4154-L4183) also gives a fixed allowance c, which the equation omits.

**Why it is wrong.** For multiple jobs and folds [src/cleverly/longitudinal/_memory_guard.py:2085](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/_memory_guard.py#L2075-L2113) adds `+ c + started` once, before comparing with replicate work and applying the margin. The ten-fold IPSI allowance is 453 MiB. Some SDR and table-free continuous SDR settings also have a positive allowance. Serial and zero-c settings are unaffected. Other dominant phases can hide the discrepancy.

**Reproduction.** From the audit directory at `418d5715d59ff8f35f7aecdbc266e605ee5564fc`, the recorded command was `bash briefs/short.sh res-early-parallel "$REV" parallel`. Use seed 0, 10,000 rows, 100 predictors, five nodes, three tilts, ten folds, four jobs and no bootstrap. Compare the [independent arithmetic](external-follow-up-audit/R-res-early-parallel.md#r-122-the-published-longitudinal-worker-equation-omits-a-fixed-memory-term) with [default](external-follow-up-audit/runs/R-res-early/defaultj4small.jsonl), [15 GB](external-follow-up-audit/runs/R-res-early/g15j4small.jsonl) and [30 GB](external-follow-up-audit/runs/R-res-early/g30j4small.jsonl) previews.

```python
from math import ceil
draw = 381464.3333333333 + 80000 * (
    3.445266104166661 * 150 + 1.1518990048501285 * 50
    + 1.9822039007936785 * 3 + 17.37978764087301 * 15
    + 13.420442947750992 + 7.33073273478836 * 155)
workers = 4 * .7 * draw + (4 * 240 + 64) * 2**20
for c in (0, 453 * 2**20):
    print(ceil(1.35 * (draw + workers + c + 2 * 256 * 80000)))
```

Holding the code coefficients fixed, the printed equation gives 2,323,792,707 bytes. Inserting c gives 2,965,049,359 bytes, matching all three previews. See the [independent review](external-follow-up-audit/reviews/R-ipsi-equation.md).

**Impact.** A reader budgeting 2.5 billion bytes could expect admission from the equation even though the prediction exceeds that budget. This boundary is hypothetical. The plans included the term and all three jobs completed. These forecasts do not measure RSS.

**Suggested fix.** Add c(F) once to both fold-worker equations, state the units and check a positive-c example against the public plan.

**Related.** X157-F7 prompted recalibration. Its original 100k guard comparison remains open.

---

### EFA-113: A declared direct Riesz basis keeps every fold's unused sorted history

- **Severity:** S2
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** POINT
- **Component:** `DirectRiesz(dictionary=Linear(...))`, default theorem tuning
- **Location:** [src/cleverly/riesz/dictionary.py:440–463](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/dictionary.py#L440-L463) builds `knots = tuple(np.sort(train[:, c]) for c in positions)` before checking for a declared dictionary. [direct.py:223–250](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/direct.py#L223-L250) collects every fold and [direct.py:633–641](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/direct.py#L633-L641) keeps the tuple in the representer.

**What is wrong.** Every continuous history column is sorted and copied
for every training fold, including columns unused by a narrow fixed basis.
With ten folds this stores nine full continuous histories in sorted order.

**Why it is wrong.** [Declared bases read raw values](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/dictionary.py#L350-L388).
The other reader, the appendix start, is [disabled under theorem tuning](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/min_distance.py#L972-L988).
Each sort produces an independent float64 array. With V validation folds
partitioning n rows, each row appears in V−1 training sets. For c continuous
history columns, one tuple of fold dictionaries therefore holds exactly
8 × c × n × (V−1) payload bytes in knots. This count needs neither equal
fold sizes nor an RSS inference. The [memory description](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/riesz-tmle.md#memory)
describes a maximum across fold problems. The [direct phase](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/_memory.py#L178-L206)
has no term for this sum. The solver can process one fold at a time while
the dictionaries for all folds remain live.

**Reproduction.** The light hook records categorical widths, not knots.
Subtracting 20 from 100 history columns and 285 from 355 gives 80 and
70 sorted columns. Thus the pilot dimensions imply 57,600,000 and
50,400,000 bytes per ten-fold tuple. These are 7.13 and 1.77 encoded
design equivalents. Do not sum repeated construction calls. Here is the all-continuous check, trimmed to the storage calculation.

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.bases import Linear
from cleverly.riesz import DirectRiesz

rng = np.random.default_rng(19)
w = tuple(f"W{i}" for i in range(100))
frame = pd.DataFrame(rng.uniform(-1, 1, (1000, 100)), columns=w)
frame["A"] = rng.binomial(1, .5, len(frame))
frame["Y"] = rng.binomial(1, .5, len(frame))
effect = CausalStudy(frame, design=PointTreatment(
    outcome="Y", treatment="A", adjustment=w)).identify(ATE())
fit = effect.estimate(method="riesz_tmle", n_folds=10, random_state=0,
    outcome_learner=LogisticRegression(max_iter=1000),
    representer=DirectRiesz(dictionary=Linear(list(w[:5]))))
ds = fit.stacks[0][0].direct.dictionaries
print(sum(a.nbytes for d in ds for a in d.knots), 8 * len(frame) * 101)
```

The derived payload is 7,200,000 bytes versus an 808,000-byte full
outcome design, or 8.91 designs. An implementation that creates knots
only when the estimator needs them would require zero here.

The [independent witness](external-follow-up-audit/probes/R/riesz_witness.py) ran from the audit directory at plans `bd20360ce5e00dad75c29140c263f2c332c7629f` via `bash briefs/short.sh riesz-witness "$REV"`. [Record one](external-follow-up-audit/runs/R-riesz-witness/replay.jsonl#L1) matched all 7,200,000 bytes by address union. All 1,000 buffers were independently owned. No buffer shared the data or histories. The alias control counted overlapping slices once. The 95 unused columns alone cost 6,840,000 bytes, or 8.47 full outcome designs. Both arms share one tuple. This comparison counts it once.

The fit made no empirical-CDF or appendix-start calls. Removing the sorted arrays from a copy preserved every declared column and replayed representer value. The arrays could be rebuilt exactly from the retained histories and row indices. Changing them did affect the appendix helper and the separate default-basis control. Preserve those uses. All 720 solves here converged. The [independent challenge](external-follow-up-audit/reviews/R-riesz-result.md) accounts for the warning on the other example and the resulting supervisor exit 1. Both records were complete.

**Impact.** This retained storage alone exceeds the §7 threshold of about eight designs in the all-continuous example. It grows with the number of folds even when the user selects only five variables. The mixed pilots stay below that threshold on sorted columns alone. No out-of-memory event, unsafe admission or incorrect result was observed.

**Suggested fix.** Build the sorted values only for the default transform
or an appendix start that needs them, preserve any public access lazily
and include unavoidable live storage in sizing.

**Related.** [X155-F5](library-audit-2026-12-06/findings/X155-F5.md)
removed joint categorical tuples. This concerns sorted continuous columns.

---

### EFA-114: A direct Riesz plan calls the full penalty grid an exact solve count

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** POINT
- **Component:** `planned_fits` for direct Riesz with cross-validated theorem penalties
- **Location:** [src/cleverly/riesz/engine.py:598–608](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/engine.py#L598-L608) counts `members * folds.n_folds * (inner + searched)` as “minimum-distance Lasso solves” without an upper-bound flag.

**What is wrong.** The [exact flag](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_planned_fits.py#L448-L460)
says these are the fits made. A successful estimate can omit solves
at the small-penalty end of a singular problem.

**Why it is wrong.** [The path](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/min_distance.py#L576-L599)
breaks before coordinate descent on the first unbounded problem, skipping
all smaller penalties. [Selection](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/min_distance.py#L1022-L1042)
assigns missing inner fits infinite loss and can choose a finite alternative.
A boundedness check is work, but it does not solve the Lasso.

**Reproduction.** The [seeded unit fixture](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_riesz_direct.py#L1466-L1479)
asserts an infinite grid loss alongside a finite selected loss and
convergence. This trimmed check adds a counter to the same input. The plan predicts 2 × 2 × 6 × 6 = 144
representer solves. Expect fewer than 144 calls if the fixture follows
the documented early exit.

```python
from unittest.mock import patch
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_binary_outcome
from cleverly.riesz import min_distance

frame = make_binary_outcome(n=300, seed=1)[0]
effect = CausalStudy(frame, design=PointTreatment(
    outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))).identify(ATE())
kw = dict(method="riesz_tmle", n_folds=2, random_state=0,
          outcome_learner=LogisticRegression(max_iter=1000))
plan = effect.planned_fits(**kw)
with patch.object(min_distance, "coordinate_descent",
                  wraps=min_distance.coordinate_descent) as solve:
    result = effect.estimate(**kw)
print(plan.exact, sum(r.fits for r in plan.rows if r.role == "representer"),
      solve.call_count)
```

The [independent witness](external-follow-up-audit/probes/R/riesz_witness.py) ran from the audit directory at plans `bd20360ce5e00dad75c29140c263f2c332c7629f` via `bash briefs/short.sh riesz-witness "$REV"`. [Record two](external-follow-up-audit/runs/R-riesz-witness/replay.jsonl#L2) showed an exact plan of 144 representer solves plus two outcome fits. Only 142 penalties reached a boundedness check. Two were rejected and two further slots were skipped entirely. There were 140 optimizer calls, including one unfinished call, and two outcome fits. All four selected outer fits converged. The [warning](external-follow-up-audit/runs/R-riesz-witness/replay.stderr) identifies an unfinished inner solve. The child exited zero and the supervisor exited 1 on stderr. No retry.

The fixed penalty and Linear CV controls ran all four and 144 planned solves respectively. Linear used a redundant constant. It controls for absence of skips, without establishing full rank. See the [independent challenge](external-follow-up-audit/reviews/R-riesz-result.md).

**Impact.** Even treating a rejected check as an attempted fit leaves two unvisited penalties. Users cannot treat the exact row as a count of realized solves. This discrepancy falls below the twofold threshold. No effect on the estimate was established.

**Suggested fix.** Label the solve count an upper bound where a grid
can stop early, or report the exact count of nominal grid slots separately.

**Related.** The question arose while reconciling X155-F5's learner log.
Its retention defect is separate.

---

### EFA-115: The point TMLE memory check omits conditional projection width

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** COND
- **Component:** ConditionalContrast, point TMLE planning and admission
- **Location:** `src/cleverly/estimators/tmle.py:5513–5527,7173–7194` uses `len(estimands)` with `(spec.target,)`. `estimators/_memory.py:324–340` charges `3 * counts.estimates` vectors per draw.

**What is wrong.** The prediction stays at 37,735,200 bytes above
prepared data as the basis grows from 71 to 466 to 2,486 terms.
The guard admitted the 466-term model at that budget. Two outputs
alone simultaneously occupied 74,560,000 distinct bytes at fit return.

**Why it is wrong.** The [point memory reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L3546-L3578)
specifies three vectors per reported estimate. One target yields 466
estimates here. The forecast uses five prediction keys and one stem,
giving 29 vectors and 1.35 × (8 × 9,000 × 356 + 8 × 10,000 × 29).
After the check at `tmle.py:5677–5684`, the fit evaluates the
projection (`tmle.py:7784–7801`) and constructs the influence output
(`inference/influence.py:5287–5307`). Neither output belongs to
the learner workspace or prepared input.

**Reproduction.** From the audit directory at the reviewed plans revision
run the [fixed replay](external-follow-up-audit/briefs/R-projection-warm.md).

```bash
bash briefs/short.sh res-early-projection-warm 71d5c32ac065eaac118c072fab11faecabf4c209 projectionwarm
```

The [driver](external-follow-up-audit/probes/R/res_early.py) uses seed 0,
10,000 rows, 100 variables, ten folds, separate L0 logistic outcome
learners by arm, and second-order interactions of 30 linear modifiers.
Compare the note and these two calls with all other options fixed.

```python
for limit in (37_735_199, 37_735_200):
    print(effect.planned_fits(**kw, max_memory_bytes=limit).notes)
    try:
        result = effect.estimate(**kw, max_memory_bytes=limit)
    except Exception as exc:
        print(type(exc).__name__)
    else:
        print(len(result.estimates), result.nuisance.effect_modification.design.nbytes)
```

[Observed](external-follow-up-audit/runs/R-res-early/inter30n10warm.jsonl)
PointMemoryError before any learner at the lower budget, then 30 fits,
466 unchanged estimates and 37,280,000 design bytes. The influence
vectors add the same number of disjoint bytes before any report.
The [independent review](external-follow-up-audit/reviews/R-projection-result.md)
checked occupied spans against prepared covariates. Expect both budgets
to refuse given even this lower bound.

**Impact.** Retained estimator arrays alone require at least 1.976 times
the forecast. The guard compared its prediction correctly. The fit
completed with ample RAM. No hard RSS guarantee or crash is implied.

**Suggested fix.** Use resolved term counts and the largest concurrent
projection phase in both planning and admission. Include influence
outputs, repeats and temporary arrays.

**Related.** [X159-F5](library-audit-2026-12-06/findings/X159-F5.md)
concerns actual copies. Its larger cell remains unverified.

---

### EFA-116: Repeated intercept scans make one heterogeneity test cost more than the fit

- **Severity:** S2
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** COND
- **Component:** `result.heterogeneity_test()` for a fitted conditional contrast
- **Location:** `src/cleverly/estimators/base.py:1753–1766` evaluates `if j not in contrast.intercept_columns` for every term, then reads the property again. `src/cleverly/effect_modification.py:659–667` checks `np.allclose(column, 1.0)` across unnamed candidates on each read.

**What is wrong.** The test scans the same basis 467 times with 466
terms. Even the first 466 scans build a list used only in the
multiple-draw branch. This post-fit check took 2.69 times the full fit
without a learner call.

**Why it is wrong.** The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/conditional-effects.md#L110-L125)
uses the joint test to check variation. I apply §7's no-refit comparison
to this use even though the method belongs to inference. Identifying
the constant columns takes order nK work with one scan and order nK²
here. The covariance, rank and solve still entail order nK² + K³.
The excess is avoidable even with those computations unchanged.

**Reproduction.** Run the [seed-0 replay](external-follow-up-audit/briefs/R-projection-warm.md)
with the same 10,000 × 100 inputs as EFA-115.

```bash
bash briefs/short.sh res-early-projection-warm 71d5c32ac065eaac118c072fab11faecabf4c209 projectionwarm
```

```python
for i in range(4):
    result = workload.fit()
    test = result.heterogeneity_test()
```

The [driver](external-follow-up-audit/probes/R/res_early.py) times
the test separately before reporting the curve and interval. Discard
the first timing per case. The [interaction](external-follow-up-audit/runs/R-res-early/inter30n10warm.jsonl)
warm median was 13.1018 s against 4.8669 s for fitting. All three
comparisons reversed for [Linear](external-follow-up-audit/runs/R-res-early/linear70n10warm.jsonl),
0.2574 versus 1.1271 s. Neither report called a learner.
On the last interaction fit, forwarding all property reads took
13.2432 s. Reusing the first exact tuple within that call took
0.1244 s. The complete result including selected terms matched the
native test in both controls, Wald 673.1451 on 465 df.

**Impact.** A check after fitting can dominate elapsed time. Even
adding build and plan to each fit leaves a ratio of 2.43 here.
The [independent review](external-follow-up-audit/reviews/R-projection-result.md)
separates the fixed-order mechanism check from the warm medians.
A slower learner may reverse the ratio. The 70-modifier interaction
[pilot](external-follow-up-audit/R-res-early-projection.md) is cold
only. No statistical error or general speedup is inferred.

**Suggested fix.** Capture the tuple once per test and defer the name
list until needed. Preserve both single and multiple-draw covariance.

**Related.** X159-F2 concerns bands and X159-F5 concerns fit memory.

---

### EFA-117: A Fay refusal tells users their unadjusted jackknife weights were adjusted

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DATA
- **Component:** ReplicateDesign, Fay validation
- **Location:** `src/cleverly/data/replicates.py:177–182,498–555,908–916`, `adjusted = bool(np.any(low == high))` and “were adjusted within the replicate”

**What is wrong.** Unadjusted delete-one jackknife columns declared
as Fay correctly stop. The error asserts an adjustment occurred
and directs the user to supply PSU and agency degrees of freedom.
It omits the basic check of the replicate type, columns and rho.

**Why it is wrong.** With positive full weights, unadjusted Fay at
rho 0.5 uses multipliers 0.5 and 1.5. The code detects ambiguous or
incompatible factors. It cannot establish the history of a file.
The [archived generator](../rows/X151/probes/p09_replicate_type_mismatch.py)
deletes one PSU per replicate and scales the survivors by 32/31.
No additional adjustment occurred.

**Reproduction.** See the [historical A command and setup](external-follow-up-audit/R-historical-a-results.md)
at plans `67c7414a7e3162917920186228e28b691654cf0f`. In its
seed-4 frame with 1,600 rows and PSU supplied, run this comparison
with the original in-sample ATE helper.

```python
psu = np.arange(1600) % 32
f["psu"], f["st"] = psu, psu // 2
jk1 = {f"j{g}": f["w"].to_numpy() * np.where(psu == g, 0., 32/31)
       for g in range(32)}
f = pd.concat([f, pd.DataFrame(jk1)], axis=1)
print(fit(jk1, type="JK1"))
print(fit(jk1, type="Fay", rho=0.5, strata="st"))
```

[Observed](external-follow-up-audit/runs/R-fixed/f2.jsonl) JK1 SE
0.0578, then CapabilityError claiming Fay column j0 was adjusted.
Expected a refusal naming the incompatible pattern and asking for
design verification. The 16-PSU and cross-fitted checks agree.

**Impact.** Supplying both metadata fields can leave the wrong type
in place. At rho 0.5 with default scales and identical linearized
replicates, the implied variance factor relative to JK1 is 4/31.
That is [source arithmetic](external-follow-up-audit/reviews/R-fay-challenge.md).
No such variance was returned in this replay. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/data-design.md#L650-L668)
requires agency type and df. The evidence supports a diagnostic
defect only.

**Suggested fix.** State the observed mismatch. Ask for agency
metadata only after confirming adjusted Fay and name any missing fields.

**Related.** X151-F2's BRR and JK1 swaps now refuse correctly.

---

### EFA-118: Two sample sizes decide whether a declared Riesz sieve qualifies for an interval

- **Severity:** S3
- **Confidence:** confirmed
- **Basis:** exact derivation of the dictionary decision.
- **Lens:** validity
- **Area:** POINT
- **Component:** `DirectRiesz(dictionary=Sieve(...))`
- **Location:** [src/cleverly/riesz/dictionary.py:69,201–251](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/dictionary.py#L201-L251), `:263–272,449–456`, `riesz/engine.py:690–716`, [Riesz-representer TMLE, The direct representer, Dictionary kind](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/riesz-tmle.md#L173-L180).

**What is wrong.** The technical reference requires a full cosine tensor with a schedule that “grows without bound”. The code reads a callable at 1,000 and 1,000,000,000 and uses `return large > small`. That can admit an eventually fixed span and exclude a slowly growing schedule. An integer or a mapping is always treated as fixed.

**Why it is wrong.** [DirectRiesz](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/representers.py#L79-L91) accepts a schedule and states “Any other dictionary that is not dense withholds the interval.” A capped callable is a permitted size declaration (`bases.py:1673–1688,1714–1743`, `riesz/dictionary.py:479–500`). For p10 with a cap at four, no member has a W1 frequency above four. Under the independent uniform W1 law, `cos(5π(W1+1)/2)` is nonzero and orthogonal to every such tensor column and the constant, by cosine orthogonality and independence from W2 and Z. See `bases.py:741–748` and `riesz/dictionary.py:331–355` for the actual domain and evaluation. The union lies in a finite-dimensional span. No analyst assumption about learner rates can make this dictionary dense on that history.

**Reproduction.** From the audit directory at the [reviewed revision](external-follow-up-audit/R-recovered-effects-results.md) run `bash briefs/short.sh odds-a 8b1c4b0689abb9cf54583c1a2bf90366612942a1 odds-plus`. The [recorded command](external-follow-up-audit/R-recovered-effects-results.md) supplies the p10 and p10b inputs. The following minimal deterministic check isolates the decision, with expected outputs derived from source. This additional snippet and the capped fit were **not executed**. It needs no sample or random draws.

```python
from cleverly.bases import Cosine, Indicators, Sieve, Tensor
from cleverly.riesz.dictionary import dictionary_kind

names = ("W1", "W2", "Z")
def kind(schedule, size):
    a, b = [Cosine([w], size, domains={w: (-1., 1.)}) for w in names[:2]]
    q = Tensor(Tensor(a, b), Indicators("Z", (0., 1.)))
    return dictionary_kind(Sieve(q, schedule), names, (True, True, False))

grow = lambda m: max(3, int(m**0.2))
print(kind(grow, 3))                       # sieve
print(kind(lambda m: min(4, grow(m)), 3))  # sieve, expected fixed
print(kind(lambda m: 3 + int(m >= 1024), 4))  # sieve, expected fixed
print(kind({1: 3, 1024: 4}, 4))               # fixed
```

The capped callable returns 3 and 4 at the probes. It matches p10's uncapped schedule at every actual training size up to 1,200. Both pass the growth check, take the `_grown` branch and avoid the fixed-dictionary gate. The general `Sieve.at` caps the supplied basis (`bases.py:1743–1759`). The direct engine bypasses that cap for a recognized growing sieve. The last two lines isolate the growth decision even when the declared maximum of four is respected. Those schedules agree at every positive integer, independently of floating-point roots, yet only the callable passes.

[Point line 7](external-follow-up-audit/runs/R-recovered/point.jsonl#L7) actually reports the uncapped full tensor as `experimental sparse_arm_plugin`, `dictionary='declared_sieve'`. This status permits a shown interval (`_inference_status.py:1667–1673`). No endpoints were logged. The converse [keys line 12](external-follow-up-audit/runs/R-recovered/keys.jsonl#L12) uses size-one cosines and `1 + int(np.log10(np.log10(m)))`. It returns 1 at both probes and reaches 2 at 10¹⁰. The rule selects fixed, and the direct engine then uses the capped `Sieve.at`. The archived formula has small-m domain limitations. An everywhere-defined slow alternative `1 + len(str(m)) // 11` also returns 1 at both probes and grows without bound. Neither slow growth alone nor the printed `nan` establishes entitlement to inference.

Specifically, p10b line 35 prints `r.get('std_err', r.get('se', float('nan')))`. Fixed dictionaries trigger withholding (`riesz/direct.py:312–314`, `riesz/engine.py:703–716`, `_inference_status.py:1958–1977`). `inference/influence.py:345,386–415,2487–2515` uses `plugin_std_err` for a diagnostic. The lookup misses that column. The receipt cannot establish a numerical NaN, a particular winning status if another refusal also applies, or a missing diagnostic. It suppresses warnings. The uncapped point run had empty stderr. No warning or interval was observed for the derived capped case.

See the [independent review](external-follow-up-audit/reviews/R-sieve-growth-challenge.md).

**Impact.** A user can declare a bounded schedule and pass the dictionary requirement for showing an interval that the public contract says to withhold. The result still has experimental support. Other status checks and the analyst's duty to assess nuisance rates and approximation remain. The exact issue is the inference gate. No incorrect SE, interval coverage failure, or false supported label is established. The modest severity reflects that limit. The same helper is used on regimen histories, without a matched all-stage test here.

**Suggested fix.** Treat an arbitrary callable as unverified unless the user explicitly declares the growth assumption or selects a recognized schedule, and document when the direct engine overrides the basis cap. Test an equivalent capped callable and mapping plus a slowly growing declaration.

**Related.** X155-F4 separates user settings from registered support. That separation survives this check. R2 defers further inference work, while the existing public withholding rule is at issue here.

---

### EFA-119: Direct Riesz reports a below-floor arm count when the count is unavailable

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** `riesz_tmle` point arm support reason
- **Location:** [src/cleverly/estimators/_arm_leverage.py:288–289,325–362,395–398](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_arm_leverage.py#L325-L362), `src/cleverly/_support.py:3486–3494`, `src/cleverly/_inference_status.py:1635–1673`.

**What is wrong.** The default RR support reason claims that the arm has “fewer effective rows than the arm support floor”. The direct representer supplies no arm propensity for this count. The code appends `"The arm count is not available for this estimator."` to the generic sparse-arm explanation.

**Why it is wrong.** [How every method reports uncertainty, Arm leverage correction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L377-L381) says this branch keeps its variance and gives unavailability as the reason. `arm_counts` returns `None` when `nuisance.riesz is not None`. The missing-count branch calls `_labelled` and returns before the correction. `support_for` inserts the generic `shown_reason` and `_sparse_support` appends the note from line 63. The full status reference itself acknowledges both cases. The generic plain explanation additionally says the interval is widened, though this receipt did not exercise a separate summary rendering.

**Reproduction.** From the audit directory at the [reviewed revision](external-follow-up-audit/R-recovered-effects-results.md) run `bash briefs/short.sh odds-a 8b1c4b0689abb9cf54583c1a2bf90366612942a1 odds-plus`. The [recorded launch](external-follow-up-audit/R-recovered-effects-results.md) runs `point`. In the historical p10 setup, lines 1–16 and 18–37, the minimal seeded call is

```python
row("direct default RR", estimand=RiskRatio())
```

[Point line 4](external-follow-up-audit/runs/R-recovered/point.jsonl#L4) gives `rr experimental sparse_arm_plugin` and the quoted below-floor claim. The archived print truncates at 140 characters. The later unavailability sentence follows from the pinned source. Empty stderr, no count value or interval endpoints printed. Under the documented override the expected final label is experimental with unavailability alone as the explanation. The original driver expectation of supported is retained above as a failed positive control.

See the [independent review](external-follow-up-audit/reviews/R-unknown-arm-reason.md).

**Impact.** A reader could infer measured poor overlap and a variance adjustment from a method that supplied no such measurement. The appended note mitigates the error but leaves contradictory explanations. No error in the final label or variance is shown.

**Suggested fix.** Select the explanation from the measured versus unavailable branch and preserve any independent option mismatch. Use the same distinction in the plain summary.

**Related.** X151-F5 motivated the sparse-arm override. EFA-007 addresses the guide's prediction of the final label. Correcting that guide alone leaves the erroneous explanation in the returned result.

---

### EFA-120: Direct continuous-time survival fitting raises a raw error without naming the text covariate

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SURV
- **Component:** `ContinuousSurvivalTMLE.fit` frame validation
- **Location:** [src/cleverly/survival/engine.py:1058–1059,1076–1077,1093–1107](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/engine.py#L1058-L1107)

**What is wrong.** A text baseline on the public direct fit raises a raw `ValueError` naming the value `'hi'`. It omits the column and the encoding remedy.

**Why it is wrong.** [What is refused](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L1062-L1068) promises “`DataError` naming the column” for a text or category covariate. The direct fit and its private planning method share a container builder that calls `frame[name].to_numpy().astype(float)` at line 1105. Its finiteness check comes too late. The continuous study route in `src/cleverly/study.py:2319–2332` goes through `survival/data.py:114`, which calls `refuse_non_numeric` (`utils/frames.py:237–267`). The related test in `tests/unit/test_longitudinal_text_covariates.py:293–300` exercises that container. These route and planning distinctions follow from source. The later exception list on the same page (lines 1093–1101) omits this case from its DataError list. A plain ValueError meets neither that list nor the explicit table promise.

**Reproduction.** Run `bash briefs/short.sh long-all aafd64606630fabbc2c7f0a25ada24eee5810dc2 categories,views,separate,hazard,classes,trim,identity,bca,blip,control,placebo,keys` from the audit directory. That command runs `views`. The seeded case uses `rows/X170/probes/law.py` at plans `3b49d2bad7b3adad1c8da6cda6f9cab484b20eb9` alongside `p02_edges.py` line 55.

```python
import numpy as np
from law import draw
from cleverly.survival import ContinuousSurvivalTMLE, CoxHazard

f = draw(600, seed=3)
g = f.assign(x3=np.where(f.x1 > 0, "hi", "lo"))
m = ContinuousSurvivalTMLE((1., 2.), cross_fit=False, random_state=0,
                           hazard_library=[CoxHazard("main")],
                           censoring_library=[CoxHazard("main")])
m.fit(g, time="time", event="event", treatment="A", baseline=["x1", "x2", "x3"])
```

[Observed](external-follow-up-audit/runs/R-long/views.jsonl#L9-L12) `ValueError: could not convert string to float: 'hi'`. Expected `DataError` naming `x3`. The base numeric fit on `f` with just `x1,x2` completed without warnings. The control removes x3 entirely.

See the [independent review](external-follow-up-audit/reviews/R-cts-input-review.md).

**Impact.** A caller catching `DataError` can miss this one. `DataError` subclasses `ValueError` (`src/cleverly/exceptions.py:166`), so catching the narrower type leaves a plain `ValueError` uncaught. A user with several text columns has to locate the culprit. Numeric-looking labels could pass this cast as magnitudes, a source-level risk only. The receipt demonstrates a wrong refusal on an unsupported input, with no numerical result.

**Suggested fix.** Apply the same dtype guard before the direct cast. Cover direct fitting and planning with text and numeric-looking categories and keep the numeric control.

**Related.** This is the surviving X170 example explicitly recorded in [X163-F1](library-audit-2026-12-06/findings/X163-F1.md#L47-L50). [X170-F1](library-audit-2026-12-06/findings/X170-F1.md) covered other invalid shapes, columns and fold counts in the same script. X170-F2 concerned invalid settings and F3/F4 concerned scale. No matching EFA cause found.

---

### EFA-121: A marginal-bounds summary gives the same gamma to licensed and descriptive rows

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SENS
- **Component:** Marginal sensitivity limits and their summary
- **Location:** [src/cleverly/validation/_interpretation.py:1136–1143](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/_interpretation.py#L1136-L1143), `src/cleverly/sensitivity/_summaries.py:1123–1132,1158–1167`

**What is wrong.** At γ = 1.500001 the reading reports “strength 1.5 (above 1.5)”. The two printed rows for γ = 1.5 and 1.500001 are identical, both labelled 1.5. Only the latter is descriptive. The warning names 1.500001 correctly, but neither displayed row has that identifier.

**Why it is wrong.** The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md#L412-L418) says the summary marks intervals above the measured 1.5 as descriptive. The comparison retains a relative tolerance of 1e−9. The reason formats `{fit.strength:.4g}`, the table `{row.gamma:g}` and the warning `{value:.10g}`.

**Reproduction.** Run `bash briefs/short.sh finalslice-all 0feb96db17612c3aeb6f8e451db7b075c64a2fa2 bands,gamma,tips,cache,units,propensity,missing,walk,clusters,assessment` from the audit directory. Read task `gamma`. The [driver](external-follow-up-audit/probes/R/final_slice.py#L86-L101) uses X176 p06 up to its grid loop (seed 0, n = 8,000, 20 covariates, five folds). With that `res`,

```python
b = res.sensitivity.marginal_bounds(gamma=(1.5, 1.500001))
for row in b.rows:
    print(row.gamma, row.limit_licensed, row.limit_reading.sentence)
print(b.to_frame().to_string(), b.summary())
```

[Observed](external-follow-up-audit/runs/R-final-slice/gamma.jsonl#L99-L123) L2/True then L0/False with distinct values in the frame. Both summary rows show `1.5  0.681  1.326  [0.635, 1.372]`. Expected readable, distinct grid keys that match the warning. The separated 1.5, 3, 6 grid identifies the descriptive rows correctly.

See the [independent review](external-follow-up-audit/reviews/R-threshold-rendering.md).

**Impact.** A reader of the printed report cannot map its warning to the interval by the displayed gamma. This affects the interpretation of which row has evidence. The license decision and numerical frame are correct.

**Suggested fix.** Use consistent, distinguishing precision in the reason, grid, breakdown and warning. Mark descriptive rows directly.

**Related.** X176-F1 fixed the decision. EFA-044 concerns a different formatter in dose-response support.

---

### EFA-122: The missingness reason prints a floor of 0.01 above 0.01

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** Point TMLE nuisance floor
- **Location:** [src/cleverly/_support.py:4045–4055](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L4045-L4055)

**What is wrong.** For a valid floor of 0.010001 the reason says “nuisance_bound=0.01, above the floor 0.01 every study ran.” It then recommends 0.01 or lower.

**Why it is wrong.** [Point-treatment TMLE, Variations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L840-L850) distinguishes 0.01 from a higher floor. The implementation compares against 0.01 times (1 + 1e−9) but displays the input as `{floor:.4g}`.

**Reproduction.** Run `bash briefs/short.sh finalslice-all 0feb96db17612c3aeb6f8e451db7b075c64a2fa2 bands,gamma,tips,cache,units,propensity,missing,walk,clusters,assessment` from the audit directory. Read task `missing`. The [driver](external-follow-up-audit/probes/R/final_slice.py#L178-L182) extends [p15](library-audit-2026-12-06/evidence/X182/probes/p15_nuisance_bound_label.py) (seed 0, n = 2,000). With that frame and imports,

```python
glm = LogisticRegression(C=np.inf, max_iter=1000)
for cf in (False, True):
    m = TMLE(outcome_learner=glm, treatment_learner=glm,
             missingness_learner=glm, nuisance_bound=0.010001,
             cross_fit=cf, random_state=0, estimands=("ate",))
    print(m.fit(frame, outcome="Y", treatment="A", delta="D")
          .single().estimates["ate"].support.reason)
```

[Both splits](external-follow-up-audit/runs/R-final-slice/missing.jsonl#L17-L20) print the same contradictory comparison. Expected 0.010001 above 0.01. The actual 0.01 control excludes this condition and 0.1 and 0.3 display distinctly.

**Related derivation for treatment bounds.** All eight recorded settings were distinguishable. Separately, for the T02.binary comparison at n = 4,000, a pair (0.025001, 0.975) fails the lower-end test against both the studied (0.025, 0.975) and the automatic lower limit 5/(√4000 log 4000) < 0.01. `_support.py:3581–3593,3643–3659` uses four significant digits for both pairs. Thus the reason would call (0.025, 0.975) narrower than (0.025, 0.975). This follows from the formatter and comparison alone (`_support_rows.py:9133–9167`, `utils/bounds.py:140–166,169–179`). This extra pair was never run.

See the [independent review](external-follow-up-audit/reviews/R-threshold-rendering.md).

**Impact.** Users cannot see what to change from the displayed floor. The missingness condition was correctly applied, and an independent sparse-arm condition also affected both boundary fits. No incorrect support label or numerical defect is demonstrated.

**Suggested fix.** Increase precision whenever the displayed inputs would conceal a failed comparison, including either endpoint of a treatment bound.

**Related.** X182-F7, X182-F5 and EFA-044. The latter concerns `estimators/dose_response.py`, which these reasons do not use.

---

### EFA-123: The LTMLE guide promises a runtime estimate and warning unavailable in 0.2.11

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** DOCS
- **Component:** Estimators over time, default LTMLE learners and `CausalStudy.planned_fits`
- **Location:** [Longitudinal TMLE, the default](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/longitudinal-estimators.md#L26-L32), `docs/user-guide/longitudinal-estimators.md:26–32` at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

**What is wrong.** Immediately after describing a five-time-point fit at 100,000 people and 100 covariates, the guide says “`planned_fits` prices such a fit before you run it, and the fit warns first when it would take more than an hour even on every core.” Neither learner-time feature is active for this ordinary LTMLE call.

**Why it is wrong.** The linked [Know what the default learners cost](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/run-time-and-memory.md#L68-L92) and [release notes](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/development/release-notes-0.2.11.md#L163-L166) explain that the model failed its holdout check. The [price table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/_cost.py#L615-L622) is empty (`COSTS: dict[tuple[str, str], MemberCost] = {}`). Missing entries [return `NotPriced`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/_cost.py#L667-L669). With no priced rows, [`default_core_hours`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_planned_fits.py#L467-L483) returns `None`. The [cost check](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_cost_check.py#L367-L390) returns before computing the hour threshold for this fit, which has no separate search or serial work. The promise cannot be rescued by interpreting “prices” as a fit count. The same sentence specifies an hour threshold.

**Reproduction.** The following is a trimmed preview of the [archived route](https://github.com/esbraun/cleverly-beta-plans/blob/251857bbd2d5599d0267abddac1e5afbc23a1aac/external-review/external-follow-up-audit/probes/R/res_mid_routes.py#L116-L158). From the plans repository's `external-review/library-audit-2026-12-06` directory with the pinned library, use `python -` with this input. No model training is needed.

```python
import cleverly
from harness.data import make

frame, truth = make("longitudinal", n=100_000, p=100, categorical="codes", seed=0)
study = cleverly.CausalStudy(frame, design=cleverly.LongitudinalTreatment(**truth.design))
target = cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never")
plan = study.planned_fits(target, random_state=0, n_jobs=1)
print(plan.total_fits, plan.exact, plan.default_core_hours, len(plan.serial_work))
```

The [actual default record](external-follow-up-audit/runs/R-res-mid/default.jsonl#L8-L14) gives `200 False None 0` for those fields. The 200 is an upper count of top-level fits. The 1,265,829,786 bytes in the notes are a memory extrapolation. The promised runtime estimate is absent. The receipt does not record the full unpriced-member breakdown.

The [declared driver command](external-follow-up-audit/briefs/R-res-mid.md#mechanical-assignment) was `bash briefs/short.sh rmid-cat-a 251857bbd2d5599d0267abddac1e5afbc23a1aac all`. The archived default builder passed `None` for all four learner roles. It recorded zero warnings at plan and estimate entry, reaching the intentional stop at [`_fit_preflighted`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L7843-L7849) after the [decorated fit's cost check](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L7691-L7696) and before training. The [L0 control](external-follow-up-audit/runs/R-res-mid/cheap.jsonl#L8-L14) was also unpriced and silent, as expected for custom learners. The recorder's `priced=1` [counts a returned plan](external-follow-up-audit/probes/R/res_mid.py#L84-L93) even when hours are absent. The historical one-thread timeout alone does not prove that this eight-CPU run would exceed an hour with every core busy. The evidence against the conditional warning promise is the disabled code path.

See the [independent review](external-follow-up-audit/R-mid-cat-results.md).

**Impact.** An analyst following the longitudinal guide might use the absence of a warning as evidence that an overnight or interactive run fits their time budget. The guide does give the historical five-hour lower bound and a faster CatBoost example, and its link contains accurate advice. Neither gives a time estimate for the analyst's own panel. The issue affects scheduling and resource decisions. There is no evidence of a changed numerical result.

**Suggested fix.** Keep the historical comparison, state that 0.2.11 counts fits but cannot warn on default-learner time, and point users to `unpriced_members`, `unpriced_fits` and a representative timing with matching thread settings.

**Related.** [X163-F10](library-audit-2026-12-06/findings/X163-F10.md) remains open under X138. This entry covers only the contradictory documentation added to the longitudinal guide.

---

### EFA-124: The continuous-time price describes quadratic growth even on a fixed time grid

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** SURV
- **Component:** ContinuousSurvivalTMLE serial work explanation
- **Location:** [engine.py lines 1651–1669](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/engine.py#L1651-L1669) and [technical reference lines 266–269](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L266-L269)

**What is wrong.** Both rounded previews tell the reader that work grows “about as the square of the units” because observed event times grow with them. The explanation is unconditional even when both displayed grid counts are 20.

**Why it is wrong.** A pass costs about n × G × J. With follow-up recorded in tenths through 2, there are at most 20 positive times. Both grids already contain all 20. With fixed support, horizon and cause count, this part of each pass grows linearly in n. The grid can grow on new data when previously unobserved times appear, time support changes or resolution increases. The usual quadratic description fits many distinct-time samples. A single preview cannot infer the future sampling design.

**Reproduction.** The [seeded route](external-follow-up-audit/probes/R/res_mid_routes.py#L49-L59) and [rounding control](external-follow-up-audit/probes/R/res_mid_routes.py#L79-L91) were run from the audit directory with `bash briefs/short.sh rmid-walk-a 251857bbd2d5599d0267abddac1e5afbc23a1aac all`. Compare `serial[0].why` and `core_seconds` in [tied10](external-follow-up-audit/runs/R-res-mid/tied10.jsonl#L10) and [binned](external-follow-up-audit/runs/R-res-mid/binned.jsonl#L10). Their 0.52 and 5.2 second point prices scale with the tenfold unit count. The same wording appears in the [distinct-time control](external-follow-up-audit/runs/R-res-mid/grid.jsonl#L10). This is a deterministic preview comparison. The two sample sizes use different treatment learners, and no fit-time slope is inferred.

The point data used seed 0 and the two-cause event and censoring times used seed 1700. Follow-up was rounded upward to tenths. Read the recorded comparisons from the audit directory.

```python
import json
from pathlib import Path

for case in ("tied10", "binned", "grid"):
    lines = Path(f"runs/R-res-mid/{case}.jsonl").read_text(encoding="utf-8").splitlines()
    price = json.loads(lines[9])["serial"][0]
    print(case, price["core_seconds"], price["why"])
```

See the [independent review](external-follow-up-audit/reviews/R-tied-price.md).

**Impact.** A reader planning a larger sample with unchanged time resolution could overstate the growth of the walk. The numeric grid-specific prices and warning decisions agree with the design here. No estimate error or missing warning follows.

**Suggested fix.** State the per-pass dependence on units, kept times and causes. Qualify the quadratic case by growth in distinct times and give the fixed-grid case separately. Keep the disclosure that switching estimators to a binned target changes the question.

**Related.** X170-F3 concerned missing advance cost disclosure. This qualification concerns the explanation added with the price. X170-F4 concerned retention. Neither historical defect is reopened by this wording issue.

---

### EFA-125: The CatBoost thread advice omits the separate prediction setting

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** LEARN
- **Component:** Point TMLE with a user-supplied CatBoostClassifier
- **Location:** [Use more cores](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/run-time-and-memory.md#L182-L190), [classifier adapter](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/_fitting.py#L740-L743) and [treatment prediction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/_fitting.py#L803-L805)

**What is wrong.** The guide correctly excludes CatBoost's private pool from the library limit. It says these learners “use all cores (LightGBM all physical cores) unless you set CatBoost's `thread_count` or LightGBM's `n_jobs` yourself.” It leaves out the separate thread choice for prediction. A user who sets the classifier's constructor count to one still gets the default prediction setting.

**Why it is wrong.** The binary treatment path delegates to the classifier adapter, which calls `estimator.predict_proba(matrix)` under the numerical pool limit. [CatBoost 1.2.10](https://github.com/catboost/catboost/blob/v1.2.10/catboost/python-package/catboost/core.py#L5131-L5168) has a separate prediction argument defaulting to −1. The [instrumented serial path](external-follow-up-audit/probes/H1/threads.py#L111-L157) asserts that no count was passed and changes just that keyword in the control. The stored −1 marks omission. The library preserves the constructor setting as documented.

**Reproduction.** The exact single-case invocations inside the pinned worker environment were as follows, each under the original 120-second wrapper. These identify the recorded cases only.

```bash
"$py" -u -B probes/H1/threads.py explicit
"$py" -u -B probes/H1/threads.py default
```

Seed 7319, 32,000 independent rows with 24 standard normal columns, fair binary treatment A and binary outcome probability `0.35 + 0.12*A + 0.1*tanh(x0)`. Use [the frozen generator and classifier](external-follow-up-audit/probes/H1/threads.py#L59-L75), four folds, ATE reference zero, one job, one library thread and two CatBoost classifiers with 64 iterations, depth six and constructor `thread_count=1`. Each estimate is followed by 256 predictions on the last 8,000 × 25 matrix with the same fitted model under `thread_limit(1)`. No additional fits or Monte Carlo claim.

| Case | Training effective CPUs | Original predictions s / effective CPUs | Replay s / effective CPUs / caller CPUs |
|---|---:|---:|---:|
| [explicit](external-follow-up-audit/runs/H-threads/explicit.jsonl) | 1.023 | 0.04855 / 1.001 | 0.62736 / 1.002 / 0.618 |
| [default](external-follow-up-audit/runs/H-threads/default.jsonl) | 1.023 | 0.05123 / 5.711 | 0.78934 / 5.637 / 0.620 |

If the constructor controlled prediction, both replay rates should remain near one. Both replays exceed 0.20 s, with default above 1.25 and explicit below 1.20. Similar caller CPU rates locate the additional consumption outside the calling thread. The original predictions are descriptive only because both totals are under 0.20 s.

See the [independent review](external-follow-up-audit/reviews/H-threads-challenge.md).

**Impact.** Users budgeting CPU across concurrent work can underestimate prediction demand even after configuring a single-thread learner. The demonstrated effect is serial backend CPU consumption. There is no measured concurrent oversubscription, estimator error or speedup claim.

**Suggested fix.** Explain the separate prediction default and show a clone-compatible classifier wrapper that passes the desired count to both construction and prediction.

**Related.** [X146-F4](library-audit-2026-12-06/findings/X146-F4.md) established that the numerical cap misses private learner pools. This is a gap in the remedy for users who already set the recommended constructor value. The distinct prediction call and controlled keyword comparison establish the narrower issue. The memory findings X150-F8 and X163-F9 remain separate.

---

### EFA-126: Foldwise DR advises collecting rare-level observations when BRR permits only two folds

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** POINT
- **Component:** DR-TMLE planning with stratified BRR replicate weights
- **Location:** [src/cleverly/estimators/_strata.py:421–438](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_strata.py#L421-L438) appends [learners/crossfit.py:137–141](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/crossfit.py#L137-L141), “Either {remedy}, or collect more observations at the rare level.”

**What is wrong.** The planner correctly refuses a foldwise reduction when only two outer folds exist. It names arm 0 and offers both pooled reduction and more observations at a rare level. In this design the two folds exhaust the sample for every arm. Adding observations to the same PSUs cannot make the foldwise request feasible.

**Why it is wrong.** The [survey guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/data-design.md#L662-L668) states that stratified BRR caps the folds at two. [The fold draw](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/tmle.py#L7434-L7448) delegates to [PSU balancing](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/crossfit.py#L1441-L1475), which sets `resolved = int(min(n_folds, min(sizes)))` using positive-weight PSU counts. All 16 strata here contain two such units. [DR checks the requested count](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/drtmle.py#L887-L901) against three. After the draw the [planner](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/drtmle.py#L1238-L1246) instead checks trainability outside each fold pair. For labels 0 and 1, `(assignment != 0) & (assignment != 1)` is false everywhere, even with perfect balance in each arm. Changing seeds, requesting additional folds or adding rows within the design cannot change this. The [fit path](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/drtmle.py#L1085-L1094) shares the check. Only planning was observed.

**Reproduction.** The original command from the audit directory was `bash briefs/short.sh a-availability-resume 9c50a48bd218f18bf150519512e48953f9def45e`. With map seed 72115197, use the [960-row frame](external-follow-up-audit/probes/A/availability.py#L76-L98) and [Hadamard weight helper](external-follow-up-audit/probes/A/availability.py#L373-L380). The following condenses the [recorded declaration](external-follow-up-audit/probes/A/availability.py#L535-L539) with those helpers in scope.

```python
import cleverly as c

SEED = 72115197
f = brr(fresh())
rep = c.ReplicateDesign(columns=BRR, type="BRR", strata="stratum", degf=16)
design = c.PointTreatment(outcome="Y", treatment="A", adjustment=("u", "v"),
                          cluster="psu", weights="w", replicates=rep)
effect = c.CausalStudy(f, design=design).identify(c.ATE())
effect.planned_fits(method="drtmle", random_state=SEED)
```

Both [checkout](external-follow-up-audit/runs/A-availability-resume/map-source.jsonl#L49) and [wheel](external-follow-up-audit/runs/A-availability-resume/map-wheel.jsonl#L49) return `DataError`, code `invalid_declaration`, ending “Either fit with reduced_crossfit='pooled', or collect more observations at the rare level.” Expect the two realized folds, the three-fold minimum and the applicable pooled alternative. The same record's ordinary TMLE plan shows two outer folds. The four unrelated outer map errors are excluded.

The [supplement](external-follow-up-audit/briefs/A-availability-supplement.md) used `bash briefs/short.sh a-availability-supplement 43cafadcab43c9ce8f36f5cb39e2291454003b7e`, seed 72116243 and [1,280 different rows](external-follow-up-audit/probes/A/availability_supplement.py#L30-L51). With the same PSU pairing and [DRTMLEMethod(reduced_crossfit="pooled")](external-follow-up-audit/probes/A/availability_supplement.py#L157-L161), [checkout](external-follow-up-audit/runs/A-availability-supplement/source.jsonl#L12) and [wheel](external-follow-up-audit/runs/A-availability-supplement/wheel.jsonl#L12) both returned two outer folds, one repeat, two arms and a nonexact plan of 616 fits including up to 612 reduction fits. Neither reported warnings or input changes. This separate fixture did not test default DR again.

See the [independent review](external-follow-up-audit/reviews/A-BRR-adjudication.md) and the [alternate planning checks](external-follow-up-audit/A-availability-supplement-results.md).

**Impact.** A survey analyst can pursue costly data collection within the sampled primary units without changing the refusal. The request stops safely and one usable alternative is already named. No incorrect estimate or unsupported coverage conclusion was observed.

**Suggested fix.** Check the realized fold count before testing individual arms, explain the design cap and the three-fold requirement, and describe pooled reduction as a different construction that allows a fold's data into its own reduced regressions. Reserve rare-level advice for genuine support failures.

**Related.** [EFA-095](#efa-095-the-methods-table-omits-settings-needed-to-start-a-valid-plan) concerns the missing catalog hint and flags this design in a qualification. EFA-094 concerns method availability including adaptive IPTW. EFA-096 concerns clustered collaborative TMLE. None repairs the leave-two-out error text. The earlier X151-F2 replicate-type swaps and X154-F4 adaptive IPTW fit-count issue are different failures.

---

## Scale-envelope table

**Post-fit costs.** The [final post-fit table](external-follow-up-audit/H-post-final-results.md) and [independent review](external-follow-up-audit/reviews/H-post-final-challenge.md) cover 124 measured cases out of 544. Thirteen numeric L0 tools had comparable three-point series on both axes. None of their 26 fitted overhead slopes exceeded one. No L1, grouped, assessment, refutation or balance slope was estimable. Of 84 repeat-level wall-time crossings, 67 came from [17 cases with warm median ratios above one](external-follow-up-audit/H-post-final-results.md#all-17-warm-median-crossings-under-7). Another 15 were cold-only plot observations and two were isolated per-refit crossings. The 91 memory alerts measure RSS rises, which do not establish simultaneous array counts.

**Balance and its plot from a fit** took about 19 seconds at 10,000 × 100, roughly 320 times the lightweight fit and twice the CatBoost fit. Both operations exceeded their paired fit on every repeat. I apply the §7 exception here because the [published redraw cost](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L242) depends on the band calculation, with a deterministic 30-second price budget, batched draws and a normal fallback. This budget is a work estimate, without a wall-time guarantee. Using the fit as denominator shows what users wait for. The comparison alone does not establish excess overhead for those bands. Larger sizes and drawing from a prepared balance table remain unverified.

Assessment, its diagnostic battery and the associated nuisance calibration calls reinforce EFA-006. The [remaining exceptions](external-follow-up-audit/reviews/H-post-final-challenge.md) concern truncation replay, missingness searches and rendering. For these I use the work of the requested grid, search or drawing as the relevant cost, since a lightweight fit omits that work. The measured crossings remain in the table. No new growth defect follows from a single size.

For eight numeric routes, the primary L0 measurements below use the [dedicated Linux ladder](external-follow-up-audit/H-L0-results.md#direct-measurements). L0 fits on five selected columns after receiving the full input. Each row gives the warm overhead slopes across n at 100 columns and across p at 100k rows. All eight reached both axis endpoints. For three with an additional joint endpoint the table gives its peak. Elsewhere the two peaks follow the two sizes in order. Read each GB figure as sampled absolute fit RSS in decimal units and the accompanying multiple as the rise above that repeat’s baseline divided by design bytes. This ratio cannot establish how many arrays coexisted. Plan agreement refers to learner counts, with separate cold and warm times in the linked records. Scope is limited to the specified target, learner and visit counts.

The [algorithm derivations](external-follow-up-audit/H-theory.md) give the dimensions, paper sections and equations behind the estimator rows. The [post-fit derivations](external-follow-up-audit/H-post-theory.md) distinguish reading cached summaries, making fresh calculations, refitting and drawing figures. These are grouped estimates of algorithmic work. For unmeasured methods the entries are planning dimensions only. A dash means unavailable. Journey sizes describe functional checks. Only the timed cells below have process-level measurements. Negative slopes for cached or short operations reflect noise and order effects. No hardware limit is inferred from them.

| method or tool | natural complexity (n, p, own dims) | measured overhead exponent n / p | largest completed cell (n x p, learner) | peak RSS and design copies there | documented envelope agrees? | finding |
| --- | --- | --- | --- | --- | --- | --- |
| Point TMLE, binary treatment and continuous ATE | read np, score n per arm and iteration plus learner fits | 0.988 / 0.808 | 1M × 300 L0 | 6.45 GB, 1.557× | 4 planned and observed | EFA-006 for assess |
| CV, other means and ratios | training and scoring by fold and arm | — | — | — | unjudged | — |
| Missing outcomes / weighted / clustered | add response fits, weighted row sums and group reduction | — | 200k × 150 core fits | — | unjudged | EFA-003 |
| Two-phase, case-control, replicate weights | design passes, multiply by number of full refits when requested | — | — | — | unjudged | — |
| DR-TMLE, collaborative TMLE, adaptive trial augmentation | reduced regressions, candidate searches and validation folds multiply fitting | — | adaptive trial n=2,200 journey, C-TMLE preflight at 100k × 100 and [1k cold solver pair](external-follow-up-audit/R-solver-cold-results.md) | — | C-TMLE guide overstates width, trial 75/75 learner fits | EFA-008, EFA-047, EFA-109 |
| Exposure ranking | repeated point fits, retained outputs and joint adjustment | — | [3,000 × 100 cold](external-follow-up-audit/R-res-early-pilots.md) | process 358 / 409 MB discard / keep | 2,000 / 2,000 in each | EFA-110 |
| Interaction conditional contrast | basis storage nK, dense covariance and solve nK² + K³ | — | [10k × 100 L0](external-follow-up-audit/reviews/R-projection-result.md), 466 terms warm, 2,486 cold only | 642 MB sampled fit RSS at 466, 74.56 MB in two retained outputs | forecast 37.74 MB, 30/30 learner fits, test 2.69× fit | EFA-115, EFA-116 |
| Linear conditional contrast | nuisance fits plus projection in basis width J | 1.050 / 0.191 | 1M × 100 and 100k × 1,000 L0 | 2.43 GB, 1.642× and 2.32 GB, 1.500× | 6 planned and observed | — |
| EP | nuisance fits plus targeting, dense basis nJ | — | 1M × 300 | 7.55 GiB tree peak | 8/8 EP fits | — |
| Direct Riesz dictionaries | tensor basis J^d entries per row if fully expanded, sorted fold histories for declared bases | — | [10k × 100 cold](external-follow-up-audit/R-res-early-light.md) | 8.91 designs in retained knots at 1k × 100 | 144 planned vs 140 optimizer calls on a separate 300-row case | EFA-007, EFA-113, EFA-114 |
| Incremental intervention | n rows per factor plus fits | 1.028 / 0.175 | 1M × 100 and 100k × 1,000 L0 | 2.71 GB, 2.018× and 2.33 GB, 1.500× | 4 planned and observed | — |
| Capped continuous shift | n rows per shift plus fits | 1.068 / 0.327 | 1M × 100 and 100k × 1,000 L0 | 3.18 GB, 2.512× and 2.78 GB, 2.109× | 8 planned and observed | — |
| Other stochastic interventions and policies | n per policy, multiply by quadrature nodes or draws if integrated | — | — | — | unjudged | — |
| Learned rules, ranking and gain curves | train per split and candidate, evaluate n scores, sort n log n | — | 1M × 300 | 10.42 / 7.53 / 7.60 GiB tree peaks | 4/4, 12/12, 4/4 fits | — |
| Dose-response and point MSM | n per dose and bandwidth or integration point, projection in basis dimension | — | [3k × 100 cold](external-follow-up-audit/R-res-early-dose.md), [100k preflight](external-follow-up-audit/reviews/R-res-early-dosecheck.md) | 449–563 MB RSS at 3k, 6.63–6.86 GB through learner entry at 100k with 17 core bins | 20/20 on four 3k study routes | EFA-111 |
| Interventional mediation | nuisance fits and sums over binary intermediate confounder levels | 1.059 / 0.773 | 1M × 100 and 100k × 1,000 L0 | 4.19 GB, 3.726× and 3.18 GB, 2.572× | 20 planned and observed | EFA-010 |
| Incremental mediation | nuisance fits and integration by factor | 0.947 / 0.456 | 1M × 100 and 100k × 1,000 L0 | 3.70 GB, 2.704× and 3.14 GB, 2.499× | 20 planned and observed | — |
| Auxiliary point IPW and outcome regression | nuisance fits plus n per arm | — | — | — | unjudged | — |
| Two-decision LTMLE | risk sets by visit and regime, history width and learner cost | 1.076 / 0.242 | 1M × 300 L0 | 7.99 GB, 2.053× | 8–12 planned, 12 observed | — |
| SDR | sequential risk sets by visit and regime | — | [10k × 100, five visits](external-follow-up-audit/R-mid-panel-results.md) | cold pilot | larger envelope open | — |
| Longitudinal MSM, blip, SNMM | risk-set rows by visit and regime, regression in effect-model width, triangular visit pairs for nested blips | — | regimen MSM n=50,000 journey, [blip and structural pilots 10k](external-follow-up-audit/R-mid-panel-results.md) | — | unjudged | — |
| Longitudinal policies, IPSI, deep or pooled models | histories across visits × policies, training cost varies with architecture | — | [10k × 100 IPSI cold](external-follow-up-audit/R-res-early-parallel.md) | 1.62–1.75 GB four-job tree PSS | 300 and 350 calls as previewed | EFA-112 |
| G-formula and sequential baselines | visit recursion, multiply by simulated paths for Monte Carlo integration | — | [1,500 g-formula](external-follow-up-audit/R-mid-fixed-results.md), [100k sequential IPW](external-follow-up-audit/R-mid-panel-results.md) | IPW 2.472 GB cold | direct fields only | — |
| Discrete survival, two times and one horizon | risk sets by time and intervention plus fits | 1.069 / 0.230 | 1M × 300 L0 | 7.96 GB, 2.106× | 6–10 planned, 10 observed | EFA-009 |
| Competing risks and multiple horizons | risk sets by time, cause and intervention, potentially quadratic in visits for separate backward recursions | — | [10k at 20 and 25 intervals](external-follow-up-audit/R-mid-hazard-results.md) | pilots | original 20-interval scale open | — |
| Exact time survival, RMST | n × distinct times for full prediction grid, integrate in time | — | n=100,000 journey, 4 times and [10k exact-time budget pair](external-follow-up-audit/R-mid-walk-results.md) | 24 estimate and variance pairs matched | full distinct-time 100k fit unrun | EFA-124 |
| Combined assessment / nuisance calibration | n × redraws per calibrated member plus other checks | 0.620 / -0.302 early sequential battery | 300k × 100 and 100k × 300 L0 | — | first call understated in guide | EFA-006 |
| Support / positivity | scan relevant arm weights, cached reads possible | 0.071 / -0.530 after assess | 300k × 100 and 100k × 300 L0 | — | cache order limits interpretation | — |
| Balance, influence, score and learner diagnostics | np for dense moments, n per score, multiply for redraws or refits | — | parts of assessment and B1 | — | unjudged | — |
| E-value | scalar on available ratio, otherwise add retarget or fits | −.478 / .099 cached, .2607 / .0141 fresh L0 | 300k × 100 and 100k × 300 L0 | — | cache order limits interpretation | EFA-004, EFA-009 |
| Omitted-variable sensitivity | n per moment plus optional short model fits for benchmarks | — | B1 and G | — | unjudged | EFA-005 |
| Marginal, missingness and simulated confounding | multiple strengths, quantile fits or tilted expectations, extra fits per simulation | — | exact examples in G | — | unjudged | — |
| Refutations, negative controls, placebos | model refits × draws and scenarios, plus scoring | — | 200k hospital, 60 default refits per target | — | observed counts | EFA-012, EFA-081 |
| Forest plot | displayed estimates and labels | -0.147 / -0.322 | 300k × 100 and 100k × 300 L0 | — | drawing times vary | — |
| Curve, calibration, ranking and sensitivity plots | plotted points and layers, optional sorting and computation of displayed quantities | — | journeys | — | unjudged | — |
| Summaries, tables, contrasts, covariance and persistence | result size, n per influence product, bytes saved or restored | — | journeys | — | unjudged | — |

### Point timing and memory

The point fit used a random binary assignment with known effect 0.5. Every L0 call returned four fits, matching the plan. Repeated estimates were identical within each cell. 6 of 6 L0 cells had a higher median time for combined assessment than for the fit. See H2 for the qualification on that comparison.

Run `python -B external-review/external-follow-up-audit/probes/H1/point.py 100000 100` once per pair below, replacing the final two arguments. The [records](external-follow-up-audit/runs/H1/) contain all repeats. Each pair runs in a fresh process. Import and synthetic frame construction precede the clock. Cold means first study construction through estimate. Warm figures are separate medians of the next three executions on fresh studies, so components need not sum. Time inside instrumented fit and prediction methods on five columns counts as learner time. All other elapsed time counts as overhead. One job, native pools fixed at one. Windows shared this machine with other work. A single warm fit at 100k × 100 took between 7.25 and 23.52 seconds.

| fit | n × p | first fit (s) | warm fit (s) | learner (s) | overhead (s) | assess (s) | support (ms) | E-value (ms) | forest (s) | peak MiB | incremental / input | fits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| point | 10000 × 100 | 7.39 | 3.25 | 0.33 | 2.91 | 5.88 | 0.83 | 5.35 | 0.37 | 286.79 | 2.14 | 4 |
| point | 30000 × 100 | 6.39 | 6.12 | 0.55 | 5.48 | 10.26 | 0.87 | 0.93 | 0.23 | 368.55 | 1.90 | 4 |
| point | 100000 × 20 | 15.27 | 10.95 | 1.97 | 8.69 | 47.65 | 4.10 | 0.81 | 0.34 | 361.19 | 2.56 | 4 |
| point | 100000 × 100 | 22.69 | 13.70 | 0.86 | 12.83 | 30.84 | 1.09 | 0.84 | 0.23 | 633.84 | 1.69 | 4 |
| point | 100000 × 300 | 12.14 | 15.28 | 0.47 | 14.82 | 20.90 | 1.04 | 1.07 | 0.14 | 1322.40 | 1.57 | 4 |
| point | 300000 × 100 | 29.73 | 15.30 | 1.08 | 14.23 | 42.69 | 1.01 | 0.89 | 0.21 | 1401.51 | 1.66 | 4 |

The sampler adds working sets for the process and active descendants about every 20 ms from construction to estimate. Peak includes the interpreter, libraries, input, allocator retention and potentially shared pages. Incremental / input is (peak − initial RSS for the same repeat) / (8np) for the repeat with maximum total peak. It is a memory proxy. It does not count live arrays. Post-fit tools run sequentially after sampling stops and can reuse cached results from assess. Reported support and E-value times are consequently for that order only. Tool-only RSS was not measured.

Least squares slopes of log warm median overhead against log n at p=100 (10k, 30k, 100k, 300k) and log p at n=100k (20, 100, 300) are reported in n / p order. These noisy local slopes give no evidence for a sublinear asymptote. For an extrapolation check, take the largest incremental RSS among all four repeats in each cell. It was 23.61, 53.70, 139.94 and 386.78 MiB on the n ladder (10k, 30k, 100k, 300k at p=100) and 45.57, 139.94 and 368.11 MiB on the p ladder (20, 100, 300 at n=100k). Fit log-log slopes separately and anchor at the observed intersection. This gives incremental MiB of 139.94 × (n/100k)^0.819 × (p/100)^0.766 and L0 overhead seconds of 12.83 × (n/100k)^0.493 × (p/100)^0.200. At 1M × 100 this gives 923 MiB and 39.9 s (extrap.). At 100k × 1,000 it gives 816 MiB and 20.4 s (extrap.). At 1M × 300 it gives 2,140 MiB and 49.8 s (extrap.). These extrapolations exclude input allocation and learner work. They assume separable growth, which the two axes cannot test. At the joint size even one full dense float64 copy is 2,289 MiB. The incremental fit undershoots that amount, making it unsafe for capacity planning. For fixed folds, treatment levels and correction iterations the ordinary point update takes a constant number of scalar passes after reading the dense design and fitting learners. See [Kennedy, Example 2](https://arxiv.org/pdf/2203.06469#page=15) for the arm-specific quantities in this accounting.

The [CatBoost pilot](external-follow-up-audit/runs/H1/L1-pilot.jsonl) used 500 iterations, depth 6, 10 learner threads and one job at 10k × 100. Run `python -B external-review/external-follow-up-audit/probes/H1/cat.py 10000 100`. The single cold fit took 354.93 seconds, with 351.59 in learner methods, 3.34 in other work, 329.51 MiB peak and four fits as planned. Assessment took 1.70 seconds. This reverses the L0 comparison. One cold observation gives neither a warm median nor a reliable exponent.

### Longitudinal and survival pilots

Run `python -B external-review/external-follow-up-audit/probes/H2/panel.py 10000 100 long` and replace long with surv in a separate process for discrete survival. The matched two-node pilots used the H1 procedure, independently randomized treatments and outcome or event time. Risk differences are zero by construction. Each reported contrast repeated exactly within its cell. Each upper bound on learner fits was attained. The median default assessment took longer than the median fit in both cells. Attribution below applies only to point estimation.

| fit | n × p | first fit (s) | warm fit (s) | learner (s) | overhead (s) | assess (s) | support (ms) | E-value (ms) | forest (s) | peak MiB | incremental / input | fits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| long | 10000 × 100 | 33.56 | 15.58 | 0.95 | 14.87 | 26.36 | 3.57 | — | 0.29 | 310.89 | 5.57 | 12 |
| surv | 10000 × 100 | 20.17 | 14.35 | 0.81 | 13.49 | 19.00 | 5.44 | — | 0.36 | 309.57 | 5.81 | 10 |

For a fixed number of regimes, a backwards recursion evaluates conditional means at each at-risk row and visit, with design width growing with history. With tied discrete times the risk set has at most n rows at each time. For exact event times, the maximum size of a fully evaluated subject-by-event-time grid is n times the distinct time count. These are dimension counts for planning. They do not show the actual peak memory of a blocked implementation.

### Dedicated Linux timing cells at 10,000 × 100

Each [pilot cell](external-follow-up-audit/briefs/H-ladder-pilot.md) ran in isolation with two folds. L0 uses five predictors. L1 fits 500 depth-six CatBoost iterations on eight threads. Each warm column is the median of three repetitions, so learner and overhead medians need not sum to the wall median. The learner fit counts matched the preview on all 64 estimates. Each link includes the raw plan, estimates, versions and warnings.

| Route | Learner | Cold s | Warm s | Learner s | Overhead s | Tree peak MiB | Increment at peak in design sizes | Fits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Point ATE](external-follow-up-audit/runs/H-ladder-pilot/point-L0-10000-100.jsonl) | L0 | 0.195 | 0.060 | 0.007 | 0.053 | 286.9 | 3.23 | 4 |
| [Point ATE](external-follow-up-audit/runs/H-ladder-pilot/point-L1-10000-100.jsonl) | L1 | 9.955 | 9.686 | 9.625 | 0.061 | 485.8 | 3.61 | 4 |
| [Conditional contrast](external-follow-up-audit/runs/H-ladder-pilot/cond-L0-10000-100.jsonl) | L0 | 0.474 | 0.344 | 0.013 | 0.331 | 311.0 | 2.56 | 6 |
| [Conditional contrast](external-follow-up-audit/runs/H-ladder-pilot/cond-L1-10000-100.jsonl) | L1 | 14.725 | 14.471 | 14.135 | 0.336 | 511.7 | 2.97 | 6 |
| [Incremental effect](external-follow-up-audit/runs/H-ladder-pilot/tilt-L0-10000-100.jsonl) | L0 | 0.511 | 0.375 | 0.012 | 0.363 | 312.8 | 2.56 | 4 |
| [Incremental effect](external-follow-up-audit/runs/H-ladder-pilot/tilt-L1-10000-100.jsonl) | L1 | 10.806 | 10.609 | 10.078 | 0.531 | 504.6 | 1.11 | 4 |
| [Continuous shift](external-follow-up-audit/runs/H-ladder-pilot/shift-L0-10000-100.jsonl) | L0 | 0.537 | 0.410 | 0.040 | 0.370 | 311.3 | 2.47 | 8 |
| [Continuous shift](external-follow-up-audit/runs/H-ladder-pilot/shift-L1-10000-100.jsonl) | L1 | 23.791 | 23.635 | 23.253 | 0.395 | 555.6 | 0.80 | 8 |
| [Two decisions](external-follow-up-audit/runs/H-ladder-pilot/long-L0-10000-100.jsonl) | L0 | 0.558 | 0.421 | 0.021 | 0.401 | 317.3 | 2.76 | 12 |
| [Two decisions](external-follow-up-audit/runs/H-ladder-pilot/long-L1-10000-100.jsonl) | L1 | 27.861 | 27.861 | 27.433 | 0.426 | 500.9 | 6.04 | 12 |
| [Discrete survival](external-follow-up-audit/runs/H-ladder-pilot/surv-L0-10000-100.jsonl) | L0 | 0.538 | 0.394 | 0.015 | 0.378 | 317.0 | 5.82 | 10 |
| [Discrete survival](external-follow-up-audit/runs/H-ladder-pilot/surv-L1-10000-100.jsonl) | L1 | 22.631 | 22.622 | 22.215 | 0.409 | 505.3 | 7.45 | 10 |
| [Interventional mediation](external-follow-up-audit/runs/H-ladder-pilot/med-L0-10000-100.jsonl) | L0 | 0.281 | 0.146 | 0.045 | 0.101 | 295.4 | 0.34 | 20 |
| [Interventional mediation](external-follow-up-audit/runs/H-ladder-pilot/med-L1-10000-100.jsonl) | L1 | 48.921 | 48.554 | 48.432 | 0.122 | 560.5 | 31.12 | 20 |
| [Incremental mediation](external-follow-up-audit/runs/H-ladder-pilot/imed-L0-10000-100.jsonl) | L0 | 0.459 | 0.324 | 0.044 | 0.280 | 301.0 | 0.53 | 20 |
| [Incremental mediation](external-follow-up-audit/runs/H-ladder-pilot/imed-L1-10000-100.jsonl) | L1 | 48.716 | 48.928 | 48.523 | 0.405 | 557.3 | 14.30 | 20 |

The last memory column divides incremental RSS by the size of a design matrix. It includes native learner memory and scratch space. The two mediation routes exceed eight on that measure. Establishing excessive copying requires evidence of distinct live buffers. A single size cannot establish an exponent or a largest feasible input.

### Numeric scale tests with the lightweight learner

The [70 CatBoost L1 cells](external-follow-up-audit/H-L1-results.md#direct-measurements) reached the same endpoints as L0 with all planned counts matched. At 1M × 300, warm medians were 194.28 seconds for point, 440.37 for longitudinal and 326.52 for survival. Four smaller cells exceeded eight design units at peak, including a persistent increase for interventional mediation at 10k rows. An RSS ratio does not count live library copies. The table immediately below gives the separate L0 comparison.

All [70 L0 cells](external-follow-up-audit/H-L0-results.md) completed within their planned learner counts. Eight routes reached both 1M rows at 100 columns and 1,000 columns at 100k rows. Three also ran at 300k and 1M rows with 300 columns. The [route-by-route tables](external-follow-up-audit/H-L0-results.md#joint-numeric-cells) separate cold and warm timings, learner time and overhead.

| At 1M rows and 300 columns | Cold fit s | Warm median s | Warm overhead s | Fit peak GB | Plan peak GB |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Point](external-follow-up-audit/runs/H-ladder-2/point-L0-1000000-300.jsonl) | 12.973 | 12.884 | 12.367 | 6.45 | 5.13 |
| [Longitudinal](external-follow-up-audit/runs/H-ladder-2/long-L0-1000000-300.jsonl) | 71.340 | 70.475 | 69.574 | 7.99 | 7.60 |
| [Survival](external-follow-up-audit/runs/H-ladder-2/surv-L0-1000000-300.jsonl) | 66.501 | 66.038 | 65.421 | 7.96 | 7.67 |

Peaks are sampled process RSS in decimal GB including inputs. The separate plan measurement includes study construction. Warm medians are componentwise. Longitudinal overhead had the steepest row slope at 1.076 across five sizes. These measurements leave the asymptotic rate open. At 100k rows and 20 columns, the two cold mediation RSS increases were 8.13 and 9.13 times the design size. The [L0 buffer witnesses](external-follow-up-audit/H-buffer-results.md) exclude nine newly allocated fully traced designs in those observations. Ownership at earlier RSS peaks, especially for L1, remains unresolved. The [grouped pilots](external-follow-up-audit/H-grouped-results.md) cover two raw refusals and four timings, without a growth rate.

## Support-label scope table

The [row and target index](external-follow-up-audit/D-coverage-final.md#row-and-target-index) links all 459 individual keys to the measured settings, exclusions, controls and unresolved choices for their inference kind. The [complete option ledger](external-follow-up-audit/D-ledger-results.md) relates 459 IDs and 157 cited studies to 202 constructor profiles (V). All 17 controls passed. The 454 rows with candidate checks still require target, design and inference comparisons. The ledger explains the two transfers and three rows without retained candidates separately.

The six-column table below enumerates every expanded row at `src/cleverly/_support_rows.py:5007-5033,8711-8739`, as returned by `src/cleverly/_support.py:3215-3226`. It covers 459 unique IDs and 123 printed option profiles (O). The independent unit count, the actual number of folds and the repeat count appear together only on G42.repeated and G42.repeated_covariate_feature (minimum 500 units). Among 224 out-of-sample rows that leaves 222 without an explicit outer-fold count option. All 31 clustered or t-tier rows carry cluster count and size options. Another 16 rows use replicate designs. Of the 459 rows, 57 list point only. Five have at least one shortfall. None of these counts measures statistical performance.

**Reading a row.** Column two lists engine, target families, outcome, missingness, treatment arity or sequence, weighting, splits, dependence, qualifiers, option profile and kinds of inference. Slash-separated values preserve the members on each axis. A dash means an empty set. The O numbers expand below the table. Point families P1–P4 respectively group means and differences, ratios, effects among treated or untreated people, and population summaries. P5–P14 group regimes, policies, incremental interventions and projections (mapping in `_support.py:1903-1987`). A key match alone cannot warrant inference. Check kind restrictions, shortfalls, status, adaptive-learner conditions, the score and truncation conditions, and effective arm support before interpreting the label (`_support.py:3387-3511,5002-5159`). A family or option absent from the row may also be refused upstream. Numeric cluster counts and units are minima, cluster imbalances and tilt ratios are maxima, rr_delta is an enclosing range and repeated structural splits have an odd minimum (`_support.py:1004-1093`).

**What was measured.** Every cited study appears by slug. Parentheses give observed n across its complete primary and property summaries, including controls and other targets. “Exact” narrows that list by literal match of a cited token to a scenario, property, cell or property/cell pair. It describes the string match only. A shared token may cover several targets. Never take the lowest study-wide n as proof for all kinds. The names after the final dot are the row's own citations, abbreviated for long lists. Some citations use aliases, refer to truth rows, combine several studies or come from expanded rows that share a citation list. Where there is no literal match the study-wide sizes remain visible. No inference of failure follows from a missing token. For example, T01.binary has primary ATE n=1,000 and a separate set of properties down to n=500. The n=500 rate cell uses a linear law (`tests/studies/canonical_properties.py:397-417`).

**Companion records.** Under `external-review/external-follow-up-audit/runs/D/`, `grid_rows.jsonl` retains every cell citation, option, band triple, draw threshold, learner-class requirement, limit and shortfall. Look up each cited slug in `grid_declarations.csv` for the source declaration line and its expressions, then `grid_studies.jsonl` for the committed configuration, folder, module paths, primary scenarios, estimands, sample sizes, counts and property cells with roles. The latter includes 2,027 primary records and 7,227 property records, without pooling control rows into positive evidence. Survival C-TMLE has a header-only properties file and a primary summary. `grid_defaults.csv` inventories the source defaults of the named estimator constructors and settings classes. These records retain the distinctions a single row cannot show. Run `grid_inventory.py`, `grid_declarations.py CHECKOUT`, `grid_defaults.py CHECKOUT` and `grid_table.py` in `probes/D/` using the editable pinned installation and Python -B. CHECKOUT is the library root. These read existing data. The standalone table is `runs/D/grid_table.md`.

**Additional verification.** The [reconciliation](external-follow-up-audit/D-verified.md#sweep-reconciliation) accounts for 164 rows without literal positive matches and 285 extra declaration records. Two rows cite only negative controls. One more cites an unmatched secondary study alongside a valid primary study. The [cell reconciliation](external-follow-up-audit/runs/D-3/cases.md) resolves citations for all 459 IDs. The [independent label checks](external-follow-up-audit/reviews/D2.md) test selected changes after a match. EFA-033 through EFA-038 distinguish a fitting configuration from the effect, horizon or numerical setting whose interval was measured.

**Scope flags.** Column four lists dimensions to check outside the measured range, subject to the route accepting the change. A flag identifies a possible extrapolation beyond the matching key. It does not claim every value is accepted, undocumented or harmful. “Key” means a static row-to-study check. “Fit” adds a public estimate. EFA-002 is the scope mismatch from the grid probe. EFA-001 adds independent tail evidence for T01.continuous.

- **W** covers adjustment width relative to n, categorical cardinality, class or outcome rarity and overlap beyond the studied laws. Truncation and effective-size checks can intervene. The generic learner-rate condition applies. The exact learner is user-selected, with exceptions for theorem and score requirements documented at `docs/architecture-invariants.md:55-74`. W is not an objection to that choice.
- **N** identifies no explicit units option, including possible n below the measured sizes. A status or other floor may still intervene. **C** concerns cluster composition, within-cluster dependence or survey structure within the declared tier and imbalance bounds. **D** concerns the weight distribution and concentration. **M** covers the fraction and pattern missing or censored. **Z** covers stratum sizes.
- **L** indicates a logistic fluctuation. Check the numerical correction bound when exposed. **P** indicates a point method where treatment screening and the number retained merit checking where permitted. **Y** covers continuous tails and the numerical outcome range within the bounded or unbounded category. **S** covers search candidates, selection folds, ordering and numerical patience where available.
- **F** indicates variation in outer folds or training fractions within a splitting scheme. **R** concerns the number of repeats within the repeated category. **A** means interval level beyond 95%. **B** denotes resampling counts and choices beyond the listed bootstrap kind. Band options and draw thresholds are separate conditions.
- **H** covers time-specific histories, event or censoring rates and treatment probabilities within the listed node pattern. **I** covers policy shape or magnitude, rule complexity, projection basis or grid where applicable, within any explicit tilt, delta, learner, density, map or option limits.
- The numerical solver settings (`tol`, `max_iter`, step size, step cap and search) can change the finite path even when the stopping rule is keyed. The score check is a separate protection. Seeds and learner selection folds can change fitted values. The inventory retains execution options such as thread counts and memory budgets, which should preserve the numbers and are outside the statistical flags.

**Probe results.** On the same seeded example n=1,000, a 100-column adjustment set read supported, CI [0.05219, 0.17832]. The two-column 99.9% interval also read supported, CI [0.00167, 0.20502]. With cross-fitting, 3 and 10 folds both read T02.binary supported, CI [0.04738, 0.16986] and [0.04160, 0.16409]. The CV primary uses ten folds (`tests/canonical/tmle3_cvtmle/manifest.json:58-69`). Fold-count exclusion is explicit at `docs/technical-reference/cv-tmle.md:180`. The arm floor and narrow-bound controls did change the output. No one-fit comparison estimates coverage.

| support row | dimensions the label conditions on | grid its study measured | unmeasured dimensions a user can vary | probed? | finding |
| --- | --- | --- | --- | --- | --- |
| T01.binary | tmle · P1/P2/P3/P4 · binomial · complete · binary · none · in_sample · iid · - · O1 · band/bootstrap/derived/point/wald restricted bootstrap=P1 band=mammen/logit/t draws=10000 | canonical-tmle (500/700/1000/2000/8000 · exact 1000), full-refit-bootstrap-and-derived-contrasts (1000/1500/2000), band-t-reference (1000/2000/8000) · binary, boot_ate_point_tmle | W L P N A B | fit and three usable refits, arm bootstrap | EFA-002, EFA-024, EFA-104 |
| T01.continuous | tmle · P1/P2/P3/P4 · gaussian/unbounded · complete · binary · none · in_sample · iid · - · O1 · derived/point/wald | canonical-tmle (500/700/1000/2000/8000 · exact 1000) · binary, continuous | W L P N A Y | fit, high dimension and fixed guidance controls | EFA-001, EFA-054, EFA-064 |
| T02.binary | tmle · P1/P2/P3/P4 · binomial · complete · binary · none · stacked · iid · - · O1 · band/derived/point/wald band=mammen/logit/normal draws=10000 | canonical-cvtmle (500/700/1000/2000/8000 · exact 1000), default-simultaneous-bands (1000/2000/2500/3000/4000 · exact 1000) · binary, continuous, default_fit | W L P N A F | fit, joint family expansion | EFA-105 |
| T02.continuous | tmle · P1/P2/P3/P4 · gaussian/bounded · complete · binary · none · stacked · iid · - · O1 · derived/point/wald | canonical-cvtmle (500/700/1000/2000/8000 · exact 1000) · binary, continuous | W L P N A F Y | key | — |
| T03.binary | tmle · P1/P3 · binomial · complete · binary · none · fold_evaluated · iid · - · O1 · point/wald | fold-evaluated-cvtmle (500/700/1000/2000/8000 · exact 1000), fold-targeted-cvtmle (500/700/1000/2000/8000 · exact 1000) · binary | W L P N A F | pooled vs fold targeting | EFA-049 |
| T03.continuous | tmle · P1/P3 · gaussian/bounded · complete · binary · none · fold_evaluated · iid · - · O1 · point/wald | fold-evaluated-cvtmle (500/700/1000/2000/8000 · exact 1000) · binary, continuous | W L P N A F Y | key | — |
| T04 | tmle · P1 · binomial · complete · binary · none · fold_targeted_evaluated · iid · - · O1 · point/wald | fold-targeted-cvtmle (500/700/1000/2000/8000 · exact 1000) · binary | W L P N A F | fold-targeted positive control, levels and RR refusal | EFA-049, EFA-091 |
| T05.binary | tmle · P1/P2/P3/P4 · binomial · complete · binary · none · stacked/repeated · iid · - · O1 · derived/point/wald | repeated-crossfit-tmle (500/700/1000/2000/8000 · exact 1000) · binary, continuous | W L P N A F R | key | — |
| T05.continuous | tmle · P1/P2/P3/P4 · gaussian/bounded · complete · binary · none · stacked/repeated · iid · - · O1 · derived/point/wald | repeated-crossfit-tmle (500/700/1000/2000/8000 · exact 1000) · binary, continuous | W L P N A F R Y | key | — |
| T06 | tmle · P1/P2 · binomial · complete · binary · fixed · in_sample · iid · - · O1 · derived/point/wald | weighted-tmle (500/1000/2000/8000 · exact 2000) · binary_biased_sample | W L P N A D | key | — |
| T07 | tmle · P1 · gaussian/unbounded · complete · binary · fixed · in_sample · iid · - · O2 · point/wald | learned-weighted-tmle (500/2000/8000 · exact 2000) · continuous_selected_weighted_nuisances | W P N A D Y | key | — |
| T08 | tmle · P1/P2 · binomial · complete · arms3 · none · in_sample · iid · - · O1 · derived/point/wald | canonical-multi-arm-tmle (500/1000/1200/1500/2000/8000 · exact 1500) · multi_arm_binary | W L P N A | key | — |
| T10.unweighted | tmle · P1 · binomial · complete · binary · none · stacked · clustered · - · O3 · point/wald | clustered-tmle (2000 · exact 2000), clustered-unequal-cvtmle (2000 · exact 2000) · clustered_binary, unequal_noninformative, unequal_informative | W L P N A F C | key | — |
| T10.cluster_average | tmle · P1 · binomial · complete · binary · fixed · stacked · clustered · - · O4 · point/wald | clustered-unequal-cvtmle (2000 · exact 2000) · unequal_noninformative, unequal_informative | W L P N A F C D | key | — |
| T10.fold_evaluated | tmle · P1 · binomial · complete · binary · none · fold_evaluated · clustered · - · O5 · point/wald_t | clustered-unequal-cvtmle (2000 · exact 2000) · cluster_robust_fold_evaluated_cluster_covariate | W L P N A F C | key | — |
| T11.in_sample | tmle · P1 · binomial · complete · binary · none · in_sample · t · - · O6 · point/wald_t | clustered-few-cluster-tmle (100/200/300 · exact 100/200/300) · few_cluster_reference | W L P N A C | unequal sites and rare response, secondary arm evidence | EFA-055, EFA-092 |
| T11.stacked | tmle · P1 · binomial · complete · binary · none · stacked · t · - · O6 · point/wald_t | clustered-few-cluster-tmle (100/200/300 · exact 100/200/300) · few_cluster_reference | W L P N A F C | secondary arm evidence | EFA-092 |
| T11.fold_evaluated | tmle · P1 · binomial · complete · binary · none · fold_evaluated · t · - · O7 · point/wald_t | clustered-few-cluster-tmle (100/200/300 · exact 100/200/300) · few_cluster_reference | W L P N A F C | secondary arm evidence | EFA-092 |
| T12 | tmle · P1/P2 · binomial · complete · binary · none · in_sample · clustered · - · O8 · derived/point/wald | clustered-in-sample-tmle (400/600/1000 · exact 400/600/1000) · few_cluster_reference | W L P N A C | key | — |
| T13 | tmle · P1/P3/P4 · binomial · complete · binary · none · in_sample · iid · strata · O1 · band/point/wald band=mammen/logit/normal,mammen/logit/t draws=10000/10000 | canonical-stratified-tmle (2000 · exact 2000), band-t-reference (1000/2000/8000) · stratified_binary | W L P Z N A | key | — |
| T14 | tmle · P1 · binomial · complete · binary · none · stacked · iid · strata · O1 · band/point/wald band=mammen/logit/normal,mammen/logit/t draws=10000/10000 | canonical-stratified-tmle (2000 · exact 2000), band-t-reference (1000/2000/8000) · stratified_binary | W L P Z N A F | key | — |
| T15 | tmle · P9 · binomial · complete · binary · none · in_sample · iid · strata · O9 · point/wald | canonical-stratified-incremental-msm (2000/8000 · exact 2000) · stratified_incremental | W L P Z N A I | key | — |
| T16.logit_binary | tmle · P10 · binomial · complete · binary · none · in_sample · iid · strata · O1 · point/wald (shortfall wald) | canonical-stratified-incremental-msm (2000/8000) · interval_calibration/logit | W L P Z N A I | key | — |
| T16.dose_logit | tmle · P10 · binomial · complete · continuous · none · in_sample · iid · strata · O1 · point/wald | canonical-stratified-incremental-msm (2000/8000) · 3 cells starting interval_calibration/dose_logit_n8000, double_robustness/continuo… | W L P Z N A I | key | — |
| T16.dose_identity | tmle · P10 · gaussian/unbounded · complete · continuous · none · in_sample · iid · strata · O1 · point/wald | canonical-stratified-incremental-msm (2000/8000) · 3 cells starting interval_calibration/dose_identity_n8000, double_robustness/conti… | W L P Z N A Y I | key | — |
| T16.natural_course | tmle · P4 · binomial · outcome · binary · none · stacked · iid · strata · O1 · point/wald | canonical-stratified-incremental-msm (2000/8000) · interval_calibration/natural | W L P Z N A F M | key | — |
| T17 | tmle · P10 · gaussian/unbounded · complete · binary · none · in_sample · iid · strata · O1 · point/wald | canonical-stratified-msm-identity (2000 · exact 2000) · stratified_msm_identity | W L P Z N A Y I | key | — |
| T18 | tmle · P10 · gaussian/unbounded · complete · binary · none · in_sample · iid · - · O1 · band/point/wald band=mammen/logit/t draws=10000 | point-msm (500/2000/4000/8000 · exact 2000), band-t-reference (1000/2000/8000) · bounded_continuous_projection | W L P N A Y I | key | — |
| T19 | tmle · P5 · binomial · complete · binary · none · in_sample · iid · - · O1 · point/wald | deterministic-regimes (500/2000/4000/8000 · exact 2000) · binary_dynamic_rule | W L P N A I | key | — |
| T20 | tmle · P6 · binomial · complete · binary · none · in_sample · iid · - · O1 · point/wald | stochastic-regimes (500/2000/4000/8000 · exact 2000) · binary_known_stochastic | W L P N A I | key | — |
| T21 | tmle · P7 · gaussian/unbounded · complete · continuous · none · in_sample · iid · - · O10 · point/wald | shift-policies (500/2000/4000/8000 · exact 2000) · continuous_modified_policy | W L P N A Y I | capped shift and density bins | EFA-033, EFA-035 |
| T22 | tmle · P7 · binomial · complete · continuous · none · in_sample · iid · - · O10 · point/wald | policy-point-mtp (500/2000/4000/8000 · exact 2000) · policy_point | W L P N A I | key | — |
| T-point-shift-learned-density | tmle · P7 · gaussian/bounded · complete · continuous · none · stacked · iid · - · O11 · point/wald | point-shift-learned-density (3000) · crossfit_learned_capped, crossfit_learned_uncapped, crossfit_learned_one | W L P N A F Y I | shift, cap, fold count and bin controls | EFA-033 |
| T-point-mtp-tuning | tmle · P7 · gaussian/bounded · complete · continuous · none · in_sample · iid · - · O12 · point/wald | point-mtp-tuning (2000/6000 · exact 2000) · interval_calibration/population_quantile_tau2__correctly_specified | W L P N A Y I | key | — |
| T-point-mtp-tuning.strata | tmle · P7 · gaussian/bounded · complete · continuous · none · in_sample · iid · strata · O12 · point/wald | point-mtp-tuning (2000/6000 · exact 6000) · 4 cells starting interval_calibration/population_quantile_stratum0_tau2__correctly… | W L P Z N A Y I | key | — |
| T-point-mtp-tuning.missing | tmle · P7 · gaussian/bounded · outcome · continuous · none · in_sample · iid · - · O12 · point/wald | point-mtp-tuning (2000/6000 · exact 2000) · interval_calibration/population_quantile_missing_tau2__correctly_specified | W L P N A M Y I | key | — |
| T-point-mtp-tuning.intermediate | tmle · P7 · gaussian/bounded · intermediate · continuous · none · in_sample · iid · - · O12 · point/wald | point-mtp-tuning (2000/6000 · exact 2000) · 2 cells starting interval_calibration/population_quantile_level0_tau2__correctly_s… | W L P N A M Y I | key | — |
| T-point-mtp-tuning.atoms | tmle · P7 · gaussian/bounded · complete · continuous · none · in_sample · iid · - · O13 · point/wald | point-mtp-tuning (2000/6000 · exact 2000) · interval_calibration/population_quantile_atoms_tau2__correctly_specified | W L P N A Y I | key | — |
| T-point-mtp-tuning.fitted | tmle · P7 · gaussian/bounded · complete · continuous · none · stacked · iid · - · O14 · point/wald | point-mtp-tuning (2000/6000 · exact 2000) · interval_calibration/fold_average_fitted_tau2__correctly_specified | W L P N A F Y I | key | — |
| T23 | tmle · P9 · binomial · complete · binary · none · in_sample · iid · - · O9 · point/wald | incremental-interventions (500/2000/4000/8000 · exact 2000) · binary_incremental_odds | W L P N A I | key | — |
| T24 | tmle · P11 · binomial · complete · binary · none · fold_evaluated · iid · - · O1 · point/wald | learned-rule-cvtmle (500/2000/8000 · exact 2000) · non_exceptional, misspecified_limit | W L P N A F I | key | — |
| T37.fold_targeted | tmle · P11 · binomial · complete · binary · none · fold_targeted_evaluated · iid · - · O1 · point/wald | learned-rule-compositions (1020/2000 · exact 2000) · fold_targeted | W L P N A F I | key | — |
| T37.weighted | tmle · P11 · binomial · complete · binary · fixed · fold_evaluated · iid · - · O1 · point/wald | learned-rule-compositions (1020/2000 · exact 2000) · weighted | W L P N A F D I | key | — |
| T37.clustered | tmle · P11 · binomial · complete · binary · none · fold_evaluated · clustered · - · O15 · point/wald_t | learned-rule-compositions (1020/2000 · exact 2000) · clustered | W L P N A F C I | key | — |
| T37.few_cluster | tmle · P11 · binomial · complete · binary · none · fold_evaluated · t · - · O16 · point/wald_t | learned-rule-compositions (1020/2000 · exact 1020) · clustered_few__declared | W L P N A F C I | key | — |
| T38.split_mean | tmle · P11 · binomial · complete · binary · none · fold_evaluated/repeated · iid · - · O1 · point/wald | learned-rule-split-mean (2000 · exact 2000) · non_exceptional, misspecified_limit | W L P N A F R I | key | — |
| T39.blip | tmle · P11 · binomial · complete · binary · none · fold_evaluated · iid · rule_learner_blip · O1 · point/wald | learned-rule-learners (1000/2000/4000 · exact 2000) · blip | W L P N A F I | key | — |
| T39.weighted_classification | tmle · P11 · binomial · complete · binary · none · fold_evaluated · iid · rule_learner_weighted_classification · O1 · point/wald | learned-rule-learners (1000/2000/4000 · exact 2000) · weighted_classification | W L P N A F I | key | — |
| T40.binary | tmle · P1 · binomial · complete · binary · none · fold_evaluated · iid · strata · O1 · point/wald | fold-evaluated-strata (1000 · exact 1000) · binary_unweighted | W L P Z N A F | key | — |
| T40.continuous | tmle · P1 · gaussian/bounded · complete · binary · none · fold_evaluated · iid · strata · O1 · point/wald | fold-evaluated-strata (1000 · exact 1000) · unweighted | W L P Z N A F Y | key | — |
| T40.binary_weighted | tmle · P1 · binomial · complete · binary · fixed · fold_evaluated · iid · strata · O1 · point/wald | fold-evaluated-strata (1000 · exact 1000) · binary_weighted | W L P Z N A F D | key | — |
| T40.continuous_weighted | tmle · P1 · gaussian/bounded · complete · binary · fixed · fold_evaluated · iid · strata · O1 · point/wald | fold-evaluated-strata (1000 · exact 1000) · weighted | W L P Z N A F D Y | key | — |
| T41.binary | tmle · P11 · binomial · complete · binary · none · fold_evaluated · iid · strata · O1 · point/wald | learned-rule-strata (1000 · exact 1000) · binary_steep | W L P Z N A F I | key | — |
| T41.continuous | tmle · P11 · gaussian/bounded · complete · binary · none · fold_evaluated · iid · strata · O1 · point/wald | learned-rule-strata (1000 · exact 1000) · unweighted | W L P Z N A F Y I | key | — |
| T41.binary_weighted | tmle · P11 · binomial · complete · binary · fixed · fold_evaluated · iid · strata · O1 · point/wald | learned-rule-strata (1000 · exact 1000) · binary_steep_weighted | W L P Z N A F D I | key | — |
| T41.continuous_weighted | tmle · P11 · gaussian/bounded · complete · binary · fixed · fold_evaluated · iid · strata · O1 · point/wald | learned-rule-strata (1000 · exact 1000) · weighted | W L P Z N A F D Y I | key | — |
| T42.rows | tmle · P11 · binomial · complete · binary · none · stacked · iid · - · O1 · point/wald | learned-rule-stacked (2000 · exact 2000) · rows | W L P N A F I | key | — |
| T42.weighted | tmle · P11 · binomial · complete · binary · fixed · stacked · iid · - · O1 · point/wald | learned-rule-stacked (2000 · exact 2000) · weighted | W L P N A F D I | key | — |
| T42.clustered | tmle · P11 · binomial · complete · binary · none · stacked · clustered · unequal_clusters · O17 · point/wald | learned-rule-stacked (2000 · exact 2000) · clustered | W L P N A F C I | key | — |
| T42.clustered_equal_sizes | tmle · P11 · binomial · complete · binary · none · stacked · clustered · - · O17 · point/wald | learned-rule-stacked (2000 · exact 2000) · clustered | W L P N A F C I | key | — |
| T43 | tmle · P11 · binomial · complete · binary · none · in_sample · iid · - · O18 · point/wald | learned-rule-in-sample (2000 · exact 2000) · non_exceptional, misspecified_limit | W L P N A I | key | — |
| T44.fold_evaluated | tmle · P11 · binomial · complete · binary · none · fold_evaluated · iid · known_regimes · O1 · point/wald | learned-rule-contrast (2000 · exact 2000) · non_exceptional, misspecified_limit | W L P N A F I | key | — |
| T44.stacked | tmle · P11 · binomial · complete · binary · none · stacked · iid · known_regimes · O1 · point/wald | learned-rule-contrast (2000 · exact 2000) · non_exceptional, misspecified_limit | W L P N A F I | key | — |
| T58.combined.fold_evaluated | tmle · P11 · binomial · complete · binary · none · fold_evaluated · iid · known_regimes/known_stochastic_regimes/natural_course · O1 · point/wald | learned-rule-contrast-comparators (2000 · exact 2000) · non_exceptional, misspecified_limit | W L P N A F I | key | — |
| T58.combined.stacked | tmle · P11 · binomial · complete · binary · none · stacked · iid · known_regimes/known_stochastic_regimes/natural_course · O1 · point/wald | learned-rule-contrast-comparators (2000 · exact 2000) · non_exceptional, misspecified_limit | W L P N A F I | key | — |
| T58.stochastic.fold_evaluated | tmle · P11 · binomial · complete · binary · none · fold_evaluated · iid · known_regimes/known_stochastic_regimes · O1 · point/wald | learned-rule-contrast-comparators (2000 · exact 2000) · non_exceptional, misspecified_limit | W L P N A F I | key | — |
| T58.stochastic.stacked | tmle · P11 · binomial · complete · binary · none · stacked · iid · known_regimes/known_stochastic_regimes · O1 · point/wald | learned-rule-contrast-comparators (2000 · exact 2000) · non_exceptional, misspecified_limit | W L P N A F I | key | — |
| T58.natural_course.fold_evaluated | tmle · P11 · binomial · complete · binary · none · fold_evaluated · iid · known_regimes/natural_course · O1 · point/wald | learned-rule-contrast-comparators (2000 · exact 2000) · non_exceptional, misspecified_limit | W L P N A F I | key | — |
| T58.natural_course.stacked | tmle · P11 · binomial · complete · binary · none · stacked · iid · known_regimes/natural_course · O1 · point/wald | learned-rule-contrast-comparators (2000 · exact 2000) · non_exceptional, misspecified_limit | W L P N A F I | key | — |
| T46 | tmle · P12 · binomial · complete · binary · none · fold_evaluated · iid · known_mechanism · O1 · point/wald | learned-rule-optimal-value (2000/2500 · exact 2000) · non_exceptional, wrong_limit | W L N A F I | key | — |
| T47 | tmle · P11 · binomial · intermediate · binary · none · fold_evaluated · iid · - · O1 · point/wald | learned-rule-intermediate (2000 · exact 2000) · cde_z0, cde_z1, learned_z0, learned_z1, drop_w1_z0, drop_w1_z1 | W L P N A F M I | key | — |
| T48 | tmle · P5 · binomial · intermediate · binary · none · fold_evaluated · iid · - · O1 · point/wald | learned-rule-intermediate (2000) · known_z0, known_z1 | W L P N A F M I | key | — |
| T57.weighted | tmle · P12 · binomial · complete · binary · fixed · fold_evaluated · iid · known_mechanism · O1 · point/wald | learned-rule-optimal-compositions (2000 · exact 2000) · weighted, weighted__declared, weighted__target_gap_control, weighted__unweighted_rule_control | W L N A F D I | key | — |
| T57.strata | tmle · P12 · binomial · complete · binary · none · fold_evaluated · iid · known_mechanism/strata · O1 · point/wald | learned-rule-optimal-compositions (2000 · exact 2000) · strata, strata_all__declared, strata_s0__declared, strata_s1__declared | W L Z N A F I | key | — |
| T57.known_regimes | tmle · P12 · binomial · complete · binary · none · fold_evaluated · iid · known_mechanism/known_regimes · O1 · point/wald | learned-rule-optimal-compositions (2000 · exact 2000) · known_regimes, contrast_1__declared, contrast_0__declared | W L N A F I | key | — |
| T57.in_sample | tmle · P12 · binomial · complete · binary · none · in_sample · iid · known_mechanism · O19 · point/wald | learned-rule-optimal-compositions (2000 · exact 2000) · in_sample, in_sample__declared | W L N A I | key | — |
| T57.intermediate | tmle · P12 · binomial · intermediate · binary · none · fold_evaluated · iid · known_mechanism · O1 · point/wald | learned-rule-optimal-compositions (2000 · exact 2000) · intermediate, intermediate_z0__declared, intermediate_z1__declared | W L N A F M I | key | — |
| T51 | tmle · P11 · binomial · complete · binary · none · fold_evaluated · iid · rule_learner_ep · O1 · point/wald | learned-rule-ep (1000/2000/16000 · exact 2000/16000), learned-rule-ep-declared (2000/16000 · exact 2000/16000) · 12 cells starting non_exceptional, misspecified_limit, non_exceptional__declared, m… | W L P N A F I | key | — |
| T51.optimal | tmle · P12 · binomial · complete · binary · none · fold_evaluated · iid · known_mechanism/rule_learner_ep · O1 · point/wald | learned-rule-ep (1000/2000/16000 · exact 16000), learned-rule-ep-declared (2000/16000 · exact 16000) · optimal_known_g__declared, optimal__S | W L N A F I | key | — |
| T25 | tmle · P1/P4 · binomial · outcome · binary · none · in_sample · iid · - · O1 · band/point/wald band=mammen/logit/normal draws=10000 | mar-tmle (500/2000/4000/8000 · exact 2000), mar-natural-course-tmle (500/2000/8000 · exact 2000), mar-attributable-tmle (500/2000/8000 · exact 2000) · 4 cells starting binary_mar_observational, binary_mar_natural_course, continuous_m… | W L P N A M | key | — |
| T26.binary | tmle · P1/P2/P4 · binomial · outcome · binary · none · stacked · iid · - · O1 · band/derived/point/wald restricted derived=P1/P2 band=mammen/logit/normal draws=10000 | stacked-mar-arm-indexed-cvtmle (500/2000 · exact 2000), stacked-mar-natural-course-cvtmle (500/2000 · exact 2000), mar-attributable-tmle (500/2000/8000 · exact 2000) · binary_mar_two_arm_stacked, binary_mar_natural_course_flexible, binary_mar_attributable_cvtmle | W L P N A F M | key | — |
| T26.continuous | tmle · P1 · gaussian/bounded · outcome · binary · none · stacked · iid · - · O1 · band/point/wald band=mammen/logit/normal draws=10000 | stacked-mar-arm-indexed-cvtmle (500/2000 · exact 2000) · continuous_mar_two_arm_stacked | W L P N A F M Y | key | — |
| T26.three_arm | tmle · P1/P2/P4 · binomial · outcome · arms3 · none · stacked · iid · - · O1 · band/derived/point/wald restricted band=P1/P2/derived=P1/P2 band=mammen/logit/normal draws=10000 | stacked-mar-arm-indexed-cvtmle (500/2000 · exact 2000), mar-attributable-tmle (500/2000/8000 · exact 2000) · binary_mar_three_arm_stacked, three_arm_mar_attributable_cvtmle | W L P N A F M | key | — |
| T26.three_arm_continuous | tmle · P1 · gaussian/bounded · outcome · arms3 · none · stacked · iid · - · O1 · band/point/wald band=mammen/logit/normal draws=10000 | stacked-mar-arm-indexed-cvtmle (500/2000 · exact 2000) · continuous_mar_three_arm_stacked | W L P N A F M Y | key | — |
| T27.continuous | tmle · P1/P4 · gaussian/bounded · outcome · binary · none · in_sample · iid · - · O1 · point/wald | mar-natural-course-tmle (500/2000/8000 · exact 2000), mar-attributable-tmle (500/2000/8000 · exact 2000) · binary_mar_natural_course, continuous_mar_natural_course, continuous_mar_attributable | W L P N A M Y | key | — |
| T29.three_arm | tmle · P1/P4 · binomial · outcome · arms3 · none · in_sample · iid · - · O1 · band/point/wald band=mammen/logit/normal draws=10000 | mar-attributable-tmle (500/2000/8000 · exact 2000) · three_arm_mar_attributable | W L P N A M | key | — |
| T29.weighted | tmle · P1/P4 · binomial · outcome · binary · fixed · in_sample · iid · - · O1 · band/point/wald band=mammen/logit/normal draws=10000 | mar-attributable-tmle (500/2000/8000 · exact 2000) · binary_mar_attributable_weighted | W L P N A D M | key | — |
| T29.clustered | tmle · P1/P4 · binomial · outcome · binary · none · in_sample · clustered · - · O20 · band/point/wald band=mammen/logit/normal draws=10000 | mar-attributable-tmle (500/2000/8000 · exact 2000) · binary_mar_attributable_clustered | W L P N A C M | key | — |
| T30 | tmle · P1/P2 · binomial · outcome/intermediate · binary · none · in_sample · iid · - · O1 · band/derived/point/wald (shortfall band) band=mammen/logit/t draws=10000 | cde-tmle (500/2000/4000/8000 · exact 2000), default-simultaneous-bands (1000/2000/2500/3000/4000), band-t-reference (1000/2000/8000) · binary_cde_z0_mar, binary_cde_z1_mar | W L P N A M | key | — |
| T31 | tmle · P1/P2/P3 · binomial · complete · binary · none · in_sample · iid · known_mechanism · O1 · bootstrap/derived/point/wald | known-treatment-mechanism (500/2000/8000 · exact 500/2000) · binary_q_correct, binary_q_wrong, ate__known_g__q_wrong__percentile | W L N A B | key | — |
| T31.incremental | tmle · P9 · binomial · complete · binary · none · in_sample · iid · known_mechanism · O9 · point/wald | known-treatment-mechanism (500/2000/8000 · exact 2000) · ey_ipsi__known_g__incremental | W L N A I | key | — |
| T32 | tmle · P1 · binomial · complete · binary · none · stacked · iid · known_mechanism · O1 · point/wald | known-treatment-mechanism (500/2000/8000 · exact 2000) · ate__known_g__q_wrong__cv | W L N A F | key | — |
| T33.density | tmle · P7 · binomial · complete · vector · none · in_sample · iid · - · O10 · point/wald | vector-mtp (2000 · exact 2000) · point_vector_mixed, point_vector_density__correctly_specified | W L P N A I | key | — |
| T33.classifier | tmle · P7 · binomial · complete · vector · none · in_sample · iid · - · O21 · point/wald | vector-mtp (2000 · exact 2000) · point_vector_classifier__correctly_specified | W L P N A I | key | — |
| T34 | tmle · P7 · binomial · complete · arms4 · none · in_sample · iid · - · O22 · point/wald | vector-mtp (2000 · exact 2000) · point_vector_categorical | W L P N A I | key | — |
| D01 | drtmle · P1 · binomial · complete · binary · none · stacked · iid · - · O23 · point/wald | canonical-drtmle (500/1500/3000/4500/6000 · exact 1500/3000) · both_correct, outcome_correct, treatment_correct | W L P N A F | superseded measurements | EFA-075, EFA-077 |
| D02 | drtmle · P1/P2 · binomial · complete · arms3 · none · stacked · iid · - · O23 · derived/point/wald | canonical-multi-arm-drtmle (500/1000/2000/4000/8000 · exact 2000) · multi_arm_binary_drtmle | W L P N A F | superseded measurements | EFA-075, EFA-077 |
| D03 | drtmle · P1 · binomial · complete · binary · none · stacked · iid · strata · O23 · point/wald | canonical-stratified-drtmle (2000 · exact 2000) · stratified_both_correct | W L P Z N A F | old measurements and pilot citation | EFA-075–078 |
| D04 | drtmle · P1 · binomial · complete · binary · none · stacked · clustered · - · O24 · point/wald | clustered-unequal-cvtmle (2000 · exact 2000) · unequal_informative | W L P N A F C | key | — |
| D05 | drtmle · P1 · binomial · complete · binary · none · stacked · t · - · O25 · point/wald_t | clustered-few-cluster-tmle (100/200/300 · exact 100/200/300) · few_cluster_reference | W L P N A F C | key | — |
| D06.none | drtmle · P1 · binomial · complete · binary · none · in_sample · iid · known_mechanism · O26 · point/wald | known-treatment-mechanism-drtmle (2000 · exact 2000) · guard_none | W L N A | key | — |
| D06.q | drtmle · P1 · binomial · complete · binary · none · in_sample · iid · known_mechanism · O27 · point/wald | known-treatment-mechanism-drtmle (2000 · exact 2000) · guard_q | W L N A | key | — |
| D06.g | drtmle · P1 · binomial · complete · binary · none · in_sample · iid · known_mechanism · O28 · point/wald | known-treatment-mechanism-drtmle (2000 · exact 2000) · guard_g | W L N A | key | — |
| D06.qg | drtmle · P1 · binomial · complete · binary · none · in_sample · iid · known_mechanism · O23 · point/wald | known-treatment-mechanism-drtmle (2000 · exact 2000), drtmle-one-wrong (1000/4000/16000 · exact 4000) · guard_qg, q_wrong_g_known | W L N A | key | — |
| D06.none_three_arm | drtmle · P1 · binomial · complete · arms3 · none · in_sample · iid · known_mechanism · O26 · point/wald | known-treatment-mechanism-drtmle (2000 · exact 2000) · three_arm_guard_none | W L N A | key | — |
| D07.estimated_g | drtmle · P1 · binomial · complete · binary · none · in_sample · iid · - · O23 · point/wald | drtmle-one-wrong (1000/4000/16000) · q_wrong_g_glm | W L P N A | key | — |
| D08 | drtmle · P1 · binomial · outcome · binary · none · in_sample · iid · known_mechanism · O29 · point/wald | mar-drtmle (500/2000/8000 · exact 2000), drtmle-one-wrong (1000/4000/16000) · binary_mar_randomized, mar_q_wrong_pi_slow | W L N A M | control and diagnostic listed with positive study | EFA-051 |
| D09 | drtmle · P1/P2 · binomial · outcome · arms3 · none · in_sample · iid · known_mechanism · O29 · band/derived/point/wald band=mammen/logit/normal draws=1000 | multi-arm-mar-drtmle (500/2000/8000 · exact 2000) · three_arm_mar_randomized | W L N A M | retired calibration limit | EFA-076, EFA-077 |
| D10.outcome | drtmle · P1/P2 · binomial · outcome · binary · none · in_sample · iid · - · O23 · derived/point/wald | composite-missing-drtmle (500/1000/2000/8000 · exact 2000) · binary_observational_mar | W L P N A M | three-arm figure on binary row | EFA-052 |
| D10.outcome_treatment | drtmle · P1/P2 · binomial · outcome/treatment · binary · none · in_sample · iid · - · O23 · derived/point/wald | composite-missing-drtmle (500/1000/2000/8000 · exact 2000) · binary_mar_outcome_and_treatment | W L P N A M | key | — |
| D10.three_arm | drtmle · P1/P2 · binomial · outcome/treatment · arms3 · none · in_sample · iid · - · O23 · derived/point/wald | composite-missing-drtmle (500/1000/2000/8000 · exact 2000) · three_arm_mar_outcome_and_treatment | W L P N A M | red high arm, numerical limit on binary row | EFA-052 |
| D10.tmle_outcome_treatment | tmle · P1/P2 · binomial · outcome/treatment · binary · none · in_sample · iid · - · O1 · derived/point/wald | composite-missing-drtmle (500/1000/2000/8000 · exact 2000) · binary_mar_outcome_and_treatment | W L P N A M | ordinary and guarded fits | EFA-056 |
| D10.tmle_three_arm | tmle · P1/P2 · binomial · outcome/treatment · arms3 · none · in_sample · iid · - · O1 · derived/point/wald | composite-missing-drtmle (500/1000/2000/8000 · exact 2000) · three_arm_mar_outcome_and_treatment | W L P N A M | ordinary and guarded fits | EFA-056 |
| D11 | drtmle · P1 · binomial · complete · binary · none · stacked · iid · - · O30 · point/wald | drtmle-foldwise (1000/2000/3000 · exact 3000), drtmle-foldwise-n1500 (1500 · exact 1500), drtmle-one-wrong (1000/4000/16000) · both_correct, outcome_correct, treatment_correct, q_wrong_g_glm_cf | W L P N A F | key | — |
| D12 | drtmle · P1/P2 · binomial · complete · arms3 · none · stacked · iid · - · O30 · derived/point/wald | multi-arm-drtmle-foldwise (1000/2000 · exact 1000/2000), drtmle-foldwise (1000/2000/3000 · exact 2000) · 3 cells starting multi_arm_binary_drtmle, double_robustness/outcome_correct, doubl… | W L P N A F | key | — |
| D13 | drtmle · P1 · binomial · complete · binary · none · stacked · iid · strata · O30 · point/wald | stratified-drtmle-foldwise (2000/4000/8000 · exact 2000/4000/8000), drtmle-foldwise (1000/2000/3000 · exact 2000) · 6 cells starting stratified_both_correct, stratified_contraction, double_robustnes… | W L P Z N A F | pilot citation on pooled row | EFA-078 |
| C01.greedy | collaborative_tmle/greedy/None · P1 · binomial · complete · binary · none · in_sample · iid · - · O1 · point | canonical-ctmle-selector (500/700/1000/1500/2000/8000 · exact 2000) · binary_greedy | W L S N | key | — |
| C02.greedy | collaborative_tmle/greedy/None · P1/P2 · binomial · complete · arms3 · none · in_sample · iid · - · O1 · point | canonical-multi-arm-ctmle-selector (500/1200/1500/2000/8000 · exact 1500) · multi_arm_selector_greedy | W L S N | retired size limit | EFA-076, EFA-077 |
| C01.ordered | collaborative_tmle/ordered/None · P1 · binomial · complete · binary · none · in_sample · iid · - · O1 · point | canonical-ctmle-selector (500/700/1000/1500/2000/8000 · exact 2000) · binary_ordered | W L S N | key | — |
| C02.ordered | collaborative_tmle/ordered/None · P1/P2 · binomial · complete · arms3 · none · in_sample · iid · - · O1 · point | canonical-multi-arm-ctmle-selector (500/1200/1500/2000/8000 · exact 1500) · multi_arm_selector_ordered | W L S N | key | — |
| C01.discrete | collaborative_tmle/discrete/None · P1 · binomial · complete · binary · none · in_sample · iid · - · O1 · point | canonical-ctmle-selector (500/700/1000/1500/2000/8000 · exact 2000) · binary_discrete | W L S N | key | — |
| C02.discrete | collaborative_tmle/discrete/None · P1/P2 · binomial · complete · arms3 · none · in_sample · iid · - · O1 · point | canonical-multi-arm-ctmle-selector (500/1200/1500/2000/8000 · exact 1500) · multi_arm_selector_discrete | W L S N | key | — |
| C03 | collaborative_tmle/oat/shared · P1/P2 · binomial · complete · binary · none · in_sample · iid · - · O1 · point | canonical-ctmle-oat (500/700/1000/2000/8000 · exact 1000) · binary | W L S N | key | — |
| C03.stacked | collaborative_tmle/oat/shared · P1 · gaussian/bounded · complete · binary · none · stacked · iid · - · O1 · point | canonical-ctmle-oat (500/700/1000/2000/8000 · exact 500) · crossfit_overfitting | W L S N F Y | key | — |
| C04 | collaborative_tmle/oat/shared · P1/P2 · binomial · complete · arms3 · none · in_sample · iid · - · O1 · point | canonical-multi-arm-ctmle-oat (500/1000/1200/1500/2000/3000/8000 · exact 1500) · multi_arm_binary_oat | W L S N | key | — |
| C05.binary | collaborative_tmle/oat/per_arm · P1/P2/P4 · binomial · complete · binary · none · in_sample · iid · - · O1 · point | ctmle-oat-per-arm (500/1000/1500/2000/8000 · exact 1500) · binary_active | W L S N | key | — |
| C05.three_arm | collaborative_tmle/oat/per_arm · P1/P2 · binomial · complete · arms3 · none · in_sample · iid · - · O1 · point | ctmle-oat-per-arm (500/1000/1500/2000/8000 · exact 1500) · three_arm_active | W L S N | key | — |
| C05.binary_stacked | collaborative_tmle/oat/per_arm · P1 · binomial · complete · binary · none · stacked · iid · - · O1 · point | ctmle-oat-per-arm (500/1000/1500/2000/8000 · exact 2000) · interval_calibration | W L S N F | key | — |
| C05.three_arm_stacked | collaborative_tmle/oat/per_arm · P1 · binomial · complete · arms3 · none · stacked · iid · - · O1 · point | ctmle-oat-per-arm (500/1000/1500/2000/8000 · exact 2000) · simultaneous_coverage | W L S N F | key | — |
| C05.weighted_stacked | collaborative_tmle/oat/per_arm · P1 · binomial · complete · binary · fixed · stacked · iid · - · O1 · point | ctmle-oat-per-arm (500/1000/1500/2000/8000 · exact 2000) · binary_weighted__correctly_specified | W L S N F D | key | — |
| C05.repeated | collaborative_tmle/oat/per_arm · P1 · binomial · complete · binary · none · stacked/repeated · iid · - · O1 · point | ctmle-oat-per-arm (500/1000/1500/2000/8000 · exact 2000) · binary_repeats__correctly_specified | W L S N F R | key | — |
| C06.strata | collaborative_tmle/oat/per_arm · P1 · binomial · complete · binary · none · in_sample · iid · strata · O1 · point | ctmle-oat-per-arm-strata-missing (2000/2250/3000/4000/8000 · exact 2250) · strata | W L S Z N | key | — |
| C06.missing_outcome | collaborative_tmle/oat/per_arm · P1/P2/P4 · binomial · outcome · binary · none · in_sample · iid · - · O1 · point | ctmle-oat-per-arm-strata-missing (2000/2250/3000/4000/8000 · exact 2250) · missing_outcome, robustness_contract/ey_obs__natural_course_insample | W L S N M | key | — |
| C06.missing_outcome_stacked | collaborative_tmle/oat/per_arm · P1/P2/P4 · binomial · outcome · binary · none · stacked · iid · - · O1 · point | ctmle-oat-per-arm-strata-missing (2000/2250/3000/4000/8000 · exact 2000) · robustness_contract/ate__missing_outcome_crossfit | W L S N F M | key | — |
| C06.strata_missing_stacked | collaborative_tmle/oat/per_arm · P1/P4 · binomial · outcome · binary · none · stacked · iid · strata · O1 · point | ctmle-oat-per-arm-strata-missing (2000/2250/3000/4000/8000 · exact 3000) · robustness_contract/ate__strata_missing | W L S Z N F M | key | — |
| C06.weighted_strata_missing_stacked | collaborative_tmle/oat/per_arm · P1 · binomial · outcome · binary · fixed · stacked · iid · strata · O1 · point | ctmle-oat-per-arm-strata-missing (2000/2250/3000/4000/8000 · exact 3000) · robustness_contract/ate__weighted_strata_missing | W L S Z N F D M | key | — |
| C06.three_arm_missing | collaborative_tmle/oat/per_arm · P1/P2 · binomial · outcome · arms3 · none · in_sample · iid · - · O1 · point | ctmle-oat-per-arm-strata-missing (2000/2250/3000/4000/8000 · exact 2250) · three_arm_missing | W L S N M | key | — |
| C06.missing_treatment | collaborative_tmle/oat/per_arm · P1/P2 · binomial · outcome/treatment · binary · none · in_sample · iid · - · O1 · point | ctmle-oat-per-arm-strata-missing (2000/2250/3000/4000/8000 · exact 2250) · missing_treatment | W L S N M | key | — |
| C10.in_sample | collaborative_tmle/derivative/None · P1 · binomial · complete · binary · none · in_sample · iid · - · O1 · point/wald | ctmle-derivative (500/2000/8000 · exact 2000) · in_sample, binary_declared_pair, binary_pipeline | W L S N A | retired Python limit, arm means | EFA-076, EFA-090 |
| C10.stacked | collaborative_tmle/derivative/None · P1 · binomial · complete · binary · none · stacked · iid · - · O1 · point/wald | ctmle-derivative (500/2000/8000 · exact 2000) · cross_fitted | W L S N A F | arm means | EFA-090 |
| C10.multi_arm | collaborative_tmle/derivative/None · P1/P2 · binomial · complete · arms3 · none · in_sample · iid · - · O1 · derived/point/wald | ctmle-derivative (500/2000/8000 · exact 2000) · multi_arm | W L S N A | arm means and direct ratios | EFA-090 |
| C10.missing_outcome | collaborative_tmle/derivative/None · P1 · binomial · outcome · binary · none · in_sample · iid · - · O1 · point/wald | ctmle-derivative (500/2000/8000 · exact 2000) · missing_outcome | W L S N A M | arm means | EFA-090 |
| C10.clustered | collaborative_tmle/derivative/None · P1 · binomial · complete · binary · none · stacked · clustered · - · O20 · point/wald | ctmle-derivative (500/2000/8000 · exact 2000) · cluster_robust | W L S N A F C | arm means | EFA-090 |
| C11.binary | collaborative_tmle/oat/per_arm/parametric_stack · P1/P2/P4 · binomial · complete · binary · none · in_sample · iid · - · O1 · band/derived/point/wald restricted band=P1/P4 band=mammen/logit/normal draws=10000 | ctmle-oat-per-arm-parametric (500/800/1000/1500/2000/8000 · exact 1500), ctmle-oat-per-arm-parametric-extensions (1000/1500 · exact 1500) · 5 cells starting binary_active__ate__corrected, binary_population__par__corrected,… | W L S N A | key | — |
| C11.bounded | collaborative_tmle/oat/per_arm/parametric_stack · P1 · gaussian/bounded · complete · binary · none · in_sample · iid · - · O1 · point/wald | ctmle-oat-per-arm-parametric (500/800/1000/1500/2000/8000 · exact 1500) · bounded_outcome__ate__corrected | W L S N A Y | key | — |
| C11.stacked | collaborative_tmle/oat/per_arm/parametric_stack · P1/P2 · binomial · complete · binary · none · stacked · iid · - · O1 · derived/point/wald | ctmle-oat-per-arm-parametric-crossfit (500/1000/1500/8000 · exact 500/1000/1500/8000) · 16 cells starting crossfit_1500__ey0__corrected, crossfit_1500__ey1__corrected, cro… | W L S N A F | key | — |
| C11.repeated | collaborative_tmle/oat/per_arm/parametric_stack · P1 · binomial · complete · binary · none · stacked/repeated · iid · - · O1 · point/wald | ctmle-oat-per-arm-parametric-crossfit (500/1000/1500/8000 · exact 1500) · repeats__ey0__corrected, repeats__ey1__corrected, repeats__ate__corrected | W L S N A F R | key | — |
| C11.k_arms | collaborative_tmle/oat/per_arm/parametric_stack · P1/P2/P4 · binomial · complete · arms3 · none · in_sample · iid · - · O1 · band/derived/point/wald restricted band=P1 band=mammen/logit/normal draws=10000 | ctmle-oat-per-arm-parametric-extensions (1000/1500 · exact 1000/1500) · 20 cells starting three_arm__ey_0__corrected, three_arm__ey_1__corrected, three_arm… | W L S N A | key | — |
| C11.weighted | collaborative_tmle/oat/per_arm/parametric_stack · P1/P2/P4 · binomial · complete · binary · fixed · in_sample · iid · - · O1 · derived/point/wald | ctmle-oat-per-arm-parametric-extensions (1000/1500 · exact 1500) · 8 cells starting weighted__ey0__corrected, weighted__ey1__corrected, weighted__ate… | W L S N A D | key | — |
| C11.weighted_stacked | collaborative_tmle/oat/per_arm/parametric_stack · P1 · binomial · complete · binary · fixed · stacked · iid · - · O1 · point/wald | ctmle-oat-per-arm-parametric-extensions (1000/1500 · exact 1500) · 3 cells starting weighted_crossfit__ey0__corrected, weighted_crossfit__ey1__correc… | W L S N A F D | key | — |
| C11.stacked_k_arms | collaborative_tmle/oat/per_arm/parametric_stack · P1 · binomial · complete · arms3 · none · stacked · iid · - · O1 · band/point/wald band=mammen/logit/normal draws=10000 | ctmle-oat-per-arm-parametric-extensions (1000/1500 · exact 1500) · 8 cells starting three_arm_crossfit__ey_0__corrected, three_arm_crossfit__ey_1__co… | W L S N A F | key | — |
| C11.stacked_k_arms_weighted | collaborative_tmle/oat/per_arm/parametric_stack · P1 · binomial · complete · arms3 · fixed · stacked · iid · - · O1 · point/wald | ctmle-oat-per-arm-parametric-extensions (1000/1500 · exact 1500) · 5 cells starting composition__ey_0__corrected, composition__ey_1__corrected, compo… | W L S N A F D | key | — |
| C09.lasso | collaborative_tmle/lasso/None · P1 · binomial · complete · binary · none · in_sample · iid · - · O1 · point | canonical-ctmle-sequences (700/1500/2000 · exact 2000) · binary_lasso | W L S N | key | — |
| C09.learners | collaborative_tmle/learners/None · P1 · binomial · complete · binary · none · in_sample · iid · - · O1 · point | canonical-ctmle-sequences (700/1500/2000 · exact 2000) · binary_learners | W L S N | key | — |
| T35.in_sample | tmle · P9 · gaussian/bounded · complete · arms3 · none · in_sample · iid · - · O31 · point/wald | categorical-incremental (4000/8000/16000 · exact 8000) · point_in_sample | W L P N A Y I | key | — |
| T35.cross_fitted | tmle · P9 · gaussian/bounded · complete · arms3 · none · stacked · iid · - · O31 · point/wald | categorical-incremental (4000/8000/16000 · exact 4000/8000) · 6 cells starting point_crossfit, point_contrast_t_a, point_contrast_t_b, point_con… | W L P N A F Y I | key | — |
| T35.known | tmle · P9 · gaussian/bounded · complete · arms3 · none · stacked · iid · known_mechanism · O31 · point/wald | categorical-incremental (4000/8000/16000) · point_known_t_a | W L N A F Y I | key | — |
| T35.strata | tmle · P9 · gaussian/bounded · complete · arms3 · none · stacked · iid · strata · O31 · point/wald | categorical-incremental (4000/8000/16000) · point_stratified_t_a_v1 | W L P Z N A F Y I | key | — |
| AI.known_arms.targeted | adaptive_iptw · P1/P2 · binomial · complete · binary · none · stacked · iid · known_mechanism · O32 · band/derived/point/wald band=mammen/logit/normal draws=10000 | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 2000) · 6 cells starting interval_calibration/ey0__known_arms__correctly_specified, interv… | W L N A F | key | — |
| AI.known_arms.one_step | adaptive_iptw · P1/P2 · binomial · complete · binary · none · stacked · iid · known_mechanism · O33 · derived/point/wald | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 2000) · 5 cells starting interval_calibration/ey0__one_step_known_arms__correctly_specifie… | W L N A F | key | — |
| AI.known_regimes.targeted | adaptive_iptw · P5/P6 · binomial · complete · binary · none · stacked · iid · known_mechanism · O32 · point/wald | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 2000) · 5 cells starting interval_calibration/ey_d__known_regimes__correctly_specified, in… | W L N A F I | key | — |
| AI.known_regimes.one_step | adaptive_iptw · P5/P6 · binomial · complete · binary · none · stacked · iid · known_mechanism · O33 · point/wald | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 2000) · 5 cells starting interval_calibration/ey_d__one_step_known_regimes__correctly_spec… | W L N A F I | key | — |
| AI.known_weighted | adaptive_iptw · P1 · binomial · complete · binary · fixed · stacked · iid · known_mechanism · O32 · point/wald | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 2000) · 3 cells starting interval_calibration/ey0__known_weighted__correctly_specified, in… | W L N A F D | key | — |
| AI.known_clustered | adaptive_iptw · P1 · binomial · complete · binary · none · stacked · clustered · known_mechanism · O34 · point/wald | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 200) · 3 cells starting interval_calibration/ey0__known_clustered__correctly_specified, i… | W L N A F C | key | — |
| AI.known_stratified | adaptive_iptw · P1 · binomial · complete · binary · none · stacked · iid · known_mechanism/strata · O32 · point/wald | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 3000) · 3 cells starting interval_calibration/ate_v0__known_stratified__correctly_specifie… | W L Z N A F | key | — |
| AI.points.cross_fit | adaptive_iptw · P1 · binomial · complete · binary · none · stacked · iid · - · O35 · point | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 500/1500/2000/3000/4500) · 14 cells starting bias/ey0__correct, bias/ey1__correct, bias/ate__correct, bias/ey0… | W L N F | key | — |
| AI.points.in_sample | adaptive_iptw · P1 · binomial · complete · binary · none · in_sample · iid · - · O35 · point | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 3000) · bias/ey0__insample_correct, bias/ey1__insample_correct, bias/ate__insample_correct | W L N | key | — |
| AI.points_three_arm | adaptive_iptw · P1 · binomial · complete · arms3 · none · stacked · iid · - · O35 · point | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 2000) · 10 cells starting bias/ey_low__three_arm, bias/ey_medium__three_arm, bias/ey_high__… | W L N F | key | — |
| AI.points_missing_outcome.cross_fit | adaptive_iptw · P1/P4 · binomial · outcome · binary · none · stacked · iid · - · O35 · point | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 2000) · 8 cells starting bias/ey0__composite_l1, bias/ey1__composite_l1, bias/ate__composi… | W L N F M | key | — |
| AI.points_missing_outcome.in_sample | adaptive_iptw · P1 · binomial · outcome · binary · none · in_sample · iid · - · O35 · point | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 2000) · bias/ey0__insample_composite_l1, bias/ey1__insample_composite_l1, bias/ate__insample_composite_l1 | W L N M | key | — |
| AI.points_composite_three_arm.cross_fit | adaptive_iptw · P1 · binomial · outcome · arms3 · none · stacked · iid · - · O35 · point | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 2000) · 5 cells starting bias/ey_low__composite_l3, bias/ey_mid__composite_l3, bias/ey_hig… | W L N F M | key | — |
| AI.points_composite_three_arm.in_sample | adaptive_iptw · P1 · binomial · outcome · arms3 · none · in_sample · iid · - · O35 · point | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 2000) · 5 cells starting bias/ey_low__insample_composite_l3, bias/ey_mid__insample_composi… | W L N M | key | — |
| AI.points_weighted | adaptive_iptw · P1 · binomial · complete · binary · fixed · stacked · iid · - · O35 · point | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 2000) · bias/ey0__weighted, bias/ey1__weighted, bias/ate__weighted | W L N F D | key | — |
| AI.points_clustered | adaptive_iptw · P1 · binomial · complete · binary · none · stacked · clustered · - · O36 · point | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 200) · bias/ey0__clustered, bias/ey1__clustered, bias/ate__clustered | W L N F C | key | — |
| AI.points_stratified | adaptive_iptw · P1 · binomial · complete · binary · none · stacked · iid · strata · O35 · point | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 3000) · bias/ate_v0__stratified, bias/ate_v1__stratified, bias/ate_v2__stratified | W L Z N F | key | — |
| AI.points_regime | adaptive_iptw · P5/P6 · binomial · complete · binary · none · stacked · iid · - · O35 · point | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 2000) · 7 cells starting bias/ey_d__regime, bias/ey_s__regime, bias/ey_never__regime, bias… | W L N F I | key | — |
| AI.points_regime_missing.in_sample | adaptive_iptw · P5/P6 · binomial · outcome · binary · none · in_sample · iid · - · O35 · point | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 3000) · 4 cells starting bias/ey_d__insample_regime_missing, bias/ey_s__insample_regime_mi… | W L N M I | key | — |
| AI.points_regime_missing.cross_fit | adaptive_iptw · P5/P6 · binomial · outcome · binary · none · stacked · iid · - · O35 · point | adaptive-iptw-regime-missing-crossfit (3000/7000 · exact 3000) · 4 cells starting bias/ey_d__regime_missing_crossfit, bias/ey_s__regime_missing_cro… | W L N F M I | key | — |
| AI.points_regime_missing_treatment.cross_fit | adaptive_iptw · P5 · binomial · outcome/treatment · binary · none · stacked · iid · - · O35 · point | adaptive-iptw-regime-missing-crossfit (3000/7000 · exact 7000) · bias/ey_d__regime_missing_treatment_crossfit | W L N F M I | key | — |
| AI.points_missing_treatment.cross_fit | adaptive_iptw · P1 · binomial · outcome/treatment · binary · none · stacked · iid · - · O35 · point | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 7000) · 3 cells starting bias/ey0__missing_treatment_crossfit, bias/ey1__missing_treatment… | W L N F M | key | — |
| AI.points_missing_treatment.in_sample | adaptive_iptw · P1/P5 · binomial · outcome/treatment · binary · none · in_sample · iid · - · O35 · point | adaptive-iptw (200/500/1500/2000/3000/4500/7000 · exact 2000) · 4 cells starting bias/ey0__insample_missing_treatment, bias/ey1__insample_missing_… | W L N M I | key | — |
| AI.known_arms.targeted.repeated | adaptive_iptw · P1/P2 · binomial · complete · binary · none · stacked/repeated · iid · known_mechanism · O32 · derived/point/wald | adaptive-iptw-repeats (2000/3000 · exact 2000) · 5 cells starting interval_calibration/ey0__known_arms_repeated__correctly_specifie… | W L N A F R | key | — |
| AI.known_arms.one_step.repeated | adaptive_iptw · P1/P2 · binomial · complete · binary · none · stacked/repeated · iid · known_mechanism · O33 · derived/point/wald | adaptive-iptw-repeats (2000/3000 · exact 2000) · 5 cells starting interval_calibration/ey0__one_step_known_arms_repeated__correctly… | W L N A F R | key | — |
| AI.known_regimes.targeted.repeated | adaptive_iptw · P5/P6 · binomial · complete · binary · none · stacked/repeated · iid · known_mechanism · O32 · point/wald | adaptive-iptw-repeats (2000/3000 · exact 2000) · 5 cells starting interval_calibration/ey_d__known_regimes_repeated__correctly_spec… | W L N A F R I | key | — |
| AI.known_regimes.one_step.repeated | adaptive_iptw · P5/P6 · binomial · complete · binary · none · stacked/repeated · iid · known_mechanism · O33 · point/wald | adaptive-iptw-repeats (2000/3000 · exact 2000) · 5 cells starting interval_calibration/ey_d__one_step_known_regimes_repeated__corre… | W L N A F R I | key | — |
| AI.points.cross_fit.repeated | adaptive_iptw · P1 · binomial · complete · binary · none · stacked/repeated · iid · - · O35 · point | adaptive-iptw-repeats (2000/3000 · exact 3000) · bias/ey0__correct_repeated, bias/ey1__correct_repeated, bias/ate__correct_repeated | W L N F R | key | — |
| T49 | tmle · P13 · binomial · complete · binary · none · stacked · iid · - · O37 · band/point/wald band=rademacher/identity/normal draws=1000 | conditional-projection (1000/2000/4000/16000 · exact 4000), projection-evidence (4000) · obs_1k, obs_4k, slow_1k, slow_4k, slow_16k, noweight_dr_4k, band_obs_4k | W L P N A F I | key | — |
| T49.known | tmle · P13 · binomial · complete · binary · none · stacked · iid · known_mechanism · O37 · point/wald | conditional-projection (1000/2000/4000/16000 · exact 2000/4000) · trial_2k, type_i_error/heterogeneity__sharp_null, power/heterogeneity__slope_0.10 | W L N A F I | key | — |
| T49.arms3 | tmle · P13 · binomial · complete · arms3 · none · stacked · iid · - · O37 · point/wald | conditional-projection (1000/2000/4000/16000) · multi_4k | W L P N A F I | key | — |
| T49.weighted | tmle · P13 · binomial · complete · binary · fixed · stacked · iid · - · O37 · point/wald | conditional-projection (1000/2000/4000/16000) · weighted_sl_2k | W L P N A F D I | key | — |
| T49.clustered | tmle · P13 · binomial · complete · binary · none · stacked · clustered · - · O38 · band/point/wald band=rademacher/identity/normal draws=1000 | conditional-projection (1000/2000/4000/16000), projection-evidence (4000) · clustered_4k, band_clustered_4k | W L P N A F C I | key | — |
| T49.missing | tmle · P13 · binomial · outcome · binary · none · stacked · iid · - · O37 · point/wald | conditional-projection (1000/2000/4000/16000) · obs_missing_4k, missing_dr_4k | W L P N A F M I | key | — |
| T50 | tmle · P14 · binomial · complete · binary · none · stacked · iid · - · O37 · band/point/wald band=rademacher/identity/normal draws=1000 | conditional-projection (1000/2000/4000/16000), projection-evidence (4000) · crr_1k, crr_4k, band_crr_4k | W L P N A F I | key | — |
| T50.missing | tmle · P14 · binomial · outcome · binary · none · stacked · iid · - · O37 · point/wald | conditional-projection (1000/2000/4000/16000) · obs_missing_crr_4k | W L P N A F M I | key | — |
| T49.in_sample | tmle · P13 · binomial · complete · binary · none · in_sample · iid · - · O37 · bootstrap/point/wald | projection-compositions (2000/4000) · insample_2k | W L P N A I B | key | — |
| T49.in_sample.missing_treatment | tmle · P13 · binomial · treatment · binary · none · in_sample · iid · - · O37 · point/wald | projection-compositions (2000/4000 · exact 4000) · mtreat_4k | W L P N A M I | key | — |
| T49.in_sample.missing_both | tmle · P13 · binomial · outcome/treatment · binary · none · in_sample · iid · - · O37 · point/wald | projection-compositions (2000/4000) · mtreat_both_4k | W L P N A M I | key | — |
| T49.strata | tmle · P13 · binomial · complete · binary · none · stacked · iid · strata · O37 · point/wald | projection-compositions (2000/4000) · strata_4k | W L P Z N A F I | key | — |
| T49.repeats | tmle · P13 · binomial · complete · binary · none · stacked/repeated · iid · - · O37 · band/point/wald band=rademacher/identity/normal draws=1000 | projection-compositions (2000/4000), projection-evidence (4000) · rep3_obs_4k, band_rep3_4k | W L P N A F R I | key | — |
| T50.in_sample | tmle · P14 · binomial · complete · binary · none · in_sample · iid · - · O37 · bootstrap/point/wald | projection-compositions (2000/4000) · insample_crr_2k | W L P N A I B | key | — |
| T50.in_sample.missing_treatment | tmle · P14 · binomial · treatment · binary · none · in_sample · iid · - · O37 · point/wald | projection-compositions (2000/4000) · mtreat_crr_4k | W L P N A M I | key | — |
| T50.strata | tmle · P14 · binomial · complete · binary · none · stacked · iid · strata · O37 · point/wald | projection-compositions (2000/4000) · strata_crr_4k | W L P Z N A F I | key | — |
| T50.repeats | tmle · P14 · binomial · complete · binary · none · stacked/repeated · iid · - · O37 · point/wald | projection-compositions (2000/4000) · rep3_crr_4k | W L P N A F R I | key | — |
| T49.intermediate | tmle · P13 · binomial · intermediate · binary · none · stacked · iid · - · O37 · point/wald | projection-evidence (4000 · exact 4000) · cde_4k, cde_dr_4k | W L P N A F M I | key | — |
| T49.pooled | tmle · P13 · binomial · complete · binary · none · stacked · iid · - · O1 · point/wald | projection-evidence (4000) · pooled_4k | W L P N A F I | key | — |
| T50.intermediate | tmle · P14 · binomial · intermediate · binary · none · stacked · iid · - · O37 · point/wald | projection-evidence (4000) · cde_crr_4k | W L P N A F M I | key | — |
| T50.pooled | tmle · P14 · binomial · complete · binary · none · stacked · iid · - · O1 · point/wald | projection-evidence (4000) · pooled_crr_4k | W L P N A F I | key | — |
| T49.drtmle.known | drtmle · P13 · binomial · complete · binary · none · in_sample · iid · known_mechanism · O23 · point/wald | projection-methods (4000/16000/64000 · exact 4000) · dr_known_4k | W L N A I | key | — |
| T49.drtmle | drtmle · P13 · binomial · complete · binary · none · in_sample · iid · - · O23 · point | projection-methods (4000/16000/64000) · dr_both_4k | W L P N I | key | — |
| T49.ctmle_oat | collaborative_tmle/oat/per_arm · P13 · binomial · complete · binary · none · in_sample · iid · - · O1 · point | projection-methods (4000/16000/64000) · ctmle_points_4k | W L S N I | key | — |
| T52.scaled_var.newton.binary | tmle · P1 · binomial · complete · binary · none · in_sample · iid · - · O39 · point/wald | option-stopping-point (2000 · exact 2000) · interval_calibration/binary_sv_newton__widened | W L P N A | key | — |
| T52.scaled_var.newton.continuous | tmle · P1 · gaussian/unbounded · complete · binary · none · in_sample · iid · - · O39 · point/wald | option-stopping-point (2000 · exact 2000) · interval_calibration/continuous_sv_newton__widened | W L P N A Y | key | — |
| T52.scaled_var.one_step.binary | tmle · P1 · binomial · complete · binary · none · in_sample · iid · - · O40 · point/wald | option-stopping-point (2000 · exact 2000) · interval_calibration/binary_sv_one_step__widened | W L P N A | key | — |
| T52.scaled_var.one_step.continuous | tmle · P1 · gaussian/unbounded · complete · binary · none · in_sample · iid · - · O40 · point/wald | option-stopping-point (2000 · exact 2000) · interval_calibration/continuous_sv_one_step__widened | W L P N A Y | key | — |
| T52.sample_size.newton.binary | tmle · P1 · binomial · complete · binary · none · in_sample · iid · - · O41 · point/wald | option-stopping-point (2000 · exact 2000) · interval_calibration/binary_ss_newton__widened | W L P N A | key | — |
| T52.sample_size.newton.continuous | tmle · P1 · gaussian/unbounded · complete · binary · none · in_sample · iid · - · O41 · point/wald | option-stopping-point (2000 · exact 2000) · interval_calibration/continuous_ss_newton__widened | W L P N A Y | key | — |
| T52.sample_size.one_step.binary | tmle · P1 · binomial · complete · binary · none · in_sample · iid · - · O42 · point/wald | option-stopping-point (2000 · exact 2000) · interval_calibration/binary_ss_one_step__widened | W L P N A | key | — |
| T52.sample_size.one_step.continuous | tmle · P1 · gaussian/unbounded · complete · binary · none · in_sample · iid · - · O42 · point/wald | option-stopping-point (2000 · exact 2000) · interval_calibration/continuous_ss_one_step__widened | W L P N A Y | key | — |
| T53.in_sample.binary | tmle · P1/P2 · binomial · complete · binary · none · in_sample · iid · - · O37 · derived/point/wald | option-outcome-by-arm (2000 · exact 2000) · 3 cells starting interval_calibration/in_sample_binary__correctly_specified, inter… | W L P N A | direct RR and OR | EFA-034 |
| T53.in_sample.continuous | tmle · P1/P2 · gaussian/unbounded · complete · binary · none · in_sample · iid · - · O37 · derived/point/wald | option-outcome-by-arm (2000 · exact 2000) · 3 cells starting interval_calibration/in_sample_binary__correctly_specified, inter… | W L P N A Y | key | — |
| T53.stacked.binary | tmle · P1/P2 · binomial · complete · binary · none · stacked · iid · - · O37 · derived/point/wald | option-outcome-by-arm (2000 · exact 2000) · 2 cells starting interval_calibration/stacked_binary__correctly_specified, interva… | W L P N A F | direct RR and OR | EFA-034 |
| T53.stacked.bounded | tmle · P1/P2 · gaussian/bounded · complete · binary · none · stacked · iid · - · O37 · derived/point/wald | option-outcome-by-arm (2000 · exact 2000) · 2 cells starting interval_calibration/stacked_binary__correctly_specified, interva… | W L P N A F Y | key | — |
| C12.greedy | collaborative_tmle/greedy/None · P1 · binomial · complete · binary · none · in_sample · iid · - · O43 · point | option-patience (2000 · exact 2000) · patience_bias/lc1_greedy, greedy_late_confounder/lc3_greedy | W L S N | key | — |
| T54.in_sample | tmle · P1/P2 · binomial · complete · binary · none · in_sample · iid · - · O44 · derived/point/wald | option-treatment-adjustment (1000/2000/4000/16000 · exact 2000) · interval_calibration/in_sample__correctly_specified, double_robustness/treatment_correct | W L P N A | direct RR and OR | EFA-036 |
| T54.stacked | tmle · P1/P2 · binomial · complete · binary · none · stacked · iid · - · O44 · derived/point/wald | option-treatment-adjustment (1000/2000/4000/16000 · exact 2000) · interval_calibration/stacked__correctly_specified | W L P N A F | direct RR and OR | EFA-036 |
| T56 | tmle · P1 · binomial · complete · binary · fixed · stacked · iid · tilted_mechanism · O1 · point/wald | known-mechanism-sample-weights (1000/4000/16000 · exact 1000/4000/16000) · 5 cells starting interval_calibration/sw_n1000__correctly_specified, interval_cali… | W L P N A F D | key | — |
| T55.in_sample | tmle · P3 · gaussian/unbounded · complete · binary · none · in_sample · iid · known_mechanism · O45 · point/wald | known-score-att (500/2000/8000 · exact 500/2000/8000) · 9 cells starting interval_calibration/att_known_score_in_sample__correctly_specifi… | W L N A Y | key | — |
| T55.stacked | tmle · P3 · gaussian/bounded · complete · binary · none · stacked · iid · known_mechanism · O45 · point/wald | known-score-att (500/2000/8000 · exact 2000) · 2 cells starting interval_calibration/att_known_score_stacked__correctly_specified… | W L N A F Y | key | — |
| T55.binary | tmle · P3 · binomial · complete · binary · none · in_sample · iid · known_mechanism · O45 · point/wald | known-score-att (500/2000/8000 · exact 2000) · known_score_accuracy/b2_att__q_wrong, known_score_accuracy/b2_atc__q_wrong | W L N A | key | — |
| T55.arms3 | tmle · P3 · binomial · complete · arms3 · none · in_sample · iid · known_mechanism · O45 · point/wald | known-score-att (500/2000/8000 · exact 2000) · 4 cells starting known_score_accuracy/b3_att_1__q_wrong, known_score_accuracy/b3_a… | W L N A | key | — |
| T59.linearized_in_sample_brr | tmle · P1 · gaussian/unbounded · complete · binary · fixed · in_sample · replicate · - · O46 · point/wald_t | replicate-weight-tmle (600/620/1240/2520 · exact 600/1240/2520) · 3 cells starting replicate_variance/A15__linearized_brr, replicate_variance/A31__l… | W L P N A C D Y | key | — |
| T59.linearized_in_sample_fay | tmle · P1 · gaussian/unbounded · complete · binary · fixed · in_sample · replicate · - · O47 · point/wald_t | replicate-weight-tmle (600/620/1240/2520 · exact 600/1240/2520) · 3 cells starting replicate_variance/A15__linearized_fay, replicate_variance/A31__l… | W L P N A C D Y | key | — |
| T59.linearized_in_sample_jkn | tmle · P1 · gaussian/unbounded · complete · binary · fixed · in_sample · replicate · - · O48 · point/wald_t | replicate-weight-tmle (600/620/1240/2520 · exact 600/1240/2520) · 3 cells starting replicate_variance/A15__linearized_jkn, replicate_variance/A31__l… | W L P N A C D Y | key | — |
| T59.linearized_in_sample_bootstrap | tmle · P1 · gaussian/unbounded · complete · binary · fixed · in_sample · replicate · - · O49 · point/wald_t | replicate-weight-tmle (600/620/1240/2520 · exact 1240/2520) · replicate_variance/A31__linearized_bootstrap, replicate_variance/A63__linearized_bootstrap | W L P N A C D Y | key | — |
| T59.linearized_stacked_brr | tmle · P1 · gaussian/bounded · complete · binary · fixed · stacked · replicate · - · O46 · point/wald_t | replicate-weight-tmle (600/620/1240/2520 · exact 600/1240/2520) · 3 cells starting replicate_variance/B15__linearized_brr, replicate_variance/B31__l… | W L P N A F C D Y | key | — |
| T59.linearized_stacked_fay | tmle · P1 · gaussian/bounded · complete · binary · fixed · stacked · replicate · - · O47 · point/wald_t | replicate-weight-tmle (600/620/1240/2520 · exact 600/1240/2520) · 3 cells starting replicate_variance/B15__linearized_fay, replicate_variance/B31__l… | W L P N A F C D Y | key | — |
| T59.linearized_stacked_jkn | tmle · P1 · gaussian/bounded · complete · binary · fixed · stacked · replicate · - · O48 · point/wald_t | replicate-weight-tmle (600/620/1240/2520 · exact 600/1240/2520) · 4 cells starting replicate_variance/B15__linearized_jkn, replicate_variance/B31__l… | W L P N A F C D Y | key | — |
| T59.linearized_stacked_bootstrap | tmle · P1 · gaussian/bounded · complete · binary · fixed · stacked · replicate · - · O49 · point/wald_t | replicate-weight-tmle (600/620/1240/2520 · exact 600/620/1240/2520) · 4 cells starting replicate_variance/B31__linearized_bootstrap, replicate_variance/… | W L P N A F C D Y | key | — |
| T59.linearized_stacked_jk1 | tmle · P1 · gaussian/bounded · complete · binary · fixed · stacked · replicate · - · O50 · point/wald_t | replicate-weight-tmle (600/620/1240/2520 · exact 620) · replicate_variance/U__linearized_jk1 | W L P N A F C D Y | key | — |
| T59.refit_in_sample_brr | tmle · P1 · gaussian/unbounded · complete · binary · fixed · in_sample · replicate · - · O51 · point/wald_t | replicate-weight-tmle (600/620/1240/2520 · exact 600/1240/2520) · 4 cells starting replicate_variance/A15__refit_brr, replicate_variance/A31__refit_… | W L P N A C D Y | key | — |
| T59.refit_in_sample_fay | tmle · P1 · gaussian/unbounded · complete · binary · fixed · in_sample · replicate · - · O52 · point/wald_t | replicate-weight-tmle (600/620/1240/2520 · exact 600/1240/2520) · 4 cells starting replicate_variance/A15__refit_fay, replicate_variance/A31__refit_… | W L P N A C D Y | key | — |
| T59.refit_in_sample_jkn | tmle · P1 · gaussian/unbounded · complete · binary · fixed · in_sample · replicate · - · O53 · point/wald_t | replicate-weight-tmle (600/620/1240/2520 · exact 600/1240/2520) · 4 cells starting replicate_variance/A15__refit_jkn, replicate_variance/A31__refit_… | W L P N A C D Y | key | — |
| T-two-phase-tmle.shift.declared | tmle · P7 · binomial · complete · continuous · two_phase · in_sample · iid · - · O54 · point/wald | two-phase-tmle (4000) · augmented_declared_shift | W L P N A D I | key | — |
| T-two-phase-tmle.shift.fitted | tmle · P7 · binomial · complete · continuous · two_phase · in_sample · iid · - · O55 · point/wald | two-phase-tmle (4000) · augmented_parametric_shift, augmented_booster_shift | W L P N A D I | key | — |
| T-two-phase-tmle.case-cohort.declared | tmle · P1 · binomial · complete · binary · two_phase · in_sample · iid · - · O56 · point/wald | two-phase-tmle (4000) · augmented_declared_case_cohort | W L P N A D | key | — |
| T-two-phase-tmle.case-cohort.fitted | tmle · P1 · binomial · complete · binary · two_phase · in_sample · iid · - · O57 · point/wald | two-phase-tmle (4000) · augmented_parametric_case_cohort, augmented_booster_case_cohort | W L P N A D | key | — |
| T-case-control.design-i | tmle · P1/P2 · binomial · complete · binary · case_control · in_sample · iid · - · O58 · derived/point/wald | case-control-known-prevalence (2000) · 8 cells starting case_control_design_i_j1_ey1, case_control_design_i_j1_ey0, case_… | W L P N A D | both control counts and estimated prevalence control | EFA-057, EFA-058, EFA-059 |
| T-case-control.design-ii | tmle · P1/P2 · binomial · complete · binary · case_control · in_sample · clustered · - · O59 · derived/point/wald | case-control-known-prevalence (2000) · 4 cells starting case_control_design_ii_j2_ey1, case_control_design_ii_j2_ey0, cas… | W L P N A C D | experimental RR and OR on the checked sample | EFA-058, EFA-059 |
| RZ01 | riesz_tmle · P1/P2 · binomial · complete · binary · none · stacked · iid · - · O60 · derived/point/wald | riesz-point (500/1000/2000/4000), riesz-direct (1000/2000/4000), riesz-weak-overlap (2000) · 11 cells starting riesz-point:union_bias/D-both_ate_n2000, riesz-point:interval_cal… | W L N A F | key | — |
| RZ02 | riesz_tmle · P1 · binomial · outcome · binary · none · stacked · iid · - · O60 · point/wald | riesz-direct (1000/2000/4000 · exact 1000/2000/4000) · 5 cells starting interval_calibration/dl_mar__D-sieve_ate_n4000__declared, root_n_… | W L N A F M | key | — |
| RZ03 | riesz_tmle · P7 · gaussian/bounded · complete · continuous · none · stacked · iid · - · O61 · point/wald | riesz-direct (1000/2000/4000 · exact 1000/2000/4000) · 4 cells starting interval_calibration/dl_mtp__D-sieve_smooth_n4000__declared, ladd… | W L N A F Y I | key | — |
| G01 | tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · none · in_sample · iid · - · O62 · band/bootstrap/derived/point/wald band=mammen/logit/normal draws=10000 | canonical-ltmle (500/2000/4000/8000 · exact 2000), full-refit-bootstrap-and-derived-contrasts (1000/1500/2000 · exact 1000/1500/2000) · interval_calibration, simultaneous_coverage, boot_ey_end_of_study | W N A M H B | key | — |
| G02 | tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · none · cross_fitted · iid · - · O62 · derived/point/wald | canonical-ltmle-crossfit (1000/2000/4000/8000 · exact 2000), full-refit-bootstrap-and-derived-contrasts (1000/1500/2000 · exact 1000/1500/2000) · interval_calibration | W N A F M H | key | — |
| G03 | tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · fixed · in_sample · iid · - · O62 · point/wald | weighted-ltmle (500/2000/4000/8000 · exact 2000) · interval_calibration | W N A D M H | key | — |
| G04 | tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · fixed · cross_fitted · iid · - · O62 · point/wald | weighted-ltmle-crossfit (500/2000/4000/8000 · exact 2000) · interval_calibration | W N A F D M H | key | — |
| G05.cross_fitted | tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · none · cross_fitted · clustered · - · O63 · band/point/wald band=mammen/logit/normal draws=10000 | clustered-cross-fitted-ltmle (4000 · exact 4000) · clustered_inference, simultaneous_coverage | W N A F C M H | key | — |
| G05.in_sample | tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · none · in_sample · clustered · - · O64 · point | full-refit-bootstrap-and-derived-contrasts (1000/1500/2000) · boot_ey_clustered | W N C M H | key | — |
| G06 | tmle · end_of_study/regimens/static · binomial · complete · 2 · none · in_sample · t · - · O65 · point/wald_t | clustered-few-cluster-tmle (100/200/300) · few_cluster_reference/ltmle_in_sample | W N A C H | key | — |
| G07 | tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · none · cross_fitted · t · - · O66 · point/wald_t | few-cluster-cross-fitted-ltmle (800/1200) · few_cluster_reference/ltmle_crossfit | W N A F C M H | key | — |
| G08.in_sample | tmle · end_of_study/regimens/static/stochastic · binomial · complete · 3/3 · none · in_sample · iid · - · O62 · band/point/wald (shortfall band) band=mammen/logit/normal,mammen/logit/t draws=10000/10000 | canonical-categorical-ltmle (500/2000/4000/8000 · exact 2000), stochastic-categorical-ltmle (500/1000/2000/4000/8000/10000 · exact 2000), default-simultaneous-bands (1000/2000/2500/3000/4000), band-t-reference (1000/2000/8000) · interval_calibration | W N A H | key | — |
| G08.cross_fitted | tmle · end_of_study/regimens/static/stochastic · binomial · complete · 3/3 · none · cross_fitted · iid · - · O62 · band/point/wald band=mammen/logit/t draws=10000 | canonical-categorical-ltmle-crossfit (500/1000/2000/4000/8000 · exact 2000), stochastic-categorical-ltmle (500/1000/2000/4000/8000/10000 · exact 2000), band-t-reference (1000/2000/8000) · interval_calibration | W N A F H | key | — |
| G10.continuous | tmle · end_of_study/mtp/regimens · binomial · complete · continuous/continuous · none · in_sample · iid · - · O67 · band/point/wald/wald_policy band=mammen/logit/normal draws=10000 | longitudinal-mtp (500/1000/2000/4000/8000 · exact 2000), mtp-boundaries (2000/4000/5000 · exact 2000/4000), mtp-policy-variance (4000/5000/5600/6400/72800/73600/104400 · exact 4000/6400/104400) · 4 cells starting interval_calibration, mtp-policy-variance:policy_calibration/p4_l… | W N A H | primary and property up contrasts, misplaced limit | EFA-060 |
| G10.continuous_cross_fitted | tmle · end_of_study/mtp/regimens · binomial · complete · continuous/continuous · none · cross_fitted · iid · - · O68 · point/wald | longitudinal-mtp (500/1000/2000/4000/8000 · exact 2000) · interval_calibration | W N A F H | key | — |
| G10.categorical | tmle · end_of_study/mtp/regimens · binomial · complete · 6/6 · none · in_sample · iid · - · O62 · point/wald | longitudinal-mtp (500/1000/2000/4000/8000 · exact 2000) · interval_calibration | W N A H | minus-one contrast, missing limit and model description | EFA-060, EFA-061 |
| G10.rr_tilt | tmle · end_of_study/mtp/regimens · binomial · complete · 2/2 · none · in_sample · iid · - · O69 · point/wald | longitudinal-mtp (500/1000/2000/4000/8000 · exact 2000) · interval_calibration | W N A H | key | — |
| G10.continuous_atoms | tmle · end_of_study/mtp/regimens · binomial · complete · continuous/continuous · none · in_sample · iid · - · O70 · point/wald | mtp-boundaries (2000/4000/5000 · exact 2000/4000) · interval_calibration | W N A H | key | — |
| G11 | tmle · regimens/static/survival · binomial · censoring · 2/2 · none · in_sample · iid · - · O62 · band/point/wald band=mammen/logit/normal draws=10000 | canonical-ltmle-survival (1000/2000/4000/8000 · exact 2000) · interval_calibration, simultaneous_coverage | W N A M H | key | — |
| G11.nodes4 | tmle · regimens/static/survival · binomial · censoring · 2/2/2/2 · none · in_sample · iid · - · O62 · bootstrap/derived/point/restricted_mean/restricted_mean_difference/wald | full-refit-bootstrap-and-derived-contrasts (1000/1500/2000) · boot_risk2_survival, boot_risk4_survival, rmst_survival, rmst_contrast_survival | W N A M H B | visit-4 Wald | EFA-038 |
| G12 | tmle · regimens/static/survival · binomial · censoring · 2/2 · none · cross_fitted · iid · - · O62 · point/wald | canonical-ltmle-survival-crossfit (1000/2000/4000/8000 · exact 2000) · interval_calibration | W N A F M H | key | — |
| G12.nodes4 | tmle · regimens/static/survival · binomial · censoring · 2/2/2/2 · none · cross_fitted · iid · - · O62 · derived/point/restricted_mean/restricted_mean_difference/wald | full-refit-bootstrap-and-derived-contrasts (1000/1500/2000) · rmst_crossfit, rmst_contrast_crossfit | W N A F M H | visit-4 Wald | EFA-038 |
| G13.in_sample | tmle · competing/regimens/static · binomial · censoring · 2/2 · none · in_sample · iid · - · O62 · band/point/wald band=mammen/logit/normal draws=10000 | canonical-ltmle-competing (4000/8000/32000 · exact 32000) · interval_calibration | W N A M H | key | — |
| G13.cross_fitted | tmle · competing/regimens/static · binomial · censoring · 2/2 · none · cross_fitted · iid · - · O62 · point/wald | canonical-ltmle-competing-crossfit (1000/4000/8000/32000 · exact 32000) · interval_calibration | W N A F M H | key | — |
| G14.survival | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · in_sample · iid · - · O62 · band/point/restricted_mean_difference/wald band=mammen/logit/normal draws=10000 | point-treatment-survival (1000/2000/4000/8000) · survival_t5, rmst_5 | W N A M H | weighted caveat and visit-4 RMST | EFA-028, EFA-037 |
| G14.competing | tmle · competing/regimens/static · binomial · censoring · held/2/2/2/2 · none · in_sample · iid · - · O62 · point/wald | point-treatment-survival (1000/2000/4000/8000) · competing_t4 | W N A M H | key | — |
| G14.three_arm | tmle · regimens/static/survival · binomial · censoring · held/3/3/3 · none · in_sample · iid · - · O62 · point/wald | point-treatment-survival (1000/2000/4000/8000) · three_arm_t3 | W N A M H | key | — |
| G14.continuous_time | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2 · none · in_sample · iid · - · O62 · point/wald | point-treatment-survival (1000/2000/4000/8000) · continuous_t4 | W N A M H | key | — |
| G14.end_of_study | tmle · end_of_study/regimens/static · binomial · censoring · held/2/2 · none · in_sample · iid · - · O62 · point/wald | point-treatment-survival (1000/2000/4000/8000) · end_of_study | W N A M H | key | — |
| G15 | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · fixed · in_sample · iid · - · O62 · point/wald | point-treatment-survival (1000/2000/4000/8000) · weighted_t5 | W N A D M H | weighted caveat and arm-0 risk | EFA-028, EFA-038 |
| G16 | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · in_sample · t · - · O71 · point/wald_t | point-treatment-survival (1000/2000/4000/8000) · clustered_t5 | W N A C M H | arm-0 evidence and df, caption | EFA-101, EFA-102 |
| G17.survival | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · cross_fitted · iid · - · O62 · band/point/wald band=mammen/logit/normal draws=10000 | point-treatment-survival-crossfit (2000) · survival_t5 | W N A F M H | three-arm caveat on binary row | EFA-029 |
| G17.three_arm | tmle · regimens/static/survival · binomial · censoring · held/3/3/3 · none · cross_fitted · iid · - · O62 · point/wald | point-treatment-survival-crossfit (2000) · three_arm_t3 | W N A F M H | efficiency caveat on binary row | EFA-029 |
| G18.stochastic | tmle · mtp/regimens/stochastic/survival · binomial · censoring · held/2/2/2/2/2 · none · in_sample · iid · - · O62 · point/wald | point-treatment-survival-policies (2000) · policy_t5 | W N A M H | key | — |
| G18.policy | tmle · mtp/regimens/survival · binomial · censoring · held/6/6/6/6/6 · none · in_sample · iid · - · O62 · point/wald | point-treatment-survival-policies (2000) · mtp_t5 | W N A M H | key | — |
| G30.survival | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · in_sample · iid · - · O72 · band/point/wald band=mammen/logit/normal draws=10000 | point-survival-hazard (1000/2000/8000), point-survival-curve (1000/2000/8000) · survival_t5 | W N A M H | secondary algorithm citation | EFA-040 |
| G30.competing | tmle · competing/regimens/static · binomial · censoring · held/2/2/2/2 · none · in_sample · iid · - · O72 · point/wald | point-survival-hazard (1000/2000/8000) · competing_t4 | W N A M H | key | — |
| G31.survival | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · in_sample · iid · - · O73 · band/point/wald band=mammen/logit/normal draws=10000 | point-survival-curve (1000/2000/8000) · survival_t5 | W N A M H | key | — |
| G31.competing | tmle · competing/regimens/static · binomial · censoring · held/2/2/2/2 · none · in_sample · iid · - · O73 · point/wald | point-survival-curve (1000/2000/8000) · competing_t4 | W N A M H | visit-4 incidence | EFA-038 |
| G31.three_arm | tmle · regimens/static/stochastic/survival · binomial · censoring · held/3/3/3 · none · in_sample · iid · - · O73 · point/wald | point-survival-curve (1000/2000/8000) · rule_t3, policy_t3 | W N A M H | key | — |
| G31.weighted | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · fixed · in_sample · iid · - · O73 · point/wald | point-survival-curve (1000/2000/8000) · weighted_t5 | W N A D M H | weighted contrast, levels and earlier visits | EFA-038 |
| G31.weighted_per_horizon | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · fixed · in_sample · iid · - · O72 · point/wald | point-survival-curve (1000/2000/8000) · weighted_t5_per_horizon | W N A D M H | weighted contrast, levels and earlier visits | EFA-038 |
| G31.clustered | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · in_sample · t · - · O74 · point/wald_t | point-survival-curve (1000/2000/8000) · clustered_t5 | W N A C M H | arm-0 evidence and df | EFA-101 |
| G31.clustered_per_horizon | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · in_sample · t · - · O75 · point/wald_t | point-survival-curve (1000/2000/8000) · clustered_t5_per_horizon | W N A C M H | arm-0 evidence and df | EFA-101 |
| G31.isotonic | tmle · regimens/static/survival · binomial · censoring · 2/2 · none · in_sample · iid · - · O76 · point/wald | point-survival-curve (1000/2000/8000), isotonic-binding (2000 · exact 2000) · 4 cells starting isotonic_t2, interval_calibration/projected_t1__correctly_specifi… | W N A M H | key | — |
| G32.survival | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · cross_fitted · iid · - · O73 · band/point/wald band=mammen/logit/normal draws=10000 | point-survival-curve-crossfit (2000) · survival_t5 | W N A F M H | key | — |
| G32.survival_per_horizon | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · cross_fitted · iid · - · O72 · point/wald | point-survival-curve-crossfit (2000) · survival_t5_per_horizon | W N A F M H | native hazard levels | EFA-038 |
| G32.competing | tmle · competing/regimens/static · binomial · censoring · held/2/2/2/2 · none · cross_fitted · iid · - · O73 · point/wald | point-survival-curve-crossfit (2000) · competing_t4 | W N A F M H | visit-4 incidence | EFA-038 |
| G19 | tmle · end_of_study/msm/static · binomial · censoring · 2/2 · none · in_sample · iid · - · O62 · point/wald | longitudinal-msm (500/2000/2500/4000/8000 · exact 2000) · interval_calibration | W N A M H | key | — |
| G20 | tmle · end_of_study/msm/static · binomial · censoring · 2/2 · none · cross_fitted · iid · - · O62 · band/point/wald band=mammen/logit/normal draws=10000 | cross-fitted-longitudinal-msm (1000/2000/2500/4000/8000 · exact 2000) · interval_calibration | W N A F M H | key | — |
| G21 | tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_treatment@1/known_treatment@2 · O62 · point/wald | known-node-mechanisms (2000 · exact 2000) · smart_q_correct | W N A M H | key | — |
| G27 | tmle · regimens/repeated/static · binomial · censoring · 2/2/2 · none · in_sample · iid · - · O62 · band/point/wald band=mammen/logit/normal draws=10000 | longitudinal-repeated-outcome (2000/3000/8000 · exact 8000) · interval_calibration, all_reported | W N A M H | key | — |
| G37.in_sample | ipsi · regimens/repeated/tilt · binomial · censoring · 2/2/2 · none · in_sample · iid · - · O77 · band/point/wald band=mammen/logit/normal draws=10000 | longitudinal-repeated-ipsi (2000/8000 · exact 8000) · interval_calibration, all_reported | W N A M H | key | — |
| G37.cross_fitted | ipsi · regimens/repeated/tilt · binomial · censoring · 2/2/2 · none · cross_fitted · iid · - · O77 · point/wald | longitudinal-repeated-ipsi (2000/8000 · exact 8000) · interval_calibration | W N A F M H | key | — |
| G37.bounded | ipsi · regimens/repeated/tilt · gaussian/bounded · censoring · 2/2/2 · none · in_sample · iid · - · O77 · point/wald | longitudinal-repeated-ipsi (2000/8000 · exact 8000) · interval_calibration | W N A M Y H | key | — |
| G23.in_sample | sdr · end_of_study/regimens/static · binomial · censoring · 2/2 · none · in_sample · iid · - · O62 · point/wald | longitudinal-sdr (1000/2000/2400/4000/4800/8000 · exact 2000) · static | W N A M H | key | — |
| G23.cross_fitted | sdr · end_of_study/regimens/static · binomial · censoring · 2/2 · none · cross_fitted · iid · - · O62 · band/point/wald band=mammen/logit/normal,mammen/logit/t draws=10000/10000 | longitudinal-sdr (1000/2000/2400/4000/4800/8000 · exact 2000), band-t-reference (1000/2000/8000) · static | W N A F M H | key | — |
| G24.survival.in_sample | sdr · regimens/static/survival · binomial · censoring · 2/2 · none · in_sample · iid · - · O62 · point/wald | longitudinal-sdr (1000/2000/2400/4000/4800/8000) · survival | W N A M H | key | — |
| G24.survival.cross_fitted | sdr · regimens/static/survival · binomial · censoring · 2/2 · none · cross_fitted · iid · - · O62 · point/wald | longitudinal-sdr (1000/2000/2400/4000/4800/8000) · survival | W N A F M H | key | — |
| G24.competing | sdr · competing/regimens/static · binomial · censoring · 2/2 · none · cross_fitted · iid · - · O62 · point/wald | longitudinal-sdr (1000/2000/2400/4000/4800/8000) · competing | W N A F M H | key | — |
| G24.mtp.in_sample | sdr · end_of_study/mtp/regimens · binomial · complete · continuous/continuous · none · in_sample · iid · - · O67 · point/wald/wald_policy | longitudinal-sdr (1000/2000/2400/4000/4800/8000), mtp-boundaries (2000/4000/5000), mtp-policy-variance (4000/5000/5600/6400/72800/73600/104400) · 4 cells starting mtp, mtp-policy-variance:policy_calibration/p4_sdr__option, mtp-p… | W N A H | key | — |
| G24.mtp.in_sample_atoms | sdr · end_of_study/mtp/regimens · binomial · complete · continuous/continuous · none · in_sample · iid · - · O70 · point/wald | mtp-boundaries (2000/4000/5000 · exact 5000) · atom_sdr, interval_calibration/p5_sdr | W N A H | key | — |
| G24.mtp.cross_fitted | sdr · end_of_study/mtp/regimens · binomial · complete · continuous/continuous · none · cross_fitted · iid · - · O68 · point/wald | longitudinal-sdr (1000/2000/2400/4000/4800/8000) · mtp | W N A F H | key | — |
| G24.policy.in_sample | sdr · end_of_study/regimens/static/stochastic · binomial · complete · 3/3 · none · in_sample · iid · - · O62 · point/wald | longitudinal-sdr (1000/2000/2400/4000/4800/8000) · policy | W N A H | key | — |
| G24.policy.cross_fitted | sdr · end_of_study/regimens/static/stochastic · binomial · complete · 3/3 · none · cross_fitted · iid · - · O62 · point/wald | longitudinal-sdr (1000/2000/2400/4000/4800/8000) · policy | W N A F H | key | — |
| G24.msm | sdr · end_of_study/msm/static · binomial · censoring · 2/2 · none · cross_fitted · iid · - · O62 · point/wald | longitudinal-sdr (1000/2000/2400/4000/4800/8000) · msm | W N A F M H | key | — |
| G25 | sdr · end_of_study/regimens/static · binomial · censoring · 2/2 · fixed · cross_fitted · iid · - · O62 · point/wald | longitudinal-sdr (1000/2000/2400/4000/4800/8000) · selection_weighted | W N A F D M H | key | — |
| G26.clusters_200 | sdr · end_of_study/regimens/static · binomial · censoring · 2/2 · none · cross_fitted · clustered · - · O78 · point/wald | longitudinal-sdr (1000/2000/2400/4000/4800/8000) · clusters_200 | W N A F C M H | key | — |
| G26.clusters_20 | sdr · end_of_study/regimens/static · binomial · censoring · 2/2 · none · cross_fitted · t · - · O79 · point/wald_t | longitudinal-sdr (1000/2000/2400/4000/4800/8000) · clusters_20 | W N A F C M H | key | — |
| G33.cross_fitted | ipsi · end_of_study/regimens/tilt · gaussian/bounded · complete · 2/2/2 · none · cross_fitted · iid · - · O77 · band/point/wald band=mammen/logit/normal draws=10000 | longitudinal-incremental (4000/5000/24000/48000/64000/96000) · contrast_x2, mean_x2, per_node, tilt_then_static, nine_tilts | W N A F Y H | key | — |
| G33.in_sample | ipsi · end_of_study/regimens/tilt · gaussian/bounded · complete · 2/2/2 · none · in_sample · iid · - · O77 · point/wald | longitudinal-incremental (4000/5000/24000/48000/64000/96000) · contrast_x2_in_sample | W N A Y H | key | — |
| G33.known | ipsi · end_of_study/regimens/tilt · gaussian/bounded · complete · 2/2/2 · none · cross_fitted · iid · known_treatment@1/known_treatment@2/known_treatment@3 · O77 · point/wald | longitudinal-incremental (4000/5000/24000/48000/64000/96000) · known_x2 | W N A F Y H | key | — |
| G33.two_nodes | ipsi · end_of_study/regimens/tilt · gaussian/bounded · complete · 2/2 · none · cross_fitted · iid · - · O77 · point/wald | longitudinal-incremental (4000/5000/24000/48000/64000/96000) · no_positivity | W N A F Y H | key | — |
| G34.in_sample | ipsi · end_of_study/regimens/tilt · gaussian/bounded · censoring · 2/2/2 · none · in_sample · iid · - · O77 · point/wald | longitudinal-incremental-dropout (8000/48000/80000/96000 · exact 80000) · dropout_folds_1, dropout_contrast_x2_in_sample | W N A M Y H | key | — |
| G34.cross_fitted | ipsi · end_of_study/regimens/tilt · gaussian/bounded · censoring · 2/2/2 · none · cross_fitted · iid · - · O77 · point/wald | longitudinal-incremental-dropout (8000/48000/80000/96000 · exact 80000) · dropout_folds_5, dropout_contrast_x2 | W N A F M Y H | key | — |
| G34.survival.in_sample | ipsi · regimens/survival/tilt · binomial · censoring · 2/2/2 · none · in_sample · iid · - · O77 · point/wald | longitudinal-incremental-dropout (8000/48000/80000/96000 · exact 80000) · survival_folds_1, survival_contrast_x2_h3_in_sample | W N A M H | key | — |
| G34.survival.cross_fitted | ipsi · regimens/survival/tilt · binomial · censoring · 2/2/2 · none · cross_fitted · iid · - · O77 · band/point/wald band=mammen/logit/normal draws=10000 | longitudinal-incremental-dropout (8000/48000/80000/96000 · exact 80000) · survival_folds_5, survival_contrast_x2_h3, survival_grid | W N A F M H | key | — |
| G34.competing | ipsi · competing/regimens/tilt · binomial · censoring · 2/2/2 · none · cross_fitted · iid · - · O77 · point/wald | longitudinal-incremental-dropout (8000/48000/80000/96000) · competing_contrast_x2_h3 | W N A F M H | key | — |
| G34.msm | ipsi · end_of_study/msm/tilt · gaussian/bounded · censoring · 2/2/2 · none · cross_fitted · iid · - · O77 · point/wald | longitudinal-incremental-dropout (8000/48000/80000/96000) · msm_log_delta | W N A F M Y H | key | — |
| G34.weighted | ipsi · end_of_study/regimens/tilt · gaussian/bounded · censoring · 2/2/2 · fixed · cross_fitted · iid · - · O77 · point/wald | longitudinal-incremental-dropout (8000/48000/80000/96000) · weighted_contrast_x0_5 | W N A F D M Y H | key | — |
| G34.clustered | ipsi · end_of_study/regimens/tilt · gaussian/bounded · censoring · 2/2/2 · none · cross_fitted · clustered · - · O80 · point/wald | longitudinal-incremental-dropout (8000/48000/80000/96000 · exact 8000) · mean_x2__cluster_robust | W N A F C M Y H | caption | EFA-102 |
| G38.in_sample | sdr · regimens/repeated/static · binomial · censoring · 2/2/2 · none · in_sample · iid · - · O62 · band/point/wald band=mammen/logit/normal draws=10000 | longitudinal-repeated-sdr (2000/8000/12000/32000 · exact 8000/32000) · interval_calibration, simultaneous_coverage | W N A M H | key | — |
| G38.cross_fitted | sdr · regimens/repeated/static · binomial · censoring · 2/2/2 · none · cross_fitted · iid · - · O62 · point/wald | longitudinal-repeated-sdr (2000/8000/12000/32000 · exact 8000/32000) · interval_calibration | W N A F M H | key | — |
| G38.continuous | sdr · regimens/repeated/static · gaussian/bounded · censoring · 2/2/2 · none · in_sample · iid · - · O62 · point/wald | longitudinal-repeated-sdr (2000/8000/12000/32000 · exact 8000/32000) · interval_calibration | W N A M Y H | key | — |
| G28.d2.gcomp | gcomp · end_of_study/regimens/static/stochastic · binomial · censoring · 2/3 · none · in_sample · iid · - · O62 · point/wald | sequential-baselines (1000/2000/4000/8000 · exact 8000) · d2_ice | W N A M H | key | — |
| G28.d2.ipw.hajek | ipw · end_of_study/regimens/static/stochastic · binomial · censoring · 2/3 · none · in_sample · iid · - · O81 · point/wald | sequential-baselines (1000/2000/4000/8000 · exact 8000) · d2_hajek | W N A M H | key | — |
| G28.d2.ipw.horvitz_thompson | ipw · end_of_study/regimens/static/stochastic · binomial · censoring · 2/3 · none · in_sample · iid · - · O82 · point/wald | sequential-baselines (1000/2000/4000/8000 · exact 8000) · d2_ht | W N A M H | key | — |
| G28.g.gcomp | gcomp · end_of_study/regimens/static · gaussian/bounded · censoring · 2/2/2 · none · in_sample · iid · - · O62 · point/wald | sequential-baselines (1000/2000/4000/8000 · exact 8000) · g_ice | W N A M Y H | key | — |
| G28.g.ipw.hajek | ipw · end_of_study/regimens/static · gaussian/bounded · censoring · 2/2/2 · none · in_sample · iid · - · O81 · point/wald | sequential-baselines (1000/2000/4000/8000 · exact 8000) · g_hajek | W N A M Y H | key | — |
| G28.g.ipw.horvitz_thompson | ipw · end_of_study/regimens/static · gaussian/bounded · censoring · 2/2/2 · none · in_sample · iid · - · O82 · point/wald | sequential-baselines (1000/2000/4000/8000 · exact 8000) · g_ht | W N A M Y H | key | — |
| G29.g1 | parametric_gformula · end_of_study/regimens/rule/static/tilt · binomial · censoring · 2/2/2 · none · in_sample · iid · - · O77 · point/wald score classes pinned | parametric-gformula (2000/4000/8000/32000 · exact 2000/4000/8000) · 10 cells starting interval_calibration/nice_g1_contrast__correctly_specified, inter… | W N A M H | key | — |
| G29.g2_g5 | parametric_gformula · end_of_study/regimens/rule/static/stochastic/tilt · gaussian/unbounded · complete · 2/2/2 · none · in_sample · iid · - · O77 · point/wald score classes pinned | parametric-gformula (2000/4000/8000/32000 · exact 2000/4000/8000/32000) · 18 cells starting interval_calibration/nice_g2_contrast__correctly_specified, inter… | W N A Y H | key | — |
| G29.g3 | parametric_gformula · competing/regimens/static · binomial · censoring · 2/2/2/2 · none · in_sample · iid · - · O62 · point/wald score classes pinned | parametric-gformula (2000/4000/8000/32000 · exact 2000/4000/8000) · 9 cells starting interval_calibration/nice_g3_contrast_h4__correctly_specified, in… | W N A M H | key | — |
| G29.g4 | parametric_gformula · end_of_study/mtp/regimens/rule/static · gaussian/unbounded · complete · continuous/continuous/continuous · none · in_sample · iid · - · O62 · point/wald score classes pinned | parametric-gformula (2000/4000/8000/32000 · exact 2000/4000/8000) · 9 cells starting interval_calibration/nice_g4_contrast__correctly_specified, inter… | W N A Y H | key | — |
| G42.two_nodes | snmm · blips/end_of_study/regimens/static · gaussian/unbounded · complete · 2/2 · none · cross_fitted · iid · - · O83 · point/wald | structural-nested-mean (500/1000/2000/4000/8000/16000 · exact 500/2000/8000), structural-nested-mean-repeated (500/2000/8000 · exact 500/2000/8000) · 60 cells starting interval_calibration/s2_ate_r11__correctly_specified, interval_ca… | W N A F Y H | shifted binary modifier, sparse second decision and assessment prompt | EFA-016, EFA-048, EFA-050 |
| G42.three_nodes | snmm · blips/end_of_study/regimens/static · gaussian/unbounded · complete · 2/2/2 · none · cross_fitted · iid · - · O83 · point/wald | structural-nested-mean (500/1000/2000/4000/8000/16000 · exact 2000) · 6 cells starting interval_calibration/s3_ate_r101__correctly_specified, interval_c… | W N A F Y H | key | — |
| G42.categorical | snmm · blips/end_of_study/regimens/static · gaussian/unbounded · complete · 3/3 · none · cross_fitted · iid · - · O83 · point/wald | structural-nested-mean (500/1000/2000/4000/8000/16000 · exact 1000/2000/4000/16000) · 13 cells starting interval_calibration/k_ate_r12__correctly_specified, interval_cal… | W N A F Y H | key | — |
| G42.dose | snmm · blips/end_of_study/regimens/static · gaussian/unbounded · complete · continuous/continuous · none · cross_fitted · iid · - · O83 · point/wald | structural-nested-mean (500/1000/2000/4000/8000/16000 · exact 500/2000/8000) · 11 cells starting interval_calibration/c_ate_dose_high__correctly_specified, interv… | W N A F Y H | key | — |
| G42.covariate_feature | snmm · blips/end_of_study · gaussian/unbounded · complete · 2/2 · none · cross_fitted · iid · - · O84 · point/wald | structural-nested-mean (500/1000/2000/4000/8000/16000 · exact 2000), structural-nested-mean-repeated (500/2000/8000 · exact 2000) · 8 cells starting interval_calibration/l_blip_a1_l1__correctly_specified, interval_… | W N A F Y H | key | — |
| G42.weighted | snmm · blips/end_of_study/regimens/static · gaussian/unbounded · complete · 2/2 · fixed · cross_fitted · iid · - · O83 · point/wald | structural-nested-mean (500/1000/2000/4000/8000/16000 · exact 2000) · 4 cells starting interval_calibration/s2w_ate_r11__correctly_specified, interval_c… | W N A F D Y H | key | — |
| G42.clustered | snmm · blips/end_of_study/regimens/static · gaussian/unbounded · complete · 2/2 · none · cross_fitted · clustered · - · O85 · point/wald | structural-nested-mean (500/1000/2000/4000/8000/16000 · exact 2000) · 4 cells starting interval_calibration/s2c_ate_r11__correctly_specified, interval_c… | W N A F C Y H | key | — |
| G42.repeated | snmm · blips/end_of_study/regimens/static · gaussian/unbounded · complete · 2/2 · none · cross_fitted/repeated · iid · - · O86 · point/wald | structural-nested-mean-repeated (500/2000/8000 · exact 500/2000/8000) · 125 cells starting interval_calibration/s2_ate_r11__correctly_specified, split_varia… | W A Y H | key | — |
| G42.repeated_covariate_feature | snmm · blips/end_of_study · gaussian/unbounded · complete · 2/2 · none · cross_fitted/repeated · iid · - · O87 · point/wald | structural-nested-mean-repeated (500/2000/8000 · exact 500/2000/8000) · 28 cells starting interval_calibration/l_blip_a1_l1__correctly_specified, split_var… | W A Y H | key | — |
| G35.density | tmle · end_of_study/mtp/regimens · binomial · complete · mixed/mixed · none · in_sample · iid · - · O67 · point/wald | vector-mtp (2000 · exact 2000) · longitudinal_vector_mixed, longitudinal_vector_density__correctly_specified | W N A H | key | — |
| G35.classifier | tmle · end_of_study/mtp/regimens · binomial · complete · mixed/mixed · none · in_sample · iid · - · O88 · point/wald | vector-mtp (2000 · exact 2000) · longitudinal_vector_classifier__correctly_specified | W N A H | key | — |
| G36.density | tmle · end_of_study/mtp/regimens · binomial · complete · mixed · none · in_sample · iid · - · O67 · point/wald | vector-mtp (2000 · exact 2000) · longitudinal_vector_ordered_density__correctly_specified | W N A H | key | — |
| G36.classifier | tmle · end_of_study/mtp/regimens · binomial · complete · mixed · none · in_sample · iid · - · O88 · point/wald | vector-mtp (2000 · exact 2000) · longitudinal_vector_ordered_classifier, longitudinal_vector_ordered_classifier__correctly_specified | W N A H | key | — |
| G39.ltmle.tau2 | tmle · end_of_study/mtp/regimens · binomial · complete · continuous/continuous · none · in_sample · iid · - · O88 · point/wald/wald_policy | mtp-pricing (2000/4000/5000 · exact 2000/5000), mtp-policy-variance (4000/5000/5600/6400/72800/73600/104400) · 5 cells starting pricing_ltmle_tau2, interval_calibration/up_oracle_tau2__correctl… | W N A H | key | — |
| G39.sdr.tau2 | sdr · end_of_study/mtp/regimens · binomial · complete · continuous/continuous · none · in_sample · iid · - · O88 · point/wald/wald_policy | mtp-pricing (2000/4000/5000 · exact 5000), mtp-policy-variance (4000/5000/5600/6400/72800/73600/104400) · 3 cells starting pricing_sdr_tau2, mtp-policy-variance:policy_variance/pricing_sdr… | W N A H | key | — |
| G39.ltmle.tau3 | tmle · end_of_study/mtp/regimens · binomial · complete · continuous/continuous/continuous · none · in_sample · iid · - · O88 · point/wald | mtp-pricing (2000/4000/5000 · exact 2000/5000) · 5 cells starting pricing_ltmle_tau3, interval_calibration/up_oracle_tau3__correctl… | W N A H | key | — |
| G39.sdr.tau3 | sdr · end_of_study/mtp/regimens · binomial · complete · continuous/continuous/continuous · none · in_sample · iid · - · O88 · point/wald | mtp-pricing (2000/4000/5000 · exact 5000) · pricing_sdr_tau3 | W N A H | key | — |
| G39.ltmle.tau3_cross_fitted | tmle · end_of_study/mtp/regimens · binomial · complete · continuous/continuous/continuous · none · cross_fitted · iid · - · O88 · point/wald | mtp-pricing (2000/4000/5000 · exact 2000) · interval_calibration/crossfit_ltmle_learned_classifier_tau3__correctly_specified | W N A F H | key | — |
| G39.sdr.tau3_cross_fitted | sdr · end_of_study/mtp/regimens · binomial · complete · continuous/continuous/continuous · none · cross_fitted · iid · - · O88 · point/wald | mtp-pricing (2000/4000/5000 · exact 2000) · interval_calibration/crossfit_sdr_learned_classifier_tau3__correctly_specified | W N A F H | key | — |
| G39.ltmle.tau3_revenue | tmle · end_of_study/mtp/regimens · gaussian/bounded · complete · continuous/continuous/continuous · none · in_sample · iid · - · O88 · point/wald | mtp-pricing (2000/4000/5000 · exact 2000) · interval_calibration/revenue_learned_classifier_tau3__correctly_specified | W N A Y H | key | — |
| G39.ltmle.tau5 | tmle · end_of_study/mtp/regimens · binomial · complete · continuous/continuous/continuous/continuous/continuous · none · in_sample · iid · - · O88 · point/wald/wald_policy (shortfall wald) | mtp-pricing (2000/4000/5000 · exact 2000/4000/5000), mtp-policy-variance (4000/5000/5600/6400/72800/73600/104400) · 6 cells starting pricing_ltmle_tau5, interval_calibration/up_oracle_tau5__correctl… | W N A H | key | — |
| G39.sdr.tau5 | sdr · end_of_study/mtp/regimens · binomial · complete · continuous/continuous/continuous/continuous/continuous · none · in_sample · iid · - · O88 · point/wald/wald_policy (shortfall wald) | mtp-pricing (2000/4000/5000 · exact 5000), mtp-policy-variance (4000/5000/5600/6400/72800/73600/104400) · 3 cells starting pricing_sdr_tau5, mtp-policy-variance:policy_variance/pricing_sdr… | W N A H | key | — |
| G39.ltmle.tau3_cross_fitted_censored | tmle · end_of_study/mtp/regimens · binomial · censoring · continuous/continuous/continuous · none · cross_fitted · iid · - · O88 · point/wald | mtp-pricing-censored (2400 · exact 2400) · 2 cells starting interval_calibration/censored_crossfit_ltmle_tau3__correctly_spec… | W N A F M H | key | — |
| G39.sdr.tau3_cross_fitted_censored | sdr · end_of_study/mtp/regimens · binomial · censoring · continuous/continuous/continuous · none · cross_fitted · iid · - · O88 · point/wald | mtp-pricing-censored (2400 · exact 2400) · 2 cells starting interval_calibration/censored_crossfit_sdr_tau3__correctly_specif… | W N A F M H | key | — |
| G40.tau2 | tmle · end_of_study/mtp/regimens · binomial · complete · continuous/continuous · none · in_sample · iid · - · O89 · point/wald | mtp-pricing (2000/4000/5000 · exact 2000) · interval_calibration/up_learned_density_tau2__correctly_specified | W N A H | key | — |
| G40.tau3 | tmle · end_of_study/mtp/regimens · binomial · complete · continuous/continuous/continuous · none · in_sample · iid · - · O89 · point/wald | mtp-pricing (2000/4000/5000 · exact 2000) · interval_calibration/up_learned_density_tau3__correctly_specified | W N A H | key | — |
| G40.tau5 | tmle · end_of_study/mtp/regimens · binomial · complete · continuous/continuous/continuous/continuous/continuous · none · in_sample · iid · - · O89 · point/wald | mtp-pricing (2000/4000/5000 · exact 2000) · interval_calibration/up_learned_density_tau5__correctly_specified | W N A H | key | — |
| G41.ltmle | tmle · end_of_study/mtp/regimens · gaussian/bounded · complete · continuous/continuous · none · in_sample · iid · - · O90 · point/wald | mtp-tuning (2000 · exact 2000) · 3 cells starting population_quantile_ltmle, interval_calibration/population_dose_q… | W N A Y H | key | — |
| G41.sdr | sdr · end_of_study/mtp/regimens · gaussian/bounded · complete · continuous/continuous · none · in_sample · iid · - · O90 · point/wald | mtp-tuning (2000 · exact 2000) · population_quantile_sdr | W N A Y H | key | — |
| G41.ltmle_cross_fitted | tmle · end_of_study/mtp/regimens · gaussian/bounded · complete · continuous/continuous · none · cross_fitted · iid · - · O91 · point/wald | mtp-tuning (2000 · exact 2000) · 3 cells starting interval_calibration/population_dose_quantile_crossfit_tau2__corr… | W N A F Y H | key | — |
| G41.ltmle_cross_fitted_classifier | tmle · end_of_study/mtp/regimens · gaussian/bounded · complete · continuous/continuous · none · cross_fitted · iid · - · O92 · point/wald | mtp-tuning (2000 · exact 2000) · interval_calibration/population_dose_quantile_crossfit_classifier_tau2__correctly_specified | W N A F Y H | key | — |
| G41.ltmle_atoms | tmle · end_of_study/mtp/regimens · gaussian/bounded · complete · continuous/continuous · none · in_sample · iid · - · O93 · point/wald | mtp-tuning-extensions (2000 · exact 2000) · 3 cells starting interval_calibration/population_quantile_atoms__correctly_specifi… | W N A Y H | key | — |
| G41.ltmle_cross_fitted_atoms | tmle · end_of_study/mtp/regimens · gaussian/bounded · complete · continuous/continuous · none · cross_fitted · iid · - · O94 · point/wald | mtp-tuning-extensions (2000 · exact 2000) · interval_calibration/fold_average_quantile_atoms__correctly_specified | W N A F Y H | key | — |
| G41.ltmle_cross_fitted_fitted | tmle · end_of_study/mtp/regimens · gaussian/bounded · complete · continuous/continuous · none · cross_fitted · iid · - · O95 · point/wald | mtp-tuning-extensions (2000 · exact 2000) · interval_calibration/fold_average_fitted__correctly_specified | W N A F Y H | key | — |
| G41.ltmle_cross_fitted_stopping | tmle · end_of_study/mtp/regimens · gaussian/bounded · complete · continuous/continuous · none · cross_fitted · iid · - · O96 · point/wald | mtp-tuning-extensions (2000 · exact 2000) · interval_calibration/fold_average_stopping__correctly_specified | W N A F Y H | key | — |
| G41.ltmle_repeated_classifier | tmle · end_of_study/mtp/regimens · gaussian/bounded · complete · continuous/continuous · none · cross_fitted/repeated · iid · - · O92 · point/wald | mtp-tuning-extensions (2000 · exact 2000) · interval_calibration/population_quantile_repeats__correctly_specified | W N A F R Y H | key | — |
| G44.law_d.tmle | tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · none · cross_fitted/repeated · iid · - · O62 · band/point/wald band=mammen/logit/normal draws=10000 | longitudinal-repeated-crossfit (2000/8000/32000/80000 · exact 8000/80000) · interval_calibration, simultaneous_coverage | W N A F R M H | fit correct, direct t helper differs | EFA-046 |
| G44.law_d.sdr | sdr · end_of_study/regimens/static · binomial · censoring · 2/2 · none · cross_fitted/repeated · iid · - · O62 · band/point/wald band=mammen/logit/normal draws=10000 | longitudinal-repeated-crossfit (2000/8000/32000/80000 · exact 8000/80000) · interval_calibration, simultaneous_coverage | W N A F R M H | key | — |
| G44.law_s | tmle · regimens/static/survival · binomial · censoring · 2/2/2 · none · cross_fitted/repeated · iid · - · O62 · band/point/wald band=mammen/logit/normal draws=10000 | longitudinal-repeated-crossfit (2000/8000/32000/80000 · exact 8000/80000) · interval_calibration, simultaneous_coverage | W N A F R M H | key | — |
| G44.law_c | tmle · end_of_study/regimens/static · gaussian/bounded · censoring · 2/2/2 · none · cross_fitted/repeated · clustered · - · O97 · band/point/wald band=mammen/logit/normal draws=10000 | longitudinal-repeated-crossfit (2000/8000/32000/80000 · exact 8000/80000) · interval_calibration, simultaneous_coverage | W N A F R C M Y H | key | — |
| G44.law_m | tmle · end_of_study/msm/static · binomial · censoring · 2/2 · none · cross_fitted/repeated · iid · - · O62 · band/point/wald band=mammen/logit/normal draws=10000 | longitudinal-repeated-crossfit (2000/8000/32000/80000 · exact 8000/80000) · interval_calibration, simultaneous_coverage | W N A F R M H | key | — |
| G44.law_i | ipsi · end_of_study/regimens/tilt · gaussian/bounded · complete · 2/2/2 · none · cross_fitted/repeated · iid · - · O77 · band/point/wald band=mammen/logit/normal draws=10000 | longitudinal-repeated-crossfit (2000/8000/32000/80000 · exact 8000/80000) · ipsi_primary, interval_calibration, simultaneous_coverage | W N A F R Y H | key | — |
| G45.mean_model | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · in_sample · iid · known_censoring@1 · O98 · point/wald | survival-node-bounds (2000/16000 · exact 2000/16000) · interval_calibration, binding_witness, bound_necessity | W N A M H | key | — |
| G45.hazard_model | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · in_sample · iid · known_censoring@1 · O99 · point/wald | survival-node-bounds (2000/16000 · exact 2000) · interval_calibration | W N A M H | key | — |
| G43.cross_fitted | ipsi · end_of_study/regimens/tilt · gaussian/bounded · censoring · 3/3 · none · cross_fitted · iid · - · O100 · point/wald | categorical-incremental (4000/8000/16000 · exact 8000) · longitudinal_dropout_folds_5, longitudinal_dropout_contrast_t_a | W N A F M Y H | key | — |
| G43.complete | ipsi · end_of_study/regimens/tilt · gaussian/bounded · complete · 3/3 · none · cross_fitted · iid · - · O100 · point/wald | categorical-incremental (4000/8000/16000 · exact 8000) · longitudinal_folds_5, longitudinal_contrast_t_a | W N A F Y H | key | — |
| G46.tmle.binary_k3 | tmle · end_of_study/regimens/static/stochastic · binomial · censoring · 2/2/2 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_treatment@1/known_treatment@2/known_treatment@3 · O62 · bootstrap_bca/point/wald restricted bootstrap_bca=end_of_study/regimens/static | long-horizon-ltmle (4000/8000/12000/16000/36000/40000/48000/52000/72000/76000/80000/96000/116000 · exact 4000) · binary_k3 | W N A M H B | key | — |
| G46.tmle.binary_k4 | tmle · end_of_study/regimens/static/stochastic · binomial · censoring · 2/2/2/2 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_censoring@4/known_treatment@1/known_treatment@2/known_treatment@3/known_treatment@4 · O62 · bootstrap_bca/point/wald restricted bootstrap_bca=end_of_study/regimens/static | long-horizon-ltmle (4000/8000/12000/16000/36000/40000/48000/52000/72000/76000/80000/96000/116000 · exact 16000) · binary_k4 | W N A M H B | key | — |
| G46.tmle.binary_k5 | tmle · end_of_study/regimens/static/stochastic · binomial · censoring · 2/2/2/2/2 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_censoring@4/known_censoring@5/known_treatment@1/known_treatment@2/known_treatment@3/known_treatment@4/known_treatment@5 · O62 · band/bootstrap_bca/point/wald band=mammen/logit/normal draws=10000 | long-horizon-ltmle (4000/8000/12000/16000/36000/40000/48000/52000/72000/76000/80000/96000/116000 · exact 76000) · binary_k5 | W N A M H B | key | — |
| G46.tmle.binary_k5_msm | tmle · end_of_study/msm/static · binomial · censoring · 2/2/2/2/2 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_censoring@4/known_censoring@5/known_treatment@1/known_treatment@2/known_treatment@3/known_treatment@4/known_treatment@5 · O62 · point/wald | long-horizon-ltmle (4000/8000/12000/16000/36000/40000/48000/52000/72000/76000/80000/96000/116000 · exact 96000) · binary_k5_msm | W N A M H | key | — |
| G46.tmle.categorical_k3 | tmle · end_of_study/regimens/static/stochastic · binomial · censoring · 3/3/3 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_treatment@1/known_treatment@2/known_treatment@3 · O62 · bootstrap_bca/point/wald restricted bootstrap_bca=end_of_study/regimens/static | long-horizon-categorical-ltmle (4000/8000/12000/16000/24000/28000/32000/44000/48000/52000/56000/60000/64000/72000/80000/92000/96000/108000/112000/116000/124000/128000/296000 · exact 28000) · categorical_k3 | W N A M H B | key | — |
| G46.tmle.categorical_k4 | tmle · end_of_study/regimens/static/stochastic · binomial · censoring · 3/3/3/3 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_censoring@4/known_treatment@1/known_treatment@2/known_treatment@3/known_treatment@4 · O62 · bootstrap_bca/point/wald restricted bootstrap_bca=end_of_study/regimens/static | long-horizon-categorical-ltmle (4000/8000/12000/16000/24000/28000/32000/44000/48000/52000/56000/60000/64000/72000/80000/92000/96000/108000/112000/116000/124000/128000/296000 · exact 108000/124000/128000) · categorical_k4, categorical_k4_high, categorical_k4_static | W N A M H B | key | — |
| G46.tmle.categorical_k5 | tmle · end_of_study/regimens/static/stochastic · binomial · censoring · 3/3/3/3/3 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_censoring@4/known_censoring@5/known_treatment@1/known_treatment@2/known_treatment@3/known_treatment@4/known_treatment@5 · O62 · bootstrap_band/bootstrap_bca/point/wald | long-horizon-categorical-ltmle (4000/8000/12000/16000/24000/28000/32000/44000/48000/52000/56000/60000/64000/72000/80000/92000/96000/108000/112000/116000/124000/128000/296000 · exact 64000/72000/96000/116000/124000) · 5 cells starting categorical_k5, categorical_k5_mix, categorical_k5_static, catego… | W N A M H B | key | — |
| G46.tmle.categorical_k5_crossfit | tmle · end_of_study/regimens/static/stochastic · binomial · censoring · 3/3/3/3/3 · none · cross_fitted · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_censoring@4/known_censoring@5/known_treatment@1/known_treatment@2/known_treatment@3/known_treatment@4/known_treatment@5 · O62 · point/wald | long-horizon-categorical-ltmle (4000/8000/12000/16000/24000/28000/32000/44000/48000/52000/56000/60000/64000/72000/80000/92000/96000/108000/112000/116000/124000/128000/296000 · exact 116000) · categorical_k5_crossfit | W N A F M H | key | — |
| G46.sdr.sdr_binary_k3 | sdr · end_of_study/regimens/static/stochastic · binomial · censoring · 2/2/2 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_treatment@1/known_treatment@2/known_treatment@3 · O62 · bootstrap_bca/point/wald restricted bootstrap_bca=end_of_study/regimens/static | long-horizon-sdr (4000/8000/12000/16000/24000/32000/40000/44000/48000/56000/64000/72000/76000/80000/92000/96000/108000/116000/124000 · exact 4000) · sdr_binary_k3 | W N A M H B | key | — |
| G46.sdr.sdr_binary_k4 | sdr · end_of_study/regimens/static/stochastic · binomial · censoring · 2/2/2/2 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_censoring@4/known_treatment@1/known_treatment@2/known_treatment@3/known_treatment@4 · O62 · bootstrap_bca/point/wald restricted bootstrap_bca=end_of_study/regimens/static | long-horizon-sdr (4000/8000/12000/16000/24000/32000/40000/44000/48000/56000/64000/72000/76000/80000/92000/96000/108000/116000/124000 · exact 16000) · sdr_binary_k4 | W N A M H B | key | — |
| G46.sdr.sdr_binary_k5 | sdr · end_of_study/regimens/static/stochastic · binomial · censoring · 2/2/2/2/2 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_censoring@4/known_censoring@5/known_treatment@1/known_treatment@2/known_treatment@3/known_treatment@4/known_treatment@5 · O62 · bootstrap_bca/point/wald | long-horizon-sdr (4000/8000/12000/16000/24000/32000/40000/44000/48000/56000/64000/72000/76000/80000/92000/96000/108000/116000/124000 · exact 76000) · sdr_binary_k5 | W N A M H B | key | — |
| G46.sdr.sdr_categorical_k5 | sdr · end_of_study/regimens/static/stochastic · binomial · censoring · 3/3/3/3/3 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_censoring@4/known_censoring@5/known_treatment@1/known_treatment@2/known_treatment@3/known_treatment@4/known_treatment@5 · O62 · bootstrap_bca/point/wald | long-horizon-sdr (4000/8000/12000/16000/24000/32000/40000/44000/48000/56000/64000/72000/76000/80000/92000/96000/108000/116000/124000 · exact 44000/64000/72000/76000/96000/116000/124000) · 8 cells starting sdr_categorical_k5, sdr_categorical_k5_mix, sdr_categorical_k5_st… | W N A M H B | key | — |
| G46.sdr.sdr_categorical_k5_crossfit | sdr · end_of_study/regimens/static/stochastic · binomial · censoring · 3/3/3/3/3 · none · cross_fitted · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_censoring@4/known_censoring@5/known_treatment@1/known_treatment@2/known_treatment@3/known_treatment@4/known_treatment@5 · O62 · point/wald | long-horizon-sdr (4000/8000/12000/16000/24000/32000/40000/44000/48000/56000/64000/72000/76000/80000/92000/96000/108000/116000/124000 · exact 116000) · sdr_categorical_k5_crossfit | W N A F M H | key | — |
| G46.sdr.sdr_categorical_k3 | sdr · end_of_study/regimens/static/stochastic · binomial · censoring · 3/3/3 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_treatment@1/known_treatment@2/known_treatment@3 · O62 · point/wald | long-horizon-sdr (4000/8000/12000/16000/24000/32000/40000/44000/48000/56000/64000/72000/76000/80000/92000/96000/108000/116000/124000 · exact 4000) · interval_calibration/categorical_respond_vs_ref__k3__known_mechanism | W N A M H | key | — |
| G46.sdr.sdr_categorical_k4 | sdr · end_of_study/regimens/static/stochastic · binomial · censoring · 3/3/3/3 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_censoring@4/known_treatment@1/known_treatment@2/known_treatment@3/known_treatment@4 · O62 · point/wald | long-horizon-sdr (4000/8000/12000/16000/24000/32000/40000/44000/48000/56000/64000/72000/76000/80000/92000/96000/108000/116000/124000 · exact 4000/12000) · 2 cells starting interval_calibration/categorical_respond_vs_ref__k4__known_mechan… | W N A M H | key | — |
| G46.tmle.categorical_k5_learned | tmle · end_of_study/regimens/static/stochastic · binomial · censoring · 3/3/3/3/3 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_censoring@4/known_censoring@5 · O62 · point | long-horizon-categorical-ltmle (4000/8000/12000/16000/24000/28000/32000/44000/48000/52000/56000/60000/64000/72000/80000/92000/96000/108000/112000/116000/124000/128000/296000 · exact 296000) · categorical_probability_necessity/third_arm__k5__binary_complement | W N M H | negative control citation only | EFA-039 |
| G46.sdr.sdr_categorical_k5_learned | sdr · end_of_study/regimens/static/stochastic · binomial · censoring · 3/3/3/3/3 · none · in_sample · iid · known_censoring@1/known_censoring@2/known_censoring@3/known_censoring@4/known_censoring@5 · O62 · point | long-horizon-sdr (4000/8000/12000/16000/24000/32000/40000/44000/48000/56000/64000/72000/76000/80000/92000/96000/108000/116000/124000 · exact 96000) · categorical_probability_necessity/third_arm__k5__binary_complement | W N M H | negative control citation only | EFA-039 |
| G47 | tmle · end_of_study/learned/regimens · binomial · censoring · 2/2 · none · cross_fitted · iid · - · O62 · point/wald | learned-regimen-ltmle (2000 · exact 2000) · two_node, squared_w1 | W N A F M H | key | — |
| G47.three_node | tmle · end_of_study/learned/regimens · binomial · censoring · 2/2/2 · none · cross_fitted · iid · - · O62 · point/wald | learned-regimen-ltmle-three-node (3200 · exact 3200), learned-regimen-ltmle-three-node-adaptive (3200 · exact 3200) · three_node, squared_w1_three_node, adaptive_three_node | W N A F M H | key | — |
| G48.in_sample | tmle · regimens/static/survival · binomial · censoring/eliminated · 2/2 · none · in_sample · iid · - · O62 · point/wald | eliminated-competing-events (16000 · exact 16000) · ltmle_time_varying, tv_rule_t2, tv_never_t2, ltmle_always_t2 | W N A M H | key | — |
| G48.cross_fitted | tmle · regimens/static/survival · binomial · censoring/eliminated · 2/2 · none · cross_fitted · iid · - · O62 · point/wald | eliminated-competing-events (16000 · exact 16000) · ltmle_time_varying_crossfit | W N A F M H | key | — |
| G48.hazard | tmle · regimens/static/survival · binomial · censoring/eliminated · held/3/3/3 · none · in_sample · iid · - · O72 · point/wald | eliminated-competing-events (16000 · exact 16000) · hazard_held_baseline, hb_a1_t2, hb_a2_t1, hazard_a1_t3 | W N A M H | key | — |
| G49.in_sample | tmle · competing/regimens/separable/static · binomial · censoring · held/3/3/3 · none · in_sample · iid · separable_first_cause_2 · O73 · point/wald | separable-effects (16000 · exact 16000) · in_sample, sep10_relapse_t3, in_sample_sde_relapse_t3 | W N A M H | key | — |
| G49.cross_fitted | tmle · competing/regimens/separable/static · binomial · censoring · held/3/3/3 · none · cross_fitted · iid · separable_first_cause_2 · O73 · point/wald | separable-effects (16000 · exact 16000) · cross_fitted, cross_fitted_sep01_death_t3 | W N A F M H | key | — |
| G50.in_sample | collaborative_tmle/greedy · regimens/static/survival · binomial · censoring · held/2/2 · none · in_sample · iid · - · O101 · point | survival-ctmle (1000/2000 · exact 1000/2000) · or1_qcorrect, or10_qcorrect, or15_qcorrect, s2_or10_qcorrect, s2_or15_qcorrect, or15_qcorrect_n2000 | W S N M H | key | — |
| G50.cross_fitted | collaborative_tmle/greedy · regimens/static/survival · binomial · censoring · held/2/2 · none · cross_fitted · iid · - · O101 · point | survival-ctmle (1000/2000 · exact 1000) · or10_qcorrect_crossfit | W S N F M H | key | — |
| G51.estimated | drtmle/univariate · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · cross_fitted · iid · - · O72 · point/wald | survival-dr-tmle (1000/4000/16000 · exact 1000/4000/16000) · both_1k, both_4k, both_16k, a1_t5, both_rd | W N A F M H | empty guard | EFA-093 |
| G51.declared | drtmle/univariate · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · cross_fitted · iid · known_censoring@2/known_censoring@3/known_censoring@4/known_censoring@5/known_treatment@1 · O72 · point/wald | survival-dr-tmle (1000/4000/16000 · exact 1000/4000/16000) · known_1k, known_4k, known_16k | W N A F M H | key | — |
| G60.survival | tmle · msm/static/survival · binomial · censoring · held/2/2/2/2/2 · none · in_sample · iid · - · O73 · band/point/wald band=mammen/logit/normal draws=10000 | hazard-msm (1000/2000/8000 · exact 2000) · survival | W N A M H | key | — |
| G60.competing | tmle · competing/msm/static · binomial · censoring · held/2/2/2/2 · none · in_sample · iid · - · O73 · point/wald | hazard-msm (1000/2000/8000 · exact 2000) · competing | W N A M H | key | — |
| G61.levels | tmle · mtp/regimens/survival · binomial · censoring · held/6/6/6/6/6 · none · in_sample · iid · - · O73 · band/point/wald band=mammen/logit/normal draws=10000 | hazard-mtp (1000/2000/8000 · exact 2000) · levels | W N A M H | key | — |
| G61.density | tmle · mtp/regimens/survival · binomial · censoring · held/continuous/continuous/continuous/continuous/continuous · none · in_sample · iid · - · O102 · band/point/wald band=mammen/logit/normal draws=10000 | hazard-mtp (1000/2000/8000 · exact 2000) · gaussian_density, untruncated_density | W N A M H | key | — |
| G61.classifier | tmle · mtp/regimens/survival · binomial · censoring · held/continuous/continuous/continuous/continuous/continuous · none · in_sample · iid · - · O103 · point/wald | hazard-mtp (1000/2000/8000 · exact 2000) · gaussian_classifier | W N A M H | key | — |
| G61.cross_fitted | tmle · mtp/regimens/survival · binomial · censoring · held/continuous/continuous/continuous/continuous/continuous · none · cross_fitted · iid · - · O103 · point/wald | hazard-mtp (1000/2000/8000) · gaussian_crossfit | W N A F M H | key | — |
| G61.vector | tmle · mtp/regimens/survival · binomial · censoring · mixed · none · in_sample · iid · - · O103 · point/wald | hazard-mtp (1000/2000/8000 · exact 2000) · vector | W N A M H | key | — |
| G64 | tmle · end_of_study/regimens/static · gaussian/bounded · complete · 2/2 · fixed · cross_fitted · iid · tilted_mechanism · O62 · point/wald | known-mechanism-sample-weights (1000/4000/16000 · exact 4000) · interval_calibration/lw_n4000__correctly_specified, sample_misspecified/lw_n4000 | W N A F D Y H | key | — |
| G67.linearized_in_sample_brr | tmle · end_of_study/regimens/static · binomial · complete · 2/2 · fixed · in_sample · replicate · - · O104 · point/wald_t | replicate-weight-ltmle (2480 · exact 2480) · replicate_variance/L31__linearized_brr | W N A C D H | key | — |
| G67.linearized_in_sample_jkn | tmle · end_of_study/regimens/static · binomial · complete · 2/2 · fixed · in_sample · replicate · - · O105 · point/wald_t | replicate-weight-ltmle (2480 · exact 2480) · replicate_variance/L31__linearized_jkn | W N A C D H | key | — |
| G67.refit_in_sample_brr | tmle · end_of_study/regimens/static · binomial · complete · 2/2 · fixed · in_sample · replicate · - · O106 · point/wald_t | replicate-weight-ltmle (2480 · exact 2480) · replicate_variance/L31__refit_brr | W N A C D H | key | — |
| G67.refit_in_sample_jkn | tmle · end_of_study/regimens/static · binomial · complete · 2/2 · fixed · in_sample · replicate · - · O107 · point/wald_t | replicate-weight-ltmle (2480 · exact 2480) · replicate_variance/L31__refit_jkn | W N A C D H | key | — |
| G62.three_node | tmle · regimens/static/stochastic/survival · binomial · censoring · 2/2/2 · none · in_sample · iid · - · O72 · band/point/wald band=mammen/logit/normal draws=10000 | hazard-multinode (1600/2000/8000) · base_contrast, base_rule, base_policy, base_stay | W N A M H | key | — |
| G62.four_node | tmle · regimens/static/stochastic/survival · binomial · censoring · 2/2/2/2 · none · in_sample · iid · - · O72 · band/point/wald band=mammen/logit/normal draws=10000 | hazard-multinode (1600/2000/8000) · four_contrast, four_policy | W N A M H | key | — |
| G62.msm | tmle · msm/static/survival · binomial · censoring · 2/2/2 · none · in_sample · iid · - · O73 · point/wald | hazard-multinode (1600/2000/8000) · msm_dose, msm_dose_W1 | W N A M H | key | — |
| G63.held.in_sample | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · in_sample · iid · - · O108 · band/point/wald band=mammen/logit/normal draws=10000 | hazard-time-varying (1000/2000/8000) · one_cause_contrast, one_cause_risk | W N A M H | key | — |
| G63.held.competing | tmle · competing/regimens/static · binomial · censoring · held/2/2/2/2 · none · in_sample · iid · - · O108 · band/point/wald band=mammen/logit/normal draws=10000 | hazard-time-varying (1000/2000/8000) · competing_contrast, competing_risk | W N A M H | key | — |
| G63.held.mtp | tmle · mtp/regimens/survival · binomial · censoring · held/3/3/3/3/3 · none · in_sample · iid · - · O108 · point/wald | hazard-time-varying (1000/2000/8000) · three_arm_contrast, three_arm_risk | W N A M H | key | — |
| G63.held.cross_fitted | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · cross_fitted · iid · - · O108 · point/wald | hazard-time-varying (1000/2000/8000) · crossfit_contrast, crossfit_risk | W N A F M H | key | — |
| G63.multinode.in_sample | tmle · regimens/static/stochastic/survival · binomial · censoring · 2/2/2 · none · in_sample · iid · - · O108 · band/point/wald band=mammen/logit/normal draws=10000 | hazard-time-varying-multinode (1000/2000/8000) · multinode_contrast, multinode_rule, multinode_policy, multinode_risk, multinode_curve | W N A M H | key | — |
| G63.multinode.cross_fitted | tmle · regimens/static/stochastic/survival · binomial · censoring · 2/2/2 · none · cross_fitted · iid · - · O108 · point/wald | hazard-time-varying-multinode (1000/2000/8000) · crossfit_contrast, crossfit_policy | W N A F M H | key | — |
| G55.scaled_var.end_of_study | tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · none · in_sample · iid · - · O109 · derived/point/wald | option-stopping-ltmle (2000 · exact 2000) · interval_calibration/l3_sv_newton__widened | W N A M H | key | — |
| G55.scaled_var.survival | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · in_sample · iid · - · O110 · point/wald | option-stopping-ltmle (2000 · exact 2000) · interval_calibration/l4_sv_one_step__widened | W N A M H | key | — |
| G55.sample_size.end_of_study | tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · none · in_sample · iid · - · O111 · derived/point/wald | option-stopping-ltmle (2000 · exact 2000) · interval_calibration/l3_ss_newton__widened | W N A M H | key | — |
| G55.sample_size.survival | tmle · regimens/static/survival · binomial · censoring · held/2/2/2/2/2 · none · in_sample · iid · - · O112 · point/wald | option-stopping-ltmle (2000 · exact 2000) · interval_calibration/l4_ss_one_step__widened | W N A M H | key | — |
| G56.ltmle.in_sample | tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · none · in_sample · iid · - · O113 · point | option-ratio-trim (2000 · exact 2000) · trim_point/ltmle_in_sample | W N M H | key | — |
| G56.ltmle.cross_fitted | tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · none · cross_fitted · iid · - · O113 · point | option-ratio-trim (2000 · exact 2000) · trim_point/ltmle_stacked | W N F M H | key | — |
| G56.sdr.in_sample | sdr · end_of_study/regimens/static · binomial · censoring · 2/2 · none · in_sample · iid · - · O113 · point | option-ratio-trim (2000 · exact 2000) · trim_point/sdr_in_sample | W N M H | key | — |
| G56.sdr.cross_fitted | sdr · end_of_study/regimens/static · binomial · censoring · 2/2 · none · cross_fitted · iid · - · O113 · point | option-ratio-trim (2000 · exact 2000) · trim_point/sdr_stacked | W N F M H | key | — |
| G65.iterative.in_sample | tmle · regimens/static/stochastic/survival · binomial · censoring · held/2/2/2 · none · in_sample · iid · - · O114 · point | option-ratio-trim-hazard (2000 · exact 2000) · hazard_trim_point/iterative_in_sample_always, hazard_trim_point/iterative_in_sample_policy | W N M H | key | — |
| G65.iterative.cross_fitted | tmle · regimens/static/stochastic/survival · binomial · censoring · held/2/2/2 · none · cross_fitted · iid · - · O114 · point | option-ratio-trim-hazard (2000 · exact 2000) · hazard_trim_point/iterative_stacked_always, hazard_trim_point/iterative_stacked_policy | W N F M H | key | — |
| G65.one_step.in_sample | tmle · regimens/static/stochastic/survival · binomial · censoring · held/2/2/2 · none · in_sample · iid · - · O115 · point | option-ratio-trim-hazard (2000 · exact 2000) · hazard_trim_point/one_step_in_sample_always, hazard_trim_point/one_step_in_sample_policy | W N M H | key | — |
| G65.one_step.cross_fitted | tmle · regimens/static/stochastic/survival · binomial · censoring · held/2/2/2 · none · cross_fitted · iid · - · O115 · point | option-ratio-trim-hazard (2000 · exact 2000) · hazard_trim_point/one_step_stacked_always, hazard_trim_point/one_step_stacked_policy | W N F M H | key | — |
| G57 | tmle · end_of_study/regimens/static · binomial · censoring · 2/2/2/2 · none · in_sample · iid · - · O116 · point/wald | option-markov-order (2000 · exact 2000) · 4 cells starting interval_calibration/order1_ey__correctly_specified, interval_cal… | W N A M H | key | — |
| G66.end_of_study.two_nodes | blip_tmle · blip_projection/end_of_study · binomial · censoring · 2/2/2 · none · cross_fitted · iid · - · O117 · point/wald | blip-projection (4000/16000 · exact 4000) · 6 cells starting interval_calibration/a1_1_intercept__p_cf, interval_calibration/a… | W N A F M H | key | — |
| G66.end_of_study.categorical | blip_tmle · blip_projection/end_of_study · binomial · censoring · 2/3/2 · none · cross_fitted · iid · - · O117 · point/wald | blip-projection (4000/16000 · exact 4000) · 9 cells starting interval_calibration/a1_1_intercept__k_cf, interval_calibration/a… | W N A F M H | key | — |
| G66.end_of_study.three_nodes | blip_tmle · blip_projection/end_of_study · binomial · complete · 2/2/2 · none · cross_fitted · iid · - · O118 · point/wald | blip-projection (4000/16000 · exact 4000) · 8 cells starting interval_calibration/a1_1_intercept__s_cf, interval_calibration/a… | W N A F H | key | — |
| G66.pre_node_censoring.three_nodes | blip_tmle · blip_projection/end_of_study · binomial · censoring · 2/2/2 · none · cross_fitted · iid · - · O119 · point/wald | blip-projection (4000/16000 · exact 16000) · 8 cells starting interval_calibration/a1_1_intercept__q_cf, interval_calibration/a… | W N A F M H | key | — |
| G66.pre_node_censoring.two_nodes | blip_tmle · blip_projection/end_of_study · binomial · censoring · 2/2 · none · cross_fitted · iid · - · O120 · point/wald | blip-projection (4000/16000 · exact 4000) · 6 cells starting interval_calibration/a1_1_intercept__n_sl, interval_calibration/a… | W N A F M H | key | — |
| G66.survival | blip_tmle · blip_projection/survival · binomial · censoring · 2/2/2 · none · cross_fitted · iid · - · O117 · point/wald | blip-projection (4000/16000 · exact 16000) · 6 cells starting interval_calibration/a1_1_intercept_t3__v_cf, interval_calibratio… | W N A F M H | key | — |
| RZ04 | riesz_tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · none · cross_fitted · iid · - · O121 · derived/point/wald | riesz-regimen (1000/2000/4000 · exact 1000/2000/4000) · 15 cells starting interval_calibration/A-both_s11_n2000__declared, interval_calibra… | W L N A F M H | key | — |
| RZ05 | riesz_tmle · end_of_study/regimens/static · binomial · censoring · 2/2 · none · cross_fitted · iid · - · O122 · derived/point/wald | riesz-regimen (1000/2000/4000 · exact 1000/2000/4000) · 15 cells starting interval_calibration/D-both_s11_n2000__declared, interval_calibra… | W L N A F M H | key | — |
| G68 | tmle · regimens/static/survival · binomial · censoring · 2/2/2/2/2 · none · cross_fitted · iid · - · O123 · point/wald | deep-ltmle-stack (2000 · exact 2000) · 12 cells starting interval_calibration/risk_always_t3__stacked_initial, interval_ca… | W N A F M H | key | — |

### Exact option profiles

- O1 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O2 `conditional_form=arm_mean, fluctuation=linear, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O3 `cluster_count=200, cluster_size=2.05/2.05, conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O4 `cluster_count=200, cluster_size=2.0/1.0, conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O5 `cluster_count=40, cluster_size=1.0/1.0, conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O6 `cluster_count=10, cluster_size=3.34/3.34, conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O7 `cluster_count=10, cluster_size=1.0/1.0, conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O8 `cluster_count=40, cluster_size=2.61/2.61, conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O9 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, tilt_ratio=2.0, treatment_adjustment=False`
- O10 `conditional_form=arm_mean, density_learner_family=known, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, ratio=density, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O11 `conditional_form=arm_mean, density_bins=40, density_learner=learned, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, ratio=density, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O12 `conditional_form=arm_mean, density_learner_family=known, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, ratio=density, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False, tuned_cap=True`
- O13 `conditional_form=arm_mean, density_learner_family=known, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, ratio=density, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False, tuned_atoms=True, tuned_cap=True`
- O14 `conditional_form=arm_mean, density_bins=320, density_learner=known, fitted_policy=True, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, ratio=density, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O15 `cluster_count=200, cluster_size=1.0/1.0, conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O16 `cluster_count=30, cluster_size=1.0/1.0, conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O17 `cluster_count=200, cluster_size=1.64/1.64, conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O18 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, outcome_learner_family=donsker, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False, treatment_learner_family=donsker`
- O19 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, outcome_learner_family=donsker, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False, treatment_learner_family=known`
- O20 `cluster_count=100, cluster_size=1.0/1.0, conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O21 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, ratio=classifier, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O22 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, ratio=density, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O23 `conditional_form=arm_mean, evaluation=False, fluctuation=logistic, guard=Q/g, iterate=last, outcome_by_arm=False, patience=False, randomized=False, reduced_crossfit=pooled, reduction=univariate, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False, update_order=drtmle`
- O24 `cluster_count=200, cluster_size=2.04/2.04, conditional_form=arm_mean, evaluation=False, fluctuation=logistic, guard=Q/g, iterate=last, outcome_by_arm=False, patience=False, randomized=False, reduced_crossfit=foldwise, reduction=univariate, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False, update_order=drtmle`
- O25 `cluster_count=10, cluster_size=3.34/3.34, conditional_form=arm_mean, evaluation=False, fluctuation=logistic, guard=Q/g, iterate=last, outcome_by_arm=False, patience=False, randomized=False, reduced_crossfit=foldwise, reduction=univariate, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False, update_order=drtmle`
- O26 `conditional_form=arm_mean, evaluation=False, fluctuation=logistic, guard=-, iterate=last, outcome_by_arm=False, patience=False, randomized=False, reduced_crossfit=pooled, reduction=univariate, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False, update_order=drtmle`
- O27 `conditional_form=arm_mean, evaluation=False, fluctuation=logistic, guard=Q, iterate=last, outcome_by_arm=False, patience=False, randomized=False, reduced_crossfit=pooled, reduction=univariate, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False, update_order=drtmle`
- O28 `conditional_form=arm_mean, evaluation=False, fluctuation=logistic, guard=g, iterate=last, outcome_by_arm=False, patience=False, randomized=False, reduced_crossfit=pooled, reduction=univariate, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False, update_order=drtmle`
- O29 `conditional_form=arm_mean, evaluation=False, fluctuation=logistic, guard=Q/g, iterate=last, outcome_by_arm=False, patience=False, randomized=True, reduced_crossfit=pooled, reduction=univariate, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False, update_order=drtmle`
- O30 `conditional_form=arm_mean, evaluation=False, fluctuation=logistic, guard=Q/g, iterate=last, outcome_by_arm=False, patience=False, randomized=False, reduced_crossfit=foldwise, reduction=univariate, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False, update_order=drtmle`
- O31 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, tilt_ratio=4.0, treatment_adjustment=False`
- O32 `conditional_form=arm_mean, fluctuation=logistic, form=targeted, iterate=last, mechanism_learner=known, outcome_by_arm=False, patience=False, reduced_learner=fixed_basis, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O33 `conditional_form=arm_mean, fluctuation=logistic, form=one_step, iterate=last, mechanism_learner=known, outcome_by_arm=False, patience=False, reduced_learner=fixed_basis, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O34 `cluster_count=200, cluster_size=2.08/2.08, conditional_form=arm_mean, fluctuation=logistic, form=targeted, iterate=last, mechanism_learner=known, outcome_by_arm=False, patience=False, reduced_learner=fixed_basis, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O35 `conditional_form=arm_mean, fluctuation=logistic, form=targeted, iterate=last, mechanism_learner=estimated, outcome_by_arm=False, patience=False, reduced_learner=fixed_basis, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O36 `cluster_count=200, cluster_size=2.06/2.06, conditional_form=arm_mean, fluctuation=logistic, form=targeted, iterate=last, mechanism_learner=estimated, outcome_by_arm=False, patience=False, reduced_learner=fixed_basis, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O37 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=True, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O38 `cluster_count=800, cluster_size=1.0/1.0, conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=True, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O39 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=scaled_var, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O40 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=scaled_var, target_weights=False, targeting=one_step, treatment_adjustment=False`
- O41 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=sample_size, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O42 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=sample_size, target_weights=False, targeting=one_step, treatment_adjustment=False`
- O43 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=True, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O44 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=True`
- O45 `conditional_form=known_score, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O46 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=True, patience=False, replicate_type=BRR, replicate_variance=linearized, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O47 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=True, patience=False, replicate_type=Fay, replicate_variance=linearized, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O48 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=True, patience=False, replicate_type=JKn, replicate_variance=linearized, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O49 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=True, patience=False, replicate_type=bootstrap, replicate_variance=linearized, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O50 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=True, patience=False, replicate_type=JK1, replicate_variance=linearized, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O51 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=True, patience=False, replicate_type=BRR, replicate_variance=refit, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O52 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=True, patience=False, replicate_type=Fay, replicate_variance=refit, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O53 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=True, patience=False, replicate_type=JKn, replicate_variance=refit, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O54 `conditional_form=arm_mean, density_learner_family=known, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, ratio=density, sampling=declared, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O55 `conditional_form=arm_mean, density_learner_family=known, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, ratio=density, sampling=fitted, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O56 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, sampling=declared, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O57 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, sampling=fitted, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O58 `conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, prevalence=declared, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O59 `cluster_count=2000, cluster_size=1.0/6.66, conditional_form=arm_mean, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, prevalence=declared, step_bound=none, stopping=relative, target_weights=False, targeting=iterative, treatment_adjustment=False`
- O60 `conditional_form=arm_mean, dictionary=sieve, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, representer=direct, step_bound=none, stopping=relative, submodel=covariate, target_weights=False, targeting=iterative, treatment_adjustment=False, tuning=theorem`
- O61 `conditional_form=arm_mean, dictionary=sieve, fluctuation=logistic, iterate=last, outcome_by_arm=False, patience=False, policy_form=single_covering_piece, representer=direct, step_bound=none, stopping=relative, submodel=covariate, target_weights=False, targeting=iterative, treatment_adjustment=False, tuning=theorem`
- O62 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O63 `cluster_count=100, cluster_size=1.0/1.0, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O64 `cluster_count=60, cluster_size=1.0/1.0, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O65 `cluster_count=20, cluster_size=2.56/2.56, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O66 `cluster_count=20, cluster_size=2.76/2.76, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O67 `density_learner_family=known, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O68 `density_bins=320, density_learner=known, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O69 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, rr_delta=0.25/1.0, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O70 `density_learner_family=known, dose_atoms=True, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O71 `cluster_count=25, cluster_size=1.0/1.0, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O72 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=hazard, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O73 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=hazard, targeting=one_step, tuned_atoms=False, tuned_cap=False`
- O74 `cluster_count=25, cluster_size=1.0/1.0, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=hazard, targeting=one_step, tuned_atoms=False, tuned_cap=False`
- O75 `cluster_count=25, cluster_size=1.0/1.0, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=hazard, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O76 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=True, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O77 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tilt_ratio=2.0, tuned_atoms=False, tuned_cap=False`
- O78 `cluster_count=200, cluster_size=1.0/1.0, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O79 `cluster_count=20, cluster_size=1.0/1.0, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O80 `cluster_count=800, cluster_size=1.0/1.0, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tilt_ratio=2.0, tuned_atoms=False, tuned_cap=False`
- O81 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=hajek, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O82 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=horvitz_thompson, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O83 `covariate_features=False`
- O84 `covariate_features=True`
- O85 `cluster_count=200, cluster_size=1.0/1.0, covariate_features=False`
- O86 `covariate_features=False, outer_folds=2, repeats=11, split_source=drawn, units=500`
- O87 `covariate_features=True, outer_folds=2, repeats=11, split_source=drawn, units=500`
- O88 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=classifier, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O89 `density_learner_family=donsker, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O90 `density_learner_family=known, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=True`
- O91 `density_bins=320, density_learner=known, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=True`
- O92 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=classifier, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=True`
- O93 `density_learner_family=known, dose_atoms=True, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=True, tuned_cap=True`
- O94 `density_bins=320, density_learner=known, dose_atoms=True, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=True, tuned_cap=True`
- O95 `density_bins=320, density_learner=known, dose_atoms=False, fitted_policy=True, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O96 `density_bins=320, density_learner=known, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=search, stopping=sample_size, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=True`
- O97 `cluster_count=800, cluster_size=1.0/1.0, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O98 `dose_atoms=False, fitted_policy=False, hazard_pooling=pooled, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=True, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O99 `dose_atoms=False, fitted_policy=False, hazard_pooling=pooled, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=True, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=hazard, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O100 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tilt_ratio=4.0, tuned_atoms=False, tuned_cap=False`
- O101 `dose_atoms=False, fitted_policy=False, hazard_pooling=pooled, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=hazard, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O102 `density_learner_family=donsker, dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=hazard, targeting=one_step, tuned_atoms=False, tuned_cap=False`
- O103 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=classifier, ratio_trim=False, step_bound=none, stopping=relative, survival_model=hazard, targeting=one_step, tuned_atoms=False, tuned_cap=False`
- O104 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, replicate_type=BRR, replicate_variance=linearized, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O105 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, replicate_type=JKn, replicate_variance=linearized, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O106 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, replicate_type=BRR, replicate_variance=refit, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O107 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, replicate_type=JKn, replicate_variance=refit, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O108 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=True, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=hazard, targeting=one_step, tuned_atoms=False, tuned_cap=False`
- O109 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=scaled_var, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O110 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=scaled_var, survival_model=hazard, targeting=one_step, tuned_atoms=False, tuned_cap=False`
- O111 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=sample_size, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O112 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=sample_size, survival_model=hazard, targeting=one_step, tuned_atoms=False, tuned_cap=False`
- O113 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=True, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O114 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=True, step_bound=none, stopping=relative, survival_model=hazard, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O115 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=True, step_bound=none, stopping=relative, survival_model=hazard, targeting=one_step, tuned_atoms=False, tuned_cap=False`
- O116 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=True, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O117 `covariate_features=True, markov_order=False, nodes=1/2, pre_node_censoring=False`
- O118 `covariate_features=True, markov_order=False, nodes=1/2/3, pre_node_censoring=False`
- O119 `covariate_features=True, markov_order=False, nodes=1/2/3, pre_node_censoring=True`
- O120 `covariate_features=True, markov_order=False, nodes=1/2, pre_node_censoring=True`
- O121 `dictionary=none, dose_atoms=False, fitted_policy=False, fluctuation=logistic, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, representer=analytic, step_bound=none, stopping=relative, submodel=covariate, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`
- O122 `dictionary=sieve, dose_atoms=False, fitted_policy=False, fluctuation=logistic, hazard_pooling=node, isotonic=False, iterate=last, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, representer=direct, step_bound=none, stopping=relative, submodel=covariate, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False, tuning=theorem`
- O123 `dose_atoms=False, fitted_policy=False, hazard_pooling=node, isotonic=False, iterate=last, joint_initial=stack, joint_learner=deep_ltmle, later_covariates=False, markov_order=False, node_bounds=False, normalization=None, ratio=density, ratio_trim=False, step_bound=none, stopping=relative, survival_model=iterated_mean, targeting=iterative, tuned_atoms=False, tuned_cap=False`

## Journey reports

The [five additional journey checks](external-follow-up-audit/C-journey-results.md) covered 49 attempted calls with ten expected refusals. All measured live and restored values agreed. Of 77 numerical controls intended to expose a mismatch, 76 did. Each five-customer action sequence read identically in reverse, so that control could not test order. An adjacent swap would change six stored actions, an observation made after the test. EFA-098–100 describe three reporting issues.

### B1. Hospital outcomes

At the requested 200,000 patients and 150 covariates, including a 40-level code, the [two full-size weighted clustered fits](external-follow-up-audit/runs/B1/full.txt) gave ATE 0.01345 [0.0112, 0.0157] and risk ratio 1.630 [1.508, 1.761], against 0.012 and 1.545. Both read experimental, capped no observations and left the frame unchanged. The [wide replay](external-follow-up-audit/runs/B1-1/) reproduced both point estimates to six decimal places and both experimental labels. The [36,012 patients at low-treatment hospitals](external-follow-up-audit/runs/B1-1/ate.txt#L3) received treatment 4.13% of the time, versus 49.99% elsewhere. The [wide adjustment](external-follow-up-audit/probes/B1/hospital_diagnostics.py#L44-L63) omitted the indicator for these hospitals. Zero capping gives no assurance of overlap within hospitals. The smaller adjustment included the indicator.

Balance used all 200,000 rows. The treated z mean matched the independent weighted calculation (0.00328423), differing from the unweighted (0.00337717) and observed-only (−0.04154145) controls. Forest notes carried the label, zero tilt recovered each estimate exactly, and both tables, summaries and mechanism lists survived reloading. The ATE benchmark ran and RR refused it by name. Each default plan forecast 60 refits and at most 180 learner fits. The full-cohort [ATE](external-follow-up-audit/runs/evidence/hospital-ate.jsonl) and [risk ratio](external-follow-up-audit/runs/evidence/hospital-rr.jsonl) calls both produced 20 placebo, 20 random-common-cause and 20 subset draws with no failures in about 195 seconds per target. The count control caught a removed draw. Both frames stayed unchanged. All verdicts were descriptive. These calls do not establish calibration or rule out unmeasured confounding. At 5,000 patients, 120 unequal hospitals (22 effective), 12 adjustment variables including a 40-level code and sampling weights, 4,249 outcomes were observed. The ATE was 0.0123 [−0.0008, 0.0255] against 0.012. The risk ratio was 1.64 [1.00, 2.68] against 1.545. Both read experimental through the forest notes. Support reported no capping and balance ran. The z benchmark ran on the ATE and appropriately refused the ratio. Three draws exercised the default refutation set, with the ratio named explicitly after deferral. The table and summary round-tripped. A reader should keep both results qualified, especially given few effective hospitals. EFA-003 matters if labels are text.

[Probe files](external-follow-up-audit/probes/B1/). [Observed output](external-follow-up-audit/runs/B1/).

### B2. Marketing uplift

At 2,000 customers and 20 covariates, a t(3) disturbance prompted the documented refusal without known bounds. For a second law with that disturbance capped symmetrically at 20, CatBoost (12 iterations, depth 4, one thread) gave 0.435 and 0.830 against 0.4 and 0.8. The forest plot marked the fit experimental. The EP learner and gain curve required an explicit arm pair, then ran for 2 versus 0. The fold-evaluated rule value was 0.864. The external score’s AUTOC was 0.973. The two exposure indicators ask one-vs-rest questions and ranking warned about overlap. The original estimate survived serialization. A reader should distinguish ranking from the original arm contrasts. The [native three-arm journey](external-follow-up-audit/B2-continuation.md) found a policy gain of 0.0732 [−0.1099, 0.2581] over always sending offer 2. It leaves that deployment decision unresolved. Reordering the candidate list changes both estimates and adjusted p-values (EFA-017).

At [100,000 customers and 300 features](external-follow-up-audit/B2-wide-results.md), all five stages finished using CatBoost with 500 iterations and depth six. The direct and native ranking estimates agreed at 0.40858 and 0.79906 against planted effects of 0.4 and 0.8. Both direct estimates were experimental. The assessment flagged four findings about the nuisance models. The saved summary lacks the detailed report needed to interpret them. The EP curve aligned to the requested arm pair and correctly refused an interval. All 32 planned learner fits ran. The 60 full-data and 61 sampled refits were previews only.

At [300,000 × 300](external-follow-up-audit/B2-wide-300k-results.md), all 32 planned fits finished. Stage wall times ranged from 171 to 307 seconds and the largest sampled process-tree peak was 3.71 GiB. The arm estimates were 0.400053 and 0.795037. The experimental rule estimate was 0.979300. Four nuisance flags remain unresolved. These single samples do not measure coverage.

**Disregard the gain curve uncertainty from the small walkthrough and the 10k, 100k and 300k runs.** The [audit reused a random seed](external-follow-up-audit/reviews/B2-gain-challenge.md), so the first half-sample selected the lowest scores. This compromises the reported curve tests, standard errors and bands. It does not establish a library defect. Keep point estimates and resource observations. [Separate random streams](external-follow-up-audit/briefs/B2-streams.md) apply only to unstarted stages.

At [one million customers and 300 features](external-follow-up-audit/B2-wide-1M-results.md), all 32 planned learner fits finished. Direct and ranked arm contrasts matched before rounding to 0.399346 and 0.803396. The largest process-tree peak was 10.79 GiB. This law clipped 243 disturbances at ±20. The gain and rule results remain experimental. I would withhold a deployment decision. Four nuisance flags still lack a detailed record. The new sampling controls passed. The joint band at the top fifth ended at 1.599535 against a population value of 1.6. The AUTOC interval ended at 0.999217 against 1. These misses on one sample cannot establish undercoverage. The forecast for sampled refutation including setup and reserve was 3,535 seconds, above the 3,450-second gate. The largest eligible reference had 300,000 rows.

The [sampled refutation](external-follow-up-audit/B2-wide-refute-results.md) completed all 248 learner fits, including the original four. It used 2,000 customers for a fresh baseline and 20 draws each for shuffled treatment, added noise and subsampling. All 20 added-noise estimates were below the sample baseline of 0.672178 (mean 0.614). The sampling warning correctly separated this baseline from the full reference estimate of 0.795037. The three tests gave descriptive results only. No full-data refutation verdict follows.

[Probe files](external-follow-up-audit/probes/B2/). [Observed output](external-follow-up-audit/runs/B2/).

### B3. Trial with external controls

The synthetic trial had 200 randomized patients and 2,000 external controls with an additive half-unit outcome shift. The known effect was 0.75. The trial-only estimate rounded to 0.69 [0.40, 0.98], compared with 0.6485 [0.36, 0.94] after borrowing. Both were experimental. The support report counted the groups correctly and overlap notes distinguished initial and updated probabilities. Refutation and sensitivity named why a selected projection precludes the requested analyses. Summary and table survived serialization. A careful reader can hedge the effect correctly if they heed the projection caveat. EFA-008 undermines that caution. The selective-enrollment exception is easy to miss when following the trial evidence links (EFA-015). The S6 outcome learner description also conflicts with the rerun configuration (EFA-018).

[Probe files](external-follow-up-audit/probes/B3/). [Observed output](external-follow-up-audit/runs/B3/).

### B4. Treatment over time

The [50,000-person analysis](external-follow-up-audit/runs/B4/visits-50000.txt) used six decisions, evolving covariates, dropout and terminal death scored as failure. The static and dynamic contrasts were 0.1656 and 0.0828 by construction. LTMLE gave 0.1838 and 0.0904. SDR gave 0.1834 and 0.0912. Both marked inference experimental and withheld intervals after cumulative truncation. The MSM slope was 0.0305 against 0.0276 per visit. A 1 KiB budget refused before fitting. Both tables and summaries round-tripped. After the multi-target refutation requested an explicit contrast, the [named placebo](external-follow-up-audit/runs/B4/named.txt) on the 2,500-person pilot ran with two draws and warned about truncation and sparse influence. That pilot had LTMLE estimates 0.0028 and −0.169. One draw at each size establishes neither bias nor precision. A reader should withhold a directional claim from these fits.

A [separate absorbing panel](external-follow-up-audit/runs/B4/absorbing-50000.txt) recorded 15,041 deaths and 9,086 losses. The last decision used the expected 28,886 patients. The future-treatment check returned 0.00663 for the independent control and 1.16151 with a shared cause. The history copy refused. The absorbing panel’s MSM slope of −0.156546 and diagnostic SE of 0.015831 agree with the underlying contrast. The experimental MSM interval and withheld static interval follow the [documented distinction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L161-L169). Two-draw placebo, subset and noise checks exercise the routes without estimating their operating characteristics.

[Probe files](external-follow-up-audit/probes/B4/). [Observed output](external-follow-up-audit/runs/B4/).

### B5. Time to event

At [100,000 patients](external-follow-up-audit/runs/B5/ties-100000.txt), with four tied event times, two competing causes and administrative censoring, continuous time gave a four-period relapse risk ratio of 0.6853 against 0.6992. The restricted-mean differences were 0.4483 in continuous time and 0.4490 on the discrete grid. The truth is 0.45225 from summing 0.85^k − 0.75^k for k=0 through 3. The 1,800-person pilot had given 0.6617, 0.5427 and 0.5451 respectively. Continuous plot notes distinguished supported inference at time 2 from experimental inference at 4 and an experimental band. Two placebo draws were descriptive only. The discrete contrast fit reported no arm risks and requested a cause for plotting. Summary and table round trips matched for both designs. A careful reader could hedge the effect, but the E-value guidance led to an impossible selection (EFA-009). On a separate 2,000-person check, the first time inherited the second risk and interval. In a [default cross-fitted example](external-follow-up-audit/B5-continuation.md), moving the next event from ten seconds to one second after day 14 changed the reported day-14 difference from −0.040607 to +0.079973. Both intervals excluded zero. A reader could confidently draw the wrong conclusion (EFA-014).

[Probe files](external-follow-up-audit/probes/B5/). [Observed output](external-follow-up-audit/runs/B5/).

### B6. Dose and mediation

For 1,250 independent uniform doses with mean response 0.6 times dose, the bounded-outcome fit reported 0.1107 for the capped shift and six curve rows for three doses and two bandwidths. The plot identified experimental point estimates. A [separate replay](external-follow-up-audit/B6-review.md) found that the notes can omit an experimental band warning even when the points are supported. The table carried both pointwise and simultaneous limits. Save/load comparisons matched. The unbounded pilot had correctly requested known bounds. The bounded law used independent uniform disturbances and known limits from the design. A reader should stop at the mediation refusal, despite its suggested next step (EFA-010).

On [800 records with a separate randomized program](external-follow-up-audit/runs/seams/dose.jsonl), the dose shift gave 0.023887 against 0.02275. The binary program’s direct and indirect effects were 0.041212 and 0.101079 against 0.14 and 0.084. They summed to the reported 0.142291. Both exposures were on the same records. The program answers a different question from mediation of the continuous dose. One realization cannot establish bias.

[Probe files](external-follow-up-audit/probes/B6/). [Observed output](external-follow-up-audit/runs/B6/).

## Regression of earlier fixes

**116 earlier IDs are inventoried.** See the [final reconciliation](external-follow-up-audit/reviews/R-final-limits.md) for 72 fixed or sampling checks and 44 resource checks, including unmeasured variants. The [original planning inventory](external-follow-up-audit/reviews/R-closure-matrix.md) separates earlier test coverage, direct evidence and outstanding replays. The original [header inventory](external-follow-up-audit/probes/R/inventory.py) counted 33 blockers and 82 majors. The 686 targeted pytest passes in the first index map to 85 of those 115 IDs. The other 30 have no completed test in that index. These counts remain unchanged. The [X148-F7 update](library-audit-2026-12-06/findings/X148-F7.md#L11-L14) raises the clustered component to major after a minor heading. Include that additional ID once in the audit scope. Its [review](https://github.com/esbraun/cleverly-beta-plans/blob/3fc1353fc3cf4f8e45a870898e4ce3a24f758929/rows/X148/fixes/F7/review-1.md) identifies a scratch probe. Only a reconstruction is available.

The earlier findings directory contains 290 numbered reports plus a bibliography and README. [X150-F5](library-audit-2026-12-06/findings/X150-F5.md) points to the confirmation under X151-F1. Counting that alarm separately would duplicate it.

R uses the original finding ID as the unit of accounting. [First batch](external-follow-up-audit/runs/R/witnesses.tsv), [continuation](external-follow-up-audit/runs/R/remaining.tsv), [additional cases](external-follow-up-audit/runs/R/focused.tsv) and [final selections](external-follow-up-audit/runs/R/tail.tsv) list the exact test selectors and outcomes. Each result can concern more than one ID. File-level associations include neighboring cases and measure test activity only. They do not establish that the historical scripts ran or all variants passed.

From the plans root, use `python -B external-review/external-follow-up-audit/probes/R/replay.py ../efa-src`, then `--remaining` for the part after the continuous MSM file, and `python -B external-review/external-follow-up-audit/probes/R/focused.py ../efa-src` for the additional cases. The first batch stopped after the row-constant memory case in the continuous MSM tests. The continuation limits repeated parameter grids to two cases per test, the focused selection to one. The continuation stopped after the observed-law tests, with no result for the following g-formula cases. The command `python -B external-review/external-follow-up-audit/probes/R/tail.py ../efa-src` selects up to four distinct scenarios per later file plus reordering and narrow-bound witnesses. See the TSV records for exactly which cases completed. No registered study was rerun. In particular X151-F5/F18 have a different mechanism from EFA-001. The separate unused-column finding EFA-011 extends a prior **minor**, X147-F5, outside this table.

Run `python -B external-review/external-follow-up-audit/probes/R/variants.py` for two independent coding checks. [The signed direct effects](external-follow-up-audit/runs/R/variants.txt) were 0.3982 and −0.4072, exactly invariant at offsets 0, 1 and 10. Weighting by a baseline covariate preserved that invariance at 0.3914 and −0.4109. Swapping the held level changes sign in every case. A modifier named for a pair or triple interaction was refused. Changing the separator to a period allowed the noncolliding case. The [R continuation](external-follow-up-audit/R-continuation.md) records additional single-sample checks separately from the TSV counts. Its [Linux transcript](external-follow-up-audit/runs/seams/routes.jsonl) covers 15 comparisons. The [B2 continuation](external-follow-up-audit/B2-continuation.md) extends X160-F1, a prior minor outside the regression denominator, with EFA-017.

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X146-F1 | [Reconstruction](external-follow-up-audit/R-primary-results.md) and [archived inputs](external-follow-up-audit/R-recovered-data-results.md) refused names cleanly | Six reconstructed index controls worked. Archived clustered index case with text reference crashed. Plain and weighted passed | EFA-003 |
| X146-F2 | [Reconstruction](external-follow-up-audit/R-primary-results.md) and [recovered checks](external-follow-up-audit/R-recovered-data-results.md). Numeric 1/2 coding retained the class order, weights, loss and predictions. | 1/3 and 0/2 also agreed. Swapping columns changed probabilities by up to .967. Text labels refused. | — |
| X146-F3 | [Reconstruction](external-follow-up-audit/R-primary-results.md) and [recovered checks](external-follow-up-audit/R-recovered-data-results.md). A single NaN and 1% contamination each gave a column-specific DataError for GLM and screening. | Infinity was rejected and clean controls returned masks. | — |
| X146-F8 | [Reconstruction](external-follow-up-audit/R-primary-results.md) and [recovered checks](external-follow-up-audit/R-recovered-data-results.md). The estimated high-atom mass for the ensemble was .733247 versus .73325 observed, with positive high-atom correlation and negative low-atom correlation. | Alternate high atom, regression reference and public shift fits retained correct column order or finite estimates as applicable. | — |
| X146-F9 | [Reconstruction](external-follow-up-audit/R-primary-results.md) and [recovered checks](external-follow-up-audit/R-recovered-data-results.md). The direct lookup retained all classes. Reconstructed default and explicit classification returned identical regimen means with a zero-weight third level. The original learner task stayed unset. | Positive third-level weights retained agreement. Complementing Y reversed the ATE from .009732 to −.009732. | — |
| X147-F1 | [Reconstruction](external-follow-up-audit/R-primary-results.md) and [recovered checks](external-follow-up-audit/R-recovered-data-results.md). W1 and its twin K gave .079240. Removing both gave .371503. | With W2, the corresponding numbers were .078875 and .371010. | — |
| X147-F2 | [Reconstruction](external-follow-up-audit/R-primary-results.md) and [recovered checks](external-follow-up-audit/R-recovered-data-results.md). Automatic and explicitly selected targets agreed for RR (1.18030), OR (1.45857) and the two arm means. | Each single-arm request agreed separately. A mismatched ATE selection was refused in planning and fitting. | — |
| X147-F3 | [Reconstruction](external-follow-up-audit/R-primary-results.md) and [recovered checks](external-follow-up-audit/R-recovered-data-results.md). Both clean ID types recognized 200 clusters. Missing 20 or 600 IDs triggered the corresponding error count. | Nullable integers, arrays and the longitudinal container refused missing IDs. | — |
| X148-F7 | [Four-fold reconstruction](external-follow-up-audit/reviews/X148-fold-challenge.md) matched all corrected variances and the arm difference. Original scratch p4 unavailable | Five folds also matched. Global centering failed both controls. The first audit calculation omitted leverage scaling | — |
| X149-F1 | [Archive](external-follow-up-audit/R-recovered-data-results.md) refused absent codes. Correct codes matched the fitted 2.339945 | Duplicate-family helper 2.253430 despite valid codes. G44 t label differs from fitted result | EFA-045, EFA-046 |
| X150-F8 | [Cold pilot](external-follow-up-audit/R-res-early-parallel.md) 10k × 100 CatBoost 1 vs 4 jobs, 20 fits each | Same estimate rows. Larger memory comparison and active thread ceiling open | — |
| X151-F1 | 90% giant withheld SE and CI in 600/600 fits | 70% giant withheld all 600, equal groups issued all 1,000 as experimental | — |
| X151-F2 | [Both swaps refuse](external-follow-up-audit/R-historical-a-results.md) | All 20 mismatches refused. Incorrect Fay explanation | EFA-117 |
| X151-F4 | Clustered pooled coverage .9525, no alarm | Without ID pooled .9036, alarm. Supported subset did not alarm | — |
| X151-F5 | Known open, 1435/1485 supported ATE, no alarm. One supported interval per arm, insufficient | Dropping IDs or increasing k to 30 gave no supported alarm | — |
| X151-F6 | At 40 clusters EY0 covered 1767/1831, no alarm. [Fixed 20-of-40 ATT](external-follow-up-audit/R-F6-results.md) reproduced the historical SE excess | Conditional assignment checked separately. At 100 only 45 supported EY0 intervals, insufficient | EFA-106 (documentation) |
| X151-F11 | Kept and discarded psi and SE matched in all four designs | Second seed, estimated sampling, in-sample case control and 16 PSUs preserved results | — |
| X151-F12 | User weights removed the two-phase row | Rescaling and both splitting choices distinguished variable weights from constant controls | — |
| X151-F15 | Supported count [24,32) covered 567/607, no alarm | All supported 650/697. At k=15, 1235/1306. No calibration clearance | — |
| X151-F16 | Known limit, supported ATT 2229/2400, clear alarm | 3755/4000 at b=.015 triggered 4R. Independent 14995/16000 confirmed | — |
| X151-F17 | No alarm, supported ATE 610/635 and EY1 607/635 among 35,000 attempts | At .02, [mix30](external-follow-up-audit/R-primary-results.md#main-comparisons-beyond-att) ATE 1161/1230 and EY1 1155/1230, neither alarmed. Rare20 descriptive only | — |
| X151-F18 | Known limit, supported ATE 1376/1498 and EY1 1368/1498, both alarmed | Without IDs 1384/1497 and 1382/1497, both alarmed. True propensity pooled 950 and 957 per 1000, no alarm | — |
| X152-F1 | Zero planned and observed learner fits for the complete sample mean | Unequal weights, both splitting choices returned the direct weighted mean | — |
| X152-F2 | Missing-outcome original matched the raw level on 1/2 | 4/7, reversed strings and earlier weighted cases preserved matching. Small numerical changes with reversed order | — |
| X152-F4 | All six empty-arm requests refused | Zero-weight respondents and one empty stratum refused | — |
| X153-F1 | [Cold pilots](external-follow-up-audit/R-res-early-pilots.md) Ordered and greedy paths at 5k × 20 held 21 entries each, with and without cross-fitting. Larger sizes open | [Disabling eviction](external-follow-up-audit/R-scale-pilot-results.md) restored 211 with identical estimate and counts | — |
| X153-F2 | [Seed-1 pair](external-follow-up-audit/R-search-results.md) Greedy warned before the first learner, 1,579,750 search fits | Ordered stayed below the threshold, 8,875 search fits. Guide miscounts levels | EFA-047 |
| X153-F8 | [Cold pilots](external-follow-up-audit/R-res-early-pilots.md) No targeted fit or submodel retained at 5k × 20 | Cache and path share backing arrays in all four. Larger attribution open | — |
| X154-F1 | [Pilot](external-follow-up-audit/R-scale-pilot-results.md) The 10k x 100 selection refused before a learner at 601.7 GiB predicted | [Integer codes](external-follow-up-audit/R-res-early-fixed-results.md) cut 127,082 bias columns to 10,898. First learner reached, then deliberate stop | — |
| X154-F2 | [1k × 20 cold](external-follow-up-audit/R-solver-cold-results.md) Categorical fit took 32.64 s, no timeout. | Codes 13.78 s. Both made 75 learner fits, with shorter selected paths. | EFA-109 |
| X154-F6 | [Archived source with reconstructed integer transformation refused](external-follow-up-audit/R-recovered-effects-results.md) before learner calls | Pipeline and continuous variant refused. Regressor made 30 fits | — |
| X155-F1 | [Pilot](external-follow-up-audit/R-scale-pilot-results.md) Plan and fit refused 1,073,741,825 columns | Contrast also refused. [Narrow mean and contrast](external-follow-up-audit/R-res-early-fixed-results.md) both planned and fitted | — |
| X155-F2 | [Pilot](external-follow-up-audit/R-scale-pilot-results.md) Both refused the declared 5,764,802-column tensor | Same refusal within a sieve. [Two-factor controls](external-follow-up-audit/R-res-early-fixed-results.md) fitted both ways | — |
| X155-F4 | Regimen tuning variants demoted. Both default point controls experimental, point comparison inconclusive | No false support seen. Separate sieve and count explanation defects | EFA-118, EFA-119 |
| X155-F5 | [Light pilot](external-follow-up-audit/R-res-early-light.md) At 10k × 100 the declared Riesz bases retained no joint category tuples | Codes and categories both checked. Larger replay open. Continuous storage differs from the historical issue | EFA-113, EFA-114 |
| X156-F1 | Single shift refused with both references | Single scale policy refused. Two shifts fitted | — |
| X156-F6 | Classifier refused bounded continuous outcome in all five cases | Pipeline refused too. Binary controls fitted | — |
| X156-F8 | [All three non-shifts lost support](external-follow-up-audit/R-historical-a-results.md) in the 28-call grid | All 18 supplemental controls experimental. Cap 1.5 supported silently. −0.5 and +3 retain support with extrapolation warnings | EFA-033 |
| X157-F1 | [One intervention refused](external-follow-up-audit/R-odds-results.md) at construction | Also refused with horizon. Both suggested alternatives fitted | — |
| X157-F2 | Column labels restored positional psi and SE | Three arms also matched. Reversed arrays changed both, bad labels refused | — |
| X157-F3 | Both overlaps demoted the out-of-range grid on repetition zero | Six supported means at endpoints. All 26 mean labels in out-of-range fits experimental. No coverage replay | — |
| X157-F6 | [Cold pilot](external-follow-up-audit/R-res-early-parallel.md) 10k × 100 serial, two and three tilts | 300 and 350 calls respectively. Larger growth unmeasured | — |
| X157-F7 | [Cold pilot](external-follow-up-audit/R-res-early-parallel.md) 10k four jobs, default, 15 and 30 GB budgets | Same forecast and estimates. 100k boundary open | EFA-112 |
| X157-F10 | 0.25 and 0.5 matched, 2 experimental | No for 0.249 and 1.001 | — |
| X158-F1 | [p10_labels](external-follow-up-audit/runs/R-policy/dosemsm.jsonl) found both in-sample stratified links supported. The original absence of calibration cells is resolved. | Six other combinations were experimental. The disclosed calibration learner differs from p10’s five-bin logistic hazard. No coverage inference from this replay. | — |
| [X158-F2](external-follow-up-audit/R-dose-F2-results.md) | No recurrence on 113 historical and 560 fresh attempts. Historical ratios sensitive to individual draws | No discrepancy above 0.01 SE on 140 paired draws per variant. All intervals experimental | — |
| [X158-F6](external-follow-up-audit/R-dose-F6-results.md) | Earlier repair improved coverage. At dose 0.1 and bandwidth 1, 14,925/16,000 covered with uniform overlap. Original targeting cause unestablished. | Second fresh point 15,041/16,000. [Public replay](external-follow-up-audit/reviews/X158-witness-results.md) confirmed 204 pairs. a2 and a4 lack uniform overlap. | EFA-107 |
| X158-F7 | [p15_floor](external-follow-up-audit/runs/R-policy/floor.jsonl) found no supported pair at floors 0 or 30. Points agreed across all five historical floors. | Just below 60 all experimental, with a display defect. At 60, 200 and 1e9 respectively two, three and four pairs fell below the floor. | EFA-044 |
| X158-F8 | [p15_floor](external-follow-up-audit/runs/R-policy/floor.jsonl) found four experimental interior pairs and an experimental band for each alternative kernel. All supported on the matched Epanechnikov control. | Uniform at 200 remained experimental even for the pair above the floor. | — |
| X158-F9 | [Preflight](external-follow-up-audit/reviews/R-res-early-dosecheck.md) All five default 100k requests refused before a learner, all five with 17 bins reached learner entry | [At 3k](external-follow-up-audit/R-res-early-dose.md) all six routes made 20 fits each. Four previews matched. Full 100k costs open | EFA-111 |
| X159-F1 | [p04_ep_labels](external-follow-up-audit/runs/R-policy/ep.jsonl) retained the first five measured settings. Nonnegative continuous log ratio read experimental. | Outcome and bounds divided by 16 still experimental. Binary log ratio supported. | — |
| X159-F3 | [p13_schedule_label](external-follow-up-audit/runs/R-policy/schedule.jsonl) supported only the measured rule. Fixed and callable five gave matching predictions. Zero produced a flat 0.991. | Deviations at 1,500 alone or 2,000 alone were experimental even when the fit predictions were unchanged. | — |
| X159-F4 | [p14_duplicate_terms](external-follow-up-audit/runs/R-policy/collision.jsonl) refused the duplicate `a:b`. | Binary Y also refused. Renaming the raw column retained seven terms, including `a.b` 0.781057 and `a:b` 0.031114. | — |
| X159-F5 | [Cold pilots](external-follow-up-audit/R-res-early-projection.md) reached 10k × 100. Original 100k open | [Warm replay](external-follow-up-audit/reviews/R-projection-result.md) confirmed two separate issues | EFA-115, EFA-116 |
| X159-F6 | [Harness point-bin-bin](external-follow-up-audit/runs/R-policy/withheld.jsonl) reported both coefficients via frame and summary, with an empty split-spread mapping on withheld repeats. | One and three splits and the separate x1 reconstruction reported. The TMLE control showed both spread entries. | — |
| X160-F2 | [Cold pilots](external-follow-up-audit/R-res-early-pilots.md) 3k rows, 100 retained fits peaked at 409 MB vs 358 MB discarded. Larger repeat open | All ranking triples agree. No attribution to design copies | EFA-110 |
| X161-F1 | [Light pilot](external-follow-up-audit/R-res-early-light.md) No excess of two designs over ATE at 10k × 100 | Plug-in made 200k extra prediction rows. Larger blocked path untested | — |
| X161-F5 | [p11_frozen](external-follow-up-audit/runs/R-policy/frozen.jsonl) reproduced 0.558215 exactly in order with either fold setting. All six reorders refused before any observed logistic fit. | One changed W1 value refused. Removing the binding on a copy allowed reversal, giving 0.453285 and ten observed fits, as many as the in-order control. | — |
| X162-F1 | [p02_labels](external-follow-up-audit/runs/R-policy/derived.jsonl) gave matching experimental natural ratios 1.562028 (1.415403–1.723843). All other originally unmeasured result-method cases read experimental. | Yes, interventional ratios without Z and direct shared helpers. Reverse natural ratio experimental. Measured risk ratio with Z supported through both routes. | EFA-041, EFA-042 |
| X162-F2 | [Light pilot](external-follow-up-audit/R-res-early-light.md) At 10k, multi-arm fit peaked 4.39 designs above data | Binary 4.32. All-row predictions persist. Larger ladder open | — |
| X162-F9 | [p08_positivity](external-follow-up-audit/runs/R-policy/positivity.jsonl) recorded and summarized a warning on the supported mediation fit, 31.4% for g and 34.2% for h. Point TMLE also warned. | Incremental warned for h only, matching 34.2% for h and zero for r. Reducing the treatment slope to 0.4 silenced all three warnings. | — |
| X163-F1 | [Partly](external-follow-up-audit/R-long-panel-results.md). Discrete panels and survival worked. Direct continuous-time text baseline still raises raw ValueError | Numeric control without x3 fitted | EFA-120 |
| X163-F4 | Separated treatment triggered both fold warnings | Point and one-node controls detected separation too | — |
| X163-F6 | Three breaches produced one note and a readable assessment | Repeated fit with four breaches also readable | — |
| X163-F7 | Reconstructed classifier calls named the absent pseudo learner | All six fitted with explicit regression | — |
| X163-F8 | Reconstructed count outcome rejected both classifiers | All eight refused before counted fitting. Regression and binary controls worked | — |
| X163-F9 | [CatBoost](external-follow-up-audit/R-mid-cat-results.md) Reduced 2,000-row pilot with 50 iterations. | One and four jobs agreed. Full R1 unverified. | — |
| X163-F10 | [CatBoost](external-follow-up-audit/R-mid-cat-results.md) 100k preflight remains unpriced under X138. No training. | Reduced learner control. New guide promise contradicts runtime guide. | EFA-123 |
| X164-F1 | [Trim](external-follow-up-audit/R-long-bootstrap-results.md) 0.9 bypassed the shortcut. All 60 SDR draws and SEs matched over nine keys | 0.8 bypassed too. Dropping trim moved outputs. Default and Markov controls agreed | — |
| X164-F3 | Bounded identities and 60 BCa draws matched within 1e−10 | Disabling step search matched too. Dropping bound moved points by .028. Retain 25 convergence warnings | — |
| X164-F5 | [Old .01 diagnostic shortfall reproduced](external-follow-up-audit/R-long-X164-results.md) at 32k. Never diagnostic coverage was .924–.926 with the old bound and .954–.956 with auto. All five-node results experimental. Auto improved never and contrast diagnostic coverage at 8k with higher RMSE. Plateau at 128k untested. | Numeric auto matched points and diagnostic SEs but issued more intervals as documented. | EFA-083 concerns learner wording only |
| X164-F6 | [Panel](external-follow-up-audit/R-mid-panel-results.md) Repeated SDR cold 10k × 100 pilot only. | End-only completed. Original width and 1M extrapolation unresolved. | — |
| X165-F1 | [Complement](external-follow-up-audit/R-complements-results.md) Archived binary SNMM refused the unidentified coefficient. Two folds blocked restricted and restored controls. | Recoded binary baseline bypassed refusal in a separate check. | EFA-016 |
| X165-F2 | 10 clusters, finite SEs and no band | Band at 40 with simultaneous requested, absent at 39 or disabled | — |
| X165-F10 | All 200 original attempts refused. [Fresh conditional confirmation](external-follow-up-audit/R-long-X165-results.md) found two supported intervals below nominal coverage for the historical learner choice | Recoding bypasses the floor. [Correctly specified GLM](external-follow-up-audit/reviews/SN-glm-refute.md) also confirmed both signals. | EFA-016, EFA-048 |
| X165-F11 | [Panel](external-follow-up-audit/R-mid-panel-results.md) 10k five-node structural and blip pilots. Private learned2 preview refused, no fit. | Three-node structural and blip fits completed. Only learned3 was unrun. Original memory envelope open. | — |
| X166-F1 | [Fixed replay](external-follow-up-audit/R-mid-fixed-results.md) No projection accumulation at five nodes. | Three nodes also used at most two live curve blocks. | — |
| X166-F8 | [Fixed replay](external-follow-up-audit/R-mid-fixed-results.md) GLM prediction covered traced peak at 1.39×. | Logistic covered it at 1.43×. Archived warnings suppressed. | — |
| X166-F9 | [Panel](external-follow-up-audit/R-mid-panel-results.md) No at 100k × 100 cold, five nodes. Peak 2.472 GB, no large pair in direct fields. | Three nodes also below eight design increments. Nested retention unverified. | — |
| X167-F1 | [Deep](external-follow-up-audit/R-mid-deep-results.md) Low budgets refused, 4 GiB fitted. | One and four jobs matched estimates and variance fields. Larger networks open. | — |
| X168-F4 | One-step hazard flagged both separated arms | Ten folds retained detection. Unmodified control quiet | — |
| X168-F5 | [Hazard](external-follow-up-audit/R-mid-hazard-results.md) 20 intervals at 10k only, two pooled rises below two stacks. | Node-wise retention unresolved. Larger comparisons unrun. | — |
| X168-F6 | [Hazard](external-follow-up-audit/R-mid-hazard-results.md) 100k pooled and node forecasts now differ and cover observed rises. | Both one-byte refusals before learners. Intermediate budgets untested. | — |
| X168-F7 | [Fixed](external-follow-up-audit/R-mid-fixed-results.md) 30k targeting increments below eight designs, whole-fit rises above. Copy count unresolved. | [Hazard](external-follow-up-audit/R-mid-hazard-results.md) 10k predictions covered 20 and 25 intervals. Maximum horizon fixed, 25 outside calibration. | — |
| X169-F1 | [Choice](external-follow-up-audit/R-mid-choice-results.md) 100k warning before training. At horizon 10 the 10,344 pairs and 10,763 solves reconcile. | Horizon 5 gave 10,812 solves. Horizon count unchanged. | — |
| X169-F2 | [Choice](external-follow-up-audit/R-mid-choice-results.md) At 100k the largest g2 candidate added 382,779,392 bytes over entry. | 10k and 30k also measured. No whole-call guard verdict. | — |
| X170-F3 | [Walk](external-follow-up-audit/R-mid-walk-results.md) 100k distinct-time preflight warned before training. Full fit unrun. | Tied grid price correct. Quadratic wording overstates per-pass growth. | EFA-124 |
| X170-F4 | [Walk](external-follow-up-audit/R-mid-walk-results.md) 10k budget pair matched across 24 estimates and variances. | Tied variant completed. 30k pair and full 100k replay open. | — |
| X171-F5 | [Visits](external-follow-up-audit/R-mid-visits-results.md) 100k exact walk warned before training. Full fit unrun. | Day grid warned about treatment and order changes. | — |
| X171-F6 | [Visits](external-follow-up-audit/R-mid-visits-results.md) 500-person 80 MB and automatic walks agreed on 24 estimate and variance pairs. | 500 and 1,000 exact and day comparisons completed. Larger pairs open. | — |
| X171-F8 | [Visits](external-follow-up-audit/R-mid-visits-results.md) 10k nuisance phase stopped at the planned cutoff, 100 columns. | 50 columns also reached cutoff. No full targeting or larger-size inference. | — |
| X172-F1 | Three classifiers refused before counted placebo learners. Both entry points ran two auxiliary regressions each | Explicit control regressor allowed all three calls and 20 placebos each | — |
| X172-F2 | All 20 pooled draws exact at .6 control sampling | All 20 exact at .4 too. Within-outcome mutation missed all 40 | — |
| X172-F10 | [Complement](external-follow-up-audit/R-complements-results.md) Both archived point and sequential controls refused. | Planted inputs worked. Treatment alias still gives a contradictory explanation. | EFA-012 |
| X172-F11 | Archived array, series and frame keys separated | Four printed collisions separated on pandas and polars. Copies matched | — |
| X173-F1 | [Replay](external-follow-up-audit/R-final-slice-results.md) Old keyword refused. One default result had no verdict. Remaining gate derived in linked replay. | One of 15 records completed. Remaining defaults, custom bands, reassignment, n = 400 and mutation unrun. | — |
| X173-F5 | [Cold checks](external-follow-up-audit/R-res-late-pilot-results.md) at 100k excluded pairwise before selection fits | Category also excluded spline, codes retained spline. Only small positive finished | — |
| X175-F1 | [Complement](external-follow-up-audit/R-complements-results.md) Original p07 matched independent benchmark triples. | Reversed stratum also matched. Wider p06 sweep open. | — |
| X175-F2 | [20k × 100](external-follow-up-audit/R-res-late-pilot-results.md) separation and full calibration increments under four designs | 10k benchmark pilot only. Original 100k unresolved | — |
| X176-F1 | [Replay](external-follow-up-audit/R-final-slice-results.md) No. All seven licensing decisions correct. | Pair straddling 1.5 loses the distinction in summary text. | EFA-121 |
| X176-F2 | [Late checks](external-follow-up-audit/R-res-late-pilot-results.md) 2k primal at widths 100 and 355, 3k continuous at Γ=2. | 40 dual solves without primal fallback. Larger default grid open. | — |
| X176-F3 | [Replay](external-follow-up-audit/R-final-slice-results.md) No. Risk ratio defaults match explicit one. | No on odds ratio or interval searches. | — |
| X176-F4 | [Late checks](external-follow-up-audit/R-res-late-pilot-results.md) 10k tilt and search used 10 and 65 evaluations, no refits. Search exceeded fit. | Both complete-data requests refused before solves. 100k open. | — |
| X177-F4 | [Four cold calls](external-follow-up-audit/R-res-late-pilot-results.md) below current prices | Matched three- and five-arm inputs. No larger replay | — |
| X178-F1 | [Replay](external-follow-up-audit/R-final-slice-results.md) No. Arrays and Series yield two distinct matching answers. | No after in-place edit and restoration. | — |
| X178-F2 | [Late checks](external-follow-up-audit/R-res-late-pilot-results.md) 1,500-row p06 assessment made zero extra fits. | Off deferred E-value. On added 780 learner fits and cached the result. | — |
| X178-F3 | [Replay](external-follow-up-audit/R-final-slice-results.md) No on all four archived scripts. | No with declared bounds in either split setting. | — |
| X179-F1 | [Cold GLM checks](external-follow-up-audit/R-res-late-pilot-results.md) ran. Default library cost unresolved | [Drift and swaps](external-follow-up-audit/R-swap-warning-results.md) repeated dose warnings | EFA-108 (separate output issue) |
| X179-F4 | [100k point](external-follow-up-audit/R-res-late-pilot-results.md) preview used synthetic calibration only. Execution added 542 MB | One projection and 22 of 399 redraws. No matched fit wall | — |
| X179-F7 | [5k × 100](external-follow-up-audit/R-res-late-pilot-results.md) previews used no analyst-data projection | Three and five nodes below stated bounds but exceeded fit cost cold. No warm verdict | — |
| X181-F4 | [10k × 100](external-follow-up-audit/R-res-late-pilot-results.md) balance 3.304 s vs fit 1.093 s. Original 100k unresolved | Calibration 14.024 s. Sequence cold only, no isolated warm conclusion | — |
| X182-F5 | [Replay](external-follow-up-audit/R-final-slice-results.md) No on p12. [Fresh p13 draws](external-follow-up-audit/R-bounds-next-main-results.md) crossed the coverage alarm in three of five settings. All 20,000 intervals were experimental, so coverage conditional on support remains unknown. | Truncation reasons distinguish all added settings. | EFA-122 related derivation |
| X182-F7 | [Replay](external-follow-up-audit/R-final-slice-results.md) No false support. The reason changes above 0.01. | 0.010001 displays as 0.01 in both reasons. | EFA-122 |
| X182-F10 | [Replay](external-follow-up-audit/R-final-slice-results.md) No. All three estimates lost support on the short walk. | No when halving the bound. | — |
| X182-F13 | [Replay](external-follow-up-audit/R-final-slice-results.md) Neither reconstructed extreme read supported. Other guards intervened. | Size effect isolated at 200 clusters. Ten-cluster control inconclusive. | — |
| X182-F18 | [Replay](external-follow-up-audit/R-final-slice-results.md) No. Count alone demotes both readings at 200. | No at the 799/800 boundary or after moving one row. | — |

## Coverage

The continuation used the existing budget-controlled GCP launcher for computation. The last approved reservation exhausted the VM-hour allocation. All workers and disks were removed. No completed case was repeated to improve a result. The scope below distinguishes failures, smaller pilots, early stops, unstarted cases and incomplete ladders. [Historical limits](external-follow-up-audit/reviews/R-final-limits.md) and [post-fit dispositions](external-follow-up-audit/H-post-disposition-review.md) give the boundaries of those comparisons.

| workstream | covered in depth | skimmed | not covered (and why) |
| --- | --- | --- | --- |
| [A](external-follow-up-audit/A.md) | README, installation, quickstart, assessment, conditional-effects, data-design, estimands, inference on both installations (55 blocks each), nine initial estimands plus [62 paired methods tables](external-follow-up-audit/briefs/A-availability-results.md) plus [three more](external-follow-up-audit/A-availability-supplement-results.md), 780 checks per build, five group signatures on checkout, static binding across 641 examples on both installations, [paired plans and narration](external-follow-up-audit/A-narration-results.md) | Release-specific guide checked for planning changes. The 27 paired runtime calls exclude one interrupted source case. | Preserve the earlier setup and time issues. Eleven distinct supplemental declarations completed per build, for planning only. Both first Twins attempts timed out. [Extended execution](external-follow-up-audit/A-3-results.md) completed all 22 cells on each installation, bringing cumulative execution to 641 blocks on 68 pages each. The setup text differed. |
| [B1](external-follow-up-audit/B1.md) | Weighted MAR outcomes, cluster inference, overlap, balance, benchmark and plot | Default calls at 200k × 150 with all 120 refits | No power or calibration inference from one cohort. |
| [B2](external-follow-up-audit/B2.md) | Unbounded refusal, bounded-law multi-arm CatBoost, EP, learned rule, score, ranking | Post-fit tools on the ATE | Earlier gain uncertainty excluded through 300k. [1M × 300](external-follow-up-audit/B2-wide-1M-results.md) completed with separate streams. [Sampled refutation](external-follow-up-audit/B2-wide-refute-results.md) completed on 2,000 of 300k, with no pass or fail. Full-data tests were costed only. |
| [B3](external-follow-up-audit/B3.md) | Evidence tables, trial vs adaptive comparison, support, overlap, assessment, sensitivity and refutation refusals, save/load | — | No repeated-sampling check of model selection in this single journey. |
| [B4](external-follow-up-audit/B4.md) | Static and dynamic contrasts, SDR, regimen MSM, memory refusal, serialization | Absorbing death panel and small draw budgets at 50k | Full refutation calibration at 50k. |
| [B5](external-follow-up-audit/B5.md) | Adjacent target times, tied competing risks, RMST, risk ratio selection, placebo, diagnostic reports, plots and serialization | — | Many distinct event times. The full 100k analysis used four tied times. |
| [B6](external-follow-up-audit/B6.md) | Continuous shift, two bandwidths, simultaneous and pointwise table, plot, same-frame mediation request | — | Direct and indirect effects of the continuous dose remain unsupported. A separate binary program was estimated on the same frame. |
| [C](external-follow-up-audit/C.md) | String, categorical, boolean, nullable and numeric treatment, weights × clusters, index, order, learner retention, Arrow and polars, [65 data and state checks](external-follow-up-audit/C-crossings-results.md) | [Longitudinal forest labels and adaptive IPTW settings](external-follow-up-audit/C-auxiliary-results.md) | [Repeated CV and pipeline checks](external-follow-up-audit/C-continuation.md) identified EFA-019. [Post-fit tests](external-follow-up-audit/C-postfit-results.md) preserved all seven scalar snapshots and matched all six named refit estimate and SE pairs. A [separate trajectory comparison](external-follow-up-audit/C-postfit-results.md#panel-adjudication) isolated the probe error to its treatment of object IDs. All 47 fields and the 1,800-row panel survived. [Point contrasts](external-follow-up-audit/C-contrast-results.md) and a separate in-sample check confirm EFA-088–089. Other parallel settings remain open. |
| [D](external-follow-up-audit/D.md) | 459 registered rows, 157 study declarations and committed grids, individual T01.binary and T02.binary fits, [seven limit calls](external-follow-up-audit/D-limits-results.md) | [Specific targets](external-follow-up-audit/D-new-targets-results.md), [supplementary study checks](external-follow-up-audit/D-supplement-results.md) and [G10](external-follow-up-audit/runs/evidence/scope-g10.jsonl) | [Reconciled](external-follow-up-audit/D-verified.md) 164 nonliteral matches and 285 extra records. Public fits cover selected changes only. Static flags can include refused combinations. Bias and coverage simulations belong to E |
| [E](external-follow-up-audit/E.md) | Ordinary point TMLE ATE, [width and site contrasts](external-follow-up-audit/E-stress-plus-main-results.md) and [25-covariate confirmation](external-follow-up-audit/reviews/E-plus-confirm-challenge.md) | Prior X151 fixes | Generalization to other estimands or methods requires separate laws and checks |
| [F](external-follow-up-audit/F.md) | Point EIF, two-fold learner separation, [three pairs of public fits at different memory budgets](external-follow-up-audit/F-public-memory-results.md) | [Independent checks of 92 values, 62 controls and the held-survival gates](external-follow-up-audit/F-continuation.md), [review](external-follow-up-audit/reviews/F-evidence.md) | Ninth exploratory law, every gate mutation and remaining changed paths. Registered reruns excluded. |
| [G](external-follow-up-audit/G.md) | Binary point ATE, benchmark, negative controls, E-value and [tilt example](external-follow-up-audit/briefs/G-iquit.md) | refutation guide and point calibration study | [4,100 trials](external-follow-up-audit/G-results.md) completed. Limited untied reassignment evidence. [Two band designs](external-follow-up-audit/G-band-fixed-results.md) and [independent reproduction](external-follow-up-audit/reviews/G-density-refute.md) test scope only. [Two additional null screens](external-follow-up-audit/G-band-main-results.md) completed 1,250 trials each. [401(k)](external-follow-up-audit/G-pension-results.md) and [catheterization](external-follow-up-audit/briefs/G-rhc-diagnostic.md) comparisons use distinct fits or archived predictions. |
| [H1](external-follow-up-audit/H1.md) | Point timing and RSS, fit counts, repeated fit equality, [numeric L0 axes and joint point fit](external-follow-up-audit/H-L0-results.md) | [CatBoost ladder](external-follow-up-audit/H-L1-results.md), [complexity derivations](external-follow-up-audit/H-theory.md), journey families | [L0 mediation traces](external-follow-up-audit/H-buffer-results.md) bound fully traced allocations only. L1 buffer ownership remains open. [Thread controls](external-follow-up-audit/H-threads-results.md) cover BLAS and CatBoost training and serial CatBoost prediction. Parallel prediction windows were too short. LightGBM could not load libgomp.so.1. |
| [H2](external-follow-up-audit/H2.md) | Two-node LTMLE and survival [L0 axes and joint fits](external-follow-up-audit/H-L0-results.md), combined point assessment with call profile and independent timing, [66 post-fit pilots](external-follow-up-audit/H-post-pilot-results.md) at 10,000 rows | Post-fit cached operations and plotting | The [544 planned post-fit cases](external-follow-up-audit/H-post-disposition-review.md) include 124 measured, 131 deferred for budget, four held on forecasts and 285 blocked. [Final readout](external-follow-up-audit/H-post-final-results.md) complete. Only 13 L0 operations support fitted slopes. |
| [R](external-follow-up-audit/R.md) | [116 earlier IDs in the planning inventory](external-follow-up-audit/reviews/R-open-0406.md), including the promoted clustered comparison. [Historical A](external-follow-up-audit/R-historical-a-results.md), [warm projection controls](external-follow-up-audit/reviews/R-projection-result.md), fixed reproductions, resource and sampling checks | 686 targeted cases mapped to 85 of the original 115 IDs | See [policy cases](external-follow-up-audit/R-policy-results.md) and [sampling checks](external-follow-up-audit/R-primary-results.md). [Eight early pilots](external-follow-up-audit/R-res-early-pilots.md) include two [reviewed](external-follow-up-audit/reviews/R-res-early-challenge.md) preview issues. The [27 late cold checks](external-follow-up-audit/R-res-late-pilot-results.md) are pilots. The [cluster variance comparison](external-follow-up-audit/R-F6-results.md) excludes the pilot. The [dose recount](external-follow-up-audit/runs/R-dose/recount.jsonl#L28) reconciles 64,000 draws. The [final limits by ID](external-follow-up-audit/reviews/R-final-limits.md) identify partial, blocked and unrun comparisons. Large memory cells and repeated-sampling laws would need separate execution and review. |

[Calculation script](external-follow-up-audit/probes/H1/summarize.py) and [timing summaries](external-follow-up-audit/runs/H1/summary.txt) reproduce the elapsed-time and memory slopes.

The first pass could not provision the requested cloud environment. The cloud client rejected the available base environment and the separate app tasks stopped at approval. Local work used the pinned source and a separate clean wheel. The workstream files record what was actually run. Local concurrency was limited. [Direct import and signature checks](external-follow-up-audit/reviews/signatures.md) spanned all 68 executable pages. The first pass ran 55 of 641 blocks per installation. The continuation uses separate GCP environments for source and wheel, with [paired page checkpoints](external-follow-up-audit/runs/A-1/). The B journeys were run by the lead in separate scripts. The GCP [source](external-follow-up-audit/runs/evidence/optional-source.jsonl) and [wheel](external-follow-up-audit/runs/evidence/optional-wheel.jsonl) supplements completed three blocks with the documented optional CPU torch extra. The example's sparse-influence warnings were retained. An observed notebook text change disappeared when the table displayed all columns, while a deliberately altered value triggered the detector. Both [source](external-follow-up-audit/runs/A-1/source/65.json) and [wheel](external-follow-up-audit/runs/A-1/wheel/65.json) hit the 900-second cell watchdog on Twins. The [extended Twins runs](external-follow-up-audit/A-3-results.md) completed all 22 cells each. The refutation cell exceeded 900 seconds in both, but the original timeouts did not identify a cell. Setup text differed and raw setup output was not retained. Fresh reviewers had no author history. No source edits, registered study regeneration or full-suite runs were made.

The six requested journeys were attempted. B1 reached full size for both estimates and downstream checks, including all default refutation draws. B2 reached one million rows and 300 features for the main analysis, with a separate 300,000-row reference for sampled refutation. B4 ran the full 50k panel and used the smaller pilot for the named placebo. B5 ran at 100k with four tied event times. B4 scored death as terminal failure. The [GCP scale pilot](external-follow-up-audit/runs/H-ladder-pilot/) covers eight families with two learner settings, each at 10,000 × 100. The [48 early scale measurements](external-follow-up-audit/H-ladder-results.md) cover three numerical settings per learner and family. Both [L0](external-follow-up-audit/H-L0-results.md) and [L1](external-follow-up-audit/H-L1-results.md) completed the 70 assigned numeric cases each. Absolute memory copy counts, exhaustive method-by-method complexity derivations from primary papers, and a full concurrency and RNG audit remain open. The 459-row table records evidence and candidate gaps. It cannot establish that every combination of options is reachable or enumerate every semantic mismatch. Unchecked entries give no assurance.

### Follow-up checks on public results

The [data and execution checks](external-follow-up-audit/C-crossings-results.md) found 29 correct ingestion refusals. Three omitted the offending column names. An adjustment error offered a remedy that leaves a nonfinite value in place. Reordering patients within each clinic triggered the correct split-plan safeguard with an overstated explanation. The twelve successful fits preserved the requested grouped folds. Reordering patients required aligning influence values by person. Positive controls changed the fold assignment or outcome. No lasting change to the recorded parent-process settings was detected.

The [public memory check](external-follow-up-audit/F-public-memory-results.md) compared 26 parameters on three fixed fixtures with their own two-fold assignments. Continuous survival retained one of seven blocks at the minimum budget and replayed 60 steps. The two admission checks alone do not establish that either of the other estimators changed its execution strategy. The original check exited 1 because I compared predictions outside the treatment regimen. A [separate diagnostic](external-follow-up-audit/runs/F-node/check.jsonl) located every discrepancy in the default fit at a zero-weight observation. The four corrected comparisons were exact. The constrained fit agreed on all measured outputs. Its unused responses were not saved for a rowwise check. The failed run remains in the record.

The [study comparison](external-follow-up-audit/D-residual-results.md) accounted for 480 linked and 664 previously unlinked measurements. The [public metadata check](external-follow-up-audit/D-limits-results.md) found older numbers on all 18 estimates across six disputed keys. Twelve supplied supported influence-curve inference, two carried point support only and four were experimental. The four foldwise controls retained the separate D13 limits. These checks establish what metadata was returned. They do not measure the calibration of these fits.

### Independent review

The [review index](external-follow-up-audit/reviews/protocol-gap-review.md) links the challenges for all 26 critical and eight major findings. It distinguishes repeated sampling from a recount or a fixed public call. The fixed EFA-048 comparator exited 1 because seven rows appeared where it expected four. The four archived targets agreed at six displayed decimals. That comparator did not verify the remaining metadata or mutations. The [historical confirmation](external-follow-up-audit/reviews/X165-refute.md) and [correctly specified mean experiment](external-follow-up-audit/reviews/SN-glm-refute.md) supply independent coverage evidence conditional on issuance.

Each critical and major finding received independent review. The [direct Riesz review](external-follow-up-audit/reviews/R-riesz-result.md) includes the public replay and its warning. See [E](external-follow-up-audit/reviews/E/README.md), [D](external-follow-up-audit/reviews/D.md), [C](external-follow-up-audit/reviews/C/README.md), [A](external-follow-up-audit/reviews/A.md), [G](external-follow-up-audit/reviews/G.md), [B5](external-follow-up-audit/reviews/B5-adjacent/) [H2](external-follow-up-audit/reviews/H.md) [R](external-follow-up-audit/reviews/R/recoding.txt), [C pipelines](external-follow-up-audit/C-continuation.md) and [H2 ties](external-follow-up-audit/H2-continuation.md). See also the [independent dose band checks](external-follow-up-audit/B6-review.md). The E review reran the two alarm cells and the normal comparator. The submitted probe, settings and primary records remain alongside each report.

The continuation includes independent reproductions for [three usable refits, EFA-024](external-follow-up-audit/reviews/D-bootstrap.md), [policy, ratio and survival scope, EFA-033 through EFA-038](external-follow-up-audit/reviews/D2.md), and [mediation ratios, EFA-041](external-follow-up-audit/reviews/R-mediation.md). For EFA-048 a separate worker ran the declared fourfold confirmation. The [fresh reviewer](external-follow-up-audit/reviews/X165-refute.md) checked the model and sampling argument and wrote an independent [recount](external-follow-up-audit/reviews/X165-recount.py). It reproduced the counts and exact cutoffs on GCP using the saved attempts. The reviewer did not refit the 16,000 draws. The design stops at confirmation.

The [independent EFA-081 reproduction](external-follow-up-audit/reviews/G-density-refute.md) used separate data, seeds and route tracing for all 158 refits.

The [X164-F5 readout](external-follow-up-audit/R-long-X164-results.md) covered 45,600 attempts on 3,800 independent frames. At 32,000 people the never-regimen diagnostic coverage ranged from .924 to .926 under the old bound and .954 to .956 under the automatic bound. The four matched comparisons had clipping under the old bound and none under the small bound. The predeclared tests concerned diagnostic intervals. All horizon-five labels were experimental. No supported comparison qualified for a screen or confirmation.

### Design and pilot exclusions

The preregistrations are [E-1](external-follow-up-audit/briefs/E-1.md), [E-2](external-follow-up-audit/briefs/E-2.md) and [E-3](external-follow-up-audit/briefs/E-3.md). Run [stress.py](external-follow-up-audit/probes/E/stress.py) with the batch arguments in E-3. Truths come directly from the conditional means, independent of cleverly. Each pilot used one draw per cell and a separate seed. No pilot contributes to coverage.

* Cell 6 returned DataError naming W1 and its 100 levels. This agrees with [the documented 50-level cap](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/data-design.md#column-names-and-text-columns). Cell 9 tests the cap itself.
* Cell 7 labelled the result experimental. Reading .ci raised CapabilityError explaining the three-effective-cluster minimum. With sizes 19 × 10 and 310, 500²/(19 × 10² + 310²) = 2.55. Cell 11 instead uses sizes 19 × 20 and 120, with 11.36 effective clusters overall.
* All remaining cells keep their assigned draws without replacement. The C argument to scikit-learn produced a FutureWarning about deprecation. The JSON counts it separately from inference warnings.

### Monte Carlo results

All four X158 confirmations crossed the declared nominal screen. [The two fresh contrast points](external-follow-up-audit/R-dose-F6-results.md) identify supported undercoverage with a bounded conditional density on the dose range. The other two lack uniform overlap. The earlier acceptance study reported similar coverage, and the [challenge](external-follow-up-audit/reviews/X158-final-challenge.md) distinguishes this point-of-use gap from the registered study verdict.

[The X165-F10 regression](external-follow-up-audit/R-long-X165-results.md)
confirmed conditional undercoverage for two blips on fresh draws (EFA-048).
No pilot or first-look results were pooled. The historic GLM misses outcome
means. The [separate stress study](external-follow-up-audit/R-sn-main-results.md)
used another law with all nuisance means in class. Both targets again
showed supported undercoverage. All sampling and paired controls passed.

[The historical ATT checks](external-follow-up-audit/R-primary-results.md) use their own
[preregistered exact 99% bounds](external-follow-up-audit/briefs/R-primary-main.md).
In the steep-tail setting b=.01, coverage among supported intervals was .92875
(MCSE .00525). Warnings appeared in 2,399 of 2,400 attempts. For b=.015 the
observed .93875 (MCSE .00379) triggered the independent 4R rule.
[Fresh confirmation](external-follow-up-audit/runs/R-primary-main/logs/rmain-confirm-a/tail15-summary.jsonl)
covered 14,995/16,000, or .93719 (MCSE .00192, exact 99% interval
[.93208, .94203]). There were 15,310 warned fits. No attempt fell in the
[24,32) group. The result establishes neither silent failure nor a specific
cause. The low-overlap
mixture alarm at .9036 (MCSE .00295) pools 9,303 experimental intervals with
697 supported. No supported-only alarm occurred for that mixture. See the
[independent review](external-follow-up-audit/reviews/X151.md). These results
update existing X151 limitations. At n=8,000, both the treated mean and
the ATE alarmed with and without cluster identifiers. Coverage among supported
intervals ranged from .91322 to .92452. The separate pooled comparison with
true treatment probabilities had no alarm. Its denominator differs.
[Independent verification](external-follow-up-audit/runs/R-verify/tally.jsonl#L133)
reconciled 86,100 attempts in 1,722 chunks, all 28 primary comparisons and
the one requested confirmation. See the [full denominators and controls](external-follow-up-audit/R-primary-results.md#main-comparisons-beyond-att).
Four comparisons had too few supported intervals for clearance.

In the separate E stress study each main cell uses 500 independent draws. Coverage h has MCSE sqrt(h(1−h)/m), with m the usable intervals, .00975 at nominal coverage and m=500. The one-sided exact lower-tail Binomial(m,.95) alarm is p<.001. A p in [.0001,.01] triggers one 2,000-draw repeat, with p<.001 required on that repeat. Bias is the mean estimate minus truth and has MCSE sample SD/sqrt(m), with an alarm above 3.5 MCSE absolute. Groups under 500 and lognormal bias are descriptive. No eligible test reached the near-line region. No bias alarm fired. All 5,000 fits returned intervals. Both controls triggered in every full cell. The width mutation halves both distances to the point estimate. The bias mutation shifts estimates by ten sample SD away from truth. See the [per-cell summaries](external-follow-up-audit/probes/E/) for exact probabilities, labels, warnings and control results.

| id | stress | labels | hits/m | coverage (MCSE) | bias (MCSE) | half-width hits |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | normal comparator | supported | 478/500 | .956 (.0092) | .000115 (.000196) | 337 |
| 1 | lognormal | supported | 370/500 | .740 (.0196) | .0694 (.0841) | 280 |
| 2 | binary risks .01 and .05 | supported | 475/500 | .950 (.00975) | .000630 (.000478) | 362 |
| 3 | weak overlap, small effective arm | experimental | 467/500 | .934 (.0111) | −.000175 (.00299) | 344 |
| 4 | p/n=.05 | overall | 477/500 | .954 (.00937) | −.00477 (.00412) | 322 |
| 4 | p/n=.05 | supported, descriptive | 408/426 | .958 (.00975) | −.00466 (.00433) | 279 |
| 4 | p/n=.05 | experimental, descriptive | 69/74 | .932 (.0292) | −.00536 (.0125) | 43 |
| 5 | p/n=.50 | experimental | 353/500 | .706 (.0204) | −.00535 (.00818) | 200 |
| 8 | strong effect heterogeneity | supported | 479/500 | .958 (.00897) | .000692 (.00280) | 339 |
| 9 | 50 categorical levels | supported | 474/500 | .948 (.0099) | .00405 (.00282) | 339 |
| 10 | rare large cost | supported | 320/500 | .640 (.0215) | −.0109 (.0445) | 310 |
| 11 | unequal cluster sizes | experimental | 496/500 | .992 (.00398) | −.000745 (.00167) | 422 |

The coverage table shows the total for each cell. When a cell has one label, the total and that label's results coincide. In cell 3 the supported-arm floor is 160 effective rows and 248 draws generated PositivityWarning. The lower-tail probability .0664 did not trigger the alarm. In cell 4, 74 draws received experimental labels, with a recorded reason of an effective arm size below 160. In cell 5 all 500 fits read experimental and emitted PositivityWarning even though true g=.5. Its coverage triggered the statistical alarm (p=1.15×10⁻⁶⁹). The fitting regime can overfit heavily at this dimension and the warning and label make this a scorecard caution only. In cell 11 the largest cluster is 4.80 times the mean, beyond the stated 3.34 limit. Its high coverage is descriptive under the one-sided rule.

## Areas that look sound

The [fixed survival and tipping checks](external-follow-up-audit/FG-cross-check-results.md) found that traced survival learners kept training and held-out rows separate on replay. Both missingness tipping points agreed with an independent numerical search within 0.000001. Every planted error was detected. These checks cover the observed learner path and numerical search accuracy only.

### Documentation and data handling

The [supplemental signature check](external-follow-up-audit/reviews/signatures.md) parsed 189 Python fences and 452 notebook cells. Each environment resolved 818 of 819 import occurrences and successfully bound 1,234 of 1,235 direct calls. The remaining example explicitly required PyTorch, absent from both environments. Planted import and argument faults were detected. This does not test instance-method dispatch or output. The 66 default values in the five group signatures matched the main settings tables after separating method-specific overrides. All nine arm and population estimands checked listed TMLE. The binary quickstart's two separate plans count 360 candidate fits at defaults and 20 with the explicit learners. The page says that the 360 refers to the omitted-learner case. The README estimate, row count, population truth, covariate list and method count matched on both installations. Changing an expected count from 2,000 to 1,999 and changing an ATE from 1.513 to 1.113 both triggered the text comparator.

Reversing rows and columns moved the point and interval endpoints by less than 2e-16. Arrow, polars, nullable and boolean versions agreed. The deliberately reversed intervention flipped the sign. The weighted reversed endpoints differed from exact reflection by about 1.7e-6, outside the strict probe tolerance, so exact symmetry is inconclusive.

In the same probe the 80-row and 450-row fits fell below the arm effective-size floor and read experimental. Narrow treatment bounds independently changed the label. A matched row alone therefore does not establish that a released estimate will read supported.

### Point estimation and measured study identities

The normal comparator, binary rare-event law, heterogeneous-effect law and 50-level cell passed their coverage and bias checks. Their halved intervals triggered the alarm, as did the planted bias. The two pilot exclusions agreed with documented limits.

Independent algebra supports the point implementation in the checked two-stratum example. The evidence tables support narrower conclusions about the estimator than a universal assurance.

**Independent point check**

Run `python -B external-review/external-follow-up-audit/probes/F/point.py`. See the [observed output](external-follow-up-audit/runs/F/point.txt). The two strata are equally frequent. The observed proportions of treatment are 0.3 and 0.7, and the risks under control and treatment are (0.2, 0.5) and (0.4, 0.6). The ATE is 0.25. Apply [Kennedy, Example 2, final displayed influence function on page 15](https://arxiv.org/pdf/2203.06469#page=15) once per arm and subtract. For treated indicator A, propensity g and risk Q, this gives

`A(Y-Q1)/g − (1-A)(Y-Q0)/(1-g) + Q1-Q0 − 0.25`.

Both arm residuals are nonzero on their respective outcomes, and the last centered term takes both signs. The point fit gave 0.2500000000000001, mean influence 3.38e−17, maximum absolute row discrepancy 7.38e−8 or less. Reversing the control contribution gave maximum error 4.0 and dropping the centered term gave 0.05. In a second check, a unique continuous covariate allowed the logistic learner to count intersections between each training and prediction sample. None of the eight prediction calls with two folds intersected training. All four in-sample calls had 2,000 rows in common. This is one ordinary point route.

**Nine-study identity screen**

The [separate eight-study reconstruction](external-follow-up-audit/F-continuation.md) checked 92 primary values and 62 controls and found one control exception (EFA-027). The nine-study check below asks a narrower question about the relationships between reported numbers.

Run `python -B external-review/external-follow-up-audit/probes/F/evidence.py ../efa-src` from the plans checkout (substitute the pinned library path). Source paths in this paragraph are relative to `tests/studies/`. The draws in `canonical_tmle.py:162-194` use arm-specific means integrated over covariates. The stacked route compares by name in `canonical_cvtmle.py:285`. In `canonical_ltmle.py:238-239,314` the truth comes from the same panel generator, while `canonical_ltmle_survival.py:223-241` computes the risk contrast from separate static and dynamic integrations. `canonical_ltmle_competing.py:258-266` samples finite support and reads its target lookup. `canonical_clustered_tmle.py:39,123-124` restricts the sampler's truths to the two means and ATE. `canonical_weighted_tmle.py:141` sends the population law to `weighted_point_common.py:50-76`, which avoids comparing the weighted estimate to its selected-sample marginal. `canonical_point_survival.py:134,377` enumerates by scenario. `canonical_drtmle.py:244-257` uses the difference of two integrations over the uniform covariate.

Recomputed signed ATE, risk ratio, odds ratio and regimen difference identities wherever the summary reports both operands. All 33 nonzero identities agreed within 1e−9 and rejected deliberate sign reversal. This checks internal consistency and direction. It cannot exclude common errors in both operands. The last four columns summarize the committed property cells. The two control tests overlap. They illustrate detectability, without establishing every control works or every rule passes. The last column divides reported bias margins by absolute truth in positive cells with nonzero truth, including failed cells.

| study | identities | control rows | discriminate bias | upper coverage bound below .90 | largest margin / effect |
| --- | ---: | ---: | ---: | ---: | ---: |
| canonical-tmle | 4 | 1 | 1 | 1 | 3.3% |
| canonical-cvtmle | 4 | 2 | 2 | 2 | 3.7% |
| canonical-ltmle | 2 | 11 | 5 | 7 | 20.5% |
| canonical-ltmle-survival | 3 | 18 | 9 | 13 | 48.6% |
| canonical-ltmle-competing | 6 | 12 | 8 | 11 | 6.5% |
| clustered-tmle | 1 | 1 | 0 | 1 | 7.8% |
| weighted-tmle | 3 | 5 | 3 | 5 | 4.6% |
| point-treatment-survival | 7 | 18 | 2 | 17 | 10.4% |
| canonical-drtmle | 3 | 6 | 4 | 4 | 19.0% |

The longitudinal survival double-robustness cell `static_t2__both_correct` has truth −0.0234375 and a margin of 0.0113964. Passing the standardized bias criterion alone would allow substantial error relative to that small effect. This is a caveat to interpretation, not an observed error of that size. The DR-TMLE maximum is from a cell which explicitly reports false. No failing gate is being reclassified here.

### Sensitivity calculations and controls

The [published iQuit example](https://pmc.ncbi.nlm.nih.gov/articles/PMC4241048/) gives a treatment-arm proportion of 85% after increasing the missing-outcome log odds by one. [The fixed reconstruction](external-follow-up-audit/briefs/G-iquit.md) gave 0.8523264. A synthetic reference arm duplicated the treatment counts so that standardization preserved the two baseline frequencies. No treatment effect from the paper was reconstructed. Across the two six-point grids, [all absolute errors](external-follow-up-audit/runs/G-iquit/tilt.jsonl) were below 6e−14. The point search located the three planted crossings within 1.5e−6 and returned no crossing for the unreachable threshold. This check does not cover confidence-limit tipping.

Source checks use [Ding and VanderWeele, Illustration and equation 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC4820664/), the authors’ [EValue worked examples](https://cran.r-project.org/web/packages/EValue/vignettes/unmeasured-confounding.html), [Chernozhukov et al., Theorem 2 and Table 2](https://arxiv.org/pdf/2112.13398) and [Dorn, Guo and Kallus, section 4, equation 9](https://arxiv.org/pdf/2112.11449). The empirical papers require fitted nuisance quantities to reproduce their full tables. The binary calculations here use known cell probabilities.

Run `python -B probes/G/exact.py` from the audit directory. Observations and controls are paired in `runs/G/exact.txt`. No Monte Carlo conclusions follow.

- The E-value conversion matched the authors’ worked examples for RR 3.9 and its nearer limit 1.8 (7.263034 and 3), protective RR 0.8 and 0.91 (1.809017 and 1.428571), and the smoking example 10.73 and 8.02 (20.9478 and 15.5234). RR 1 gives 1. Using the RR alone fails every non-null case. The probe supplies the relevant limit directly.
- The 4,000-row balanced binary law has arm risks 0.6 and 0.2 at each W. The residual variance is 0.2 and the mean squared representer is 4. Omitted-variable bias vanishes on either zero axis and increases with each strength in the grid, matching the square root of 0.8 times cf_y times cf_d/(1−cf_d). Dropping the denominator gives 0.438 instead of 0.566 at (0.6, 0.4).
- The six marginal ranges expand from [0.4, 0.4] at gamma 1 to [−0.16, 0.64] at 5, matching the Bernoulli formula. Combining both lower endpoints misses the true zero lower bound at 3 by 0.267.
- Recording half of every cell and tilting only the treated arm gives `0.1 + 0.5 expit(log(1.5) + gamma)`. The results increase from 0.18437 to 0.55862, passing through 0.4 at zero. Ignoring the tilt fails at every nonzero value. The separate simulated-confounding analysis on an identified fit returns the original 0.4 at zero and 0.18956 after a 25% treatment flip. This is a single stress scenario.
- A balanced binary control gave contrast 0 and p = 1. Planting a 0.3 difference yielded 0.3 and p below 0.0001. The reports appropriately describe both cases without issuing a verdict. See EFA-012 for an exceptional control. The [published point calibration page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/refuter-calibration-point.md)’s T2 cell reports 49/50 detections of a confounded control and 44/50 for stale placebo rows. These are the project’s own counts, not an independent replication.

The [additional estimator checks](external-follow-up-audit/F-core-results.md) covered weighted clustered point estimates, recursive longitudinal estimates and tied competing-risk jumps. The original check matched 35 of 37 comparisons and detected all 40 mutations. The two misses concerned variances. Applying the documented mixed-cluster adjustment to the saved calculation reduced both discrepancies below 6e-17. All six incorrect adjustments failed. On the fixed survival input, retaining one of three unequal blocks and replaying the others preserved the full walk's estimates, scores and influence values exactly. These are numerical checks, with no coverage claim.

On a [fixed draw from the published binary example](external-follow-up-audit/briefs/G-worked.md#binary-marginal-sensitivity), all [14 marginal sensitivity endpoints](external-follow-up-audit/runs/G-worked/dvds.jsonl) agreed with an independent calculation within 2.23e-16. The common endpoint at sensitivity one was .02219. At three the interval widened to [-.32490, .34239]. The intervals nested on the seven-point grid. Subtracting the same side of each arm's bounds missed at all six values above one. This checks the operator with fitted nuisance estimates. It does not replicate the published sampling study.

In the [401(k) worked example](external-follow-up-audit/G-pension-results.md), the cross-fitted TMLE refused to use an undeclared continuous outcome scale. A separate in-sample fit labeled experimental agreed with the independent arithmetic for all four sensitivity settings. At .04 and .03 the point bounds were $2,660 to $13,548. The bias radius was $5,444, versus $4,516 in [the paper, Table 2](https://arxiv.org/pdf/2112.13398#page=36). The plug-in substitution and omitted denominator were both detectable.

A [separate calculation](external-follow-up-audit/runs/G-worked/pension-npm.jsonl) using five partitions with five folds each gave a median radius of $4,527. Its SE was $420 versus $336 published. Omitting the between-split adjustment lowered the SE to $419. The remaining discrepancy is unresolved across fitting recipes. All partitions reuse the same survey. This comparison addresses arithmetic and leaves interval coverage open.

For the 5,735-person right heart catheterization example, the [fixed probability check](external-follow-up-audit/briefs/G-rhc.md) used the authors' archived prediction columns and the library's binary arm calculation. All three stacking optimizations converged. At sensitivity one, the [result](external-follow-up-audit/runs/G-worked/rhc.jsonl) was -0.05484213 versus -0.05484225 in the [archive](https://github.com/CausalML/DoublyValidDoublySharpSensitivity/blob/26cbbf6e90dcd0648c837c0d58568375291dd522/Real_data/Results/Tabs/sensitivity_results_binary.csv). The upper estimate and its reconstructed outer pointwise limit first reached zero at grid values 1.238 and 1.130 in both series. The rounded values agree with the [archived text](https://github.com/CausalML/DoublyValidDoublySharpSensitivity/blob/26cbbf6e90dcd0648c837c0d58568375291dd522/Real_data/Results/Tabs/statistics_for_paper.tex). The [article, section 7.2](https://arxiv.org/pdf/2112.11449#page=13) reports 1.23 and 1.12.

Two of 651 lower bounds and their limits differed by more than one basis point. The largest point gap was 3.12 basis points. At 2.26 and 3.00, [one near-threshold quantile switch per discrepancy](external-follow-up-audit/runs/G-worked/rhc-diagnostic.jsonl) reconciled both arm means and the limit within 0.000001. Reversing the sign or shifting the limit failed. Freezing the discrete quantile term removed all 13 lower and six upper inward steps in the reconstruction. The archive had 12 and six. Subtracting same-side bounds failed at all 650 nonbaseline values. The [diagnostic](external-follow-up-audit/briefs/G-rhc-diagnostic.md) supports a numerical explanation without identifying the historical optimizer path. The outer limits use the authors' score formula. These calculations assess neither the library's interval coverage nor clinical effects.

In the separate [band-rank placebo study](external-follow-up-audit/G-band-main-results.md), clean rejections numbered 66/1,250 on the point law (.0528, MCSE .00633) and 69/1,250 on the longitudinal law (.0552, MCSE .00646). Both detected 100/100 stale assignments in the expected direction. No repeat was triggered. All point originals were experimental and each clean public report summarized extrapolation warnings. All longitudinal originals were supported, with sparse-influence warnings on 91 original fits. These results test the two classifier placebo decisions. Coverage of the original estimates remains a separate question.

The [independent refutation study](external-follow-up-audit/G-results.md) tested 12 verdict endpoints. No prespecified screen triggered confirmation. Every planted control cleared the detection requirement, with at least 98 of 100 detections. The survival placebo and subset checks flagged 32 and 23 of 500 null samples, respectively. Their one-sided exact tails against 5% were .09445 and .68790. The survival screen used a separate, less stringent reference of .122. These results leave room for elevated false-alarm rates. Reassignment tied in 490 of 500 null samples. Zero failures among ten untied samples still allows a 99% upper limit of .4113. See the [complete rates and controls](external-follow-up-audit/G-results.md#false-alarms-on-the-12-l2-verdicts).

## Open questions

The [A-107 comparison](external-follow-up-audit/briefs/A-availability-results.md) mixed the checkout guide with an earlier release. The 0.2.11 guide matches the wheel on trial parallelism and planning limits. Retired as version drift.

Q1. Should the summary show the tested level when a user changes the confidence level? The 99.9% fit kept the supported label. `docs/user-guide/inference.md:28-29` expressly states that the label is unchanged and the studies checked 95%. This is a documented scope limit.

Q2. What tail assumptions can users substantiate before analysis for an outcome whose most expensive events may never occur in the sample?

Q3. How often does reassignment reject an untied null, and how stable is the survival placebo rate under other censoring patterns? The independent study leaves both questions open.
