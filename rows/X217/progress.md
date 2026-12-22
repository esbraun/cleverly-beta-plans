# X217

## Current state

- State. X216 is running the local fast suite. X217 is next.
- Branches. Code `audit/x217` @ d13835f3229. Plans audit/x217.
- Open library PRs. None.
- Running jobs. Windows session 23201 PID 13508 waits on X216 PID 27656 running pytest PID 9780. See handoffs/X217.md for command, local output and recovery. No studies.
- Scratch: Local worktrees cleverly-beta-plans-x217 and cleverly-tmle-x217.
- Open decisions. None pending.
- Next step. Monitor local suite.

## Verification

Verified live queue at 06:06 UTC on 2026-12-22. X207 released its slot and X216 started.
At d13835f3229 mypy --cache-dir=nul passed on 367 files, Ruff format covered 3640 files, and pytest -q -n 0 on test_sweep_coverage.py and test_plotting_result_matrix.py passed 1653 tests with 76 warnings. Library worktree clean.
No findings in impl-review.md or claims-review.md. Ruff check and format passed across the tree. Prose passed with zero undecided and no change to the ledger. Strict sphinx-build -W --keep-going -b html docs docs/_build/html passed on d13835f3229, 814 sources, no warnings. The first attempt during edits stopped in numpydoc. See handoffs/X217.md.
Targeted pytest -q -n 0 --tb=short on test_{option_outcome_by_arm_witness,outcome_by_arm,option_outcome_by_arm_design,option_support,support_rows,support_key,support_label,outcome_tail_grid,support_row_citations}.py passed 1081 tests, including all 53 witnesses. Restoring P2, derived or unrestricted stacked Wald alone each broke the corresponding assertion. No exemptions. At dd7d38dca41 the documentation links, settings and roadmap tests passed 7721 checks. Generated tables unchanged. Docs impact passed with the two waivers in pr-body.md. Prose has no undecided finding or ledger diff.
At f3482101950 the witness module ran with pytest -q -n 0 --tb=line. 22 expected failures and 31 passes. Rev 2 approved in plans #1940.
Plan #1939 reviewed with one minor and no major or blocker. Rev 2 d9ba1e276dfb adds ey1 and ey0 truth references and a test pin. No scope, theory, study or claim change. No study rerun under the recorded evidence rule.
Baseline e88577adc2a, binary law n=2000 seed 712. Direct and joint RR and OR, ratio and contrast all reported T53 support in sample and stacked. RR was 1.182598 and 1.179776 respectively. ATE supported and ATT experimental. The primary summary measured ATE and both arm means in sample. The calibration properties measured ATE only. All 18 tests in test_option_outcome_by_arm_witness.py passed before edits, including mutation and training checks. Claim PR #1937 merged.
