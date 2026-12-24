# `sparse-arm-support`, revision X313: declaration

The declaration is the module docstring of `tests/studies/sparse_arm_support.py` in cleverly-tmle. This page gives what it leaves out: what changed from revision F18, the departures from [plan.md](../plan.md) section 5.2, the
forecasts, and how a red is read.

## What runs

| part | cells | fits | core-hours |
| --- | --- | --- | --- |
| rerun on fresh seeds | the 11 clustered cells and `DRTMLE_scale` | 81,600 | about 5 |
| carried forward from the F18 units | the other 39 | 0 | 0 |
| proof of the carry (`carry`) | the first 20 replicates of each of the 39, and every one with a count under 2 | about 800 | about 4, of which 3.2 are the default learners' |

The reason to rerun is *fix*: X313 changes the interval of every clustered fit, and the F18 verdict failed on a check that left out the count floor.

## Changes from revision F18

| F18 | X313 |
| --- | --- |
| safety: labelled exactly when `c_lab` is under its floor | labelled exactly when `c_lab` is under its floor or the count is under 2 |
| none | label: on the clustered cells, the label equals the one recomputed from the fitted propensity |
| rule 3' (a): the share of fits with `c_lab` at or above the floor, averaged over three laws, is at least 0.99 | the share of fits *without a label*, averaged over the two laws whose treatment is not assigned by cluster, is at least 0.99. On `ct_equal100` the labelled share agrees with the expected share instead |
| none | sides: on `ct_equal100` the interval covers under the count floor and in [2, 3), a 99% lower end of at least 0.935 for each of the ATE, the arm means and the ATT |
| none | mutation `no_count_floor`: the label check must fail without the count floor |
| `CLUSTER_ARM_*` pins | deleted with the constants, which were 0 |
| `ct_equal100` 4,000 fits | 12,000, because about 3% of them sit under the count floor |
| `iid_equal100` 10,400 fits | 20,000, because its ATT share sits near the bar of rule 3' (a) |
| `scale_L0.0065_id` 2,000 fits | 6,000, for the lower end of its SE ratio |
| mutation `uncal` counted on the stratum | reported; `bare_stratum` and `uncal_scale` counted in its place (below) |
| none | mutation `no_correction`: without the clustered factor and degrees of freedom, the side gate under the count floor must fail in each group |

**Open.** The rule 3' (a) row takes a bar that Eric's 0.2.12 exception covers, so it is his to accept (plan section 9, question 1). `PENDING` blocks the run until he answers.

- *Yes*: the declaration stands as written.
- *No*: before the run, `RULE3A_CELLS` takes all three laws again, the docstring drops "Why the share bar leaves out `ct_equal100`", and `STATED` names the reds that follow: with the pilot's labels the share is about 0.967 on the ATT and
  under 0.99 on the ATE. Rule 3' (a) then stays red under his exception. The side, label and share gates stay. The edited code goes back for a short review.

**Why `uncal` is no longer counted.** `uncal` is the shipped interval with its variance at the raw propensity. Under the new rule the pilot reads it on the stratum at 0.940 (con 2,854 of 3,035, arm 2,904 of 3,089) against the bar of 0.935,
because the new interval is a little wider there. A control that sits above the bar cannot show that the gate works. The gate and its bar do not move. The counted control is now `bare`, the interval with neither correction, which the pilot
reads at 0.925 in both groups. The missing calibration keeps a live counted control: `uncal_scale` reads the width of `uncal` over the shipped
one on `scale_L0.0065_id`, at most 0.95 on the treated mean and the ATE, which is M1's own rule and bar. M1 itself is a carried cell, so its reading is known.

## Departures from the plan

- `ct_equal100` takes 12,000 fits, not its former 4,000 (above).
- The sides gate pools the two arm means, as the study's bands do.
- The proof compares every stored field that the study still reads, not only the estimate, SE, df and label. It records the library versions of both sides and reports a difference; the plan asked for equal versions. Agreement to 1e-9 is the test,
  whatever the versions. It is tied to the run's commit, pins and a clean tree.
- The larger `R` of `iid_equal100` and `scale_L0.0065_id`, and the change of counted mutations (above).
- The recomputed label comes from `clustered_arm_reference.expected_label`, which calls nothing in the library's count code.
- `row_factor` and `hc2` are reported on clustered cells as before, but a clustered interval no longer reads the allowance, so `hc2` does nothing there.

## Design review 1 (2026-12-24, fresh context)

Not ready: no blocker, 5 major, 11 minor. All are taken. M1: `no_correction`. M2: `uncal_scale`. M3: the proof of the carry is tied to the commit. M4: `pilot.py` now sets the prefix that a rerun cell reads and refuses the registered seeds; the
pilot itself ran from c14c0771, before that prefix existed, and all its units record its own prefix. M5: a mutation that fires in either group takes the larger single power, and the share gates enter the family.
