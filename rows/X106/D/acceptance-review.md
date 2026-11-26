# X106 part D: acceptance and implementation review

Reviewer: independent acceptance reviewer, 2026-11-25. Inputs: [comparison plan rev 3](comparison-plan.md),
parent plan section 2.2, [design review 1](design-review.md) and [design review 2](design-review-2.md),
the packet [`evidence/2026-11-25-accept/`](evidence/2026-11-25-accept/), and the candidate
`claude/x106-part-d` at `d0710026` (worktree `/home/user/x106-d-impl`) against main `6e5779da`
(`/home/user/x106-d-base`). Merge base of the candidate is `6e5779da`; both worktrees are clean now.

## Verdict: ACCEPT WITH FIXES

The code is correct where it matters most. The tiled node pass, the per-fold node predictions,
the one-row constant design and the liblinear CSR route all give the baseline's bytes. I checked
this independently, beyond the packet's digests: a fresh-process fit on both arms with 7 strata,
observation weights, a binomial GLM outcome (logistic fluctuation), n = 5,003 (not a multiple of
64), at `n_jobs` 1 and 2, cross-fitted and in sample, hashed psi, SE, every influence curve,
`quadrature_shift`, `repr(pair_support)` and `repr(band)`. Both arms gave `5579bb9714b2fe8f`.
Every claim cell passes its plan-2.2 statistic. `size.py` computes the plan's formula correctly,
and the identity claim holds in every jsonl record.

The fixes below concern the evidence and the witnesses, not the numbers. J1 was never evaluated
as a paired claim, and the README misreports the "children" RSS. Several planned witnesses are
missing or vacuous: the D3 default-rule sweep, W5, W9 and the CI memory guard. The sparse
route's density guard counts about half of what the build holds. The candidate also holds every
cell's per-row arrays at once, which uses more memory than the baseline on requests with many
cells.

Targeted tests run in the candidate (one thread variables unset, `-n 4`):
`test_dose_response_tiles.py`, `test_dose_response.py`, `test_density_long_design.py`,
`test_counterfactual_row_designs.py` gave 183 passed. `test_documentation_prose.py` and
`test_longitudinal_memory_guard.py` gave 141 passed.

## What I checked and found sound

- **size.py against plan 2.2.** `s80 = sd * sqrt((n0-1)/chi2.ppf(0.2, n0-1))` is the one-sided upper
  80% bound (`size.py:47-55`). The margin is `(log ratio - log thr)/2` for "lower" claims and the
  mirror `(log limit - log ratio)/2` for "not worse" claims. The minimum is 7, and the count goes
  to 31 above 30. Acceptance uses `t(0.975, k-1)` bounds on the mean paired log ratio. Pilot
  pairs are not reused. The sizes match `pilot-sizing.out`: 7 everywhere, and 8 for T2, which M2
  shares.
- **Arm isolation.** `cell.py:36-56` puts the arm's `src` first, pops `PYTHONPATH` (`pairs.py:25`)
  and refuses a foreign import. Every record has the expected HEAD (`6e5779da` or `d0710026`),
  `cleverly_file` under its own worktree and a sentinel that differs by arm (False on the baseline,
  True on the candidate). All five thread variables are 1 in every record (checked across all
  jsonl files).
- **Identity.** One digest per cell across both arms and all pairs: M1/M2T2/J1-candidate
  `1361d240baf2`, S1 `800f7efdfbf2`, M3 `da46b69d337b`, M5 `a72e999efbf8`. M4 dense and sparse
  give `3249a83026db`. The J1 candidate at `n_jobs=3` equals the `n_jobs=1` digest.
- **Tiles** (`estimators/dose_response.py:149-162`). `last = n - n%64 - 64` is a multiple of 64,
  so every stream tile is a multiple of 64. The final tile holds rows `last..n-1` in global order.
  For any group size `g | 64`, its kernel tail is exactly the global tail `n mod g`. The `n < 128`
  case collapses to one ordered tile. The witness
  `test_the_matrix_vector_product_is_bitwise_on_the_tile_rule` (n in {1025, 1087, 4097}, odd K,
  permuted folds, heights 64/192/1024) checks the kernel fact on the running BLAS.
- **Per-fold predictions** (`_nuisance.py:622-692`, `1355-1373`, `1445-1448`). The chunks and
  prediction calls are unchanged. Column order follows `counterfactual = {float(k): dose}`
  (`_nuisance.py:2899`), which is the order of the concatenated `[rule.nodes, fine.nodes]`.
  `NodePredictions.block` looks rows up by fold and position, so the order in which results
  complete cannot misplace a row.
- **Refusal order** (`dose_response.py:1461-1490`). The loop runs rule by rule, then cell by cell:
  observed zero, then node zero, then unsolved. That is the baseline's order. The observer is
  called before the convergence check, where the baseline's patched `target_pair` was. A cell
  with a zero observed density is never solved.
- **Support.** `support_from` takes the same minima as `pair_support`. `min` is order-free, and
  the empty-stratum case gives `None` on both. My cross-arm `repr(pair_support)` matched.
- **D3 rule** (`dose_response.py:1366-1392`). `old` is the baseline's formula exactly. The default
  refuses on `min(new, old) > 4 GiB`, and an explicit budget refuses on `new > budget`. The band
  term matches `multiplier._block_size` (`inference/multiplier.py:353-368`).
- **D2a** (`data/causal_data.py:1549-1559`, `266-279`). `treatment_block` and `atom_block` work
  row by row, so one encoded row broadcast to n rows equals the full block. `rows(None)`
  materializes the block in C order first. `__reduce__` sends one row. The non-finite and
  missing-intermediate refusals still fire on the one-row path, and the new refusal cases cover
  them.
- **liblinear CSR route** (`learners/density.py:1446-1461`, `1475-1508`). The route requires the
  exact type `LogisticRegression` with `solver == "liblinear"` and no index learner. The bound
  `records*(p+2) <= 2**31-1` is a true upper bound on nnz and fits the int32 `indptr`/`indices`.
  Entries come in column order with sorted indices, and `-0.0` is skipped as liblinear's dense
  conversion skips it. The witness gives bitwise densities for the default, `C=1e10`, `l1` and
  `dual`. `--force-dense` in the packet patches the module global that `fit_on` and the guards
  read, so M4 compares the routes it claims to compare.
- **Longitudinal guard text** (`_memory_guard.py:1388`, docs `longitudinal-tmle.md:3486`,
  `3497-3505`, `scope-and-refusals.md:722`). "More with n_jobs > 1 or a binned density" is
  accurate: lbfgs reads 3.52 at 200 bins and liblinear up to 13.99, both above the stated 3.5
  (`evidence/2026-11-25-impl/README.md:15`). The guard code is unchanged, so no refusal moves.
  I did not review the constants.

## Findings

### Blocking

None.

### Major

**M1. J1 was never evaluated as a paired claim, and the README misreports the worker RSS.**
Plan section 6 declares J1 as "wall upper bound at most 1.10; RSS descriptive" against the
baseline. The baseline refuses at its preflight (`pilot-J1.jsonl`, 5 of 5 `DataError`), so the
README turns the claim into a completion after the runs (`README.md:37-43`). Plan section 1.1
already ran a baseline with the preflight bypassed (300k fixed 10), and J1 is the only cell that
measures what D2a and D2b do for worker payloads. The fix is either to run plan-2.2-sized pairs
against a baseline with `_preflight_memory` patched to a no-op, or to withdraw the claim in a plan
rev 4 and record the `n_jobs > 1` wall effect as unmeasured. Separately, "children 214 MiB" is not
worker memory. `children_peak_rss_mib` is `RUSAGE_CHILDREN` (`cell.py:182`), and the only child the
process has waited on is `git rev-parse` (`cell.py:60`), whose maxrss inherits the parent's
post-import RSS. The same 214 MiB appears on baseline refusals that never fit (0.03 s) and on every
`n_jobs=1` S1 and completion record. loky workers are never counted, so worker RSS is unmeasured.
Also add `100k fixed 10, n_jobs=3` (refused today at 10.0 GB, completes after D) to the R2 table,
which lists only `n_jobs=1` requests (plan section 2.3).

**M2. The D3 default-rule witness is vacuous.**
`test_the_default_memory_rule_refuses_nothing_the_old_count_accepted`
(`tests/unit/test_dose_response.py:771-799`) re-implements the rule as
`refused = min(new, old) > NODE_MEMORY_BUDGET` and asserts `not (refused and old <= BUDGET)`, which
is true by construction (`:795-796`). It never calls `_preflight_memory`. No test separates
`min` from `max` (or from `new` alone): the existing preflight test sets the budget to 1,024 bytes,
where every variant refuses (`:752-758`). Plan W10's controls are absent: a request where only
`new` exceeds and one where only `old` exceeds, refusal one byte below the prediction and
completion one byte above it with `max_memory_bytes`, and the mutation that drops the held term.
Drive `DoseResponseTMLE._preflight_memory` directly, with monkeypatched `node_memory` values if
needed, so that the rule itself is under test.

**M3. The sparse route's density guard counts about half of what the CSR build holds, and W5 is missing.**
`_record_columns` (`learners/density.py:1464-1472`) counts only the CSR arrays. The build also
holds `rows`, `index` and `target` (8 bytes per record each), plus `counts` and per-column
`chosen`/`unit`/`at` temporaries. My `tracemalloc` probe of `_long_expansion(..., sparse=True)`
gave guard/peak ratios of 0.54 (n 20k, K 60, p 4), 0.56 (K 12) and 0.77 (p 20). The dense route
reads 0.82 to 0.96. Plan W5 asks for "bytes >= tracemalloc peak of the CSR build, <= 1.5x", one-byte
refusal and completion, and an indptr mutation. Only the arithmetic test
`test_the_guard_counts_the_sparse_bytes` exists (`tests/unit/test_density_long_design.py:139-142`).
The advice stays right in direction, but the sparse route now admits requests the guard
under-counts by about 1.8x before liblinear's own `feature_node` copy, against about 1.1x on the
dense route. Count the per-record integer vectors in the sparse term, or state the factor, and add
W5.

**M4. Every cell's per-row arrays are held at once, a memory regression for requests with many cells.**
`_target` stores `mask`, `row_weights`, `weight_obs`, `h_obs` and `omega` on every `_Cell`
(`dose_response.py:1430-1442`). It also allocates `integral` for every solved cell in both rules
before reporting either (`:188`, `:1445-1460`). The baseline held these one cell at a time.
Measured in fresh processes (n 20,000, `density_bins=10`, linear outcome, traced peak from
`_target` entry to band exit): 3 strata x 3 pairs gave 263 MiB on the base and 69 MiB on the
candidate. 40 x 3 gave 303 and 187 MiB. **150 x 4 (600 cells) gave 489 MiB on the base and
828 MiB on the candidate, 1.7x worse.** The crossover is near 300 cells. Wall time improved
(85.5 s to 24.5 s untraced), and `node_memory` covers the peak (1,224 MiB predicted above the held
term), so no guard is wrong. But D2's memory claim does not hold in that region. The per-cell
cost here is about 8.4 n-arrays, against the comment "Measured about 6" at `:78`. Fix by sharing
the mask per stratum and `weight_obs`/`h_obs` per pair, recomputing `row_weights`, and reporting
the coarse rule before running the refined pass. Otherwise, document the region and correct the
constant's comment.

**M5. Missing witnesses for the observer, the support minima and the per-fold storage.**
- W9: `_untargeted_observer` (`dose_response.py:89`) is referenced only by `tests/studies/*`. No
  fast-tier test checks that it yields the baseline observer's values, in the baseline's order,
  with the right cell's array. A broken observer would surface only in a study regeneration.
- The tile witness compares psi and influence curves only (`test_dose_response_tiles.py:139-147`).
  The per-stratum minimum branches (`dose_response.py:201-207`, `chosen.all()` and
  `chosen.any()`) feed `PairSupport.min_density`, and no fast test checks them against
  `pair_support`. Use a nonzero witness: a stratum whose minimum differs from the global one.
- The in-process reference reads the candidate's own `NodePredictions.block`
  (`test_dose_response_tiles.py:89`), so D2b's fold storage is witnessed only by the cross-process
  runs and the acceptance digests. Add one comparison against `cross_fit_companion` without
  `node_designs` (the scatter path), on a fixture with permuted folds.
- W7's `n_jobs=2`, in-sample and logistic-fluctuation cases are not in the fast tier. My
  cross-process check covered them and matched.

**M6. The planned CI memory guard is absent, and W10 runs without forced tiles.**
Plan sections 5 and 2.2 require a deterministic `tracemalloc` guard with the tile height forced
to 64 rows. That guard has to be one the baseline would exceed by a wide factor.
`test_the_node_memory_prediction_covers_the_measured_peak`
(`tests/unit/test_dose_response.py:804-866`) does not patch `TILE_BYTES`. At its fixtures
(n 2,000 and 6,000) the tile holds all rows, and the stacked-chunk term (about 27 MB) dominates
the prediction. A reintroduced `(n, K)` copy in `_target` would therefore likely stay under
`predicted`. Force `TILE_BYTES` small and bound the section by `K n 8 + c T_64`.

### Minor

**m1. Docs.** `docs/technical-reference/dose-response.md:163-164` still says "when the nodes would
need more than 4 GB". It does not mention `max_memory_bytes`, the both-counts default or GiB.
Plan section 8 names this page. The new `scope-and-refusals.md:288` row describes `node_memory` as
"the larger of the stacked prediction chunk and one row tile with the band". The code takes the
maximum of three terms (`dose_response.py:274`): the outcome stage (with per-worker terms at
`n_jobs > 1`), the tile plus the per-cell arrays, and the band plus the per-cell arrays. The row
omits the per-cell and worker terms.

**m2. S1 incremental RSS was not sized from the pilot.** The pilot records lack `start_rss_mib`
(`pilot-sizing.out`: "S1 incremental_rss 0 usable pairs"), so n = 7 was chosen without the
formula. The README does not say so. The acceptance SD is near zero, so the verdict stands, but
record the deviation.

**m3. The identity digest omits the band and pair support** (`cell.py:155-158`), and plan
section 6 lists the band. My own cross-arm check of `repr(band)` and `repr(pair_support)` matched.
Add them to the digest for the record.

**m4. size.py cosmetics.** A count above 30 prints `n 31` rather than `REVISE` (`size.py:55`).
The floor applies to `|mean(c - b)|` (`size.py:86`), which the plan does not define. Neither is
triggered here.

**m5. Run records carry HEAD but not worktree cleanliness** (`cell.py:60`). Add
`git status --porcelain` or a diff hash. Both worktrees are clean now.

**m6. The raw J2d output is not in the evidence.** `evidence/2026-11-25-impl/` has `j2d.py` and a
README transcription, but no output file. The docs' "1.79 and 1.95 before the change"
(`longitudinal-tmle.md:3501`) appears in neither.

**m7. The weakened longitudinal control** (`tests/unit/test_longitudinal_memory_guard.py:208-224`)
now asserts only that the refined bin count adds a third to the prediction. It is acceptable while
the families over-count after D1a, but revisit it in the separate recalibration.

**m8. Docstring wording.** The `max_memory_bytes` entry says "by today's count"
(`dose_response.py:1138`). Name the count instead ("the count of the whole held predictions"),
since "today" goes stale. In the `fit_nuisances` dose branch (`_nuisance.py:2955-2960`), only
`levels[0]` gets a node matrix, while every level gets a `NodeOutcome`. Dose response refuses
intermediates, so this is unreachable, but an assertion would make it explicit.

**m9. `nox -s docs` is still open** (plan section 0). Run it before handoff, as CLAUDE.md requires.

## Claim table (recomputed from the jsonl)

| cell | claim | n | mean ratio | bound | threshold | verdict |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| M1 | post-nuisance traced peak, base/cand | 7 | 18.74 | 18.74 | >= 5 | PASS |
| M2 | whole-fit peak RSS, base/cand | 8 | 3.159 | 3.150 | >= 1.5 | PASS |
| T2 | whole-fit wall, cand/base | 8 | 0.810 | 0.836 | <= 1.05 | PASS |
| M3 | lbfgs density traced peak, base/cand | 7 | 1.854 | 1.854 | >= 1.5 | PASS |
| M4 | liblinear density RSS, dense/sparse | 7 | 2.436 | 2.435 | >= 2 | PASS |
| M5 | pipeline density traced peak, cand/base | 7 | 1.000 | 1.000 | <= 1.02 | PASS |
| S1 | 10k wall, cand/base | 7 | 0.882 | 0.924 | <= 1.10 | PASS |
| S1 | 10k incremental RSS, cand/base | 7 | 0.667 | 0.667 | <= 1.05 | PASS (n not pilot-sized, m2) |
| J1 | `n_jobs=3` wall, cand/base | 0 | | | <= 1.10 | not evaluated (M1) |
| C1, C1s, C2, C3 | completion at the default budget | 1 each | | | completes | completed (8,044 / 3,487 / 5,282 / 1,801 MiB) |

## Required before merge

M1 (J1 pairs against a bypassed baseline, or withdrawal in a plan revision, and correct the RSS
statement), M2, M3, M5 and M6 (witnesses), M4 (fix it, or document the many-cell region and
correct `_CELL_ARRAYS`'s comment), and m1 and m9 (docs). The minors m2 to m8 can land with the
README and plan update.

## Re-review (candidate `00716003`)

Inputs: `git diff d0710026..00716003` (one commit: "Rebuild dose-response cell rows per stage;
count the sparse build; add D review witnesses"), plan section 0a, the updated packet README,
`pilot-J1.jsonl`, `accept-J1.jsonl`, `pilot-J1-refused.jsonl`, `recheck-M1.jsonl` and
`evidence/2026-11-25-fixes/many_cells.out`. The worktree is clean at `00716003`.

### Verdict: ACCEPT WITH FIXES (one small item, N1)

Every finding from the first review is resolved or properly dispositioned. One new issue came in
with the M3 fix. The sparse guard's per-record term now exceeds the dense width when the bins are
few, so for a liblinear learner the guard can refuse a request that main's dense count accepts.
The fix is one line.

### Checks I ran

- **Targeted tests.** `test_dose_response_tiles.py`, `test_dose_response.py`,
  `test_density_long_design.py` and `test_counterfactual_row_designs.py` gave 204 passed.
- **Cross-arm identity, rerun on `00716003`.** The fixture is the same as before: 7 strata,
  weights, binomial outcome, n = 5,003, `n_jobs` 1 and 2, cross-fitted and in sample. The hash
  covers psi, SE, influence curves, quadrature shift, `repr(pair_support)` and `repr(band)`.
  Base and candidate both gave `5579bb9714b2fe8f`.
- **Many cells, in my own setup from M4** (n 20k, 150 strata x 4 pairs, traced from `_target`
  entry to band exit). The candidate now peaks at 422 MiB, down from 828 MiB. The base peaked at
  489 MiB.
- **Source mutations of `_node_pass`, run against the new support witness.** Reading all rows in
  mixed tiles (`g_block[chosen]` replaced by `g_block`) is killed. Treating a mixed tile as whole
  (`chosen.all()` replaced by `chosen.any()`) is killed. Dropping the zero-density reduction
  survives this witness, as expected, because the refusal tests own that case.
- **Sparse build peak against the new count** (`_long_expansion(..., sparse=True)`, tracemalloc).
  Peak/count was 0.87 (K 60, p 4), 0.85 (K 12, p 4), 0.94 (K 60, p 20), 0.87 (K 200, p 1),
  0.81 (K 3, p 1), 0.68 (K 60, p 4, half the covariates zero) and 0.93 (K 400, p 8). The count
  always covers the peak.
- **J1, recomputed with `size.py`.** The pilot ratio was 0.734 (s80 0.082), giving n = 7. The
  acceptance mean ratio is 0.747 with a bound of 0.790 against a limit of 1.10: PASS. All 24
  records show the expected HEAD (`6e5779da` or `00716003`), `clean: true`, the arm's own
  `cleverly_file` and the bypass flag. The digest `1361d240baf2` is equal across arms and equal to
  `n_jobs=1`. `children_peak_rss_mib` now reads 18 to 19 MiB, because HEAD is read before the
  imports.

### First-review findings

| finding | status | evidence |
| --- | --- | --- |
| M1 J1 | resolved | Paired against main with its budget lifted (`cell.py:117-120`, `dr.NODE_MEMORY_BUDGET = 2**62`, set in both arms and harmless for the candidate). Pilot-sized n = 7, PASS. Worker RSS is sampled from psutil descendants every 50 ms (`cell.py:123-152`): summed peak 2,759 vs 1,626 MiB, largest worker 1,299 vs 592 MiB. The README corrects the 214 MiB statement. |
| M2 vacuous D3 sweep | resolved | `_preflight_memory` is now called directly (`test_dose_response.py` `_preflight` and its parametrized cases). The cases separate `min` from `max`, from `new` alone and from `old` alone, and check the explicit budget at and one byte above. The held term is pinned by difference. |
| M3 sparse undercount | resolved, but see N1 | `_record_columns` adds `p + 84` bytes per record (`density.py:1464-1476`). W5 checks peak <= count <= 1.5 peak on three fixtures and includes the CSR-only mutation. A real liblinear fit completes at the count and refuses one byte below it. |
| M4 many-cell regression | resolved | `_CellRows` rebuilds the per-row arrays at each stage (`dose_response.py:134-155`, `1456-1463`, `1501`). Measurements: 600 cells 417.5 vs 417.2 MiB in the packet (422 vs 489 in my setup), 160 cells 148 vs 247, 12 cells 63 vs 196. Digests are equal. The `_CELL_ARRAYS` comment is corrected. |
| M5 witnesses | resolved | Fold storage is checked against the independently predicted observed outcome at rows whose dose is a node (cross-fitted, `n_jobs=2`, in sample, logistic), with position and fold-swap controls. W9 compares bytes per rule and cell in report order, against a whole-matrix product. The per-stratum minimum test uses a rare stratum and a no-strata case, and both branch mutations are killed (above). |
| M6 W10 | resolved | `TILE_BYTES` is forced to 256 KiB. The `whole` mutation, which gathers `(n, K)` during the pass, pushes the peak above the count. |
| m1 docs | resolved | `dose-response.md:163-166` and `scope-and-refusals.md:288` match `node_memory`: held term plus 1.25 x the max of three terms. |
| m2, m4, m5 | resolved | README notes; `REVISE(>30)`; `clean` field from the J1 rerun on. |
| m3 | accepted | The README states the band and pair-support gap and points to my cross-arm match. That match was rerun above. |
| m6, m7 | out of scope | Superseded by the J2d recalibration inside part D. |
| m8 | resolved | The docstring says "the untiled count". `fit_nuisances` raises on more than one level (`_nuisance.py:2958-2959`). |
| m9 | not verified here | The plan reports `sphinx-build -W --keep-going` passing locally. I did not rerun it. |

### `_CellRows` and the errstate

The arrays are rebuilt by the same deterministic expressions in the same order
(`(codes == s).astype(float)`, `weights * mask`, `curve.weight`, `np.divide(..., where=)`,
`omega / omega.mean()`), so each rebuild is bitwise the array it replaces. The tile witness against
`target_pair` and the cross-arm hash both confirm this. The `errstate(divide="ignore")`
(`dose_response.py:151-152`) suppresses only x/0 with x nonzero. The `where=weight_obs != 0`
already skips unweighted rows, so a divide-by-zero can occur only at a weighted row with
`g_obs == 0`. That is exactly the `observed_zero` condition. Such a cell is never solved and never
enters the node pass. In the report loop it raises before the second `_CellRows.of` call
(`:1482-1501`). A NaN density raises "invalid", which is not suppressed, and `omega.mean()` sits
outside the context. The errstate therefore hides nothing on a path that produces a number. The
cost is three rebuilds per cell (O(n) each), which is negligible next to the node pass.

### New findings

**N1 (minor, fix before merge). With few bins the sparse route now counts, and holds, more than
the dense design.**
The sparse count is `ceil((13p + 112) / 8)` columns per record, and the dense count is
`p + n_hazards`. They cross near `n_hazards ~ 0.6p + 14`. On the refined grid (n 20k, p = 4),
`density_bins` 3, 5 and 8 give `n_hazards` 7, 14 and 19, so the dense counts are 11, 18 and 23
columns against a constant 21 for sparse. Measured per-record build peaks at p = 4: K 6 gave
dense 101 B and sparse 143 B; K 10 gave 131 vs 142; the routes break even near K 14; K 30 gave
290 vs 146. So for an exact-type liblinear learner with `density_bins` up to about 7:
- `_refuse_unaffordable` counts up to about 2x what main counted (main's dense width is unchanged
  in the candidate). The guard can therefore refuse a request that main accepts. That moves a
  refusal the wrong way under plan 2.1 R2, though only at tens of millions of rows.
- The build holds up to about 40% more than the candidate's own dense build would. It is still
  less than main's two-table build.

The fix: take the sparse route only when its count is below the dense count, for example by
adding `and _record_columns(p, n_hazards, False, True) < _record_columns(p, n_hazards, False, False)`
to `_sparse_route`, or by passing `n_hazards` in. liblinear is bitwise on either design, so the
change moves no value. Add a route-table case at few bins to
`test_only_liblinear_logistic_regression_takes_the_sparse_design`. M4 (growing bins) and C1s are
unaffected.

**N2 (note). M2, T2, S1, M3, M4, M5 and C1 to C3 were measured on `d0710026`.**
The README says the fix changes no other cell's path. That holds for the density cells. The
whole-fit cells (M2, T2, S1, C1 to C3) do run the changed `_target`, but at 3 pairs the rebuild
adds three O(n) passes per cell against margins of 0.836 vs 1.05 (T2) and 3.15 vs 1.5 (M2).
The recheck of M1 on `00716003` (ratio 21.93) covers the section the fix touched. No rerun is
needed. The README should say "unchanged in kind" rather than "unchanged".

### Required before merge

N1, plus the docs build (m9) in CI.
