# D independent challenge of the ordinary arm means

Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. I read the earlier audit findings, implementation, studies and limits before consulting the current auditor's reproductions. The independent test is frozen in [the brief](../briefs/D-few-review.md) and [the public probe](../probes/D/few_review.py). The [GCP transcript](../runs/evidence/few-review.jsonl) is in plans commit `65dbfae80f4`.

**Disposition.** Confirm S1 for T04 arm intervals. Recommend an experimental label for each arm regardless of the request spelling until the fold-targeted binary study tests those intervals. Preserve the ATE control. Reject S1 for missing T11 arm evidence in the tested designs. Report the incorrect evidence attribution separately as S3.

## Independent public reproduction

The lead ran `python -u -B -I probes/D/few_review.py "$root"` on GCP. The probe used seed 725129 + J (J=0 for independent rows), fit seed 0, one draw per design and no coverage simulation. Each configuration issued pointwise intervals for both arms and the ATE. All seven warning lists were empty. The table describes the single-arm requests and a separate ATE request. The text in parentheses identifies the experimental status.

| Transcript lines | Mode | ey1 | ey0 | ATE | Reference df |
| --- | --- | --- | --- | --- | --- |
| 1–16 | T04, n=1,000, two folds | supported | supported | supported | none |
| 17–32 | T03.binary, same data, pooled update | supported | supported | supported | none |
| 33–48 | T11.in_sample, J=20 | experimental (sparse) | experimental (sparse) | experimental (sparse) | 18 |
| 49–64 | T11.stacked, J=20 | supported | experimental (sparse) | experimental (sparse) | 18 |
| 65–80 | T11.fold_evaluated, J=20 | supported | experimental (sparse) | experimental (sparse) | 15 |
| 81–96 | T11.in_sample, J=10 | experimental (cluster floor) | experimental (cluster floor) | experimental (sparse) | 8 |
| 97–112 | T11.stacked, J=10 | experimental (cluster floor) | experimental (cluster floor) | experimental (sparse) | 8 |

T04 issued range-logit intervals for ey1, 0.552650 [0.509613, 0.594912], and ey0, 0.342119 [0.297878, 0.389287]. The supported ATE was 0.210532 [0.149844, 0.271219] on the identity scale. Each cited only `fold-targeted-cvtmle`. The ey1 reason said “Row T04 covers this configuration” and gave the generic learner-rate caveat, with empty limits. The pooled update changed the row and both estimates (ey1 0.550648 and ey0 0.335829). That arm of the probe tests dispatch. The T03 primary used ten folds (`docs/technical-reference/method-evidence/fold-evaluated-point-treatment-cv-tmle.md:3–29`).

At J=20 the two supported ey1 estimates were both 0.474796, with intervals [0.221121, 0.728471] stacked and [0.200721, 0.748872] fold evaluated. Both cite only `clustered-few-cluster-tmle` and disclose the pending rerun under limits. All clustered ATE controls in this independent draw read `sparse_arm_plugin`, so they cannot serve as positive label controls. At J=10 the four arm statuses were `few_cluster_estimand_plugin`, as expected below 15. Stacked ey0 carried X54 alone. The other three also cited F44, so those three do not isolate the cluster floor.

Across seven modes all 35 comparisons (two single arms versus levels, two versus joint, one ATE versus joint per mode) had maximum absolute difference 0 across point, variance, influence curve and both endpoints. Status, df and interval scale matched throughout. All 35 planted +0.01 location changes were detected. This establishes interchangeability on these draws and tests the comparison itself. It gives no coverage estimate.

## What the studies measure

The user guide asks whether a simulation checked coverage for the kind of interval, fit and question and says the label names the study (`docs/user-guide/reading-output.md:228–241`). The estimands page lists both one arm and all arms (`docs/user-guide/estimands.md:36–52`). The implementation maps a single arm to `ey1` or `ey0` (`src/cleverly/study.py:4926–4934`). In `src/cleverly/_support.py:1902–1907`, all three spellings and the ATE use P1. This makes the measured estimand decisive.

* **T04.** `src/cleverly/_support_rows.py:393–401` assigns all P1 the single study. `tests/studies/fold_targeted_cvtmle.py:38–42,181–194` specifies `SUPPORTED = ("ate",)`, with two folds and both switches on. `tests/canonical/zepid_cvtmle/summary.csv:1–3` reports only the binary ATE at n=1,000 (1,600 draws). The inherited properties use bounded continuous laws and the ATE default (`tests/studies/fold_targeted_cvtmle_properties.py:24–32,44–57`, `cvtmle_properties.py:41–75,92–104`, `evidence/properties.py:255`). The explicit limitation in `docs/technical-reference/method-evidence/fold-targeted-point-treatment-cv-tmle.md:166–171` says the study reports one estimand. A user whose arm's support record claims coverage and lists no limit would need to find that page. A different intervention in learned-rule compositions and the pooled update in T03 cannot supply this evidence. Computing mean components for a difference supplies no arm-specific coverage statistic. The public bounded level and difference have different interval construction (`src/cleverly/inference/influence.py:1927–1967`). No claim about actual undercoverage.
* **T11.** Refute the assertion that the arm means were never measured. Keep a citation discrepancy separate, at most S3 on this evidence. `src/cleverly/_support_rows.py:483–505` cites the older clustered study. Its point fits return only ATE (`tests/studies/clustered_few_cluster_properties.py:214–228`). The record warns of a pending rerun as does `docs/technical-reference/method-evidence/clustered-few-cluster-tmle.md:3–5`. Crucially, the registered **few-cluster-point-estimands** study remeasured both arm means after the cluster and leverage changes. See `docs/technical-reference/method-evidence/few-cluster-point-estimands.md:88–117`, `tests/studies/few_cluster_point_estimands.py:77–90,107–117,246–254,605–637,741–779` and `few_cluster_floor_tmle.py:303–311,524–567`. The earlier **few-cluster-arm-means** study also explicitly evaluated them (`tests/studies/few_cluster_arm_means.py:113–129,661–705`). Both are floor studies. `src/cleverly/_support_rows.py:8831–8849` explicitly says neither licenses a row. There is a gap between what the cited licensing study checked and what the separate floor studies checked. The latter are material evidence on the actual question. A maintainer should qualify the T11 provenance and explicitly reconcile the license with these rows. Replacing the citation as if the floor studies already licensed T11 would misstate the registry.

The regenerated record supports the following direct check at J=30, n=300, five folds where relevant. These are the committed estimated-mechanism, `plain`, `equal10_arms`, `t_reference` positives (8,000 draws each). All six read pass. Each pair is ordered ey0, ey1.

| Mode | `tests/canonical/few_cluster_point_estimands/properties.csv` lines at 30 | all-draw coverage | lines at 20 | corroborating `few_cluster_arm_means/properties.csv` lines at 30 |
| --- | --- | --- | --- | --- |
| in sample | 23654, 23969 | .95925, .959875 | 23649, 23964 | 2021, 2201 |
| stacked | 73244, 73559 | .964125, .964625 | 73239, 73554 | 3811, 4031 |
| fold evaluated | 5845, 5985 | .963625, .9635 | 5840, 5980 | 1482, 1552 |

These positives include all requested draws. They do not certify coverage conditional on passing the sparse-arm guard. The regenerated record documents uninformative controls on some keys and over-wide intervals owned by X151-F5. The separate `sparse-arm-support` study reads clustered cells, but its `_mix(30, ...)` sets 30 high-propensity clusters in a larger design (`tests/studies/sparse_arm_support_laws.py:11–15,44–47,71–81`). The 20 and 30 cluster positives above give the direct comparisons.

## Why joint fits matter

The estimator solves for a mean group before reporting targets (`src/cleverly/estimators/tmle.py:8779–8843,10093–10128`). Both arm spellings read the same targeted arm, curve, level scale and arm-specific mask (`src/cleverly/targets/builtin.py:622–641,1110–1137`). `src/cleverly/estimators/_arm_leverage.py:173–180,303–323,397–426` indexes the correction by estimate. The sparse-arm effective count can disqualify an in-sample estimate below 160 even at J=30, and an arm and ATE can receive different labels.

I checked [the original examples](../runs/evidence/arm-scope.jsonl), lines 8–12, seed 78021. The joint T04 fit issued supported ey[0] and ey[1] with no limits and refused the RR control. The separate public requests reproduce the issue on the binary study law with generated folds. The original J=30 example issued a supported in-sample ey[0] of 0.506981 [0.412194, 0.601768]. Its ey[1] and ATE were experimental at about 132 effective rows. In stacked and fold-evaluated mode both arms and the ATE were supported. No warnings appeared. The independent J=20 example does not reproduce supported in-sample status, but it shows exactly matching arm calculations across request types. The relevant J=30 simulations above directly address the original target and design class. Neither those examples nor the probe imply that the studies matched every covariate law or propensity fit.

## History and scope

X182-F8 concerns the missing large-cluster in-sample row. X182-F13 and X151-F1 concern imbalance and dominant clusters. X151-F5/F18 concern sparse arms. The independent clustered examples hold cluster sizes equal and make no coverage claim. X150-F3 is about repeated splits and bands. None addresses T04 issuing a supported pointwise arm interval. The T03 secondary citation is independently checkable and does not repair T04.
