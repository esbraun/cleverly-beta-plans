# Review of `55b7fe9e` against `91437cd3`

## Verdict

**Major finding — A tied pivot can restore an interval that should be withheld.**

The new `_basis_rows` resolves ties in original row order. Pivoted QR can resolve them differently after row swaps. Because `_row_support` discards small coordinates before calculating loadings, this can change which observations contribute to a coefficient.

`rare.py` reproduces a full-rank, well-conditioned example through a fitted longitudinal estimator.

| Result | Parent | New |
|---|---:|---:|
| First coefficient | 5.025851 | 5.025851 |
| Contributing regimen rows | 600 | 555 |
| Confidence interval | Withheld | [4.689625, 5.361250] |

The independently calculated relative loading of the 45 excluded rows is **4.53e-9**, above the applicable 1e-9 cutoff. The parent is correct in this example.

**Minor finding — The changed tests do not protect the memory optimization.**

`tests.py mutation` restores the wide pivoted QR inside the helper while retaining its input checks. Both changed tests pass.

## 1. Refusal of fewer rows than terms

The refusal is equivalent through `_row_support`.

The parent attempts to invert a nonsquare selection when there are fewer live rows than terms. The new helper raises earlier. Both return group `-1`, empty support and every term unresolved.

`probe.py` and `limits.py` produced the following results.

| Case | Parent and new |
|---|---|
| Zero rows, positive term count | All terms unresolved |
| One live row, two terms | Both unresolved |
| One nonzero row, one term | Resolved |
| Zero terms | Empty support and unresolved arrays |
| Repeated rows with full column rank | Resolved |
| Identical columns | Unresolved |
| Entirely zero column | Unresolved |
| Too few rows after excluding zero weights or mass | Unresolved |

Rank below the row count is acceptable when there is full column rank.

The private helper alone is an unreliable rank test. For three identical floating-point rows `[1, 1]`, it can return `[0, 0]` because of residual roundoff. The subsequent inversion catches this. Direct integer input can also fail during subtraction, but `_row_support` converts the design to floating point first.

## 2. Nearly dependent columns

**Yes, the answers can differ.**

`probe.py` sweeps column differences from 1e-6 through 1e-15, including intercepts, indicators, integer-valued predictors, scale factors from 1e-80 to 1e80, tied rows and excluded observations.

Among 989 compared random designs:

| Difference | Count |
|---|---:|
| Pivot sequence | 368 |
| Partition | 9 |
| Loading mask | 23 |
| Unresolved mask | 0 |
| Any returned result | 24 |

The categories overlap. Partition labels were normalized before comparison.

Constructed examples also produced different partitions at column differences of 1e-6, 1e-8, 1e-10 and 1e-11.

The scripts exercise both sides of the coordinate, inverse and loading thresholds, the condition-dependent tolerance crossover, the effective refusal boundary, and zero versus positive weights, mass and slope.

The ordinary threshold tests agreed between implementations. The differences arise when the selected basis changes or floating-point evaluation crosses a boundary.

## 3. Consequences of different basis rows

### Partition, loading and unresolved terms

`bridge.py` uses this six-row design, with \(d=7.5\times10^{-10}\).

```text
1   0   0   0
1   d   0   0
1  -d   0   0
0   1   0   0
0   0   1   1
0   0   1  -1
```

| Result | Parent | New |
|---|---|---|
| Selected rows, zero-based | `[4,5,2,3]` | `[4,5,0,3]` |
| Independent blocks | 3 | 4 |
| First coefficient reads fourth row | Yes | No |
| Unresolved terms with zero slope | 2 | 0 |

An extreme pivot leaves a coordinate of \(2d\), above tolerance. The center pivot leaves two coordinates of magnitude \(d\), below tolerance.

One of 24 loading flags changes. With equal weights the opposite offsets cancel exactly, so the new exclusion is correct here.

With zero slope, the split also bypasses the slope check for singleton blocks, changing two unresolved flags.

### Withheld intervals

`interval.py` demonstrates that swapping the first two observations reverses which implementation withholds the first coefficient’s interval.

The independent relative loading is 3.71e-10, below tolerance. Supplying the interval `[4.588948, 5.447300]` agrees with the loading rule.

`rare.py` changes the frequency of the affected group. The relative loading rises to **4.53e-9**, calculated independently using the design pseudoinverse. The new implementation excludes those observations and consequently misses the constant treated followers. It supplies an interval that the parent correctly withholds.

Both implementations exhibit order sensitivity. The commit changes which inputs encounter that existing weakness.

**Recommendation:** Check marginal loadings against the original, unthresholded design before excluding observations. Add regression tests covering both row orders and the resulting interval decisions.

## 4. Condition number and its limit

The triangle gives the same mathematical quantity.

For a thin QR factorization \(A=QR\), the columns of \(Q\) are orthonormal. Therefore

\[
A^\mathsf{T}A=R^\mathsf{T}R,
\qquad
\kappa_2(A)=\kappa_2(R).
\]

The tolerance remains

\[
\max(10^{-9},100\epsilon\kappa_2(A)).
\]

It starts growing at a condition number of approximately 45,036. At approximately \(4.504\times10^{13}\), it reaches one and eliminates every coordinate. This remains separate from the Gram-matrix condition limit used in fitting.

Floating-point results can nevertheless cross that boundary.

`triangle.py` reproduces a case with identical pivots `[2,0,1,3]`.

| Calculation | Condition number |
|---|---:|
| Parent, direct SVD | 4.50014e13 |
| New, triangular factor | 4.50687e13 |
| Independent 70-digit calculation | 4.51130e13 |

The parent resolves all four terms. The new implementation refuses all four. The higher-precision calculation supports the new refusal.

This is a numerical boundary effect. The mathematical meaning of the limit is unchanged.

## 5. Tests and memory

### Tests

| Script invocation | Result |
|---|---|
| `tests.py head` | 155 passed |
| `tests.py parent` | Both changed tests failed |
| `tests.py mutation` | Both changed tests passed |

The parent failures are caused by the missing `_basis_rows` helper. The mutation demonstrates that the tests do not establish that the expensive QR allocation has been removed.

### Memory

`memory.py` measured peak traced allocations, excluding preallocated inputs, for five-column designs on SciPy 1.18.1.

All measurements are decimal MB.

| Rows | Parent QR | New helper | Triangle and condition | Parent full routine | New full routine |
|---:|---:|---:|---:|---:|---:|
| 10,000 | 0.441 | 0.643 | 0.803 | 2.049 | 2.050 |
| 40,000 | 1.761 | 2.563 | 3.203 | 8.169 | 8.170 |
| 80,000 | 3.521 | 5.123 | 6.403 | 16.329 | 16.330 |

The helper uses one design copy plus row-length temporary vectors. The full routine still allocates several design-sized arrays.

Memory grows linearly with the number of rows at fixed width. The wide pivoted QR call is gone. On the installed SciPy version, there is no measurable full-routine memory saving.

## What I could not check

- SciPy before 1.18 was unavailable. I could not reproduce the reported 154 MB allocation or measure the saving on those versions.
- Traced allocations do not establish total process memory usage.
- I did not isolate a fitted example with a nonzero maximum loading below the `1e-300` numerical floor.
- The absent large study artifacts were not exercised.

`base.py` verified the checkout import and loaded the parent implementation directly from Git. All comparison scripts and `report.md` are saved in `scratch`. Numerical execution used one thread. No library files were changed.
