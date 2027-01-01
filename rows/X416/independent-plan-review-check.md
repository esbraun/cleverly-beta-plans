# X416 rev 1 finding checks

2027-01-01, ab7b9df6. Ran independent-plan-review/check.py in scratch with two joblib threads, pre_dispatch="n_jobs" and timing seed 416. Additional checks used source, saved CSV and an in-memory strict flag reader. No study draws.

- B1 confirmed. 20/980 fails .02, 20/1000 passes, 40/1000 fails.
- M1 confirmed. Moving shard 2 or renaming its host caused three refusals including shard 1. Stable slots merged 4/4.
- M2 confirmed. For 126 rejections the 99% upper end moves from .0783 over 2000 to .1115 over 1400, across .08.
- M3 confirmed. Lost position 3 of 4 recorded, the same loss alone raised every replicate failed.
- M4 confirmed. NaN, both infinities, 2 and 1−1e−12 gave five ones. Strict validation broke test_a_cell_summary_is_the_summary_of_the_cells_records at rejected[5].
- M5 confirmed. Waves versus one call took 9.33/0.63 s for 1500 sleeps and 16.84/10.70 s for 160. Stopped prefixes had 888 and 96 results.
- m1 confirmed. One miss and 999 withheld yielded 0/1, passing a raw <.92 ceiling.
- m2 partly confirmed. The prototype rejected 1 hidden hit. working_model_few_events stores pre-rule coverage alongside the decision. snmm_few_rows counts hidden attempts and can score a later kept fit. Neither parquet total was checked.
- m3 confirmed for portability. Recomputing exact coverage and control legs in the 37 saved X353 gates and serializing gave 3301 bytes versus 3300 in the Windows record. No full parquet replay or attribution to OS alone.
- m4 confirmed. Line 862 maps datasets/longitudinal.py. Registered studies start at 874.
- m5 confirmed. Python and NumPy booleans gave 1 and 0. Strict validation refused 1−1e−12, text zero and pandas NA.
