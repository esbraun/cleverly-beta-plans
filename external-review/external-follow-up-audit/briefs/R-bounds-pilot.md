# X182-F5 p13 excluded pilot

Hold for independent review and explicit coordinator release. This brief
authorizes no historical, main or confirm draw. The library pin is
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Freeze the full plans SHA
containing this brief, [the design](R-bounds-main.md), the dispatcher and
[the pilot](../probes/R/bounds.py). Check out the audit directory and
`external-review/library-audit-2026-12-06/evidence/X182/probes`.
The source checkout needs only src plus the standard locked dev environment.
No registered study runs. The archived files are checked by blob, never executed
in this stage.

Use one private incremental GCP worker, 8 vCPU and 32 GiB, one serial Python
process for fitting. One native thread per runtime, no concurrent work.
From the audit directory run

~~~bash
bash briefs/short.sh bounds-pilot "$AUDIT_SHA"
~~~

This calls `one bounds-pilot runs/R-bounds/pilot 180 probes/R/bounds.py pilot "$2"`
after creating runs/R-bounds. Allow three minutes for the command and one
hour including setup, verification and shutdown. Inspect
`runs/wave-bounds-pilot.txt`, `runs/R-bounds/pilot.{jsonl,status,stderr,time}`
and the worker log. Keep the session active with foreground checks every few
minutes through verification and cleanup. Retain every partial. The coordinator
verifies private archive checksums and file names and commits and pushes the
environment and pilot snapshots to the audit branch as they arrive. On
interruption reconcile snapshots and any partial command with the coordinator
before recovery. No silent retry, substitution or extension. Verify VM and disk
removal after backup.

## Fixed observations and release gates

Run six attempts i=0…5 for each of tight, omit, auto, autoomit and mild.
Use [the main law, fitting route and truth](R-bounds-main.md) at n=2,000.
Within each cell use data seed 18,261,000+i and fit seed 18,361,000+i.
Paired across cells. **All 30 are excluded** from every outcome summary,
comparison, alarm and confirmation. Check only execution, live metadata,
eligibility, instrument behavior and individual resource use. No stochastic
accuracy conclusion or pilot MCSE.

- Require status 0, one start with pinned versions and converged independent
  truth, one controls record, 30 unique ordered attempts and one end with
  zero nonissues. Inspect stdout and stderr even on success. Require positive
  times, peak RSS, positive finite SEs and ordered 95% intervals containing
  their own estimate. Inspect all warnings, reasons, statuses and flags.
  Require controls on live rows that match expectations to reject flipped
  labels and, for fixed bounds, substituted unrelated reasons.
- Expect T01.binary on all cells. Require the bound-specific experimental
  reason for tight, omit and mild. Auto and autoomit must show the supported
  route in at least one issued fit each. Inspect sparse-arm flags and other
  selection before considering the expected eligible count. Reconsider
  feasibility prospectively if support is rare. Do not tune from pilot
  coverage or bias.
- Synthetic controls check the 499/500 gate, first and last alarm regions,
  a near line with and without a working shortening control, one-shot
  confirmation, and filters with labeled, withheld, invalid and failed rows.
  Inspect the exact binomial planning table before main review.
- Budget the unchanged 200-fit command using 1.5 × 200 × slowest serial
  pilot fit plus measured startup. Keep each uninterrupted historical
  command below the unsaved-work budget of 120 s including backup.
  For a 50-fit checkpoint use the same formula with 50. For one fresh
  window allow ceil(chunks / 7) such rounds plus spawned imports, independent
  verification and snapshot costs. Review concurrent RSS with at least
  2 GiB left free. If projections fail, stop for a new operational brief.
  A pilot pass does not release any other stage.
