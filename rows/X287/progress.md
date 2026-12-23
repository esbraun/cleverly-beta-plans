# X287 percentile bootstrap support

## Current state

- State: Review complete. GCP passed 549 tests, repository Ruff lint and formatting and mypy. The temporary VM and disk were deleted and absence verified. The optional Sphinx attempt lacked myst_nb, so verify the docs build in CI.
- Branches: library `audit/x287` @ de3bc7aa1c19. Plans #2158, #2159, #2161 and #2167 hold the plan and reviews.
- Open PRs: cleverly-tmle #1286 awaiting GitHub Actions.
- Running jobs: GitHub CI, verification and docs impact on #1286. No GCP work remains.
- Scratch: none
- Open decisions: none. No studies required.
- Next step: check all workflows on the current head and open Red main issues. Merge when green, check main CI and archive X287.
