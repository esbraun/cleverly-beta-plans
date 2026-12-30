# Probes of plan rev 4: the rule on a lost difference

Tree: cleverly-tmle `fcae02df` with [prototype.patch](../fourth/prototype.patch). Run in the root of that tree, one BLAS thread, with `PYTHONPATH=src:.`, `T` this folder and `OUT` a scratch folder.

| file | what | plan |
| --- | --- | --- |
| [laws.md](laws.md) | the rule, the laws and the limits, committed before each run, and what each run gave | 2a.3 |
| attack.py | `python $T/attack.py $OUT/attack.json`: the third run, 6 minutes on 4 cores. Law names as further arguments run only those | 2a.3 |
| first_run.txt, second_run.txt, third_run.txt | the printed tables. The first two came from the versions of attack.py at `f9db0665` and `c2076079` | |

The scripts of the closing read ([evidence-review/rev3](../../evidence-review/rev3/)) were rerun with one change: `observe` in `common.py` records what `_pair_lost` returns, since `_pair_outside` no longer exists.
