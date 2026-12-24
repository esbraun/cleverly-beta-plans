Merge after fixes. 0 blocker, 0 major, 0 minor, 0 nit.

# X316 G51 repeat statistical claims review

Both prior findings are resolved. This static review covers only the remediation recorded
at plans commit `6804e9d4ac15` and the wording in `tests/studies/survival_dr_tmle.py:30-35`
at library commit `db5a9683934db995ba3cf55a94ab8915f22b5108`. No tests or fits ran.

## Verified, no finding

- Minor 1. The declared margins and shared defaults require the full 99% Student t interval
  for bias inside plus or minus 0.2 empirical SD and a 99% Clopper-Pearson lower limit
  of at least 0.90 for coverage. A mean reported SE to empirical SD ratio of 1.19 with a
  99% percentile bootstrap interval of [1.15, 1.23] fails as the revised text implies.
  See `tests/studies/evidence/registry.py:35-45`, `performance.py:150-199` and
  `inference.py:40-42,248-298` in that directory.
- Minor 2. The cap applies to the drift-corrected fit per cell. Exactly 60 failures in
  6,000 draws meet the 1% cap, while 61 exceed it. Other checks still apply.
  See `tests/studies/survival_dr_tmle.py:75-78,112-115` and
  `tests/studies/evidence/failures.py:147-149,870-877`.

## Findings

None. Only the docstring changed. The study is unaffected.
