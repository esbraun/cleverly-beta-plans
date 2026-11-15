# X106 C2 design review: comparison plan rev 1

**Verdict: C2a REVISE, C2b REVISE, C2c REVISE** (plan-review stage). The core argument holds.
The walk is subject-separable, and dropping event-free zero-hazard columns is bitwise for risks
on main's kernels. I checked both with the real kernels on fitted data. Nothing is BLOCKED: no
derivation is missing. Two blockers sit in the memory model and the 1m gate. Several majors sit
in C2b's restricted-mean and X6 paths, the ladder witness, and the C2c claim. All are fixable in
a rev 2 of the plan before implementation starts.

Counts: blocker 2, major 9, minor 12, nit 2.

Reviewer: Opus medium design review (X106 plan 2.2), 2026-11-15. Code at cleverly-tmle
`b2cc2573`; X6 PR A at `origin/claude/x6-part-a` `2221f6b3` (merge base `fe2f8a59`, before C1).
numpy 2.5.4, scipy-openblas 0.3.34 SkylakeX, Python 3.13, 4 vCPU. Scratch scripts, cited below,
are in `/tmp/claude-0/c2-review/` (copied to [`evidence/2026-11-15/review/`](evidence/2026-11-15/review/)). All runs used `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`
unless stated.

## Verified design claims

| claim | verdict |
| --- | --- |
| entry points `_initial` `engine.py:671`, `_target` `:881`; truncation curve `diagnostics.py:474-489`; `dlam`/`dgam` `:770-771`; direction `_targeting.py:230-251`; walk `:431-470`; direction recomputed every trial `:439` | verified |
| `CoxHazard.cumulative_hazard = exp(lp)[:, None] * base[None, :]` (`cox.py:254-272`); SNA per-row copy of a cell curve (`cox.py:361-391`) | verified |
| Cox `exp(lp)` on row subsets is not bitwise; regeneration from cached scale is; Cox jumps are exactly zero off training event times | verified (reran `bitcheck.py`: `cox subset predictions bitwise: False`, `nonzero columns subset of event times: True`; `bitcheck2.py`: `cached-scale chunk regeneration bitwise: True`) |
| point-weight GEMM equals a gather and is row-count invariant; dense-weight GEMM is not | verified (`bitcheck2.py`: `True True`; `prim.py`: `dense-weight gemm differs at chunk rows : [1, 2, 3, 7, 64, 1000]`) |
| every per-unit quantity of the walk is row-local: `evaluate` parts/plugins, `_direction`, `tilt_jumps`, `curves`, for J = 1, 2, 3 | **verified with the real kernels**: `walkcheck.py`, chunks of 1, 7, 97 rows: `row-local parts/plugins/direction/tilt bitwise: true` for (n, J) = (800, 1), (800, 2), (600, 3) |
| sums over the cause axis (J <= 3), cumsum/cumprod forward and reversed on row subsets | verified (`prim.py`: `True`, `True`) |
| units interact only through `psi`, `score`, `np.cov` of the initial influence, `sigma`, `survival_floor = min(...)`, `ever.mean()` and the off-grid reductions | verified by reading `_targeting.py:405-493`, `engine.py:903-935, 1024-1052`; `build_estimates` reads only `evaluation.psi` and `.influence` (`result.py:509-510`) |
| freeze retry: at most one retry per trial; unheld pairs keep their trial bit for bit; `ever` takes each consumed entry's low pairs | verified. Unheld pairs' survival is row-local and unchanged, so `new = low & ~frozen` is empty on the retry. `frozen` is empty at every fresh trial (reset at `:466, :474, :477`). Multiplying by `~frozen` (1.0) is exact |
| ladder entries `step/2^k` reproduce the dense halving sequence | verified: halving is exact above `MIN_STEP`; direction inputs are unchanged across rejections |
| C2b: dropping zero-hazard, event-free columns is bitwise for risks (curves, score, direction, walk, off-grid with last-kept mapping) | **verified end to end**: `walkcheck.py` dense walk on the full vs reduced grid: steps, halvings, history, psi, influence and final jumps bitwise; off-grid score/sigma bitwise; also with forced freezes (`frozen_share 0.000625` both). M_K/M = 320/481 = 0.665 |
| `M_K = M_E` about `0.67 M` for the default library | verified (above; pilot jsonl 0.66-0.69) |
| X6's `conditional_risk`/`_after` and its new `evaluate` are row-local and drop-zero-column safe | verified by reading the X6 diff (`_after` is a strict reverse cumsum of `tail*before*dlam`, zero at dropped columns; `ratio_before` is an exclusive cumsum of exact zeros there) |
| X6 reach factor `min(1, pi S_c / floor)` regenerates X6's `product[binding] / floor` bitwise | verified by algebra: same division on binding cells, `min(1, x >= 1) = 1.0` elsewhere |
| `(100J + 72) n M`: about 1 TB at 100k; 26 GB at 16k; 106 GB at 32k | verified: `172*1e5*6e4 = 1.03e12`; `172*16000*9600 = 2.64e10`; `172*32000*19200 = 1.06e11` |
| resident bytes `(80J + 48) c M_K` for one pending trial | verified (jumps 16J, survival 16, incidences 16J, direction 16J, weight 16, candidate 16J, its curves 16 + 16J); wrong for a mixed-residency ladder (DR6) |
| 2.9 table: cells `2 n M_K`, about 2 h / 18 h / 200 h | arithmetic verified: about 900 ns per cell per walk (pass 0 eval 54; step 1: dir 23 + 4 x (tilt 12 + eval 54); step 2: + replay of about 55; final: replay 110 + eval 54 + off-grid about 54), times 8.0e9 = 7,200 s; 7.2e10 gives 18 h; 8.0e11 gives 200 h. Replay count understated (DR19) |
| `Runtime.n_jobs` read and unused on this route (`survival/data.py:207`) | verified (`_READ` holds it; `continuous_kwargs` maps no `n_jobs`) |
| "numpy's axis-0 reduction over a column subset is not the full-width one" (`colcheck.py`), so merged partial sums must change results | **wrong** (DR14): only width-1 groups differ |

## Findings

### DR1. blocker: the memory model omits the nuisance phase, which becomes the peak C2 cannot refuse

Evidence. Section 2.8's `fixed` covers data, scales, record arrays, walk arrays and off-grid
arrays. It does not cover the hazard fits. `CoxHazard.fit` builds `(n, p, p)` arrays in
`_loglik_parts` (`cox.py:107`, `s2 = _tail(rs[:, None, None] * zs[:, :, None] * zs[:, None, :])`
plus `_tail`'s reversed cumsum and concatenated copy, `cox.py:92`). That happens on every
training fold and every inner fold of `select_hazard` (`cox.py:483-503`).

```text
$ python coxmem.py   (CoxHazard("interaction"), 4 covariates, p = 9)
n=50000 p=9 cox interaction fit traced peak 108 MiB = 2270 B/row, 0.8s
```

The cost scales with p². At 1m units (667k training rows) and p = 9 it is about 1.5 GB. With 20
covariates (`interaction` gives p = 41) it is about `2270 * (41/9)^2 * 667k`, roughly 31 GB. C1's
`FIXED` allowance (4 MiB, `_memory.py:48-51`) assumed this was "negligible where the guard can
refuse". With C2 the guard only refuses at very large n, which is exactly where the term
dominates. The plan's claim that "every request the baseline completes completes" stays true,
but a request C2 accepts can still exhaust memory in its nuisance phase. The guard then passes
for the wrong reason. The same section also omits the band phase. C1 models it
(`_memory.py:185`: `BAND_BUFFER` + `24 n_mult P` + `3` influence arrays), and it reads the full
`n`, so it cannot be "C1's phase model at `n = c`".

Remediation. Add a `nuisance` phase of about `k_cox * 8 * n_train * p^2`, measured per term from
`_loglik_parts` and `_tail`, where `p` is the design width of the widest library member. Add a
`band` phase at full `n`. Both enter `fixed + working`, which is what refuses. Add a C1-style
upper-bound and tightness witness for the nuisance phase at 2,000 units, with `interaction` and a
wide covariate set.

### DR2. blocker: the 1m cell can pass its memory claim for the wrong reason

Evidence. Section 6's 1m row stops "after the first 200 chunks of pass 0" and checks "peak RSS
within the predicted `fixed + working + resident`". At that point the run has not allocated the
walk's `16 n P (2L + 3)` arrays (704 MB at 1m) or the final pass's off-grid arrays (`3,200 J n`,
3.2 GB). Its resident set holds at most 200 chunks. The prediction includes all of these, about
`0.75 * 13 GiB` of resident share alone. A broken model can therefore pass by a wide margin. The
nuisance phase (DR1), which is the real risk at 1m, is not compared against a prediction of its
own.

Remediation. Compare the 1m peak per phase against that phase's own prediction: nuisance; pass 0
with the resident chunks so far; the walk arrays allocated and touched; and the off-grid arrays
allocated and filled for the 200 chunks. Fail on any phase above its prediction. Report RSS
against `fixed + working` (no resident term) for the early-stopped run.

### DR3. major: the guard cannot run where C1 runs, because `c` and `working` depend on `M_K`

Evidence. 2.4 defines `c = floor(CHUNK_CELLS / (J * M_K))`. 2.8 evaluates `working` at
`n = c, M = M_K` plus `48 c M`. `M_K` is known only after pass 0, which needs the fitted hazards.
C1's check runs "before any nuisance fit" (`engine.py:744-763`), and C1's acceptance relies on it
(refusal in 0.3 s). The `48 c M` term is also unbounded as `M_K / M` falls, since
`48 * CHUNK_CELLS * M / (J * M_K)`. With 1m units, `M = 600k` and 1% events (`M_K` about 6k),
`c = 43` and the full-grid censoring rebuild is about 1.2 GB per thread, 5 GB at `n_jobs=4`.

Remediation. Size the chunk plan from what is known before fitting:
`c = clamp(floor(CHUNK_CELLS / (J * M)), 1, n)`, or rebuild the censoring weight in row
sub-blocks sized from `M`. Then `fixed + working` is a function of `n, J, M, Q, p, L, n_jobs`
and the preflight stays before the fits. `resident` (which needs `M_K`) is sized after pass 0
and never refuses, as planned. State that `c` depends on `(J, M)` only. For restricted means
this also makes the chunk boundaries independent of the fitted learners.

### DR4. major: C2b's restricted-mean plan covers parts and plug-ins but not the direction

Evidence. 2.3 expands kept columns to the full grid only "before the same `@ rows` product". On
main's formulation, `_direction` (`_targeting.py:243-247`) builds `W(u)` and `weighted_f` as
reverse cumulative sums over the full grid. A restricted row puts weight `Delta_m(tau)` on
dropped columns, so the direction at kept columns depends on dropped columns:

```text
$ python dircheck.py
main _direction, restricted, naive gathered weights: max abs diff at K 0.5289086141913921 max abs 3.1697611486797066
X6 _direction, restricted, full-grid tail gathered: bitwise at K True
```

(A naive end-to-end reduced walk gives `max rel psi diff 0.354`, from `walkcheck.py 800 1 rmtl`.)
The tolerance witness would catch the difference, but the design as written is wrong.

Remediation. Specify the direction for weights that are not unit vectors. On X6's formulation
(which C2 will run on), compute `own` and its reverse cumsum `W` on the full grid once per step.
`W` is unit-independent and has M floats. Gather it at `K` and pass the gathered tail to
`conditional_risk`. That is bitwise (above). On main's formulation, expand `F` to the full grid
per chunk. Add a restricted-direction row to the C2b witnesses: the direction at `K` must equal
the dense direction bitwise on X6.

### DR5. major: X6's martingale blocks are not bitwise on the reduced grid or under C2's chunking

Evidence. `_multinomial_moment` sums cells inside a GEMM whose inner dimension is
`units x M` (`flat @ flat.T`). `_martingale_block` sizes its unit blocks from `M`
(`block = _PV_BLOCK_CELLS // (J*J*Q*M)`). Removing exact-zero columns, or changing the block
size, changes the bits:

```text
$ python prim.py
PV gemm full-grid vs zero-cols-dropped bitwise : False
PV gemm max rel diff : 2.4981059051639176e-14
PV blocked sum b=100 vs b=150 bitwise : False
```

2.6 says the final pass regenerates X6's blocks "so its block sums are X6's bit for bit". That
holds only if the regeneration runs on the full grid `M`, with X6's block count from the full
`M`, zero jumps at dropped columns, and survival, weight and reach carried forward. Otherwise
every switched-variance SE (X6's default) breaks the section 3 bitwise row.

Remediation. State that the predictable-variation pass regenerates each X6 block on the full
grid. Its working term is X6's `(J, P, b, M)` temporaries (about 50 MB), so add it to `working`.
Drop X6's `floored` binding-index arrays as well as the dense reach (DR18). Keep the
`variance="switched"` bitwise fixture.

### DR6. major: the resident model does not cover a ladder pass with some chunks resident

Evidence. 2.4 sizes residency at `(80J + 48) c M_K`, "during a pass with one trial". When any
chunk is not resident, `L = 4`, and the resident chunks then face up to 8 trials (4 entries and
their retries). The note does not say whether a resident chunk keeps every pending candidate and
its curves until the global decision (about `(32J + 16) c M_K` each), or recomputes the accepted
one afterwards. At 100k, about 2% of units are resident (`0.75*13 GiB / (128 * 40k)`), so this
mixed regime is the normal one.

Remediation. Specify that a resident chunk keeps only `X_{s-1}`, its curves, the direction and
the weight. After the global decision it recomputes the accepted entry's tilt and curves, one
tilt plus curves per accepted step. Alternatively, count `2L` pending candidates in `resident`.
Add a mixed-residency case to the memory tightness witness.

### DR7. major: the scheduling-invariance witness asserts what 2.5 says is false

Evidence. Section 5 requires every run under chunks of 1, 3 and 7 rows to be "equal to every
other bit for bit, including the restricted and user-learner fixtures". 2.5 itself says a
restricted `@ rows` on `c` rows is not row-count invariant, and a user learner predicts on chunk
rows. Both depend on `c` (`prim.py`, dense-weight GEMM differs at every chunk size tested).
Section 3's third row has the same contradiction. As written, the witness fails on a correct
engine, or gets weakened ad hoc during implementation.

Remediation. Split the claim. Across residency, `L`, `n_jobs` and the budget, results are
bitwise for every fit, at the canonical `c`. Across chunk size, they are bitwise for risks with
shipped learners and within section 3's tolerance for restricted means and user learners. Fix
section 3's row 3 to match.

### DR8. major: the ladder's state machine has no witness that can reach its edge branches

Evidence. The ladder reproduces `_targeting.py:432-481` from a batch of outcomes. Its error
modes include: low pairs of an unconsumed entry entering `ever`; a retry consumed in a
non-first entry; counting order at the halving cap; `max_steps` reached inside a ladder;
`length == 0` (`:436`); a non-finite trial length (`:469`); and the step carried after a doubling.
Natural fixtures rarely reach them: the assessment law at 800 units never froze in my runs
(`frozen_share 0.0`) until I set `WALK_SURVIVAL_FLOOR = 1.0`. Low pairs in an entry after the
accepted one are typically a subset of the accepted entry's, so the `ever` mutation is invisible
on fit fixtures. The "ladder edges" row says "patched walks" without saying what is patched.

Remediation. Factor the global decision into a pure function of per-entry outcomes
(`low.any`, `still_low.any`, `trial_length` and its finiteness, low masks). Test it against a
transcription of the dense loop over thousands of random scripted outcome sequences, including
the branches above and the loop caps. Keep the fit-level edge fixtures, and make each one assert
its own precondition (for example `frozen_share > 0`, `halvings >= 1`, ladder exhausted) so a
fixture that stops reaching its branch fails loudly. Add a mutation control in which `ever`
takes an unconsumed entry's mask on a scripted sequence.

### DR9. major: the user-learner witness cannot exercise the user-learner path

Evidence. Section 5 uses "a `CoxHazard` subclass that hides `hazard_factors`". Every library
member goes through `_clone`, which returns a plain `CoxHazard(learner.terms, learner.penalty)`
for any `isinstance(learner, CoxHazard)` (`cox.py:421-425`; one-member library `cox.py:473`;
several members `cox.py:503`). The fitted model therefore has `hazard_factors`, and the fit is
bitwise. The tolerance witness, the determinism probe and the threads row would all pass without
touching the user path. Separately, the dispatch rule is unspecified (`isinstance`, `hasattr`, or
an un-overridden `cumulative_hazard`).

Remediation. Use a composition-based learner that `sklearn.base.clone` can copy (`get_params`)
and that wraps a `CoxHazard` without subclassing it. State the dispatch: factors only for exact
`CoxHazard` and `StratifiedNelsonAalen` types, everything else through `cumulative_hazard` per
chunk. Assert in the witness that the user path ran (for example a call counter).

### DR10. major: the event-support rule `dlam > 0` drops nonzero negative jumps

Evidence. 2.3 builds `K` from `(dlam > 0).any(...)`. A user learner whose predicted cumulative
hazard is not monotone gives negative jumps. `_initial` does not refuse them: it checks only
`dlam.sum(axis=1) >= 1` (`engine.py:812`). Dropping such a column changes the result itself, not
just its rounding. NaN jumps are also not "> 0". Shipped learners are monotone
(`walkcheck.py`: `any negative initial jump: false`), so only user learners are exposed.

Remediation. Use `dlam != 0` (NaN counts as nonzero, or refuse non-finite jumps in pass 0). Add a
witness with a learner that puts a negative jump on an event-free column.

### DR11. major (C2c): the 2.5x thread-speedup threshold was fixed without a pilot, and the kernels scale about 1.9x

Evidence. Section 6 fixes "wall ratio at least 2.5 on the lower 95% bound" for `n_jobs=4` at
32k. A micro-pilot of the chunk kernels (`tilt_jumps` + `curves` on 2 MiB slices, 32 chunks):

```text
$ python thrscale.py
n_jobs=1: 0.302 s per 32 chunks
n_jobs=2: 0.202 s per 32 chunks
n_jobs=4: 0.159 s per 32 chunks
```

That is 1.9x on four vCPUs, from memory bandwidth and per-call temporaries. Plan 2.2 sizes pairs
from a pilot ratio. A pilot at about 1.9x against a 2.5 threshold has no `n`, so the claim would
be REVISE after the runs.

Remediation. Run a 5-pair pilot of a 32k pass before fixing the threshold (procedure: no
threshold chosen after acceptance results). Consider preallocated `out=` buffers per worker.
Alternatively, restate C2c's claim as the 100k wall-time bound alone.

### DR12. minor: "a tilt of a zero jump stays zero" fails when `exp` overflows

Evidence. `prim.py`: `tilt of zero jump at increment 710 : nan` (`inf * 0`). In the baseline, a
dropped column whose `|step * direction| > 709.78` produces NaN jumps. That makes the trial NaN,
`low` False (`NaN < floor`), the trial length non-finite, and the step halves
(`_targeting.py:469`). The reduced grid never computes that column, so it can accept instead.
This needs overflow at a dropped column but not at the neighbouring kept ones, so it is rare.

Remediation. The direction at a dropped column `m` is computable bitwise from gathered kept-column
values (`W[k']`, `F[k]`, `S[k]`) and the full-grid weight that the chunk already rebuilds, at
`O(J c M)`. Flag a pair whose dropped-column increment overflows as the baseline would, or state
the exception in section 3 and count it in the replay.

### DR13. minor: pass-0 refusal precedence must match `_initial`'s order

Evidence. The baseline checks the combined jump over all units before the survival floor
(`engine.py:812, 820`). A chunked pass 0 that raises at the first failing chunk can raise the
survival error where the baseline raises the jump error. Section 3 promises bitwise refusals.

Remediation. Collect per-check flags over every chunk and raise in the baseline's order. Add a
witness with both failures in different chunks.

### DR14. minor: the reason given for rejecting merged reductions is wrong (Q4)

Evidence. `colcheck.py` breaks at the first failing group size and reports only `g 1` and
`g 199`. The latter's remainder group is one column wide. Groups of 2, 3, 8 and 50 columns are
bitwise. A row-sequential accumulator carried across chunks reproduces numpy's axis-0 sum and
mean exactly for `P >= 2`:

```text
$ python merge.py
n=1000003 P=200 carried row-sequential accumulator == full axis-0 sum/mean: True
(all of n in {999, 1e5, 1000003} x P in {2, 4, 12, 200}: True)
```

Full arrays remain the safe choice, since this relies on numpy's reduction order, and `sigma`
needs `psi` first. The stated reason should still be corrected. The off-grid peak can halve
(DR answer Q4).

Remediation. Correct 2.5, section 4 and the evidence README.

### DR15. minor: the restricted-mean GEMM depends on OpenBLAS's thread count, which C2c must not change

Evidence. The same `(300, 6000) @ (6000, 3)` GEMM gives different bits at `OPENBLAS_NUM_THREADS`
1 and 4 (`thr.py`: `dense gemm OPENBLAS 1 vs 4 threads equal: False`). At a fixed setting,
concurrent calls from four Python threads match (`True`). A C2c implementation that limits BLAS
threads inside workers (`threadpoolctl`) breaks restricted-mean `n_jobs` invariance whenever the
environment runs OpenBLAS with more than one thread. CI's thread variables would hide it.

Remediation. State that workers do not change BLAS settings. Run the `n_jobs` witness once with
`OPENBLAS_NUM_THREADS=2`.

### DR16. minor: StratifiedNelsonAalen tables are `cells x M` and can be `(n, M)`

Evidence. 2.2 stores `curves (cells, m)` per fold, arm and cause. Storage is counted as
`8 (J + 1) M` per fold. With `by` on a column with many values, `cells` approaches `n_train`.
SNA prediction is row-wise exact (`cox.py:380-390`), so per-chunk prediction is bitwise anyway.

Remediation. Count `cells x M` in `fixed`, and use the per-chunk path when it exceeds a share of
the budget.

### DR17. minor: witness gaps

- Bounded growth (1k to 2k, ratio at most 2.5) is dominated by the constant chunk working set.
  At the default `CHUNK_CELLS` that is about `172 * 2^18 = 45 MB` (C1 per-cell model x one
  chunk), so one leaked `(2, n, M)` array (38 MB at 2k) still gives a ratio near 1.5. Run it
  with a small patched `CHUNK_CELLS`. The tightness row does catch such a leak.
- Plan 2.1 M3's mutation control (drop one array from the prediction, "predicted >= measured"
  must fail) is not named. Name it per phase, including the new full arrays.
- The C2b witness needs a mutation that drops a column with positive hazard and no event, and
  one that drops a target column, beside the dropped event column.
- The dense reference is "built from the same kernels". A kernel edit in the PR moves the
  oracle with it. Anchor it with committed output hashes of a few fixtures computed at
  `b2cc2573`.
- "No budget leak" should use two budgets that give different `R`, one with all chunks resident
  and one with none.

### DR18. minor: X6's `floored` index arrays can be `O(n M)`

Evidence. X6 keeps `np.nonzero(product < floor)` and the ratios through the walk: three
`int64` index arrays plus one float array, 32 bytes per binding cell (X6 diff, `engine.py`
`floored`). Where the floor binds late for many units, that approaches an `(n, M)` array.
2.6 removes the dense reach but does not mention `floored`.

Remediation. Regenerate binding from the censoring source per block and keep no index arrays.

### DR19. minor: the replay term and the cost table understate the work

Evidence. 2.4 and 2.9 count `S (S - 1) / 2` replayed steps. The final pass also replays `S`
steps (2.6), so the total is `S (S + 1) / 2`. A ladder used up adds a further pass with its own
replay. The full-grid weight rebuild (`O(n M)` per pass) is named but left out of the table.

Remediation. Correct the formula. Add the rebuild to the table, or state the table's scope.

### DR20. minor: plan and benchmark deviations not justified

- Plan 3.3 says "C2 starts after X6 PR A merges". Section 7 says "whichever merges second ports
  the other". Record the coordinator's or Eric's decision, or follow the plan. If C2 merges
  first, DR5's full-grid regeneration becomes X6's porting burden.
- Plan 2.2's small-data control is 10k. The plan uses 1k without a reason (10k's baseline needs
  about 10.3 GB of the 13.1 GiB budget). State it.
- The 300k row has no pass or fail limit. Label it a measurement. Do not state "300k an
  overnight run" (2.9) in docs unless measured.
- The C2b and C2c 32k pair cells (each pair about `2 x 740 s` in replay mode by 2.9's per-cell
  cost; 12+ pairs) need runner-thread budgets.

### DR21. minor: near-tie selection for the restricted replay misses two thresholds

Evidence. Section 7 selects keys whose trial was near `trial_length >= length` or whose final
statistic was near `cutoff`. Under the tolerance contract, the freeze test (`survival < floor`,
`_targeting.py:451`) and the off-grid test (`|score| <= cutoff * sigma`, `engine.py:1051`) can
also flip.

Remediation. Include keys within `1e-9` relative of those two thresholds.

### DR22. minor: facade `n_jobs` semantics

Evidence. 2.10 maps `Runtime.n_jobs` to an `int` with default 1. The facade's runtime can carry
`-1` or `None`. Study workers multiplied by threads oversubscribe, and `working` scales with
`n_jobs`.

Remediation. Define the mapping (`-1` gives `os.cpu_count()`, capped by the guard), and state that
the facade's `--jobs` process count multiplies it.

### DR23. nit: `K` names two things

`K` is the number of target times (`16 n K` record arrays, plan 2.8) and the event-support set
(2.3). Rename the set, for example `G`.

### DR24. nit: units in `fixed`

"the data and design (`n (p + 4)`)" omits bytes and C1's factor of 3 copies
(`_memory.py:160`: `F8 * n * (p + 4) * 3`).

## Checks with no finding

- Subject separability and every global quantity: no finding beyond DR12 and DR13.
- Seeded-fit invariant: given DR7's corrected contract, no record, warning or status reads
  budget, `R`, `L` or `n_jobs`. The only budget-dependent outcome is C1's existing refusal.
  No finding.
- X6 kernel port (`conditional_risk`, `_after`, new `evaluate`, `_direction(..., dlam)`) is
  row-local and C2b-safe for risks. Plug-in covariance on full plug-ins is bitwise. No finding
  beyond DR4, DR5 and DR18.
- Risk-only study replay (50 keys per gated cell, bitwise): right and sufficient. No finding.

## Answers to the open questions

- **Q1 (no compute refusal).** Agree: a refusal on forecast time would refuse a well-posed fit by
  a machine-dependent guess. The one `INFO` record is not enough for a fit of hours: log one
  `INFO` record per pass (kind, step, elapsed, replayed steps), state the
  `S (S + 1) / 2` replay term and `max_iter`'s effect in the docs, and let part I's preview
  report `n M_K` and the chunk count. No refusal.
- **Q2 (retuning `L`, `RESIDENT_SHARE`).** Yes, before acceptance runs only. Both are
  results-neutral by the scheduling witness. Retune from a recorded pilot, write the values and
  reason into the plan revision, and freeze them before the first acceptance pair. Never retune
  after seeing acceptance results.
- **Q3 (keep C2c).** Keep it in C2 as its own component and second PR, as section 9 allows. It is
  bitwise by construction once DR15 holds, and the 100k fit is compute-bound. Fix its threshold
  from a pilot first (DR11). Ship C2a and C2b without waiting for it.
- **Q4 (off-grid full arrays).** Keep a full array, but one, not two. Accumulate `score` and `psi`
  with a row-sequential carried accumulator, which is bitwise on this numpy (DR14, `merge.py`).
  Store `parts + plugins` in one `(n, 200J)` array, and form `influence = s - psi` and its square
  in place. That is the same arithmetic as `(parts + plugins) - psi`. The peak is `1,600 J n`
  (1.6 GB at 1m, J = 1). If the carried accumulator is adopted, the bitwise witnesses guard it
  against a numpy reduction-order change. If not, keep the two arrays and correct the rationale.
  Either way, the guard counts the term, and at `J = 3` and 1m it dominates `fixed`.

## Re-review of rev 2

**Verdict: C2a READY, C2b READY, C2c REVISE** (plan-review stage, rev 2 of 2026-11-15). Every
review-1 finding is adopted and placed where it belongs. Rev 2 introduces no blocker. C2a and C2b
may start implementation, with R1's witness change recorded in the plan when implementation
begins; it does not need another review. C2c stays REVISE until its second-PR plan says how
results are reduced in canonical order under threads (R2). Its wall-ratio threshold is already
deferred to a pilot.

Counts: blocker 0, major 2, minor 6, nit 1.

Same code (`b2cc2573`), same X6 head (`2221f6b3`), same scratch scripts. No new runs were needed:
each new finding below follows from rev 2's text and the code already cited.

### Adoption of review 1

| finding | adopted? |
| --- | --- |
| DR1 nuisance and band phases | yes (2.8, section 5 nuisance fixture and mutation). Treatment-model term left unquantified (R7) |
| DR2 1m per-phase gate | partly: per-phase comparison and no resident term, yes; when the walk and off-grid arrays are allocated relative to the nuisance window is unspecified (R6) |
| DR3 `c` from `M`, guard before fits | yes (2.4, 2.8). Two size claims are false above about 440k units (R5) |
| DR4 restricted direction | yes (2.3 (b), witness row) |
| DR5 X6 blocks on the full grid | yes (2.6, 2.8 working). Assembling blocks that span several chunks is not specified (R8) |
| DR6 resident recompute | yes (2.4: `(48J + 32) c M_G`, recompute of the accepted tilt and curves; the mixed regime is in the tightness row) |
| DR7 contract split | yes (section 3 rows 3 and 4, two witness rows) |
| DR8 `ladder_decision` | yes (2.4, scripted test, mutation control, precondition asserts) |
| DR9 user-learner witness and dispatch | yes (exact-type dispatch, composition learner, call counter) |
| DR10 `!= 0` | partly: `!= 0` and the witness, yes; refusing non-finite jumps is a new refusal outside the contract (R4) |
| DR11 C2c threshold | yes (pilot first, second PR) |
| DR12 overflow | partly: the scheme is right in kind; its bound and how it feeds the decision are underspecified (R3) |
| DR13 refusal order | yes |
| DR14 rationale | yes (2.5, section 4). The off-grid accumulator it enables is not guarded (R1) |
| DR15 BLAS settings | yes |
| DR16 SNA tables | yes (`cells <= c`, else per-chunk prediction, bitwise) |
| DR17 witness gaps | yes (all five) |
| DR18 `floored` | yes |
| DR19 replay count | yes |
| DR20 deviations | yes (coordinator's order decision recorded; 1k control justified; 300k a measurement; runner budgets) |
| DR21 near-tie selection | yes |
| DR22 facade `n_jobs` | yes (R9 nit on `os.cpu_count()`) |
| DR23, DR24 | yes |
| Q1-Q4 | yes (section 10) |

### New findings

#### R1. major (C2a): no witness can catch a wrong order in the off-grid carried accumulator

Evidence. 2.6 forms the off-grid `score` and `psi` with row-sequential accumulators carried across
chunks. It says "the bitwise witnesses guard the carried accumulator". The only public output is
`off_grid_share`, a count of `|score| <= cutoff * sigma` over the informative targets
(`engine.py:1048-1052`). A last-bit difference in `score` or `psi` changes that count only at a
near-tie. A wrong accumulation order (for example per-chunk sums added together, or numpy's
reduction order changing) therefore passes the bitwise witness on every fixture without a near-tie.
Review 1 showed the order matters only in the last bits (`merge.py`), which is exactly the size
this witness cannot see. Section 3 promises `off_grid_share` bitwise.

Remediation. Add a test-only hook that returns the off-grid `score`, `psi` and `sigma` vectors.
Compare them bit for bit with the dense reference's on the bitwise fixtures. Add a mutation
control that accumulates per-chunk sums (`acc += rows.sum(axis=0)`) and must fail that comparison.

#### R2. major (C2c): reductions in canonical order under threads are not specified

Evidence. With `n_jobs > 1`, chunks finish out of order. The off-grid accumulator (R1) is
bitwise only when rows are added in canonical row order. X6's martingale blocks (DR5) are fixed
unit ranges that span several chunks (R8), so they also need rows in canonical order. 2.10 says
"each chunk writes only its own rows … and the global reductions run after the pass", which is
no longer true for either. A thread-completion-order accumulator would make `off_grid_share` and
switched SEs depend on scheduling. Under R1's gap, the `n_jobs` witness would not see it.

Remediation. In the C2c plan, specify an ordered commit: a finished chunk's accumulator rows and
block rows wait until every earlier chunk has committed. Count the buffered out-of-order chunks
in `working`, bounded by the pool's queue depth. Run R1's internal comparison at `n_jobs=2`.

#### R3. minor: the DR12 overflow scheme needs a rigorous bound and must feed the decision per pair

Evidence. On X6's formulation, `|shared| <= max|W|` follows from `0 <= H_j` and the sum over
causes being at most one. So `|step * direction| <= step * w_max * 2 max|W|` holds on the dropped
columns. On main's formulation, `shared` is computed by cancellation divided by `S` (X6's
docstring: it "loses every digit"), so the computed value can exceed the mathematical bound. Rev 2
also says the scheme "marks the trial non-finite". In the baseline, an overflowing pair has NaN
jumps, `low` False for that pair, and NaN parts. The `low` and retry branches run before the
trial-length test (`_targeting.py:451-469`). A whole-trial flag checked before the low test would
skip a retry and its `ever` update.

Remediation. Use the bound with a safety factor (for example `2x`), since the exact check that
follows decides. Express an overflow as that pair's NaN `parts`, `plugins` and survival row (so
`low` is False), fed through `ladder_decision` unchanged. Add a scripted case and a fit case where
the overflow coincides with low pairs elsewhere.

#### R4. minor: refusing non-finite initial jumps is a new refusal outside section 3

Evidence. 2.2 and 2.3 refuse non-finite jumps in pass 0. The baseline has no such check: NaN
fails both `>= 1.0` and `<= SURVIVAL_FLOOR` (`engine.py:812, 820`). A Cox scale `exp(lp)` that
overflows (coefficients at a monotone-likelihood boundary) times a zero baseline gives NaN, and
the baseline then completes with NaN estimates. Section 3 promises bitwise refusals and that
"every request the baseline completes completes".

Remediation. Either declare the refusal as an intentional exception in section 3 (message, error
class, a witness, and a line in the docs' refusal table), or treat non-finite as nonzero (keep the
column, as `!= 0` already does for NaN) and refuse nothing new.

#### R5. minor: two size claims fail once `J * M > 2^18`

Evidence. With `c = clamp(floor(2^18 / (J M)), 1, n)`, `c = 1` once `M > 262,144 / J`, which is
`n` above about 440k on the assessment law for `J = 1`. At 1m, `M = 600k`, so one slice is
`J * 4.8 MB`, not "about 2 MiB". The rebuild is `48 * 600k = 28.8 MB`, not at most
`48 CHUNK_CELLS / J = 12.6 MB` (2.4). The guard's formula `48 c M` stays right. At 100k, `c = 4`,
and at 32k, `c = 13`, so per-chunk Python overhead is no longer negligible against 2.9's dense
per-cell costs. The 1m hook's "200 chunks" is 200 units.

Remediation. Correct both statements. Record the per-pass Python overhead (chunk count times
per-call cost) in the 16k and 32k per-pass timings before the 100k estimate is recomputed. State
the 1m hook's unit count.

#### R6. minor: the 1m gate's phase windows are not defined

Evidence. The 1m row allocates the walk and off-grid arrays "at start". If that is the fit's
start, the nuisance window contains about 2.3 GB of arrays the engine never holds then
(`16 n P (2L + 3)` plus `1,600 J n` at 1m). Phase RSS is also undefined: VmRSS is a process level,
not a per-phase quantity.

Remediation. Allocate and touch those arrays after the nuisance end marker. Define each phase's
reading as the peak VmRSS inside its stage window minus the level at the window's start, compared
with that phase's predicted increment.

#### R7. minor: the treatment model's nuisance term is unquantified

Evidence. 2.8 adds "plus the treatment model's fit" with no formula. The default selects between
two logistic models by cross-validated log loss (`engine.py:319-321`). Its memory is `O(n p)`
with an unstated constant, and the guard needs a number.

Remediation. Measure it as `k_g F8 n_train p` at 2,000 units, as for `k_cox`, and add it to the
nuisance witness. State that a user treatment learner is not counted, as for hazards.

#### R8. minor: X6 blocks span chunks; their buffer is not specified

Evidence. X6's block is `_PV_BLOCK_CELLS // (J^2 Q M)` units, about 50 at 100k (`J = 1`,
`Q = 2`, `M = 60k`). `c = 4` there, so a block collects about 12 chunks of full-grid rows (jumps,
survival, incidences, `rho`) before `_multinomial_moment` runs. Rev 2 counts X6's
`(J, P, b, M)` temporaries but not the input buffer of `b` full-grid rows.

Remediation. Specify the block assembly (chunks in canonical order filling the current block) and
add `(J + 3) F8 b M` to `working`.

#### R9. nit

`os.cpu_count()` (2.10) reports the host's CPUs, not the container's quota. Use the cgroup quota,
as `available_memory()` does for memory. `T` now names both the target count and the engine's time
array (`engine.py:684`). Any other letter avoids the clash.
