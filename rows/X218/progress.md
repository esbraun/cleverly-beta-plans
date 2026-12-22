# X218

## Current state

- State: Rev 2 addresses all four findings including same-name retargeting and the learned cap control. Independent repeat review pending.
- Branches: Library `audit/x218` @ b933d94135b pushed, based on b933d94135b with X216 8c56abdf06c. Plans audit/x218 via PRs.
- Open PRs: No library PR.
- Running jobs: None.
- Scratch: Projects/cleverly-tmle-x218 and Projects/cleverly-beta-plans-x218 worktrees (plans sparse).
- Open decisions: None for Eric.
- Next step: Review fitted policy checks. Merge after X216.

## Reproduction on e88577adc2a

Run the compact shift property law at n=400, seed 0, curvature 0.15. Fit the natural course and +0.5 capped at 3 together with OracleShiftOutcome, density ratios, no cross-fitting or simultaneous intervals, max_iter=100, tol=1e-10 and random_state=0. Rebuild OracleShiftDensity from tuple(bin_edges(A, bins)) per fit. Check retained nuisance edges against that tuple and read core_bins and n_bins in density diagnostics.

| Requested core | Actual bins | Capped mean | Contrast | Label on both |
| --- | --- | --- | --- | --- |
| 3 | 5 | 2.858298 | 0.291404 | supported T21 |
| 20 | 20 | 2.856839 | 0.289945 | supported T21 |
| 320 | 320 | 2.856332 | 0.289437 | supported T21 |

All three retained grids matched the supplied edges. The label limits mentioned policy maps only. A learned LogisticRegression(max_iter=1000) at 20 bins gave experimental on both outputs. The in-sample route in src/cleverly/_support.py lines 2331–2341 reads the density family alone. The original interpreter used cloudpickle from a sibling environment. The row now has its own locked dev environment.
