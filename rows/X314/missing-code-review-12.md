# X314. Implementation review of missing mechanism recovery

**No blocker, major or minor in this change.** Static review of
`src/cleverly/fluctuation/_bounded_root.py` from `68579f9b8f0` to
`0b96d4344a38` against [plan](plan.md) rev 12, [missing safety](missing-safety.md)
rev 3 and its [review](missing-review-12.md) at plans `cc943352cb49`.
No execution or new fixtures. The [hold](row.md) remains.

- In `mechanism.py:782?884` the free and clipped paths still select their
  own endpoints first. A failed qualification of an otherwise solved free
  answer without a failure flag can reach recovery, as can a missed clipped
  answer after hybrid search. The unclipped nonconvergence, failure and
  zero-weight exits are unchanged. The recovered endpoint must pass again,
  including the Newton gradient where required.
- In `_bounded_root.py:345?462` the initial connected solves still verify
  their own columns. A miss, separation or failed full verification stops
  there. No qualifier or a passing assembly returns the original answer.
  No positive mass returns zero as before. Empty active support cannot
  start a retry. The missing caller bypasses the solver at rank zero.
- Only a rejected verified assembly with active columns starts one joint
  pass. The closure reads the reset coefficient buffer. The union of
  nonzero supports uses positive-weight rows and keeps the original mass
  divisor, including mass on rows with zero design. Each trial maps from
  recovery units once into a full coefficient. Both checks see that same
  vector. Final verification includes inactive columns and qualification
  repeats after assembly.
- In `_solve`, entry, neighbors, directional updates and polish use the
  same success predicate. Only a passing probe sets the plateau flag.
  Rejection leaves the remaining search available. Scalar recovery has
  one directional advance. Multivariate recovery shares 100 attempts per
  active column across restarts, plus at most 20 coordinate sweeps with
  at most one polish each. Stall, separation and exhaustion can still
  return a miss without implying infeasibility.
- In `_missing_step.py:139?217,270?311` the qualifier maps through the
  design onto clipped predictions for the original gradient, full-span
  correction and strict margins. The selected coefficient is checked again
  on required rows with gain and overshoot checks. Strata remain separate
  and the assembled score is checked independently. No shared tests,
  exemptions or thresholds changed in this diff.

The [fourth review](independent-plan-review-4.md) finding 1 still needs
the paired availability evidence. Apply plan section 3 before adding
fixtures, including dependent outputs beyond what the route probe records.
