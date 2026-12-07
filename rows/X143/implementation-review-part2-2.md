# X143 part 2, implementation review 2 (branch claude/x143-part2, HEAD 958323b8, base c2677cb7)

Scope: the full diff c2677cb7..HEAD, with the focus on 7c7b1b15 (mixed-radix stratum codes) and
958323b8 (sampled constant-column flags). This review is read-only. Mutations ran on a `git archive HEAD`
copy under scratchpad/review/m_*. The ad-hoc script is scratchpad/review/adhoc2.py.

Targeted tests (test_balance_time_scale.py, test_balance_time_bands.py): 115 passed. With
test_balance_over_time.py added for the mutation runs: 151 passed.

## Findings

### 1. minor: `_balance_time_bands._constant_columns`: neither the sample's row mapping nor the CONSTANT_IN_STRATUM path has a test that reaches it

No test anywhere in tests/unit produces a covariate that is constant within a compared stratum. A grep
for CONSTANT_IN_STRATUM and for "constant in this stratum" finds nothing. The end-to-end frozen
oracles therefore never reach `eligible = not constant[column]` with a True flag. Mutations on HEAD:

- `probe = np.linspace(...)` without the `rows[...]` mapping. The sample then reads the first rows of
  the data instead of the stratum's rows. **This survives all 151 tests.** Concrete failing input:
  a column that is constant on `rows = np.arange(100, 200)` and varies on rows 0..99. The mutant flags
  it as not constant, so the covariate joins the bands with zero spread. The frozen code omits it
  with CONSTANT_IN_STRATUM.
- `constant[constant] = False`, which marks every column as varying. Only the new unit test
  `test_constant_columns_are_the_zero_range_columns` catches it. Every frozen comparison passes.
- `if False:` (trust the sample alone). Again only that unit test catches it.

The unit test passes `rows = np.arange(n)`, the identity, so the indirection `rows[idx]` that the
production call depends on (`chosen` is always a strict subset: one stratum, one finite mask) is never
exercised. The code is correct as written, but its subset behaviour rests on inspection alone.

Wanted:
- in the unit test, a `rows` that is a strict, non-contiguous subset, with one column constant on
  `rows` and varying outside them;
- an end-to-end witness in the frozen oracle. For example, a covariate that equals a function of an
  earlier treatment, so that it is constant within each history stratum, or a covariate that is
  constant on one stratum's finite rows. The new and frozen tables must then agree on the
  CONSTANT_IN_STRATUM omission.

### 2. minor: `balance_time._stratum_codes`: the overflow guard checks the product of spans but not each span

`spans = picked.max(axis=0) - low + 1` is int64 arithmetic. If one column ranges over 2**63 or more,
it wraps silently (numpy emits no warning for integer array overflow). The span then becomes
negative or zero, the float product is below 2**62, and the mixed-radix path runs on a garbage radix.
Distinct histories can then merge into one stratum. From scratchpad/review/adhoc2.py:

```
m = [[-2**62], [2**62], [0]]                    new [1 0 2]    np.unique(axis=0) [0 2 1]
m = [[int64.min, 0], [int64.max, 1], [0, 0], [0, 1]]
                                                 new [1 0 1 2]  np.unique(axis=0) [0 3 1 2]   (rows 0 and 2 merged)
```

The public API cannot reach this. The matrix is `codes`, which is `nan_to_num(data.treatment, -1)`
cast to int64, and after `refuse_continuous_nodes` those are level codes in -1..K-1. So the fallback
branch is dead in practice. Still, the comment and the commit message ("Keys that could overflow
int64 keep np.unique(axis=0)") overstate the guard.

Wanted: compute the spans in float, as `picked.max(axis=0).astype(float) - low.astype(float) + 1.0`,
and take the product from those. Then cast the spans to int64 only on the fast path. Alternatively,
state in the docstring that the codes are small level codes. Add the int64.min/max witness to
`test_stratum_codes_are_the_unique_rows_codes`.

### 3. nit: `_constant_columns` docstring precondition

"The columns are finite on rows, so a zero range means every value equals the first." The flags
equal `np.ptp(...) == 0` even without finiteness:
- NaN in the sample means not constant on both sides.
- NaN outside the sample ends in the full ptp, which gives NaN, and NaN == 0 is False.
- A column of all inf gives ptp(inf - inf) = NaN, so False on both sides.
- -0.0 and 0.0 compare equal, and the test pins that.

The precondition is harmless, but it reads as if the equivalence depends on it. Saying "and with
NaN or inf it falls back to ptp's answer" would be more accurate. `rows.size == 0` raises IndexError
at `sample[0]` where the old code raised ValueError in `np.ptp`. That cannot happen here
(`finite.sum() < 2` continues, as does `inside.size < 2`).

## Verified (no finding)

- **Mixed-radix order.** 3,000 random cases: n from 1 to 40, k from 1 to 5, values in -3..2 scaled by
  1, 7, 2**20 or 2**31, int64 and int32, C and F order, with random row masks. Plus a strided,
  reversed view (`big[::3, ::-2]`), a uint64 matrix near 2**63, and spans near 2**31 x 2**31. No
  mismatch with `np.unique(axis=0, return_inverse=True)`, and negative values give the signed
  lexicographic order. Intermediate keys stay below prod(spans) < 2**62, so `key * span + column`
  cannot overflow once the spans themselves are right (finding 2). The reversed-significance mutation
  is caught (2 failures). The `+ low[0]` mutation survives, but it is an equivalent mutant: it adds a
  constant to every key, so the order is unchanged.
- **Sampled constant flags.** The sample can only decide "varying", and that decision is exact: two
  finite values differ, so the range is above zero. Every "constant" candidate goes through the
  full, blocked `np.ptp == 0` as before. Replacing the sample with all-True candidates (`all_full`)
  is equivalent and passes. NaN, inf, -0.0 and a single row behave as described in finding 3. The
  test's `values[n-2, 2]` row is in fact skipped by linspace(0, 899, 64), so the test pins the full
  read.
- **Memory and speed.** `_stratum_codes` holds `picked`, `picked - low` (n x k int64) and the key.
  That is k columns of n, against np.unique's own sort copy, so no regression. `_constant_columns`
  gathers 64 x |positions| first, then only the undecided columns in blocks of `_GATHER_ELEMENTS`, so
  peak use is no greater than before.
- **Rules.** test_balance_time_scale.py imports no study code and is unlisted in tests/tiers.py, so
  it falls in the `every` tier, which is right for a library check. The suite runs in about 9 s. The
  three source modules are in tests/docs_map.py (lines 701 to 703). validation-methods.md has the new
  test row (line 316). The frozen copies sit under tests/unit/_balance_frozen with no test_ prefix,
  so they are not collected. The review 1 findings are remediated in 4ff088ff and earlier; this
  review did not re-audit them beyond the targeted run.

Verdict: APPROVE. No reachable input makes the output differ from c2677cb7. Findings 1 and 2 are a
test gap and a guard that cannot be reached; they are worth fixing before merge, but neither blocks it.

## Remediation (`590cdf76`)

| # | finding | change |
| --- | --- | --- |
| 1 | constant-in-stratum path untested | Witness column constant on one stratum's rows only (asserted to reach `eligible` False, compared frozen in every layout); unit test on a spread-out subset. The first-rows sample mutant now fails 37 tests. |
| 2 | span overflow per column | Spans and product in float before the int64 key; the two int64-extreme witnesses are in the test. A frozen-vs-new `longitudinal_exposures` test also fails when the key's significance is reversed. |
| 3 | docstring | `_constant_columns` no longer claims finite columns are needed. |
