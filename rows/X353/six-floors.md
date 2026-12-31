# The six floors, measured on the library that ships

**All six keep their number.** The rule was fixed before any draw: an entry that is not cleared reads 40 ([plan](plan.md), section 5a). No entry is changed.

| fit | design | kind | entry | gated cells | not passed or missing |
| --- | --- | --- | --- | --- | --- |
| in-sample | `k1_l2_none_end` | `contrast_always_never` | 6 | 68 | 0 |
| in-sample | `k1_l2_none_end` | `arm_mean_always_never` | 12 | 88 | 0 |
| cross-fitted | `k2_l2_censored_end` | `contrast_always_never` | 5 | 144 | 0 |
| cross-fitted | `k2_l2_censored_end` | `arm_mean_always_never` | 5 | 144 | 0 |
| cross-fitted | `k2_l2_censored_end` | `rule_contrast` | 5 | 324 | 0 |
| cross-fitted | `k2_l2_censored_end` | `rule_mean` | 5 | 144 | 0 |

- **Closest cells.** The largest upper bound of the SE ratio is 1.1881 against 1.20 (`ey_regimen[rule]`, cross-fitted, 11 unequal clusters, 1,000 draws). The next are 1.1746 and 1.1709. The smallest lower bound of the coverage is 0.9002 against 0.90. At most 1 draw was lost in a cell.
- **Looks.** Of the 912 cells, 722 end at 1,000 draws, 92 at 2,000, 5 at 3,000, 1 at 5,000 and 92 at 8,000.
- **Work.** 72 pilot keys, 38 step keys and 106 property keys, 4 h 15 min on 4 cores, no error. The committed gates alone need 88 property keys. The fresh pilot gates cells in 18 more.

| item | value |
| --- | --- |
| library | cleverly-tmle `71d6b4120bbce45a4f6be67b2636145dbbbda861` |
| tool | `probes/floors/measure_six.py` at `5555df3d` |
| record | commit `ea9f0340` of branch `claude/x353-six-floors`: `rows/X353/run/six-floors.tar.gz` and its log |
| reading | [six-floors.out](probes/floors/six-floors.out); every cell with its look and bounds in [six-cells.csv](probes/floors/six-cells.csv) |

To repeat the reading, unpack the record into an empty folder and run this from the root of a cleverly-tmle checkout that has the rows of `few_cluster_longitudinal_designs`. It takes half a minute and checks every seal, both pilots and every look:

```bash
PYTHONPATH=src:. python PLANS/rows/X353/probes/floors/measure_six.py read --commit 71d6b4120bbce45a4f6be67b2636145dbbbda861 --output FOLDER
```

## What the last reading covers

One independent reading, before the merge: the short diff `ff246d6b..5555df3d` of the tool, and these six verdicts.
