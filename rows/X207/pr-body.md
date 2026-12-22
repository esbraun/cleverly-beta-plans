## What this changes

Start with the percentile support decision in src/cleverly/inference/results.py. On the same binary ATE sample, three usable refits used to receive the same supported label as 200. The three-refit interval now reports experimental support and explains why. The separate influence-curve interval and its label stay unchanged.

For an otherwise eligible target, retain support only at the measured two-sided 95% level with all 200 requested refits usable. Count finite estimates separately for each target and each derived contrast. Align draws even when the first successful refit omits a target. Report throws, incomplete inputs and nonfinite transformations separately. Carry the decision through study selection, summaries, exports, plots and saved results.

## Evidence

The direct and study regression checks hold the sample, fit and analytic inference fixed. They independently interpolate the endpoints. Three usable refits give [0.26930, 0.33632] and 200 give [0.26055, 0.37423]. This checks the scope of the label. It cannot measure coverage.

The full_refit_bootstrap, known_mechanism and projection_compositions studies have fixed refit keys. Their numerical results and verdicts do not depend on the reporting label. The longitudinal studies lost some refits in aggregate, so requiring complete draws is a conservative restriction. There is no claim of conditional coverage. Restoring missing keys can change which results are available to callers whose refit keys vary. No study requires regeneration and all canonical artifacts remain byte-identical.

Shared tests isolate interval kind and parent support at 200 draws. Weighted and clustered mutations change the final attached label so the new guard cannot mask them. The outcome plot keeps one caution at both five and 200 refits. Summary fixtures distinguish requested from failed counts. The new runtime module uses the every-interpreter tier for study imports. No threshold, floor or exemption changed.

## Docs

Updated the user guides for inference, conditional effects and reading output, plus the technical references for inference, conditional effects and longitudinal TMLE. This audit correction has no public roadmap entry.

Docs-waiver: docs/development/pull-requests.md: registering a test in the existing every tier leaves CI jobs and commands unchanged
Docs-waiver: docs/development/testing-strategy.md: the new test follows the existing rule for runtime tests with study imports
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: the bootstrap eligibility and refusal rules for the special designs here are unchanged and the ordinary binary interval settings are documented in inference
Docs-waiver: docs/user-guide/longitudinal-estimators.md: the restriction on combining repeated splits and bootstrap refits is unchanged
Docs-waiver: docs/user-guide/longitudinal-plans.md: the learned plan refusal and continuous dose BCa findings are unchanged
Docs-waiver: docs/user-guide/longitudinal.md: the panel layout and cluster rules do not describe percentile interval support
Docs-waiver: docs/user-guide/results-assessment.md: assessment and result persistence are unchanged and the page gives no percentile support criteria

## Checks

- [x] Ruff lint and formatting, mypy, prose, docs impact and nox docs.
- [x] Local fast suite with focused reruns. The four-worker run passed 82,032 with 2,827 skipped, 11 expected failures and two failures. Disk exhaustion interrupted a save. All 13 tests in its module passed once space was available. The other failure was a stale expectation of support at five draws. The revised outcome grid passed all 26 tests, including the 200-refit control.
- [x] Sweep and plot matrix (1,653 passed), integration and adjacent checks (1,105 passed), and clustered checks (42 passed).
- [x] Build, strict Twine validation, archive checks, clean wheel and source installs, and minimal pandas and polars smoke checks.
- [x] Final locked verification across six modules including both prior failures (469 passed).
