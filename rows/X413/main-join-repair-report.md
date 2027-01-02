# X413 main join repair

The files named below under `evidence/main-join/` and `runner-brief-main-join.md` belong to the repair run and were not kept, except those already in this folder. The whole suite in a full checkout and the rerun of all notebooks replace the follow-up that the brief lists. BASE is fe1da10d.

- Google follow-up in runner-brief-main-join.md covers unfinished checks.
## Findings and scope

- The reviewer abbreviated Settings. The printed text is “Declared known (no learner fits them, and no limit moves a declared value itself): A, C2, C3, C4, C5.” C1 is estimated. The test reads the list across the line wrap.
- Both notebooks need refreshed stored output. Keep both semantic checks. No notebook was edited or executed.
- TWINS, tutorial_semantics/twins_causal_inference.py:411. The check expects four negative intervals ending in df ≥ 30. The source ends at df. Stored rows still end in “experimental” after 946, 235, 952 and 306.
- Dose response, tutorial_semantics/dose_response.py:210–239. Mapping 15 and 82 put thin data in window counts. Keep influence_curve and the two few_rows findings at 30% (34.2 and 27.8 against 60), including the band. Stored text says “their intervals are experimental” and “band label: experimental”. The current warning ends “their intervals can be too narrow”. This is a static diagnosis.
- The join includes X438 survival display work. No registered cell, estimate, interval, status, cutoff or count changed. No study or new route required.

## Assertions and readings

All test names below are under tests/unit. Only two docstrings changed under src/cleverly.
- test_coefficient_bound.py:596,654. Both plans lacked has_tilt. False agrees with is_tilt_node. The old AttributeError is gone and the mass and rotation checks remain.
- test_constant_arm_any_outcome.py:915,936. Both costs now read assumptions instead of status_reason. The reasons are “no interval: TOC(1) is 0 by definition” and “no interval: an arm is empty or its outcomes are equal within numerical tolerance”.
- test_continuous_survival.py:1364,1385,1448. Replace support on frame and curve rows with cautions, caution_counts and assumptions matched to each estimate. Both time gaps and variance settings include saved and reloaded curves.
- effect_curves.py:1320. The example now prints estimate, std_err, ci_lower, ci_upper, cautions, caution_counts, assumptions. The old example omitted caution_counts.
- study.py:9271. Underline See Also and remove the duplicate. Readers see “List methods before fitting.” and “Configure the default estimation method.”
- test_dose_response_assessment.py:155. The obsolete experimental and X95 text gives way to “2 of 3 pair(s) below the floor” and “2 pair(s) have few rows in the dose window”. The warning and no-pass checks stay.
- test_marginal_reference_and_default.py:99. The text correctly distinguishes an available interval from a refused bound. Both strata must raise CapabilityError naming the stratum and saying “this bound requires more clusters”. The internal status stays checked, and the full ATE still uses 28 df.
- test_omitted_variable_refusals.py:976,1000. Both ordered mappings append “cautions”, “caution_counts”, “assumptions”. The plug-in still omits limits and explains why.
- test_repeated_crossfit.py:913. Mapping 86 drops “do not rely on this interval or its support label” for binary data. For zero and NaN the spread stays, the ratio is missing, and “largest sd/se 0.184 for att” excludes ATE and nonfinite text.
- test_support_reason_text.py:563. Mapping 10 replaces floor prose and F28 with “as few as 22 effective clusters decide these estimates (this note appears below 40)” and “Use CoverageStudy”. All three paths check exported counts, t degrees of freedom, absent clusters, stored standard errors and reconstructed intervals.
- test_support_reason_text.py:711. Mapping 14 and 72 replace the internal reason in the export for ATE and RR. Both summary and assumptions say “Overlap could not be checked. The number of effective rows could not be checked for the smaller arm.” No measured count or correction is claimed.
- test_survival_guard_support.py:321. Replace the generic phrase about which mechanisms are known with the actual Settings list above and explicitly exclude C1.
- test_two_phase.py:725,812. Decode the truncation frame’s caution_counts before comparing fills. Compare non-null counts with relative tolerance 1e-12 and zero absolute tolerance. BASE showed endings “57365587797” and “573655877965”.

## Checks and limits

- Google follow-up in runner-brief-main-join.md. The local CPU budget left 32 search files incomplete, listed in evidence/main-join/remaining.txt. This includes the direct Riesz file after 37 passes.
- Additional finding outside the repair list. test_result_frames.py:20 still requires support in six families. All six failed on both trees. I left this shared test unchanged under the scope restriction.
- The first docs run exceeded the process cap when a Markdown example started four joblib workers. I stopped it and the workers. The repeat excluded nonsemantic examples and notebook execution.
- Both filtered clones and locked uv sync succeeded. Both imports resolved to their respective source trees. The initial pytest selection on BASE gave 23 failures and 2 passes.
- python -m pytest on all ten changed files gave 781 passes. The API and filtered runtime files gave 626 passes and 24 failures, all reproduced on BASE (23 execution stamps and TWINS).
- CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit gave 12,507 passes, one skip and two failures on absent longitudinal-rows.csv.gz. Both failed on BASE.
- The additional search run gave 108 passes and the six frame failures above before the cutoff. No observed failure was unique to this patch.
- ruff check . passed. ruff format --check . reported 4,177 files already formatted. mypy found no issues in 422 source files. git diff --check passed.
- compare.py checked 416 modules. Only the two docstrings differ in source. No separate numerical replay was run. mutations.py rejected each missing export field, a changed code and a count outside tolerance.
- Commands, searches, printed readings and outcomes are in evidence/main-join/. No push.

## Checks on landing

- The patch was applied on 35cd5d74, which has the reviewer's repair of two notes. The ten changed test files with the caution display gave 1,044 passes, and the six frame failures named above.
- `test_result_frames.py` is repaired too: every estimate frame must now hold `cautions`, `caution_counts` and `assumptions` in place of `support`. 8 passed.
- Static tier: 15 failures, all caused by the lean Windows checkout (13 CI-scope sites and two absent study files), 12,494 passes. Ruff is clean.
