## What this changes

Start with `tests/unit/test_continuous_survival.py`. At 1209600 and 1209601 seconds, rounding both times to six significant digits let the later estimate overwrite the earlier one. In the 2,000-person reproduction this left eight of sixteen estimates and moved the reported earlier treated relapse risk from 0.0800 to 0.1200. The regression compares each selected estimate with the object built before storage under both variance choices, with a ten-second gap as a control.

Continuous-time fits now use a decimal that recovers the exact target float. Curve selection, covariance, intervals, bootstrap draws, initial values, exports, reloads, truth and assessment lookups retain their own times. Overlap selects the exact time and calibration retains its index. Both result builders reject duplicate keys. Longitudinal regime labels must remain distinct as strings. Derived comparisons disambiguate colliding labels, and a custom ratio name cannot mask another stored estimate. Risk ratios inherit support from their actual reference pair in either order.

## Evidence

The fitted hazards, targeting, variance and support rules are unchanged. No study needs regeneration. The registered grids of `continuous_survival`, `continuous_survival_causes`, `continuous_survival_functionals`, `continuous_survival_variance`, `continuous_survival_early_interval`, `continuous_survival_bootstrap`, `continuous_time_longitudinal`, `refuter_calibration_continuous_survival`, `inverse_weight_calibration_families`, `learner_assessment_families` and `longitudinal_calibration` keep distinct, unchanged keys. For `survival_calibration_continuous` and its `survival_calibration_local` delegate, law C reads the same single fitted and initial column at 1.295446 while retaining 1.29545 in the published record ID. No seed, truth value, threshold, manifest or evidence artifact changed.

The seconds conversion and early-event support tests now use the exact key for their input, keeping the same numerical and support checks. The held-pair test enforces the same 60-second limit in a child process on platforms without SIGALRM. Both paths run the same fixture and assertions.

Two CI failures required shared test edits. The runtime registry now executes the new survival example on a fit with events at both seconds. The few-cluster floor fixture now reads only the six decision columns across all 7,296,692 committed rows. Values, missingness and row order matched the original. Peak worker growth locally fell from 3,872 MiB to 715 and 706 MiB in opposite test orders. This removes the original consumer's heavy-test exemption and keeps the same 1,536 MiB limit and statistical assertions.

## Docs

Updated the continuous survival and longitudinal references, exact-times guide, plotting API and result docstrings. The shared docs map routes the private time formatter to the existing continuous-time survival pages. No exemptions or lower floors were added.

## Checks

- Four pre-storage regression cases fail on the audited source. The two one-second cases each lose eight keys. All four pass with exact names.
- Assessment, refutation, E-value, sweep coverage and plot matrix checks had 1,940 passes and one skip. The survival and bootstrap modules passed 113 tests, and longitudinal and restricted functionals passed 132. The plot, dataset and study reader modules had 120 passes. Documentation checks had 7,697 passes.
- Ruff lint and format, mypy, prose review, docs impact and the strict Sphinx build passed.
- Wheel and source builds, strict Twine validation, archive checks and clean installs with pandas and Polars passed.
- All 323 documentation runtime checks passed with MPLBACKEND=Agg. Both orders of the two floor checks gave one pass and one existing strict expected failure. All 11 memory budget checks passed.
- CI runs the full pull request profile. There was no public roadmap entry for X184.

Docs-waiver: docs/api/datasets.md: The exact readmission table lists the same truth quantities and links the updated helper docstring. It spells no time keys.
Docs-waiver: docs/user-guide/plots.md: The guide describes what curve and calibration plots measure and links the plotting API for controls. It gives no rule for matching an overlap time.
Docs-waiver: docs/user-guide/refutation.md: The continuous-time examples describe placebo and subset verdicts and restrictions on generated outcomes. Exact scope lookup changes none of those rules or examples.
Docs-waiver: docs/development/pull-requests.md: The tests job still measures each worker and fails on excess growth. No job, trigger or budget changed.
Docs-waiver: docs/development/testing-strategy.md: The fixture follows the existing advice to load fewer columns. The 1.5 GiB limit and locking policy remain unchanged and the page lists no individual exemptions.
