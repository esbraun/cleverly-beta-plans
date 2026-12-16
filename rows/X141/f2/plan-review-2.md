# Review 2 of `rows/X141/f2/plan-fable.md` rev 2 (commit `6b473434`)

Reviewed 2026-12-16. No repository was modified. Probes and logs are in
`/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/f2review2/work/`:

- `trace.py` and `trace2.py` run the knot-invariant checks against the five remaining mutations
  (`t_*.py` are the traced copies of the prototype and its mutants).
- `fz_h3_*.log` and `fz_m_bar_*.log` are 126 selections run with the re-entry bar and without it.
- `budget.py`, `b2.py` and `b3.py` test the 3-bail budget.
- `mem.py` measures memory with forced restarts at q = 2,856.

**Verdict: amend.** 0 blockers, 3 majors, 6 minors, 4 nits.

Rev 2 closes M1 in its design and closes minors 2-6. M2, M3 and M4 are only partly closed, and
the remediations add a few new problems.

## The two questions asked

### (1) Does `5 q^2` bound the measured peak?

**Yes for the rev 2 buffer design. No for the prototype.**

- **Prototype without restarts.** At q = 2,856 it peaked at 3.99 `q^2` above `G`, which is
  4.99 `q^2` with `G`. That is inside 5 `q^2`, but with no margin.
- **Prototype with restarts.** With 10 forced restarts at the same width (the active set
  reaches 2,855), it peaked at **5.16 `q^2` above `G`, or 6.2 `q^2` in all** (`mem.py ... force`).
  The rebuild's temporaries scale with `a^2`, so the review 1 figure of 3.6 at q = 799, where
  `a` stays at or below 0.8 `q`, understated this.
- **Rev 2 design, if built as written.** `L` and `GI` are allocated once at `q`. A rebuild holds
  `G`, `L` and `GI` plus one `a^2` block temporary and the `G[I, A]` fill, which is at most about
  4.25 `q^2`. The fallback holds `G` plus feature-sign's 3 `q^2` with `L` and `GI` released, so
  4 `q^2`. Newton's last resort is 2.0-2.8 `q^2` above `G`. All are within 5 `q^2`.
- **The bound depends on the release.** If `L` and `GI` are kept through the fallback, the
  fallback peak is `G + L + GI + 3 q^2` = 6 `q^2`. Section 3.4 says both "releases `L` and `GI`
  before ... `_lasso`" and "rebuilds afterwards in the same buffers". The second phrase invites
  keeping them (minor 1).
- **The witness.** Test 8's witness (a near-full active set with one forced restart) is the
  right check. It must force the restart *through `_lasso`*, so that feature-sign's buffers
  coexist with whatever the homotopy still holds.

### (2) Deleting the re-entry bar

**Sound.** I ran all 126 fuzz selections from review 1 (7 design families, including duplicated
binary columns, sums and near-duplicates) with and without the bar. Bails, restarts, polish
steps, risks, chosen indices and selected sets were identical in every one
(`fz_h3_*.log` against `fz_m_bar_*.log`).

Rev 2 justifies the deletion with "the knot cap bounds any cycling". That is not the failure
rounding produces, though. A just-dropped column with `s v_j` rounded just below 1 re-enters at
time 0. Its `w_j` then has the wrong sign. Because `c_j = 0`, the strict `c w < 0` leaving test
misses it, and it runs with the wrong sign to the grid point. The result is a restart, not a
cycle. Rev 2's entering check does not catch this (minor 3).

## Majors

### R2-M1. The knot invariants as specified still miss defects (review 1 M2, partly closed)

Rev 2 asserts three things at every knot: the coefficients equal the fixed-support solve,
"every inactive `|r| <= lam (1 + 1e-10)`", and the signs agree. I traced the five remaining
mutations on the three review 1 fixtures and counted the trace entries that fail:

| mutation | knot-only, recomputed (rev 2) | plus the pre-refresh grid state, inactive set = complement of `A` | plus internal `r` compared to recomputed |
| --- | --- | --- | --- |
| `u` rotations skipped | 5 / **0** / 2 | 7 / 1 / 4 | 7 / 1 / 4 |
| second entering branch off | 7 / 6 / 5 | 32 / 28 / 30 | same |
| dropped `r` wrong sign | 1 / **0** / 1 | 2 / **0** / 2 | 6 / 2 / 6 |
| leaving test off | 1 / **0** / 1 | 3 / 1 / 3 | same |
| no swap-with-last | **0 / 0 / 0** when "inactive" is the homotopy's own row list; 53-54 when it is the complement | 122-138 | same |

Read the cells as seed 0 / seed 1 / seed 2. With the checks as rev 2 words them, four of the
five controls can pass on at least one fixture.

Fix: the trace must also record the state at each grid penalty *before* `refresh`. The
inactive set must be taken as the complement of the active list, with `r` recomputed from the
full `G`, not from the homotopy's compacted rows. The homotopy's internal `r_I` must equal the
recomputed one to `1e-9` relative. With all three, every control fails on every fixture.

### R2-M2. The non-unique diagnostic uses the wrong rank (review 1 M3, partly closed)

C1 step 5 flags the non-unique category "by recording each fold Gram's rank on the active set".
The homotopy's pivot rule guarantees that its active block is positive definite, so that rank
is always full, including exactly in the non-unique case.

By T13 (Lemma 2, and Lemma 16 for almost every `y`), what matters is the **equicorrelation
set** `E = {j : |r_j| >= lam (1 - 1e-9)}`. The solution is unique when `null(X_E) = {0}`, so
`rank(G_EE) < |E|` is the flag. On my dependent fixtures the homotopy's active set was full
rank while the solutions differed.

Fix:
- Record the rank of `G_EE`, or `|E|` minus the active count, at each fold's points, or at least
  at the chosen index and its neighbours to keep the hook cheap.
- Keep the comparison of the two solutions' fits and l1 norms as the confirming test in the
  replay.
- Restate test 7b in these terms.

### R2-M3. Stage C's memory term is still not a bound (review 1 M4, partly closed)

- **Lazy payloads need a change the plan does not specify.** Rev 2 says payloads are built
  lazily, and correctly notes that `map_parallel` lists its payloads. It does not say how this
  happens. Either `map_parallel` changes, which touches every caller and the warning and thread
  wrappers, or stage C calls joblib directly and must reproduce `run_recorded`, `_with_threads`
  and `carry_mark`.
- **Even lazily, the parent holds more than one fold Gram.** joblib's default
  `pre_dispatch="2*n_jobs"` builds up to `2w` payloads ahead, not "one in-flight fold Gram".
- **The joblib copies are counted at the wrong place.** On Linux they go to `/dev/shm` when it
  exists, which is RAM, not disk-backed pages.
- **The per-worker figure is too low.** A worker that falls back holds `G` plus feature-sign's
  3 `q^2`, which is 4 `q^2`. The sequential path is budgeted at 5 `q^2` "until measured", yet a
  worker is budgeted at 3.

Fix: use the same per-path figure as section 3.4, which gives `5 w q^2`. Add the pre-dispatched
payloads (`pre_dispatch` set to `n_jobs`, or counted at `2w`), and count the shared-memory
copies as RAM. Name the mechanism for lazy dispatch.

## Minors

1. **Section 3.4 contradicts itself.**
   - "releases `L` and `GI`" against "rebuilds afterwards in the same buffers": state release and
     reallocation.
   - The sentence "That happened 0, 1 and 5 times..." now follows the test-8 sentence and
     refers to nothing.
   - "Lasso phase: `max(2 q^2 building, 4 q^2 solving)`" against "`searching` stays at
     `5 q^2`".
   - "`4 / 3` holds without the fallback" is stale. With a `5 q^2` term against about 3 `q^2`
     measured without a fallback, test 10's tightness (`prediction <= 1.5 x measured`) passes
     only if the dictionary phase dominates the fixture's prediction and is itself measured
     tight. State which phase test 10 measures, and what happens if the ratio exceeds 1.5.
2. **The 3-bail budget can turn a homotopy result into a refusal.**
   - On review 1's binary fuzz, rerun with seed 7 (`b2.py`), the full homotopy fit (idx 18, 40
     columns), while both today's code and the budget-3 variant refused. The cause is that
     "today's route" after the budget is warm-started feature-sign plus Newton, which on that
     fold (151 columns, rank 137) diverges to `|x| = 3.7e24` with KKT `7e8` (`b3.py`).
   - The budget's time saving is small: across 10 binary selections it was within ±10% of the
     unbudgeted homotopy, and the review 1 slowdowns were at most 0.4 s.
   - "Cost no more than today" also fails in rev 2's own terms, because "today's route" no
     longer includes the LARS starts.

   Fix: either drop the budget, or make it limit only the rebuild attempts (for example, retry
   after every `k`th grid penalty) rather than giving up the homotopy for the rest of the path.
3. **The entering-sign check is not the one asked for (review 1 minor 7).** "`sign(r_j)`
   checked against the branch that gave its time" is almost vacuous. The defect is a column
   entering with `sign(w_j) != s_j`. Check that, and treat an active `c_i = 0` with
   `s_i w_i < 0` as leaving at time 0 (the knot cap then bounds any 0-length enter/leave cycle).
4. **The speed guard is still blind to per-knot cost (review 1 minor 8).** "Rotations per drop
   at most the active width" holds by construction (`a - 1 - p` rotations). Count factorizations
   and buffer allocations per path instead. An allocate-once design makes "1 allocation, 0
   refactorizations outside restarts" a sharp assertion.
5. **A pre-existing defect, outside F2.** On rank-deficient binary folds, warm-started
   feature-sign plus Newton diverges (as in minor 2), and today's refusal text blames the
   dictionary. Route it as an audit finding. It also bears on every rev 2 statement that a
   bail or a cap "hands over to today's route" safely.
6. **The pre-flight metric is undefined.** "The homotopy route on at least 90% of the paths"
   does not say what counts: a path with no bail, with no restart, or with every candidate
   accepted raw? Define it on the hook's counters, for example the share of grid penalties
   whose raw candidate met the slack, and say why 90% is the right threshold for widths of
   20-150.

## Nits

1. Test 6 still asks for "a width that crosses a 64-column growth"; buffers no longer grow.
   Replace it with a test that the padding stays the identity across removals.
2. Stage B's clamp "test 9 has a witness", but test 9's list has none. Add a near-constant
   column whose spread rounds negative.
3. The whole-fit equality evidence is still from `homotopy2.py`. That is acceptable if C2's
   pairs (7.6) are run on the implementation, so say so.
4. 3.1 step 2 still says "the smaller non-negative of" while step 5 says negative times are
   clamped. Use one wording.

## Closure of review 1

| item | status |
| --- | --- |
| M1 memory | closed in design (allocate once, release, `5 q^2` kept, witness); wording in minor 1 |
| M2 mutation controls | partly closed: R2-M1 |
| M3 non-unique | wording and category closed; the flag is wrong (R2-M2) |
| M4 stage C | partly closed: R2-M3 |
| minor 1 bail cycling | closed, with a new regression (minor 2) |
| minor 2 pre-flight and replay | closed except the metric (minor 6) |
| minor 3 collateral edits | closed |
| minor 4 stage B clamp | closed except the witness (nit 2) |
| minor 5 section 5 | closed |
| minor 6 provenance | closed (nit 3) |
| minor 7 non-finite and sign | non-finite closed; the sign check is wrong (minor 3) |
| minor 8 speed guard | open (minor 4) |
| nits 1-5 | closed |

## Remediation (plan rev 3, 2026-12-16)

- R2-M1: the trace also records each grid point's state before the refresh. The tests take the inactive set as the complement of the active set, recompute r from the full Gram, and compare it with the homotopy's internal r (section 8 test 2).
- R2-M2: the non-unique flag uses the equicorrelation set, rank(G_EE) < |E| (T13 Lemmas 2 and 16) (section 7 step 5).
- R2-M3: stage C adds a lazy mode to `map_parallel` with pre_dispatch="n_jobs"; `/dev/shm` copies count as RAM; workers are budgeted at 5 q^2 plus the mapped Gram; the term is (7w + 1) q^2, and w shrinks rather than refusing (section 6).
- Minors:
  - 1: section 3.4 is rewritten. L and GI are released before the fallback and allocated again after it; test 10's fixture is kept dictionary-dominated.
  - 2: the bail budget is dropped.
  - 3: the sign check is now sign(w_j) = s_j, and c_i = 0 with s_i w_i < 0 leaves at time 0.
  - 4: the speed guard counts allocations and factorizations.
  - 5: filed as X141-F1 (`rows/X141/findings/X141-F1.md`) and fixed in this PR (test 7c).
  - 6: the pre-flight metric is defined as the share of grid points accepted raw.
- Nits: test 6's growth wording is fixed, the stage B clamp witness is added, the homotopy2 provenance is stated, and the clamp wording is fixed.
