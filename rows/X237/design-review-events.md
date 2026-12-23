# Design review: `in-sample-design-width-events`

Fresh-context Opus 5.6 review, 2026-12-23, at cleverly-tmle `c0a17fd80`. Two must-fix, two should-fix, three low. All are fixed at
`f264877c`, except the last, which waits for registration. No law, size, seed or margin moved.

1. *Must:* the module list missed five modules that an import of the longitudinal study's helpers pulled in. The import is gone.
2. *Must:* `NARROW_CEILING` was one number, and `test_method_evidence.py` reads it by cell. It is a table now.
3. *Should:* the calibration band passes a true ratio down to about .94. `regenerate.py` now declares that a design at the limit whose
   interval lies wholly below .98 is published as past the tolerance.
4. *Should:* the red-cell reading names what a red `uneven_4k` or `rare_4k` withdraws.
5. *Low:* the runner module says what the cells cannot see (`rare_4k` is an easy case, and pooled arms or raw counts would stay inside).
6. *Low:* two inexact phrases.
7. **At registration:** `clause-binding-reasons.csv` needs a row for `names_width / coverage floor`, implied by "every completed fit".

Verified: each width is the widest that keeps 99.5% of draws (.9966, .9964, .9996, .9989 inside; .964, .900, .993, .9875 with one more
column), both truths, the learners, the seeds, the pass probability above .99, and that the verdicts and failure rules agree.
