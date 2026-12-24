Verdict — Correct the explicit-contact test before the probe. No production or carry math blocker found. The row hold remains.

# X314 early probe fit review

0 blockers, 0 majors, 3 minors, 0 nits. Static review on `codex/x314-segment` from
`a0e7ec11fe2132f7e431afee41b6d7f080db9b61` to
`9b60ff835de3dc5b64687172328e57dc3ca4f36d`, against plans
`b1089abe3c3572105e665e626cfe1c9c9a3deab1`. Scope is the treatment fit,
mechanism result and fit tests. No fits, tests, mutations or studies run by this reviewer.

## Verified

- Both policies take the free solve and independent finish. Positive rows use the
  correct box subset and the original sample size. The masked full-layout free
  score precedes segment selection for that indicator. Actual scores, scales,
  convergence and likelihood use the stored result. In the explicit two-group
  case the second group moves upward under projection with a negative residual,
  so identity leaves the original score miss visible.
- Strided columns select each arm, then contiguous terms within stratum.
  Coefficients and fractions use matching indicator-major order. On a carry from
  .2 with a saturating positive tilt, local upper odds are .75 and interpolated
  probability is 1/(1+4 times 3 raised to minus alpha). Zero skips extrapolation.
  The former-rule comparison precedes projection on evaluated tilts.
- Replacing the obsolete bounded-solver and overshoot veto assertions is needed.
  The new tests keep the negative-gain witness and force free misses, dilution,
  asymmetric carries and distinct fractions. The earlier multi-arm entry gives
  room for the original production root while preserving its coefficient,
  likelihood and score checks. No lowered acceptance threshold or exemption.

## Findings and remedies

1. Minor, required before probe — `tests/unit/test_treatment_fit.py:179`.
   The coordinator reported the explicit case failed. For entry .55 the odds
   wall exceeds .6, so .6 binds. For .3 the odds wall is at most .5625.
   Only one stored prediction reaches .6. Expect one explicit contact, keep
   two upper contacts, and pin the two distinct endpoints. This corrects the
   oracle without changing production.
2. Minor — `src/cleverly/fluctuation/_treatment_fit.py:193,334–343`.
   If the actual gain check raises inside `_treatment_segment.py:275`, its
   local checks never return. The rejection then has the free gain, objective
   and discrepancy at top level where success reports actual values. Preserve
   free values under `free` and pass through available failed checks, leaving
   unavailable actual values absent. Force a second-stage gain failure and
   check the rejected diagnostics. The fit already aborts.
3. Minor — `src/cleverly/fluctuation/mechanism.py:203–207`.
   The carried-field comment describes coincident truncation. A production
   interior free update may project on a carry alone. Document the local box
   and shared production fraction for complete Q alongside the shared epsilon.

## Owner response

1. Corrected the fixture to distinguish one explicit contact from two effective contacts and pinned the endpoints.
2. Kept rejected segment checks separate from the free proposal.
3. Corrected the carry comment for local projection and shared fraction.

Adopted in 582f240ce8b and 68579f9b8f0. All 46 fixed treatment fit and segment checks passed.
