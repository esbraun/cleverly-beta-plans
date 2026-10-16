# X43 implementation review: remediation

Review: `X43-impl-review.md` (2 blockers, 2 majors, 9 minors, 4 nits). Branch
`claude/project-thread-k08mub`. Scratch: `/tmp/claude-0/x43-remed/`. Counts: 14 adopted as written,
3 adopted with a reasoned change (3, 6, 7), 0 rejected in full. Three parts are rejected with a
measurement (marked "rejected part").

| # | sev | disposition | what changed |
| --- | --- | --- | --- |
| 1 | blocker | adopted; rejected part: exact local compare of the point T16 against the CSV | see below |
| 2 | blocker | adopted | see below |
| 3 | major | adopted with change | see below |
| 4 | major | adopted | see below |
| 5 | minor | adopted | the margin is asserted |
| 6 | minor | adopted for the floor; shares retained with reasons | see below |
| 7 | minor | adopted (reword and keep the guard) | see below |
| 8 | minor | adopted | `TestC8TheFailureVocabulary` |
| 9 | minor | adopted except the roadmap lines | see below |
| 10 | minor | adopted | `tmle.py` g_bounds text |
| 11 | minor | adopted | `architecture-invariants.md` |
| 12 | minor | adopted | `longitudinal-tmle.md` |
| 13 | minor | adopted (mask) | `solve_multinomial_mechanism` |
| 14 | nit | adopted | `Incremental._check_factor` |
| 15 | nit | adopted | `MechanismFluctuation` docstring |
| 16 | nit | adopted | docstring and test |
| 17 | nit | adopted | paragraph reflowed |

## 1. Binary surface bit-identity (blocker)

Cause confirmed. `_weights` computed `tilt * (num / den)` where main computed `(tilt * num) / den`.
`ipsi.py` now has `tilt_product_binary(tilt, arm, pi, delta)` with main's order, and
`_extend_tilt` (replacing `_tilt_factor`) dispatches to it on two levels and to
`tilt * tilt_factor_general` on more. The other binary sites (`tilted_density_binary`,
`mechanism_term_binary`, point `_tilt_binary`) already used main's operations.

Verification. The reviewer's `binsurf.py`, run under HEAD and compared with the `old.npz` from
`git archive origin/main`: 100 arrays, 0 not identical, max abs diff 0.0
(`/tmp/claude-0/x43-remed/binsurf_head.log`, `cmp.py`).

New fast bitwise witnesses (`np.array_equal`, valid on every platform because elementwise IEEE
operations are platform independent):

* `test_ipsi_binary_surface.py::TestTheBinaryBranchRunsTheOperationsOfTheBinaryCode`: the running
  tilt product, the mechanism term and the tilted density against main's longhand expressions at
  three multipliers, and a mapping that names level 0 against its scalar. The product test also
  asserts that the reordered expression `tilt * (num / den)` differs in more than 100 entries, and a
  one-off mutation to that order fails the test.
* `test_incremental_binary_surface.py::TestTheBinaryBranchRunsTheOperationsOfTheBinaryCode`: the
  point `values`, `weights`, `binary_derivative` and `normaliser` against main's `_tilt`.

T16. Longitudinal: `EXACT = os.environ.get("CI") is None` (the pattern of
`test_point_survival_law.py`); local runs compare with `==`, CI with `rel=1e-12, abs=1e-12`. The
refit of 15 replicates equals the committed rows to max abs diff 0.0 on this machine
(`csvcmp.py`). Point: `rel=1e-12, abs=1e-12` everywhere. **Rejected part:** the plan's "max abs
diff 0.0 locally" cannot hold for the point rows. The committed point CSV differs from a refit by
2.8e-16 (psi) and 9.9e-17 (SE) on this machine, and the refit of `origin/main` is bit-identical to
the refit of HEAD, so the gap is the platform of the CSV and not this change. An exact local
compare would fail on any machine other than the one that wrote the CSV. The point bit-identity is
carried by the HEAD-versus-main comparison above and by the new array witness.

## 2. Mutation controls accept any exception (blocker)

`test_categorical_ipsi_mutations.py` no longer catches an exception. Each witness returns a `Gap`
(largest estimate distance and largest curve distance from the oracle). The shipped source is
checked against `ESTIMATE_TOLERANCE = 1e-10` and `CURVE_TOLERANCE = 1e-8`. A mutated source must
run to the end and leave `max(gap) > 1e-4`; an exception fails the test. M7 is now well defined:
`factors = (self.node_factors[0] or self.node_factors[time - 1]) if self.node_factors else None`
(node 1's factors where node 1 is a tilt). Measured gaps (estimate, curve): M1 2.2e-16, 2.27;
M2 term 0.33, 4.86; M2 factor 4.7e-15, 8.02; M3 term 0.175, 2.47; M3 factor 3.4e-15, 10.4;
M4 3.2 and 1.06 (curve); M7 **0.045** (estimate), 2.47 (curve); M8 8.76 (curve); M9 1.70 (curve);
M10 0.11, 12.0; M11 0.31 to 3.8 (unchanged). The point file got the same structure (finding 3).

## 3. M5 (major)

The planned armwise M5 is implemented, and the old M5 is kept, with a change to the requirement.
The test file `test_categorical_incremental_mutations.py` now holds three mutants of the mechanism
update, all measured on C1t:

| mutant | what it does | witness | gap |
| --- | --- | --- | --- |
| M5 | `solve_mechanism` once over the K stacked one-versus-rest responses (one shared epsilon, unnormalised) | simplex | 1.12e-3 |
| M5a | `solve_mechanism` per arm (the `solve_armwise_bounded_mechanism` pattern, epsilon per arm) | shape (epsilon width minus tilts) | 6 |
| M5b | the old M5: the softmax solver drops its row normalisation | simplex | 4.99e-5, margin 1e-5 |

**Rejected part: "require bias minus closed-form remainder > 1e-4".** Measured: M5a gap 2.4e-14,
M5 gap 1.0e-10. The identity "bias equals the remainder at the targeted pair" holds for every pair
that solves the two estimating equations, by whichever route. The tilt `q = g f / (g'f)` is scale
free in each row of g, so a row-unnormalised g* does not move it. The armwise update has K R free
parameters and solves a larger system than the softmax one. On the three-cell law it saturates g
(bias moves from -9.1e-3 to -2e-14 and the closed form moves with it). No mutant of the update
route can fail the identity unless it also breaks the equations. What the softmax solver adds,
and what a test can see, is the simplex and the single epsilon shared by the arms. Those are the
witnesses, each with a gap above 1e-4 except M5b, which rescales rows and nothing else (the
estimate does not move; the margin is five orders above the witness tolerance of 1e-12 and is
stated in the test). The reasoning is in the test module docstring.

## 4. Compositions without a fast test (major)

New file `tests/unit/test_categorical_incremental_compositions.py` (point, K = 3), and class
`TestC14Compositions` in `test_categorical_ipsi_exact.py` (longitudinal). The learners are the
saturated cell learners, which honour weights; they make each identity exact.

| composition | identity | tolerance | nonzero witness |
| --- | --- | --- | --- |
| integer weights, saturated | weighted fit equals the fit on duplicated rows | 1e-12 (measured 8e-16) | weighted minus unweighted 5.9e-3 |
| integer weights, main terms | the same through the mechanism fluctuation (g* too) | 1e-8 (measured 1e-11), g* 1e-7 (2.3e-10) | 5.4e-3, g* 8.4e-3 |
| `id=` singleton | equals the iid fit: estimate, SE, curve | 1e-12 | |
| `id=` clusters of 4 | SE equals `sqrt(G/(G-1) sum s^2)/n` longhand | 1e-12 | 2x the iid SE |
| 5-fold cross-fit, 5 exact copies as 5 clusters | equals the exact functional | 1e-12 (measured 1e-16) | |
| 5-fold cross-fit, main terms | both scores below `SCORE`, rows on the simplex, failure `None` | | mechanism movement 3.3e-3 |
| `retarget` | reproduces the estimates on the cached nuisances, saturated and weak | 1e-12 (measured 0.0) | |
| `IPSISet.subset` | every array sliced, `normaliser = g' f` | exact | |
| bootstrap, 4 replicates | each draw equals the public fit on the resampled rows; plain estimate unchanged | 1e-8 | draws spread above 1e-3 |
| longitudinal weights, `id=`, cross-fit, bootstrap | the same four identities on the three-level node | 1e-12, 1e-10 (bootstrap) | weights 4.2e-3 |

Teeth: dropping the weights in the softmax solver fails the weak weights test; the `subset`
constructor rejects a mis-sliced array. The longitudinal binary path has weights, `id=`, cross-fit
and bootstrap; `retarget` exists only for the point estimator.

## 5. Narrow margins (M6, M2 covariate)

Adopted by asserting the margin. Measured identity gaps: M6 1.73e-4, M2 covariate 3.18e-4; M6 also
fails `covariate_is_centred` at 0.71. The control requires 1e-4 on the named witness. No
strengthening of `MainTermsTreatment` was needed.

## 6. Weakened floors

* `MIN_SHARE = 0.05`, `MIN_EVENT_SHARE = 0.02`: retained. Reason: they bound the share of the curve
  variance that a mechanism term holds, not its detectability. The detectability is measured: a
  dropped or partial term moves the curve by at least 0.3 (mutation table above), eight orders above
  the `1e-8` curve tolerance. The laws come from a hill climb on the quarter grid of hazards that
  maximises the smallest margin of the nonzero rules, asserted at import (`nonzero_margins`,
  smallest margin 1.07),. The shares are what that search achieved. This
  remediation did not search for laws with higher shares.
* C3 `MEAN_FLOOR`: strengthened from `1e-5` on three plans to `1e-4` on `natural` and `per_node`
  (measured 4.0e-4 and 9.8e-4, eight orders above the `1e-12` longhand tolerance). The `T_a` mean
  is 3.9e-5, below its own standard error of 5.3e-3, so it is no longer held to a floor; the
  longhand equality still covers it. The plan's `1e-3` is not reachable on any of the three plans
  with this learner pair (means are 1e-4 to 1e-3).

## 7. Absent-level stratum refusal

Derivation. In a stratum the mechanism step maximises the concave log-likelihood
`l(e) = sum_i w_i log g_e(A_i | W_i)`, `g_e(a | W) proportional to g(a | W) exp(e'H(a, W))`. Along a
direction d, `l(td)` tends to `t [d'H(A_i, W_i) - max_a d'H(a, W_i)]` plus a constant, so `l` is
bounded and the supremum is not attained only if some d separates: every observed level maximises
`d'H(., W_i)` in its row. For one tilt: every observed level is the arg-max, or every one is the
arg-min, of `H(., W_i)`. An absent level is neither necessary nor sufficient. New test
`test_an_absent_level_does_not_by_itself_remove_the_root`: level 0 never occurs, H is mixed across
rows, the solver converges at epsilon of finite size with score below 1e-10. The existing test
(every observed level is the arg-min) has no root and drives epsilon below -10.

Decision: keep the data-only refusal, reworded. `H` holds the fitted outcome regression, so the
condition cannot be read before any learner. Main's binary guard refuses on the same data-only
criterion, and a relaxed rule needs a separation check after the outcome fit and a defined estimate
when it fails, which is a design change outside this row. The docstring states the derivation, the
refusal says "may have no finite root", and `scope-and-refusals.md` and `point-treatment-tmle.md`
say the same.

## 8. Failure vocabulary

`TestC8TheFailureVocabulary`: the separated case with `max_iter=5` gives `converged False` and
`failure == "max_iter_reached"`; a NaN covariate gives `"nonfinite_step"`; a solved case gives
`None`. `"line_search_exhausted"` has no constructed case and no test (the review did not ask for
one).

## 9. Documentation

Fixed: `scope-and-refusals.md` (the `intermediate=` row now reads `intermediate=` with
`incremental=`, `api_redirection`, as `tmle.py` raises it; the variance row names the K-level
term), `references.md` (the de Aguas entry no longer reads as a refusal of the categorical fit),
`architecture-invariants.md`, `longitudinal-tmle.md`, `point-treatment-tmle.md`. **Not changed, by
instruction:** `docs/roadmap.md` (the B4 row and the X43 section). They are removed when the
study registers; the progress file says so.

## 10 to 17

* 10: the `g_bounds` refusal quotes `q_delta(a) = delta_a g_a / sum_b delta_b g_b`; the refusal test
  follows.
* 11: `architecture-invariants.md` scopes bit-identity to estimate, curve, SE and fluctuation and
  names the two changed diagnostics (`min_propensity` over both columns, `delta` as label pairs).
* 12: `longitudinal-tmle.md` states the rate condition in the form of Kennedy (2019), Theorem 3,
  over the levels, plus the Kim et al. Theorem 5.1 products. The statement is the reviewer's text and
  the point page's verdict row (ae) form. Nobody re-read Theorem 3 in this remediation.
* 13: exact zeros of g stay zero in the softmax solver (support mask, guard on positive entries).
  Test: `TestC8AnExcludedLevelStaysExcluded` (fails against the clipped source). The two-level
  solver still clips at 1e-12, to keep the binary arrays; the docstring says so.
* 14: `Incremental` coerces with `float()`, refuses str and bytes, and raises `DataError`
  ("must be a number"). A list of pairs is read as the mapping.
* 15: `MechanismFluctuation` fields are under `Parameters` as `name : type`, one per entry.
* 16: the default name echoes the key as written; documented and tested.
* 17: the paragraph in `longitudinal-tmle.md` is reflowed.
