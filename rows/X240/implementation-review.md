Merge after fixes (no implementation findings). External checks pending.
Blocker 0, major 0, minor 0, nit 0.

Reviewed X240 rev 2 against bdeda5662..4edd4d4af, including the last summary assertion change.

## Verified, no finding

- Both rows reuse the primary target list. The test independently pins the four names and both primary and calibration declarations. No declaration, threshold, exception, study result, owner or pre-existing test assertion was relaxed.
- Direct mixed RR and OR share P2, but only RR passes the new target check. The same check runs for withheld point records and after sparse restamping. Conditions and diagnostic evidence accumulate separately from the positive row evidence. The row and its limits survive a target failure.
- The arm lookup uses the actual coded labels. The ratio path resolves ordered inputs and reference before applying the display name. OR named rr, reverse RR and arbitrary smooth contrasts cannot borrow support. An RR named or keeps its measured status. The ordinary and longitudinal sibling paths have no case-control row to trigger the restriction.
- Derived bootstrap support uses the same identity and keeps stricter parent reasons, including the percentile rewrite. The synthetic test exercises attachment only. Sampling-design fitting still refuses bootstrap. No statistical calculation, nuisance choice, learner read, fold handling or refusal changed.
- The matched checks distinguish raw set count and effective tier, probe the row independently of leverage, check actual sparse status and retain X151-F5. Estimated prevalence and a below-floor fit stay outside the row. The final summary and frame assertions require the complete five-target mapping.
- The five edited pages distinguish measured targets, matched limitations and pending evidence. No new plotting or assessment surface, exemption, docs map change or waiver in this diff.

## Scope

Static review only by assignment. GCP tests, mutation checks, sweep and docs impact were not run locally. Numerical artifact reconciliation belongs to the separate statistical review.

## Findings

None.

## Documentation impact review

The required inference and results-assessment pages describe unchanged
variance, status and export behavior. The body waives both with these
reasons. The reference index changed. The four advisory pages need no
correction. The review found one major omission under the nuisance standard.

| Finding | Remediation |
| --- | --- |
| The evidence page describes logistic learners without explaining who must validate them. | Adopted at e2600091b. Both evidence pages and the delivered roadmap now direct users to learner validation tools. |

A fresh review verified the three links, the model descriptions and the
guidance at e2600091b with no findings. Docs impact passed with the draft
body. Repeat after finalizing the body or pushing more changes.

## Test and documentation remediation

| Finding | Fix and verification |
| --- | --- |
| The labelled-arm test classified expanded display names. Its bootstrap assertion required a shared warning to remain contiguous with each restriction. | At 86e60e139 use the resolved fit request and pin Design I. At 205c312a4 require both count and prohibition pairs and the exact shared qualification once. On GCP this test fails on bdeda5662 with a supported OR and passes on the branch. |
| Matrix policy parsing carried a gated label into reporting studies. | At 004908e7f label the two smaller studies reporting. A fresh review of both fixes found no weakened tests, policy changes or incorrect claims. |
| The prose gate flagged a long paragraph. | At 8ee9169bd separate the designs and keep the claims. All 25 prose checks passed on GCP. |

## Final integration at 67cde0106

The prose split made the rerun notice a standalone paragraph. The pending
ledger test caught the missing links. Both reports now link from that
paragraph at 95ac4fadc. Fresh review confirmed unchanged figures and correct
links. All six affected checks passed. Strict Sphinx HTML passed.

Library #1263 conflicted in bootstrap attachment. A fresh review verified
that the merge preserves both the target name and missing arm count reasons
and keeps the inference waiver accurate. No findings.

On GCP, with all canonical files present, the integration run at 67cde0106
passed 1,457 tests with 32 skips. It used Python 3.13 in the locked dev and
docs environment with four pytest workers and loadgroup scheduling.

```sh
python -m pytest -q -n 4 --dist loadgroup --tb=short tests/unit/test_case_control_known_prevalence_design.py tests/unit/test_case_control.py tests/unit/test_weight_calibration_case_control.py tests/unit/test_arm_leverage.py tests/unit/test_arm_leverage_derived.py tests/unit/test_derived_scale_and_bootstrap.py tests/unit/test_support_*.py tests/unit/test_method_evidence.py tests/unit/test_reruns_pending.py -k "test_support_ or test_arm_leverage or test_derived_scale_and_bootstrap or case_control or case-control or implementation_matrix or reruns_pending"
```

The six original-source failures cover direct and derived OR at each Design I
count, the matched gate and labelled arms. Mypy passed on 369 files, strict
Sphinx HTML passed, prose had no new findings, and changed-file Ruff and
docs impact passed. The initial broad check lacked replicate files. A
separate complete-data all-study check on the earlier branch reached 31%
before cleanup. It supplies no full-suite verdict. Use the PR CI shards.

## Shared outcome-tail grid

PR #1275, CI 51209178444, 3.11 every shard 4/6, job 158172582926
failed test_registered_arm_keys_keep_their_rows_and_point_support. It asked
for point support without a target. That must fail closed for case-control.
At 51cec43b2 the shared test names RR for both measured controls. It also
checks experimental unnamed point and Wald requests with no positive
evidence, retained limits, one binary qualification and both exact row IDs.
Fresh independent review found no issue. All 69 keys and the original
coverage checks remain. Changed-file Ruff, formatting and docs impact pass.
No source or study change. Require the replacement CI run to verify the grid.

## Final sync verification

The full-data GCP check at f5c4719c8 caught a missing row in the study
limitations table. At dac0f128d all seven limitations appear, including the
three Design I calibration exceptions. Fresh review checked their exact
bounds, the original order and the untouched grid. 132 checks passed,
32 skipped, and strict HTML passed.

GitHub reported a conflict with #1278. At ed072c985 a fresh reviewer
verified derivative checks, case-control aliases, additive reasons and
sparse paths against both parents. The neighboring derivative method
reference has a test inventory owned by X273. X240 changes none of it.
Verified on GCP with the full canonical inputs, locked Python 3.13 and
the same worker and thread settings as before. Add the outcome-tail grid,
derivative support and prose modules and their selectors to the command above.
1,511 passed, 32 skipped. Mypy passed on 369 files, prose and strict HTML
passed. Ruff, formatting and docs impact passed. The VM was deleted and
matching instance and disk counts were zero.

## Cluster qualification integration

CI 51262768930 passed at ed072c985. GitHub reported a conflict with #1269.
At 3893eae5e the merge keeps the case-control shortfall and row, then adds
the cluster condition to the combined support. Independent review verified
both restrictions and identified broad contrast wording in the data design
guide. At 5168257b6 a matched regression checks the binary and cluster
qualifications appear exactly once on each derived ratio. At 6d6e42470 the
guide names the measured targets, transformations, matched requirements and
the three Design I exceptions. Fresh review verified these assertions and
claims and the unchanged thresholds. Changed-file Ruff and docs impact passed.

## X271 integration repeat at f1d36e970

Clean. Blocker 0, major 0, minor 0, nit 0. Static review against 6d6e42470 and dc95503af following the prior implementation review and remediation. No local test run.

- The merge drops the old display-name proxy. Both combination steps resolve selected arms independently of the output name. The case-control restriction gives the unmeasured OR reason and preserves sparse diagnostics. The fitted procedure separately verifies the actual RR interval. Neither check substitutes for the other. The labelled-arm map is still needed for individual records.
- A reverse RR requires signed log estimate and curve, matching variance and reference, and inverted endpoints. Missing requested reports fail closed. An unrequested native RR can be rebuilt from saved draws with leverage then case-control mapping. Arbitrary callbacks cannot borrow a target by name.
- Bootstrap target selection survives the percentile reason rewrite. The final procedure check removes positive attribution while retaining input row names, limits, count diagnostics and the unmeasured OR reason.
- Shared test changes are justified. The reciprocal check adds numerical invariants, the bootstrap and custom checks pin the absence of a claim, and the matched comparison supplies the actual operation and independently checks the OR restriction. The outcome grid retains both designs and negative unnamed controls. The inherited tier and scale entries cover the new evidence and fit tests and the builder carrying the shared family. No weakened floor, threshold, study change or new unpinned bypass in the integration.

