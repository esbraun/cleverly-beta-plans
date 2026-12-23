# X286 progress

## Current state

- State: the plan is finished. [plan.md](plan.md) rev 4 passed its third review with no blocker or major.
  No cleverly-tmle code is written. It needs no study and waits on no other row or PR.
- Branches: none in cleverly-tmle.
- Open PRs: none in cleverly-tmle.
- Running jobs: none.
- Open decisions: none. Plan section 9 records the settled questions.
- Next step: from current cleverly-tmle main, record the values test 8 compares with (plan section 4),
  then follow the order in plan section 8. Check section 8's PR table against what has merged since. PR
  1273 can move support labels, and tests 4 and the tipping tests assert the labels they rely on.

Read plan.md alone. The reviews explain why a rule is as it is; their remediation tables point to it.
`probes/repro.py` shows the fault on main and should show it gone afterwards.

## Log

- 2026-12-23: finding confirmed on main `8777b6397e22`; plan written, reviewed three times, rev 4.
