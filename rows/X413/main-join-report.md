# X413 main join

## Open questions and limits

- X438 is absent from pinned MAIN. Should the mirror-image restricted mean repair be joined separately? Its row names PR 1419 as pending. The only MAIN change to test_restricted_mean_estimand.py reads private draws. I kept the specified parents. See evidence/main-join/history.sh and history.txt.
- X403 hides inference on a public split. I read “all its splits” as evaluating every draw under X413 section 2a. The combined estimate still requires crossings on at least half the shown draws, with the median hidden-variance rule. An any-draw trigger would change a reviewed threshold.
- The reader scan found 528 files. I used the permitted cut and the local CPU budget. Remaining coverage is listed in evidence/main-join/selection.txt. No study, registered draw or notebook ran. No registered cell changes from these resolutions.

## History and conflicts

The fork is 4c56fd8fd. First-parent merges in order were 902f7b9cf X385, 07e3ea451 X439, ab77b50bc X417, 23fa09e1d X403, 1ba357ec7 X399 and 283c6af01 X421/X422/X423/X429/X432/X437. Shared paths are in shared.txt. X413 was already reviewed, so I tested the join and did not repeat the original build or study mutations.

| Joined file and line | BASE intent, MAIN intent and resolution |
|---|---|
| docs/development/releases.md:9,57 | Keep the caution exports and removed warning alongside positive-weight rules and split points. Direct readers to combined cautions. |
| docs/technical-reference/cv-tmle.md:809 | Keep BASE's headline and leverage explanation. MAIN removes split intervals. The explanation applies to the named report. |
| docs/technical-reference/dose-response.md:331 | Keep BASE's floor comparison and MAIN's nonzero kernel weights and equally counted positive-weight rows. |
| docs/technical-reference/point-treatment-tmle.md:3699 | Keep the studied shift example and MAIN's positive-weight range and fraction. |
| docs/user-guide/longitudinal-estimators.md:804 | Keep the guidance on where to check cautions. MAIN's public draw gives descriptive points, so readers check the combined result. |
| docs/user-guide/longitudinal.md:101 | Keep MAIN's at-risk positive-weight requirement for atoms and BASE's fixed-weight guidance for estimated weights. |
| src/cleverly/sensitivity/_objects.py:420,498,529,563 | Keep BASE's caution and assumption arguments and storage. Remove the obsolete withheld argument and its docs with MAIN's new tilted limits. |

## Added wording and statuses

Locations below use MAIN lines except where marked joined. The full added-line inventory is in main-audit.txt. The two other audits cover the branch and joined repeat references.

| Text or finding | Place | Caution and reason |
|---|---|---|
| “evidence label” on the combined estimate | releases.md:41 | Combined findings only. No study label. |
| “one split”, no interval or evidence label | longitudinal-estimators.md:811, inference/results.py:2421, estimators/_nuisance.py:1348,1362, longitudinal/blip.py:2744 | None. A descriptive spread has no interval. |
| “without an interval, test or evidence label” | longitudinal/estimator.py:2270 and structural.py:1652 joined | None on a split. The repair commit points to combined cautions in both docstrings. |
| “diagnostics only at two to four folds”, source_status | _summary/vocabulary.py:6251, estimators/_nuisance.py:1343, collaborative-tmle.md:1253 | None. A raw diagnostic describes the calculation. |
| Private statuses and public points | architecture-invariants.md:396, longitudinal-tmle.md:3868 | None for the view. Private draws keep their own statuses and feed the combined estimate. |
| “The label reads it” | dose-response.md:330 | few_rows at the existing window floor using the smaller of positive rows and node Kish. |
| “A supported shift” | point-treatment-tmle.md:3715 | None for being studied. The range warning uses positive weights. |
| “supported source level”, supported and unsupported masks | interventions/policy.py:3251, estimators/tmle.py:9139, targeting.py:524 | None. These describe possible assignments or positive mass. |
| “No row with positive weight”, zero entries and dose restrictions | estimators/tmle.py:9129, longitudinal/ratio_trim.py:261, dose-response.md | None added. Refusals and trimming warnings retain their own meanings. |
| Constant level, unresolved loading or failed replicate | releases.md, technical-reference/point-treatment-tmle.md and validation-methods.md | None on withheld intervals. Existing restored constant-level intervals keep few_events. |
| “targeted_descriptive”, earlier withheld limits, very wide limits | sensitivity/_objects.py:420, validation-methods.md:4303–4338, method-evidence/missingness-tilt.md:9 | No automatic experimental mark. X399 carries the inputs' findings and assumptions. Evidence classifications stay under the mapping. |
| Policy plus odds tilt | X439 g-formula | None solely for this combination. The existing fit checks apply. |

No added public “experimental” label was found. The old few_responders state is gone from live tilt output. The historical study reader and its synthetic miss test still use it at tests/studies/missingness_tilt_inference.py:378 and tests/unit/test_missingness_tilt_inference_design.py:389. The release and guide explain the former notice. I preserved the historical scoring test.

## Comparisons

- compare.py and check.py compared 75 estimates plus one tilt table on 16 fits. MAIN matched every checked point, standard error or diagnostic spread, available limit, variance, curve byte digest, status, internal label and bootstrap interval. BASE matched every checked summary, caution, assumption and warning. See comparison.txt and the three JSONL files.
- Only repeated AdaptiveIPTW differed numerically from BASE. Its three points, diagnostic spreads and curves follow MAIN's X429 change to solve in rescaled units. No reported interval changed there.
- counts.py added 18 zero-weight rows with new cluster IDs. The four joint checks retained nine non-events, small arms of 20 and effective cluster counts of 10 or 16 where applicable, including saved and retargeted results. Fold counts use positive rows in inference/_readings.py:75, follower and event masks at 145,201. Dose windows use the positive mask in estimators/dose_response.py:2199,2253. I did not exhaust every option product.
- Public split fields match MAIN. No added X413 source or test call used a public split for private inference. X403's split and retarget checks passed.

## Commands and last lines

All pytest runs excluded whole_family, level_pair_reader and shared_follower_difference. Scripts, node lists, outputs and command tails are in evidence/main-join/.

| Command or check | Result |
|---|---|
| py_compile on AUTO sensitivity conflict | SyntaxError at the conflict marker |
| pytest test_tilted_attributable.py::test_two_successes | MAIN passed, absent on BASE, join failed for the removed OutcomeTailWarning. At line 46 require exactly PositivityWarning and verify inherited findings and assumptions. Seven focused checks passed. |
| pytest on few_folds, tilted_attributable, policy_ratio_interval, gformula_policy_tilt, point_arm_weight | 252 passed, 67 warnings in 76.37s |
| pytest on counts, replays, saved fits, retarget, bootstrap and restricted mean spacing | 17 passed, 5 warnings in 21.20s |
| Shared run, then selected readers and guards | Stopped after 85 passes, then 60 passed, 1 failed, 1 skipped. All 20 shared unit files sampled. Torch absent. Summary coverage interrupted and survival CTMLE guard unreached. |
| Structural split spread | MAIN passed. BASE and join wrapped “of 11 splits” over two lines. tests/unit/test_structural_repeats.py:243 now checks the complete header plus wide rendering and retains the numerical spread check. Both repaired tests passed in 1.59s. |
| CLEVERLY_TEST_TIER=static pytest -q tests/unit | 2 failed, 12507 passed, 1 skipped in 317.46s. Both ledger failures lack continuous_time_longitudinal/longitudinal-rows.csv.gz in the lean tree. |
| ruff check . and ruff format --check . | All checks passed. 4177 files already formatted. |
| mypy src | Success, no issues in 416 source files before final docstring and test edits. Redundant repeat interrupted for budget. |
| tests.docs_impact against MAIN | FAIL then PASS with body.md waivers for release history, private categories and the documented interval_note property. impact.py scopes Git away from canonical data. Prose checked on all six pages. |
| git diff --check AUTO HEAD | clean |

The static and impact runs preceded the final docstring and structural assertion edits. Full study-artifact checks including X399 rows, the full memory and reader suites, the docs site build and notebook regeneration remain unchecked. No new test module, tier, docs route or CI allocation was added.

## Stored notebooks

All 28 tutorial outputs equal BASE and need review on regeneration for the switch. No notebook changed from BASE. The scan found old wording in 26. Learner-choice and point-treatment-tmle have no literal hit and are included for output review only. See notebooks.txt for counts.

collaborative-tmle, conditional-effects, cross-fitting, discharge-to-readmission, dose-response, exact-event-times, interventions, learner-choice, longitudinal-survival, model-based-over-time, msm-projections, plots, point-treatment-tmle, population-impact, randomized-pilot, ranking-exposures, sampling-weights, schedules-and-intensity, separable-effects, sequential-offers, sequential-pricing, subgroup-effects, survey-nonresponse, treatment-rules, trial-with-external-data, twins-causal-inference, two-decision-rules, weekly-outcomes.
