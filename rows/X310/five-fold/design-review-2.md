# Design review 2: five-fold-cvtmle (X310), at 668ac528

**Verdict: run as is.** 0 blockers, 1 should-fix, 4 nits. The should-fix is a page in the plans repo. It needs no change to the declaration commit, and is best made before any result is read.

## Should-fix

### F1. `declaration.md` still holds the old "Use" rule
`cleverly-beta-plans/rows/X310/five-fold/declaration.md`, "Red reading", still says the rows move "only if every gated cell passes" and that "a red cell that bears on one row alone keeps that row at ten". That is
the ambiguity S2 named. The page says the declaration itself is the module docstring, so the docstring governs and the run is not affected. Copy the new rule there, and update the declaration
commit (`fc26b38e` to `668ac528`) and the "33 gated rows" count (nit 3 of review 1).

## Nits (optional)

1. The paired coverage gain of `crossfit_overfitting` is a gate with no cell of its own. Losing it leaves both cells `passed` and sets only `property_passed` false (probed). "Every cell that bears on it passes" should be read as
   the harness reads red: `passed` and `property_passed`. The pair bears on both rows. The gain was 0.385 against 0.15 in the pilot, so this will not arise in practice.
2. `test_every_property_cell_turns_red_on_its_own_defect` therefore does not break the paired gain, while the module docstring says "each property gate". Review 1 saw that gate bite.
3. "Every cross-fitted fit of every phase" leaves out the deterministic preflight, which builds its fit from the shared factory without the wrapper. It writes no row.
4. A pooled fit with fold targeting is stopped by the message "evaluates over the whole sample, not fold by fold". The stop is right; the words name the wrong setting.

## Checks

**S1: closed.**
- All 11 cross-fitted shared cells go through `FiveFoldFit`; the primary and band fits call the guard directly.
- With 3 worker processes, with and without checkpoints, I ran fits of ten folds, of three repeats, with fold evaluation and with fold targeting. All 8 runs stopped with `RuntimeError`, kept no failure record and wrote no checkpoint.
  The guard raises in the study module, so `recordable` is False for it.
- An injected `DataError` in a worker still costs one draw and one record.
- Rows of all 12 cells (4 draws each) equal the unwrapped factory's exactly: one process, three processes, checkpointed, and resumed from 48 checkpoints.
- The wrapped estimator round-trips through cloudpickle, which the workers use. Plain `pickle` refuses it because a law's closure sits in the oracle learner. The unwrapped estimator has the same closure.
- The in-sample control is rightly exempt: it has no split to check. The design test fixes its settings, and a cross-fitted control would have an SE ratio near 1 against its ceiling of 0.75, so its gate would be red.

**S2: closed in the docstring.** Primary binary rows and both `default_fit` cells bear on `T02.binary`; primary continuous rows on `T02.continuous`; every other property cell, the rate rows included, on both. That covers every
row. It matches the claims: only `T02.binary` has the band and the RR/OR ratios, and the shared cells draw bounded outcomes but test the estimator both rows use. `MEASURED_FOLDS` has one entry per row, so one row can move alone.
The finite-sample clause matches guide/studies.md, and counting such a red as red for the rows is stricter than the guide.

**Tests.** All 19 pass (42 s). Mutations of the fix:

| mutation | failing tests (of the 4 on S1) |
| --- | --- |
| wrapper removed | 4 |
| guard does nothing | 3 |
| fold-evaluation clause removed | 1 (fold evaluation) |
| repeats let through | 1 (three repeats) |

Applying each defect of the new gate test alone turned only its own cell red. The `n_8000` defect also turned the two rate rows red, as its comment says.

**Docstrings.** True apart from the nits. "Neither bound binds on that law": the smallest fitted probability over all 4,000 declared binary primary samples was 0.036 (bound 0.025), and over all 6,000 band samples 0.02496
(bound 0.0229). I used my own logistic fits on random five-fold splits, not the estimator's splits. "No stream is shared" fixes nit 4 of review 1. The `_misses` change for the control is right.

**Broken by the fixes: nothing found.** Laws, seeds, sizes, margins and cells are unchanged. Ruff passes on the changed files.

## Not checked

No declared-size run, docs build, mypy or fast suite. I did not run the full driver again with the wrapper; the property loop, its records and its checkpoints were run directly. Probes: `/tmp/x310ff/rev2/`. Neither repo was edited.
