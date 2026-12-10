# X151-F5 D5 smoke

What was run before the declaration was committed, with D5's code committed at plans `bc6120b4`
(`plans_dirty: False`) and cleverly-tmle `a8e33bfe` (`cleverly_dirty: False`), Python 3.13.14,
scikit-learn 1.9.1, with the smoke seed stream `x151-f5-d5-smoke` (key
`bc6120b44b_a8e33bfe54-smoke`). The machine reported `nproc` 1, so every step ran with `--jobs 1`.
No replicate of the run's stream `x151-f5-d5` was drawn, and no D4 unit was read except by the
precheck's plumbing step (declaration, "Outcome-blind precheck"). The scratch
(`/tmp/x151-d5-dev`) was deleted afterwards. Nothing from the smoke is committed except this
record.

The rates were measured by D4's smoke at 300 replicates a cell ([../d4/smoke.md](../d4/smoke.md)).
D5 changes no fit, so this smoke checks the code path, not the cost.

## What ran

| step | command | size | wall | result |
| --- | --- | --- | --- | --- |
| routing | `d5.py routing --smoke --reps 300 --jobs 1` | 300 draws per cross-fitted phase A cell | 8 s | 173 readings, 20 routed |
| phase A | `d5.py run --phase A --smoke --reps 6 --unit 6 --jobs 1` | 60 cells, 60 units, 360 fits | 43 s | 0 errored fits; mean 0.115 CPU s a replicate |
| selection | `d5_select.py select --smoke <key> --units <dir>` | all readings | 1 s | runs end to end; routing agrees with the units; `SELECTED: b = 0, F = 25` with rule 6' (unresolved groups at 6 replicates) |
| phase SL | `d5.py run --phase SL --smoke --cells SLpre_L0.02_noid --reps 1 --unit 1 --jobs 1` | 1 fit | 95 s | 0 errored fits; 93.5 CPU s |
| calibration | `d5_select.py calibration --smoke <key> --units <dir> --assume 0 20` | | under 5 s | lo 0.02 chosen (smoke median 26.4 against the target 30); file not written (smoke) |
| tests | `pytest -q test_d5_select.py` | 27 tests | 1.5 s | 27 passed |

The selection at 6 replicates a cell reads no rule 1' band (none reaches 200 fits) and resolves no
group; it shows that the selection runs on D5's units, not what the run selects.

## The pooled ATT count on the smoke

Every ATT row of the smoke (228) stores `vs_attpool` and `vscl_attpool`, and its c_lab equals
`vs_attpool` exactly; c_fac is vs_att (unclustered) or vscl_att (clustered). Median counts,
6 fits a cell:

| cell | vs_att | vscl_att | vs_attpool | vscl_attpool | c_fac | c_lab |
| --- | --- | --- | --- | --- | --- | --- |
| ct_equal100 | 202.1 | 10.8 | 456.7 | 24.3 | 10.8 | 456.7 |
| iid_equal100 | 84.4 | 44.7 | 189.7 | 64.7 | 44.7 | 189.7 |

Across the 38 ATT cells the median ratio vs_attpool/vs_att is 1.1-4.2, except where treatment is
rare and the control weights small and even. There the pooled count falls near n_t, below the
control-only count, in 14 of 228 fits:

| cell | median vs_att | median vs_attpool | fits below |
| --- | --- | --- | --- |
| S0.01_2 | 599 | 65 | 6 of 6 |
| S0.02_2 | 585 | 147 | 6 of 6 |
| S0.02_3 | 200 | 299 | 2 of 6 |

These stay above every F of the grid. The declaration ("Outcome-blind precheck") records what this
means for their bands and df cap.
