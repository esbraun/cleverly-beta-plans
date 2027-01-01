# A draw that a study's reader refuses

By the independent reviewer, 2026-12-31, before any replay result was read. Library: cleverly-tmle `edd7cb45`. Driver: `974c6801`.

## Why the replay stopped

Draw 23 of `learned-rule-fold-covariance` (cell `exceptional`, `ey_learned_rule[learned rule]`) raised "a non-finite estimate or standard error (rule L4)". Nothing is wrong with the fit. With the rule off it gives .54954 with standard error .016452. With the rule on both numbers are the same, and the estimate has the status `constant_arm_cell_plugin`, because the level (0, 0) is constant. The rule does what it should. The study's own reader then finds no interval limits and raises ([output](draw23.out)).

This will happen elsewhere. [sweep.py](sweep.py) gave every estimate of a first fit the withheld status and called the study's reader. Result: 48 of 56 studies tried; 29 refuse a withheld estimate ([list](sweep.out)). It is a test of the readers, not of how often a draw is flagged. The families marked "other" ask for a band while every member is withheld, or drop all their attempts. A real draw withholds only some estimates, so they need not stop.

## The ruling

Such a draw is a **flagged draw, not a failure and not a reason to stop**. No gate, threshold, seed or count changes.

1. **What counts.** The rule-on fit raised, and the error is one of two: the library's refusal to give `std_error`, `ci` or `pvalue`, or a study's guard "a non-finite estimate or standard error". The estimate it was raised for has the status `constant_node_plugin` or `constant_arm_cell_plugin`, a finite value and a finite `plugin_std_error`, and the draw has at least one flag. [withheld.py](withheld.py) decides this from the traceback. Its [controls](controls.out) keep all other cases as stops: a shown interval, a value that is not finite, another status, another message, and the same message raised in the library.
2. **What is recorded.** `withheld` with the name and status, `flag` and `pair` true, empty rows. It is not a `failure`.
3. **The rule-off pass** must finish without an error, on the same sample seeds. An error there stops. Rows are not compared, because the rule-on side has none.
4. **The reduction** already reads a flagged draw as a miss and as left out, so the verdicts need nothing new. Two exceptions. A class A gate with a withheld draw is no longer "fixed rows": its reader does ask for the interval, so it is read like class B. A band family (the family of `simultaneous.py`) may not take this route, because its miss is counted from the band record. There the error stays a stop.
5. **A stop in one study does not end the others.** The remaining studies run on and all stops are reported together. The stopped study gives no verdict until it is ruled on.

6. **A gate with a fixed sample size keeps its window, and the window shrinks by what is left out.** `working-model-few-events` reads the first `size` fits of a gate and fails when there are fewer (`_share_gate`, and the same check in the thin cells). That check guards against a run that stopped early. A draw left out on purpose is no such loss. So for the reading "left out":
   - Take the window from the committed rows: the first `size` fits, or decisions, in stream order. It must be full. If it is not, the gate is red today and stays as it is.
   - Remove the fits, or all decisions, of the flagged draws from that window, say r of them. No later fit moves in.
   - Read the same limits on the remaining `size - r`, against the same band. The size check becomes: the remaining number equals `size - r`.
   - In step 1, where the flagged draws are unknown, remove the k worst for the clause, with the k of the sampled-gate rule. Where one draw can hold several decisions, remove the k draws whose decisions hurt most.
   - The reading "as misses" keeps the full window and `size`.

   With no loss at all the gate `loss` of `loss_confounded` then passes with 1,999 of 2,000 fits, where it failed on the count alone. The limits get wider with fewer fits, so this cannot pass a gate more easily than a full sample with the same share. The rule holds for every gate that fixes its size this way. No committed gate, size or band changes.

7. **A class A draw whose study writes the limits of a withheld interval is a flagged draw too.** Draw 667 of `few-cluster-cross-fitted-ltmle` stopped with "Class A rows differ". The estimate and its standard error are the same with the rule on and off. The rule withholds the interval, so the library drops the Student t reference (18 degrees of freedom), and the study writes the diagnostic limits, which are normal and narrower. Class A was meant for studies whose rows do not depend on the status. These rows do.
   - The route is open to these three studies only, for the two rows that read the rule `treat then continue if l2 positive`. Such a draw is recorded as `withheld` when the draw has a flag, no band is declared, seen or written, and only the limits and `covered` moved. With the rule off, the estimate is shown and its row holds the 95% t limits of its own estimate and standard error, at the degrees of freedom of the fit. With it on, the estimate has one of the two statuses and its row holds the normal limits of the same numbers. The study reads each estimate once. The limits are kept in `diagnostic_rows`. The reduction then reads the draw as a miss and as left out, like any other.
   - Any other difference in a class A row, and any other study, stays a stop.
   - Forcing the status on a first fit of each class A study moved no row in the others that give rows. Only the clustered fits have a t reference to lose.
   - The driver of the second run has this route, with its [tests and controls](../../replay/test_diagnostic.py). All nine shards of the three studies ran on it: 28 draws are recorded this way and none stops.

   The running replay is not restarted. It stops these studies and finishes the others. The changed driver runs the three studies in a second run, with its own directory and limit ([brief](../../replay/runner-brief.md#the-second-run)). A first, more general version was read independently ([reading](limits-reading.md)). This smaller one replaces it.

8. **A draw whose interval an older check hides as well is not a loss.** Draw 350 of `learned-rule-fold-covariance` (cell `exceptional`) stopped the first run. The estimate has the status `separated_score_plugin`, which BASE gives it with the rule off too: .563655 with standard error .020025 both times, and no flag of this row's rule. The study is older than that check, so its reader refuses the estimate at BASE already. This row changes nothing there.
   - The route is open to a study named in `EARLIER` of [withheld.py](withheld.py): this one and, since 2027-01-01, `learned-rule-optimal-regret`. Such a study makes every fit of a draw before it reads the first estimate ([`measured`](https://github.com/esbraun/cleverly-tmle/blob/edd7cb45/tests/studies/_learned_rule_fold_covariance_law.py)), so no flag can come after the error. Check that before a study is added.
   - Draw 195 of `learned-rule-optimal-regret` (cells `regret_limits`, `small_constant_effect`) stopped in the same way: .5817652 with standard error .0166334 and `separated_score_plugin` on both sides, no flag. Its [`measured`](https://github.com/esbraun/cleverly-tmle/blob/edd7cb45/tests/studies/_learned_rule_optimal_regret_law.py) also fits all levels first. What it refits between two readings are fold rules, which hold no estimate.
   - Both sides must refuse the same estimate, with the same status, the same two numbers and the same sample seeds. The draw is recorded as `earlier`. It counts as a loss only if the rule flags another part of the draw. The band family can't take this route. All else stays a stop, also a draw where the older check shows up on one side only. The third run met two such draws, and [its reading](../third-run/README.md) rules on them.
   - The committed verdicts at BASE stay as they are. Whether that older check moves this study was a question of its own row, not of this one.
   - The extension fits once with the rule off and stops if the rule also hits the refused estimate, because that hit can change which reason comes first.
   - "No hit, no change" had one exception, found by an independent reading of the driver. `constant_last_outcome` had come to judge rounding against the scored rows alone, so an arm whose outcomes differ by 1e-15 beside outcomes near 1 lost the withheld status that BASE gives it. That was a fault: the plan leaves a wholly constant visit to X345's rule. PR 1392 at `ea5f5ec6bfba` has BASE's scale back, with a test. The frozen injection keeps the fault. It can only show an interval that BASE and the package withhold, so it hides no loss that the rule causes.
   - [Tests](../../replay/test_earlier.py). Draw 350 of all 28 streams ran through the driver on both sides. The one of `exceptional` came out unaffected.

## Restart after draw 23 (history)

The driver changes, so its stamp does, and the run starts again. Only 113 CPU-seconds are lost. The reduction for [sampled gates](../sampled-gates/README.md) goes in the same commit. Add draw 23 to the smoke run: it must be recorded as withheld, and its rule-off fit must finish.

## For the build

The branch changes the readers of three study files only. Every study with a `withheld` record needs its reader changed in the same pull request, or its next full run stops on the same draw. The reader takes the estimate and `plugin_std_error`, and writes a withheld interval as empty limits that do not cover. The guard then accepts empty limits only for these two statuses. Studies without such a record keep their code.
