# X141 part 2: implementation review 5 and its confirmation

Opus medium reviews of cleverly-tmle `claude/x141-p2` at 2c906153d0 (review 5) and 9b0140045c
(confirmation), 2026-12-18.

## Review 5

- **B1.** The boundedness test's linear program (`min_distance.Boundedness._ratio`) was priced
  at `16 p^2` times a coefficient fitted from two small grid readings. Measured alone it needs
  up to about 27 times that (scipy's conversion of the dense constraints and HiGHS's copies), so
  a wide singular fit could run about 13 times past its term. Answer (9b0140045c):
  `tests/diagnostics/x141_riesz_memory/program.py` measures the program alone (17 cells, 500 to
  4,096 columns, ranks 0.3 p to 0.99 p up to 2,000 columns and to 0.9 p beyond), and the
  `program` coefficient is floored at its largest reading (26.7).

## Confirmation

- **M1.** The guard passed `program=True` for every stage, while `FACTOR` was measured on counts
  that include the program only where `linprog` ran. Wide fits were over-predicted by 1.8 to 8.7
  times and the refusal's stated factor was false. Eric's card ("How should the Riesz memory
  guard count its rare linear program?", recommended "Check it when it runs"). Answer
  (44ba04f62c): the guards count no program before the first learner, and `FACTOR` (2.75) is
  measured on the guard's own counts. `riesz_memory.check_program` prices the program from its
  exact columns and rank just before `linprog` (`PROGRAM` = 26.95 times `16 p (k + 1)`, the
  largest reading) and refuses there: under `max_memory_bytes` beside the admitted phase, in place
  of its `eigh` term; otherwise against the memory available then.
- **m1.** The page claimed rank 0.99 p up to 4,096 columns; it now states the measured ranges.

A confirmation pass on 44ba04f62c is running.
