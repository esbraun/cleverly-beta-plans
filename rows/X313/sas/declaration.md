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
| rule 3' (a): the share of fits with `c_lab` at or above the floor, `((iid_equal100 + iid_equal100_noid) / 2 + ct_equal100) / 2`, is at least 0.99 | the share of fits *without a label*, averaged over the two laws whose treatment is not assigned by cluster, is at least 0.99. On `ct_equal100` the labelled share agrees with the expected share instead |
| none | sides: on `ct_equal100` the interval covers under the count floor and in [2, 3), a 99% lower end of at least 0.935 for each of the ATE, the arm means and the ATT |
| none | mutation `no_count_floor`: the label check must fail without the count floor |
| `CLUSTER_ARM_*` pins | deleted with the constants, which were 0 |
| `ct_equal100` 4,000 fits | 12,000, because about 3% of them sit under the count floor |
| `iid_equal100` 10,400 fits | 20,000, because its ATT share sits near the bar of rule 3' (a) |
| `scale_L0.0065_id` 2,000 fits | 6,000, for the lower end of its SE ratio |
| mutation `uncal` counted on the stratum | reported; `bare_stratum` and `uncal_scale` counted in its place (below) |
| none | mutation `no_correction`: without the clustered factor and degrees of freedom, the side gate under the count floor must fail in each group |

**Settled.** The rule 3' (a) row takes a bar that Eric's 0.2.12 exception covered. He answered yes on 2026-12-24 05:25Z (plan section 9, question 1), so the declaration stands as written and `PENDING` is empty.

- *Yes*: the declaration stands as written.
- *No*: rule 3' (a) keeps F18's law average, `((iid_equal100 + iid_equal100_noid) / 2 + ct_equal100) / 2`, read on the shipped label. Before the run, `_rule3`, `rule3a_pass` and the `unlabelled` inputs change to it, the docstring drops "Why the
  share bar leaves out `ct_equal100`", and `STATED` names the reds that follow: 0.968 on the ATT and 0.983 on the ATE. They stay red under his exception. The side, label and share gates stay. The edited code goes back for a short review.

**Why `uncal` is no longer counted.** `uncal` is the shipped interval with its variance at the raw propensity. Under the new rule the pilot reads it on the stratum at 0.940 (con 2,854 of 3,035, arm 2,904 of 3,089) against the bar of 0.935,
because the new interval is a little wider there. A control that sits above the bar cannot show that the gate works. The gate and its bar do not move. The counted control is now `bare`, the interval with neither correction, which the pilot
reads at 0.925 in both groups. The missing calibration keeps a live counted control: `uncal_scale` reads the width of `uncal` over the shipped
one on `scale_L0.0065_id`, at most 0.95 on the treated mean and the ATE, which is M1's own rule and bar. M1 itself is a carried cell, so its reading is known.

## Forecasts

Pilot (own seeds, `sas/pilot.py`): 12,000 fits of `ct_equal100`; 3,600 of `scale_L0.0065_id`, `L0.12_id` and `L0.02_id`; 2,400 of `L0.04_id`; 1,200 of each other clustered cell. The four cells were extended from 1,200 to firm up their
forecasts, and every fit is kept. The expected label shares come from the study's `shares` command (40,000 fits of `ct_equal100`, 20,000 of `iid_equal100`), run on the library of cleverly-tmle c7c248486c2.

| gate | forecast |
| --- | --- |
| rule 3' (a), ATT | **0.724** |
| every other gate and mutation | 0.993 or more |
| product | 0.710, against a bar of 0.95 |

Rule 3' (a) on the ATT sits on its bar. The committed share of `iid_equal100_noid` is 0.9910, and the label rule, which X313 does not change, leaves 0.9895 of the `iid_equal100` fits unlabelled (31,600 fits). Their mean is 0.9903 against 0.99.
At 100,000 fits the forecast would still be about 0.79, so size is no remedy, and the bar does not move. **How a red is read.** If this gate alone is red and the label gate is green, the study's verdict is FAIL and the reading is that a little
over 1% of the ATT fits of that law carry a label that is true of them. It is no evidence about an interval. The release then needs Eric's word again. Any other red is a defect until a diagnosis says otherwise.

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

## Design review 2 (2026-12-24, fresh context)

Ready to run once question 1 is answered yes; no blocker, 1 major that touches only the "no" branch, 5 minor. All are taken: the "no" branch states F18's formula, an infinite carry gap is read as infinite, the label check needs a recomputed label
on every clustered fit, the inputs name the commit of the label shares, plan question 1 gives the 0.724, and the proof is written atomically. The runner starts `carry` with the default-learner cells: a mismatch there would mean a rerun of about 114
core-hours, which it reports and does not start.
