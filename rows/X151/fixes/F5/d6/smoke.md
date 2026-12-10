# X151-F5 D6 smoke

The smoke ran on 2026-12-10 at plans `55284f6cf8`, with cleverly-tmle `606979f13b`
(`cleverly_dirty: False`).

- **Plans tree.** `plans_dirty: True`, because the selection files were not yet committed. The
  runner's files were committed.
- **Environment.** Python 3.13.14, numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, scikit-learn 1.9.1.
  `nproc` was 4.
- **Seed and key.** The smoke used its own stream, `x151-f5-d6-smoke`, under key
  `55284f6cf8_606979f13b-smoke`. It drew no replicate of the run's stream `x151-f5-d6`.
- **Scratch.** `/tmp/x151-d6-dev` was deleted afterwards. Only this record is committed.

| step | command | size | wall | result |
| --- | --- | --- | --- | --- |
| run | `d6.py run --smoke --cells L0.02_id,L0.02_noid,ATT30_0.8_id,ATT30_0.8_noid,iid_equal100,ct_equal100 --reps 200 --unit 50 --jobs 4` | 6 cells, 24 units, 1200 fits | 54 s | 0 errored fits, 0 parity violations; CPU 0.12-0.26 s a replicate, mean about 0.17 (clustered `_id` 0.13-0.17, `_noid` 0.19-0.26) |
| counts | the library's `c_fac` against D5's study count on the same fits | all clustered rows | - | max relative difference 1e-15 |
| selection | `d6_select.py select --smoke 55284f6cf8_606979f13b-smoke --units <dir> --boot 200` | all readings | 1.6 s | runs end to end. Rule 6' at 200 replicates a cell: rule 2's CP99 fails and the ATT group is unresolved. T's iid_equal100 ATT kept share is 0.975 |
| tests | `pytest -q test_d6_select.py` | 12 tests | about 7 s | 12 passed |

The runner budget is 0.22 s a fit (`d6cells.COST`, D5's smoke). This smoke's mean of 0.17 s puts
the run at about 9 CPU-h, against the 11.5 budgeted.
