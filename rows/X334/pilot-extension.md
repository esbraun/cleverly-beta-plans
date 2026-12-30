# X334 pilot extension · 2026-12-30

**Hold the registered runs for design review.** The larger pilots clear the concern about `rare_tilt` and the 2,000-subject policy. They confirm that `thin_tilt` sits on its ceiling and that the 2,000-subject hazard contrast still undercovers. One lost fit also exposes a problem in the slope projection.

| Study | Before | After | Failed studies out of 2,000 |
|---|---:|---:|---:|
| [correlated-contrast-interval](evidence/studies-build/extension-chance-correlated-contrast-interval.csv) | .276 | .506 | 988 |
| [hazard-time-varying-multinode](evidence/studies-build/extension-chance-hazard-time-varying-multinode.csv) | 0 | .159 | 1,682 |
| [mtp-policy-variance](evidence/studies-build/extension-chance-mtp-policy-variance.csv) | pending | pending | unavailable |
| MTP eligible gates only | .9895 | .9895 | 21 |

The links give every computed gate and failure count. The MTP subset cannot establish the whole-study chance. No registered draw was made. All laws, gates, limits, seed roots and registered counts stand.

## Fresh evidence first

With the [run plan](evidence/studies-build/extension-plan.md) fixed before sampling, the new draws alone gave the following percentages. Parentheses give two-sided 99% Clopper–Pearson limits. Below and above locate the truth relative to the interval.

| New pilot | Coverage | Below | Above |
|---|---:|---:|---:|
| Thin | 97.37 (96.90–97.78) | .96 (.71–1.25) | 1.68 (1.35–2.06) |
| Rare | 95.44 (94.85–95.99) | 2.01 (1.65–2.42) | 2.59 (2.18–3.05) |
| 2,000 contrast | 92.44 (90.70–93.96) | 4.06 (2.95–5.41) | 3.50 (2.48–4.77) |
| 2,000 policy | 95.28 (93.84–96.47) | 1.06 (.54–1.85) | 3.67 (2.62–4.96) |
| 8,000 contrast | 94.89 (93.40–96.13) | 1.89 (1.16–2.88) | 3.28 (2.29–4.52) |
| 8,000 policy | 95.39 (93.96–96.57) | 1.56 (.90–2.47) | 3.11 (2.32–4.41) |

## Old, new and joined

Each entry counts **covered / below / above**. The size column gives old + new. Four rare losses and one shared 8,000-subject loss miss coverage and both tails. C, P and R mean contrast, policy and rule. [All rates and 99% limits](evidence/studies-build/extension-limits.md) include the controls and [all old–new tests](evidence/studies-build/extension-comparison.csv).

| Cell | Size | Old | New | Joined |
|---|---:|---:|---:|---:|
| thin_tilt | 1000+9000 | 975/11/14 | 8763/86/151 | 9738/97/165 |
| rare_tilt | 1000+9000 | 970/11/19 | 8590/181/233 | 9560/192/252 |
| 1,000 C | 200+10 | 191/3/6 | 9/0/1 | 200/3/7 |
| 1,000 P | 200+10 | 186/1/13 | 10/0/0 | 196/1/13 |
| 2,000 C | 200+1800 | 177/13/10 | 1664/73/63 | 1841/86/73 |
| 2,000 P | 200+1800 | 184/6/10 | 1715/19/66 | 1899/25/76 |
| 8,000 C | 200+1800 | 194/4/2 | 1708/34/59 | 1902/38/61 |
| 8,000 P | 200+1800 | 189/2/9 | 1717/28/56 | 1906/30/65 |
| both_correct C | 200+1800 | 179/12/9 | 1684/52/64 | 1863/64/73 |
| both_correct P | 200+1800 | 190/2/8 | 1719/18/63 | 1909/20/71 |
| both_correct R | 200+1800 | 190/4/6 | 1712/41/47 | 1902/45/53 |
| mechanism_correct C and targeted C, each | 200+1800 | 190/7/3 | 1731/49/20 | 1921/56/23 |
| mechanism_correct P | 200+1800 | 191/4/5 | 1719/46/35 | 1910/50/40 |
| mechanism_correct untargeted C | 200+1800 | 0/200/0 | 0/1800/0 | 0/2000/0 |
| continuation_wrong C | 200+1800 | 189/6/5 | 1726/33/41 | 1915/39/46 |
| continuation_wrong P | 200+1800 | 192/4/4 | 1714/21/65 | 1906/25/69 |
| both_wrong C | 200+1267 | 0/200/0 | 1/1266/0 | 1/1466/0 |
| outcome_correct C | 200+10 | 197/2/1 | 10/0/0 | 207/2/1 |
| outcome_correct P | 200+10 | 199/1/0 | 10/0/0 | 209/1/0 |
| outcome_correct R | 200+10 | 198/1/1 | 10/0/0 | 208/1/1 |
| outcome_correct untargeted P and R, each | 200+10 | 200/0/0 | 10/0/0 | 210/0/0 |

No old–new difference reached .01 by two-sided Fisher test. Coverage p was .917 for thin, .0225 for rare and .0543/.0588 for 2,000 C/P. Ten fresh fits give little power to detect disagreement.

## What still depends on pilot luck

The [design rule](evidence/studies-build/design-rule.md) resampled whole fits in key order, with independent fit-set streams and the original nested bootstrap. Each joint is the share passing every gate together. The [sensitivity table](evidence/studies-build/extension-sensitivity.csv) separates pilot uncertainty from simulation error.

| Gate | Before → after | Failures | Pilot quantity and 95% limits | Mean chance | Chance at low / high |
|---|---:|---:|---:|---:|---:|
| Thin ceiling | .2975 → .5065 | 987 | .9738 (.9705–.9768) | .507 | .896 / .111 |
| Rare ceiling | .932 → 1 | 0 | .9560 (.9519–.9599) | 1.000 | 1.000 / 1.000 |
| 2,000 C floor | 0 → .2715 | 1457 | .9205 (.9080–.9317) | .287 | .029 / .713 |
| 2,000 P floor | .249 → .9985 | 3 | .9495 (.9393–.9584) | .989 | .925 / 1.000 |
| 8,000 P floor | .986 → .9985 | 3 | .9530 (.9431–.9616) | .996 | .972 / 1.000 |
| Primary policy risk, t=2 | .965 → .965 | 70 | .9260 (.9085–.9410) | .843 | .113 / 1.000 |
| Four slopes, each | .997–1 → .6695 | 661 | .99950 (.99767–.99995) | .604 | .154 / .958 |
| Calibration C, SE/SD | .9885 → .9885 | 23 | 1.0384 (.9936–1.0892) | .715 | 1.000 / .000 |
| Calibration risk, SE/SD | .890 → .890 | 220 | 1.0472 (1.0040–1.0945) | .617 | 1.000 / .000 |
| 8,000 C standardized bias | .987 → 1 | 0 | −.0210 (−.0657–.0226) | .9995 | .996 / 1.000 |

For counts, the mean integrates the exact binomial passing region against Beta(hits + ½, misses + ½). The endpoints use its central 95% limits. For slopes the quantity is survival at 8,000 and the chance is survival of all 800 fits, holding other rungs complete. Ratios and bias have no binomial hit count. Their last three columns use 10,000 pilot resamples and a normal approximation with estimated sampling error. These approximations do not enter the joint.

## Decisions for the owner

- **Thin is conservative.** Joined coverage .9738 exceeds the planned .964 and sits at the effective .97375 ceiling. Mean length relative to Wald is 1.136 and relative to the interval without T is 1.006. Upper misses fall from .0508 for Wald and .0406 for reversed skew to .0165. The widening works. Without the ceiling the study passes .9995. At the observed coverage, 8,000 and 20,000 replicates give ceiling chances .871 and .9994, averaging .803 and .972 over uncertainty. A .985 ceiling would give .991 at 4,000 but would accept more excess width. **Keep the .98 limit and propose 20,000 for thin in a new design review**, retaining this sparse law and both paired controls. Recheck the whole design first.
- **The 2,000 contrast has a real shortfall against .95.** Its joined 99% limits are .904–.935. The new .9244 differs from the committed .95875 (Fisher p=.00099), while policy agrees with .9525. [Mean SE](evidence/studies-build/extension-diagnosis.csv) is .02298 versus .02301 committed, but empirical SD is .02467 versus .02299. Mean bias is only .028 SD. Normal limits on the joined estimates cover .9265. Both tails contribute. The gate requires 742/800, above the expected 736.4. At 4,800 replicates the floor alone passes .991, averaging .895. **Diagnose the spread and interval first.** A larger-subject law like the 8,000 rung covers .951 but loses the intermediate-size check. Lowering the floor would hide the shortfall.
- **The four slopes fail together.** Rep 482 at 8,000 raised `HeldCellError`. Every resample containing it produced undefined slopes. All 1,339 complete samples passed all four. The chance of avoiding that loss falls from .670 at 800 to .449 at 1,600. Widening slope limits cannot repair an undefined statistic. Review the failure and reconcile the design calculation with registered loss accounting before resizing. Even omitting the slopes gives only .2315 joint.
- **Primary and calibration margins are close.** Primary policy risk needs 2,198/2,400 against 2,222 expected. At 4,000 its floor chance is .9995, averaging .922. The two SE ratios sit .0316 and .0228 below 1.07 with approximate 99% half-widths .0162 and .0148. At 24,000 replicates approximate chances are .9999 and .990, averaging only .756 and .665. Extend these unchanged pilots before proposing a new law or count. Without the slopes and 2,000 C floor, hazard still passes only .8435. Without all gates below .99 it passes .990.

The [study guide](../../guide/studies.md) requires .90 jointly, preserves registered rerun sizes and rules out loosening thresholds. Count alternatives above are individual-gate calculations for review. None authorizes a rerun or predicts a revised joint.

## Cost and scope

[Ten draws per cell](evidence/studies-build/extension-time.csv) forecast 13.419 core-hours. The queue took 2,000 subjects first, then lowest earlier chance, breaking ties by key. **I exceeded the 12-hour fitting budget by 599 CPU seconds.** The stop check used stale estimates for concurrent chunks. I retained the longest affordable prefix by key, 28,297 draws in 43,197.44 seconds. The [185 extra fits](evidence/studies-build/extension-overrun.parquet) took 601.48 seconds. Including them leaves both_wrong gates and the joint unchanged.

[Remaining work](evidence/studies-build/extension-budget.csv) from that prefix is 533 both_wrong (.49 h), 1,790 outcome_correct (1.12 h), 1,790 outcome_correct_untargeted (.69 h) and 1,790 at 1,000 subjects (.93 h). That is 3.23 hours, or about 3.06 after crediting the extra fits.

**MTP projects to 263.71 core-hours**, down from 294.52. [Twenty fresh fits per eligible set](evidence/studies-build/extension-cost.csv) gave 540 timings and a peak process working set of 712.4 MiB. The total updates the published estimate by eligible cost differences. Excluded work was neither timed nor re-estimated.

| Timed phase | Projected core-hours | Main costs |
|---|---:|---|
| Primary | 44.18 | Atom LTMLE 18.32, SDR 17.64 |
| Policy variance, eligible only | 15.38 | Pricing tau5 LTMLE 5.38, SDR 5.25 |
| Policy calibration | 34.43 | P4 LTMLE 17.20, SDR 17.23 |
| Interval calibration | 88.82 | P5 twins 38.83 and 39.09, P4 twins 9.89 together |
| Reporting calibration | 1.43 | Learned classifier twin |
| SDR default pseudo | 13.01 | P4 SuperLearner |
| Tail option | 6.55 | Pricing 4.35, P4 2.21 |

**No entire timed fit set is free of multi-decision contrasts.** Even P5 shares a natural first decision before changing the second. The library counts shared decisions. The twins read contrasts, including the Wald-only rows. Standalone mean rows and unchanged curve-only readings could stand absent a fix or invalidation under the guide, but share fits with contrasts. Dropping them saves no whole fit. I recommend no blanket reuse or cost deduction. Revision 19 would need owner review before any partial reuse.

## Reproduction and limits

Library `b655388d967e7d0372114ade1f560a1a82003594`. From `tmle`, use the workspace interpreter as `$p` and the absolute evidence directory as `$e`. Put absolute `src` and the checkout first on PYTHONPATH, disable bytecode, use `../tmp` for temporary files and set numerical thread counts to one. The import resolved under `src`. [Seed checks](evidence/studies-build/extension.py) found no collisions with the three declared sample streams or reserved pilot keys. The following records the run order. Resume analysis from the saved tables at `extension_read.py`.

```powershell
& $p $e/extension.py check
& $p $e/extension.py time
& $p $e/extension.py mtp 0 1
& $p $e/extension_design.py fixed
& $p $e/extension_queue.py worker
& $p $e/extension_queue.py collect
& $p $e/extension_read.py
& $p $e/extension_design.py joined
& $p $e/extension_sensitivity.py
& $p $e/extension_diagnosis.py
& $p $e/extension_checks.py
& $p $e/extension_cost.py
& $p $e/extension_tables.py
Set-Location ../plans
& $p tools/plans_check.py
```

At most three workers ran together. The queue now stops at the retained key. The saved pilots lack nuisance arrays for an independent parts reconstruction. The projection checks retained identities only. I could not establish the historical cause of the hazard discrepancy, verify a registered slope verdict, complete MTP or check absent studies. Committed rows served only for comparison. The plans check returned zero errors and five archive warnings.
