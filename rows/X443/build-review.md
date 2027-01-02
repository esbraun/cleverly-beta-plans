# X443: independent build review

Reviewed 2027-01-02 at cleverly-tmle f96c9af7, then joined with main 8bb388dc (4671da2e).

**Verdict: clear. 0 blockers, 0 majors, 0 minors.**

- The nine lines are the reviewed rule: the row mask is taken first, then the exact binary shift, for a level
  loss with components, a spacing between zero and one and a variance in the normal range. Both moment ratios cancel
  the shift, under fold centring too. Nothing stored changes.
- The reviewer's script (`evidence/review/guards.py`) gives the same limits on the build as the trial did: the unit
  interval at 1e-150 and 7e-153, stored and fresh, in both orders. The pair stays withheld at 1e-153, 1e-154 and 1e-160.
- The new tests have a nonzero allowance as witness and compare seven quantities in both directions. The build report
  records their failure on the parent and under both planted faults.
- The two documentation changes say what the plan review accepted. No study has such spacings.
- On the joined head: 544 near tests, the `static` tier (12,607), the docs build, the docs-impact check and ruff pass.
