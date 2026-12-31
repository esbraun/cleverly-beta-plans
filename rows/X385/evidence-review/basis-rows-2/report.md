# Review of 8faa25f6

## Verdict

**Two major findings and two minor findings.** The repair fixes both original examples. It can still show an interval that should be withheld, and it introduces a case where an exactly zero loading withholds an interval.

### Major — Removing small coordinates before solving still changes inference

`fitcheck.py` uses the original fitted example with an independent pair of rows changed to `[0,0,1,1]` and `[0,0,1,1-gap]`. The pair raises the whole design's rounding cutoff even though it cannot affect the first coefficient. Both examples have full rank, Gram condition below 5.5e8 and a loading cutoff of 1e-9.

| Case | True relative loading | Current first interval | Correcting only the affected flags |
|---|---:|---|---|
| Rare, d = 2e-10, gap = 0.0006 | 1.209e-9 | [4.689625, 5.361250] | Withheld |
| Balanced, d = 3e-10, gap = 0.0007 | Exactly zero | Withheld | [4.686393, 5.359605] |

In the rare case the rounding cutoff is 5.20e-10. Even the coordinate of size 2d disappears. The routine misses 45 rows with constant treated outcomes. Both 91437cd3 and the repair get this case wrong.

In the balanced case 277 positive and 277 negative offsets cancel exactly. The rounding cutoff of 4.40e-10 erases d but retains 2d. The routine reads all 46 rows it should exclude. **91437cd3 correctly excludes them.** An unbalanced variant also fails, with a true relative loading of 7.33e-11.

The reference uses the original two-column cross-product at 70-digit precision. The fitted controls change only the first coefficient's support on the disputed rows. The estimates stay fixed.

### Major — Swapping columns changes whether an interval is supplied

In `orders.py`, swapping the first two terms changes four predictor groups into three. The first estimate stays at 5.025861 and the same 555 and 600 rows contribute in the two regimens. The interval changes from withheld to **[4.689639, 5.361259]**.

The lexicographic tie breaker selects the center in one order and an extreme in the other. The largest offset changes from about 7.5e-10 to 1.5e-9 in basis coordinates. Merging the groups hides a constant subset among varying outcomes.

This happens well away from equality at the cutoff. The basis rule gives no column-independent way to choose between those partitions.

### Minor — Rounding at the cutoff can change an interval

`orders.py` permutes the same fitted data. The high-precision ratio is 9.99999999999999947e-10, just below the cutoff.

One order gives [4.689625, 5.361250]. Another reads 45 extra rows and withholds it. This is a last-place rounding effect, distinct from the exact cancellation failure.

### Minor — Ties break the one-copy memory claim

`memory.py` measures the following additional peak traced allocations.

| Design | Design size | New helper peak |
|---|---:|---:|
| Random, 80,000 × 5 | 3.20 MB | 5.12 MB |
| Repeated identity, 8,192 × 16 | 1.05 MB | 2.48 MB |
| Repeated identity, 16,384 × 32 | 4.19 MB | 9.14 MB |

With every row tied, `a[tied]` copies the full design while `left` is live.

The full routine peaks at 16.33 MB in both versions for the random five-column example. Growth remains linear at fixed width.

## 1. Original examples

**Both now give the correct answer in every order tested.**

| Script | Relative loading | Regimen rows read | First interval |
|---|---:|---:|---|
| `rare.py` | 4.533e-9 | 600 | Withheld |
| `interval.py` | 3.713e-10 | 299 | [4.588948, 5.447300] |

`fitcheck.py` found identical partitions, support and refusal flags in all 720 orders of the six contiguous row types plus 200 random interleavings per example.

The exact ratios are order independent. I did not enumerate every interleaving.

## 2. Independence of order and units

**No.** `audit.py` repeated the earlier 989-design sweep with one random row permutation, one column permutation and one rescaling per design.

| Transformation | Designs with changed answers |
|---|---:|
| Row permutation | 0 |
| Column permutation | 2 |
| Column rescaling | 4 |

The constructed examples establish failures in all three categories.

`detail.py` shows a change from three groups to two when multiplying one column by 1e6 makes adjacent floating-point values equal. Scaling by 1e-6 keeps three.

`orders.py` shows a separate unit-dependent split where all three high-precision coordinate ratios exceed 1e-9.

## 3. Weak links and false positives

The new rule works substantially better on the original type of weak link. It still fails when the condition-dependent rounding cutoff removes coordinates needed for the loading calculation.

The balanced example in `fitcheck.py` establishes the opposite fault requested in the review. A mathematically zero loading causes an interval to be withheld solely because the numerical simplification destroys cancellation.

For ordinary designs, I found no differences from 91437cd3 or under the transformations in 500 trials in `audit.py` or 400 additional two-stratum trials in `blocks.py`.

These covered dummies, interactions, cubic splines, nearly equal columns and dense random designs. The two-stratum trials kept the expected groups. I found no spurious join there.

## 4. Differences from 91437cd3

Counts depend on the design family.

| Design family | Compared | Different answers |
|---|---:|---:|
| Constructed weak links | 576 | 249 |
| Earlier nearly dependent sweep | 989 | 42 |
| Ordinary designs | 500 | 0 |
| Additional two-stratum designs | 400 | 0 |

### Constructed weak links

`detail.py` found 249 differing loading masks. **The repair matched the independent calculation in all 249.** Partitions agreed.

### Nearly dependent designs

Among the 989 earlier designs, 42 answers differed from 91437cd3.

| Difference | Count |
|---|---:|
| Partition | 12 |
| Loading mask | 41 |
| Unresolved mask | 0 |
| Any returned result | 42 |

The categories overlap. Two disagreements used perturbations of 1e-12 and 40 used 1e-13.

Of 245 disputed loading flags, 146 favored the repair and 99 favored 91437cd3.

| High-precision verdict on disputed loading flags | Designs |
|---|---:|
| Repair correct throughout | 11 |
| 91437cd3 correct throughout | 6 |
| Each correct on some flags | 24 |

For the 12 partition disagreements, evaluating the current tie and coordinate rules at high precision favored the repair in ten and the older version in two.

Combining that rule with direct loadings, six of the 42 complete answers matched only the repair, three only the older version and 33 neither.

`audit.py` and `detail.py` use 85-digit arithmetic on the supplied floating-point inputs, a Jacobi calculation of the condition number and direct unthresholded least-squares loadings.

The partition comparison tests the stated rule. It does not establish a unique statistical partition at such extreme condition numbers.

## 5. Refusal and memory

### Fewer rows than terms

**Unchanged.** All three versions refused all 144 short designs in `detail.py`, including exclusions by weight, mass and zero rows.

They returned group −1, empty support and every term unresolved.

### Unresolved terms

Unresolved terms still withhold inference, but which terms become unresolved can change.

For rows `[1,0], [1,5e-10], [0,1]` and a zero or NaN final slope, `detail.py` gives the following results.

| Version | Unresolved terms |
|---|---:|
| 91437cd3 | 0 |
| 55b7fe9e | 0 |
| 8faa25f6 | 2 |

The repair refuses both because the loading calculation joins the blocks.

`triangle.py` also reproduces a condition boundary where the 70-digit result supports refusal by the repair.

### Memory

The helper's one-copy claim fails on tied rows, as demonstrated above. The wide pivoted QR remains absent.

## 6. Regression test

`runchecks.py` ran the current test file and substituted each older implementation in memory for the new test.

| Version | Result |
|---|---|
| 8faa25f6 | 157 passed |
| 55b7fe9e | Both new cases failed |
| 91437cd3 | Both new cases failed |

Both older versions failed the loading assertions in `test_weak_link_order`. The failures establish that the test exercises the repaired behavior.

## What I could not check

- SciPy before 1.18 was unavailable, so I could not measure the earlier wide QR workspace there.
- Traced allocations exclude preallocated inputs and do not measure total process memory.
- Every possible interleaving of the 1,200 original design rows was infeasible to enumerate.
- The absent large study artifacts were not exercised.

## Recommendation

Keep the original design available for checking marginal loadings before excluding or adding rows. Add regression tests for both fitted failures, column permutations and peak allocation with tied rows.

A tie breaker based on column position cannot guarantee the same interval after terms are reordered.

The review scripts, outputs and `report.md` are saved in `scratch`. The library and earlier review were left unchanged.
