# X240 case-control support

## Current state

Plans `audit/x240` @ e91ac8fac clears the statistical claims. Library
`audit/x240` @ e2600091b is pushed. All reviews clear. Changed-file Ruff
and docs impact passed with pr-body.md. No study or decision for Eric.
No library PR. GCP wave x240-check-a (one hour) started after a slot opened.

Scratch: TEMP/x240-checks (private helpers), efa240-tmle and efa-coord-plans worktrees.

Monitor TEMP/x240-checks/run.log from invoke.ps1 with targeted.sh at e2600091b. Verify the baseline against bdeda5662 then corrected source. Collect results and delete VM and disk. Update
the draft body, repeat docs impact and check the X218 repair of #1268 before PR.
