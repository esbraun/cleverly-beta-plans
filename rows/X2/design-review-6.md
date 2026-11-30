# X2 S1 `replicate-weight-tmle`: design review 6 (revision e259c9fb1)

**Verdict: queue as is.** The round-5 S1 fix is correct. The targeted tests pass:
`test_replicate_weight_design.py` and `test_replicate_weight_shards.py`, 62 passed
(`/tmp/claude-0/x2-s1-dr6/tests.log`).

Counts: 0 blockers, 0 should-fix, 2 nits. Neither nit changes the declaration.

## Checks

### The 0.5 floor is applied per arm

`reporting_only_arms` reads each counted arm's own `arm_pass` and adds that arm's identity rows. A
well-powered sibling keeps its gate.

- In my check, a synthetic A15 (L) bootstrap arm at 0.935 is the only entry,
  `A15__linearized_bootstrap` with a pass of 0.247.
- `G0_REPORTING_ONLY` is keyed `cell__arm`, and so are `g0_gated` and the verdict.

### A correct arm cannot reach the switch

I took an arm at the edge of its allowance, centre = oracle·(1 − a), at `R_CAP` = 60,000. Its
designed pass stays far above 0.5:

| arm | centre SE at plan | 1.25 × plan | 0.012 |
| --- | --- | --- | --- |
| A15 (L) or (R) | 0.95 | 0.93 | 0.76 |
| A31m (R) JKn | 0.92 | 0.89 | 0.72 |
| B15 | 0.90 | 0.86 | 0.76 |
| S3 | 0.96 | 0.93 | 0.84 |

So an arm inside its allowance never falls below 0.5 unless its centre SE is far beyond any extension
the pilot allows. Only an arm whose centre lies below oracle·(1 − a) can be made reporting-only. Its
`g0_defect` clause then reads its likely red as a defect suspect, which is consistent with the
allowance.

### `g0_defect` in reporting-only rows

A reporting-only row's G0 is `not g0_defect(...)`: it goes red when the interval lies wholly outside
[oracle(1 − a), oracle(1 + a)] or wholly outside [0.93, 1.07]. G1 and G2 still gate. Before the pilot
the oracle is `nan`, and the clause then reads the band alone. The witnesses cover three cases:

- a ratio of 1.3 reads red;
- an edge interval near 0.94 reads green;
- an interval wholly below the allowance band reads as a defect.

### `calibration_failure` reads the intervals

The function no longer reads `passed`, so a reporting-only or fallback row is read like any other.

### Family false red

`family_false_red` and `cell_pass` skip the reporting-only arms through `skip=`. At the plan nothing
is skipped: R still equals `SIZED_REPLICATES`, and the family false red is still 0.0987.

## Nits

- **N1.** `calibration_failure` now has no red guard. Its docstring claim, "a row inside the G0 band
  with G1's coverage is never one", holds only because of `R_CAP`:
  - an interval inside [0.93, 1.07] has an upper end of at least 0.93 + 2h;
  - "wholly below oracle(1 − a) − 2.576·se_oracle" (about 0.943 at L15) therefore needs h < 0.0066;
  - that is R above about 73,000, beyond the 60,000 cap.

  If the cap is ever raised, a green row could move the df floor. The fix is to add
  `if ratio within band and coverage lower ≥ 0.90: return False`, or a test that pins the bound.
- **N2.** The reporting-only witness centre of 0.935 implies a fit factor of about 0.962, which lies
  outside the 0.025 allowance. A real pilot would usually route that arm to `diagnose` rather than to
  the fallback. The witness is fine as a unit test, but its comment could say so.

## Resolution

Commit `da16ef672` on `claude/project-thread-xe2yph` (pushed).

| finding | status | resolution |
| --- | --- | --- |
| N1 | fixed | `calibration_failure` returns False for a row whose SE-ratio interval lies inside [0.93, 1.07] with coverage lower at or above 0.90. A narrow in-band interval below the reference's lower bound pins the guard, so a raised cap cannot move the df floor on a green row. |
| N2 | fixed | The witness comment says the 0.935 centre implies a fit factor of about 0.962, outside the 0.025 allowance, so a real pilot would usually route it to `diagnose`; the test only exercises the per-arm floor. |

Then commit `283db93a3` made the pilot resumable for the runner brief (`s1-pilot-brief.md`). Outside
the driver it kept no checkpoints, so a container restart would have lost the whole 13.8 CPU-h pilot.
