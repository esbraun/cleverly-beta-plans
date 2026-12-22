# X240 case-control support

## Current state

Plans `audit/x240` @ e91ac8fac clears the statistical claims. Library
`audit/x240` @ e2600091b is pushed. All reviews clear. Changed-file Ruff
and docs impact passed with pr-body.md. No study or decision for Eric.
No library PR, VM or running test. All three slots occupied at last check.

Scratch: TEMP/x240-checks (private helpers), efa240-tmle and efa-coord-plans worktrees.

Next, check fleet capacity, run the one-hour launcher wave per guide/study-vm.md
and use invoke.ps1 with targeted.sh at the library head. Verify new tests against
bdeda5662 then corrected source. Collect results and delete VM and disk. Update
the draft body, repeat docs impact and check the X218 repair of #1268 before PR.
