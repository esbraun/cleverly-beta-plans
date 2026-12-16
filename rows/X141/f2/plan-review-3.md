# Review 3 of `rows/X141/f2/plan-fable.md` rev 3 (commit `41d64e34`), with X141-F1

Reviewed 2026-12-16. No repository was modified. Probes are in
`/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/f2review3/work/`.
`f1.py` traces the warm-start route on `bad_fold4.pkl`. The probes in the bash log of this review
are the eigenvalue check, the Gram clipped to positive semidefinite, and Newton started from the
previous solution.

**Verdict: amend.** 0 blockers, 1 major, 3 minors, 3 nits. The major is confined to the
description and test of the X141-F1 fix. The homotopy, the tests, the C1 procedure and the memory
model are ready to implement.

## Closure of review 2

| item | status |
| --- | --- |
| R2-M1 knot invariants | **Closed.** The trace records the grid state before the refresh, the inactive set is the complement of `A`, `r` is recomputed from the full `G`, and the internal `r` is compared with it. The claim that the five mutations failed on every fixture under this check matches my review 2 table. |
| R2-M2 non-unique flag | **Closed.** `rank(G_EE) < |E|` is the right necessary condition: non-uniqueness means `null(X_E) != {0}` by the contrapositive of T13 Lemma 2. Nit 1 asks for a rank tolerance. |
| R2-M3 stage C memory | **Closed** (see "Stage C term" below). Minor 3 adds two caveats. |
| minor 1 section 3.4 | **Closed** (see "Section 3.4" below). |
| minor 2 bail budget | **Closed.** The budget is dropped. That makes the fallback's correctness matter more (M1). |
| minor 3 sign check | **Closed in substance.** The two new rules overlap (minor 2). |
| minor 4 speed guard | **Closed.** Test 7 counts allocations and factorizations. |
| minor 5 pre-existing defect | **Filed as X141-F1, but the cause is misdiagnosed** (M1), and the repro does not run (minor 1). |
| minor 6 pre-flight metric | **Closed.** The metric is the share of grid points accepted raw. |
| nits | **Closed.** |

## New problems

### M1. X141-F1's fix bounds the wrong solver, and test 7c would lock in a refusal of a solvable problem

The finding and section 3.1 say the fix "bounds the Newton iterate (a non-finite or growing
objective ends the solve as inexact) and the refusal names the solver". I traced `_lasso` down
the grid on `bad_fold4.pkl` (q = 151, rank 137) with `f1.py`:

- **Penalties 0-93 are certified** (KKT at most `5e-15`, `|x|` up to 8.8, active columns up to
  134).
- **At penalty 94, feature-sign itself diverges.** From that certified start it returns
  `|x| = 3.7e24` with 151 active columns, which is wider than the rank. Its objective
  "-8.9e33" is rounding noise:
  - the curvature along the step is `7.8e20` for a step of norm `2.3e24`, so about `1.5e-28`
    relative;
  - `c'Gc` at `|c| ~ 1e24` is evaluated with an error of about `1e33`.

  So the segment search accepts a step on noise. The active-set solve on a singular block does
  not raise (`np.linalg.solve` returns huge values), which is how the step arises.
- **Newton is a bystander.** `_lasso` calls `_newton(gram, linear, penalty, c)` with `c` being
  feature-sign's diverged output. Newton started from the **previous certified solution**
  instead solves penalties 94-99 to the slack: KKT/slack 0.92, 0.58, 0.02, 0.31, 0.22, 0.41,
  with `|x|` of about 10 and 140 active columns.

The fold is therefore solvable by the existing fallback. Bounding Newton and renaming the
refusal still refuses a well-posed problem. With the bail budget gone, every penalty a homotopy
bails on (frequent on binary designs: up to 310 bails per selection in the review 1 fuzz) goes
through this route, so the defect matters more after F2, not less.

Fix:
- **Correct the finding's diagnosis.** The cause is feature-sign stepping along a null direction
  of a singular active block, accepted by an objective comparison below rounding. It is not
  Newton.
- **Fix it in `_lasso`.** Start `_newton` from whichever of the feature-sign input and output has
  the smaller `_optimality`. Optionally, also make `_feature_sign` reject a step whose active
  solve is singular, for example `curvature <= eps * ||G|| * ||d||^2` when the factor is
  unavailable, or a non-finite target. In that case it should stop and return its input.
- **Restate test 7c.** On the probe, with the homotopy disabled, every penalty is certified by
  `_lasso` alone (no refusal, `|x|` bounded). Add a mutation control: with Newton started from
  feature-sign's output, as today, the probe refuses.
- **Keep the refusal-text change.** Naming the solver is still right for a genuine failure.
- **Re-examine the severity.** This changes `_lasso` wherever feature-sign misses the slack, so
  those results can move at the solver's precision. C1 covers that, and the PR body should say
  so.

## Minors

1. **The X141-F1 repro does not run.**
   - `b3.py` runs `exec(open("fuzz.py").read())` and `harness.py` imports `h3`. Neither file is
     committed.
   - `b3.py` also *writes* `bad_fold4.pkl` rather than reading it.

   Commit a self-contained repro that loads the pickle and runs `_lasso` down its grid (`f1.py`
   in my work folder is one).
2. **Two sign rules apply to the same column.**
   - Step 5 says a just-entered column with `sign(w_j) != s_j` is a **bail**.
   - It also says an active column with `c_i = 0` and `s_i w_i < 0` **leaves at time 0**.
   - A just-entered column has `c_j = 0`, so both rules apply to it.

   Pick one. Leaving at time 0 keeps the homotopy running, and the knot cap bounds any cycle. A
   bail sends the penalty to the fallback route of M1. Prefer leaving, or say which rule takes
   precedence.
3. **Stage C caveats.**
   - The term assumes joblib unlinks each memory-mapped Gram once its task ends. joblib 1.6
     does this through its resource tracker, but versions float. If dumps persisted for the
     whole `Parallel` call, `/dev/shm` would hold all `K` Grams.

     Assert in the stage C test that the `/dev/shm` usage after each task stays below `w` dumps,
     or pass `max_nbytes=None` (pipes, no dumps) and count the worker's unpickled copy instead.
   - State that `w = 1` means the sequential path at `5 q^2`, not `(7 * 1 + 1) q^2 = 8 q^2`.

## Nits

1. The `E` threshold is given (`|r_j| >= lam (1 - 1e-9)`), but the rank tolerance for `G_EE`
   is not. Use the `_DEPENDENT` ratio (`sqrt(eps)`) of `_support_solution` for consistency.
2. Test 10's tightness rule is conditional ("if the `5 q^2` lasso term sets it instead..."). It
   can be decided now. With `B` and `C` patched to 1 MiB and `q = q_b <= rows`, the dictionary
   term (`5 q_b^2` plus 3 blocks) exceeds the lasso term (`5 q^2` plus one chunk) by about
   2 MiB. So the dictionary sets the prediction, barely. State it, and note that the margin is
   2 MiB.
3. Stage C's "parent's full problem (`q^2`)": `select_working_model` deletes the full problem
   before the fold loop, so that term buys margin rather than covering a held array. Building
   the next payload costs about `2 q^2` transient (`_RLoss.__init__`), which that margin and the
   double-counted mapped Gram cover. Say so.

## Checks requested

### Section 3.4

The section is consistent:

- 3 `q^2` steady state;
- at most 4.25 `q^2` during a rebuild;
- 4 `q^2` in the fallback with `L` and `GI` released, and 3.0-3.8 `q^2` in Newton's last
  resort;
- all inside 5 `q^2`, with the release required and checked by test 8.

### Stage C term `(7 w + 1) q^2`

It is an upper bound under joblib's current unlinking:

- Per in-flight task: the parent's array (`q^2`), the `/dev/shm` dump (`q^2`, which is the
  worker's `G`), and the worker's working set above `G` (at most 4 `q^2`). That is `6 q^2` per
  task, `6w` in all.
- The parent building the next payload adds about `2 q^2` transient.
- `6w + 2 <= 7w + 1` for `w >= 1`.

### X141-F1 fix description

Misdiagnosed (M1).

## Remediation (plan rev 4, 2026-12-16)

- Major (X141-F1 misdiagnosed): diagnosis corrected (feature-sign diverges on the singular block; Newton is started from the divergence); fix = Newton from the better of feature-sign's input and output, and feature-sign rejects singular or non-finite steps; test 7c requires certification with the homotopy off, with two mutation controls; finding rewritten.
- Minor 1: repro is `X141-F1/repro.py`, reading the committed pickle (runs; prints the divergence at penalty 94).
- Minor 2: a sign mismatch now leaves at time 0, not a bail.
- Minor 3: stage C test asserts `/dev/shm` returns to its start; w = 1 is the sequential 5 q^2 path.
- Nits: G_EE rank tolerance stated; test 10 dictionary dominance asserted; parent q^2 named as margin.
