# X427 amendment checks, 2027-01-01

All five findings confirmed. Scratch source only. Read the review and prototype at
520be3d48. Compare f53face3e, the patch without its first hunk, the full patch and
the amended prototype. Also checked the two changed source modules from main
948ca9026 with the amended prototype. Use independent-plan-review/derivative.py
and inputs.py, then probes/amend.py (--check on the amendment).

- M1. Removing the partner gives experimental, supported, experimental respectively
  on BASE, Rev 1 and the review patch. The last two intervals agree. Two further
  false promotions on the review patch, a removed response and a 1999-row assignment,
  are experimental in Rev 2. The override, reordered assignments and request
  controls are in section 2a. No detection of same-size substitutions is claimed.
- m1. The four named tests failed unchanged. Both in-sample comparisons expected
  .02823233 instead of .02827505. The cross-fit required absent leverage and the
  derivative test treated a public result as provisional. All four passed after
  the specified edits. Five modules passed 205 tests with 72 warnings.
- m2. Intact stacked ATE gained supported and matched [.08437,.17736]. RR stayed
  experimental. The derivative evidence is absent without the partner.
- m3. The six-step replay actually read supported on BASE and the patch. Rev 2
  kept [.074717,.161404] and changed it to experimental. The nine-step solution
  stayed supported. Of 136 estimates in inputs.py, two capped estimates differed
  from fit in label only, seed index 2 of the balanced unsolved ATE and ey1.
  Three-fold strata and unconfigured DR fits refused before replay as before.
- m4. Main runs independently. At be5b42774 plus the review patch the public call
  reproduced few_rows 8 and 142.771 without a second correction. Neither walk had
  not_solved there. X413 must add it for the cap when replacing the current guard.
  The handoff lives in section 8. No X413 file changed.
