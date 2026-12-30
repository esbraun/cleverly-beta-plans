# Probes of the third attempt

Two trees of cleverly-tmle at `3e2fe8ff`: `base` as it is, `new` with `git apply prototype.patch`. The patch is a trial, not the change to build ([plan](../../plan.md), section 3). Run each command in the root of the tree, one BLAS thread (`OMP_NUM_THREADS=1`), with `PYTHONPATH=src:.` and `T` this folder. `OUT` is any scratch folder.

| probe | command | tree | plan |
| --- | --- | --- | --- |
| units_rule.py | `python $T/units_rule.py 200` | none | the requirement on units |
| jac.py | `python $T/jac.py` | none | X392 |
| risk_columns.py | `RISK=centred python $T/risk_columns.py`, then `RISK=attempt` | new | 2a.1, risk columns |
| coverage3.py, covsum.py | in `OUT`: `python $T/coverage3.py 1000 k` for k = 1 to 4, then `python $T/covsum.py` | none | 2a.1, coverage |
| sixcell.py | in `OUT`: `python $T/sixcell.py 1000 k` for k = 0 to 3 | base on the path | 2a.1, the second attempt's law |
| ordinary3.py | `python $T/ordinary3.py $OUT/ord_base k 2` for k = 0, 1 in base; `ord_new` in new; then `python $T/ordinary3_compare.py $OUT` | both | 2a.3 |
| small_units.py | `python $T/small_units.py k > $OUT/su.k` for k = 0 to 3; `python $T/small_units_sum.py $OUT` | new | 2a.3 |
| routes3.py | `python $T/routes3.py` | new | 2a.2 |
| limits3.py, range.py | `python $T/limits3.py`, `python $T/range.py` | both | 2a.3 |
| study3.py | `python $T/study3.py $OUT/st_base k 2` for k = 0, 1 in base; `st_new` in new; then `python $T/study3_compare.py $OUT` in base with the study's rows present | both | 5 |
| test_score_units.py, mutants.sh | `PY=python bash $T/mutants.sh <new tree> $OUT` | new | 4 |
