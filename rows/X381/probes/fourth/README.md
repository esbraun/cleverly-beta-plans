# Probes of plan rev 2 to rev 4

`new` is cleverly-tmle `fcae02df` with `git apply prototype.patch`, which also adapts four test files. `base` is `3e2fe8ff`, and `fcae02df` as it is for sweep.py. Between the two only the rule for constant cells changed in this code (X345). The patch is a trial, not the change to build ([plan](../../plan.md), section 3). Run each command in the root of the tree, one BLAS thread (`OMP_NUM_THREADS=1`), with `PYTHONPATH=src:.` and `T` this folder. `OUT` is any scratch folder. The probes of [third](../third/README.md) named in the plan (`ordinary3.py`, `routes3.py`, `limits3.py`, `range.py`) were run again on this patch.

| probe | command | tree | plan |
| --- | --- | --- | --- |
| sweep.py, sweep_compare.py | `python $T/sweep.py $OUT/s_base.json` and `python $T/sweep.py $OUT/m_base.json more`, then the same in new; `python $T/sweep_compare.py $OUT/s_base.json $OUT/s_new.json $OUT/m_base.json $OUT/m_new.json`. The argument `rules` adds the other rank rules | both | 2a.3, 2a.4 |
| pair_sweep.py | `python $T/pair_sweep.py $OUT/pair.json 40`; 20 seconds | new | 2a.3, scores that differ by almost nothing |
| pair_cover.py | `python $T/pair_cover.py 250 1200`; 5 minutes | new | 2a.3, coverage beside the line |
| small_units.py | `python $T/small_units.py k > $OUT/su.k` for k = 0 to 3; `python $T/../third/small_units_sum.py $OUT` | new | 2a.3 |
| routes4.py | `python $T/routes4.py` | new | 2a.2 |
| zw.py | `python $T/zw.py` | new | 2, the line at a high level; rows of weight 0 |
| replay.py | `python $T/replay.py $OUT/rp k 3 2000` for k = 0, 1, 2: all log-ratio draws and 2,000 of each difference group, 60 minutes on 3 cores. The run used the trial before the bound of plan section 2 changed; draw 977, the one fit that this bound decides, was refitted after it | new | 5 |
| bound_draws.py | `python $T/bound_draws.py $OUT/rp.0 $OUT/rp.1 $OUT/rp.2`: the 12 draws that dropped two directions, at both bounds; 5 seconds. Only draw 977 differs | new | 5 |
| pair_draws.py | `python $T/pair_draws.py $OUT/rp.0 $OUT/rp.1 $OUT/rp.2`: the two measures of the rule on a lost difference in the 204 draws that dropped a direction; 30 seconds | new | 5 |
| replay_gates.py | `python $T/replay_gates.py $OUT/rp 2000 gates`, in a tree with the study's rows; it stops on any missing or failed draw | base | 5 |
| test_score_units.py, mutants.sh | `PY=python bash $T/mutants.sh <new tree> $OUT` | new | 4 |
