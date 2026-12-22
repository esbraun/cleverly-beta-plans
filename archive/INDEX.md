# Archive index

Finished rows, newest first. A row's plan, reviews, progress notes, briefs and probes left the
tree when it closed; read them with `git show <commit>:<path>` at the commit in the last column
(`git ls-tree -r --name-only <commit> | grep -i <id>` lists them). The old TRACKER rows, study
queue items and log lines are in [tracker-history.md](tracker-history.md).

This list is frozen at 2026-12-22. `tools/plans.py close-row <ID>` now writes one file per closed row,
`closed/<date>-<ID>.md`, so rows that close at the same time do not conflict. The whole index is
`python tools/tracker.py --closed`, or [on the web](https://github.com/esbraun/cleverly-beta-plans/blob/tracker-view/ARCHIVE.md).
Dates are the day the row's last cleverly-tmle PR merged (UTC).

| completed | row | title | cleverly-tmle PRs | files at |
| --- | --- | --- | --- | --- |
| 2026-12-22 | X191 | Report degenerate negative controls accurately | #1245 | 6ff688f |
| 2026-12-22 | X304 | Distinguish gamma values in summaries | #1245 | 6ff688f |
| 2026-12-22 | X291 | Summarize warnings from learner-check refits | #1245 | 6ff688f |
| 2026-12-22 | X283 | Describe noise added at each visit | #1245 | 6ff688f |
| 2026-12-22 | X265 | Describe dependence in banded placebo reports | #1245 | 6ff688f |
| 2026-12-22 | X263 | Explain when a different classifier can receive a placebo verdict | #1245 | 6ff688f |
| 2026-12-22 | X262 | Reconcile the longitudinal placebo rejection count | #1245 | 6ff688f |
| 2026-12-22 | X195 | Offer valid risk pairs for survival E-values | #1245 | 6ff688f |
| 2026-12-22 | X200 | Stabilize mutual adjustment in exposure ranking | #1242 | bb09007 |
| 2026-12-22 | X272 | Keep point band status beside exported bounds | #1243 | 6ff688f |
| 2026-12-22 | X270 | Export longitudinal simultaneous limits | #1243 | 6ff688f |
| 2026-12-22 | X206 | Attribute dose band evidence to the joint calibration cell | #1243 | 6ff688f |
| 2026-12-22 | X205 | Keep dose band support with exported bounds | #1243 | 6ff688f |
| 2026-12-22 | X204 | Report dose band status in plot notes | #1243 | 6ff688f |
| 2026-12-22 | X229 | Check the reference distribution on repeated bands | #1240 | 6ff688f |
| 2026-12-22 | X196 | Give actionable continuous-dose mediation refusals | #1241 | 6ff688f |
| 2026-12-22 | X303 | Name invalid survival baselines | #1241 | 6ff688f |
| 2026-12-22 | X300 | Explain a Fay pattern mismatch | #1241 | 6ff688f |
| 2026-12-22 | X253 | Name both columns in a duplicate panel key | #1241 | 6ff688f |
| 2026-12-22 | X252 | Name the invalid mapped assignment probability | #1241 | 6ff688f |
| 2026-12-22 | X251 | Give workable advice for a missing adjustment | #1241 | 6ff688f |
| 2026-12-22 | X247 | State the outcome-bound requirement in cross-fitting advice | #1241 | 6ff688f |
| 2026-12-22 | X197 | Validate unused non-string column names | #1241 | 6ff688f |
| 2026-12-22 | X199 | Refuse unidentified blips under equivalent binary coding | #1239 | 1fdd329 |
| 2026-12-22 | X186 | Binary TMLE logistic bound | #1237 | 3860842 |
| 2026-12-22 | RERUN-RULE | Rerun studies only to fix them or when likely false | none | d9b0e74 |
| 2026-12-21 | X185 | Rare-cost ATE intervals | #1233 | aa04c34 |
| 2026-12-20 | X184 | Preserve distinct survival horizons | #1231 | 9ecd3ab |
| 2026-12-19 | X142 | Continuous-treatment densities and density checks at wide p (scaling review 2026-12-03) | #1184, #1187, #1189, #1190, #1192, #1193, #1194, #1195, #1197, #1198, #1210, #1211, #1213, #1219, #1226, #1228, #1230 | e1bc7d4 |
| 2026-12-18 | X141 | Wide dictionaries: adaptive TMLE, Riesz representer, blip projection (scaling review 2026-12-03) | #1185, #1196, #1206, #1207, #1209, #1222, #1223 | d330888 |
| 2026-12-18 | X165 | Learned regimens, separable effects, blip projections and the SNMM (adversarial audit, wave 4) | #1090, #1096, #1138, #1142, #1199, #1201, #1214 | 291f2c1 |
| 2026-12-18 | X169 | Survival C-TMLE, the risk-curve C-TMLE and SurvivalDRTMLE (adversarial audit, wave 5) | #1133, #1134, #1150, #1205 | 579b79c |
| 2026-12-17 | X179 | Nuisance validation tools (adversarial audit, wave 4) | #1157, #1169 | ba9ea23 |
| 2026-12-17 | X131 | Survival nuisance calibration: censored PIT (D-calibration) of the fitted survival and censoring curves, global then local, then longitudinal and continuous-longitudinal forms; TMLE estimators only (Eric 2026-11-30); scope `rows/X131/scope.md` | #981, #986, #1082, #1156, #1173 | ba9ea23 |
| 2026-12-17 | X170 | Continuous-time survival and competing risks (adversarial audit, wave 4) | #1135, #1191 | 3b49d2b |
| 2026-12-17 | X154 | Adaptive TMLE with external data, and adaptive IPTW (adversarial audit, wave 3) | #1047, #1063, #1185, #1196 | 880616f |
| 2026-12-16 | X171 | Continuous-time longitudinal TMLE (adversarial audit, wave 5) | #1144, #1180 | 6be4b1c |
| 2026-12-16 | X166 | Non-TMLE auxiliaries (adversarial audit, wave 5) | #1158, #1162, #1163, #1166 | cd919bc |
| 2026-12-16 | X143 | Sensitivity, balance and refutation at wide p (scaling review 2026-12-03) | #1048, #1068, #1159, #1176, #1182 | bad9539 |
| 2026-12-16 | X147 | Study API and data ingestion (adversarial audit, wave 1) | none | d48bafe |
| 2026-12-16 | X153 | Collaborative TMLE and DR-TMLE (adversarial audit, wave 3) | none | 6093982 |
| 2026-12-16 | X136 | Covariate-matrix copies, memory preflight and saved size on point-treatment routes at 1M rows x hundreds of features (scaling review 2026-12-03) | #1022, #1057, #1086, #1161, #1172, #1174 | 3d263a2 |
| 2026-12-16 | X182 | Catalog, support-label and docs cross-check (adversarial audit, wave 1) | none | 764f37d |
| 2026-12-15 | X158 | Dose-response curve and MSM projections (adversarial audit, wave 2) | #1030, #1043, #1078, #1122, #1151, #1167 | 67d3d5b |
| 2026-12-15 | X168 | Discrete-time survival and competing risks (adversarial audit, wave 1) | #1021, #1085, #1104, #1116, #1130, #1146 | 0ed75c5 |
| 2026-12-14 | RELEASE-0.2.11 | PyPI release | #1154 | 1fe29fb |
| 2026-12-12 | X164 | SDR and repeated outcomes (adversarial audit, wave 4) | #1093, #1101, #1148 | 57e4e73 |
| 2026-12-12 | X157 | Incremental and known stochastic interventions (adversarial audit, wave 3) | #1034, #1053, #1056, #1073, #1143, #1149 | 3dcb300 |
| 2026-12-11 | X161 | Learned and optimal treatment rules (adversarial audit, wave 4) | #1091, #1094 | ae78ed6 |
| 2026-12-11 | X167 | Deep LTMLE and the torch layer (adversarial audit, wave 5) | #1141, #1145 | a1ec91c |
| 2026-12-11 | X174 | Refutation: longitudinal and survival structural tests (adversarial audit, wave 5) | #1136 | 4aa05d4 |
| 2026-12-11 | Fix-21 | Continuous-time hazards fitted on the window the targets read (bug from X131 Part C P0: censoring fit read the administrative end of follow-up) | #1082, #1125, #1132 | dd96ef1 |
| 2026-12-10 | X148 | Result surfaces, summaries and saved artifacts (adversarial audit, wave 1) | #1015, #1025, #1110 | 3fc1353 |
| 2026-12-10 | X160 | Targeting curves, external scores and exposure ranking (adversarial audit, wave 3) | #1114, #1123, #1127, #1131 | 6e16818 |
| 2026-12-10 | X132 | Inverse-weight calibration and tested balance: binned inverse-weight identity and intervals on the balance tables, per mechanism and node; TMLE estimators only (Eric 2026-11-30); scope `rows/X132/scope.md` | #998, #1003, #1118, #1126, #1128 | ae1962b |
| 2026-12-10 | X173 | Refutation: generated-outcome tests (adversarial audit, wave 4) | #1121, #1129 | 920fa84 |
| 2026-12-10 | X152 | Point estimand extensions (adversarial audit, wave 3) | #1089, #1103 | e2b4197 |
| 2026-12-10 | X159 | Conditional effects and the EP learner (adversarial audit, wave 2) | #1027, #1036, #1040, #1092 | b70b0fd |
| 2026-12-10 | X183 | Shipped datasets and their truths (adversarial audit, wave 4) | #1116 | 8548108 |
| 2026-12-09 | X162 | Mediation (adversarial audit, wave 4) | #1095 | 5d856fc |
| 2026-12-09 | X5 | Natural and interventional mediation effects | #948, #983 | 5be9116 |
| 2026-12-09 | X2 | Replicate-weight designs | #951, #979 | 5be9116 |
| 2026-12-09 | X6 | Continuous-time survival and competing risks: what X91 part G left open (roadmap X6 (a) to (f)) | #657, #664, #723, #725, #730, #732, #744, #746, #751, #863, #871, #872, #891, #897, #966, #967, #987 | 5be9116 |
| 2026-12-07 | X177 | Positivity, truncation and balance (adversarial audit, wave 2) | #1037, #1046 | a353890 |
| 2026-12-07 | X156 | Continuous modified treatment policies and densities (adversarial audit, wave 2) | #1034 | 07b7407 |
| 2026-12-07 | X175 | Omitted-variable sensitivity and simulated confounding (adversarial audit, wave 2) | #1028, #1032 | 38b2c9e |
| 2026-12-07 | X94 | part D: opt-in improved Deep LTMLE joint fit (full-path targets, seed ensemble, stacked initial) and study S-d `deep-ltmle-stack` | #927, #934, #943, #953, #969, #1016 | 366f4a3 |
| 2026-12-07 | X150 | Point TMLE: core targets and targeting options (adversarial audit, wave 1) | none | 79d4bc5 |
| 2026-12-07 | X172 | Refutation: row-set and noise tests (adversarial audit, wave 1) | #1011, #1058, #1062, #1070 | 366f4a3 |
| 2026-12-07 | X163 | LTMLE: end of study, regimes, MSMs and panel ingestion (adversarial audit, wave 1) | #1009, #1014, #1020, #1066 | cf4ad48 |
| 2026-12-07 | X149 | Inference plumbing (adversarial audit, wave 1) | #1005, #1017 | 0a412a3 |
| 2026-12-07 | X155 | Riesz-representer TMLE, point and longitudinal (adversarial audit, wave 3) | #1035, #1050, #1051, #1052, #1054, #1055 | deb020c |
| 2026-12-07 | X181 | Plots: diagnostic displays (adversarial audit, wave 2) | #1033, #1068 (F4, X143) | 07b7407 |
| 2026-12-07 | X176 | Sensitivity bounds (adversarial audit, wave 2) | #1039, #1045, #1049, #1061, #1065 | 79d694a |
| 2026-12-07 | X180 | Plots: result displays (adversarial audit, wave 2) | none | 07b7407 |
| 2026-12-07 | X178 | Diagnostics core (adversarial audit, wave 2) | #1041 | 29284bb |
| 2026-12-07 | X146 | Learners, cross-fitting and the user-learner contract (adversarial audit, wave 1) | #1006, #1008, #1018 | 4c4a2cb |
| 2026-12-07 | X145 | Audit harness, composition fuzzer and support cross-check (adversarial audit, wave 0) | plans #1387, #1389, #1395 | 35c4265 |
| 2026-12-04 | X130 | Learner-assessment tools: let users judge their chosen nuisance learners on their own data or a semi-synthetic copy (faithful plasmode, a subsampling SE check against the influence-curve SE, prediction drift across subsample sizes (no fitted rate), overfit gap, outcome, density and ratio calibration, learner sensitivity, one summary call); scope in `guide/x129-assessment.md` section 4 | #950, #963, #964, #965, #972, #982, #990, #997, #999 | 48ba2db |
| 2026-12-03 | X135 | Pending R comparator runs of registered records (Eric 2026-12-02: keep the local queue moving): (1) `adaptive-iptw` `drtmle`, nothing to run (registered in `adaptive-iptw-pairing`; the pending label is Fix-7 part E's pointer); (2) `mtp-pricing-censored` `lmtp`; (3) `longitudinal-incremental` `npcausal`; (4) `mediation-static` `medoutcon`. Each runs reference-only on the local queue and never blocks a row | #993 | 1dcc7ae |
| 2026-12-03 | X139 | Cox hazard learner and continuous-time survival engines at 1M rows (scaling review 2026-12-03) | #992, #994 | a6e87fa |
| 2026-12-03 | X7 | Two-phase and outcome-dependent sampling | #985 | 3f90bc5 |
| 2026-12-03 | X91 | survival targets on as many shipped estimators as possible | #984 | 3f90bc5 |
| 2026-12-02 | X99 | History-dependent treatment effects by targeted estimation: (a) a targeted estimator of the blip at node $t$ as a projection on declared history features, (b) its interval and registered study | #974 | c8ebe3b |
| 2026-12-02 | R1 | Nested Riesz engine and initial catalog | #973 | 5d75a56 |
| 2026-12-02 | X94 | PyTorch training core in the optional extra `cleverly[torch]` and the Deep LTMLE joint learner; no nuisance learner (Eric 11-30) | #927, #934, #943, #953, #969, #976 | c4e2ef2 |
| 2026-12-02 | P1 | EP learner compositions: the compositions the shipped refusals name, and the EP rule interval with a declared sieve or learner | #701, #738, #750, #757, #773, #971, #975 | cc0585c |
| 2026-12-02 | X129 | Nuisance-learner policy: labels and studies stop certifying nuisance learners; users judge theirs with library tools (Eric 11-29) | #933, #938, #941, #954, #958, #959 | 0f97470 |
| 2026-12-02 | Fix-18 | Scale-policy standard error on the classifier ratio route: on longitudinal MTP fits (LTMLE and SDR) the SE of scale policies runs about 5% low against the density route on the same draws, while shift policies read 1.02 to 1.03 (found by Fix-9's pilot reading) | #935 | 3dd3159 |
| 2026-11-30 | X134 | Docs for the nuisance-learner policy (Eric 2026-11-30) | none | 2f3964f |
| 2026-11-30 | X11 (b2)(1) | the value of learned rules at more than two nodes (row 63; `rows/X11/` stays for row 63b) | #947 | 0116d85 |
| 2026-11-30 | X81 | AdaptiveIPTW follow-ups | #893, #902, #910, #917, #919, #925, #936, #939, #940 | 74813d6 |
| 2026-11-29 | X54 | Few-cluster intervals: parts (j), the stacked-family redeclaration, and (k), the arm-mean cells below the default floors | none | 2e67dd2 |
| 2026-11-29 | X75 | Data-tuned policies beyond the shipped tuned caps | #901 | 9665088 |
| 2026-11-29 | Fix-7 | study-design faults | #890, #895, #896, #898, #899, #900 | ab0b570 |
| 2026-11-29 | X80 | Ratio trimming on the hazard path | #892 | 819c094 |
| 2026-11-29 | X116 | Technical reference: method pages | #807, #808, #809, #810, #812, #891 | ec7b08b3 |
| 2026-11-29 | X128 | Rename `variable_importance` to `rank_exposures` (Eric 2026-11-29: "variable importance" reads as predictive feature importance). Not a roadmap item; code and docs only, no study rerun | #889 | c7e51e3f |
| 2026-11-29 | X125 | Registered study of variable importance | #875, #888 | b6a82ff |
| 2026-11-28 | X106 | Scaling and efficiency work from the 2026-11-14 assessment (plans #645, review procedure #646) | #684, #685, #686, #689, #692, #703, #713, #715, #716, #717, #718, #719, #726, #737, #739, #743, #794, #887 | b0e199f |
| 2026-11-28 | X122 | New tutorials for shipped methods that no example fits | #855, #856, #857, #861, #862, #879 | ff150d1 |
| 2026-11-28 | X121 | Policy, rule and effect-curve example notebooks, one notebook per part | #840, #841, #842, #843, #844, #845, #851, #853, #878 | f380210 |
| 2026-11-26 | X119 | Over-time example notebooks, one notebook per part | #816, #818, #819, #820, #821, #822, #848, #869 | ff663bb |
| 2026-11-26 | X120 | Survival example notebooks, one notebook per part | cleverly-tmle #846, #849, #839, #838 | 87cad6b |
| 2026-11-26 | X118 | Point-treatment example notebooks, one notebook per part | #826, #827, #828, #829, #830, #831, #832, #834, #835, #847, #852 | 1ec1134 |
| 2026-11-26 | X114 | New user-guide pages: variable importance, run time and memory, plots | #814, #817, #833 | 495916a |
| 2026-11-26 | X117 | Technical reference: evidence pages, navigation and a nuisance-learner page | #815, #824, #825 | b713798 |
| 2026-11-26 | X112 | User guide: analyses over time and survival | #788, #789, #797, #800, #803, #804, #811, #813 | 9087efb |
| 2026-11-26 | X113 | User guide: conditional effects and trials with external data | #792, #793, #806 | 4567fb4 |
| 2026-11-26 | X115 | Technical reference: shared inference, validation and scope pages | #795, #796, #798, #799, #805 | 2e823bf |
| 2026-11-26 | X127 | Docs kept current with every PR: a code-to-docs map, a PR docs-impact check with stated waivers, and a required pre-PR docs review (Eric, 2026-11-26) | #802 | 2b7e978d |
| 2026-11-26 | X111 | User guide: designs and estimands | #782, #783, #784, #790, #791 | 0c1dda52 |
| 2026-11-26 | X110 | User guide: intervals, assessment, sensitivity and refutation | #780, #787 | c815782 |
| 2026-11-25 | X54 | Few-cluster intervals for TMLE and LTMLE: remaining parts (a), (b), (c), (e), (h), (i) (Fix-4 delivered (d), (f), (g)) | #658, #670, #675, #680, #690, #729, #749 | a591619 |
| 2026-11-25 | X108 | Example notebooks: shared upkeep, word budget and freshness guards | #759, #760, #768, #778, #781, #785, #786 | fa0def4 |
| 2026-11-25 | X109 | User guide: capability map and configuration reference | #770, #774 | 188eafb |
| 2026-11-25 | X123 | Public API gaps the documentation needs | #761, #762, #763, #765, #769, #775, #776, #777, #779 | 763d2fbd |
| 2026-11-25 | Fix-20 | Treatment-model covariate screening: screens on treatment rather than the outcome, and keeps every covariate at the default min_retain=None | #772 | e35256d |
| 2026-11-25 | X107 | Front door pages: getting started and workflow | #754, #758, #767 | 63362ff |
| 2026-11-25 | X124 | Messages, docstrings and records that misstate the code | #755, #756, #764 | e1c6cc5 |
| 2026-11-25 | Fix-9 | MTP density-ratio tail weighting: the binned density route of the shift ratio (`HazardMTP` and the iterated-mean MTP path) mis-weights an unbounded dose's upper tail | #748 | 9ffab52 |
| 2026-11-20 | X104 | Assessment facades for fit results that have none: diagnostics, refutation and sensitivity rows for effect curves (CATE by EP and TMLE), the structural nested mean model, dose response and variable importance | #733 | edf0b3e |
| 2026-11-20 | Fix-19 | Silent undersizing in study calibration: `calibration_replicates` returns R = 400 when the pilot heterogeneity bound tau is large (about 0.1 or more), because the pooled quadrature evaluates the cell pass probability at negative SE ratios, returns NaN, and `nan < family_pass` is False (found by P1) | #731 | 4f5f3ea |
| 2026-11-20 | X101 | Assessment of continuous-time survival fits: diagnostics, refutation and sensitivity facades for the X91 part G result, which has none (the free functions raise `AttributeError`) | #671, #700, #727 | f75f1e8 |
| 2026-11-18 | Fix-3 | Wald intervals in small strata and sparse arms | #633, #637, #712 | 6019021 |
| 2026-11-18 | Fix-17 | Cox hazard fit on separated data: `CoxHazard`'s step-halving accepts a non-finite trial log-likelihood, so a separated fit ends with coefficients of about 160 to 240 instead of a reported, bounded fit (found by X106 K4/K7/K8) | #699 | 24763f9a |
| 2026-11-15 | X70 | Hazard targeting beyond a held baseline treatment | #638, #646, #652, #659, #661, #669, #677, #683, #694 | ec9823b |
| 2026-11-14 | X103 | Covariate balance over time (plots and diagnostics) | #678 | 883ce44 |
| 2026-11-14 | X100 | Plots for survival, adaptive and longitudinal fits: `curve` for a continuous-time survival fit (after X6 PR C), `overlap` for a treatment given at baseline and per time point (X92's open request), `learners`/`calibration` per node and the survival CTMLE selection path, continuous-survival `weights`, longitudinal `balance` (source read first) | #655, #663, #674 | cbd0204 |
| 2026-11-14 | Fix-15 | Assessment rows and bounds that disagree with the fit: marginal sensitivity limits on a normal quantile beside a t-reference fit; `marginal_bounds()` defaulting to the ATE of an ATT, ATC or ratio fit; `truncation_curve` rows of `SurvivalDRTMLE` and `SurvivalCTMLE` reading available where the call refuses; and the fit kinds the capability sweep lacks (the `UNSWEPT` map of Fix-14) | #656, #666, #668 | aa7fd40 |
| 2026-11-14 | Fix-16 | Weighted TMLE with a known treatment mechanism: with `treatment_probabilities=` and observation weights that depend on treatment or outcome, the clever covariate uses the design g0 instead of the weighted target's mechanism g_w = g0·E[w | #662 | 2bae095 |
| 2026-11-14 | X77 | Censored data for continuous-treatment modified policies | #667 | 55e7503 |
| 2026-11-14 | X35 | Efficient known-score ATT and ATC: the g-weighted plug-in at a declared mechanism, as an option on the known-mechanism ATT and ATC | #653 | 8477ef7 |
| 2026-11-14 | Fix-14 | Assessment and plot coverage of every estimator: a coverage test that fails when a result class, method, engine, target family, estimand or support-key value has no fit in the capability sweep; the plan and review templates ask for plot and assessment support | #648, #651 | b3eedab |
| 2026-11-14 | Fix-13 | Plot crashes and misleading refusals: `influence`, `weights`, `repeats` and `balance` raise AttributeError on fits they should draw or refuse (`repeats` on a cross-fitted LTMLE with `repeats=2`); `learners` rejects every longitudinal, hazard and adaptive fit; `overlap` refuses with a false reason; the module plot table is malformed | #649, #650 | 4094e40 |
| 2026-11-14 | Fix-5 | heavy inverse weights (`X40-sdr-heavy-ratios`, `mtp-pricing-calibration`) | #645 | d2cd5cb |
| 2026-11-13 | Fix-6 | DR-TMLE one-correct bias on the pooled construction | #643 | 6e6f66df |
| 2026-11-13 | Fix-12 | Markov window drops the held treatment: on a held design, `markov_order=` drops the node-1 treatment (its arm, rule or policy block) from every later node's outcome regression and censoring mechanism, although each identity node's arm is that treatment | #642 | 41dd50d |
| 2026-11-13 | Fix-11 | Seeded Super Learner candidates: `adaptive-tmle-selective` does not replay run to run | 639 | 6706e31 |
| 2026-11-13 | Fix-10 | Hazard step search reports false nonconvergence | #640 | 29057f8 |
| 2026-11-13 | Fix-2 | the other five `band-finite-sample` cells | #617, #629, #630, #634 | 8b252ef |
| 2026-11-13 | Fix-8 | X76 parts (a) to (g), studies of shipped options | #631, #635 | b851b77 |
| 2026-11-13 | Fix-4 | X54 parts (d), (f), (g), owner `F28` | #632 | 979f23b |
| 2026-11-12 | band-finite-sample | six-regimen band wave 2 (PR 1 #617 and the default band flip PR 2 #629 merged; Fix-2 archived) | #617, #629 | a591619 |
| 2026-11-12 | X97 | paired risk comparison of two external CATE scores, `assess_score(compare=)` (from the causaltune review) | #627 | 0cf9781 |
| 2026-11-11 | Fix-1 | Codex leftovers: CDR-008 support record on transformed repeated contrasts; Q2 wording | #611 | 329f5d8 |
| 2026-11-11 | X4-finite-sample | SDR `both_correct__n_2000` cell of `longitudinal-sdr` (fix with the SDR correction; n = 2,000 row stays red under `X39-below-tail-size`) | #617 | 329f5d8 |
| 2026-11-11 | RELEASE-0.2.3 | release 0.2.3 (adaptive TMLE and the Codex fixes) | #616 | 329f5d8 |
| 2026-11-11 | X93 | smooth dose-response curve for a continuous treatment, with the npcausal `ctseff` comparator (S2) | #587, #608 | 329f5d8 |
| 2026-11-11 | Codex review | external review fix groups A to D | #607, #610 and others (see `external-review/codex-deep-review-triage.md`) | kept in `external-review/` |
| 2026-11-11 | DOCS-X90-X91 | user-guide pages and tutorials for X90 and X91 (T1, T2) | #589, #593, #606 | 329f5d8 |
| 2026-11-10 | X90 | adaptive TMLE for a trial augmented with external data | #604 | 329f5d8 |
| 2026-11-10 | X96 | trim and differentiate the example notebooks | #590 | 329f5d8 |
| 2026-11-08 | X92 | plots and visualizations (`cleverly.plotting`), its examples and targeting curves | #563, #564, #566 to #568, #570, #572, #575 to #579 | 329f5d8 |
| 2026-11-07 | P1 | EP learner: CATE contract, EP learner, EP curve as the declared rule learner | #556, #558 and the PR-b and PR-c PRs | 329f5d8 |
| 2026-11-05 | X59 | long-horizon comparator parity for `LTMLE` and `SDR` | see the roadmap at `9de2da30` | 329f5d8 |
| 2026-11-04 | X11 wave 2 | learned-policy follow-ups, waves 1 and 2 (remaining parts stay roadmap item X11) | #546 to #549, #551, #553, #555 | 329f5d8 |
| 2026-11-01 | X14 comparators | R survtmle and tmle3 comparator registration | #541 | 329f5d8 |
| 2026-11-01 | X32a comparator | R ltmle comparator registration for `longitudinal-repeated-outcome` | #538 | 329f5d8 |
| 2026-11-01 | X33 | fitting options d, e, i, j and the survival-node-bounds study | #380, #540 | 669391b9e6 |
| 2026-11-01 | X31 | continuous vector components at a node | #335, #346, #536 | 669391b9e6 |
| 2026-11-01 | X32 | repeated-outcome curves (X32a, LTMLE) | #305, #538 | 669391b9e6 |
| 2026-10-30 | X69 | documentation review for new and changed methods | #518 to #528 | 329f5d8 |
| 2026-10-30 | X68 | worked examples for the shipped methods | #499, #502, #505, #507, #509, #511, #512, #515, #516 | 329f5d8 |
| 2026-10-25 | X89 | readable result summaries (`cleverly._summary`) | #474, #477, #478, #480 to #486, #503, #508, #514 | 329f5d8 |
| 2026-10-25 | X83 | DR-TMLE reduced-regression fold leak: foldwise reduced regressions by default | #492, #495 | 329f5d8 |
| 2026-10-25 | X82 | refutation and sensitivity checks for every estimator, parts A, C to J, SL, SP, SG, H (remaining parts stay roadmap item X82) | #434, #468 and the part PRs | 329f5d8 |
| 2026-10-24 | X88 | plain-language rewrite of the ten example notebooks | #455 to #470 | 329f5d8 |
| 2026-10-24 | X39 | longitudinal evidence over three to five decisions | #358, #475 | 329f5d8 |
| 2026-10-23 | X86 | tutorial notebooks show the X82 checks | #457, #469 | 669391b9e6 |
| 2026-10-22 | X84 | fold-leak audit of the other cross-fitted estimators (no leak found; no code change) | none | 669391b9e6 |
| 2026-10-22 | X21 | adaptive-propensity IPTW (with X34 folded in) | #395 | 669391b9e6 |
| 2026-10-22 | X79 | a `repeat_stability` control that can fail on its own | #387 | 669391b9e6 |
| 2026-10-21 | X32b | repeated-outcome curves for SDR and IPSI | #306, #354, #370, #382 | 669391b9e6 |
| 2026-10-21 | X30 | C-TMLE0 (`ctmleGlmnet` type 3) | #312, #378 | 669391b9e6 |
| 2026-10-21 | X16 | C-TMLE candidate sequences | #308, #376 | 669391b9e6 |
| 2026-10-21 | X40 | continuous-policy validation | #359, #377 | 669391b9e6 |
| 2026-10-19 | X46 | repeated cross-fitting for longitudinal fits | #372, #374 | 669391b9e6 |
| 2026-10-17 | X26 | plug-in omitted-variable limits with a declared parametric mechanism | #368 | 669391b9e6 |
| 2026-10-16 | X43 | categorical incremental policies | #367 | 669391b9e6 |
| 2026-10-16 | X58 | per-arm outcome-adaptive C-TMLE intervals with a parametric outcome | #314, #357, #364 | 669391b9e6 |
| 2026-10-16 | X44 | structural dynamic treatment effects (DynamicDML assessment) | #363 | 669391b9e6 |
| 2026-10-16 | X22 | targeting and fitting options (a to c, f to h) | #353, #361 | 669391b9e6 |
| 2026-10-16 | X45 | parametric forward-simulation g-formula | #352 | 669391b9e6 |
| 2026-10-16 | RM42b | support label, support rows, the refusal shift | #344, #347, #350 | 669391b9e6 |
| 2026-10-16 | X19 | incremental interventions over time | #342, #345 | 669391b9e6 |
| 2026-10-16 | 25a | owner `survival-ltmle-h3-finite-sample` (not a defect) | none | 669391b9e6 |
| 2026-10-15 | X42 | applied tutorials: sequential offers and sequential pricing | #315 and the pricing PR | 669391b9e6 |
| 2026-10-15 | RM47 | omitted-variable benchmark hand-off | #337 | 669391b9e6 |
| 2026-10-15 | RM46 | DR-TMLE known-mechanism support report | #322 | 669391b9e6 |
| 2026-10-15 | RM45 | three library defects found by X42a | #318 | 669391b9e6 |
| 2026-10-15 | RM44 | truncation curve and the declared-mechanism bound refusal | #311 | 669391b9e6 |
| 2026-10-15 | X41 | sequential g-computation and IPW baselines | #309 | 669391b9e6 |
| 2026-10-15 | RM42a | refusal reason codes and the comparator-backed label | #303 | 669391b9e6 |
| 2026-10-15 | RM39 | R-runner resilience | #272, #277, #281, #285, #304 | 669391b9e6 |
| 2026-10-15 | X14 | hazard-based and monotone survival | #310 | 669391b9e6 |
| 2026-10-14 | X29 | OAT C-TMLE strata and missing outcomes | #283, #294 | 669391b9e6 |
| 2026-10-14 | X4 | sequential doubly robust longitudinal | #284, #286, #292, #293 | 669391b9e6 |
| 2026-10-14 | RM43 | review of the inherited hard stops | #298 | 669391b9e6 |
| 2026-10-14 | X38 | long-panel adapter and policy history | #297 | 669391b9e6 |
| 2026-10-14 | B0 roadmap update | beta milestones and acceptance routes | #296 | 669391b9e6 |
| 2026-10-14 | RM41 | DR-TMLE bias with a boosted g and a wrong Q (a method property) | #291 | 669391b9e6 |
| 2026-10-14 | RM40 | DR-TMLE inference claim correction | #278, #282 | 669391b9e6 |
| 2026-10-12 | 8c | linear-remainder screen of the planned rows | none | 669391b9e6 |
| 2026-10-11 | X17 | OAT C-TMLE per-arm intervals (points only) | #279, #280 | 669391b9e6 |
| 2026-10-08 | X15 | known treatment mechanism | #276 | 669391b9e6 |
| 2026-10-08 | X13 | point-treatment survival | #270, #271, #274 | 669391b9e6 |
| 2026-10-08 | X12 | modified treatment policies beyond the additive shift | #269, #275 | 669391b9e6 |
| 2026-10-07 | F1 | stochastic categorical longitudinal policies | #268 | 669391b9e6 |
| 2026-10-04 | X27 | cross-fitted longitudinal MSM | #266 | 669391b9e6 |
| 2026-10-04 | X25 | cross-fitted clustered longitudinal TMLE | #265 | 669391b9e6 |
| 2026-10-04 | X24 | clustered intervals with unequal sizes and few clusters | #264 | 669391b9e6 |
| 2026-10-04 | X8 | stratified incremental and MSM targeting | #263 | 669391b9e6 |
| 2026-10-03 | F20 | missing-outcome PAR and PAF | #262 | 669391b9e6 |
| 2026-10-03 | X23 | DR-TMLE with a missing outcome and a missing treatment | #261 | 669391b9e6 |
| 2026-10-03 | F4 | multi-arm missing-outcome DR-TMLE | #260 | 669391b9e6 |
| 2026-10-03 | X18 | natural-extension reviews | #259 | 669391b9e6 |
| 2026-10-03 | X20 | contrast and test conveniences | #258 | 669391b9e6 |
| 2026-10-03 | RM36 | inference outputs without a registered study | #257 | 669391b9e6 |
| 2026-10-02 | RM37 | refusal texts | #256 | 669391b9e6 |
