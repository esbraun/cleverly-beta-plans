# X231 implementation review 1

**Verdict: merge after fixes.** No second full review is needed; the fixes to findings 1 and 2 need a
short re-check, because they change what the warning names.

Counts: 0 blockers, 4 major, 8 minor, 1 nit.

Reviewed: `git diff 4940e26b...91b980a920dc655e497d3aeecbddd5a01eec95c7`, plan rev 4. Tests and
mutations ran in a detached worktree at that commit, with `cleverly.__file__` checked.

## Check 9: the weighted whole-fit mutation (review 3, G1)

`test_a_weighted_clustered_fit_cancels_the_weight_shares` fits 1,000 rows in 45 unequal clusters with
unequal weights and compares the reported variance with its closed form in the weight shares. The table
gives reported over closed form, minus 1.

| source | first blip | second blip | modifier | test |
| --- | --- | --- | --- | --- |
| as committed | 4e-16 | 2e-16 | -3e-16 | passes |
| `centring=None` in `_fit_draw` (row shares) | 0.0185 | 0.2238 | 0.1523 | fails, as it must |

Other mutations of the source. "Killed" means that a test of `test_structural_leverage.py` fails.
A survivor also passed `test_structural_nested_mean.py`, `test_structural_model_check.py` and
`test_structural_repeats.py`.

| mutation | result |
| --- | --- |
| transposed share | killed |
| later node's part of the share dropped | killed |
| one row's share used for its cluster | killed |
| `sqrt(J/(J-1))` dropped | killed |
| inner product of the root recurrence dropped | killed |
| weights dropped from the diagonal of `H_i`, or from `largest_shares` | killed (2) |
| cluster scores mapped back with the wrong factor | killed |
| levels read both first-order curves | killed |
| `pure_curves` built from a corrected curve (2 variants) | killed (2) |
| `check_model` difference, or its rank scale, reads the corrected curve | killed (2) |
| a withheld status is corrected too | killed |
| sole-unit refusal off | killed |
| repeated fit takes the first draw's curve, or the smallest `largest_share` | killed (2) |
| `thin_level` always the non-reference level | killed |
| **`reported_mu0_curve` is the first-order curve** | **survives** (finding 3) |
| **the level reads the first-order curve of `mu_0`** | **survives** (finding 3) |
| **variance share without the cluster sums** | **survives** (finding 5) |
| **limiting cell of a repeated fit from the first draw** | **survives** (finding 5) |
| weights of `_leverage` not normalized | survives, equivalent: the scale cancels |

## Check 10: independent expectation

Own linear algebra for a two-node design with 200 rows at each level of A1 and K = 6 rows in the later
cell. The outcomes run over a square root of their covariance, so the expectation is exact. The table
gives the expected reported variance over the truth, for the first blip and the modifier when A2 = 0 is
rare. With A2 = 1 rare, by row and with 40 equal clusters, the modifier
and the regimen contrast read the same pattern.

| design | corrected | first-order |
| --- | --- | --- |
| rows | 1.002, 1.003 | 0.849, 0.861 |
| rows, lognormal weights | 0.975, 0.977 | 0.785, 0.804 |
| 40 equal clusters, ICC 0.23, thin rows one per cluster | 1.006, 1.006 | 0.877, 0.887 |
| same, thin rows split 2, 2, 2 | 1.020, 1.015 | 0.723, 0.741 |
| same, thin rows split 3, 2, 1 | 0.982, 0.980 | 0.635, 0.658 |
| unequal clusters (5 and 25 rows), six placements | 0.984 to 1.024 | 0.641 to 0.948 |
| the whole thin cell inside one cluster with half of the rows | 0.410, 0.556 | 0.169, 0.258 |

The correction is right by row and by cluster. The last row is finding 6.

## Verified, no finding

- **Clustered root (the declared deviation).** Exact: it matches `scipy.linalg.sqrtm` to 1e-9, and
  the whitening, the eigenbasis and the recurrence are algebraically the principal root. Stable: the
  divisors are sums of two positive roots, and rescaling a feature by 1e6 or 1e-6 moves no clustered
  standard error by more than 3e-11 relative.
- **Paired with the base commit** on nine fits: one split, 2 x 11 splits, clustered, weighted,
  clustered and weighted, in sample, clustered 2 x 11, three-level node, dose node. Every point
  estimate is identical. `check_model` covariance and statistic are bit-identical on the seven fits it
  was run on. The variance ratios go the expected way.
- `covariance()` has the reported variances on its diagonal on the five one-split fits with binary nodes.
- The bands, `contrast()`, the refuters and the plots read the estimates or refit. None rebuilds a
  variance from `psi_curve`.
- Withheld statuses keep the first-order curve and their point estimate.
- **SN1 claim** reproduced: factors 1.00068 to 1.00085, and 14 of 200 rejections before and after.
- **Few-fold claim** matches `probe/spline_k2_r11.csv` (600 fits, read and not refitted): the first-order bounds have
  gap 0 to the committed ones, and the mean width ratio is 1.070 in [5, 10) and 1.028 in [10, 20).
- The committed `cleverly` SE ratios are 0.947 to 1.046, as the ledger says.
- "Under 0.5% at n = 2,000" holds on every law of the two studies tried (all but N): largest 0.28%.
- Ruff, format and mypy pass. So do the ledger, links, docs map, tiers, support-row, support-record,
  assessment-contract, API-documentation, summary, plotting and EconML parity tests.
- No compatibility code. No Python 3.11 to 3.13 difference was found by reading; only 3.13 was run.

**Not checked.** `test_method_evidence.py` and `test_snmm_cell_floor_design.py` did not finish in my
170-second limit, and `test_study_provenance.py` was not completed. The docs site was not built. Three
tests of `test_structural_memory_guard.py` fail, which is the known refit of the memory constants.

## Findings

### 1. major: the warning can name an empty cell and no estimate

`structural.py:3548` (`_limiting_rows`) and `:3974` (`_warn_thin_cell`).

State: node 2 has additive features `["W", "A1"]`, no row with W = 1 and A1 = 1 takes A2 = 0, and 9 rows
with W = 0 and A1 = 1 do. The fit warns: "at node 2 (A2), only 0 rows with W = 1, A1 = 1 take level 0,
about 7.0 rows' worth of information. Their intervals carry a small-sample correction ...". `rows` is 0,
every variance share is 0 and `affected` is empty. The 9 rows that decide the coefficients are never
named. In an additive design the least-informed contrast can borrow its information from another cell.
This misses the row's acceptance: show which sparse decision limits inference and which coefficients
depend on it.

Smallest fix: when the named cell has no row at the thin level, take the thin rows of the occupied cell
that supplies the contrast (here W = 0, A1 = 1), and say that the empty cell borrows from it. Add this
design as a test, with a nonempty `affected`.

### 2. major: a small cell that is balanced leaves its own coefficient unnamed

`structural.py:3560` (one thin level only) with `LimitingCell.affected` (share above 0.5).

State: 12 rows with A1 = 1 take A2 = 0 and 12 take A2 = 1, k_eff = 6.0. The modifier `blip[A2:1:A1]`
rests on those 24 rows, but only the 12 at one level are counted, so its share sits near one half and
noise decides. Over 20 seeds the warning named the modifier in 7 fits and omitted it in 13; at 12 and 13
rows, 7 and 13; at 10 and 14 rows, 12 and 8. The record and the docs then say that the modifier does not
rest on the cell.

Smallest fix: mark the rows of each of the two levels that is itself thin in the cell (for example a count
below `2 * THIN_CELL_INFORMATION`; when k_eff is below 10 at least one is), and say both counts in the text.
The two designs of the present test keep their answers, because their other level is dense. Test 12
against 12.

### 3. major: no test sees the correction in `ey_reference` or in the `mu_0` part of a level

`structural.py:829` and `:2881`. Both mutations in the table above survive four test modules.
`test_every_reported_quantity_reads_the_corrected_curves` checks the blips and the contrast, where
`mu_0` cancels; its `covariance()` check compares each curve with itself. The curve in the code is right
by reading, but the docs claim that levels and `ey_reference` read the corrected curve. The effect is
small on the test designs: with 7 rare rows the first mutation moves the variance of `ey_reference` and
`never` by a factor of 0.9984 and that of `always` by 1.0011 to 1.0014. A tolerance of 1e-9 sees that.

Smallest fix: on a whole fit, rebuild `ey_reference` as its first-order curve minus the change of the blip
curves times `E_n[Z]`, and each level from it, and compare. Do it unclustered and on the weighted
clusters, so that the rule "the factor multiplies the psi part only" is tested too.

### 4. major: two fast tests fail at this commit

- `tests/unit/test_structural_refutation.py:246`,
  `test_structural_rows_redirect_to_the_fit_diagnostics`. It splits the redirect text on " and ", and
  `assessment.py:699` now lists three attributes with a comma. Fix: split on commas too, so all three
  names are still checked.
- `tests/unit/test_documentation_prose.py`, `test_every_finding_carries_a_judgment`. The first paragraph
  of `method-evidence/structural-nested-mean.md` now has 7 sentences. Fix: start a second paragraph at
  "The run also predates", and keep the ledger link where `test_recorded_before.py` finds it.

### 5. minor: two parts of the limiting-cell record have no test

`structural.py:3541` (cluster totals in the variance share) and `:1278` (the draw with the largest
share). Both mutations survive. The repeated-split test only asks that the shown cell is one of the
draws'. Fix: assert the clustered share against a direct sum on a clustered thin cell, and assert that the
shown cell is the draw with the largest share.

### 6. minor: the docs do not give the condition for clusters

`structural-dynamic-effects.md`, "Clusters", says that the correction leaves a small upward term on unequal
clusters. The exactness needs `V_g = M_g V`, which correlation within clusters breaks. Then the
error can be downward: 0.98 at a 3, 2, 1 split, and 0.41 when one cluster holds the whole thin cell and
half of the rows. That fit has a share close to 1 and is not refused at `1 - 1e-8`. Fix: add a
"clusters with correlated rows" line to the table, and point to `largest_share`.

### 7. minor: the exactness claim in the support limits omits a condition

`_support_rows.py:6959`: "exact for equal weights and one node". It also needs homoskedastic residuals
(and `V_g = M_g V` with clusters), as the docs page says. Fix: "exact for one node with equal weights and
equal residual variance".

### 8. minor: "about P/200" on the clustered law is not what happens

`method-evidence/structural-nested-mean.md:10-11` and the `structural_nested_mean_study` row of
`recorded-before.md:93`. The correction also cancels the jackknife's own divisor, so on S2C at 200
clusters the blip variance rises by at most 0.09% over three samples, not 1%. The study still stands.
Fix: say "by about 0.1%".

### 9. minor: the ledger reasons do not mention the n = 500 rungs

`recorded-before.md` rows `structural_nested_mean_study` and `structural_nested_mean_repeated`, and their
two notes, give the shift at n = 2,000 only. Both studies have ladder cells at 500, and `G42.repeated`
covers 500 units. There the variance rises by 0.5% to 1.3% (law H is the largest), which is still small.
Fix: add that number.

### 10. minor: "can only rise" is not proved

`structural-dynamic-effects.md:622`, on the coverage of the one-split cells. The interval is a skew-t, and
its center and quantile move with the curve. In the probe one of 600 corrected intervals does not
contain the first-order one, and the probe refits the 2 x 11 arm, not a one-split arm. Fix: "is expected
to rise".

### 11. minor: with weights, "only 45 rows" can name the more common level

`structural.py:3560` compares effective counts, and `LimitingCell.thin_level` (`:1071`) and the docs say
"fewer rows". State: 15 rows at level 0 with weight 1, 45 at level 1 with very unequal weights. The
warning says "only 45 rows with A1 = 1 take level 1". Fix: document `thin_level` as the level with the
smaller effective count, and on a weighted fit print that count beside the rows.

### 12. minor: a planned test is missing

Plan section 4 asks for a test that the bands read the corrected curves and agree with the reported
variances. Every fit in the new module sets `simultaneous=False`. The code is right by reading: `_bands`
takes the estimates. Fix: one assertion on a small fit with the band on.

### 13. nit: the warning's last sentence has no referent when no estimate is named

`structural.py:4000`: "Their intervals" follows a clause that named no estimate. Finding 1 removes most
such cases. Fix: "The intervals there".

## Remediation

| finding | fixed in | note |
| --- | --- | --- |
| 1 to 6, 9 to 13 | `2f7f563a`, `1d8fa40e` | finding 2 names both levels through `_deciding_groups` instead of a count rule |
| 7, 8 | `2f7f563a`, `1d8fa40e` | |
