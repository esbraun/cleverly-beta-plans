# X132 rev 13: implementation notes (Part A)

Gaps or errors found while implementing plan rev 13 on branch claude/project-thread-nzzhpp.

1. Test 32(k) says "a 4-member fit, family 6". A binary fit with missingness has 3 members
   (propensity[1], propensity[0], missingness), and with slopes-only the family would be 3, not
   2. The test uses a stand-in with 3 arms plus missingness (4 members) and 2 slopes (family 6).
   Restate 32(k) with a member count that a real fit gives.
2. Section 4 names a learner-assessment value `_iw_reference`. `LearnerCheck.values` holds floats
   only, so a string reference cannot be stored there. The code records `_iw_draws` (NaN under a
   chi-square reference), which carries the same information, and names the reference in the line.
3. The large-call form (`_LARGE_CALL_FORM`) defaults to "descriptive" and `_LARGE_CALL_RATE` is
   None until P0-d and S1N measure the fallback. Both, and `S1N_ADMISSION` in
   tests/studies/inverse_weight_calibration.py, must be set from P0-d's reading before S1N runs.
4. `PROVISIONAL` in the study still has L2_interaction 0.2, while rev 13 says c = 0.18 is fixed.
   This was left untouched, because changing it would move committed readings. Settle it in the
   plan.
5. The plan's floor sweep (f10 fields at several floors) was reduced to FLOORS = (10,): the study
   copies the f10 fields from the main reading. The redraw cost of a second floor at
   n = 10^5 was not budgeted in section 6.
6. The design adds cells C4__cluster (LC oracle) and C4__learned (L0 logit) so the clustered
   disclosure and the learned-score reading each have a declared row. Section 5 lists C4 as one
   cell. Confirm the split.
