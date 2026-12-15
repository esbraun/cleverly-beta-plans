# X143 part 3 plan: point `covariate_balance` at wide p (rev 5)

**Scope chokepoint** (`scope.md`): point `covariate_balance` makes three copies of X and runs four
masked moment passes per covariate. The audit measured it (X181 evidence, `audit-evidence-X181.md`)
at 11.7 s and +0.88 GB at 100k x 100 (under the 30 s / 1 GB plot thresholds), and 36.5 s and
+2.6 GB at 100k x 300 (above the memory threshold, so not a finding at the reference size, but
X143's to fix). On main `5535a74b` (after part 2's shared `null_form` work) it is 16.4 to 17.7 s
and +2,609 MB at 100k x 300 (L0, harness `point` law, binary outcome, about 1,090 table columns,
0.87 GB per copy): **3.0 copies of the table above the input.**

**The row's criterion** (one for every chokepoint, review 2): the audit's section 4 thresholds
(`external-review/library-audit-2026-12-06/README.md`, "peak memory above the input": more than 8
copies of the largest design, or more than 3 GB at R0, or a ladder extrapolation above 8 GB at
n = 1M, p = 100; and its time lines). Point balance on main breaks the third: 0.88 GB at
100k x 100, linear in n, reads about 8.8 GB at 1M x 100. One copy of the table (about 0.29 GB at
100k x 100) reads about 2.9 GB. The p = 300 cells below are the wide-p evidence the scope asks
for; one copy of the table is also the least any bitwise route holds (section 3), so the last
copy is the price of identical bits.

**Closes when:** section 5's gate passes: at 100k x 300, in a two-arm and a three-arm cell, the
call holds at most **1.25 copies** of the table above the input, its median time is no longer
than main's in the same cell, the 100k x 100 two-arm cell extrapolates to at most 8 GB at 1M,
and **every value is bitwise unchanged** (at the same BLAS thread setting; section 3). Rev 2 set
this mark, after review 1 showed a one-copy route (rev 3 added the 8 GB line). One head reading
at 100k x 300 (`d66d2c42`: 10.7 s, 1.06 copies) was taken while rev 4 was written and before it
was committed; rev 4 changed only the second memory reading, the three-arm construction and the
probe, not a threshold. **The gate passed** on `d66d2c42` (`evidence/part3/README.md`): 1.06 and
1.07 copies, 35% and 30% faster than main, every digest equal, 3.2 GB at 1M x 100. The head after
it (`58d1416c`) changes only tests, the docs row and a return annotation.

Code: cleverly-tmle branch `claude/x143-part3`. Prototype history: `93ed4090` (items 1-3 below)
measured 12.1 s and +1,746 MB (2.0 copies) once, which is why rev 1 called two copies the floor;
`16289576` adds item 5; `972f31a5` adds items 6 and 8 and the clip check first; `cb1dea1f` adds
item 7; `d66d2c42` (rev 4) puts the means-only raise after the means, as main warns first, and adds
the tests of section 4. Every one gives the same tables, bit for bit, as main: 16 of 16 fits in
`p3proto/digest.py` (ATE/ATT/ATC, two and three arms, data weights, a categorical covariate,
clusters, with and without bands), 45 of 45 cells in review 3's `oracle3.py`, and the oracle
module of section 4 (16 fits by three calls, 48 cells).

"Copies" here are copies of the table (recorded rows x table columns x 8 bytes, 0.87 GB at
100k x 300) above the RSS before the call. X177 read main at "about 2.1 copies of the 842 MB
design" at p = 300 against a later, higher baseline (the plan-stage RSS, which already holds
transients of the fit); the two readings are not on one yardstick, and this plan uses its own,
on both commits.

## 1. Where the copies and the time are (main, 100k x 300, cProfile 17.1 s)

| part | s | copies |
| --- | ---: | --- |
| per-covariate loop: four boolean-mask gathers and `_weighted_moments` per covariate and contrast, plus one per arm for the spreads | 9.4 (own time) + 1.1 | small per column |
| `_table_columns`: `_covariate_columns` stacks the columns, then stacks them again with the declared functions; then `matrix[recorded]` | 1.3 | 1 kept, up to 2 transient |
| `layout`: centres a copy of the matrix | 0.3 | 1 |
| `null_form` and `smd` (part 2's chunked code) | 5.2 | `_moments`' deviation, 1 transient |

## 2. Changes

1. **One table copy.** `_table_source` lists the table's columns read in place (a categorical
   covariate's restored reference level computed as today, on all rows) and `_fill_table` writes
   them on the recorded rows into one C-ordered array; the covariate path calls the two (it keeps
   the source for the refill), the representer path calls `_table_columns`, which wraps them.
   `_covariate_columns` keeps its signature for `_declared_columns` and an existing test.
2. **Group moments in blocks.** For each arm (the spreads) and each contrast's inside and outside
   rows, plain and weighted, `_group_moments(matrix, rows, weights)` gathers the rows of
   `max(1, 2^18 // rows)` columns at a time into an F-ordered block (`np.take(..., out=)`) and
   reduces it with `_block_moments`, part 2's F-ordered twin of `_weighted_moments` (moved into
   `balance.py`; `balance_time` imports it). An F-ordered block's `axis=0` sums are the 1-D sums of
   each column, and every product is the same elementwise product, so each mean and variance is
   bitwise today's. The row order inside a group is ascending, as the boolean mask gave. Degenerate
   cases behave as today: a zero total raises `ZeroDivisionError` at the same expression; a
   nonpositive spread gives NaN variances; NaN propagates per column.
3. **Moments before the layout; the layout centres the table in place.** The moments are read
   from the uncentred table first, then `layout(..., owned=True)` centres the same array in place
   (`owned` exists since part 2) and the function drops its own reference. The centred values are
   `matrix - centre` either way. `refill` survives a `replace` of the layout; no code replaces a
   point layout's matrix, and the field's docstring says a `replace` that swaps the matrix must
   drop or replace the `refill` too.
4. Row construction reads the precomputed means; the row values, order and SMD formulas are
   today's. `smd`'s refusal of a zero or unbounded probability (`check_clipped`) runs before the
   moment pass, so the first error a bad call raises is today's.
5. **One copy through the spread pass.** `BalanceLayout` gains `refill`, a callable that writes
   the centred table again into a given array from the data's columns, by the same operations
   that built it (`_fill_table`, then `out -= centre`, with the `centre` the layout used). With a
   `refill`, `_moments` squares each arm's deviations in the layout's own array (`np.subtract` and
   `np.square` with `out=`: the same elementwise steps as `matrix - mean`), runs the same
   whole-matrix product, and then refills it (in a `finally`). No second `(n, p)` array is held.
   The refill's centre is the one `layout` subtracted (stored on the layout as `centre`). The
   over-time layouts and the studies' direct `layout` calls pass no `refill` and keep today's path.
6. **Each arm's spread moments once per call.** An arm's spread moments read the treatment, the
   base weights and the table only, so `null_form`, `design_form` and `influence` keep them per
   call (`spreads`) and every later contrast reuses the same values: one refill per spread arm,
   not one per arm and contrast. Per `covariate_balance` call: 2 for a binary ATE, 1 for a
   binary ATT or ATC, 3 for a three-arm ATE (main's pattern was 9), 2 for a three-arm ATT (each
   contrast spreads over its own focal arm and the reference), 1 for a three-arm ATC, 2 for a
   replicate design.
7. **No repeated group passes.** A contrast's plain moments on one arm's rows are that arm's
   (already read for the spreads); where only means are read (the weighted groups, the plain
   rest of a multi-arm contrast, the representer path), the pass forms means only. A zero weight
   total warns on the mean and then raises `ZeroDivisionError` at the spread's division, in that
   order as the per-column call did, so under `error::RuntimeWarning` both raise the warning. Main
   warned once and then raised at the first column; the head warns once per block and then
   raises. More generally the moments now run before `layout` and `smd`, so a call that warns
   (an overflow, a zero-weight arm) may give its warnings in another order, another count (fewer
   in the cases tried) and with numpy's text for another expression ("overflow encountered in
   reduce" rather than "in matmul"). Values and exception types are unchanged. One kind of call
   no longer warns: main formed the weighted groups' variances and discarded them, and on a
   covariate near 1e153 that variance alone can overflow (7 of 200 scales in implementation
   review 2's sweep); the head forms means only, so that call returns the same table without a
   warning, and under `error::RuntimeWarning` returns it rather than raising. The warnings'
   order, count and text are not part of the contract. Through
   `covariate_balance` the means-only raise is reachable only by representer weights that sum to
   exactly zero; an empty arm raises earlier, in the arm pass, where main raised.
8. **The representer (direct Riesz) path** uses `_group_moments` too: the same bitwise lever.

## 3. The floor, and what "bitwise" means here

The one copy left is the centred table that `smd` and `null_form` read. Item 5 removes the
transient deviation without changing a bit: the product reads an array of the same shape, order
and values as before. A column-blocked product would not (rev 1's `gemv.py`): with one OpenBLAS
thread, aligned blocks of width 4 or more match the whole product, but widths 1, 2, 3 and 5 do
not, and with several threads OpenBLAS splits the output across threads in a way no block call
reproduces. So main's own values already depend on the BLAS thread count; "bitwise" in this plan
means bitwise at the same thread setting, which is how the oracle and the gate compare.

## 4. Tests

- **Oracle** (`tests/unit/test_balance_point_scale.py`): a new frozen folder,
  `tests/unit/_balance_frozen_point/`, holds `balance.py` and `_balance_bands.py` copied whole
  from main `5535a74b`, imports rewritten to each other (`balance.py` imports `balance_time` only
  for a fit over time, which the oracle does not reach) (part 2's
  `_balance_frozen/` is the pre-part-2 copy and cannot serve: it lacks `BandDesign` and the
  `design=` argument). Bitwise comparison (floats as bytes, NaN equal) of the whole
  `CovariateBalance` (rows, bands, notes) between the new and frozen `covariate_balance` on fitted
  point results: ATE, ATT, ATC; two and three arms; data weights (a two-arm ATT and a three-arm
  ATE fitted with `weights=`, besides the replicate and case-control designs' own weights); a categorical covariate with a
  restored level; declared functions; a cluster column; missing treatment rows (`recorded` not
  all True); the direct (representer) path; `draws=0` and default draws. Sizes include fits above
  8,192 rows (numpy's reduction buffer), and `_GROUP_ELEMENTS` is shrunk in one run so every group
  splits into several blocks with a short last one.
- **Witnesses**, compared with the frozen copy: a constant covariate (zero spread), a group with
  one row (nonpositive spread), zero weights on one arm (both copies raise `ZeroDivisionError`),
  and a direct `_group_moments` test with NaN and inf columns. Under warnings as errors a zero
  total raises the same `RuntimeWarning` in the full pass, the means-only pass and the frozen
  per-column call. `result.data.covariates` is
  byte-identical before and after a call (the in-place centring and the refill never touch it),
  and a second call returns the same table.
- **Refill**: after `null_form`, `lay.matrix` is byte-identical to a freshly built centred
  table; an exception raised inside the product still leaves it refilled.
- **Clip check first** (`test_the_clip_check_runs_before_the_moments`): the clip check runs
  before any moment pass, so where a bad score and an empty arm meet the first error is main's.
- **Refill after an error**: `np.square` is made to fail after the in-place subtract has written
  the table; the test asserts the error and the table's bytes, and fails when the `finally` is
  removed (checked on a scratch copy).
- **Refill count** (`test_spreads_are_computed_once_per_arm`): the refills in one whole call
  equal item 6's counts on a binary ATE, ATT and ATC, a three-arm ATE, ATT and ATC, and the
  replicate design. A cache that recomputed a spread would move no value, so this count is item
  6's only witness.
- Declared functions need no input witness of their own: their values are fresh arrays held in
  the refill's source and never centred in place, and the oracle's `functions=` calls cover
  their table values.
- **Mutation controls**, each through a patched twin that runs (not a refused input): a C-ordered
  block reduction in `_group_moments` (row-by-row sums), the group rows in a permuted order, the
  moments read after the centring, a refill that skips `- centre`. Each must fail the oracle.
- **Guards**: `_group_moments` equals `_weighted_moments` per column for random row subsets up to
  20,000 rows, widths 1 to 300; `_table_columns` equals the old stack-and-index.
- The longitudinal oracle (`test_balance_time_scale.py`) keeps passing with `_block_moments` moved.
- The missing-treatment refill branch (`recorded` not all True) cannot carry bands in a fitted
  result (a missing treatment needs `cross_fit=False`, and in-sample fits get no bands), so a
  direct test drives `_refill` with a partial `rows` and compares with a fresh build.
- The new module imports no study code, so it is not listed in `tests/tiers.py`'s `ONCE` and runs
  on every interpreter, as `test_balance_time_scale.py` does. It takes about 15 s serially here,
  most of it the fits above 8,192 rows; it has no xdist group, and each test stays far under
  `tests/ci-budget.json`'s per-test `unit_seconds` cap; `balance.py` stays in its `tests/docs_map.py` area; the PR runs
  `tests.docs_impact` and `nox -s docs`.

## 5. Measurement (the gate, fixed before any head is measured against it)

The probe is `rows/X143/evidence/part3/p3_gate.py`, the X181 `balance_split` block's fit and
measurement split in two. `fit` fits the harness `point` law (binary outcome, L0 learners,
`random_state=0`) once per cell and pickles the result; the fit runs no code this part changes,
so one pickle serves both commits. `call` loads a pickle in a fresh process and makes one default
`covariate_balance` call. Cells, at n = 100k: p = 300 two-arm (binary ATE), p = 300 three-arm
(ATE; `data.make("point", ..., treatment="multi")`, arms 0, 1, 2), and p = 100 two-arm. Main
`5535a74b` and the head, both pinned detached checkouts, interleaved, five repeats each, default
threads, medians, nothing else running. Each call is timed cold in its fresh process, on both
commits alike; the audit's protocol asks for warm medians at fixed threads, which matters for an
absolute time but not for head against main, and the memory readings do not depend on the BLAS
thread count (the table and its blocks are the same arrays at any setting). The p = 100 cell is
the audit's 100k x 100 reference cell. The digest is a sha256 over every field of the returned
table (rows, bands, notes and the scalar fields), floats as their bytes.

Two memory readings per call: the RSS peak above the pre-call RSS from a psutil sampler (0.05 s),
and the kernel's high-water mark: `5` is written to `/proc/self/clear_refs` just before the call,
which resets `VmHWM` to the current RSS, and `VmHWM` minus the pre-call RSS is read after it. The
reset keeps the load's (or a fit's) own peak out of the reading, which `ru_maxrss` cannot.
A table copy is n x (table rows / contrasts) x 8 bytes.

Pass, per p = 300 cell: the head's median psutil peak is at most 1.25 table copies, and its
median `VmHWM` reading agrees with it within 0.1 copies; its median time is at most main's median;
the digests agree between the commits in every run. The p = 100 two-arm cell: ten times the
head's median peak is at most 8 GB, a one-point linear extrapolation (the table is n x p; with
about 3.6 GB at 1.25 copies against 8 GB, the margin is wide). The 1M x 300 figure (about 10.9 GB
at 1.25 copies) is written once and not judged: the line is at p = 100. A miss is reported and
fixed before the PR, not re-read under a new rule.

## 6. Studies

Point `covariate_balance` is called by `tests/studies/inverse_weight_calibration.py` (and
`null_form` directly), `inverse_weight_calibration_pilot.py`, `inverse_weight_calibration_designs_pilot.py`
(with `functions=`), `_inverse_weight_laws.py`, `_families.py`, `_families_pilot.py` and the
tutorial notebooks that print a balance table. Every value is bitwise unchanged at the same thread
setting, so "study moved: none", citing the oracle.

## 6b. Risks

- **Reduction order.** If a numpy version changes how an `axis=0` sum of an F-ordered block is
  ordered, the oracle fails on CI; a float-order contract would then need its own plan, as in
  part 2.
- **Refill cost.** One fill per arm per `null_form` call, about 0.8 s each at 100k x 300; the
  gate's three-arm cell measures it.

## 7. The rest of the scope, against the row's criterion

| chokepoint (scaling review) | evidence | disposition |
| --- | --- | --- |
| C1 benchmark covariates, separation LP | X175-F2 | fixed, part 1 (#1048) |
| C3 continuous `marginal_bounds` quantile LP | X176-F2 | fixed, part 1 (#1048) |
| C10 balance over time | X181-F4 | fixed, part 2 (#1068) |
| C5 point `covariate_balance` | X181, X177; main 8.8 GB at 1M x 100 | this part |
| C2 `omitted_confounding(nu2_estimator="plugin")` | X175 at 100k x 100: 1.64 GB, 3-3.4 copies, so about 16 GB at 1M x 100, over 8 GB. Here on main `5535a74b` at 100k x 300 (default threads, LogisticRegression treatment model as X175, `evidence/part3/plugin300.out`): 7.0-8.7 s, +3.1 GB, 3.6 copies | **part 4**: its own plan |
| C6 `refute()` noise and subset draws | X172: at most 3.24 designs (0.92 GB) at R0, 5.8 GB at 1M x 100; X173 and X174 the same battery's other tests, all under the lines | no change: passes the criterion. At 1M x 500 a noise draw's hstack is one extra design (about 4 GB) on top of the refit's own, a cost of the refit design, not a multiple |
| C7 `sample_limit` duplicate check | X172: 0.68 designs at R0 with 20k sampled units | no change: passes |
| C9 plasmode | X173: 2.37 designs at R0, about 5.7 GB at 1M | no change: passes |
| C11 pre-treatment negative-control checks | not measured by any audit | **part 5 cell**, rule below |
| C12 policy refuters rebuild a frame per draw | not measured by any audit | **part 5 cells**, rule below |
| C13 `learners()` refit multipliers | X179-F1 (major, open): on a point MTP, `result.diagnostics.learners()` refits its swap set with the default Super Learner, about 365-650 times the fit's cost, which breaks the criterion's per-refit line and its usability rule | not fixed in X143: X179's fix-table entry (TRACKER row 9u, owner X179; no `rows/X179/fixes/F1/` folder or `audit-evidence-X179.md` exists yet) owns it under the audit's README section 6. X143 does not close this chokepoint as passing; it records it as open under X179-F1 |
| C14 `plotting.balance` height | X181: readability only, `page=` caps it | no change (display) |
| `tipping_gamma` | X176-F4 | X176's (fixed there) |

**Part 5 cells (C11, C12), fixed now.** All on the harness `point` law at R0 (100k x 100, L0,
4 cores) and at 30k x 100 for the ladder, three warm repeats. Memory for every cell: peak above
the input at most 8 designs and 3 GB, and the 30k-100k ladder extrapolated to 1M at most 8 GB.

- **C11.** `result.refute(tests=("negative_control_outcome",), negative_control_outcome=W,
  negative_control_kind="pre_treatment")` on the binary ATE fit, with `W` a pre-treatment
  variable the law draws from the covariates plus noise. It is not in the default battery, so
  the call names it. The pre-treatment kind runs `_refuse_negative_control_design`, whose checks
  (`_matching_column` and `_control_residual_reason`: two two-fold `LinearRegression` fits on
  `matrix[rows]`) run twice, once in the capability read and once in the call: the scaling
  review's C11. The test then refits the estimator on the control. The two are timed apart: the
  checks (the call's time less the control refit, read with a timer around the refit; this
  also counts the call's other work, which is conservative against the line) by the
  audit's diagnostic line, at most max(60 s, 0.5 x the fit's wall time); the control refit by
  the per-refit line, at most 1.3x the fit. The longitudinal `future_treatment` check reads the
  same helpers on a node history; it is a longitudinal route, recorded and not run here.
- **C12.** The five sites the scaling review names have moved, and most now build their frame
  lazily (`interventions.policy.lazy_frame`). On main `5535a74b` they are, with the public call
  that reaches each, all on one point modified-treatment-policy fit (a continuous dose, two
  `Shift` policies, L0 learners):
  - `_policy_laws` (`validation/refute.py:3565`, reached through
    `_validate_generated_eligibility`, line 3424, twice per call): `result.refute(tests=
    ("dummy_outcome", "simulated_outcome"))`.
  - `_band_extremes_check` (`refute.py:5925`, through `_band_placebo_states`, line 5845) and the
    placebo band's builders (`validation/_band_placebo.py:415`, `455`, `540`, through
    `placebo_bands`, line 830): `result.refute(tests=("placebo",))` on the same fit with the
    support band its `Shift` declares.
  - `_validate_continuous_policy_state` (`sensitivity/_simulated_confounding_request.py:871`, the
    frame at line 968, through `_validated_parameter`, run only for an `ey_policy` or
    `ate_policy` key): `simulated_confounding(result, ...)` on the fit's `ate_policy` key (the
    first policy against the second), with its default scenarios.

  Three cells, one per call. Before timing, a counting probe confirms each call reaches its
  sites; a site a call does not reach gets its own call, named in part 5's plan before it runs.
  Every one refits, so each is judged by the per-refit line (at most 1.3x the fit per refit),
  plus the memory lines above.

A miss is fixed in this row.

The row closes when parts 3 and 4 merge and the part 5 cells pass (or their fixes merge here).
C13 stays open under X179-F1 (TRACKER row 9u, owner X179): X143 records it, and does not report
it as passing.
