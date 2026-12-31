# X407: independent review of the build

**Verdict: accept.** Read at `ca5910be` on main `810f4aeb`. Counts: 0 blockers, 0 majors, 1 minor, which I fixed in the docs
(`baaa3f0d`). No repair run. The hold is cleared. cleverly-tmle PR 1390.

## What was checked

| check | result |
|---|---|
| Rule in `Plan._with_fold_tilts`: one q per regimen, the same full matrix on the parent and every child, each child's own fitted policy kept, factors cleared | as the plan says |
| My cases of the [plan review](independent-plan-review.md), now on the library itself: survival over three visits with censoring, with and without the jackknife, one deletion that alone collapses, folds with two kinds of policy, degenerate g under sample weights | equal to the known policy, curve gap at most 4e-15, all deletions equal |
| Guard counts decisions, not event times | right. `resolve_regimens` takes `n_decisions`, so a held plan has one entry. Undeclared held tilt beside a fitted policy: 5 calls of the fit function on main, 0 now, for a sequence and for a mapping. Declared, the four estimates agree with main to the 5 digits printed |
| Guard on a broadcast tilt, on a tilt with one of two visits declared, and in the reverse order | refuses with 0 calls, names the right visits |
| 13 fits outside the change (tilt only, static, stochastic, fitted only, jackknife, one fold, degenerate g, survival) | same bytes as main |
| Four mutations: child 0 not converted, columns of q swapped in the children, `n_times` in the guard, no collapse | 33, 27, 1 and 4 tests fail |
| Static tier, and the four affected test files | 12,343 and 373 passed, on a full checkout, with the docs fix in the tree |
| Ruff | clean. mypy crashed in my environment, so CI decides |

The builder ran only the four affected files again after the guard's repair. The static tier here ran after it, and CI runs the rest.

## Departures

The held-treatment test is an addition and is needed: it is the only test that fails under `n_times`. `SDR` and `IPSI` still
call the fit function before they refuse. The plan review allowed that, and no number is wrong.

## Finding

**1. Minor, fixed.** The user guide's row on a declared mechanism no longer said that `LTMLE` refuses a sample declaration beside varying weights,
nor that `IPSI` estimates the tilt. Both are back, with the exception for chances of 0 or 1.
