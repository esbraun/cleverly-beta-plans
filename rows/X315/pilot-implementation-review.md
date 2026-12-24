# X315 safety driver implementation review

Needs another review. Zero blockers, two majors and one minor. Static review
at 1a9db95ed2b against plans 320715c43d3c. The later changes through
fbbda62f121 are restricted to [forecast remediation](pilot-forecast-review.md).

- Major 1. run.py:289–309 checks hashes yet trusts saved forecast inputs.
  With an altered and re-enveloped pilot summary the projection can use
  different coverage counts. Rebuild the summary from all draws and check
  exact equality before projecting. Test changed inputs with intact hashes.
- Major 2. fits.py:146–152, run.py:140–152, controls.py:121–129 and
  records.py:139–166 miss forced-20 diagnostics for discrepancies first
  detected in validation, including a law 11 M1 center mismatch beyond the
  prefix. Earlier failures can trigger refits that the inventory rejects.
  Preserve the first discrepancy and require exactly one diagnostic where
  applicable. Test both failure paths.
- Minor 1. aggregate.py:317–332 divides forced-20 prefix successes by the
  entire 400 on a stopped law. Separate planned prefix, extra diagnostic
  fits and full identity-derived baseline denominators.

The X321 integration at c8bb81cde7f changes one-sided half-level behavior.
It does not affect the measured fits. The three new study-tier entries
are necessary for the driver, fit and sizing tests. No lowered thresholds
or validation exemptions.

## Remediation

| Finding | Action | Commit |
| --- | --- | --- |
| Major 1 | Rebuild and match settings, controls, all draws and summary before projecting or verifying, including the fixed B1 controls. | d44b52227c6 |
| Major 2 | Validate in the draw context. Retain the original error and capture the extra diagnostic on a flagged key. Test post-prefix center and earlier fit discrepancies. | 16e98f3f6fd |
| Minor 1 | Separate forced prefixes, discrepancy checks and full baseline denominators. | 1091867ea52 |

All adopted. The executor reports 14 deterministic driver tests and Ruff passed.
No fit, smoke, pilot, forecast or study seed inspection ran locally.
