# X356: reading of the pooled repair

Scripts and outputs: [repair-reading](repair-reading/). Left out: the two number stores of `probe.py` (1.2 MB each), which the script writes again, and `case.py`, a copy of `tests/unit/test_drtmle_projection_coding.py` at c9936ea6. Local folder prefixes are cut from the outputs.

**May merge — 0 blockers, 0 majors, 2 minors.** PR 1388, `c9936ea6` against `7c2c3a21`. The pooled repair is correct. The claim that every in-sample fit stays identical is too broad.

## 1. Pooled calculation

For arm $a$ and fold $k$, let $S$ contain the positive-weight training rows in that arm. Fit the weighted regression of $Z_j(Y-Q^1_{obs})$ on each row’s own $g_a$, using pooled targeted residuals. For test row $i$, predict at the member of $g_a(S)$ nearest to $g_a(i)$, taking the smaller on ties. A positive-weight training row already has distance zero to its own support. Moving it using its *other* fold’s grid lets held-out assignments choose the training design. The repair removes that dependence. Pooled targets can still depend on the held-out fold.

See `rows/X356/x359-plan.md:67`, `docs/technical-reference/conditional-effects.md:948–962,991–994` and `src/cleverly/estimators/reduced.py:836–855,876–880,1367–1376`.

I used 500 rows, seed 71, 72 zero weights, two and five folds, linear and tree reductions, and either 3 or 500 distinct probabilities. At 0.5 only one treated row had positive weight. Exactly one training fold lacked that arm there and the tie went to 0.25.

Using the fitted split and targeted outcomes, I solved weighted normal equations directly on the original terms for linear fits. For trees I used a Cholesky basis and mapped predictions back. I subtracted the weighted signed correction from the projected contrast and calculated the first-order curve. Across all eight head fits, maximum absolute errors were **4.17e−16** for reduced predictions, **2.45e−15** for coefficients and **2.33e−13** for the curve. Replacing just the training indices with the moved ones reproduced the parent in all eight cases (`probe.py:65–116`, `compare.txt:36–39`).

## 2. Bitwise comparison

**Minor 1 — In-sample fits can change with zero weights.** The arm mask retains zero-weight rows while the prediction grid excludes them. The new training design reaches the single-fold fit too (`src/cleverly/estimators/reduced.py:815–820,840–845,1367–1376`, `src/cleverly/estimators/_nuisance.py:1599–1603,2154–2162`). Preprocessing can use those inputs. With histogram boosting the slope changed from 0.10699360 to 0.10709435 and its SE from 0.26187839 to 0.26187911. Standardization followed by ridge also moved.

Restoring the old design only in sample restored both fits byte for byte and retained the repaired five-fold fits. All 37 and 35 changed arm inputs had zero weight (`trial.py:5–21`, `trial.txt:2–10,40–41`). I would qualify the compatibility claim and add this case to the tests. If exact compatibility is required, use the prior design for a single fold.

The other 28 control pairs matched byte for byte on points, plug-in SEs, available reported SEs, stored curves and, for projections, reduced outcome predictions. These included 13 declared in-sample pairs, 10 declared foldwise, all three estimated-probability modes and two `AdaptiveIPTW` fits (in sample and cross-fitted). Foldwise uses its own slabs, estimated probabilities leave the design intact and adaptive fits supply their own designs or use the default (`src/cleverly/estimators/reduced.py:1336–1376`, `src/cleverly/estimators/iptw.py:1629–1644`, `compare.txt:2–31`).

## 3. Direction of movement

**Both directions occurred.** Counts below are nearer / farther by absolute gap over five draws (seeds 71–75), two coefficients each, five folds and continuous probabilities (`compare.txt:32–35`).

| Reduction | Reference | Estimate | SE |
|---|---|---:|---:|
| Linear | In sample | 5 / 5 | 3 / 7 |
| Linear | Foldwise | 4 / 6 | 3 / 7 |
| Tree | In sample | 5 / 5 | 6 / 4 |
| Tree | Foldwise | 8 / 2 | 6 / 4 |

The tree’s mean absolute estimate gap to foldwise fell from 0.02268 to 0.00942. The linear SE gap rose from 0.00196 to 0.00212. Neither reference defines the pooled target.

## 4. Regression test and pages

All six cases passed at head. On the parent, four passed and only the two pooled cases failed, at the prediction assertion before the point check. The test trains on original values and reads at nearest values. Unweighted and weighted mismatches were 7,449 and 7,497 of 8,000 respectively (`tests/unit/test_drtmle_projection_coding.py:226–242`, `test-base.txt:10,31`). The independent reconstruction above confirms the cause.

**Minor 2 — Stale wording.** Remove the pooled bitwise promise in `src/cleverly/estimators/reduced.py:1092–1098`. Qualify the in-sample claim in `rows/X356/independent-review.md:7` and the rounding-only statement in `rows/X356/plan.md:45`. Linear cancellation applies to the basis transform at fixed design. Changing training indices can move even linear fits by more than rounding (`tmle.txt:19–21`). I found no conflicting user-facing rule. The technical reference explicitly requires a common design for cancellation (`docs/technical-reference/conditional-effects.md:982–983`).

## Limits and commands

I checked SEs from stored leverage-adjusted curves and did not independently reconstruct leverage adjustment. I skipped the suite and coverage experiments. Large study files were absent. All three repositories had clean status.

PowerShell commands below use repository aliases and review filenames. The runner sets absolute import roots, checks the imported package, disables bytecode and uses one numerical thread and serial pytest with fresh temporary directories. `case.py` is an unchanged copy of the head test module.

```powershell
git -C tmle show c9936ea6
git -C tmle rev-parse HEAD HEAD^
git -C base rev-parse HEAD
git -C plans log -1 --oneline
foreach ($tree in 'base','tmle') {
    & run.ps1 $tree test
    & run.ps1 $tree probe
}
& run.ps1 tmle compare
& run.ps1 tmle trial
foreach ($tree in 'tmle','base','plans') { git -C $tree status --porcelain }
```
