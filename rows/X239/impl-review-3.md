# X239 implementation review 3

**Verdict: merge. One doc sentence should be narrowed first; no further review is needed.** Every fix of review 2 does what its
table says, and no checked label moved, except that m1's scope sentences are still a little too wide.

Counts: 0 blockers, 0 majors, 1 minor, 1 nit. Reviewed `4d933b80` alone in cleverly-tmle, 2026-12-22. Study files not reviewed.

## Verified, no finding

- **Direct calls, default `own_target`.** `linear_functional` on the guarded three-arm fit (`D10.three_arm`) is experimental.
  `derived_bootstrap` is experimental for percentile and BCa on `D10.three_arm`, `G11.nodes4` and `G12.nodes4`. This used
  supported records of each row placed on synthetic draws, since no real fit gives all six. With `own_target=False` the BCa
  case is supported on all three rows and the percentile case on `G11.nodes4`, so the new default is what changes them.
  On `T01.binary`, which declares no targets, both functions stay supported.
- **Internal callers.** `derived_bootstrap` is called only by `with_derived_bootstrap`, which always passes a boolean.
  `linear_functional` is called only in `longitudinal/estimator.py`, always with an explicit value. `incidence_total()` passes
  `False` through `_linear` and has no target check, but no declaring competing-risk row licenses `derived`, so it cannot
  read supported there.
- **Labels unchanged.** 344 records are identical at `5fdbad78` and `4d933b80`'s `src` (label, row, reason, limits, value,
  bootstrap label and reason): `contrast()` and `ratio()` on four composite fits; reported estimates, `contrast()`, `ratio()`, `rmst()` and
  `rmtl()`, with and without `versus`, on G11.nodes4 with and without its 200 refits.
- **Mutations.** Each fails exactly one test: `linear_functional` back to `False` (`TestDirectCalls`, point row),
  `derived_bootstrap` back to `False` (`test_a_direct_bootstrap_summary_of_measured_risks_is_experimental`), and `ey1` and `ey0`
  swapped in the `retarget` callback (the `retarget` route).
- **Docs.** The `inference.md` sentence is true. The two rewritten user-guide sentences (review 2, m2) are clear and true. The split paragraph passes the prose tests.
- **Rules and tools.** No conflict with `CLAUDE.md`, `docs/architecture-invariants.md` or `.claude/rules/`. 360 tests pass in seven
  targeted modules, prose included. Ruff check and format are clean. Not run: mypy, the docs build, the fast suite.

## Minor

- **m1. The scope sentences still include `DRTMLE` fits that match no row.** `docs/user-guide/reading-output.md:341-345` and
  `docs/technical-reference/point-treatment-tmle.md:327-331`.
  - **Fails on:** an in-sample `DRTMLE` with three observational arms, a binary outcome and only the outcome missing. All nine
    estimates read "No registered study covers this configuration. Nearest row: D10.outcome". So "its study measured all or some of
    them" is false, and requesting `ATE()` does not help. `D10.outcome` is two-arm, and the three-arm `D09` needs a randomized treatment.
  - **Also:** the user guide's "They are ..." reads as the full list, but the stacked `outcome_by_arm=True` rows (`T53.stacked.*`)
    declare targets too, with complete data and cross-fitting. `point-treatment-tmle.md:1312-1330` documents those.
  - **Smallest fix:** say "`DRTMLE` with two arms when only the outcome is missing and ..." on both pages, and
    "These include" for "They are" in the user guide. The technical page's table already gives the arm counts.

## Nit

- **n1.** `docs/technical-reference/point-treatment-tmle.md:343-345` still names only `smooth_contrast` and `ratio_contrast` as the
  direct calls that read experimental. Add `linear_functional` and `derived_bootstrap`, as `inference.md:964` does.

## Remediation (2026-12-22)

m1 and n1 are fixed in cce94bbf. No further review: no blocker or major.
