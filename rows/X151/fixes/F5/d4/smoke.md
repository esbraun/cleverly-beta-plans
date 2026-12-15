# X151-F5 D4 smoke

What was run before the declaration was committed, at plans `1aa90b14` (with the D4 files
uncommitted, so `plans_dirty: True`) and cleverly-tmle `a8e33bfe`, on 4 cores, with the smoke seed
stream `x151-f5-d4-smoke` (key `1aa90b1480_a8e33bfe54-smoke`). No replicate of the run's stream
`x151-f5-d4` was drawn, and no D3 or D4 run unit was read except D3's committed units for the
open point in [declaration.md](declaration.md) and for the pre-pilot medians in the
calibration step. The scratch (`/tmp/x151-d4-dev`) was deleted afterwards. Nothing from the smoke is
committed except this record.

## What ran

| step | command | size | wall on 4 cores | result |
| --- | --- | --- | --- | --- |
| routing | `d4.py routing --smoke --reps 300 --jobs 4` | 300 draws per cross-fitted phase A cell | 15 s | 173 readings, 20 routed |
| phase A | `d4.py run --phase A --smoke --reps 300 --unit 50 --jobs 4` | 60 cells, 360 units, 18,000 fits | 932 s | 0 errored fits |
| selection | `d4_select.py select --smoke <key> --units <dir>` | all readings | 9 s | runs end to end; `SELECTED: none`, rule 6' |
| phase SL | `d4.py run --phase SL --smoke --reps 2 --unit 2 --jobs 4` | 3 cells, 6 fits | 332 s | 0 errored fits |
| calibration | `d4_select.py calibration --smoke <key> --units <dir> --assume 1 15` | | 9 s | lo 0.015 chosen; file not written (smoke) |
| tests | `pytest -q test_d4_select.py` | 20 tests | 1.3 s | 20 passed |

## Rates (CPU seconds a replicate, from the unit log lines)

| cells | rate | `d4cells.COST` |
| --- | --- | --- |
| `C=1`, cross-fitted | 0.141-0.288 by cell, mean 0.222; the identified cells about 0.15 | 0.22 |
| `C=1`, in sample | 0.129-0.167, mean 0.139 | 0.14 |
| default SuperLearner (`SL_S0.01_4`, `SLpre_L0.015_noid`, `SLpre_L0.02_noid`) | 156.0, 156.8, 162.6 | 158 |

The phase SL measurement ran 3 units at once on 4 cores; phase B's cell has the same learner and
law family and is costed at the same rate.

## Routing

On 300 draws a cell the routed set is the plan's list (6b.5) without A3, which is in sample here
and so never routed, plus three readings whose p1 lies near 400: ATT15_0.7_noid EY0,
SATT0.015_3 EY1 and SATT0.02_4 EY1. The run's routing uses 2000 draws a cell (`R`), about 100 s
on 4 cores, and its set is what the selection reads.

## Selection on the smoke

The selection ran on every reading the smoke produced (m = 258 at F = 10, 224 at 15, 212 at 20,
198 at 25; contrast 46, arm mean 74, ATT 30, in sample 47 readings). Every (b, F) read FAIL: at
F = 10 rule 1' rejects under the plug-in (3 to 6 Holm rejections), and at every F ≥ 15 rule 3' (a)
fails on iid_equal100 and iid_equal100_noid ATT (share with c_lab ≥ F 0.983 at 15, 0.967 at 20,
0.960 at 25, against 0.99). At 300 replicates the Holm steps of rules 1' and 2' reject nothing at
F = 15 with b ≥ 2 and at F = 20 with b ≥ 1. This is a smoke at 300 replicates, not a reading of the run; it is recorded because it
showed the per-cell rule 3' (a) failing on the smoke stream, which the declaration's pre-launch
amendment 1 replaced with the law average.

## After the pre-launch amendments (design review)

The design review fixed the emulated MOVER (declaration, pre-launch amendment 2) and amended rule
3' (a), then reran routing (`--reps 6`) and phase A (`--reps 6`, all 60 cells, 360 fits, 0 errored)
on the smoke stream with the amended files uncommitted, and `d4_select.py select --smoke` end to
end. At cap 9 the emulated L0.02_noid ATE interval widens from the shipped z interval (0.0986,
0.3154 at cap 14; 0.0923, 0.3207 at cap 9 on one review replicate); before the fix it stayed at the
shipped interval for every cap. The scratch was deleted.

## Counts the smoke showed (median c_lab)

These confirm that the in-sample and weighted readings reach the bands the plan expects.

| cell | readings |
| --- | --- |
| IS_S0.03_3 | EY0 1486, ATT 164, EY1 41 |
| IS_iid_equal100_noid | EY0 347, EY1 331, ATE 276, ATT 123 |
| weighted EY1 | W0.02 13.4, W0.03 19, W 30, W0.08 47, W0.1 59, W0.16 97, W_w1 63 |
| IS_L0.02_noid, IS_L0.05_noid | EY1 23, EY1 64 |

## Calibration step

With an assumed selection (b, F) = (1, 15) the calibration step reads D3's committed pre-pilot
units and the smoke's two SL pre-pilot units and picks the rung whose median count is nearest
1.5 F = 22.5: lo 0.015 (median 19.9) on the smoke. On the run it reads phase SL's 10-replicate
pre-pilot cells at the run key instead.
