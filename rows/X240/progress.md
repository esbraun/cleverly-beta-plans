# X240 case-control support

## Current state

Plans `audit/x240` @ cda926cba cleared rev 2 after plans #2084.
Library `audit/x240` starts at bdeda5662. Implementation covers tests,
target restrictions and documentation. Keep the matched calibration
limitations and rerun notices. No study or decision for Eric.

No X240 library PR or running job. The one-hour GCP preview succeeded.
Scratch: TEMP/x240-checks (private test helpers), efa240-tmle and efa-coord-plans worktrees.

Next, verify the new tests against bdeda5662 and the corrected source on GCP.
Obtain fresh implementation and statistical claim reviews and run docs impact.
Check the repair of cleverly-tmle #1268 by X218 before a library PR.
