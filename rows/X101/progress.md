# X101 progress

One dated entry per step, newest last.

- 2026-11-14: row opened.
- 2026-11-14: plan rev 1 (`plan.md`), review 1 (`plan-review.md`: amend then implement, 5 majors, 10 minors, 4 nits); rev 2 adopts every finding. X105 claimed for the negative-control, generated-outcome and resampling refits of continuous-time fits (roadmap only, beside X6 (d)). PR 1 (storage, refute, truncation curve) implementation next.
- 2026-11-14: PR 1 implemented (cleverly-tmle branch `x101-pr1`); implementation review 1 (`impl-review-1.md`: fix then merge, 0 high, 2 medium, 10 low, all 12 deviations accepted). Fixes applied: subset draws checked before any refit (M1, T6 extended to the default tests), refit count 60 (40 on an arm risk) in the docs (M2), memory note about 600 MB (L1), `refit` reuses a frozen-fold fit's labels (L2), X105 entry notes the generated-outcome rows need a method restriction (L3), stored arrays copied (L5), unit-share witness for `truncated_fraction` (L6), permutation-bias clause only under `permute` (L8), stale docstring (L9), roadmap tier order (L10). Left: L4 (follows the longitudinal precedent), L7 (seeding witness; T2 covers the shared path), `describe()` axes go with PR 2. Plan sentence on placebo folds holds only when `random_state` is omitted (deviation 8). PR 1 opens after Fix-15 PR 3, which shares the branch.
