# X184 Preserve distinct survival horizons

## Current state

- State: Exact names now cover the result, datasets, calibration reader and plots. The seconds regression exposed a rounded E-value scope lookup, fixed in 8da8da15153. Six focused regression cases and 120 consumer tests pass.
- Branches: cleverly-tmle `audit/x184` @ b0720eea6ec7.
- Open PRs: No library PR.
- Running jobs: No library PR.
- Open decisions: None.
- Next step: Finish witnesses, docs and implementation review.

## Evidence

- 2026-12-20, e42b72ba6b, locked Python 3.13.18. Ran the B5 journey.py 1000,
  adjacent_status.py and reviews/B5-adjacent/observe.py probes with Python -B.
  Extended the make_estimate capture to all objects for patients(2000), seed 51219,
  cross_fit=False, switched and influence_curve. With times 1209600 and 1209601,
  six of twelve rows retained their own estimate and interval, including when filtered
  alone. The treated relapse risk changed from 0.080032048 to 0.119964236 and the
  relapse difference from -0.079952750 to -0.120045435. Storage, export and reload
  kept eight of sixteen objects including ratios. A ten-second gap kept all sixteen
  and all twelve curve rows matched. See survival/result.py:856-857 and 1091-1120.
- Scratch: %TEMP%/X184-repro (cleanup denied by command policy).
