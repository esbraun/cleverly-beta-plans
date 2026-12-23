---
order: 201
priority: S1
title: [Check density grid resolution on T21](scope.md)
status: S1 EFA-035 merged #1287
owner: audit/x218
next: Complete.
---

## Log

- 2026-12-22: X218 claimed.

- 2026-12-22: Reproduced the unsupported three-bin label. Rev 3 and independent reviews cover fitted grid survival, oracle boundaries, policy identity, replay, cached references and the separate learned route.
- 2026-12-23: At +0.5 capped at 3, the 320-bin primary supports the five scored targets. The 20-bin Python property supports only the capped shift versus natural course with both nuisances correct (94.9% coverage over 4,000 draws). Three bins and collapsed boundaries are experimental. The separate learned 40-bin route rejects cap 3 and accepts cap 5. See test_t21_grid_by_target and test_t21_stacked_learned_grid_and_map_are_separate in tests/unit/test_policy_map_label.py. Existing numerical evidence stands.
- 2026-12-23: Counted retained ATMLE arrays during parallel selection. Diagnosed the Riesz sweep mismatch on Linux and retained the numerical checks with an independent stopping test. Dedicated Linux run passed 222 focused tests and 84,094 fast tests at ad1c98f2e27, 2,818 skipped and 15 expected failures. Passed 945 integration tests at 91fba57c472. Verified snapshots and deleted the VMs and disks.
- 2026-12-23: [Library #1287](https://github.com/esbraun/cleverly-tmle/pull/1287) merged as dda41e90a21 after [PR CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51322257535) and [full CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51322765895) passed at 6b030320ab9. No outstanding branch runs. Independent post-merge review confirmed both criteria, including compatibility with X287. All 15 focused merged-tree checks passed.
- 2026-12-23: [Main CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51348600871) passed on dda41e90a21. All 26 applicable jobs succeeded. The full profile already covered the property differential. Closed X218.
