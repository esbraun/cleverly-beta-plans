<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq5g2q1zXGXvQZfFNqYNaV9d)_

## Summary

Audit finding X155-F3 (minor, correctness). In a direct point `riesz_tmle` fit, each member's penalty search drew its inner folds from `np.random.default_rng([seed, fold, member_index])`. Relabelling the arms (`A -> 1 - A`) or reordering the policies therefore gave a member another inner split, so the chosen penalty and the estimate moved: 0.12 SE on the audit's law, and RR x RR(flipped) = 1.0117. The analytic route meets the invariance to the outcome learner's solver tolerance.

Every member of a point stage shares its training rows, weights and cluster units, so the members now draw from `[seed, fold]`. A relabelled member solves the same problem on the same folds. Each member still chooses its own penalty by its own cross-validation. The generator's only use is the one permutation in `inner_assignment`. The longitudinal path already seeds by node, with one member per stage.

## Tests

- `test_relabelling_the_arms_relabels_the_direct_representers`: `A -> 1 - A` negates the ATE and keeps the SE within 1e-4 (2e-6 here; 1.95e-3 on main).
- `test_reordering_the_policies_reorders_the_direct_representers`: two shifts listed in either order give the same means (exact here; about 1e-3 apart on main).
- Targeted runs: `tests/unit/test_riesz_*.py` (662 passed), ruff, mypy. The full suite runs in CI.

## Docs

`docs/technical-reference/riesz-tmle.md` says that the members of a stage share the inner folds.

Docs-waiver: docs/technical-reference/scope-and-refusals.md: no refusal or its text changes.
Docs-waiver: docs/user-guide/capabilities.md: no capability or label changes; only which inner split each member draws.

## Studies

study moved: none (seeding only). Per the project rule, a seeding-only change never triggers a study rerun. The estimator and its tuning rule are unchanged; only which random inner split the second and later members draw. The committed direct arms of `riesz-direct`, `riesz-point` and `riesz-weak-overlap` were drawn under the old per-member seeds; `riesz-regimen` is unaffected (one member per node).

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Zr2xouBuqxgKzK2C7
