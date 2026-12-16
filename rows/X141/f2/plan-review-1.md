# Review 1 of `rows/X141/f2/plan-fable.md` (X154-F2 speed: homotopy path, stages A-C)

Reviewed 2026-12-16 against `cleverly-tmle` `f152f0ce` and the plans branch `claude/x141-f2-plan`.
No repository was modified. My probes are in
`/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/f2review1/work/`:

- `h3.py` is a byte copy of `rows/X141/f2/homotopy_prototype.py`, which is identical to the
  scratch `homotopy3.py`.
- `harness.py` and `fuzz.py` patch `_RLoss.path` with the prototype and run
  `select_working_model` both ways on random designs. Logs: `fuzz1.log`, `fuzz2.log`,
  `fuzz3.log`, plus an earlier seed-0 run.
- `mut.py` and `m_*.py` are the six mutation controls of plan section 8.2. `drops.py` locates the drops.
- `mem.py` measures the tracemalloc peak of one path. Log: `mem10k.log`.

**Verdict: amend.** 0 blockers, 4 majors, 8 minors, 5 nits.

The core idea is sound. Proposing with the homotopy, certifying with today's
`_optimality <= _slack` and `_lasso`, and checking the path tolerance keeps the acceptance rule
exactly as it is today. On 126 random selections across 7 design families, the prototype never
changed a chosen penalty index on a design whose final problem is free of exact dependence. The
majors are about four things: the memory claim, the power of the tests, the handling of
non-unique solutions, and stage C. All can be fixed in the plan text and the tests, without
reworking the algorithm.

## What I checked and found sound

- **Knot formulas (3.1 steps 1-5).** The direction is `w = G_AA^{-1} s` with
  `dc_A/d(-lam) = w` and `dr_I/d(-lam) = -v`. The two entering branches,
  `(lam - r)/(1 - v)` and `(lam + r)/(1 + v)`, are correct, as are the leaving time `-c/w` when
  `cw < 0` and the drop residual `r = s lam`. The grid candidate is the fixed-support solve. It is
  exact on its support, and `_optimality` checks it against the full Gram, so drift of the factor
  costs time, never acceptance.
- **Unpenalized columns.** The homotopy works on the Schur complement `_RLoss.__init__` builds
  (Frisch-Waugh). It never sees the `k` unpenalized columns. `coefficients()` recovers them
  unchanged. Nothing in the plan breaks this (but see nit 3).
- **Fold grids start below or above the fold's own `lambda_max`.** Fold paths use the full
  problem's grid. The prototype starts at the fold's `max|b|`. If `grid[0]` is above it, the
  candidate is exactly zero and resetting `lam = target` is harmless. If `grid[0]` is below it,
  knots are taken down to `grid[0]`. Both cases are correct.
- **Equivalent acceptance.** `_feature_sign` returns a start that already meets the slack
  unchanged (its `settled` test is the same predicate as `_optimality <= _slack`). Accepting a
  passing candidate without calling `_lasso` is therefore identical to calling it.
- **Rank deficiency with continuous columns.** In my probes (`wide`, `q` up to 266 on fewer
  rows) the active set stays at or below the rank with 0 bails, and the risks equal today's to
  about `5e-14`. This matches T13 Lemma 3/4: general position, not full rank, is what the path
  needs.
- **Stage B algebra.** Centring each fold on the all-rows reference projection is a shift
  inside the unpenalized span, and the existing Schur subtraction removes it exactly. The spread
  identity `sum w (x - c)^2 - W (mean - c)^2` holds for any constant `c`. Per-T ranges come from
  the per-fold ranges. Factoring the kept `n x k` unpenalized columns per T keeps the
  collinearity refusal bit-identical. The design is correct (but see minor 4).
- **Measured speed.** On `cap/n10kp20/prob10.pkl` (q = 2,856) the prototype took 53 s on the
  loaded box, with 4,173 knots and 0 bails, which is consistent with the plan's 34-42 s
  unloaded. On `cap/n1000p20/prob1.pkl` it took 5.1 s and the knot count was exactly 1,561, as
  the plan reports.

## Majors

### M1. The new memory peak is not an upper bound for the design described (sections 3.4, 4)

Section 3.4 says each path costs `3 q^2` (Gram, `L`, `GI`), the solving phase becomes
`4 q^2`, and "the prediction can only fall". I measured the prototype with tracemalloc, with
the Gram not counted:

| problem | peak above `G` | total with `G` |
| --- | --- | --- |
| q = 799, `a` at most 639, no restart | 2.76 `q^2` | 3.8 `q^2` |
| q = 799, 10 forced restarts | 3.60 `q^2` | 4.6 `q^2` |
| q = 2,856, `a` reaches 2,855 | **3.99 `q^2`** | **5.0 `q^2`** |

There are three causes:

1. `_grow` allocates the new `L` (`cap^2`) and `GI` (`q x cap`) while the old ones are still
   referenced. Near saturation that is about `4 q^2` beside `G`.
2. `rebuild` holds `G[ix_(idx, idx)]`, the `dpotrf` output, `np.tril` of it, the new `L` and
   `GI`, and the `G[ix_(inactive, idx)]` temporary. That reaches about `5-6 q^2` at
   `a` close to `q`, even if the old `L` and `GI` were released first as 3.4 proposes.
3. The plan does not say which `_ActiveCholesky` the fallback `_lasso` receives. Today one
   factor lives for the whole path. If it survives a fallback, its `upper` (up to `q^2`) sits
   beside `L` and `GI` for the rest of the path.

Test 10's tightness fixture (p = 14, 400 selection rows) never drives `a` near `q`, so it
would not see any of this.

Fix:
- Specify the buffers so the bound holds by construction. Allocate `L` as a full `q x q`
  Fortran array and `GI` once (no growth), or grow in place with at most one transient column
  block. Factor into the `L` buffer with `overwrite_a`. Pass `factor=None` to the fallback
  `_lasso`, or delete the path's factor after it.
- Then write the lasso term from the measured buffers. Until the implementation is measured,
  keep today's `5 q^2` searching term, not `4 q^2`.
- Add a memory witness at a saturating fixture (final `a >= 0.95 q`, q about 300) with one
  forced restart. Assert that its tracemalloc peak stays within the new term less `G`.
- In 4, restate stage B's `(K/2 + 4) q^2` from the corrected per-path figure.

### M2. Several mutation controls of section 8.2 cannot fail as written

Every grid candidate is recomputed by `refresh` (a fixed-support solve, with `u` and `r`
recomputed). This removes any trajectory error between grid points unless the error changes
the support at the next grid point. That is the CLAUDE.md "terms that vanish" trap. I ran the
six controls on three correlated fixtures (q = 60, 400 rows):

| mutation | fixture with a drop followed by a knot (seeds 0, 2) | fixture with a drop but no later knot in its segment (seed 1) |
| --- | --- | --- |
| re-entry bar off | **identical to unmutated** | **identical** |
| `u` rotations skipped | 1 raw miss | **identical** |
| dropped `r` wrong sign | 1 raw miss | **identical** |
| second entering branch off | 23-26 misses | 23 misses |
| leaving test off | 1-2 misses | 1 miss |
| no swap-with-last | 8-11 misses | 8 misses |

- **The re-entry bar is not load-bearing in exact arithmetic.** After a drop the column's
  `s v_j > 1`, because the column moves inside the band. Its entering denominator is then
  non-positive and it gets no time at all. The plan predicts that "the knot cap must end the
  homotopy (a bail)", but nothing happens.
- **The `u`-rotation and drop-sign controls depend on the fixture.** The stated witness ("a
  drop followed by at least one knot") makes detection likely, not certain. A wrong direction
  can still reach the right support, and `refresh` then repairs it.

Fix:
- Have `_homotopy` optionally return a knot trace: `lam`, the active list, the signs and `c_A`
  at each knot. The unit tests then assert the knot invariants at every knot:
  - `c_A` equals `G_AA^{-1}(b_A - lam s)` to `1e-10` relative;
  - `|r_I| <= lam (1 + 1e-10)`;
  - `sign(c_A) = s`.
  Each mutation control must then show a violated knot invariant, or a different knot sequence
  from the unmutated run, rather than a missed raw grid candidate.
- For the re-entry bar, either build a witness where `s v_j = 1` exactly (a tie), or delete the
  bar and its control. Test the knot cap separately by patching it to a small number.

### M3. Non-unique solutions: the argument is incorrect, and C1 has no diagnosis category for them (sections 7.2, 7.5, 9 risk 2)

- **Rank deficiency is not non-uniqueness.** Risk 2 says "the 1,000 cell is" in the
  non-unique regime because the fold Gram has rank 639 < 799. By T13 Lemmas 3 and 4
  (`sources-solver.md` section 4), uniqueness needs general position, not full rank. The
  1,000 cell's continuous covariates give unique fold solutions almost surely, which is why its
  selections did not move. Nothing has shown that the solver's choice among optimal solutions
  is harmless.
- **The live case is exact dependence on a fold's training rows.** Examples are indicator
  levels from `WorkingBasis` for discrete covariates, duplicates, and sums. The full-row
  collinearity screen does not remove dependence that exists only on a fold's training rows.
  My fuzz shows the effect:
  - On a design with exact sums and duplicates, the chosen index was equal but the selected sets
    differed, with a coefficient gap of **0.84** norm-relative (`fuzz1.log` line 11).
  - On a binary design with duplicates, the gap was **4.2e-2** (line 37).
  - On fold problems, risks moved by up to `9e-9` relative.

  An equally optimal fold solution changes the held-out predictions by O(1) on rows where the
  dependence breaks. A flip of this kind would show a risk gap far above `1e-10`.
- **C1 has nowhere to put such a flip.** C1 step 5 tests near-ties ("two risks within `1e-10`
  relative and both points optimal"), then a replay. A non-uniqueness flip would fall through
  both to "study moved" with no cause.

Fix:
- Rewrite risk 2. The regime is dependence on the training rows of a fold or of the final
  problem, not rank deficiency.
- Add a C1 diagnosis step between steps 1 and 2: "different optimal solution". At the fold or
  final problem of the flipped call, both solutions meet the slack, their fits `Gc` and l1 norms
  agree to `1e-10` (T13 Lemma 1), and their coefficients differ. The cause is then
  non-uniqueness, and the regeneration route applies with that cause named.
- Cite the evidence that the registered studies are not in that regime: continuous laws (normal
  and uniform covariates), fold rows above the widths, and part 1's 52,400 calls matching an
  independent solver.
- Add one unit test on a dependent fixture. It should assert that both codes' solutions are
  certified, that the fits are equal, and that the docs sentence ("returns whichever solution it
  reaches") is the stated behaviour.

### M4. Stage C's memory term and its bit-identity are not established (section 6)

- **Memory.** `map_parallel` runs `items = list(payloads)` (`utils/parallel.py:162`). Since
  "the parent builds the moments", the parent then holds all `K` fold Grams (`K q^2`) at once.
  joblib's auto-memmapping also dumps every array over 1 MB to a temporary folder, usually
  `/dev/shm`, which is RAM. `(3w + 2) q^2` counts neither. Count `K q^2` plus the dump copies,
  or dispatch lazily (payloads built on demand, or one fold in flight per worker).
- **Bit-identity.** "Each path is deterministic" is necessary but not sufficient. A worker
  receives unpickled or memmapped arrays with a different alignment, and some BLAS builds (MKL
  without CNR) choose kernels by alignment. The repository's invariant is "bitwise invariant
  across `n_jobs` only at an integer setting", tested by `tests/unit/test_threads_per_fit.py`.
  Stage C must join that test with a fixture of `q >= 1,000`, or a test-only lower gate.
- **C1 never runs stage C.** The studies' widths (q up to about 150) are below the
  `q >= 1,000` gate, so C1 is no evidence for it.
- **Worker returns.** Workers must also return `inexact` and `worst`, which the plan omits.
- **Errors.** A `_not_optimal` refusal in a parallel run can surface from a later fold first.
  Specify fold-ordered error reporting so the refusal text equals the serial run's.

## Minors

1. **Bail and rebuild cycles on discrete designs.**
   - The plan reports 0 bails on three degenerate fixtures. On binary designs with duplicated
     columns, my fuzz shows 1-310 bails per selection, with an `O(a^3)` rebuild attempted at
     every grid point after each bail.
   - The homotopy was then slower than today in 5 of 126 selections: 2.38 s against 1.67 s,
     0.30 against 0.22, 0.70 against 0.31, 1.91 against 1.43, 0.63 against 0.54.
   - When the cap ends a path, the rest goes to warm-started feature-sign, which is the
     stall-prone route LARS was added for.

   Fix: add a per-path bail budget (after `B` bails, stay on the fallback route for the rest of
   the path) and count rebuilds in the counters. Report cap hits and bails in C2.
2. **Pre-flight and replay design (7.3, 7.5).**
   - The pre-flight is a good cheap gate, but it needs a stated pass rule (complete for its
     shard, every call matching, no failure) and a stop rule (any mismatch stops the full run
     until diagnosed).
   - State the per-scenario coverage of a 1-in-50 shard. Selective gets about 48 replicate
     pairs.
   - Record per-call route health: the share of raw candidates passing, bails, restarts and
     polish steps. A homotopy that silently fails every candidate would still pass C1 while
     the speed path is dead.
   - Run the smoke before the pre-flight.
   - Step 5's replay "with the knot cap set to 0, which is today's route without its LARS
     starts" is not today's route. Replay against `f152f0ce`'s `select_working_model` from a
     worktree, which also locates the change.
3. **Collateral edits are not listed.**
   - `tests/unit/test_weight_calibration.py:1178` pins `("_lars_starts", "width")` in the
     division roster, and the homotopy adds new divisions there.
   - `tests/unit/test_atmle_streamed.py:335-354`, `727`, `859` and `996` patch
     `_STALLED_STEPS`, `_LARS_STEPS_PER_COLUMN` or `_lars_starts`.
   - `tests/studies/_atmle_laws.py:857` has a stub with a `lars_columns` keyword. That edit is
     free, since module hashes are not gated.
   - `docs/references.md` mentions LARS (check whether the entry is still cited), as does
     `docs/technical-reference/adaptive-tmle.md`.
   - Test 10's fixture forces LARS through `_STALLED_STEPS = -1`.

   List all of these in section 8.
4. **Stage B numerics.**
   - The spread difference `sum w (x - ref)^2 - W_T (mean_T - ref)^2` can round to a small
     negative or positive value where today's centred sum is exactly 0 or tiny. `sqrt` of a
     negative gives NaN, and `~(scale > 0)` then drops the column. A tiny positive keeps a
     column today drops.

     Fix: clamp at 0, and add a witness of a column constant on one training set but not on
     the others.
   - The cancellation in `cross_T` is larger with reference centring than with self-centring.
     Add a test that bounds `G` against today's at `1e-12` on a fixture whose fold means differ
     strongly.
5. **Section 5's reasoning has gaps.**
   - "With zero-cost paths the cell would still miss 300 s" holds without stage B, at about
     400 s. With stage B the non-path parts are about 287 s, inside the bar, so the claim must
     rest on the path floor alone.
   - Two cheap levers are dismissed without measurement:
     - BLAS threads for wide paths only. At `a` of 2,000-2,800, `dtrsv` and the `GI` product
       are bandwidth-bound. X154-F3's stalls were small solves, so a width-gated thread count
       is an alternative to stage C's process pool.
     - glmnet's early path stop. "Would probably not help" can be checked on the captured
       10,000 problems by computing the deviance change along the path.

   Measure both before putting the decision to Eric.
6. **Evidence provenance.**
   - The whole-fit equality evidence (1,000 and 10,000) ran `homotopy2.py`, but the committed
     prototype is `homotopy3`. Rerun at least the 1,000 whole fit with the committed prototype,
     or with the implementation, before claiming equality.
   - The plan says the scratch prototypes and captures are "in the folder of this file", but
     `rows/X141/f2/` holds only `homotopy_prototype.py`. The captures are in non-durable
     scratch. Correct the pointer, and note that the captures are not durable.
7. **Robustness steps the prototype lacks.**
   - The plan's bail on non-finite numbers is not in the prototype. A NaN `delta` sets `lam` to
     NaN, the loop exits, and `refresh` then produces a NaN candidate. `_lasso` from a NaN
     start can end in a refusal where today succeeds.
   - There is no check that an entering column's `w_j` has its sign `s_j`. A wrong sign
     (possible at near-ties) runs undetected to the next grid point, because `c_j = 0` defeats
     the `c w < 0` leaving test.

   Fix: add both checks as bail conditions, and add a non-finite injection test to test 3.
8. **Test 7 does not guard the source of the speed.** It counts knots, bails and restarts. It
   cannot see a regression in the per-knot cost from section 3.2, such as a copied
   `L[:a, :a]` view or a refactorization per knot, which would bring back most of the time.

   Fix: count factorizations and buffer reallocations in the counters, and assert in one test
   that the direction solve reads an F-contiguous buffer without a copy.

## Nits

1. The plan's 3.1 step 2 says "the smaller non-negative of" the two times, but the prototype
   clamps a negative time to 0. That is how a rounding violation enters at once. State the
   clamp.
2. Cite T13 (Lemmas 3 and 4, and section 3 on `rank(X) < p`) for why the EHJT step is valid
   when the Gram rank is below `q`. EHJT assumes linearly independent columns, and the 1,000
   cell is outside that assumption.
3. State in 3.1 that the homotopy runs on the partialled-out Schur complement, so the
   unpenalized columns need nothing.
4. A knot within the slack above a grid point gives the homotopy candidate a column with a
   coefficient of about `1e-12`, which feature-sign's `penalty + slack` entry rule would
   exclude. That can change `selected` at the final path. The probability is negligible (about
   `1e-10` per grid point). Mention it in 7 as a rounding-tie case.
5. The `inexact` counts differ on near-duplicate fixtures (for example 0 against 4, and
   71 against 14). The plan's "inexact 0 everywhere" holds only for the C2 fits. No test pins
   it, but test 13's statement should hold only on clean data, as it does today.

## Answers to the seven questions

1. **Homotopy correctness.** The formulas are correct. Ties and dependence are left to bails
   and the certifier, which is safe but can cycle (minor 1). Rank deficiency is fine under
   general position (nit 2). The unpenalized columns need nothing (nit 3). The prototype lacks
   the non-finite and entering-sign checks (minor 7).
2. **"Results do not move".** The certification is the same predicate and the same tolerances,
   so every grid point is certified exactly as today. For unique solutions the residual
   movement is rounding, and C1 covers it. Non-unique solutions are misdiagnosed and have no C1
   category (M3).
3. **C1 rerun.** The rule and the attribution baseline are right. The pre-flight needs pass and
   stop rules, coverage figures and route-health counters, and the replay should use
   `f152f0ce` (minor 2). C1 cannot vouch for stage C (M4).
4. **Memory.** Deleting the `7 q^2` LARS term is right, but `3 q^2` per path and `4 q^2`
   searching are not upper bounds for the described buffers. I measured 5.0 `q^2` with `G` at
   q = 2,856 (M1).
5. **Mutation controls.** Three of the six cannot reliably fail, because the grid refresh masks
   them. Assert knot-level invariants instead (M2). Test 7 misses per-knot cost (minor 8).
6. **Stages B and C.** Stage B's algebra is sound, with numerical edge cases (minor 4). Stage
   C's bit-identity is plausible but unproven, and its memory term misses the materialized
   payloads and the joblib dumps (M4).
7. **"Not reachable at 10,000".** The one-core floor argument holds: about 140 GB of traffic per
   bias path, consistent with the measured 34-53 s. "Zero-cost paths still miss" is true only
   without stage B, and two cheap levers are unmeasured (minor 5).

## Remediation (plan rev 2, 2026-12-16)

- M1: buffers allocated once at width q and factored in place; the fallback's factor is released; the model keeps the 5 q^2 lasso term until measured; a memory witness with a near-full active set and a forced restart (sections 3.2, 3.4, test 8).
- M2: knot trace with per-knot assertions in every mutation control; the re-entry bar is deleted (no tie witness exists in exact arithmetic; the knot cap bounds cycling) (sections 3.1, 8).
- M3: the T13 claim is corrected; a non-unique category is added to C1's diagnosis, flagged by the hook's per-fold rank record and reported to Eric before any regeneration; a dependent-fixture test (sections 7, 8 test 7b).
- M4: stage C builds payloads lazily, counts memory-mapped copies, returns inexact/worst, raises refusals in fold order, and adds a bit-identical n_jobs test with a lowered gate (section 6).
- Minors: a per-path bail budget of 3; pre-flight pass/stop rules, per-scenario coverage and route counters; the replay uses f152f0ce itself; collateral edits are listed (test 10); stage B's spread is clamped; the section 5 wording is corrected and the unmeasured options named; homotopy2.py is kept; non-finite bail and sign check are added; a rotation counter is added to the speed guard.
- Nits: clamp, partialled problem and near-knot support are stated; T13 is cited in section 7.
