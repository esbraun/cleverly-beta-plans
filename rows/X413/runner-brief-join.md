# X413: notebooks and full suite on the join
Place: Google. Commit `35cd5d74` of cleverly-tmle, branch claude/project-thread-eyeqgy, full checkout, locked dev environment and docs dependencies. Parts A and B are independent and start at once.

**A. Notebooks, for real this time.** Run all 28 tutorial notebooks again with the repository's own command, as in the trial on `b37aa71d`. Put `twins-causal-inference` on a machine of its own (about 2.5 hours) and the other 27 on a second one (about 40 minutes). Commit only the changed `.ipynb` files to a new branch `x413-notebooks` from `35cd5d74`. Push the 27 as soon as they are done and do not wait for twins. Report each notebook that stops, with its error, and go on with the others.

**B. Whole suite.** `pytest -q -n auto --dist loadgroup` on `35cd5d74`, without the slow notebook cells and without any study run. Save the list of failing tests with the last error line of each. Rerun only the failing ones on main `b325bfca` and name those that fail there too. About 25 failures are expected, in the modules below. Anything else is news, so send it as soon as the list exists.

Expected: test_coefficient_bound, test_constant_arm_any_outcome, test_continuous_survival, test_documentation_api, test_documentation_runtime, test_support_reason_text, test_repeated_crossfit, test_dose_response_assessment, test_marginal_reference_and_default, test_omitted_variable_refusals, test_survival_guard_support, test_two_phase.

Change no code, test, threshold or seed, and do not rerun to change a result. Results: one file in the shared results folder, and the two lists under `rows/X413/evidence/join-runs/`.
