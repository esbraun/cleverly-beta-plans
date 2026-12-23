# X218

## Current state

- State: X238 required retaining two imports in tmle.py. Independent comparison verified both sets of changes in full. GCP targeted Riesz checks passed 222 tests. Integrated static and package checks passed.
- Branches: Library `audit/x218` @ 91fba57c472 pushed, includes X216 #1256, X217 #1259, X302 #1263 #1271, X219 #1265 and X221 #1274 X273 #1278 and X238 #1269. Plans audit/x218 via PRs.
- Open PRs: No library PR.
- Running jobs: Full CI 51285265477 on 91fba57c472. Full CI 51257272595 passed on 8fe45cf8626. Full CI 51218048363 passed at 4faad1b3ba6. Full CI 51183032440 passed at 4524f51cffe (47 applicable jobs). Dedicated four-worker GCP suite on adcc87b0008 finished with 82726 passes, 2821 skips, 11 expected failures and one policy-theorem sweep mismatch. Linux paired reduction reproduced and corrected controls passed on both paths. Dedicated GCP original trace verified. Corrected run on ad1c98f2e27 active. No studies.
- Scratch: Projects/cleverly-tmle-x218 and Projects/cleverly-beta-plans-x218 worktrees and $HOME/x218-fast-temp. Full library checkout from the earlier local fast suite.
- Open decisions: None for Eric.
- Next step: Verify GCP suite, integration modules and CI 51285265477.

## Reproduction on e88577adc2a

Run the compact shift property law at n=400, seed 0, curvature 0.15. Fit the natural course and +0.5 capped at 3 together with OracleShiftOutcome, density ratios, no cross-fitting or simultaneous intervals, max_iter=100, tol=1e-10 and random_state=0. Rebuild OracleShiftDensity from tuple(bin_edges(A, bins)) per fit. Check retained nuisance edges against that tuple and read core_bins and n_bins in density diagnostics.

| Requested core | Actual bins | Capped mean | Contrast | Label on both |
| --- | --- | --- | --- | --- |
| 3 | 5 | 2.858298 | 0.291404 | supported T21 |
| 20 | 20 | 2.856839 | 0.289945 | supported T21 |
| 320 | 320 | 2.856332 | 0.289437 | supported T21 |

All three retained grids matched the supplied edges. The label limits mentioned policy maps only. A learned LogisticRegression(max_iter=1000) at 20 bins gave experimental on both outputs. The in-sample route in src/cleverly/_support.py lines 2331â€“2341 reads the density family alone. The original interpreter used cloudpickle from a sibling environment. The row now has its own locked dev environment.

## Implementation

The three-core-bin regression failed on b933d94135b as expected (one failure, 122 deselected). Commits e3142dee106 through 784b6ea1f54 add the witness, grid and policy diagnostics, positive fixtures and evidence pages. See pr-body.md for shared edits.

Density suite at ac082688fa2 had 129 passes and one failure. The mutation patched only the oracle after the refactor. f15edf5b305 moved the mutation to the shared refinement step. The failed test and extended diagnostic test passed. Docs impact passed against b933d94135b after review of 10 routed and 15 advisory pages. Check again on final head.

Integration selection with one native thread per pool, --tb=short -rfE --durations=8

    python -m pytest -q -n 0 tests/unit/test_support_rows.py tests/unit/test_support_classify_cache.py tests/unit/test_support_key.py tests/unit/test_support_label.py tests/unit/test_support_surfaces.py tests/unit/test_support_review_fixes.py tests/unit/test_shift_fit.py tests/unit/test_point_shift_learned_density_design.py tests/unit/test_documentation_settings.py tests/unit/test_method_evidence.py tests/unit/test_sweep_coverage.py tests/unit/test_plotting_result_matrix.py

The follow-up claims review cleared the new density diagnostic and tie explanations. Library 762fb5313e5 includes all-draw checks in reconstructed bands. Commit 52b84c262ed pins band and reference behavior. Implementation review underway against b933d94135b.
## Review disposition

Implementation review on 52b84c262ed reproduced two incorrect support upgrades during retargeting. The row therefore includes the fitted provenance check for both known and learned shift rows. The learned row keeps its own eligibility criteria. This corrects the original assumption that a separate positive control alone would suffice. No estimator, numerical study or interval change.

At this head, 169 tests passed in the three edited support modules. The tier checks passed and both targeted density reconstruction tests passed. Ruff lint, format and mypy passed. The integration, build and site jobs are recorded separately.

At 52b84c262ed nox -s docs, build, strict Twine, archive checks, clean Python 3.12 wheel with pandas and sdist with polars passed. Replay witnesses at 51eae599092 produced four expected failures. Route fix 45e778060d3 and related documentation are under test. Check package and site again after remediation.

45de5214264. Both review blockers addressed, see implementation-review.md. All three statistical reviews passed. Updated site built with nox -R -s docs and impact passed against b933d94135b. Run against main after X216. No studies.

Repeat implementation review passed. Distribution checks on 45de5214264 passed for both clean Python 3.12 environments. See handoffs/X218.md for recovery and evidence.

X216 finished its local run and fixed the shared limitation list in b6f35780b30. Integrate via X216 after the live artifact checks and verify the combined study page. X217 waiter 18104 now follows X218. Main push and full CI passed on 88b48c4a05f.

Integration session 65253 finished with 16,308 passed, 2,751 skipped and one shift-policies count failure. X216 restored the eighth limitation. Merged its correction at 23fc15a5312 and the main repairs at 2884ebb3c01. Both shift limitations checks now pass. Conflict resolutions preserve the T21 grid limits, X216 ordinary targeting and cap removal, and main’s separate SNMM rate sentence.

The merged code passed Ruff lint and formatting, mypy, prose and nox -R -s docs. The rendered point TMLE page includes the explicit contrast corrected in 6b0c0f5a517. Build, Twine strict, archive checks and both clean installs passed again. See .venv/x218-*3.log.

X216 merged via #1256. Recorded 65769113ae6 at 1ad20d9507b to give GitHub one merge base. Exact tree unchanged from 6b0c0f5a517. 387 targeted tests passed after sync, in addition to the two limitation checks. Impact against origin/main passed with six waivers. Full profile dispatched because support measurement reads shared fixtures.

Full CI remediation and fresh review passed locally. See ci-remediation.md and ci-review.md. The final suite waiter is bound to tree a99947f50651a553a55d10425ed51bfe14df1218 after the fresh-worker test fix.
