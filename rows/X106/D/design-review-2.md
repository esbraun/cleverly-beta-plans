# X106 D design review 2: comparison plan rev 2

Plan-review stage (review procedure, "Review the plan before implementation"). A READY here permits
implementation of the reviewed proposal only; it accepts no optimization claim.

Reviewer: Opus design review, 2026-11-25. Code at cleverly-tmle `f733ac21` (`/home/user/x106-d`),
partial implementation `937cb491` (`/home/user/x106-d-impl`, D1a and D2a), plan rev 2, evidence
`evidence/2026-11-25-profile/`. NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.9.1, OpenBLAS 0.3.34
(SkylakeX). Every probe ran with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1` unless stated. Probe
scripts are in `/tmp/claude-0/x106d-review2/`.

## Verdicts

| part | verdict | why |
| --- | --- | --- |
| D1a single materialization | **READY** | bitwise, tests pass (68 passed); M3 measured achievable. Minors 12 and 13 (build is slower; a `.venv` symlink is committed) |
| D1b sparse design | **REVISE** | newton-cholesky on the auto route falls back to lbfgs under a weak or absent penalty and moves densities by up to 1.36 relative (B1); tracemalloc cannot see liblinear's copy (M5) |
| D2a constant node designs | **READY** | design resolves review 1 finding 4; `__reduce__` not yet in the implementation, W6 pins it |
| D2b fold matrices as storage | **READY** | removes the duplicate `K n 8`; the remaining under-count is in D3's formula (B2) |
| D2c tiled targeting | **REVISE** | one-thread contract stated and testable (verified on gathered rows, 0 of 105 on 5 kernels); W7's reference shares the code under test, so non-tile mutations pass (M1) |
| D3 node guard | **REVISE** | the `S` term misses the stacked prediction design, measured 2 to 4.6 x `K n 8` at small n, so W10 cannot pass (B2); C2 sits about 0.15 GiB under the budget (M3) |
| R2 table and default rule | **REVISE** | the rule is sound (answer to Q1); one row is wrong and the 1m row is understated (minor 15, M3) |
| M1 | **REVISE** | the section is undefined; the ratio is about 3.8 x or about 13 x depending on it (M2) |
| M2, M3, M5, T2, S1, C1, C3, J1 | **READY** | M3 measured 2.07 to 1.12 tables (1.85 x); M5 measured 2.20 to 2.20; C1 needs memory containment (minor 16) |
| M4 | **REVISE** | tracemalloc peak overstates the gain for liblinear (M5); credited solver changes with B1 |
| T1, C1s | **REVISE** | rest on newton-cholesky (B1); T1's 1.5 x whole-fit threshold has no profile behind it at fixed 10 bins (M6) |
| C2 | **REVISE** | outcome depends on constants measured after the threshold is set (M3) |
| W1, W2, W6, W8, W9 | **READY** | minor 14 (W1 edge), 18 (W9 observer) |
| W3, W4, W4b, W5 | **REVISE** | follow B1, M5; W5's mutation is too weak (M5); W4 needs a fixed `random_state` (minor 17) |
| W7, W7b | **REVISE** | M1; W7b must force threads (M4) |
| W10, D2 CI guard | **REVISE** | B2; the CI bound omits band and per-cell terms (M2) |
| census and replay (section 7) | **REVISE** | simplify: with B1's fix the auto route is bitwise and needs no replay; keep the census as a record |
| section 2.4 integration item | **READY** | unchanged from review 1 |

Counts: blocker 2, major 6, minor 10, nit 2.

## Review 1 findings: resolved or relabelled

| finding | status | evidence |
| --- | --- | --- |
| 1 one-thread bitwise | resolved, two gaps | contract in 2.2; gathered-row probe below confirms the tile rule. W7b runs "at the default thread pool", which is one thread on a one-core runner (M4); contract should name OpenBLAS (Q2) |
| 2 D1b tolerance | **partly** | lbfgs, newton-cg, sag, saga removed; newton-cholesky's measured `7e-13` holds only with a penalty strong enough to keep the Hessian regular (B1) |
| 3 second copy, R2 | **partly** | the duplicate is gone (D2b); the new `S` repeats the under-count on a different array (B2); 300k growing row miscomputed (minor 15) |
| 4 broadcast re-materialized | resolved | one-row encoding through `atom_block` (`causal_data.py:1527-1537` in the impl); `__reduce__` planned |
| 5 longitudinal guard | resolved | 2.1 "The longitudinal guard"; must measure RSS for liblinear (M5) |
| 6 δ contract, exact type | resolved in form | exact type and solver rule in 2.1; zero thresholds need an absolute δ (minor 11); moot after B1 |
| 7 M4 / D1a cell | resolved | M3, M5 measured below |
| 8 new <= old | resolved | both-predictions rule and sweep (2.3) |
| 9 study hooks, mutations | resolved, but | seams listed; the unit witness that would catch a wrong refined block is missing (M1) |
| 10 knots per tile | resolved | cached `_Knots`; wording (minor 10) |
| 11 CI guard at small n | **partly** | tile forced; bound omits band and per-cell terms and the stacked design (M2, B2) |
| 12 locators | **partly** | `target_pair` fixed; line 76 still says "stacked into per-node arrays (`:2120` area, `np.stack`)" (minor 9) |
| 13 to 18 | resolved | message, docs, refusal order, W2 fixture, `T`, CSR dtype, `"sparse"` docs, nits |

## Blockers

### B1. newton-cholesky on the auto route is not within `1e-12` (section 2.1, W3, W4, T1, C1s, M4)

The pooled design contains the bin index and drop-first indicators of the same index, so the index
column is an exact linear combination of the indicators (`density.py:1427-1448`). Unpenalized,
the Hessian is singular for every fit. scikit-learn's newton-cholesky then emits `LinAlgWarning`
and falls back to lbfgs, and the dense and CSR routes take different lbfgs paths. Cross-fitted,
weighted, skewed dose, n 3,000, `max_iter=100` (`nc_singular.py`, `nc_bigC.py`):

```
3000 1 44 {'C': 1.0}              max_rel 5.34e-14 warnings dense/csr [[0], [0]]
3000 1 44 {'C': 1000000.0}        max_rel 9.95e-14 warnings dense/csr [[0], [0]]
3000 1 44 {'penalty': None}       max_rel 4.44e-01 warnings [[ConvergenceWarning, LinAlgWarning, 7], [..., 8]]
3000 2 43 {'penalty': None}       max_rel 1.36e+00 warnings [[ConvergenceWarning, LinAlgWarning, 7], [LinAlgWarning, 6]]
3000 2 43 {'C': 1e10}             max_rel 1.23e+00 (LinAlgWarning on both routes)
3000 2 43 {'C': 1e14}             max_rel 9.60e-01 warnings [[LinAlgWarning, 3], [ConvergenceWarning, LinAlgWarning, 4]]
```

The threshold on `C` is data dependent (between `1e6` and `1e10` here, and the ridge weakens
relative to the Hessian as records grow), so no static `C` bound scopes the route. The project's
own studies use unpenalized newton-cholesky (`tests/studies/hazard_time_varying_multinode_law.py:662`,
`C=np.inf`), so a user doing the same is a normal request. The plan's probe matrix (2.1, "Before
implementation closes") varies seeds, weights and `max_iter` but not the penalty, so it would not
find this.

liblinear is bitwise across options once `random_state` is fixed (`liblinear_opts.py`: `l1`,
`dual=True`, `C=1e8`, all `max_rel 0.00e+00`, warning counts equal).

Fix: auto-route liblinear only. Make newton-cholesky declaration-only like the other solvers (a
user class with `bin_design = "sparse"`). Then drop the δ contract and the replay for the auto
route (bitwise; plan 2.4), drop T1 and C1s or rerun them as labelled declared-learner cells, and
move M4 to liblinear. If newton-cholesky is kept, the plan must name a runtime rule that keeps
`1e-12` on every input (none found here) and add `penalty=None` and `C` in {`1e6`, `1e10`} to W4
and to the probe matrix.

### B2. D3's `S` term misses the stacked prediction design (section 2.3, W10, R2 table)

In stacked mode each chunk builds `np.vstack([_design_rows(d, rows) for d in chunk])`
(`_nuisance.py:1246-1248`). That is a list of per-design blocks plus their stacked copy, each
`min(_STACKED_ROWS, K n_f) x width x 8` bytes, and the learner's predict temporaries come on top.
The chunk includes `"observed"` first (`_nuisance.py:2779`). The plan counts
`S = _STACKED_ROWS x 8` (one prediction vector). Outcome-stage tracemalloc peak at the local base
(`outcome_stage.py`, 3 folds, GLM binomial):

```
n 1500 p 4  K 1032: outcome-stage peak 36.0 MiB  = 3.05 x Kn8 (11.8 MiB); plan S = 1.5 MiB; stacked design chunk = 7.6 MiB
n 3000 p 4  K 1248: outcome-stage peak 58.3 MiB  = 2.04 x Kn8 (28.6 MiB)
n 3000 p 20 K 1176: outcome-stage peak 124.5 MiB = 4.63 x Kn8 (26.9 MiB); stacked design chunk = 32.0 MiB
```

D2b removes one `K n 8`, so the candidate's stage peak stays `K n 8` plus about `(2 width + c) x
min(_STACKED_ROWS, K n_f) x 8`. At W10's small configurations, with the tile forced to 64 rows,
`T` is a few MiB and nothing else covers the chunk, so "predicted >= measured" fails. At large n
the chunk is bounded (about 16 MiB at width 5, 160 MiB at width 51) but grows with covariates,
which the 1m row's thin margin cannot absorb (M3). The guarded section also contains each fold's
outcome training while earlier fold matrices are held (the section starts at the outcome fit),
and the plan names no term for it.

Fix: `S = min(_STACKED_ROWS, K n_f) x 8 x (2 width + c_pred)`, with `c_pred` measured for the
declared outcome learner class (or build the stacked chunk into one preallocated buffer, which
drops the list copy and makes `S = rows x 8 x (width + c_pred)`). Add an outcome-training term,
or start the section after the last fold's fit and say that fold training is outside, as the
density fit is. Recompute the R2 table. W10 adds a configuration with `p = 20` where `S`
dominates, and its mutation control drops `S` (not only the held term, whose omission any
formula would catch).

## Majors

### M1. W7's reference shares the code under test (section 5 W7, W9; review 1 finding 9)

W7 compares the tiled fit with "an in-process run of the untiled path (tile height = n)". That
is the candidate's own node pass with a different height. A mutation outside the tiling (the plan
lists "read the coarse block for the refined rule") changes both runs equally and passes W7. The
existing exact-law witness (`tests/unit/test_dose_response.py:625-650`) checks only the coarse
rule's estimates, so it does not catch it either. The refined rule feeds only `quadrature_shift`
and its warning (`estimators/dose_response.py:1084-1114`). W7's other comparator, "equals the
local-base fit bitwise", cannot run in the fast tier after merge, and section 5 forbids stored
arrays.

Fix: keep a test-only copy of today's `_target` and `target_pair` (column-stacked `(n, K)`
blocks, whole-matrix `gemv`) as W7's reference. Feed it the same nuisance, with the fold matrices
assembled to `(n, K)` in the test, and assert bitwise estimates, influence curves, both rules'
psi, `quadrature_shift`, supports and warnings. The coarse-for-refined mutation then fails. Say
the local-base comparison is evidence-time only, recorded in the evidence directory.

### M2. M1's section and the D2 CI bound are undefined or incomplete (section 6 M1, section 5 CI guard)

"Post-nuisance section, tracemalloc peak above section start" has two readings. From the profile
(100k fixed 10: held 367 MiB; outcome stage 739 MiB; refined `_target` 1,476 MiB above its
start):

- after `fit_nuisances` returns: baseline 1,476 MiB, candidate about 64 + 14 + 40 MiB, about 13 x;
- D3's section (outcome fit start to band end): baseline about 367 + 1,476 = 1,843 MiB, candidate
  about 367 + 110 MiB, about 3.8 x, which fails "at least 5 x".

Section 6 also says "each claim credits one component", yet M2 and T2 credit D1a + D2, and D2b has
no memory cell. The CI bound `K n 8 + c T_64` omits the band's 32 MiB block
(`inference/multiplier.py:353`), the per-cell term and `S`. At small n with default draws the band
block alone exceeds `K n 8`, so the guard fails or gets loosened. "Today about 7 K n 8" does not
match the profile (about 5).

Fix: name M1's section by code points that are identical in both arms (return of `fit_nuisances`
to return of `simultaneous_bands`), and report the absolute peak with the held arrays beside it,
so an allocation moved before the start shows. Add an outcome-stage cell credited to D2b
(expected about 2 to 1 + chunk). Reword "one component per claim" to allow the joint cells. State
the CI bound as D3's formula at forced tile height with `n_replicates` small, or end the guarded
section before the band.

### M3. C2's completion depends on constants fixed after its threshold (section 2.3 R2 table, section 6 C2)

At 1m fixed 10, `K n 8 = 480 x 1e6 x 8 = 3.576 GiB`, `T = 0.0625`, per-cell `1e6 x 8 x 6 x 3 =
0.134`, band block and influence matrix about 0.06, chunk about 0.02: `new` is about 3.85 GiB,
not "about 3.7". Under the default rule (old 25 GiB), C2 passes only if `new <= 4 GiB`, a margin
of about 0.15 GiB. `c_P`, the band term and `k = 1.5` are measured in implementation. A
conservative constant refuses C2, and a tuned one is gameable.

Fix: state now that if the measured `new` at 1m fixed 10 exceeds 4 GiB, C2 runs with an explicit
`max_memory_bytes=` and is reported as such. Constants are fit to the W10 configurations only,
never adjusted to admit a C cell. Correct the row to "about 3.9 GiB".

### M4. W7b can silently run one thread (section 2.2 contract, W7b)

"At the default thread pool" is one thread on a one-core runner, and W7b then checks nothing.
threadpoolctl can raise OpenBLAS's pool above its start value (`raise_threads.py`: started at
`OPENBLAS_NUM_THREADS=1`, `threadpool_limits(4)` gives 4 threads, 11 rows differ, max relative
`6.1e-15`).

Fix: run W7b inside `threadpool_limits(4)` and assert the pool reports more than one thread. The
quadrature shift is a ratio of a difference. Judge it absolutely,
`|Δshift| <= 1e-12 x max(1, |psi| / se)`, not with `1e-12` relative, which fails spuriously
when the shift is near zero.

### M5. tracemalloc cannot see liblinear's copy of the design (M4, W5, longitudinal guard)

liblinear converts its input into C-allocated feature nodes that tracemalloc never sees
(`liblinear_hidden.py`, 1.5M records, `p + K = 64`):

```
csr   held 108 MiB  tracemalloc fit peak 62 MiB  HWM growth 351 MiB
dense held 732 MiB  tracemalloc fit peak 62 MiB  HWM growth 350 MiB
```

By tracemalloc the sparse route uses 4.7 x less (170 against 794 MiB). By the process high-water
mark it uses 2.4 x less (459 against 1,082). M4's "at least 4 x" by tracemalloc would pass on a
gain that RSS does not show. W5 asserts guard bytes at least the tracemalloc peak while about
3 x the CSR bytes go unseen. The J2d re-measure in 2.1 would under-read the sparse route the same
way.

Fix: measure M4 and the J2d sparse cells by incremental stage RSS (plan 2.2 labelling), or by a
subprocess high-water mark. Add liblinear's feature-node term (about 16 B per nonzero plus 16 B
per record) to the sparse-route guard prediction. W5's mutation drops the `data` array (about
two-thirds of the bytes). Dropping `indptr` (about a tenth) can pass within `k = 1.5`.

### M6. T1 has no evidence at its configuration (section 6 T1)

T1 claims 1.5 x whole-fit wall time at 100k fixed 10 bins. The only sparse timing is the
density fit alone at 72 and 111 bins (`probe-sparse.txt`). At 26 bins the dense width is about 30,
so the per-fit gain is far smaller, and the outcome, targeting and band stages (about 20 s of 49
in the lbfgs profile) do not change. After B1, T1 would also be a liblinear cell, and liblinear's
CSR fit time is 0.68 against 0.86 s at 10k and 5.73 against 6.62 s at 30k: no 1.5 x. The pilot
would return REVISE.

Fix: drop T1, or restate it as a density-fit time cell at 30k growing with a declared sparse
learner, labelled as a declaration route.

## Minors

9. **Locator (review 1 finding 12 relabelled, not fixed).** Section 1.1 line 76 still says the
   node predictions are "stacked into per-node arrays (`:2120` area, `np.stack`)". They are
   scattered into K `(n,)` arrays at `_nuisance.py:1305-1319`, from chunk views
   `values[k * size : (k + 1) * size]` (`:1250`).
10. **Tile density reading.** `_Knots.take` (`density.py:710-739`) is only half of `density_at`.
    The reading is `_read` (`:897-921`), with the closing-edge re-take and the polygon. Say the
    tile calls a row-indexed `_read` on a contiguous `(rows, K_rule)` value block, so NumPy's
    `exp` takes the same contiguous loop as today's.
11. **δ at zero thresholds.** "Within `δ = 1e-9` relative of its threshold" is empty for the
    zero-density refusals (`g <= 0.0`). If the contract survives B1, define an absolute band
    there, or argue that zeros come only from masks (`_read`'s `np.where(inside ..., 0.0)`).
12. **D1a build time.** The impl fills indicator columns one strided column at a time
    (`density.py:1476-1478` in the impl). `build_time.py`, best of 3: n 20k, K 200: 5.79 to
    7.46 s; n 60k, K 110: 4.61 to 6.34 s; n 100k, K 26: 0.43 to 0.74 s. That is about 1 % of T2's
    fit and inside its limit, but C1 (K 168) pays it. Fill in record blocks, with a broadcast
    compare into `design[s:e, p + 1:]`: peak still one table plus a block, writes contiguous.
    Also align the plan's "each covariate column" with the impl, which copies the whole
    covariate block (`design[:, :p] = covariates[rows]`); W2's ceilings pass either way.
13. **Committed `.venv` symlink.** Commit `4d13b559` adds `.venv -> /home/user/x106-d/.venv`.
    `.gitignore`'s `.venv/` matches directories only, so a symlink is tracked. Remove it before
    the PR.
14. **W1 edge.** Add `n_hazards = 1` (no indicators; the fill loop is empty).
15. **R2 table arithmetic.** 300k growing: `4800 x 3e5 x 8 x 7 = 75.1 GiB`, not 52.
    `max_memory_bytes = 4 GiB` explicitly is not the same as `None` (an explicit value reads
    `new` alone). Say so in the docstring, and make the refusal message print `new`.
16. **C1 containment.** The baseline 100k growing run was killed for memory on this machine
    class. Run C1 and C1s under a memory cap (`prlimit --as`, or a cgroup scope) or in a runner
    thread, so the OOM kills only the subprocess.
17. **W4 seeds.** liblinear with `l1` or `dual=True` shuffles. With `random_state=None` dense
    against dense already differs (`liblinear_opts.py` before the seed: `l1` `1.96e-02`, `dual`
    `4e15`). Fix `random_state` in W4 and in the probe.
18. **W9 observer.** Today's observers sum `omega * (q_nodes @ w)` over all n rows
    (`tests/studies/dose_response.py:417-434`, `dose_response_npcausal.py:312-329`). The private
    observer must receive the full `(n,)` untargeted plug-in in global row order, for both rules
    in today's call order, not tile partial sums, or the sum loses bitwise equality.

## Nits

- Section 7 says the studies run "with every thread variable at 1". Verified in both dose run
  logs (`tests/canonical/dose_response/run.log`, `dose_response_npcausal/run.log`: `threads:
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 ...`). Cite them.
- Section 1.2 says `STUDY_JOBS = 2`. The dose-response declared run used `--jobs 4`, and npcausal
  used `--jobs 16`. The plan 2.1 G per-worker table should use the declared run's jobs.

## Verified claims

| claim | result |
| --- | --- |
| D2c tile rule on rows gathered in fold order into fresh arrays, final tile = last `n mod 64` global rows | **0 of 105 differ** on SkylakeX, Haswell, Zen (Haswell), Sandybridge, Prescott (Katmai), Cooperlake (SkylakeX); misaligned bases (offsets 8 to 40 B) 0 of 140 (`gather_tiles.py`). The plan's probe used contiguous slices only; this closes that gap |
| studies run one thread | verified (nit) |
| D1a bitwise, one-table build | impl tests 68 passed; density fit peak 2.10 to 1.17 tables (10k), 2.07 to 1.12 (30k) (`m3_density.py`) |
| M5 pipeline not worse | 2.22 to 2.22 (10k), 2.20 to 2.20 (30k) |
| knots computed before the guarded section | verified: `fit_conditional_density` calls `integrated()` and `knot_passes` (`density.py:2073-2084`) |
| the dose result retains only observed predictions | verified (`estimators/dose_response.py:1131-1141`), so D2b's empty `arms` changes no public field |
| R2 rows 100k growing, 300k fixed 10, 1m growing | arithmetic agrees (2.6, 1.2, 53.5 GiB before B2's `S` correction) |
| liblinear bitwise dense vs CSR | verified for `l2`, `l1`, `dual`, `C=1e8` with a fixed seed |

## Answers to section 10

1. **Default-budget rule: accept the both-predictions rule; do not move to `available_memory()`.**
   It meets plan 2.1 R2 by construction: no request that passes today's preflight is refused, and
   every changed outcome moves toward completion. The registered cells sit below 0.25 of 4 GiB
   under either prediction (census). Moving to `available_memory()` would make dose-response
   refusals depend on point-in-time machine state, add nothing for any listed cell, and need a
   longer R2 list. Conditions: the message prints `new` and the 4 GiB budget, the docstring says
   an explicit `max_memory_bytes` reads `new` alone (minor 15), and the sweep keeps pinning the
   rule. The later facade-level override (plan 2.1 G) should forward to the explicit form.
2. **One-thread witnesses: sufficient for the shipped OpenBLAS wheels, with three additions.**
   (a) Copy `gather_tiles.py` into the evidence: it tests the construction D2c actually uses,
   gathered rows in fresh arrays, across five kernels and misaligned bases. (b) Add a cheap unit
   witness of the gemv rule itself on CI's own kernel: random `(n, K)` with `n mod 64` in
   {1, 63}, odd `K`, gathered permuted tiles, bitwise against the whole product inside
   `threadpool_limits(1)`. A kernel change then fails a test that names the cause, not only W7.
   (c) Scope the contract to OpenBLAS. MKL (alignment-dependent without CNR) and Accelerate fall
   under the `1e-12` clause. Together with M1's independent reference and M4's forced-thread
   W7b, the set certifies the claim on CI's runners.
