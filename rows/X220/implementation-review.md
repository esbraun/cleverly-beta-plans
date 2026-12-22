merge after fixes

Blockers 0, majors 1, minors 0, nits 0.

Reviewed audit/x220 at 6b001f9b320 against 67e12827d41 and X220 rev 2 at 04b4183f67f1, including scope and both adopted plan-review changes. No accepted deviations.

## Verified, no finding

- The six entries in _support_rows.py agree with point_survival_properties.py:125–128,185–188,303–304,525–526 and full_refit_bootstrap_properties.py:172–184,318–325. The added G11 cell records existing percentile evidence. No fit key, general kind, learner gate, estimate, study or artifact changed.
- Traced the three construction sites in longitudinal/estimator.py through _qualify_restricted. The statistic, signed coefficients, normalized node and time, full grid, per-decision binary codes, single event and live kind, evidence and cell are required. Unknown plans fail closed. Static rejections include duplicate and switched arms. A four-decision unit grid permits the one-past-last restriction. Competing causes and non-unit grids cannot inherit calibration.
- On the seeded G14 pair the signed differences round to 0.151706 and 0.261188 at 4 and 5. Only 5 qualifies. Bypassing the finisher in memory failed the horizon regression. The independent fourth risk and curve witness checks signs, SE and limits. Both stored and computed paths retain all 15 parent records and the populated simultaneous family. A level cannot inherit difference evidence.
- Renamed, filtered and serialized reports read the qualified estimate. Rebuilt draws check saved weights and preserve splitting restrictions. Mixed bound replay now checks each fitted row independently and preserves experimental records. The fitted-bound equality and off-bound truncation checks cover supported siblings. Searched all restricted kind call sites and replay callers.
- Distinct asymmetric draws test reflected percentile endpoints. Only G11 always-1 at 5 and its one-event reflection qualify after parent checks. A failed draw disqualifies the interval while the Wald estimate stays supported. The G11 Wald difference has no percentile license. BCa keeps its kind gate.
- The only test edit is test_restricted_mean_estimand.py. The helper needs integer node input for the wide path. The parameterized four-node test retains both prior positives and adds negatives on the same fits. No shared test, allow-list, matrix, exemption, floor or threshold change. The diff's learner read supplies a declared fixture. No new nuisance implementation, tracking or certification. No compatibility, provenance, numpydoc, version or float tolerance issue found.
- The six changed pages and docstrings distinguish the measured designs, intervals and reflections. Docs impact passed with the three individual waivers in pr-body.md. longitudinal.md concerns data layout, longitudinal-plans.md defines interventions and longitudinal-estimators.md describes estimators. None makes a restricted mean calibration claim. No map change.
- 18 selected restricted mean tests passed on Windows, including actual band, mixed replay, serialization, row mutations, grids, arms and bootstrap controls. No study run. Stopped the broader sweep and plot matrix command at 41% on coordinator request within the test time limit. No failure observed in that partial run. The coordinator owns verification of the separate default-backend failures before merge.

## Findings

1. **Major. Explain learner validation.** Same issue as docs-review.md, counted once here. At the pinned head, docs/user-guide/survival.md:58–65 discusses fitted and default models without directing users to validate them. docs/technical-reference/longitudinal-tmle.md:226–231 describes diagnostics without explaining who chooses and validates learners. The method-evidence pages full-refit-bootstrap-and-derived-contrasts.md:23,194 and point-treatment-survival.md:60 describe study learners. Under guide/science.md point 4, tell readers that they choose and validate learners, including defaults, and link each page to the relevant validation tools. The label cannot establish a learner’s suitability for new data. Check those links after remediation.

## Remediation

| Finding | Fixed in library commit | Reason |
| --- | --- | --- |
| 1 (major, shared by both reviews) | `508e3cd0c9e` | Under the nuisance standard, readers choose and validate their learners, including defaults. The survival guide gives a cross-fitted calibration check. The longitudinal reference and both study pages distinguish interval evidence from learner validation. The index and evidence manifest make that distinction when interpreting study results. All six link to the learner checks. |

Documentation only. No change to theory, statistical claims, support criteria, estimates,
study design or recorded results. No study rerun or provenance change is warranted. A repeat
review is required because the finding was major. See [documentation checks](docs-review.md#remediation)
for the focused verification. The combined checks remain with the coordinator.
