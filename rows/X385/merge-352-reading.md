VERDICT: not clear — 0 blockers, 1 major, 0 minors

# X385 merge reading of ed1d27b3

The merge joins X385 at `1235b049` with X352 at `584db511`. **A later transform of a returned difference can show an interval after losing the entire variance addition.** The constructor order and the moved-endpoint repair held. The known withholding of risk and odds ratio intervals is outside this verdict.

## Major — a later transform bypasses the constant-level refusal

`src/cleverly/inference/influence.py:5206–5208` clears `_contrast` and saves `_level_loss` when returning a difference. The variance mapping X352 adds in `src/cleverly/inference/results.py:1820–1829` needs either the split variance or `_contrast`. A returned single-split difference has neither. Line 1792 copies its permission to report inference into the transformed estimate. The result has neither the addition nor the refusal.

**Reproduce** with [transform.py](evidence/merge-352-reading/transform.py) using `python "$e/transform.py" tmle` from the workspace root. The [replay instructions](evidence/merge-352-reading/replay.txt) set `$e` and the import path. On a reloaded 1,200-row rule fit at alpha 0.10, treatment level 1 has no events among the rule's followers. The difference has additional variance 0.0000081969162. With the same ordered means and gradient, the two calls disagree.

| Call | Result |
| --- | --- |
| `f.contrast(diff, names, gradient=g, transform=Transform.log())` | `constant_arm_cell_plugin`, interval withheld |
| `transform_estimate(f.contrast(diff, names, gradient=g), Transform.log())` | `influence_curve`, addition 0, 90% interval [0.174620, 0.225267] |

The stochastic policy and longitudinal rule also fail. [Parent comparison](evidence/merge-352-reading/transform.txt) shows the same bypass on X385. Main has no level refusal and carries 0.00020838146 onto the log scale for the rule fit. I count this as a gap in how the two rules work together. The merge deliberately discards the field X352 reads for a later transform, so that reader must honor X385's saved refusal. This violates the direct and later transform agreement in X352 test requirement T8 and the refusal for further functions in X385’s contrast revision.

**Smallest fix** at `results.py:1792`, in the call to `make_estimate` inside `transform_estimate`, is to inherit the loss only when the exception supplied inference.

```python
inference=(
    estimate._level_loss
    if estimate._level_loss is not None and estimate.supplies_inference
    else estimate.inference
),
```

`python "$e/transform.py" tmle --fix` tested this change in memory. All three refusals matched the direct route, the three no-hit controls kept their scaled additions, and a separate score-separation refusal survived. Keep the paired calls as a regression test. No library file was changed.

## What held

- **Dispatch.** At `influence.py:3026–3169`, a level loss goes first. A successful return reaches difference assembly and applies the bound once. A failed check stays withheld. An active skew contrast takes its own branch, including when a guard prevents payment. A dormant record leaves ordinary difference assembly in charge. [Dispatch traces](evidence/merge-352-reading/dispatch.txt) cover missing, identical and incompatible records, reference, cluster and replicate guards, a flat variance and both fields present. [Record checks](evidence/merge-352-reading/edges.txt) rejected negative, infinite and NaN bounds and accepted a paid-down zero. A new subtraction at alpha 0.10 agreed with fresh construction in both orders, with reversed limits.
- **Records.** `inference/_hidden.py:467–510` keeps signed slopes and keyword-only `require_group`. Empty ordinary comparisons return zero and the required-group check returns NaN. The level route excludes split records before recursion. `estimators/tmle.py:12540–12548,13429–13446,13521–13610,14141–14143` passes hits, pre-refusal estimates and the fold flag, preserves the arm record on both views and keeps the observed response record under `None`. With either reference arm, complete and missing outcomes, `par` and `paf` agreed with the signed bound in either record order. Each variance included it once.
- **Other readers.** Bands omit returned differences. For ordinary supplemented fits the critical value uses the curve spread and the width uses the reported spread. One-decision medians combine supplemented split variances and displacement, with no second payment. Multi-decision medians retain the flag rule. Covariance diagonals, plotted limits, tilt readings and the combined bootstrap diagnostic flags showed no double count. The later transform above was the only lost addition I found in the joined behavior.

### Moved endpoint

For the one-event rule control in [readers.py](evidence/merge-352-reading/readers.py), the package contrast is 0.1966666667 with 90% limits [0.1710104251, 0.2229351166]. Move it by 0.03 to \(x=0.2266666667\). With curve variance \(V=0.00023702396454\) and addition \(H=0.00000551816620\),

\[
s=\sqrt{V+H}=0.01557376418,\quad q=t_{599,.95}=1.647401445,\quad
b=0.00613160171(2z_{.95}^2+1)=0.03931023145.
\]

The positive skew widens the upper side. Thus \([x-sq, x+s(q+b)]\) gives **[0.2010104251, 0.2529351166]**, matching both `interval_reference` and the translated package limits. Removing only `_contrast=None` at `influence.py:5458` in memory gave [0.2007202091, 0.2532322576], exactly the result using \(V+2H\). [The new test](evidence/merge-352-reading/readers.txt) at `tests/unit/test_policy_ratio_interval.py:218` passed intact and failed under that mutation. It uses the original point. The independent check also moved the point on a returned difference.

### Parent comparisons and silent changes

[Matrix](evidence/merge-352-reading/matrix.py) and [controls](evidence/merge-352-reading/controls.py) ran 51 fits per tree, with 480 estimate readings per tree before and after serialization. They cover one and three splits, alpha 0.05 and 0.10, both subtraction and ratio orders, and both zero and positive additions. All reloads matched. [Comparison](evidence/merge-352-reading/comparison.txt) used float64 bytes for the curve, point, variance, additions, reference quantities, spreads, limits and tests. Status, interval scale, variance source, support label and reason also agreed in every inactive case.

| Rule inactive | Parent | Fits identical | Readings identical |
| --- | --- | ---: | ---: |
| X385 | main | 42/42 | 405/405 |
| X352 | X385 | 18/18 | 180/180 |

The second set includes static, clustered, weighted, stacked, fold-evaluated, continuous, missing-outcome and stratified fits. The first also includes dynamic, stochastic, longitudinal and attributable fits. Private record presence and serialized file bytes were outside the parent equality criterion.

[Overlap inventory](evidence/merge-352-reading/overlap.txt) found 15 paths changed on both branches since `d8769362`. The merge also changed X352's test file, adding one test. The silent joins preserved the adaptive IPTW check and attributable records, the longitudinal ratio documentation, both evidence-schema rules and both tier entries. Constant-level rows retain diagnostic spread. The missing-spread exception stays restricted to withheld tilt `par` and `paf` rows. The status fixture checks skew on the inference scale. The roadmap, technical pages, user guide, documentation map and ledger retain both changes. The ledger has 210 unique entries, 14 naming X352 and one naming X385. The floor checks verified nine point entries and 458 longitudinal entries, including 98 working-model entries.

## Commands and limits

[Exact commands, selectors and last lines](evidence/merge-352-reading/checks.txt) and [script replay](evidence/merge-352-reading/replay.txt) accompany this report. Pytest ran alone with `-q -n 3 --dist loadgroup -p no:cacheprovider --tb=line` and a fresh temporary directory per run.

| Command or selection | Last result |
| --- | --- |
| `CLEVERLY_TEST_TIER=static python -m pytest tests/unit` with the options above | 15 failed, 12372 passed, 1 skipped |
| Constant-level, constant-arm, policy-ratio, design and tilt selection | 1 failed, 486 passed |
| Additional callers and fixtures | 815 passed |
| Registry, ledger, floors and harnesses | 927 passed |
| Ratio builders and additional design checks | 38 passed |
| Attributable stack, correlated differences, fold records and flags | 159 passed |
| `python -m ruff check --no-cache` | All checks passed! |
| `python -m ruff format --check --no-cache` | 4133 files already formatted |

The static failures were the 13 known Bash startup cases and two red-cell ledger cases missing `longitudinal-rows.csv.gz`. The lean checkout skipped its size check. `test_policy_ratio_interval_design.py::test_committed_verdicts` failed identically on main and the merge. Git marks `policy_ratio_interval/rows.parquet` absent in both.

I excluded registered draws, including `test_constant_level.py::test_level_pair_reader` and `test_level_pair_whole_family`, and used selected cases in study-dependent files. I did not rerun studies, the full suite or `test_method_evidence.py`. Installation-dependent checks remain for CI, including `test_package_metadata.py::test_runtime_version_matches_distribution_metadata`, the plotting import check and `test_refute_checkpoint.py::test_w1_a_stop_and_resume_in_fresh_processes_equal_the_call`. The fresh-interpreter plotting check is in `test_plotting_core.py::test_importing_cleverly_does_not_import_matplotlib` in this checkout. I found no corresponding subprocess test in `test_plotting_diagnostics.py`.

`python tools/plans_check.py` in plans ended with `plans-check: 0 error(s), 5 warning(s)`. All five warnings concern unavailable commits in `archive/INDEX.md`.

All three library worktrees remained clean. Only the report and its evidence were written in plans. Nothing was committed or pushed.
