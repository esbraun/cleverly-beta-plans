# X315 independent repeats after stream corrections

Two fresh reviews of 823ce50cbd3..f56f55498c6 against the
[remediation](seed-review.md) and [brief](pilot-requeue.md) at
17db35095566. Static only. No streams or fits.

## Implementation

Cleared for sizing with coordinator assignment. No blockers, majors,
minors or nits. M1 covers both longitudinal child generators. M2 makes
both forecast modes verify the original 18 records. Independent fixed
tests exercise each child and missing and corrupt records in each mode.
The brief supplies the reviewed pin, existing 20-file checkpoint and
separate gates.

## Study design

Queue as is for sizing only, zero blockers and should-fixes.
seeds.py:106–113 guards both CMC children. run.py:323–329 rechecks
manifest, records, summary and stops before processing the pilot.
No new cells or declaration changes. Two hours less an hour of setup
and the ideal 464 seconds of draws leaves about 52 minutes for verification
and overhead. The added checks have no measured timing yet. The .377
nominal coverage pass probability precludes certification. No acceptance
or registration authority.
