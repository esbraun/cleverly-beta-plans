# X106 part K2c design review 3

Stage: plan review, third round (procedure "Review the plan before implementation").
Reviewed: `rows/X106/K2/K2c-plan.md` rev 3, which narrows K2c-1 to bitwise changes (route (a) on
the pending decision card), against design reviews 1 and 2. Binding context, not reopened:
`comparison-plan.md` (rev 2.2), `rows/X106/plan.md` rev 3 (2.1, 2.2, 2.4, M11, 3.11 K2), the
review procedure, and the owner's fixed decisions (the library owns the path's scaling; an
optional glmstar extra, GPL-2.0-only; the built-in solver also to be sped up, scope pending the
card). Evidence read: `evidence/k2c-stage0/` (`proto.py`, `proto.log`, `proto-first-run.log`),
`evidence/2026-11-18/k2c-libraries/` (`RESULTS.md`, `SURVEY.md`) and the K2 harness
`evidence/2026-11-18/child.py`. Code: cleverly-tmle main `1231ef9`. Reviewer: Opus design
review, 2026-11-18. This file replaces the stub left by an interrupted earlier attempt.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| subpart | verdict | gating findings |
| --- | --- | --- |
| K2c-1, exact speedups of the built-in solver (route (a)) | READY, with implementation notes | none; minor 3, 4, 5 and the notes below |
| K2c-2, optional glmstar accelerator | REVISE | new 1, 2 |

Counts of new findings: **blocker 0, major 2, minor 8, nit 2.**

Rev 3 fixes review 2 faithfully, and narrowing K2c-1 to bitwise changes removes most of what made
it hard to evidence. Every file:line citation I checked for the new surface items is right. What
remains for K2c-2 is in the tolerance and replay text, which rev 3 did not fully rework after
review 2: the perturbation measurement that sets the tolerances can be inflated by the very flips
the replay is meant to detect (new 1), and the M1 section's active-set boundary paragraph still
carries the rev 2 rule that review 2 asked to replace, so it contradicts the tolerances section
(new 2). Both fixes are text plus a stated rule. K2c-1 is sound as a bitwise change; its notes are
about evidence wording, the multinomial form of the cached design, and the work guard.

## How the checks were made

Code reading at `1231ef9`, and two short correctness checks in the project venv (Python 3.13),
with no timing. glmstar is not installed, so nothing here runs it.

- **Bitwise check of the K2c-1 changes, extended to the multinomial design.** Stage 0's
  `hess_take` (`proto.py:34-44`) handles the binary case only and calls the original
  `_hessian_parts` for K > 2, so the stage-0 three-class "bitwise" line exercised only the cached
  `z**2`. I patched `_Problem` with a C-ordered cached `[1, z]` and `_hessian_parts` with
  `z1.take(index, axis=1)`, where the multinomial index is `[0] * K + [j + 1 for j, _ in active]`
  (the K intercept columns, then the active columns, as `np.column_stack` builds them at
  `_l1_logistic.py:482, 488`). Every intercept, coefficient and KKT value of the default-grid path
  stayed bitwise on a weighted three-class fixture (n = 3,000, p = 6), a weighted four-class
  fixture (n = 3,000, p = 5), a binary fixture with 100 zero weights (n = 2,500, p = 8), and a
  binary fixture with p near n (n = 400, p = 300). The paths include the penalty-0 end, where
  `_mle` (`_l1_logistic.py:566-609`) reads the changed `_hessian_parts`. The earlier, interrupted
  attempt recorded the same result for the cached `z**2` together with the cached design.
- **Layout.** `_Problem(...).z` is F-contiguous on these fixtures, as review 2 found
  (`_l1_logistic.py:359`).

## Review-2 findings

| # | review-2 finding | status | note |
| --- | --- | --- | --- |
| 1 | K2c-1 gate margin against the nonregression cells | fixed | margin on P1 only; N1 must only not regress; P2 and the conditional claim placement are gone. Per-change selection is new 4 |
| 2 | null-gradient mutation control a no-op | fixed | control now C-orders `_Problem.z`; stage-0 sentence corrected; transposed copy dropped. Implementation note on the seed set below |
| 3 | `_mle` hash witness fragile | fixed | run-time comparison with a frozen test-side copy; baseline hash in evidence only. The private copies are now redundant (new 3) |
| 4 | replay and tolerances undefined | partly fixed | active-set margin, instrumented margin pass, final-change-set measurement, pilot keys and REVISE outcome adopted; the measurement can absorb flips (new 1), the boundary paragraph contradicts the δ rule (new 2), the active-set units do not match (new 6), and the derivative citation is wrong (new 7) |
| 5 | vacuous mapping controls | fixed | 1e-6 threshold, positive pre-polish KKT bounds and the polish-count bound |
| 6 | CI and lock | fixed | list input, Windows path, stop rule, both mypy codes. Details in new 9 |
| 7 | one-directional refusal | fixed | |
| 8 | surface items | fixed | `ctmle.py:703-706`, `collaborative.py:1871-1880`, `test_survival_ctmle.py:1002-1027`, `methods.py:1704-1730`, `test_refusal_codes.py:385` confirmed |
| 9 | record and summary | fixed | `ctmle.py:1707-1712` confirmed; `NOTE_CODES` exists (`src/cleverly/_summary/vocabulary.py`) |
| 10 | deterministic work guard | partly fixed | K2c-2's polish-count bound serves; "K2c-1 is bitwise" is not a reason under plan 2.2 (new 5) |
| 11 | derivative harness case | fixed | `derivative_cv` added; `child.py:108-109` confirms the existing case declares a pair |
| 12 | change 4 wording | fixed | removed with the algorithmic scope |
| 13 | confirming-sweep residual | fixed | removed with the algorithmic scope |
| 14 | G1 margin | fixed | stage-1 G1 gate with the 10% margin; its lowering clause has no floor (new 8) |
| 15 | fast tests pinning lasso outputs | fixed | moot under bitwise K2c-1 and the unchanged default |
| 16 | transcribed log | fixed | stated in stage 0 and in the log's header |

Fixed 14, partly fixed 2, not fixed 0. Of review 2's three implementation notes, the `import_l1`
stage is adopted; the `jerr` and `dfmax`/`pmax` notes are not carried (new 10).

## New findings

### 1. Major (K2c-2). The perturbation that sets δ and the tolerances can include the flips the replay is meant to classify

Tolerances step 3 measures the change between arms in predicted probabilities, gradients, risks,
`cv_penalty` risks, final-step losses, estimates and SEs, "on the fixtures and on a pilot of ten
keys per replayed study", and step 4 sets each tolerance at 10 times "the largest measured
change". Probabilities, gradients and risks at a fixed grid index move continuously with the
solver's perturbation. Final-step losses, estimates and SEs do not: they come after the indexed
path's argmin, the patience counter and the final step's argmin (`ctmle.py:5309-5311`,
`:4829-4832`). If one pilot key flips any of those decisions, its estimate moves by a fraction of
an SE, and 10 times that change becomes the estimate tolerance for the whole replay. The replay
could then pass a defect it was built to catch, and step 7's "estimate or SE outside tolerance
with no flip" would be close to unreachable. The same applies to a fold active-set flip, which
changes every downstream risk of that fold.

Fix: split the measured quantities in two. Set δ for the decision margins from quantities taken
at fixed decisions: probabilities, gradients, risks and `cv_penalty` risks at each grid index, and
final-step losses at the baseline's selected index. Set the estimate and SE tolerances only from
pilot keys whose every discrete decision agrees between the arms. A pilot key with a flip is not
used for any tolerance. It is classed by step 7 like a replay key (near tie inside δ, REVISE above
it) and reported. State this in step 3 and in `k2c-stage1/tolerances.md`'s header.

### 2. Major (K2c-2). The M1 section's active-set boundary paragraph contradicts the δ rule and has no defined consequence

The paragraph after the M1 table still reads: the boundary fixture "must show the same active set,
or the plan's claim of exact `path` tuples is withdrawn for K2c before acceptance". Tolerances
step 5 says the opposite for the same fixture: "Boundary coordinates inside δ are near ties", and
its positive control is "a fixture with a constructed near tie ... at the active-set boundary". A
coordinate within 1e-12 of the boundary sits well inside the active-set δ (the KKT contract bounds
the gradient perturbation near 2e-10, so δ is about 2e-9), so under step 5 it is a near tie that
may flip, while under the M1 paragraph a flip withdraws the exact-tuple claim. Review 2 (finding 4
fix) asked for step 5's rule in place of the withdrawal clause. The paragraph also does not say
what replaces exact `path` tuples once withdrawn, and the M1 table, the support decision and the
replay all require them. Under route (a) the paragraph does not apply to K2c-1 at all, since
K2c-1 is bitwise.

Fix: replace the paragraph with step 5's rule, scoped to the glmstar arm: on the boundary fixture,
every coordinate with margin above δ has the same membership, and a coordinate inside δ is a near
tie, counted and reported. Then restate the M1 table's third column for `path` tuples as "exact,
except near-tie coordinates, which are reported", and say in the support decision that such
near-tie membership flips are the reported kind, not a reopen. Delete the withdrawal clause.

### 3. Minor (K2c-1). The `_mle` private copies are no longer needed under the bitwise route

The invariants section keeps `_mle_hessian_parts` and `_mle_objective` as private copies of
today's arithmetic. That was the rev 2 answer to K2c-1 moving `_hessian_parts` and `objective`
off bitwise. Under route (a) every change is bitwise by its own witness, and the check above shows
`_mle` reading the changed `_hessian_parts` keeps every bit, binary and multinomial. Two copies of
the Hessian assembly are then dead weight that the next change to the solver must keep in step.
The frozen test-side witness is still worth keeping, because it is what guards `_mle`. Fix: under
route (a), drop the private copies and let `_mle` call the shared helpers; keep the run-time
frozen-copy witness. Keep the copies in the text only for route (b).

### 4. Minor (K2c-1). The stage-0 summary overstates the kept change set, and stage 1 should time each change alone

The plan says the three bitwise candidates "give 0.99x at p = 4 and 1.07 to 1.11x at p = 20".
The 1.11x is `take_sq_f`, the transposed copy that rev 3 drops (`proto.log`: base 6.67 s,
`take_sq_f` 6.03 s). The kept set is `take_sq`: 3.18 s against 3.15 s at p = 4 and 6.24 s against
6.67 s at p = 20, that is 0.99x and 1.07x. The cached design alone (`take`) was slower than base
in both binary cells (3.36 s against 3.15 s, 6.81 s against 6.67 s), one run of three each, so
the gain of the kept set may come from the cached squares alone. Also, the three-class bitwise
line covered the cached squares only (see "How the checks were made"). Fix: quote 0.99x and 1.07x
for the kept set, and in stage 1 time each change alone and together (same five-run median), and
keep a change only if it does not slow the set at p = 4 or p = 20 beyond run-to-run noise. Name
the multinomial index form `[0] * K + [j + 1 for j, _ in active]` in the changes list, and add
three- and four-class fixtures to the bitwise witness.

### 5. Minor (K2c-1). No deterministic guard for a change about work

Plan 2.2 asks for a deterministic guard wherever a change is about work or memory, and K2a, also
bitwise, had one. The rev 3 table maps review 2 finding 10 to "K2c-1 is bitwise", which answers
equivalence, not regression of the speedup. Fix: add a fast test that runs a small path with
`np.column_stack` inside `_l1_logistic` wrapped by a counter and asserts it is called at most once
per `_Problem` (the cache build), and that `z**2` is computed once per `_Problem` (for example by
counting `_Problem` cache builds against `_cd_class` calls). Its positive control is the baseline
helpers swapped back in, which call `column_stack` once per `_hessian_parts` call.

### 6. Minor (K2c-2). The two sides of the active-set margin are in different units, and one δ is measured

Step 1 defines the margin as `λ − |g_j|` for a zero coefficient (gradient units) and
`|b_j| · sqrt(column scale)` for a nonzero one. In `_cd_class` the column scale is
`c_j = Σ v_i z_ij²` with `v = w p (1 − p) / n` (`_l1_logistic.py:419-422`), so moving `b_j` by
Δ moves the gradient by about `c_j Δ`, and `|b_j| · sqrt(c_j)` is in square-root-of-objective
units (the same units as `_cd_class`'s step measure, `:438-439`). Step 3 measures one active-set δ, from
the gradient. Compared with that δ, the nonzero side is misscaled by a factor `sqrt(c_j)`, which
varies with the column and the penalty. Fix: define the nonzero side as `|b_j| · c_j`, with `c_j`
the `_cd_class` column scale at the solution for that class, so both sides are in gradient units
and one δ serves; or keep the square-root form and measure a second δ for it from the coefficient
perturbation.

### 7. Minor (K2c-2). The replay list and the reader table have three citation errors

- The derivative study has no declared-learner cells. `canonical_ctmle_derivative.py:315` reads
  `lambdas = None if scenario == "binary_pipeline" else declared_pair()`, so every scenario reads
  the path, through `cv_penalty` or through `penalty_path` on the declared pair. Step 6's sentence
  that "the derivative study's declared-learner cells do not read it" is wrong at that cite
  (review 2 introduced it). It changes nothing in the draw if every cell is eligible, but the
  implementer should not go looking for cells to exclude.
- `ctmle_derivative_laws.py` is a law module (it defines `DerivativeLaw`, no fit), not a study to
  replay.
- The reader table has no row for `strategy="derivative"` with a declared `lambdas=` pair, which
  calls `penalty_path` on the pair (`ctmle.py:3515-3516, 3530`) and `_mle` when the pair ends at
  0. The option text ("derivative without `treatment_candidates`") already covers it.

Fix: correct the sentence (every cell of the derivative studies reads the path), drop the laws
module from the studies column, and add the declared-pair row to the reader table.

### 8. Minor (K2c-2). The G1 gate can be lowered without a floor

"If it does not, G1 is lowered before any pilot only with the reason recorded, never after." Plan
2.2 allows loosening a default before runs with a stated reason, so this is procedurally allowed,
but it makes the K2c-2 gate unable to fail, while the K2c-1 gate withdraws. The survey projection
(about 1.34 to 1.38) sits close to the gate's 1.32, so the clause is likely to be used. Fix: state
a floor (for example, G1 is not lowered below 1.10, the default small-data limit, and is lowered
only to the stage-1 projection divided by 1.10), and if the projection is below 1.21, stop and
report to Eric with the numbers rather than continue, since the owner's decision assumed a
material speedup.

### 9. Minor (K2c-2). CI details the implementer will need

- The action's `resolution: latest` branch runs `uv sync --upgrade --extra "${EXTRA}"`
  (`setup-env/action.yml`, latest step), so the list input must reach that branch too, not only
  the locked one.
- The plan does not say which resolution the `windows-latest` and `macos-latest` rows use, or
  whether any glmstar row is a required check. `macos-latest` is arm64, which has a glmstar wheel;
  an Intel macOS runner would build from the sdist (SURVEY.md, glmstar wheels).
- The 1.5 h budget is per run; the existing test shards already have `timeout-minutes: 90`
  (`ci.yml:78`). Give the glmstar job its own `timeout-minutes`.

Fix: state that the list input feeds both sync steps, that the non-Linux rows run locked only,
that the glmstar job is not a required check until it has run green on main, and its timeout.

### 10. Minor (K2c-2). Two of review 2's implementation notes are not carried, and one affects a listed fixture

The fallback list names "glmnet's non-convergence code", but the survey does not show that
glmstar exposes glmnet's `jerr` (SURVEY.md lists `coefs_` and `intercepts_` only). The pinned
controls set `fdev`, `devmax`, `thresh` and `maxit` but not `dfmax` or `pmax`. On the p > n fixture
(grid ratio 1e-2), glmnet stops a path once the number of nonzero coefficients reaches `dfmax`,
whose default in R is `p + 1` and whose glmstar default is not recorded; a shorter path then falls
back under "a path shorter than the grid" on every run, and the fixture would test the fallback
rather than the adapter. Fix: in stage 1, record which observable glmstar gives for
non-convergence (an error code, a warning or an exception) and name it in the fallback list; pin
`dfmax` and `pmax` (or glmstar's equivalents) to at least p + 1 in the controls; and assert no
fallback on the p > n fixture.

### 11. Nit (K2c-2). G2's scope

"The path alone at p = 20" should say that it times the adapter's whole path call, including the
null fits, the KKT check and the polish, against `penalty_path` on the same grid, since the polish
is about half of the glmstar arm's time (SURVEY.md, 0.55 s of 0.97 s at p = 4).

### 12. Nit (K2c-2). "The final change set" in tolerances step 3

The phrase comes from the algorithmic route. For K2c-2 it means the glmstar arm as merged (adapter,
controls and polish), on the built-in arm's head. Say so, so that a later adapter change re-runs
the measurement.

## Implementation notes for K2c-1 (READY)

- The null-gradient mutation control should assert failure over a seeded set (for example 20
  fixtures), not only the three witness fixtures, so a different BLAS on the latest-resolution
  row cannot make it pass vacuously (review 2 finding 2 fix).
- Build the cached `[1, z]` C-ordered and leave `_Problem.z` as built; the invariants section's
  "local copies" wording should read "new cached arrays on `_Problem`; `_Problem.z` unchanged".
- The two caches add about two copies of `z` to each live `_Problem` (n by (2p + 1) floats). Report
  the P1 cell's incremental RSS beside its time in the packet; N1's 20 MiB floor covers p = 4 at
  100k, but a p = 50 fit at the 1m ladder would add about 0.5 GB.
- The K2c-2 gate is measured "on the built-in arm's head" in stage 1, before K2c-1 merges. If
  K2c-1 clears its gate, measure the K2c-2 gate on the K2c-1 branch head, or repeat it after the
  merge, since the polish runs the built-in `_solve`.
- The expected outcome is withdrawal. The owner asked to speed up the built-in solver; record the
  stage-1 numbers and the withdrawal in a message to Eric, not only in the packet, so the pending
  card's choice is made with them.
