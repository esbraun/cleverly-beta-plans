must change before the merge: 3

## 1. A stored pair can lose its interval or acquire a different variance

**`src/cleverly/inference/results.py:1543–1593`**

At another spacing, the search skips a valid restored pair. A subsequent stored RMST with the same component names can veto restoration at line 1547. Otherwise, rebuilding can lose the fold-average exception at 1574–1575 or introduce a leverage correction absent from the original pair.

Reproduce with 480 independent rows, `i = np.arange(480)`, `a=i%2`, `b=i//2%2`, `s=i//4%2`, `z=i//8`. Set `E=(z%7 < 1+a+s) & ~((a==1)&(s==1))`, `Y=E|(z%11==2)`, and `B=np.where(E,np.nan,b)`. Fit `LTMLE` with known plans `mix=(S,1)` and `fixed=(0,1)`, reference `fixed`, dummy learners, one fold, seed 6137, grid `(d,2*d)` and `restricted_horizons=(2*d,)`. Read `r.rmtl("fixed",2*d,versus="mix")`.

| Reading | d=1 | d=30 expected | d=30 actual |
|---|---:|---:|---:|
| Estimate | .15 | 4.5 | 4.5 |
| SE | .02384355 | .71530651 | withheld |
| CI | [.102905,.200464] | [3.087143,6.013931] | withheld |
| p | 2.99488e−9 | 2.99488e−9 | withheld |
| `_hidden`, `_added` | .00005964224 | .05367802 | 0 |
| Bounds | ±1 | ±30 | ±30 |
| Status | `influence_curve` | `influence_curve` | `constant_node_plugin` |

The opposite order works. The failure survives serialization and changes bootstrap diagnostic marks. With `_transform_fit("rule", stratified=True)` from `test_constant_level.py`, the marginal pair's SE at 2 is .02188069 instead of .02186284. The longitudinal fixture in `test_level_pair_folds` loses its .00577478 unit SE entirely at 2.

Preserve the verified stored pair's variance rule and support while using the newly constructed curve, bounds and node gradient.

```diff
@@ results.py:1554
                         if stored._unit != result._unit:
-                            # The same pair at another spacing is rebuilt below.
-                            continue
+                            return _level_difference(
+                                replace(
+                                    result,
+                                    inference=stored.inference,
+                                    support=stored.support,
+                                    variance=stored.variance
+                                    * (result._unit / stored._unit) ** 2,
+                                    leverage=stored.leverage,
+                                ),
+                                (a, b), stored._level_loss,
+                            )
```

## 2. AdaptiveIPTW still recognizes only unit slopes

**`src/cleverly/inference/results.py:1755–1773`, `src/cleverly/inference/influence.py:3342`**

This reaches direct `linear_functional` construction, including stratified fits and repeated-split summaries. The public longitudinal grid does not use AdaptiveIPTW.

Reuse `A,S,E` above. Fit `AdaptiveIPTW` with `Static(0)` and the known rule `S`, treatment probabilities .5, five folds, seed 6137 and a dummy reduced-outcome classifier. Apply exact weights `{mix:d,fixed:-d}` to the two fitted levels.

At 1 the estimate is −.15169736, SE .02419447, addition .00005947292. At 2 the estimate is −.30339472 but the addition is zero and inference is withheld. Expected SE .04838893 and addition .00023789170. At `1+5e-10` the tolerance admits the pair but leaves its addition unscaled. Three repeats lose 10.547% of the normalized variance at 2.

```diff
@@ results.py:1755
+    unit = abs(pair_weight) if pair_weight is not None else 1.0
     for j in (0, 1):
@@
-            and abs(slopes[j] - 1) <= 1e-9
-            and abs(slopes[1 - j] + 1) <= 1e-9
-            and abs(estimate.psi - (left.psi - right.psi)) <= 1e-9
+            and abs(slopes[j] / unit - 1) <= 1e-9
+            and abs(slopes[1-j] / unit + 1) <= 1e-9
+            and abs(estimate.psi / unit - (left.psi - right.psi)) <= 1e-9
@@
-            curve = estimate.influence_curve
+            curve = estimate.influence_curve / unit
@@
-                return replace(estimate, _adaptive_pair=(left._adaptive, right._adaptive))
+                return replace(estimate, _unit=unit,
+                               _adaptive_pair=(left._adaptive, right._adaptive))
@@ influence.py:3342
-                self._apply_bound(bound_ai)
+                self._apply_bound(bound_ai * self._unit**2)
```

The exact linear weights provide the spacing. The existing refusal of an arbitrary scaled callback remains intact.

## 3. Rounding can manufacture a hidden-variance caution

**`src/cleverly/inference/influence.py:3393–3409`**

The bound and existing node supplement are squared separately in reported units. At exact coverage, rounding can turn zero excess into a positive addition, changing `_flag` and `variance_source`.

Reproduce with `crossing()` from `test_level_bound.py`, `_arms(719058627,n=64,share=1)` and `_screen(...,(True,True))` from `test_constant_level.py`. Set a single nonzero node loading to `64*sqrt(.005518447918070515)` and its gradient to `[d]`. Scale the point, curve, variance and bounds accordingly.

At 1 the addition is zero, source `boundary_node`, no flag. At .1 it is `6.776263578034403e-21`, source `hidden_variance`, with the multi-decision caution. **24 of 72** constructed boundary cases changed source. The numerical SE difference is negligible. The change in the reported caution is real.

```diff
@@ influence.py:3393
-            bound *= self._unit**2
-            if self._level_loss is not None and (not np.isfinite(bound) or bound < 0):
+            if self._level_loss is None:
+                self._apply_bound(bound * self._unit**2)
+            elif not np.isfinite(bound * self._unit**2) or bound < 0:
                 return None
-            self._apply_bound(bound)
+            else:
+                self._apply_bound(bound, unit=self._unit)
@@
-    def _apply_bound(self, bound: float) -> None:
-        existing = 0.0 if self.node is None else self.node.node_variance
-        object.__setattr__(self, "_hidden", max(0.0, bound - existing))
+    def _apply_bound(self, bound: float, *, unit: float = 1.0) -> None:
+        existing = 0.0
+        if self.node is not None:
+            existing = self.node.loadings.bound(self.node.gradient / unit)
+        object.__setattr__(self, "_hidden", max(0.0, bound - existing) * unit**2)
```

## Review summary

1. **Search** — Inventory below. The ordinary restored-pair calculation correctly uses \(d^2\), and both matching checks use risk units.
2. **Execution** — Three failures above. All three scratch repairs together passed 57 selected committed tests and eliminated the observed discrepancies.
3. **Parents** — Exact binary agreement on all 578 compared X385 records at 1 and all 1,600 compared X404 control records across eight spacings.
4. **Mutations** — Six destructive variants detected by the selected tests. A fixed reported-unit tolerance survived all 44 targeted tests.
5. **Merge and documentation** — Both shared Markdown files and `longitudinal/estimator.py` exactly match automatic three-way merges. `influence.py` dropped parent 2's private-field parameter documentation. `inference.md:143–147` is correct, but 395 should clarify unit-risk subtraction. `longitudinal-tmle.md:3225–3231` fails on finding 1. `survival.md:225–238` gives correct conversion advice, while 170–171 overstates symmetry for differences.

## (1) Reader and writer inventory

Paths relative to `src/cleverly/`. `I` = `inference/influence.py`, `R` = `inference/results.py`, `L` = `longitudinal/estimator.py`, `M` = `inference/multiplier.py`, `H` = `inference/_hidden.py`. W writes, R reads.

| File:line | Access and units |
|---|---|
| L:1460–61,1499–1510,3537–45,3640–78,3699–3734,13204–21 | W grid gaps and signed weights. RMST reverses the risk subtraction. Replay and draws reuse weights. |
| R:3100–18,3176–3214 | W exact opposite pair, unit variance, point, analytic gradient and replicate function. |
| R:1233–34,1329–44,1365–99,1433–65 | R slopes scale curve, gradients, omission, folds, leverage, regret and status checks. |
| R:662–735,756,800,1083,1656–75 | R stacked node and design gradients, unseen and omission contributions already carry d. |
| R:1181–1215,1515–16,1530–35,1589–1605 | R policy slopes, recursive spacing, normalized restoration and incidence. Mediation's literal unit slopes are a separate activation rule. |
| R:1543–66,1570–93 | R stored order, spacing, eligibility and reconstruction. **Finding 1.** |
| R:1755–85 | R/W adaptive slopes, ordered components, bounds and unit variance. **Finding 2.** Ordinary fallback is unit-only. |
| I:2842,2850,2875–78,2918–22 | W field declarations and serialization. Hidden and added start at zero. |
| I:3070–87,3193–95,3256,3290–3309,3320–21,3342–48 | R/W restoration validation, resets, adaptive and ratio paths. Ratios have their own slopes. |
| I:3358–3409 | R/W bounds, unit-risk hidden variance multiplied by d², existing node deduction and addition. **Finding 3.** |
| H:313–425,428–458,497–518,579–622,627–660,719–772,816–837 | R groups, net coefficients and shared paths. Restored subtraction enters at unit slopes. Adaptive has its own bound. |
| `inference/node_variance.py:292–321,369–382` | R absolute gradient then square. Already d². |
| I:2434,2997,3010,3016,3031–33 | R squared stratum weights, tilt and hidden ratios, split variance. No additional spacing required. |
| I:2950–52,2982,3348,3967–69,4634–39 | R source, caution, bootstrap base and printed hidden SE. Square root returns d units. |
| I:3607–14,3634–50,3748–58,3827–35,3872–81 | R MOVER uses unit variance and rescales endpoints once. Skew SE includes the reported addition. |
| I:3982,4070–71,4084,4131–37,4222–24,4371 | R SE, allowance limits, null checks and curve variance. Uses stored bounds or variance. |
| I:5429–89,5492–5506,5515–33 | R/W components and restoration. Bounds ±d, point and curve divided by d. |
| I:5731,5756–79,5792–5810 | R alternate-level endpoint. Adds reported variance once or transports widths. |
| I:5415–18,6577–78,6815–23,6865–78 | R/W split base, withdrawal, median variance, flags and bounds. Median has no component pair. |
| R:881,1126–33,1949,2130–33,3028,3391 | R covariance diagonal, inherited cautions, medians and bootstrap marks. |
| I:597,625,672; M:1525,1556–58,1728–32,1763,1802; L:12878 | R diagnostic classification, band exclusions, critical SE and range transforms. |
| `inference/_incidence.py:72–83,88–118,134–144` | R signed contributions and relative cancellation. Constant-level restoration excludes competing causes. |
| `estimators/tmle.py:12609,12984,13685–95,13723–52`; L:7131,7218,7240–49,7345,7578,7642 | W original risk-unit means and differences before restricted sums. Clusters and replicate designs cannot restore here. |
| `estimators/iptw.py:2040–54,2133–58,2262–64`; `estimators/_strata.py:982` | W adaptive records and original bounds. Subsequent exact scaling reaches R:1755. |
| `_support.py:4689–4721`; `estimators/two_phase.py:1480,1520`; `interventions/learned.py:2039`; `sensitivity/_tilt_targeting.py:769,824–49` | R/W original point-treatment component routes. No longitudinal spacing enters. |
| `inference/_summaries.py:124`; `_summary/_estimates.py:862–69`; `validation/refute.py:5850` | R interval classification via the component-aware methods. |

## (2) Largest relative deviations on HEAD1

Compared with each surface's unit result after scaling. Includes both orders, point, curve, variance, SE, limits, p-values, hidden and added variance and bounds where available. `1!` means complete loss of an addition and a changed inference decision. Other `!` entries also changed status or caution. Missing intervals were compared as refusals.

| Surface | 1 | .5 | 2 | 30 | .1 | ⅓ | 1e−6 | 365 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Public grid, stored map, reload | 0 | 1! | 1! | 1! | 1! | 1! | 1! | 1! |
| Retarget, direct 90% rebuild | 0 | 1! | 1! | 1! | 1! | 1! | 1! | 1! |
| Two risks alone | 0 | 0 | 0 | 5.4e−15 | 2.8e−15 | 2.2e−15 | 5e−15 | 3.1e−15 |
| Direct estimate replacement | 0 | 0 | 0 | 3.1e−16 | 7.2e−16 | 4.3e−16 | 4e−16 | 1e−15 |
| Longitudinal repeats | 0 | 0 | 0 | 2.8e−15 | 1.5e−15 | 2.8e−15 | 3.8e−15 | 2.8e−15 |
| Simultaneous bands | 0 | 0 | 0 | 3.1e−14 | 9.2e−15 | 9.1e−15 | 1.3e−14 | 3.7e−14 |
| Multiplier critical values | 0 | 0 | 0 | 3.7e−15 | 4.3e−15 | 7e−15 | 6.1e−15 | 3.7e−15 |
| Refitting bootstrap report | 0 | 1! | 1! | 1! | 1! | 1! | 1! | 1! |
| Bootstrap draws and limits | 0 | 0 | 0 | 4.1e−16 | 2.6e−16 | 2.1e−16 | 2.2e−16 | 2.2e−16 |
| Difference of differences | 0 | 0 | 0 | 6.1e−15 | 2.8e−15 | 3.3e−15 | 6.1e−15 | 3.9e−15 |
| `interval_reference`, 90% | 0 | 0 | 0 | 6.4e−16 | 4.1e−16 | 3.5e−16 | 4.3e−16 | 4.4e−16 |
| Hazard supplement | 0 | 0 | 0 | 2.5e−16 | 2.7e−16 | 3.3e−16 | 2.1e−16 | 3.1e−16 |
| Stratified marginal TMLE | 0 | .00167! | .00167! | .00167! | .00167! | .00167! | .00167! | .00167! |
| Fold average, AdaptiveIPTW | 0 | 1! | 1! | 1! | 1! | 1! | 1! | 1! |
| Adaptive repeated median | 0 | .105! | .105! | .105! | .105! | .105! | .105! | .105! |

Ordinary, weighted, clustered and JK1 survey designs were exercised. Restored pairs are excluded from bands, clustered and replicate restoration is refused, and nested restored differences inherit refusal. The negative-first-weight callback refusal at `test_level_bound.py:244–245` is intentional. The reversed positive-first-weight failure in finding 1 is distinct.

## (4) Committed mutation catches

| Planted fault | Failing tests |
|---|---|
| d instead of d², or omit d² | `test_level_pair_event`, `test_spacing_shared_rows_add_hidden_variance_once` |
| Ignore component order | `test_spacing_exact_randomized_halves`, `test_spacing_copy_reads_the_new_variance` |
| Ignore sign of stored point | `test_level_pair_saved`, `test_level_pair_transform[True-long]`, `test_level_pair_transform_saved`, `test_level_pair_transform_band` |
| Require slopes `(1,-1)` | `test_level_pair_event` |
| Force bounds ±1 | `test_level_pair_event` and all 12 selected `test_spacing_*` cases |
| Compare point with fixed reported-unit tolerance | **No catch in 44 selected tests.** At 365, a valid 5e−10 risk perturbation is rejected. At 1e−6, an invalid 2e−9 perturbation passes `_matches_difference`. |

## Evidence

```text
git log -1 --format='%H %P' — HEAD1 and both specified parents matched
git diff-tree -c --no-commit-id -r --name-only HEAD — 6 paths
git merge-file -p P1 BASE P2 — docs and estimator identical, results 1 conflict, influence 7
uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project — succeeded
python -c 'import cleverly; print(cleverly.__file__)' — correct src in all three trees
rg -n '_added|_hidden|_unit|_pair_weight|_matches_difference|_level_difference' src
python matrix.py tmle — done 3592
python compare.py — p1 456/456, p2 1344/1344, zero binary differences
python cmpmore.py — p1 24/24, zero binary differences
python cmpmult.py — p1 96/96, p2 256/256, zero binary differences
python cmprep.py — p1 2/2, zero binary differences
python tie.py — 24 source/flag changes across 72 observations
pytest -k '(test_level_pair or test_spacing_) and not reader and not whole_family' — 41 passed
pytest tests/unit/test_interval_reference.py -k test_spacing_ — 3 passed
python compare.py fix4 — 3648 records, no mismatches, maximum 3.7e-14
python cmpmore.py fix4; python cmprep.py fix4 — 192 + 16 records, no status changes
python tie.py with repairs — 0/72 source changes
pytest selected repaired cases — 54 + 3 passed
```

All modifications were confined to scratch copies. No registered study or registered key was used. The test results cover selected committed cases, not the entire repository.