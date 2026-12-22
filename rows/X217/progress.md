# X217

## Current state

- State. Reproduced both modes. Plan rev 1 is ready for independent review.
- Branches. Code baseline e88577adc2a. Plans and code use `audit/x217`.
- Open library PRs. None.
- Running jobs. None.
- Scratch: Local worktrees cleverly-beta-plans-x217 and cleverly-tmle-x217.
- Open decisions. None pending.
- Next step. Review rev 1.

## Verification

Baseline e88577adc2a, binary law n=2000 seed 712. Direct and joint RR and OR, ratio and contrast all reported T53 support in sample and stacked. RR was 1.182598 and 1.179776 respectively. ATE supported and ATT experimental. The primary summary measured ATE and both arm means in sample. The calibration properties measured ATE only. All 18 tests in test_option_outcome_by_arm_witness.py passed before edits, including mutation and training checks. Claim PR #1937 merged.
