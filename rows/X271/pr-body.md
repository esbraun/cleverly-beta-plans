## Limit point contrast support to measured questions

Start with `tests/unit/test_point_contrast_support.py`. Two supported risks previously transferred their label to arbitrary functions of the risks. Matching a value and gradient on one sample cannot identify the function a study measured.

On a point-treatment fit, custom contrasts now read experimental. A built-in post-fit ratio needs eligible inputs and a measured arm comparison with the matching estimation and interval procedure. It cites only the matching evidence. A bootstrap interval needs separate evidence. Fitted estimands, arithmetic, inference availability and draw accounting stay unchanged. The arithmetic tests independently reconstruct the joint variance, leverage adjustment and interval endpoints.

## Shared tests

- `test_support_review_fixes.py` keeps the fitted ATE and native risk ratio as positive controls and checks that equal-valued callback subtraction remains experimental.
- `test_outcome_tail_grid.py` checks that the unbounded-outcome condition appears once alongside the callback evidence gap. The retargeted ATE still agrees with its measured parent and the warning counts stay fixed.
- `test_support_label.py` pins the binary ratio's row, label, condition, limits and exact study citation. The ATE bootstrap citation stays on the parent alone.

- `tests/tiers.py` puts the new committed coverage inventory in `ONCE` and the fitted procedure comparisons in `EVERY_WITH_STUDY_IMPORTS` because they use study fixtures. The fitted checks run on every interpreter. No existing test moves.
- `test_option_outcome_by_arm_witness.py` separates the pooled native RR and OR from two opaque callbacks. It pins the native study citation, checks the callback evidence gap and retains the existing T53, arithmetic and parent controls.
- `test_small_sample_scale.py` records the reconstructed ratio in the derived-builder inventory. Its outcome family comes from both arm inputs. The regression checks a shared family and a missing one.
- `test_cluster_population.py` checks the cluster condition restored by the interval gate, including when neither parent states it. The original mutation check remains.

The point inventory also pins the derivative-only C10 multi-arm row. Its measured difference grants no ratio support. Both RR and OR refusals are checked.

No threshold, floor or exemption changes.

## Studies and checks

All registered studies on this path are unaffected, including canonical TMLE, stacked CV-TMLE, the other fitted ratio studies, full-refit bootstrap and derived contrasts, band t reference and default simultaneous bands. The change concerns evidence attached after fitting. No scored target, coverage indicator, draw or artifact changes.

The new subtraction regression failed on the original code at bdeda566241 because it returned supported. On the branch, a custom callback stays experimental even if its fitted value and local slope match a registered target. Both means-only and full reports check the interval procedure. Matched case-control inputs below the arm floor and direct representers without an effective count retain their restrictions.

- 94 focused tests passed, covering the three functions, projections and leverage, result surfaces, registered routes, evidence records, callback kinds and shared controls.
- 545 related tests passed, covering contrasts, leverage, target support, repeated fits, bootstrap, mediation, support reasons, test tiers and the docs map.
- 12 documentation runtime examples passed. Ruff lint and formatting, mypy, prose review and the warning-strict docs build passed.

After the derivative support merge, 958 targeted Python 3.11 checks passed, including both repaired CI checks and the point inventory. Two of the 958 passed on recheck after restoring the committed selection folds omitted by the lean checkout. The configured Python 3.12 type check passed on all 369 source files.

Docs-waiver: docs/technical-reference/index.md: The table identifies fitted targets and their studies. No study entry, verdict or measured target changes.
Docs-waiver: docs/user-guide/results-assessment.md: The guide explains how to read a support reason and save a result. Neither operation changes and it promises no inherited label for a derived ratio.
Docs-waiver: docs/development/pull-requests.md: Two modules join the existing test tiers. The CI matrix, shard counts and commands are unchanged.
Docs-waiver: docs/development/testing-strategy.md: The inventory reads committed artifacts and the fitted checks borrow study fixtures. Both follow the documented tier rules without changing them.
