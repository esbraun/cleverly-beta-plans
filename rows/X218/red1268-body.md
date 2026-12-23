## What this changes

Read tests/memory_budget.py first. Two RM18 comparator-density refits now take the same file lock as the measured high-memory tests. This prevents simultaneous peaks with those tests and with each other. Unlisted processes can still compete for memory.

## Evidence

[Main job 158059737626](https://github.com/esbraun/cleverly-tmle/actions/runs/51176509713/job/158059737626) reported 1,118,920,704 bytes available against a predicted 1,138,414,965. The production guard refused the fit before training. The log does not identify which other tests were concurrent. See #1268.

The new scheduling set pins two collected node IDs. Both remain subject to the 1,536 MiB limit. There are no changes to HEAVY, the production memory check, the study, its committed inputs or any tolerances. Tests cover lock acquisition and release, grouped node IDs and the unchanged rejection above the limit. Five checks failed before the change. Afterward, all 37 tests in test_memory_budget.py and test_rm18_comparator_density_diagnostic.py passed with two workers. Independent review found no issues.

## Docs

Updated docs/development/testing-strategy.md to distinguish scheduling from exemptions.

Docs-waiver: docs/development/pull-requests.md: Each shard still records per-test memory and fails when an unlisted test exceeds its limit.

## Checks

- [x] Ruff lint and format
- [ ] mypy
- [ ] Fast suite via CI
- [x] Documentation impact and prose
- [ ] Documentation build
- [ ] Package and clean install checks via CI
- No artifacts regenerated. No roadmap item changes.
