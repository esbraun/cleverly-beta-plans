VERDICT: clear, 0 blockers, 3 majors (fixed). The second reading (`reading-last-commits.md`) found 1 blocker and 2 majors more, all fixed

Independent review of the second timing run's programs (`probes/p02d_calibrate.py`, `p03d_fit.py`, `runner-brief-p02d.md`, 85572aa6)
and of the library's cost forms (`codex/x138-forms` f4205a46) against `plan-a2.md` rev 2.

## What holds

- The engine captures, which had never run, all have the planned sizes (8501, 8001, 7901, 3001, 6501, 3901, 8002, 17101 rows).
- A full queue from those captures: 409 cells, 12 triples, tests 25/17/19, six thread checks, 1,444 records, 9.54 h. The hull check
  gives only the two planned exceptions. The engine designs outside are rare survival hazard and censoring and longitudinal censoring, classification
  forest only. The one-hot generator gives the planned class counts.
- The fitter on attempt 4's open grid (`evidence/harness/attempt4-grid-fit.txt`): 20 of 20 starts converge on all three pairs. On the spent designs
  the worst factors are 1.442, 1.185 and 1.187, the plan's own numbers. All 4 lasso cells between 1.25 and 2 are within 1.15.
- The forms in the library match section 2, and the 15-corner screen matches an enumeration. Shipped prices do not change.
- The dry run passes again after the repairs. It refuses missing, duplicate and foreign rows, a changed literal and a second opening.
- Two excluded windows leading to 218 replacement fits is right: each window holds about that many fits. The stop on 45 per cent noise is the unchanged state rule.
- The dropped assertion and the replaced pooling test are fine. One guarded wording, the other a form that no longer exists.

## Findings

1. **Major, fixed: the capture step failed at once.** `witness_data.py` named `rows/X157/probes/ipsi_route.py`, which is gone. It now names the copy
   in the audit's evidence.
2. **Major, fixed: a complete run would have been deleted.** The VM's life was 10 h from creation for 9.54 h of measuring, with setup and a 15-minute idle check
   on top, and the harness stopped at 10 h. Attempt 4 ran a few per cent over its estimate. Plan section 5 retains 18 h projection, 20 h stop and 24 h
   reservation, so these apply. Expected cost stays USD 4 to 5, at most about USD 10.
3. **Major, fixed: the fit step would have stopped.** The brief read the cost forms from the pinned library, which has the older three-class forest.
   It now names a separate reader checkout.

## To watch

The classification forest was 1.44 times off on the spent rare survival hazard design, close to the limit of 1.5. A fresh one is among the
tests, so this pair can still miss. That is a result, not a reason to change the form now.

The pin stays f0ab4206ab, so the run need not wait for the library change to merge. Main has the same timed code (2027-01-02).
