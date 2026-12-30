# X381: independent reading of the repairs

Scripts and outputs: [repair-reading](repair-reading/). The report calls that folder `scratch`.

Do not let bd5f8c44 stand or merge the change as written.

**1 blocker, 1 major, 1 minor.** The minor predates this commit. Documentation issues are counted with the behavior they describe.

### 1. Blocker — a wrong comparison reads `supported`

`src/cleverly/effect_curves.py:3001–3015` skips the outcome-error test required by `plan.md:80,211`. A small projection residual can carry a real effect. In `supported.py`, 1,280 rows, ten folds, and a score gap near 1e-15 give a lost share of 5.549e-13 against a cutoff of 5.684e-13. The direct fit adds the independent component of the score difference to the solver in unit coordinates.

| Fit | Error ratio | Paired estimate | Reported SE | Result |
|---|---:|---:|---:|---|
| 0d8a2302 | 33.883 | — | — | refused |
| bd5f8c44 | 0 | −3.7625e-31 | 7.9372e-31 | supported |
| Direct, either version | 0.00129 on parent | 1.6612e-28 | 5.2225e-30 | supported |

The estimates differ by **31.9 direct-fit SEs**. The repair understates the SE by a factor of 6.58. Retain the outcome-error check for a real lost direction even when its share is tiny.

- `bias.py` used 1,000-fold noise contrast and perturbed one outcome in one of 80 clusters by 1e-11. The parent refused at ratios 5.089 and 3.480 on difference and log-ratio scales. The repair returned zero for both. Adding the omitted direction moved the estimates by 4.6 and 3.1 reported SEs.
- `million.py` exercised the helper on one million rows with 1,000-fold weights and noise contrast, at gaps 1e-11 through 1e-15 on both scales. Largest share tested below 4.44089e-10 was 4.43026e-10. All ten ratios became zero. With the shortcut disabled they were 3.323 and 2.503.
- `loading.size` is **twice all rows** because the two arms are stacked. The difference fit starts with n rows, the log-ratio fit with 2n, and both zero excluded rows (`effect_curves.py:2225–2228,2323–2326`). Neither count justifies waiving the error test. In `pad.py`, adding 1,280 zero-weight copies turned refusals into acceptances on both scales at essentially unchanged shares of 8.00e-13 and 7.26e-13. Even counting only positive rows once fails. In `smaller.py`, 9.995e-14 was below that cutoff and the skipped ratio was 25.94.

### 2. Major — identical clusters can still lose a redundant pair

`src/cleverly/effect_curves.py:3011–3025`. **No finding for equal weights.** In `clusters.py`, all 24 comparisons matched main’s `experimental` label for 40, 80 and 400 clusters, both scales, −S and W, identical and with one W changed by 1e-4. Across all seven rows the largest absolute estimate and plug-in SE differences were 5.39e-14 and 3.89e-15. For the pair they were 4.65e-16 and 2.56e-16.

`heavy.py` repeated the seed-5 clusters with Z = −S and weights 1,000 or 10,000 times larger at S = 0. Main accepted all eight. The repair refused six. Two outputs at 1,000-fold weight follow.

| Clusters and scale | Main estimate | Lost share | Normalized own SE | Repair |
|---|---:|---:|---:|---|
| 40 difference | −3.48408e-4 | 9.095e-13 | 0 | too close |
| 80 log-ratio | −7.72665e-5 | 1.076e-12 | 2.109e-17 | too close |

The weights amplify numerical residue where the exact loading vanishes. Identify redundancy from the score and span relationship before comparing two rounding errors.

### 3. Minor — row order can decide the ratio

`src/cleverly/effect_curves.py:2743–2755,3011–3025`. Only nonconstant paired curves with reduced rank that miss the shortcut reach the division, including zero whole norm. A share over 0.01 already fails. With positive own SE the ratio limit is 0.02. With zero own SE, refusing genuine missed error is right. An exactly solved equation with zero missed error satisfies the documented inequality even at zero SE. Returning infinity also rejects that case.

`order.py` permutes the same 40 clusters internally. A real omitted component has zero residual on its support in exact arithmetic. At gap 1e-11 and share 0.001414, seeds 0 and 1 gave `(own, missed)` of `(2.60e-18, 7.98e-21)` and `(3.02e-18, 6.59e-20)`. The first passed and the second was refused on both versions. The same flip occurred at 1e-15. The weighted examples above also reach the division with rounding-sized SEs.

### 4. Missing outcomes — no finding

`src/cleverly/effect_curves.py:2752–2755,3011–3014`. The guard only runs after a rank drop. In `missing.py`, a 1e-12 gap confined to missing outcomes gave infinite outside share on both scales and was correctly refused. A 0.3 gap failed earlier with a singular Hessian. A retained direction supported only on unobserved outcomes provides no information to the fluctuation. No full-rank refusal comes from this guard.

### 5. Shared check — no finding

`src/cleverly/study.py:7592–7600,7947–7958`. Item 8 (`plan.md:208`) asks for positive-weight rows and keeps finiteness checks on every row. In `target.py`, main accepted both the exact copy on positive rows and a copy offset there by 1e-9. The repair refused both under the existing `allclose` tolerance. Both accepted a 0.01 offset, rejected all-zero weights at `data/validate.py:631`, and refused JK1 targeting curves. A matching copy can change which refusal fires first.

### 6. Tests and documentation

**Tests — no finding.** `checks.py` called the changed cases in `tests/unit/test_score_silent_cells.py:972,998,1007`. All six passed on the repair. On the parent three cluster cases divided by zero and the 30-row log-ratio case said “too close.” Missing outcomes divided by zero. The fitted-copy check failed to raise on `targeting_curve` after `assess_score` correctly refused.

`docs/technical-reference/conditional-effects.md:459–462` correctly describes the design and first-order reference when evaluated. The new wording overstates both guarantees. The cutoff can erase genuine loss (§1), and equal information with zero design variance does not ensure retention (§2).

### Scope and commands

The million-row check used constructed pooled inputs. I did not run a complete million-row fit. Direct solver comparisons used smaller full fits. No suite or study ran. All three worktrees were clean.

```powershell
git -C tmle show bd5f8c44
Get-Content plans/rows/X381/plan.md,plans/rows/X381/independent-review.md
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OMP_NUM_THREADS=$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS='1'
function Invoke-Probe($tree,$script) {
  $env:PYTHONPATH="$pwd\$tree\src;$pwd\$tree"
  env/Scripts/python.exe -u scratch/$script $tree
}
foreach ($tree in 'before','tmle') {
  foreach ($script in 'checks.py','bias.py','supported.py','order.py') {
    Invoke-Probe $tree $script
  }
}
foreach ($tree in 'base','tmle') {
  foreach ($script in 'clusters.py','heavy.py','missing.py','target.py') {
    Invoke-Probe $tree $script
  }
}
foreach ($script in 'pad.py','smaller.py','million.py') {
  Invoke-Probe tmle $script
}
git -C tmle status --porcelain
```

`common.py` verifies `cleverly.__file__` against the selected source tree on every run.
