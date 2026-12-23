# X240 case-control support

## Current state

Plans `audit/x240` follows #2089. Library `audit/x240` @ 8ee9169bd pushed.
Code and claim reviews clear. GCP focused run passed 165 tests plus the
corrected labelled test separately. All six witnesses fail on bdeda5662.
Mypy passed on 369 source files. All 25 prose tests passed after the split.

GCP wave x240-check-a (one hour). No study, library PR or decision for Eric.
Scratch: TEMP/x240-checks, efa240-tmle and efa-coord-plans worktrees.

Monitor evidence.ps1 with evidence.sh at 004908e7f (complete data, evidence.log),
and fix.ps1 with docs.sh at 8ee9169bd (docs.log). The initial broad test
attempt (resume.log) lacked replicate files. Use the complete run, with
the newer prose gate for the only subsequent change. Verify results before
deleting the VM and checking disks. Finish the body, repeat docs impact and
check the main incident #1268 (repair #1271) before opening a library PR.
