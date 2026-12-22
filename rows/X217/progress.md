# X217

## Current state

- State. The fix and six documentation pages are pushed. Targeted regression checks and docs impact passed.
- Branches. Code `audit/x217` @ d13835f3229. Plans audit/x217.
- Open library PRs. None.
- Running jobs. Local strict Sphinx build, static analysis, sweep and plot checks. No study jobs.
- Scratch: Local worktrees cleverly-beta-plans-x217 and cleverly-tmle-x217.
- Open decisions. None pending.
- Next step. Review code and claims.

## Verification

Targeted pytest -q -n 0 --tb=short on test_{option_outcome_by_arm_witness,outcome_by_arm,option_outcome_by_arm_design,option_support,support_rows,support_key,support_label,outcome_tail_grid,support_row_citations}.py passed 1081 tests, including all 53 witnesses. Restoring P2, derived or unrestricted stacked Wald alone each broke the corresponding assertion. No exemptions. At dd7d38dca41 the documentation links, settings and roadmap tests passed 7721 checks. Generated tables unchanged. Docs impact passed with the two waivers in pr-body.md. Prose has no undecided finding or ledger diff.
At f3482101950 the witness module ran with pytest -q -n 0 --tb=line. 22 expected failures and 31 passes. Rev 2 approved in plans #1940.
Plan #1939 reviewed with one minor and no major or blocker. Rev 2 d9ba1e276dfb adds ey1 and ey0 truth references and a test pin. No scope, theory, study or claim change. No study rerun under the recorded evidence rule.
Baseline e88577adc2a, binary law n=2000 seed 712. Direct and joint RR and OR, ratio and contrast all reported T53 support in sample and stacked. RR was 1.182598 and 1.179776 respectively. ATE supported and ATT experimental. The primary summary measured ATE and both arm means in sample. The calibration properties measured ATE only. All 18 tests in test_option_outcome_by_arm_witness.py passed before edits, including mutation and training checks. Claim PR #1937 merged.
