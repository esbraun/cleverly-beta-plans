# X151-F5 D7 smoke

Run on 2026-12-10 from a dirty plans tree (the D7 files before their first commit, on top of plans
`c755e69fe6`), with cleverly-tmle `17bbd63c2b` (`cleverly_dirty: False`).

- **Environment.** Python 3.13.14, numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, scikit-learn 1.9.1.
  `nproc` was 4.
- **Seed and key.** The smoke used its own stream, `x151-f5-d7-smoke`, under key
  `c755e69fe6_17bbd63c2b-smoke`. It drew no replicate of the run's stream `x151-f5-d7`.
- **Scratch.** The smoke's output in `/tmp` was deleted afterwards. Only this record is committed.

| step | command | size | wall | result |
| --- | --- | --- | --- | --- |
| run | `d7.py run --smoke --cells mix6_noid,ATT6_0.9_noid,SATT0.02_4,L0.02_noid,IS_S0.03_3,iid_equal100 --reps 100 --unit 50 --jobs 4` | 6 cells, 12 units, 600 fits | 35 s | No errored fits and no parity violations. CPU per replicate: 0.22-0.26 s cross-fitted, 0.12-0.14 s in-sample, 0.14 s `iid_equal100` |
| labels | the per-candidate ATT label shares on an 8-replicate smoke | 4 cells | - | The label moves with the candidate as c_lab requires, for example SATT0.02_4 0.00 / 0.00 / 0.25 / 0.62 / 0.88 at 20 / 24 / 28 / 32 / 40. In-sample and non-ATT labels do not move |
| selection | `d7_select.py select --smoke c755e69fe6_17bbd63c2b-smoke --units <dir>` | all readings | 2 s | Runs end to end. At 100 replicates a cell no band reaches 200 fits, so every candidate is "unresolved" and rule 6' is printed. That is the expected reading at this size, not a forecast |
| precheck | `precheck.py --sims 400` | D5's 32,000 ATT/ATC rows | about 1 min | [precheck-output.txt](precheck-output.txt) |

The runner budget is 0.22 s a cross-fitted fit and 0.14 s an in-sample one (`d7cells.COST`). The
smoke measured those rates.
