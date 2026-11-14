# Fix-9 PR 1 implementation review

Reviewed: cleverly-tmle `claude/project-thread-3rxpsh` at `ca098c98` (7 commits on `1b3148dd`),
against plan rev 3 (`5754bba`, sections 3.1 to 3.5, 4 and 6). The PR-1 sections that rev 3.1
(`1712b1d`) corrects (3.1 pass cap and W12, 3.2 and 3.4 support call sites, W3g, W9e) are reviewed
against rev 3.1. Reviewer scripts are in `/tmp/claude-0/fix9-ir/` (`probes/`, `edits/`, `mut.sh`).
Mutations ran in a detached worktree, which has been removed.

## Verdict

**Fix, then re-review.** Blocker 1, major 3, minor 6, nit 5.

The grid, the reading, the readers and the fold paths match the plan. Every plan witness exists,
and the 17 source mutations I ran are killed where a witness exists (table below). The blocker is
small. One of the two failing study tests is not a study result: its reference density is wrong
on the refined grid, and the fix is one line. The other failing test (RM18) is the expected
consequence of the change and needs its committed rows regenerated.

Targeted tests: 58 files (the 17 touched test files, every test that reads the density module or
the exact-law fixtures, and the longitudinal-MTP, mixed-node, vector, known-mechanism and
serialization tests), `-n 3`, single-threaded BLAS: **2,298 passed, 2 failed** in 13.6 min (the
same two failures the implementer reported). My file set is a little wider than the implementer's
(2,300 against about 2,225 tests), so the counts differ but the outcome matches. Ruff check, ruff
format and mypy (density, joint_density) are clean. `python -m tests.prose` and the fast-tier prose
tests pass (33 passed). I did not rebuild the docs.

## Findings

### 1. Blocker: the dose-response robustness record reads a wrong reference density on the refined grid

`tests/unit/test_dose_response_design.py:319-326`. The `population` fixture builds its "binned
marginal density at the 32 bins" as `(1 / bins) / width[k]` over `bin_edges(a, 32)`. That formula
assumes equal-mass bins. On the 1,000,000-row sample `bin_edges` now returns **76** bins. The tail
bins hold as little as 2.1e-5 of the rows, yet the fixture gives every bin 1/76. The density is
then wrong by up to a factor of about 600 in the tails and by 32/76 in the core. The clever
covariate is miscalibrated, so the misspecified main-terms fit's limit moves.

Recomputed (`probes/drd.py`, the fixture with `bin_edges` swapped):

| grid in the fixture | positive | control | main_terms |
| --- | --- | --- | --- |
| refined, as committed | 0.0314 | 3.060 | **0.687** (ceiling 0.45: fails) |
| equal-mass core (`_equal_mass_edges`) | 0.0166 | 3.032 | **0.405** (passes) |

So 0.687 does not mean the main-terms control is now valid, and it does not mean the dose-response
study moved. It is an artefact of the fixture's stale equal-mass assumption. The two sibling tests,
`test_the_positive_limit_is_the_truth` and `test_the_control_limit_is_far_from_the_truth`, still
pass on the wrong density, which is a gate passing for the wrong reason.

Remediation: in the fixture, call `_equal_mass_edges(a, default_density_bins(study.PRIMARY_N),
None)`. That is the design record's own density, a marginal histogram on 32 quantile bins, and it
reproduces the record. Do not move `MAIN_TERMS_LIMIT_CEILING`, and do not regenerate the study for
this test. A comment should say that the record keeps the pre-Fix-9 marginal on purpose. This edit
is needed and keeps the test's power, so it falls under the pre-approval.

### 2. Major: an overflow drops the segment rescale silently, so a row integrates to more than one and `integrated()` still reports one

`src/cleverly/learners/density.py:648-659`. The segment integral calls
`_exp_integral(knot, -slope_left, centre - left)`, which starts from the knot. When
`|slope * half_width|` passes about 709, `exp(knot)` underflows to 0 and `expm1(z)` overflows to
inf. The product is NaN, `shift` becomes NaN, and line 658 replaces it with 0, so the segment is
not rescaled. `_mass` (lines 748-752) evaluates the same pieces from their own lower end and stays
finite, so the readers integrate a row that was never normalised. `integrated()` (lines 988-1007)
is arithmetic on `p` and `scale`, not an integral of the reading, so it reports 1.0.

Constructed (`probes/integrate2.py`, `probes/repro18.py`): edges `[2.69, 4.39, 4.65, 5.81, 7.78]`,
`p = [0.353, 0.647, 2.9e-10, 2.9e-11]`, support `[4.649, 6.755]`. The supported part of bin 1 is a
sliver 0.0047 wide, next to bin 2, which is 1.16 wide, holds 4.5e-10 after projection, and ends a
two-bin segment. The end bin's slope feeds back on itself with factor `w2/(w1+w2) ≈ 0.996`, and
the secant reaches -3,705. Result: `mass_between` over the edges is **1.0153**, while
`integrated()` is 1.0. A randomised sweep found 2 such rows among about 900 rows with a support
(1.0153 and 1.0110). The same overflow in `_read` (line 724) becomes `inf`, which line 727 zeroes.

The trigger is a sliver from a support cut next to a wide end bin of a short segment. It is rare,
and exact or oracle masses do not reach it because their sliver level is correct. A learner that
is not told the support puts a whole bin's mass on the sliver, and that raises the level gap to
`log(w / w_sliver)`. The plan states the invariant "segment masses are preserved", and the code
breaks it silently.

Remediation: compute each half-bin integral from the end of the piece with the smaller log value,
as `_mass` does, or in log space (`logaddexp`). Treat a non-finite segment integral as an error, or
count it in the diagnostics, instead of zeroing the shift. Make `integrated()` return
`mass_between(e_0, e_B)` so the diagnostic can see this failure. Add the constructed row to W3a or
W3g.

### 3. Major: the "no row-wise break" equivalence is false; the floor's realistic-law witness is missing

The implementer's claim holds only under a declared support. There, every bin outside the support
has zero effective width and is inactive whatever the floor, so removing the floor (mutation `m4`)
leaves W9a and W9b green. Without a declared support, which is the path the docs warn about,
removing the floor reproduces rev 2's collapse exactly (`probes/rowbreak.py`; the floor default is
bound at definition time, so the probe patches `_knots.__kwdefaults__`):

| law, n = 2,000, 5 draws, no declared support | min `g^/g0` | max ratio error |
| --- | --- | --- |
| U, floor 1e-10 (shipped) | 0.039 | 0.36 |
| U, floor 0 | **6.8e-10** | **2.2e7** |
| B, floor 1e-10 (shipped) | 0.17 | 0.15 |
| B, floor 0 | **1.3e-8** | **1.1e6** |

W3d kills `m4` on synthetic levels, but the plan's W9 control ("no row-wise break must fail") is
absent. `test_w9ab_ignoring_the_declared_support_fails` asserts only `min < 0.85`, which the floor
mutation also satisfies.

Remediation: add a clause to W9a and W9b for the no-support case: min share at least 0.01 and ratio
error at most 1.0 (measured 0.039/0.36 and 0.17/0.15). Add an in-suite control that sets the floor
to 0 through `_knots.__kwdefaults__` and fails that clause by seven orders of magnitude.

### 4. Major: the vector route's declared support has no witness

Rev 3.1 section 3.2 adds the call site `joint_density.py:1474`, and `NodeLayout.support_on`
(`joint_density.py:412-450`) builds the bounds on each design's chain-rule frame through
`_component_frame`. This new code decides results for every vector fit that declares a component
support. Mutation `m14` (`support = None` in `support_on`) survives every test I ran:
`test_mtp_vector_support.py` (18 passed), `test_vector_density_route.py` (51) and
`test_density_reconstruction.py` (44).

Remediation: add W9f. Use a vector law whose last dose has a covariate-dependent upper bound (law B
or U as the last component), exact masses through the oracle grid, and the joint density route.
Check that the component's density at the rows' own doses has min share at least 0.85 and reads 0
above each row's bound, at the observed design and at one counterfactual design, so the frame
built by `_component_frame` is exercised. Use `m14` as its control.

### 5. Minor: `flat_fraction` reads the wrong rows when its caller passes a subset

`density.py:1009-1042` and `policy.py:4640-4648`. The vector call site passes only the changed
rows, `shifted[changed, ...]` and `natural[changed, ...]`. `flat_fraction` then indexes the
density's per-row knots with positions in that subset (`take(rows, ...)`, rows from
`np.flatnonzero(same)`). Rows differ where a floor or a support breaks their segments. Probe
(`probes/flat_rows.py`): 10 rows, rows 0 to 4 with bin 2 isolated by floored neighbours. Passing
rows 5 to 9 gives 1.0, and the right answer is 0.0. The warning can fire falsely or stay silent
when it should fire. Remediation: give `flat_fraction` and `warn_if_flat` a row index, or pass the
full arrays with a mask. Add the probe as a unit test.

### 6. Minor: occupancy wiring at two of the three edge-passing callers has no witness

W10 covers `sequential.py`. Mutations `m17` (`_nuisance.fit_mixed_density`, `occupied = None` on
the `edge_rows` path) and `m15` (`evaluate_joint_density`, `occupied=None`) survive
`test_density_reconstruction.py`, `test_longitudinal_mixed_node*.py` and
`test_vector_density_route.py`. Plan 3.4 says W10 checks both edge-passing callers. Remediation:
extend W10 with a mixed-dose node (an atom plus the isolated one-row bin) and a vector node with
`fit_rows=`.

### 7. Minor: the dose-response estimator's centre breaks are unwitnessed at the estimator

`estimators/dose_response.py:645-649`. Mutation `m16` (breaks = edges only) survives
`test_dose_response.py` (75 passed). `test_the_dose_response_rule_breaks_at_the_bin_centres` tests
`DoseResponse.quadrature` directly and never reaches the estimator's wiring. Remediation: spy on
`curve.quadrature` in a small `DoseResponseTMLE` fit and assert that the breaks contain the bin
centres, or compare the fit's rule with the closed form on the `_walk` density.

### 8. Minor: two documentation gaps

- `docs/technical-reference/point-treatment-tmle.md`, in the rewritten density-route paragraph:
  "A coarse count inflates the influence curve where the tail bins are wide, so the intervals are
  conservative" is carried over from the histogram reading. With refined tail bins and the polygon
  it has no evidence, and a larger influence-curve variance does not make an interval
  conservative when the estimate is biased. Remove the claim or cite a measurement.
- Rev 3 section 6 asks `estimands.md` to say when `ratio="classifier"` is the better choice. The
  page does not. Rev 3.1 moves the default to the classifier (PR 5), so either add the guidance
  now or record in the plan that PR 5 carries it.

### 9. Minor: rev 3.1 items that PR 1 meets only in substance

- The capped-row count is exposed as `DensityDiagnostics.knot_passes = (passes, capped)`. Rev 3.1
  names it `density_reading_capped_rows`. Rename it, or amend the plan.
- W3g checks the cap, the count, `_lookup == density_at`, `_lookup_mean * length == mass_between`
  and total mass to 1e-12. It does not check rev 3.1's numerical-integration clause (4e-13 with a
  200-node rule). Add it; it would also have caught finding 2 on a row that hits the cap.
- The knot tolerance is 1e-12, where rev 3.1 section 3.1 still says 1e-10. Amend the plan text.
- W12 counts knot computations with a monkeypatched recorder, not a private counter. The evidence
  is the same, so no change is needed. The 30 s wall bound matches rev 3.1.
- Rev 3.1's hazard-walk W7 case depends on the rebase onto #646, which is not on `origin/main`.

### 10. Minor: rebase before merge

The branch base `1b3148dd` is 40 commits behind `origin/main` (`709e2207`), and the gap includes
Fix-5 (#645), which adds 121 lines to `sequential.py`, one of the files this PR edits. Rebase,
then rerun the targeted tests and W7 and W10.

### Nits

1. `test_point_vector_treatment.py:_same`: limit the singular mask to the condition-number fields
   (`result.fluctuations`), not every number above 1e15.
2. `test_mtp_declared_support.py::t_a5`: the binding witness asserts only `!=`. Assert a minimum
   size, or the direction toward the truth on this law.
3. When a declared bound equals a bin edge exactly, `_read` gives the point `u = e_k` to bin `k`,
   whose effective width is 0, so the density there reads 0. This is measure zero for a continuous
   dose, but heaped doses at a bound can hit it.
4. `test_mtp_pricing_design.py:_node_one_hazard` clips bin indices to `bins - 1`, which assumes
   `B == K`. That holds today (`B = 64`) but breaks silently if the grid refines that law.
5. The plan's W3a, W3c, W4a (floor) and W4c (relative-test) mutations are not in-suite controls.
   I ran them all and each is killed (table). Adding them in-suite is optional.

## Check-by-check

1. **Correctness against the plan.** The grid matches `grids4.py:gap_edges` line for line: an
   equal-mass core, `h` from the interior core bins, gap bins with the relative test, the outer-end
   floor, and core edges kept. The reading matches 2.4: projection, floor on projected mass,
   per-row segments, the nearest-secant end rule, the fixed point, the closed-form rescale and
   flat one-bin segments. `density_at`, `mass_between`, `_lookup`, `_lookup_mean`, the mixed atoms
   (`MixedDensity.mass_between` delegates), the vector interval paths (`_collapse_paths` carries
   overlaps that `_lookup_mean` reads) and the branch ratios (unchanged; two memoised calls) are
   consistent. A randomised sweep (`probes/integrate.py`) finds `_lookup` equal to `density_at`
   bit for bit, `_lookup_mean` within 4e-16, and numerical integration within 3e-10 of the closed
   form on every non-degenerate row except the two rows of finding 2. Occupancy travels with the
   edges at all three callers (unwitnessed at two, finding 6). The dose-response quadrature passes
   the centres, and the estimator checks that the fitted density uses the rule's edges.
2. **Deviations.**
   - Knot tolerance 1e-12: safe. Exact Gaussian masses at n = 20,000 and B of 92 to 94, with dose
     scales 1e-6, 1, 1e6, a 1e9 offset and a strong covariate, converge with 0 capped rows at
     1e-10, 1e-12, 1e-13 and 1e-14 (`probes/tol.py`). The cost is +15 to 20% passes over 1e-10.
     Knot values stay below about 100 in magnitude, so rounding is about 1e-14. Accepted.
   - A separate warning for a policy that moves nobody: accepted. The message is accurate, the
     natural course is still exempt (`branch.identity`), and the vector site skips unmoved
     components.
   - A support past every edge does not rescale: accepted. The rescale would divide by `sum p = 1`
     up to rounding, and skipping it keeps an uncut fit bit-identical (t_a5).
   - "No row-wise break is equivalent": rejected (finding 3).
   - W3a second-secant and W3c unlimited-secant mutations: I ran both, and both are killed. Under
     the second-secant mutation, W3a's end-bin clause fails (head 0.998 against tail 0.952); W3g
     fails too. Under the per-bin unlimited-secant mutation, W3c fails, and so do W3a, W3g and
     W9ab[U].
3. **Tests.** Every listed witness exists (W1 to W10, W12, W3g, W9e; W11 is PR 4). I ran 17
   source mutations; the table follows.
4. **Shared-test edits.** The table at the end.
5. **The two failing study tests.**
   - `test_rm18_comparator_density_diagnostic::test_one_refit_reproduces_its_committed_rows`:
     expected. Only the binned arm (Cb, the registered `shift-policies` fit) moves, by 6.2e-4.
     Plan 3.5, 4.2 and 5.3 list this regeneration. Regenerate the committed rows under a declared
     run (about 4 CPU-h). After that, `test_the_committed_pair_reproduces_the_registered_excess`
     and the roadmap's printed `(0.064762, 0.043925)` will need the new values; re-read the RM18
     owner row then.
   - `test_dose_response_design::test_the_rejected_main_terms_control_was_too_close`: a defect,
     not a regeneration (finding 1). The 0.687 is an artefact of `(1/B)/width` on a 76-bin refined
     grid. On the record's own 32-bin marginal the value is 0.405, inside the record.
6. **Speed.** The reading is vectorised. Rows go in blocks of about 500,000 entries, the fixed
   point iterates only the rows still moving, and readers gather per-row arrays. On law G and C
   at n = 20,000 with the oracle hazard, on one idle thread: point fit 1.28 s and 1.57 s; the
   knots of one density 0.92 s and 1.23 s at B = 92, in 26 and 32 passes (`probes/speed.py`). The
   shipped fit is 0.17 s. The 20,000-row fits inside W1 average about 3 s while the suite runs.
   This is well inside W12's 30 s.
7. **Docs.** The PR-1 pages of section 6 are updated: `point-treatment-tmle.md`,
   `longitudinal-tmle.md`, natural-extension row (p), `dose-response.md`, `estimands.md`, both
   notebooks re-executed, `references.md` (Scott locator and scope, Díaz-van der Laan, Kooperberg
   and Stone, arXiv v4), the unnormalised-weights note, `validation-methods.md` (review 3,
   finding 4), the `Support` docstring, the RM18 README and the `discrete_law_policy_point`
   docstring. Gaps are in finding 8. The pages for evidence, the index and regenerated methods
   belong to PR 2 and PR 3. The prose ledger is clean.

## Source mutations

| id | mutation | killed by |
| --- | --- | --- |
| m1 | no segment rescale | W3a, W3g |
| m2 | second-secant end bins (plan W3a) | W3a end-bin clause, W3g |
| m3 | per-bin unlimited central slopes (plan W3c) | W3c, W3a, W3g, W9ab[U] |
| m4 | floor removed | W3a, W3b steep, W3d; **not** W9 (finding 3) |
| m5 | empty bins treated as active | W3d, W8 |
| m6 | uncorrected knots | W3a, W3b (both), W3f, W3g, W9ab[U], W9c |
| m7 | `sequential.py` occupancy from fit rows | W10 |
| m8 | support not passed to the mixed continuous fit | W9e |
| m9 | grid floor removed | W4a (all four), W4c |
| m10 | relative gap test removed | W4c |
| m11 | `sequential.py` support not passed | W7 (both) |
| m12 | point support not passed (`_nuisance`) | W7 (both) |
| m13 | floor allowed to merge across core edges | W4a, W4c, W10 |
| m14 | vector `support_on` returns None | **survives** (finding 4) |
| m15 | vector occupancy not passed | **survives** (finding 6) |
| m16 | dose-response estimator breaks without centres | **survives** (finding 7) |
| m17 | mixed `edge_rows` occupancy not passed | **survives** (finding 6) |

## Shared-test edits

| test | edit | needed? | power kept? |
| --- | --- | --- | --- |
| `test_mtp_atoms` ORACLES["A"] | knee 6.0 to 6.2 | yes. At 6.0 the rule-off gap is 6.6e-5, below `CAUGHT = 1e-4`. The polygon keeps the undeclared atom's spike local, so moved images that stop below the atom no longer see it | yes. At 6.2 the atom rows lie inside the moved images and the gap is 2.7e-3 (27 times `CAUGHT`). The control still shows that rule A is needed |
| `test_mtp_atoms` `_mixed_law_density` | passes `occupied` | yes (new required field) | yes |
| `test_shift_fit` coarsened shift | ESS ordering replaced by largest weight above 1.5 times the bare ratio's, and the ESS values differ | yes. The ordering is not a general property; on the new reading the ESS values are 0.5700 against 0.5643 | yes. The largest weight is 5.13 against 2.56. A support report that omitted `1/pi` would fail it |
| `test_point_vector_treatment` h1 `_same` | numbers above 1e15 in both readings skipped | yes. `result.fluctuations` holds a singular-Hessian condition number, 2.6e17 against 4.7e17 | yes. psi and SE are still compared at 1e-12, and every other number at 1e-9 (nit 1: narrow the mask) |
| `test_mtp_declared_support` t_a5 | bound moved past every edge for bit-identity; binding-bound witness added | yes. By design a support now enters the reading | yes, and it gains a nonzero witness (nit 2) |
| `test_mtp_component_atoms` T-b6 PINS | density rows re-recorded | yes. A rounding change: sum of squares 2e-12 relative, one curve entry 1 ulp, psi bits unchanged | yes. This is a regression pin, not a validation test |
| `test_mtp_component_atoms` `_density_as_mass` | mutation follows the 4-tuple paths | yes | yes (the mutation still fails its test) |
| tutorial callbacks, dose-response | bounds re-derived (13 points, 3 pairs, both bandwidths separate, kish at 30 is 15.9 to 17.8, the 25% pair flagged) | yes (re-executed outputs) | yes. These are semantic checks of seeded output, with bands as narrow as before |
| tutorial callbacks, interventions | ESS bands, mean-ratio band (0.93 to 0.998, +1.0 lowest), `1.03` unprinted decimal, sensitivity `-1.1` | yes | yes. The control (current practice reads exactly 1) and the nonzero witness are kept |
| `check_exactness` | adds "no support bin has an occupied neighbour" | yes | strengthened |
| discrete-law fixtures (`discrete_law_shift`, `_shift_cde`, `_policy_point`, `_vector_density`, `longitudinal_mtp`, `discrete_law_longitudinal_mtp`) and their test callers | support points flanked by empty bins; `occupied` passed | yes | yes. Tolerances are unchanged, and `check_exactness` holds the width condition |
| `test_density_bins_consistency` | factor 0.5 tightened to `FALL = 0.007`; two mutations added | yes | strengthened (witness 0.0037; mutations 0.041, 0.21, 0.015) |
| `test_density.py` | constant-in-bin and crossing tests replaced; same-row test made self-consistent | yes (plan 4.2) | yes. The same-row test is weaker alone, but W3e covers it |
| `test_vector_density_route` | warning text, uniform doses so `B = K` in the byte count, `_lookup` signature | yes | yes |
| `test_vector_density_mutations` | edit strings follow the code | yes | yes (both mutations still caught in my run) |
| `test_policy_point_exact`, `test_shift_submodel`, `test_influence_gateaux_shift*`, `test_remainder_shift_cde`, `test_intervention_load_diagnostics`, `test_oracle_shift` | flanked edges or occupancy, and the moves-nobody warning text | yes | yes (no expected value or tolerance changed) |
| RM18 `run.py` stub | `crossing_fraction` to `flat_fraction` returning 0 | yes | yes |
| `test_dose_response_design` | **not edited, and needs it** | yes (finding 1) | the one-line fix keeps it |

## Re-review (remediation at `64cc79ee`)

Reviewed: `64cc79ee`, exactly, in a detached worktree pinned at that sha (removed afterwards).
That is the 7 original commits rebased onto `origin/main` `709e2207`, then `078f16e9..64cc79ee`,
one commit per finding. Later commits on the branch (PR 4 and PR 5) are out of scope.

**Verdict: merge-ready after studies.** Every finding is fixed and has a witness that fails under
its mutation. The one remaining failure is the expected RM18 regeneration.

**Rebase.** `git range-diff 1b3148dd..ca098c98 709e2207..af09b576` reports all 7 commits as
patch-identical (`=`). In `sequential.py`, the PR-1 hunks match the original ones, and Fix-5's
hunks (`1b3148dd..709e2207`) appear unchanged in `ca098c98..af09b576`. Nothing from Fix-5 was
lost.

**Targeted tests** at `64cc79ee`: the same 58 files, `-n 3`, single-threaded BLAS: **2,313
passed, 1 failed** (16 min). The failure is `test_rm18_comparator_density_diagnostic::test_one_refit_reproduces_its_committed_rows`,
where Cb's refit rows differ by 6.21e-4, the same value as before. Ruff, mypy (density) and the
prose tests (33) are clean. A randomised sweep of every reader (`probes/integrate2.py`) now finds
no non-degenerate row that fails to integrate to one; before the fix it found 2. Speed at
n = 20,000 with three test workers running alongside: point fit 1.65 to 1.95 s, knots 1.07 to
1.34 s.

| finding | fix | witness and mutation (run at `64cc79ee`) |
| --- | --- | --- |
| 1 blocker, dose-response record | the fixture reads `_equal_mass_edges` (32 bins), with a comment | `test_dose_response_design` passes; the record reproduces (main_terms 0.405, positive 0.017, control 3.03) |
| 2 major, overflow | half-bin integrals in log space, taken from the larger end, combined by log-sum-exp per segment; a non-finite segment raises instead of being zeroed; `integrated()` is now `mass_between(e_0, e_B)` | `test_w3a_a_steep_segment_keeps_its_mass` (the constructed row) fails only under r1, which restores the old integral and the zeroing; r4 (no rescale) fails it and W3a, W3g |
| 3 major, floor without support | W9ab gains `min >= 0.01, error <= 1` without a support, and an in-suite floor-0 control | m4 (floor 0) now fails `test_w9ab_ignoring_the_declared_support_fails[U, B]` as well as W3a, W3b, W3d and W8 |
| 4 major, vector support | W9f spies on the joint route's bounds at the observed design and at the flag-on design, then reads exact masses on them; it has an in-suite control | m14 (`support_on` returns None) fails W9f |
| 5 minor, `flat_fraction` rows | it requires full arrays (otherwise `ValueError`); the vector caller passes every row and the share counts only the moved rows | r5 (the subset caller restored, the size check removed) fails the new W8 case |
| 6 minor, occupancy | W10 gains a mixed-dose `edge_rows` case and a vector `fit_rows` case | m17 fails the mixed W10; m15 fails the vector W10 and W9f |
| 7 minor, estimator centre breaks | a quadrature spy in a `DoseResponseTMLE` fit asserts that the breaks contain the edges and the centres | m16 fails it |
| 8 minor, docs | both "conservative" claims removed (point and longitudinal pages); the replacement text is accurate (with a correct outcome regression the ratio error does not bias at first order, and the Wald variance reads the fitted ratio) | prose clean. The classifier guidance is left to PR 5 under rev 3.1, which is acceptable |
| 9 minor, rev 3.1 names | `DensityDiagnostics.density_reading_passes` and `density_reading_capped_rows`; W3g gains a fit-level count and the 200-node numerical clause at 4e-13 | r3 (`capped = 0`) fails all three W3g tests |
| 10 minor, rebase | rebased onto `709e2207` | see Rebase above |

Earlier mutations, re-run against the new witnesses: m2, m3, m5 to m12, m14 to m17 are all killed
(m2 by W3a and W3g; m3 by W3c, W3a, W3g, W9ab[U] and the dose-response rule).

**New shared-test edits.**

| test | edit | needed? | power kept? |
| --- | --- | --- | --- |
| `test_point_vector_treatment` `_same` (nit 1) | singular mask limited to `where == "result.fluctuations"` | yes | strengthened: every other member is compared at 1e-9 again |
| `test_mtp_declared_support` t_a5 (nit 2) | `!=` becomes `abs(moved) > 1e-4` | yes | strengthened: the measured move of 7.7e-4 leaves a margin of 7.7, and the threshold sits far above rounding |
| `test_mtp_pricing_design` `_node_one_hazard` (nit 4) | index clip `bins - 1` becomes `edges.size - 2` | yes (robust to `B > K`) | yes; no change today (`B = 64`) |

**Bin-edge source fix (nit 3).** `_read` maps a value on the left edge of a bin whose effective
width is 0 back to the bin that edge closes. That is exactly the case of a value equal to a row's
upper bound on an edge. Other cases are unchanged: a value outside the support still reads zero
through bin `index - 1`, and with no support no bin has zero width. `test_w9c_a_bound_on_a_bin_edge_reads_the_bin_it_closes`
checks the left limit to 1e-12 and zero one ulp above it, and r2 (fix disabled) fails it.
`mass_between` is unaffected, because a single point has no mass.

**Before merge:** regenerate the RM18 diagnostic's committed rows under a declared run (about
4 CPU-h), then update the registered-excess pin and the roadmap's `(0.064762, 0.043925)`.
