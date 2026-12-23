merge after fixes

X218 Riesz Rev 2 implementation review, cleverly-tmle f702405c10e..2912f283a2a. Counts are 0 blocker, 0 major, 1 minor, 0 nit. This verdict covers the test change only. The parent owns the direct GCP investigation, revised paired WSL runs and global gates. Acceptance remains open under riesz-plan.md §§5–9.

## Verified, no finding

- The only changes are to the streamed tests and the record writer description. In tests/unit/test_riesz_streamed.py:186–235 the 1,000-row theorem path excludes CV training calls. At the traced c1 of 0.5, the unique selected object identifies the exact full-path call from _riesz_dense.py:144–160, including the preceding coefficient split copied before the solve. Both duplicate columns on each row set, both penalties, level, coefficients, convergence and integer count are checked. Equal columns and equal penalties make redistribution at fixed sum and common sign immaterial to predictions and objective. The WSL trace demonstrates why the historical count can change without a changed decision.
- Lines 103–146 preserve the arithmetic and both stopping rules of min_distance.py:386–453, including rejection without overwriting raw state. The reference uses neither solver helpers nor the proposed count or solution. The capped replays also check the zero-cap case if k is one. Lines 176–183 recompute signed stationarity and inactive inequalities on the returned fit. The three-coordinate test changes signs at sweep two and stabilizes at three. Multiplying the final solution by G gives the signed target (1/4, 3/4, 7/4).
- I independently suppressed the first successful active finish on each call for the three-coordinate control in memory. Both capped replays passed at the delayed count 4 and preceding cap 3. The reference returned 3 and rejected the mutation at line 174. The parent separately reports six short tests passed and seven mutations caught, including the delayed selected duplicate finish.
- The shared test change is justified and narrowly pinned. Lines 221–255 retain archive key equality and the integer scalar 3, replace only policy-theorem/sweeps with exact live checks, and preserve every other counter, discrete field and numerical bound. Both archived representers retain 1e-10, streamed comparisons retain 4e-12 and member isolation still checks exact sweeps at line 757. No lowered floor, accepted red cell, dependency pin, host branch or new allow-list. Disclose the replacement in the PR.
- No estimator, inference, study, artifact, provenance, plot, refusal, public interface or support change. No learner additions, class or configuration reads, certification or learner documentation changes. No new interpreter-specific construct. The writer and streamed test now describe the exception.

## Finding

1. **Minor** at tests/unit/_riesz_dense.py:7–8. The baseline still claims bit-for-bit agreement with the archive. The comparison permits rounding and checks the sensitive count against the live first stop even when the archive differs. Update these two lines to describe the rounding bounds and policy-theorem first-stop check. The other Riesz bit-for-bit claims found concern separate same-host or persistence comparisons.

## Remediation

| Finding | Disposition | Reason |
| --- | --- | --- |
| 1 (minor) | Fixed in `4faad1b3ba6` | The baseline docstring now describes rounding bounds and the live first eligible stop for the policy-theorem sweep count. |

`ruff check tests/unit/_riesz_dense.py`, `ruff format --check tests/unit/_riesz_dense.py` and `git diff --check -- tests/unit/_riesz_dense.py` passed. C1 imports the helper, but no tracked study manifest lists it. The new commit changes HEAD-based resume keys as usual. Only prose changed, so existing results stand.
