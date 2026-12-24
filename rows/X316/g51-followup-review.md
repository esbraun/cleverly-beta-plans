Merge after fixes. 0 blocker, 0 major, 2 minor, 0 nit.

# X316 G51 follow-up implementation and statistical claims review

Scope is library commit `a34772db38651d226651e6623044fd101b5cbd59` against its parent after X237.
This was a static review of the diff, source and committed evidence. No tests or fits ran.

## Verified, no finding

- With all mechanisms held the auxiliary scores vanish. The ordinary risk score uses the
  bounded product. At W=(4,4) in randomized L-S, assignment times retention through visit four
  is about 0.00304. The 0.01 floor binds on an open neighborhood. The revised wording correctly
  permits residual drift without claiming bias for the fitted hazard or guaranteed coverage.
- All 18 passing primary rows in `performance-tests.csv` name only the drift-corrected fit.
  Hazard LTMLE contributes paired readings in `paired-difference.csv`. The two guards share
  a hazard score under declaration and can stop differently. The theorem and support docstring
  now distinguish this from independent gating. The evidence page and reciprocal theorem
  heading resolve. No link changed.
- Only prose changed. No estimator, learner, support key, label, gate, exemption, study declaration
  or artifact moved. The study is unaffected. Its manifest lists the edited module. The provenance
  test checks Python module membership and preserves the original run hashes. No module gap,
  container or R runner change calls for a provenance revision, restamp or rerun.

## Findings

1. Minor, `tests/studies/survival_dr_tmle.py:32-33`. A ratio of 1.19 with a 99% bootstrap
   interval of [1.15, 1.23] meets the stated point screen but fails `performance.py:150-168,197-199`
   and `inference.py:40-42` under `tests/studies/evidence/`. Say the entire 99% bootstrap interval
   must lie within [0.8, 1.2]. For precision the bias gate checks the 99% Student interval for
   bias against plus or minus 0.2 empirical SD (`inference.py:272-298`).
2. Minor, `tests/studies/survival_dr_tmle.py:33-34`. "Under" excludes exactly 60 failures in
   6,000 draws. That count meets the cap in `tests/studies/evidence/failures.py:147-149,870-877`.
   Say the subject failure share per cell must be at most `FAILURE_BOUND`. The other checks
   still apply. Neither wording issue changes any recorded verdict.

## Remediation

| Finding | Fixed in library commit | Reason and verification |
| --- | --- | --- |
| Minor 1 | `db5a9683934db995ba3cf55a94ab8915f22b5108` | The docstring now requires the entire 99% Student t interval for bias to lie within ±0.2 empirical SD of zero and the entire 99% percentile bootstrap interval for the SE ratio to lie within [0.8, 1.2]. Checked against `performance.py:150–168,190–199` and `inference.py:40–42,272–298`. |
| Minor 2 | `db5a9683934db995ba3cf55a94ab8915f22b5108` | The subject failure share per cell may equal `FAILURE_BOUND`. The other gates still apply. Checked against `failures.py:147–149,870–877`. |

Ruff lint, format check and `git diff --check` passed. Only the study docstring changed. The study is unaffected.
