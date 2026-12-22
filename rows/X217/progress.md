# X217

## Current state

- State. Regression tests reproduced the defect before the fix. Implementation and documentation are in progress.
- Branches. Code `audit/x217` @ f3482101950. Plans audit/x217.
- Open library PRs. None.
- Running jobs. Local documentation checks in the X217 worktree. No study jobs.
- Scratch: Local worktrees cleverly-beta-plans-x217 and cleverly-tmle-x217.
- Open decisions. None pending.
- Next step. Fix T53 labels.

## Verification

At f3482101950 the witness module ran with pytest -q -n 0 --tb=line. 22 expected failures and 31 passes. Rev 2 approved in plans #1940.
Plan #1939 reviewed with one minor and no major or blocker. Rev 2 d9ba1e276dfb adds ey1 and ey0 truth references and a test pin. No scope, theory, study or claim change. No study rerun under the recorded evidence rule.
Baseline e88577adc2a, binary law n=2000 seed 712. Direct and joint RR and OR, ratio and contrast all reported T53 support in sample and stacked. RR was 1.182598 and 1.179776 respectively. ATE supported and ATT experimental. The primary summary measured ATE and both arm means in sample. The calibration properties measured ATE only. All 18 tests in test_option_outcome_by_arm_witness.py passed before edits, including mutation and training checks. Claim PR #1937 merged.
