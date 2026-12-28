**Verdict: clean, queue as is, at fcc4c4cb** (last section). The findings below are those at 78f40089, where the verdict was fix first: the accounting never read the ungated readings, so a declared red result was published green.

Counts: blocker 1, should-fix 1, nit 1. Scope: `git diff e75d2025...78f40089`.

## Findings

### Blocker 1. The two new accounting clauses never run, and a red ungated reading can keep the new caps

`_fit_key` in `tests/studies/calibration_columns_properties.py` writes every ungated reading with `role="diagnostic"`. `property_accounting` (`tests/studies/evidence/property_failures.py`) leaves out every diagnostic row before it reads a rule ("A diagnostic row gets no accounting row"). So the clauses "defect suspect" and "no gate" are dead code. These statements are false:

- the docstring of `calibration_columns.py`: the verdict of a cell is its `passed` after the failure accounting, "so a cell with too many lost fits, or one that its lost fits could turn, is red". True for gated readings only;
- the comment "Without a clause one lost fit would turn an ungated reading red". It would not;
- the remediation row of design finding 2: "a lost fit is judged on an ungated reading too".

Planted full property tables with failure records, through `stamp`, `reconcile`, `summarize_properties`, `property_accounting`, `correct_properties` and `final_outcome`:

| planted | declared | published now | suspects written as `positive` |
| --- | --- | --- | --- |
| P1 censoring 88 of 992 rejected, 8 fits lost (96 of 1,000 is a suspect) | red, censoring row takes the committed caps | green, new caps | red, committed caps |
| R7 loses 200 of 1,000 fits | red | green, new caps | red on the survival curve, committed caps |
| P1 loses 11 fits | both curves red | only the gated curve red | both red |
| P1 censoring at .15, no loss | red | red, committed caps | the same |

`test_the_accounting_of_lost_fits_judges_every_reading` misses this because it calls the clauses directly and not `property_accounting`. A smoke lost no fit, so the chance is small, but this is the declared reading of the run.

**Fix, before the run.** Write the readings of `study.suspect` as `role="positive"` (the last column above), drop the "no gate" clause and its comment, and say in the docstring that a reading of a wrong curve, a visit clock of a control, or any other reading that is no suspect is not accounted. Do not make those readings `positive` too: "no gate" can never decide a verdict, and the clause-binding differential requires each applied clause to decide one. Replace the direct clause test with one that plants rows and records and calls `property_accounting` and `correct_properties`, then `final_outcome`.
The other route is to keep the roles, delete both clauses, and declare that ungated readings are judged on surviving fits alone. That is weaker, because a cap can then stand on a cell with many lost fits.

### Should-fix 1. The new panel sentence is still false for some models that the row covers

`_crowding_of_a_test(..., trees=True)`: "A tree, a forest or the default library has no such count ... Any other model whose columns cannot be counted is not covered." Nearest neighbors, a neural network and boosting have no count either (`_without_columns`), and the row covers them as it covers a tree. Real panel fits with `KNeighborsClassifier`, `MLPClassifier` and `HistGradientBoostingClassifier` record `None` for both clocks. The sentence errs on the cautious side, but it is the error of major 1 on fewer models.

**Fix.** For example: "A model that fits no such columns, such as a tree, a forest, nearest neighbors or the default library, answers to the limit on covariates alone. A model whose columns cleverly cannot read is not covered." This does not touch the study.

### Nit 1. Two of the three member counts have no witness

Swapping `treatment_models` and `main_models` in `_clock_record` passes the design test, which reads only `interaction_models`. The code is right. Assert the three counts on one main-terms fit, such as S4, or the rule that a positive treatment share goes with `columns_min` of 0.

## Checked, no finding

- **Other row sentences.** The four Cox rows keep the old clause, which stays true: their count is a number or infinite. An infinite count is refused on every calibration row, and `None` is covered on the panel rows.
- **Outcome, without lost fits or with losses in gated readings.** A suspect gives its curve the committed caps. A control outranks a suspect. A red primary stops all rows. A lost fit in a gated reading counts at its worst case, and one above the bound is red. `final_outcome` only lowers a row from the new caps. A missing cell raises an error.
- **`publication_policy="reporting"`.** The driver publishes red tables. The ledger needs owners for red rows only, and a green study may keep the policy.
- **No gated reading can turn green through the new clauses.** The accounting only turns rows red, and the gated clauses are unchanged.
- **Record fields.** A property smoke of 3 fits in each cell: the three shares sum to 1 in all 57 readings, a positive treatment share occurs exactly where `columns_min` is 0, and the one-member libraries read 16, 32, 14 or 45 columns throughout.
- **T1 at 600 units, pooled fit, docstring of `fitted_columns`:** fixed as stated.
- **Mutations.** Caught: `suspect` always false, red primary ignored, the two clauses removed, policy `gated`, `trees` dropped from the panel rows, `trees` added to the Cox paths, `indicators = False`, treatment width 1. Not caught: nit 1.
- **Smoke of the driver** with `--replicates 2`: it skips the property phase, prints the failed primary gate and, under `reporting`, exits normally. It no longer stops at that gate.

The design test passes in full, the T1 comparison included. Not run: the full suite, the `static` tier and the docs build.

## Check at fcc4c4cb

**Verdict: clean, queue as is.** Scope: `git diff 78f40089..fcc4c4cb`. No new finding.

- **Blocker 1: fixed.** `_fit_key` writes every gated reading and every possible suspect as `positive`. Only the wrong curves of R1 to R8 and the visit clock of K2 stay `diagnostic`. Twelve planted tables with these roles, through the driver's accounting, all give the declared outcome. They include the four of the blocker, a visit suspect (red, no cap moves) and red or lossy controls (stop).
- **The clauses.** "no gate" is gone. The rule agrees with `summarize_properties` on five planted tables, and each of the four clauses decides a verdict on one of them.
- **The new test works.** With the suspects written as `diagnostic`, three cases of `test_lost_fits_and_suspects_reach_the_outcome` fail.
- **Docstring: true.** It limits the accounting to gated readings and possible suspects, which is what the code does.
- **Panel sentence: true.** Trees, nearest neighbors, a neural network and the default library record no count, and the row covers them. An infinite count is refused, and the test now asserts both.
- **Nit 1: fixed.** Swapping the treatment-only and main counts now fails a test.

Run: the design and crowded-fits tests, 194 passed; Ruff clean. Not run: the full suite, the `static` tier, the docs build.

