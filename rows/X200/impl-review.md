**Verdict: fix, then merge.** The library change is right. The committed test file is broken, one documentation gate is red, and the public promise omits a condition.

Counts: blocker 1, major 2, minor 0, nit 2.

Reviewed `4b1b2f40...304cd32dc` against [plan.md](plan.md) rev 2 and [pr-body.md](pr-body.md). Runs used a detached
worktree at `304cd32dc`. "Repaired" means the same tree with finding 1's duplicate blocks deleted.

## Verified, no finding

- **Plan conformance.** A, B and C are built as planned, and nothing outside the plan changed. Two planned docstring edits are missing (finding 5).
- **Correctness.** `repro.py tree` on head moves 0.0 in all four configurations. The whole table is also exactly equal over
  six orders, with one three-level candidate, under `id=` (max-T), `id=` with BH and `keep_fits=False`, `X2` also named in
  `covariates=` (max-T), and the same with BH and `estimand="rr"`. The summaries were equal too.
- **Sort key.** NaN cannot reach it: `_bh_adjust` and `_max_t_statistics` refuse non-finite p-values first. Ties fall to B's order.
- **What still follows the listing order:** `facts.candidates`, `fits`, warnings, the first fit's header facts, the assessment rows and the plan's rows. The plan declares all of them.
- **Mutations (repaired).** Clean: 77 passed. Removing A fails 4 tests, B 1, C 1. Drawing in the given order inside
  `_canonical_step_down` fails 1. A key without numeric digit runs fails 2.
- **X160-F1 rewrite.** Moving the control was justified: rows now arrive sorted, so a whole-call control cannot fail. The bounds
  are the same. It now covers all 24 row orders; the shipped spread is 0 and the control's is 0.0086 against 0.001.
- **Portability.** By reading and margins; only this machine's Python and library versions were run. The exact comparisons
  repeat the same computation in one process. The BH tie is an exact copy made by the running minimum, and needs
  p(N1) < 1.5 p(N2): 0.805 against 0.937. The double tie sits at the 1e-15 floor. The two tree controls move 0.032 and 0.042 against 0.001.
- **Study classification.** `variable_importance` is unaffected: my replay (2 laws, both configurations, 2 seeds, n = 4,000) is identical
  between base and head in estimates, SEs, p-values, adjusted p-values, adjustment sets and correlation. The study reads
  entries by name. The tutorial sweep stands: it is not a registered study, so it needs no `recorded-before.md` row. I did not
  re-measure its 8e-16, which review 1 measured.
- **Docs.** `docs_impact` passes. The notebook prose stays true, its numbers did not change, and its freshness and runtime tests pass.
  I found no stale "candidate order" or "sorted by" wording in `src/`, `docs/` or `tests/`.
- **The same defect elsewhere:** none found. A search of `src/` and `docs/` for order-invariance promises finds no other function that
  promises this for caller-listed design columns.

## Findings

1. **Blocker. The committed test file holds a stale duplicate, and a test fails.**
   `tests/unit/test_rank_exposures_max_t.py:41`, `:294-313`, `:449-551` repeat the import, both frame helpers and
   `TestTheListingOrder`. The second `_null_pair_frame` reads an undefined name, `SEEDPAIR` (`:296`), and shadows the good one.
   - `test_equal_adjusted_p_values_are_ordered_by_their_own` raises `NameError`, so the only witness for C never runs its checks.
   - The PR body's gate gives 1 failed, 232 passed at this commit, not "233 passed".
   - `ruff check` reports 4 errors (I001, F811 twice, F821).

   *Fix:* delete line 41, lines 294-314 and lines 449-552. That passes ruff, the format check and all 77 tests in the module. Then rerun the gate and restate its count.

2. **Major. The fast tier's prose gate fails.** `docs/user-guide/rank-exposures.md:116`: the edit split a sentence, so the paragraph has
   seven, over the limit of six. `test_documentation_prose.py::test_every_finding_carries_a_judgment` fails on head and passes on base.
   *Fix:* start a new paragraph at "The guarantee is a large-sample one".

3. **Major. The promise omits the fold seed, so it is false for the default estimator.** `TMLE()` has `cross_fit=True` and
   `random_state=None`, which draws a new split on each call. With learners seeded at 0, two identical calls moved an
   estimate by 0.069; with `random_state=0` they moved it by 0. The claim "with seeded learners" is at
   `docs/user-guide/rank-exposures.md:120`, `docs/technical-reference/validation-methods.md:5831`,
   `src/cleverly/exposure_ranking.py:1514` and in the PR body's first paragraph.
   *Fix:* say "with seeded learners and a `random_state` on the estimator" in each place.

4. **Nit. A comment is too broad.** `src/cleverly/exposure_ranking.py:1655` says nothing after it reads the listing order, but
   `facts.candidates` does. *Fix:* "no number below reads".

5. **Nit. Two planned docstring edits are missing.** Plan section 3 lists the `covariates` entry of `rank_exposures` and
   `rank_exposures_plan`; neither says how the added columns are ordered. *Fix:* add a clause to each, or drop them from the plan.

## Remediation

| finding | adopted | change |
| --- | --- | --- |
| 1 | yes | the duplicated import, helpers and class are removed. A scratch edit script had run twice. The gate is rerun on the fixed files: 233 passed |
| 2 | yes | new paragraph at "The guarantee is a large-sample one"; the prose test passes |
| 3 | yes | "and a `random_state`" added in the guide, the method reference, the docstring and the PR body; plan rev 3 |
| 4 | yes | the comment names what follows the sorted names |
| 5 | yes | `covariates` in `rank_exposures` and `adjust_for_other_candidates` in `rank_exposures_plan` |

## Review 2

**Verdict: merge.** All five findings of review 1 are fixed at the committed HEAD, and the fixes add no new one.

Commit read: `6727c533` (diff `304cd32dc..6727c533`), with the current [pr-body.md](pr-body.md).

Counts: blocker 0, major 0, minor 0, nit 0.

| finding | state at HEAD | check |
| --- | --- | --- |
| 1 | fixed | one import, one copy of each frame helper and one `TestTheListingOrder` (10 tests) remain. The module gives 77 passed. `ruff check` and `ruff format --check` pass on the whole tree |
| 2 | fixed | `test_documentation_prose.py` passes |
| 3 | fixed | the seeded-learner and `random_state` conditions are in the guide, the method reference, the `rank_exposures` docstring and the PR body |
| 4 | fixed | the comment names the correlation, the adjustment and the entries, which do follow the sorted names |
| 5 | fixed | both docstrings state the column order, and the code does what they say |

- **Mutation.** In a detached worktree, the entry sort without the own p-value fails
  `test_equal_adjusted_p_values_are_ordered_by_their_own` (`['X', 'N1', 'N2']` against `['X', 'N2', 'N1']`) and no other
  test of the class. The class passes without the mutation. The worktree is removed.
- **PR body numbers.** The gate's five modules collect 233 tests, and all passed, in one run with the 25 prose tests
  (258 passed). `repro.py tree` gives a largest move of 1.035 at `4b1b2f40` and 0.0 at HEAD. `docs_impact` passes with this body.
- **Not rerun.** The `variable_importance` replays rest on review 1, and the tutorial's 8e-16 on the plan review.
  The fast suite and the docs build were not run.
