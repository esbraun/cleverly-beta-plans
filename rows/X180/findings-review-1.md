# X180 findings review 1

Opus (medium), fresh subagent, 2026-12-07, against cleverly-tmle main `4e57880a`. Verdict:
clean, no blocker or major on the X180 surface.

- F1 to F4 confirmed as minors. F1 gains the note that the empty result is an upstream major
  for X156 and X157 (`summary()` also crashes); F4's root cause names `_core.quantity`.
  F3's docs-only disposition agreed (pyplot registration is matplotlib's convention).
- New: F5 (`cause=` on a one-event fit), F6 (survival-view `truth=` keys), F7 (nit: options of a
  fit over time ignored where they do not apply). All three join the minors PR.
- Passed on: a CDE `TMLEResultSet` support reason names missing data on complete data (X182 or
  X151).
- Coverage closed by the reviewer (all pass): curve values matched point by point on LTMLE risk,
  survival, RMST and RMTL (by hand), the difference panel's sign and label, continuous-time
  survival with two causes, effect curves with `by=` and `at=` and a truth function, dose-response
  points; `band=` choices; forest on mixed scales and result sets; sensitivity on ratio
  estimands; confounding on an OR E-value and on time-to-event.
- Still open after the review: NaN or refused cells inside a curve, and zipper `estimand=`
  selection beyond the existing tests (closed below in coverage).
