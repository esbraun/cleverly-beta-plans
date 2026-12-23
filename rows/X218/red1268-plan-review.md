implement

# X218 prerequisite review for Red main #1268

Rev 1 at plans 197a99a55e457c1accf626d4706540dd54e0688b, unchanged at merge 8b9e6a2f6db239f441c6a24917a923b9888f7c12 (git diff between those commits for rows/X218/red1268-plan.md returned no output). Library bd9cb302d16ffbb8e61541a8710fbd8e29763fac.

Blockers 0 · majors 0 · minors 0 · nits 0

| Claim | Verdict |
| --- | --- |
| Failure and cause | No finding. Job 158059737626 on 2d05ab21c92 is coordinator evidence, not a locally reproduced trace. PowerShell `1138414965 - 1118920704` returned `19494261`. This explains the refusal. Shard extrema cannot establish overlap, identify the competing allocation or measure the refused fit's rise. |
| Exposure and timing | No finding. tests/tiers.py:327, .github/workflows/ci.yml:305–330 and docs/development/testing-strategy.md:233–247 support parallel execution and the separate memory check. tests/conftest.py:119–123 registers the wrapper outside timing. tests/memory_budget.py:62–145,169–209,249–255 confirms the current coupling. Sharing the existing lock excludes participating tests across workers with the same writable lock path on Linux. Windows cannot prove exclusion. Ordinary concurrent tests and retained memory remain risks even after green CI. |
| Alternatives and shared tests | No finding. Grouping the pair or caching one fit leaves exposure to listed peaks. A HEAVY entry removes enforcement without supporting measurements. Exact scheduling membership leaves the rise limit and scientific checks intact. tests/unit/test_memory_budget.py:19–65 covers existing key and gate behavior. Exercise the planned hook controls through pool release, including grouped names and near misses. A disconnected predicate loses acquisition, while a new exemption loses the over-limit failure. Pin literal membership independently of production constants and check that the named functions remain unparametrized so collected IDs still match. |
| Scientific controls and inputs | No finding. tests/unit/test_rm18_comparator_density_diagnostic.py:65–74,169–174 and tests/diagnostics/rm18_comparator_density/run.py:111–129,163–174 support independent replay, movement and estimate/SE checks. Preserve both calls. tests/studies/canonical_shift_policies.py:140–143 locates the study. `git ls-files -t tests/canonical/lmtp_shift/replicates.parquet tests/canonical/lmtp_shift/equivalence.csv` gives S for replicates and H for equivalence in this worktree. Include tests/canonical/lmtp_shift/** before targeted verification. The diagnostic rows and reading are already present. |
| Scope and nuisance standard | No finding. Scheduling reads node IDs only. Existing binned density and analytic density remain diagnostic inputs. No new learner, learner tracking, certification, learner guidance, estimator, interval, theoretical claim, result, support key, plot or assessment operation. No study design, rerun or power decision applies. |
| Documentation | No finding. Search of docs and tests for memory_budget, HEAVY and rm18_comparator_density identified tests/docs_map.py:859–870. Update testing-strategy.md as planned. Account for pull-requests.md:155–159 in docs impact with the reason its reporting and gate description remains accurate. Disclose the shared scheduling change in the PR. |

## Findings

None. No unresolved design questions. This review covers the plan only. Linux execution of both fits and the memory gate remains required before merge. No tests or studies run.
