## What this changes

X203 addresses EFA-020. Start with `_tied_sets` in `src/cleverly/sensitivity/_simulated_confounding_continuous.py`. Replay allocated two tables over every subset of competing causes. With 24 observed causes and 200 people who had the first event type, each table alone requested 12.5 GiB even when event times were disjoint.

The sampler now considers positive jumps for one person at a time. It groups subsets by the largest included competitor and accepts a proposal according to the recorded winner’s share. This preserves the conditional law. With d positive competitors the expected number of attempts is at most d for d ≥ 1. Preparation checks its numerical workspace against the fit’s memory budget before fitting replay models. No public parameter or result field changed. A seed reproduces the new draw, although draws with multiple competitors can differ from earlier versions.

## Evidence

The original 24-cause witness completed its anchor and moved cell at the default and 256 MiB budgets. The separate guarded replay recorded zero legacy table requests and completed in 1.27 s. A 1 MiB budget refused the original fit as expected.

The finite oracle enumerates small cases independently. Tests cover the original winner, conditioning near floating-point limits, retries, the 24-cause public surface, dense simultaneous jumps and memory refusal before drawing. Two new test modules cover tie replay. The shared generator inventory in tests/unit/test_assessment_cache_budget.py classifies the new generator by its exact seed expression. The unit’s seeded coupling uniform supplies its bits. The test requires exactly one matching site, so removing, duplicating or changing it fails the check. No threshold or scan filter changed.

No registered study runs continuous simulated confounding. Survival estimation, calibration and refutation drivers do not call the latent tie sampler. All registered studies are unaffected and their artifacts are unchanged.

## Docs

The sensitivity guide and the continuous survival and validation references explain preparation, the posterior and refit costs.

Docs-waiver: docs/user-guide/survival-exact-times.md: The overview lists unchanged stress test inputs and links to the updated sensitivity guide for replay details.

## Checks

- [x] Ruff lint and formatting, mypy, docs impact, prose review and nox docs.
- [x] Both original guarded replay probes and the targeted GCP checks. The first run exposed a cached anchor in a budget test. A separate fit per case now exercises every budget and the corrected test passed. Three links now point to the indexed parent heading.
- [ ] Repository-wide package and test checks run in GitHub Actions.

No roadmap entry or study artifact changed. The dense stress case intentionally exercises the zero replay with simultaneous jumps and emitted a positivity warning.

pytest: 1,912 targeted tests passed across the GCP runs (241 unchanged, one corrected, 1,670 coverage and routing checks).
