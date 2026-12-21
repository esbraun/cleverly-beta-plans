Start with the percentile decision in src/cleverly/inference/results.py. The binary ATE on the same sample previously reported supported intervals for both three and 200 refits. Only an already eligible target at the registered 95% level with all 200 requested estimates finite and no failed fits retains that label. This conservative qualification does not estimate conditional coverage. Other computable intervals can still be inspected with a reason. The influence curve and its label are separate.

Align missing keys even when the first successful refit lacks a target. Report finite counts and distinguish failed fits from missing inputs and nonfinite transformations. Expose the decision in summaries, exports, plots and same-version saved results.

The registered full_refit_bootstrap, known_mechanism and projection_compositions studies have fixed refit keys. Their numerical outputs and verdicts do not depend on the new reporting labels. No regeneration or artifact edit is needed. Restoring missing keys can change available results for callers with varying keys.

Shared checks now isolate the interval kind and parent at 200 draws, mutate the attached support label after qualification in both the weighted and clustered checks, and distinguish requested and failed counts in summary fixtures. The new runtime test uses the every-interpreter tier for study imports. No floor or exemption changed.

Local checks include the 3 and 200 direct and study controls, missing-key and failure cases, aligned derived estimates, plots, evidence settings and documentation tests. The clustered module passed 42 tests, the sweep and plot matrix passed 1,653, and the integration, inference, summary and adjacent checks passed 1,105. Ruff, mypy, prose, docs impact and the warnings-as-errors docs build passed.

Docs-waiver: docs/development/pull-requests.md: registering a test in the existing every tier leaves CI jobs and commands unchanged
Docs-waiver: docs/development/testing-strategy.md: the new test follows the existing rule for runtime tests with study imports
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: the bootstrap eligibility and refusal rules for the special designs here are unchanged and the ordinary binary interval settings are documented in inference
Docs-waiver: docs/user-guide/longitudinal-estimators.md: the restriction on combining repeated splits and bootstrap refits is unchanged
Docs-waiver: docs/user-guide/longitudinal-plans.md: the learned plan refusal and continuous dose BCa findings are unchanged
Docs-waiver: docs/user-guide/longitudinal.md: the panel layout and cluster rules do not describe percentile interval support
Docs-waiver: docs/user-guide/results-assessment.md: assessment and result persistence are unchanged and the page gives no percentile support criteria
