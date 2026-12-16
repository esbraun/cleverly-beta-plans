# X158-F6 acceptance study: results

**Outcome: floor 60 accepted** (no re-measure, no confirmation block). Full reading:
[results-reading.txt](results-reading.txt), from `python read.py --results <merged>` over all
four shards.

## Run

- cleverly-tmle `dd485959` (pinned run branch `claude/x158-f6-run`), study files at plans
  `70aabb5e`, Python 3.13.18, scikit-learn 1.10.0.
- 60,000 fit lines (15,000 per shard). Raw results (718 MB) stay on the shard branches, too large
  for main:

| shard | plans branch | last commit |
| --- | --- | --- |
| 1 | `claude/x158-f6-acc-s1` | `b259a00e` |
| 2 | `claude/x158-f6-acc-s2` | `0e4ced33` |
| 3 | `claude/x158-f6-acc-s3` | `2a844f3` |
| 4 | `claude/x158-f6-acc-s4` | `abd4ed0` |

To re-read: merge the four branches' `results/` directories into one and run `read.py` on it.
The shard branches must not be pruned until the row closes.

## Verdicts

- Completeness: all cells complete; twin refused 9 of 6,000 fits (0.15%).
- Validity: the library's target pair and node Kish reproduce (Kish rel. diff 4.4e-15); the
  independent reimplementation reproduces psi (3.4e-07) and SE (rel. 2.4e-09). Interval identity
  exact.
- Oracle density check passes on every cell.
- C-interior (0.8, 2.5), alarm (a) n = 2,000: TMLE coverage 0.951 (0.0028); both controls fail
  as they should.
- G1 screen: no finding.
- Band rule at F = 60 (35 bands, z_B = 2.98): pass. Pooled [60, 120): 0.9363 (0.0011) over
  290,465 fits and 35,985 seeds.

## What the reader should know

- Several bands just above the floor read below 0.93 as point estimates and pass on their MCSE:
  alarm (a) n = 2,000 [60, 80) 0.925 (0.0034), twin [60, 80) 0.927 (0.0032). Coverage rises with
  node Kish on every law, to 0.945-0.956 above 200.
- The shortfall is one-sided: misses are 4.3-6.6% below the interval and 0.4-2.0% above in the
  [60, 80) bands, the Wald skew under heavy-tailed weights the plan already describes.
- The window-row guard (`rows` < floor, added after `dd485959`) cannot change these labels: a
  200-seed scan per cell found the smallest window row count at a supported pair to be 77
  (alarm cells 122 or more, contrast 93, dial 102); the only window under 77 (74) is a strata
  pair that is never supported.
