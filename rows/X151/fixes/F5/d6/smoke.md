# X151-F5 D6 smoke

The smoke was re-run on 2026-12-10 after the review amendments, at plans `b58ff931ae`
(`plans_dirty: False`), with cleverly-tmle `f07a51ada9` (`cleverly_dirty: False`). It
replaces the smoke at plans `55284f6cf8` and cleverly `606979f13b`.

- **Environment.** Python 3.13.14, numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, scikit-learn 1.9.1.
  `nproc` was 4.
- **Seed and key.** The smoke used its own stream, `x151-f5-d6-smoke`, under key
  `b58ff931ae_f07a51ada9-smoke`. It drew no replicate of the run's stream `x151-f5-d6`.
- **Scratch.** `/tmp/x151-d6-dev` was deleted afterwards. Only this record is committed.

| step | command | size | wall | result |
| --- | --- | --- | --- | --- |
| run | `d6.py run --smoke --cells L0.02_id,L0.02_noid,ATT30_0.8_id,ATT30_0.8_noid,iid_equal100,ct_equal100 --reps 200 --unit 50 --jobs 4` | 6 cells, 24 units, 1200 fits | 49 s | 0 errored fits, 0 parity violations across the five arms. CPU 0.12-0.21 s a replicate, mean 0.151 (clustered 0.12-0.13, `_noid` 0.21) |
| counts | the library's `c_fac` and `c_lab` against D5's study counts on the same fits | 2800 clustered rows | - | max relative difference 1e-15 |
| selection | `d6_select.py select --smoke b58ff931ae_f07a51ada9-smoke --units <dir> --boot 200` | all readings | 1.5 s | Runs end to end, and prints the gated rules, the guard, the report-only full rules and the A0 rejections filed under rule 4'. At 200 replicates a cell every c_fac < F band is below 200 fits and every pooled stratum band is below 400 ("small"), so the gate tests nothing. A0 passes and is selected. That is the expected reading at this size, not a forecast. The median c_fac < F width relative to A0 on L0.02_id is x1.017 for A1, x1.062 for A2 and x1.101 for A3. T fails rule 4: its iid_equal100 ATT kept share is 0.975. |
| tests | `pytest -q test_d6_select.py`; tmle `pytest -q tests/unit/test_arm_leverage.py` | 15 tests; 47 tests | about 17 s; 8 s | 15 passed; 47 passed |

The runner budget is 0.22 s a fit (`d6cells.COST`, D5's smoke). This smoke's mean of 0.15 s puts
the run at about 8 CPU-h, against the 11.5 budgeted.
