# Review of the X385 build

By the independent reviewer, 2026-12-31. Read: cleverly-tmle `codex/x385` at `79bcda53` on `edd7cb45`, against plan rev 6 and the [build report](../../build-report.md). Replay results are not part of this reading, because there are none yet.

**Verdict: the rule is built as planned. One blocker, repaired here. The hold stays until the replay is read and the repair is read by the other side.**

## What was checked

| check | result |
| --- | --- |
| [panels.py](panels.py): the rule written anew from the raw data, against the status of `LTMLE`, `SDR` and `IPSI`. Two visits, costs, yes/no outcomes and event curves, censoring, weights with zeros, a rule at one or both visits, a natural visit, tilts | 26,859 means, 7,200 of them withheld, no disagreement ([output](panels.out)) |
| [points.py](points.py): the same for one visit in `TMLE`, with strata, weights and missing outcomes | 31,512 means and contrasts, 7,903 withheld, no disagreement ([output](points.out)) |
| [blocks_exact.py](blocks_exact.py): blocks and loadings of a working model in exact fractions, against `_row_support`, with recoded and rescaled columns | 46,423 designs, 27,632 with more than one block, no disagreement ([output](blocks_exact.out)) |
| [floors.py](floors.py) before and after | 60 working-model entries, the two of G07 and the nine one-visit entries rise to an unverified 40. None falls ([output](floors.out)) |
| nine faults planted by the reviewer | six noticed by the new tests, one changes nothing (the earlier-event mask is implied by the coefficient), two not noticed |
| cost of `_row_support` | 1,000,000 rows and 6 terms: 2.4 seconds, 0.2 GB |

**G07 goes from supported to experimental below 40 clusters: intended.** Its measured 5 comes from a run without this rule. The study counts a withheld interval as a miss, so that run no longer speaks for it. It stays so until the campaign that follows the merge.

## Findings

1. **Blocker, repaired.** A `FittedPolicy` at a visit with a dose crashed the fit: `'FittedPolicy' object has no attribute 'randomizer'`. The check read the declared policy, while each fold has its own. On a visit with only a dose there was no crash, but a fitted policy that moves nothing counted as one that moves the dose, so an interval could be lost for no reason. Now the policy of each fold is read. Six tests of `test_fitted_policy.py` failed on the build. The report did not name them, because the list of nearest tests left this file out.
2. **Test gaps, closed.** No test noticed when the cluster jackknife gave a withheld estimate its interval back, or when a replay of a working model skipped the check. The code is right in both. Two tests were added, and each fails under its fault.
3. **Major, test repair begun.** The list of nearest tests was too narrow: 368 test files that name a longitudinal or policy fit were not run. `test_arm_leverage_compositions.py` has four tests that expect the label of a sparse rule, where the new status now comes first. They are repaired on the reviewer's branch. The rest is still running, see "Repair list".
4. **Minor, open.** The warning of a working model names the same level twice, once as "pooled" and once as "block 0". Name a block only when the pooled test finds nothing, and say "one separate part of the model" instead of a number.
5. **Minor, open.** The page `few-cluster-longitudinal-designs.md` lost the sentence that `point-floors.csv` keeps what the run measured. The tables of all three pages now show 40 only, so each page needs it.

The 26 withheld estimates whose diagnostic spread changed are no finding. Their interval is gone, and the spread follows the rule that a withheld status already had for a whole arm and for replicate designs. The kept columns of the refit product change no reported number beside a withheld one.

## The merge with main

Main `d7aaee6a` conflicts in two places of `longitudinal/estimator.py`. Both sides stay: the jackknife gets the withheld columns and the resolved plans, and the bound replay checks the levels before the projection and keeps its moves.

## Repair list

The reviewer's branch `claude/project-thread-5upmvk` holds the merge with main (`010f7954`), finding 1 (`05e1e7a3`) and the four tests (`4df31990`). Go on from there.

- Findings 4 and 5.
- Run the whole fast suite in a full checkout, and compare what fails with main. No list of nearest files this time.
- After the replay: the reader of every study with a withheld record.
- Read the reviewer's code in the three commits above.
