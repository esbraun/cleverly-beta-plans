Merge after fixes for this scope. 0 blockers, 0 majors, 0 minors, 0 nits.

# X314 guarded DR entry and refits, repeat review

Reviewed only B1, M1 and m1 from [the first review and response](dr-entry-review.md)
at plans `557f080aaa7a`, their dependencies and regression fixtures on library
`codex/x314-treatment`, `2a5dadc2c28..70ea162899eaf1ddfbcd7c03fc62c161ce039465`.
The separate [row hold](row.md) remains in effect. No launch or merge is cleared.

## Verified, no finding

- **B1 resolved.** In `tmle.py`, an active pair now checks both the production declaration
  and cached known propensity before projection, then the companion declaration. This
  catches .5 above .45 even on original rows without metadata. In `positivity.py`,
  the fixed-g companion at .03 also rules out a .1 floor on explicit and default grids.
  The .02 replay retains evaluation. Free complete-Q keeps its absent pair.
- **M1 resolved.** `targeting.py` passes the active treatment and observation bounds
  to `_dr_entry.py` at entry and refit. This catches a zero numerator over a floor of
  1e-310 even when the ratio is finite, for fixed and composite gr1 and randomized
  gamma divisors. The 1e-50 controls remain usable. A training failure takes priority
  over a companion failure. Ordinary signed targets keep their fit bounds in
  `drtmle.py`, while the five-regression refit uses the sweep bounds.
- **m1 resolved.** The batch retains the original row and arm index for raw values
  and reports the effective denominator separately. A nonfinite e now identifies
  the shared mechanism and five regressions in the public refit failure record.
- Reviewed the added cases in `test_dr_entry.py` and `test_treatment_replay.py`.
  They exercise the failures and controls without relaxing any existing check.
  The owner reported 20 entry and 15 replay cases passing. This repeat was static.

## Findings

None. No further remediation for these three findings.