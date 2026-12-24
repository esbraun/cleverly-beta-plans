# X203 GCP verification

## Reviewed implementation

The code and docs at `codex/x203-ties` @ c146f11ffe7 are unchanged at 4df3b6e7368. The latter changes one test only. The GCP checkout used Python 3.13 with the locked dev and docs extras, six pytest workers and single-threaded numerical libraries. No registered study exercises this replay.

## Guarded public checks

Both audit scripts ran unchanged from external-review/external-follow-up-audit on the GCP runner. The input has 600 people, 24 declared and observed causes on distinct event times, and 200 people with the first cause. Each legacy table requested 8 × 200 × 2^23 bytes, or 12.5 GiB.

- `python reviews/H2-ties.py` completed both cells at the default and 256 MiB limits for 24 causes. The 1 MiB fit refused with ContinuousSurvivalMemoryError. Both four-cause controls (separate and shared times) completed both cells.
- `python probes/H2/continuation_ties.py 24` completed both cells in 1.27 s under a 256 MiB fit budget with zero legacy table requests. Sampled process RSS went from 289,726,464 to 329,322,496 bytes. The fit budget covers incremental workspace, not RSS. The probe detects the original table shape. The new tests separately intercept allocations, check active supports and exercise all 24 causes sharing an event time.

## Targeted tests

`python -m pytest -q -n 6 --dist loadgroup tests/unit/test_continuous_tie_law.py tests/unit/test_continuous_tie_resources.py tests/unit/test_simulated_confounding_continuous.py tests/unit/test_continuous_survival_assessment.py tests/unit/test_continuous_survival_refute.py tests/unit/test_continuous_survival_memory.py tests/unit/test_continuous_survival_cost.py --durations=10` gave 241 passes and one failure. The dense 24-cause stress case raised a positivity warning for five arm and person pairs with combined jumps at least one. This case checks preparation and zero replay only.

The test for exact or unknown budgets reused a cached anchor. Independent review of 4df3b6e7368 found no issues. At assessment.py:3790–3807 and _assessment_cache.py:405–421 a successful request on that fit bypasses the next identical call, correctly skipping the memory read. The fix uses one fit per budget, retains the exact read counts and single replay and scopes the spies to the surface call.

## Static gates

Ruff lint and format passed over the tree (3,707 formatted files). Mypy passed on 371 source files. The worktree docs impact check passed on 4df3b6e7368 with pr-body.md. The exact-times overview links to the updated sensitivity guide and its inputs are unaffected.

The second invocation, `python -m pytest -q -n 6 --dist loadgroup tests/unit/test_sweep_coverage.py tests/unit/test_plotting_result_matrix.py tests/unit/test_docs_map.py tests/unit/test_test_tiers.py`, passed all 1,670 tests with 380 warnings. No exemption changed.

The full prose report flagged one new long paragraph in validation-methods.md. Commit e110671f952 separates coupling streams from the event rule without changing words. Worktree docs impact passed again.

## Final checks and cleanup

The first `nox -s docs` run exposed three unresolved links. MyST indexes headings through level three. Commit b0a64f33cc4 points to the indexed parent of the level-four replay section. At that exact head the runner verified the following checks.

- `python -m pytest -q tests/unit/test_continuous_tie_resources.py::test_anchor_preparation_accepts_exact_or_unknown_budget` passed. That gives 1,912 distinct passing tests across the runs, including the 241 unchanged checks and the 1,670 coverage and routing tests.
- Ruff lint and format checks on the corrected test passed. The production code did not change after mypy.
- `python -m tests.prose --path docs/technical-reference/validation-methods.md` had no new finding. `nox -s docs` built the site successfully.
- `python -m tests.docs_impact --worktree --body-file <pr-body.md>` passed with the final PR body.

The operator verified the private GCP snapshots by checksum and deleted the VM. Both the instance and disk inventories were clear for this run. No local queue item, study output or comparator remains.

## Shared cache inventory

The first PR run flagged an unclassified generator in the Python 3.11 fifth shard. Commit 1f637940ff6 changes only the shared cache audit. It records the seed source and requires exactly one matching call. See cache-inventory-review.md. The worktree docs check passed with the revised body. The local environment lacked cloudpickle for pytest collection. The isolated W9 source inventory passed, and deleting or duplicating the call in the in-memory list failed as required. The replacement CI run must pass on this head.

[Replacement PR CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51423205346) passed on 1f637940ff6, including all six Python 3.11 shards, seven 3.13 shards, the summary, and the generator audit in shard 5/6. [Docs impact](https://github.com/esbraun/cleverly-tmle/actions/runs/51423407413) passed on the revised PR body, superseding the earlier body check. [Verification](https://github.com/esbraun/cleverly-tmle/actions/runs/51423205349) passed. No cancelled check was counted as green. The property scope found no edited studies. Merge commit 3b04189586c contains the reviewed branch and seven changed files.

## Main

The merge and next push were superseded before execution. [CI push 51462593611](https://github.com/esbraun/cleverly-tmle/actions/runs/51462593611) on main at 3bbcf89e829 passed all 26 applicable jobs including the aggregate tests check. The two property jobs skip by design in this push profile. Git ancestry confirms this commit contains 3b04189586c.
