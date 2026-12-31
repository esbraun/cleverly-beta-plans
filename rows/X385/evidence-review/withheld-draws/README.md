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
   - Such a draw is recorded as `withheld` when all of this holds. The draw has a flag, and no band is declared or seen. Only `ci_lower`, `ci_upper` and `covered` moved, both limits moved inward, all numbers are finite, and `covered` agrees with the limits on both sides. Each row that moved is traced to one estimate by its name, value, standard error and limits as the study read them. That estimate was shown with a t reference while the rule was off, and has one of the two statuses and no t reference with it on. Two different estimates of one name in a draw, or two rows of one name, are unclear and stop. The limits are kept in `diagnostic_rows`. The reduction then reads the draw as a miss and as left out, like any other.
   - Any other difference in a class A row stays a stop.
   - Forcing the status on a first fit of each class A study moved no row in the others that give rows. Only the clustered fits have a t reference to lose: `few-cluster-cross-fitted-ltmle`, `few-cluster-arm-means-cross-fitted-ltmle` and `few-cluster-floor-cross-fitted-ltmle`.
   - [driver-limits.diff](driver-limits.diff) changes the driver of `1baf1cba`, with its tests and 18 controls. On the five shards tried, 13 draws are recorded this way and none stops.

   The running replay is not restarted. It stops these studies and finishes the others. `follow` then moves its ledger into a new directory and ends the first run for good, so the cap of 160 CPU-hours covers both. The new directory runs only the studies that the first run stopped, and each study's verdicts come from one run. The runner brief in the diff gives the steps. A first version was read independently ([reading](limits-reading.md)): three majors and a minor, all repaired here.

## Restart

The driver changes, so its stamp does, and the run starts again. Only 113 CPU-seconds are lost. The reduction for [sampled gates](../sampled-gates/README.md) goes in the same commit. Add draw 23 to the smoke run: it must be recorded as withheld, and its rule-off fit must finish.

## For the build

The branch changes the readers of three study files only. Every study with a `withheld` record needs its reader changed in the same pull request, or its next full run stops on the same draw. The reader takes the estimate and `plugin_std_error`, and writes a withheld interval as empty limits that do not cover. The guard then accepts empty limits only for these two statuses. Studies without such a record keep their code.
