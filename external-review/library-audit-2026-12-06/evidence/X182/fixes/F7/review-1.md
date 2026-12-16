# X182-F7 plan review 1 (Opus medium, 2026-12-06), and remediation

Sound: the theory for every floored mechanism (missingness, intermediate, composite observation
factors, DRTMLE's reduced mechanism); every study ran 0.01; the only floor override is the
positivity sweep through `TMLE.retarget`.

| id | finding | remediation in plan rev 2 |
| --- | --- | --- |
| M1 | Sharing F5's predicate loses or mislabels the condition, and the policy drop would remove it | own predicate, strip-and-replace and advice; `without_truncation` stays g-only |
| M2 | Inside `point_truncation` the g-groups early return skips the natural course, IPSI and declared-treatment fits, which divide by the floored mechanism | computed from the data flags, independent of the g-groups |
| m1 | Direct Riesz fits no missingness mechanism | exempt |
| m2 | Reuse the `bounded_mechanisms` test and name the mechanisms | same data flags; sentence names them |
| m3 | Missing tests: a 0.01 sweep row on a 0.3 fit, the advice text | added |
