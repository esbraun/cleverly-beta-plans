# Static arm risk ratio interval run

Wait for implementation and design review and explicit authorization before drawing any production key.
The module is `tests.studies.static_arm_rr_interval`. Run from the library root with its locked
environment. Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS and NUMEXPR_NUM_THREADS
to 1. Use up to three workers total on four cores and 14 GB, one process per law.
Each worker writes 25 scalar records at a time. Use a fresh output directory.

| Law | Smoke CPU seconds for 50 | Projected CPU hours for 8,000 |
| --- | ---: | ---: |
| primary | 3.469 | .154 |
| median | 9.734 | .433 |
| fixed | 4.250 | .189 |
| ordinary | 2.188 | .097 |

The [smoke](evidence/build/smoke.txt) used root 395702, 25 samples per role. Reserve 3 CPU-hours
against .87 measured by extrapolation and 1.27 in planning. Each law is one shard.
Stop a shard at eight hours. Schedule median, primary and fixed first, then ordinary in the
first available slot. Give the scorer all four complete outputs once the workers exit.

```sh
python -m tests.studies.static_arm_rr_interval median.csv --law median
python -m tests.studies.static_arm_rr_interval primary.csv --law primary
python -m tests.studies.static_arm_rr_interval fixed.csv --law fixed
python -m tests.studies.static_arm_rr_interval ordinary.csv --law ordinary
python -m tests.studies.static_arm_rr_interval summary.csv --score primary.csv median.csv fixed.csv ordinary.csv
```

Keep the 32,000 rows, logs, versions and source revision. Check all failures and losses.
The scorer rejects incomplete, duplicate and smoke keys and exits nonzero on a red gate.
Report every red for diagnosis before registration. Preserve every threshold, law, seed,
role and denominator. A defect requires fresh declaration and review. See [the plan](plan.md).
