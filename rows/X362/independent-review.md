# X362 independent review of the finished change

2026-12-28. cleverly-tmle `ab5b4c29` against `f51e492a`. The findings were formed before opening the build notes and the PR text.

**Verdict: request one change.** The estimates, intervals and stored weights are right on every route that accepts a fitted policy. The check for unseen treatment levels now reads the wrong folds' policies. It refuses fits that worked before and lets one unsupported fit through. A tested patch is [here](evidence/independent-review/level-support.patch).

0 blockers, 1 major, 1 minor. Two older defects are listed at the end.

## Major: the check for unseen levels reads every fold's policy

`src/cleverly/longitudinal/sequential.py:3707` (before any learner) and `:4077` (each regression).

`_check_policy_arm_support` refuses a policy that sends someone to a level with no row to fit it on. For fold `k` it gets the stitched plan. That plan now holds the policies of all folds, but fold `k`'s regression is only read under fold `k`'s policy. Before the change the check read fold 1's policy for every fold, so this is a new form of the old mistake.

**Fits refused without need.** Suppose fold 1's policy never uses level 2 and its training rows have no level 2. Fold 2's policy sets everybody to level 2 and has the rows for it. Both estimators now refuse. `SDR` answered this correctly on main.

| 20 random splits, 1,000 rows, 2 rows at the rare level among followers | `LTMLE` ran | `SDR` ran |
| --- | --- | --- |
| main `f51e492a` | 20 (wrong policy) | 17 |
| this change | 11 | 11 |
| with the patch | 17 | 17 |

The treatment model is estimated here, so the earlier refusal of a level missing from a training set does not catch these cases first. The 3 splits still refused lack the level in the fold whose policy needs it ([reach.py](evidence/independent-review/reach.py)).

**A fit let through.** Suppose fold 1's policy sends only some of its training rows to level 2, and none of them has level 2. `LTMLE` then predicts at a level it never saw and reports an estimate without a word. `SDR` refuses. Both refused on main in this example ([support.py](evidence/independent-review/support.py)). The effect on the estimate should be small, because no held-out row is sent there and targeting uses held-out rows. I did not measure its size.

**Patch.** Both calls pass the fold's own plan. It adds `test_categorical_fold_level_support`: 4 cases, of which 3 fail without the patch (the `SDR` refusal is right either way). With it, 80 tests of `test_fitted_policy.py` pass, as do 784 tests in the 20 neighbouring modules I ran, that file included. Ruff and mypy are clean. Results without a fitted policy keep every bit. The patch changes a refusal, so `guide/early-challenge.md` asks for a repeat review of the fix.

## Minor: the release note leaves out one crash

With a different number of branches across folds, `SDR` with `ratio="density"` also stopped on main, with a shape error, at dose and at mixed visits. The note in [pr-body.md](pr-body.md) names only the dose classifier and the mixed visit's assertion error.

## The four questions

**1. Does each held-out row read its own fold's policy? Yes.** I fitted four folds with four different policies, then refitted with each of the four in every fold. Fold `k` of the first fit must equal fold `k` of the `k`-th refit. The fold mean, influence curve, stored policy, ratio, cumulative weight and every regression step were equal to the last bit. The same comparison fails on main.

| route | result |
| --- | --- |
| `LTMLE`, `SDR`; categorical at one and at two visits, dose, categorical then dose, mixed; density and classifier ratios; branch counts from 1 to 3 | equal |
| the same visit types with a survival outcome at three horizons | equal |
| the same with censoring, except categorical then dose (default ratio only) | equal |
| weights, clusters, `g_bounds`, `stopping="sample_size"`, two workers, kept learners, a stochastic visit beside the fitted one, a contrast (checked on some visit types) | equal |
| saved and loaded | same estimates, arrays and level maps |
| saved, then replayed at three weight bounds (`LTMLE`) | equal |
| bootstrap, repeated splits, one fold, policy-weighted variance | refused, with a reason |
| `survival_model="hazard"`, iterative and one-step | refused, with a reason |
| `SurvivalCTMLE`, `SurvivalDRTMLE`, the g-computation and weighting baselines | refused |

**2. Are the numbers right? Yes.** I recomputed both estimators in plain numpy on a two-visit law with four policies, with and without weights ([hand.py](evidence/independent-review/hand.py)).

| | library | by hand |
| --- | --- | --- |
| `LTMLE` | 1.9368927947 (se .0174902281) | 1.9368927947 (se .0174902281) |
| `LTMLE`, weights | 1.9388324459 (.0182120631) | 1.9388324459 (.0182120631) |
| `SDR` | 1.9369820869 (.0174987475) | 1.9369820869 (.0174987475) |
| `SDR`, weights | 1.9391043233 (.0182121195) | 1.9391043233 (.0182121195) |

The hand standard error includes the library's factor of the square root of `n / (n - 1)`. I also rederived the expected values in the new tests for the survival, mixed and reflected-dose laws, and they are right.

**3. Does anything else change? Only the check above.** 42 fits gave the same bits on main and on this change: no fitted policy, one fitted policy in all folds, tuned caps with both targets, in sample and with four folds. `SDR`'s estimate and standard error are also unchanged to 12 digits in the three fits with different policies that I compared, as the release note says.

**4. Do the tests fail without each part? Yes, for each part that can change a result.** I broke 18 parts one at a time, and 15 broke a test ([mut.py](evidence/independent-review/mut.py)). The other three cannot change a result today:

- the filler that `SDR` stores for an absent branch, which has weight 0;
- the per-row probability in `policy_variance._intervened`, since that variance refuses these fits;
- the stitched `values` of a visit that collapses to a rule in every fold. Only a `Stochastic` node collapses, and it is the same in every fold.

## Older defects, not caused by this change

- `result.diagnostics.learners()` stops with `ValueError: zero-size array` on an `LTMLE` fit with a categorical modified policy at visit 1 and a plain `Shift` at visit 2. Main does the same. The place is `_weight_longitudinal.py:1590`, where a dose visit has no level probabilities. [X367](../X367/scope.md) covers another function, so this needs its own row.
- `cluster_variance="jackknife"` accepts a fitted policy and calls its fitting step again for each left-out cluster (3,200 extra calls with 800 clusters). The bootstrap is refused for exactly that reason: each refit has a different target. Whether the jackknife should be refused too is a question for its own row.

## Not checked

I did not run the full suite, the docs build or any study. Competing risks and repeated outcomes were not fitted. The scripts hold the paths of the review machine.
