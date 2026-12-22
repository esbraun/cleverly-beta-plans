# X231 implementation review 2

**Verdict: fixes needed. All are small; no third review is needed.**

Counts: 0 blockers, 0 major, 5 minor, 3 nits.

Reviewed: `git diff 91b980a9..40c6747b`, and the code it touches. Runs and mutations used a detached
worktree at 40c6747b, with `cleverly.__file__` checked. 608 tests of the leverage, memory guard,
refutation, repeats, band-gate, recorded-before and prose modules pass.

## Check 1: the 13 findings

| # | state | evidence |
| --- | --- | --- |
| 1 empty cell | fixed | the design now names "9 rows with W = 0, A1 = 1 at level 0" (and 67 rows of W = 1, A1 = 0 at level 1), with two affected estimates |
| 2 balanced cell | mostly fixed | 12/12, 10/14 and 10/29 rows name both levels, and the modifier is named in 40 of 40 seeds at 10/14 and 10/29. Noise still decides when one level is named: finding 1 below |
| 3 `ey_reference`, levels | fixed | formula test by row and on weighted clusters; both source mutations are in the test and move the curves by more than 1e-3 |
| 4 two failing tests | fixed | both pass |
| 5 untested record parts | fixed | both mutations are now killed (1 test each) |
| 6 cluster condition | fixed | docs, "The leverage correction": condition, direction and `largest_share` |
| 7 support limit | fixed | conditions stated |
| 8 P/200 | fixed | "about 0.1%" in the note and the ledger |
| 9 n = 500 | fixed | "up to 1.3%" in both notes and both ledger rows |
| 10 "can only rise" | fixed | "are expected to cover more often" |
| 11 weights | fixed by redesign | `thin_level` and "only" are gone. On 15 rows against 45 rows of unequal weight both groups are named. See nit 7 |
| 12 band test | fixed | the band half-width equals the critical value times the corrected standard error |
| 13 last sentence | fixed | "The intervals there" |

## Check 2: `_deciding_groups`

**Derivation.** Center the levels in each cell: a row of group (c, l) has design x = kron(phi_c, e_l - p_c),
and J = sum n x x'. The efficient estimate of v'beta is v'J^+ sum x y, so a row has weight a = v'J^+ x.
With independent errors of variance s^2 the group contributes s^2 n a^2. The sum is
s^2 v'J^+ J J^+ v = s^2 v'J^+ v, so the share is as coded.

**Check against an independent regression** (cell means on cell effects plus the blip columns, without the
centering or J). The shares agree on the saturated binary, three-level, additive with an empty cell,
duplicated, complementary and three-way dependent columns, and Kish counts. On 2,284 random tables
at or above the floor (2 or 3 levels, up to 3 factors, dependent columns, empty groups) the chosen set is
right in 2,283. The other one is the exact tie of finding 2.

- It cannot name no group or a group with 0 rows: the shares are finite, sum to 1 and are taken in
  descending order. This held on every table.
- Exact path: no exception or numerical warning. On nearly dependent product features (factors 1 and
  1 + 1e-7) the floating-point pseudoinverse picks the wrong groups while `k_eff` is exact. No fit
  tried reaches it: the Jacobian floor refuses those designs, also at `min_eigenvalue=0`. No finding.

## Check 3: the binary t reference

| fit | flag, reference |
| --- | --- |
| one split, in sample, weighted, 3 splits, all of blips, reference mean, levels, contrast | set, t at the curve's df, floor 5 |
| `contrast()`, one split and 3 splits | set |
| clusters of 2 | not set, as before |
| continuous, with and without singleton clusters | not set, `skew_t`, as before |
| binary, singleton clusters | **not set, normal reference** (finding 3) |

The bands form for regimen means and for blips (finding 4). The summary prints the df column and a note on
the t. The stored probe gives the documented numbers: 3,998 fits, 0.904 and 0.902 first-order, 0.912 and
0.912 corrected, 0.931 and 0.933 with the t.

## Check 4: the memory guard

No finding. `structural_fit` on the committed records returns every shipped `DRAW` and `BAND` constant,
margin 1.35, worker share 6.75 and factor 1.75. The records are 54 traced, 15 resident and 11 tree, as
stated. The multiplier draws run over the cluster scores (`multiplier.py:800`), and singleton clusters
give the row count.

## Check 5: mutations of the new code

| mutation | result |
| --- | --- |
| threshold 0.5 in place of 0.75 | killed (6) |
| no centering in `_deciding_groups` | killed (9) |
| t reference set on clustered fits | killed (1) |
| band term by rows | killed (2) |
| variance share without cluster sums | killed (1) |
| limiting cell from the first draw | killed (1) |
| **share a^2 in place of n a^2** | **survives** (finding 5) |
| **contrast always of level 1** | **survives** (finding 5) |

The two survivors were run against the leverage and memory modules only.

## Findings

### 1. minor: with one level named, noise can still drop the contrast's own coefficient

`structural.py:216`, `LimitingCell.affected`. When one group holds just over 0.75 by count, its realized
share of the modifier varies. Over 40 seeds of the outcome (`_cell_of`, in sample) the warning omits
`blip[A2:1:A1]` in 6 at 8 against 25 rows (share 0.32 to 0.84), 3 at 10 against 31 and 3 at 7 against 40.
In those cells the modifier rests entirely on the cell. This is the rest of finding 2 of review 1, down
from 13 of 20.

Smallest fix: say in the docs and in `variance_shares` that the shares are realized ones, so a coefficient of the
cell can fall below one half by chance. Counting all rows of the cell instead would also name the
regimen contrast that the present test spares.

### 2. minor: an exact 3 to 1 split is decided by rounding

`structural.py:3604`. Shares of exactly 0.75 occur at every 1:3 count, and in a balanced additive 2 x 2 design. At
10 against 30 rows the fit names one group. At 8 against 24, and at 24 against 8, it names both, and the
affected list changes with it. A different BLAS can change the text. A table of the same 8 and 24 counts
alone names one.

Smallest fix: `np.searchsorted(held, _DECIDING_SHARE - 1e-9)`, and "at least three quarters" in the
`decided_by` docstring and the docs page. Test 8 against 24 on a whole fit.

### 3. minor: a binary fit with singleton clusters keeps the normal reference

`structural.py:2868`. With `id=` unique per row the fit is independent (`n_clusters == n`), and a continuous
outcome reads the skew-t there. The binary one gets no flag and no clustered reference: on the 8-row
design the modifier's interval is (-0.063, 0.464), against (-0.134, 0.536) without `id=`. The docs say that
an independent binary outcome reads the t and that a clustered fit reads the clustered reference. Neither
is true here.

Smallest fix: set the flag when the number of distinct clusters equals `data.n` and `df is None`, and add this
case to the test. Otherwise state the exception on the docs page.

### 4. minor: near the floor the band is narrower than the pointwise intervals

`structural.py:2940` and `structural-dynamic-effects.md`, "The reference". The band keeps the normal critical value.
On a binary fit with 8 rare rows and no regimen, the 95% band half-widths are 0.301 and 0.301 for
the two thin blips, and the pointwise ones are 0.333 and 0.335. The summary says that the bands cover all rows at
once with 95% probability. The shortfall that motivated the t therefore remains in the band.
`band_reference="t"` gives 0.424. Continuous outcomes had this before the change (0.999 against 1.187), so
the change of default is a separate question.

Smallest fix: one sentence on the docs page: the default band keeps a normal reference, near the floor it can be
narrower than the pointwise intervals, and `band_reference="t"` widens it.

### 5. minor: no test sees the count factor or the level of the contrast in `_deciding_groups`

`tests/unit/test_structural_leverage.py:905`. The two survivors above. The tables 7/40 and 12/12 give the same
groups under a^2 as under n a^2, and every test node is binary. The test's name claims the
definition, but it checks only the selection.

Smallest fix: add to the same test `[[10, 28]]`, which must name both groups (0.737 by the definition, 0.887
under a^2), and `[[50, 40, 8]]` with level 2, which must name only `(0, 2)`.

### 6. nit: "from it" no longer has the right referent

`structural-dynamic-effects.md`, the paragraph after the `decided_by` one: the warning names "the cell and the
estimates that take more than half of their variance from it". They take it from the deciding rows, which
can lie in another cell. Fix: "from the deciding rows".

### 7. nit: with weights, n is the effective count

`structural.py:1091` ("by the counts alone") and the docs formula ("a group of n rows"). On a weighted fit n is
the Kish count. Fix: "by the effective counts".

### 8. nit: a stale description of what decides a thin contrast

`structural.py:216`: the comment says "past which" while the selection includes equality. Settle it with finding 2.

## Not checked

The evidence, provenance and documentation test modules did not finish in my 250-second limit, so they carry no
verdict from this review. The docs site was not built, the memory fits were not measured again, and the tutorial
was read and not executed.

## Remediation

| finding | fixed in | note |
| --- | --- | --- |
| 1 to 8 | `27ca206b` | finding 1 by stating that the shares are realized; no rejection |
