# X31 plan review, rev 3 (section 11)

Reviewer: plan-review subagent, read-only. Scope: `X31-plan.md` section 11, which supersedes the
deferrals in sections 1, 10.1, 10.2 and 10.8. I checked it against `CLAUDE.md`, `AGENT-BRIEF.md`,
`X31-plan-review.md`, `X31-progress.md` and the working tree of `claude/project-thread-11hqi6`
(stage 1 and 2 commits `9660e60..0241fd8`). I opened every file:line cited below in that tree.

Source access. The JASA PDF (`docs/references.md:661-667`) returns proxy 403 from this
container, so I could not re-read Equation (3), Section 4 or Theorem 3 first-hand. Locators are
taken from the first-hand record in `docs/references.md:661-686` and the shipped docstrings
(`sequential.py:1196-1201`, `policy.py:1286-1300`). That record describes Equation (3) as the
scalar piecewise formula: "the policy density of a piecewise map from each piece's inverse and
its derivative". The multivariate formula of 11.3 is therefore a natural extension and not a
published formula (M3).

Counts: **1 BLOCKER, 6 HIGH, 7 MEDIUM, 8 LOW.**

## Verdict on the 11.3 formula

The formula is **correct** under the natural-value semantics of 11.2: the categorical map reads
the natural values of every component, and dose `k` reads the natural categorical values and
the natural doses before it. Proof sketch: fix `c`. The dose map `T_c` is triangular, with
`b_k = f_k(d_k; c, d_<k, h)`. Its inverse is triangular too, with diagonal entries
`dbeta_k/db_k` taken at fixed `b_<k`, so `|det DT_c^{-1}| = prod_k |dbeta_k/db_k|`. A piecewise
`T_c` has finitely many branches, and each branch needs `beta_k` inside piece `j_k`'s interval
evaluated at `(c, beta_<k, h)`. The categorical image is a deterministic function of
`(c, beta)`. So `P(C' = c', B in db) = sum_c sum_j 1{d^C(c, beta^j, h) = c'} 1{valid}
g(c, beta^j | h) prod_k |dbeta_k^j / db_k| db`. A randomizer mixes branches linearly.

Numeric check (scratch script, not committed). Law: `F ~ Bern(0.4)`, `D1 | F ~ N(F, 1)`,
`D2 | D1, F ~ N(0.5 D1 + F, 1)`. Policy: the flag goes to 1 where the natural `D1 > 0.3`.
`D1` goes to `D1 + 0.5` where `F = 1` and to `1.2 D1` elsewhere. `D2` goes to `D2 + 0.3 D1`.
The formula matched an 8-million-draw histogram at five points: 0.1066 vs 0.1053, 0.0220 vs
0.0221, 0.0765 vs 0.0771, 0.0690 vs 0.0685, 0.0845 vs 0.0840. These differences are inside the
Monte Carlo error. Each term of the formula appears in this check: the preimage sum over `c`
with a categorical map that reads a dose, a non-unit Jacobian, an earlier-dose read, and an
ordered inverse.

The formula holds. The plan's **implementation route** for it has four defects: B1, H1, H2
and M1.

## BLOCKER

### B1. A lookup density cannot evaluate the formula; it needs predictions at counterfactual conditioning designs

Evidence. 11.3 fits "one pooled-hazard density per dose (`fit_conditional_density`)" (plan
:449). `ConditionalDensity` stores the out-of-fold `(n, B)` bin probabilities at each row's
**own** covariates. Every evaluation is "a lookup into row `i`, not a model call"
(`density.py:241-262`, `density_at` at `:330-354`). `fit_conditional_density` has no
`predict_designs` (`density.py:514-621`). The scalar route works because Equation (3) changes
the **dose** only, so `h` stays fixed (`policy.py:1104-1126`). The joint formula evaluates
`g_k(beta_k | beta_<k, c, h)` at a candidate `c` that is not the row's observed `C`. For
`k >= 2` it also conditions on `beta_<k`, a preimage that is not the observed dose. These
conditioning rows depend on the plan, the branch, the candidate cell and the earlier pieces.
Point targeting adds more of them. `ratio_at[:, s, c]` (`policy.py:1977-1981`) needs both the
denominator and every preimage at each shifted value `d_s(A, W)`. `Mechanism.densities` holds
one `ConditionalDensity` per node (`sequential.py:294-296`).

Remediation. Specify the evaluation architecture before stage 3:
- `fit_conditional_density(..., predict_designs={key: design})` returns out-of-fold predictions
  at extra designs. Each fold's model predicts the held-out rows of every design, as
  `cross_fit_predictions(predict_designs=...)` does (`sequential.py:1207-1221`).
- Enumerate the designs. Dose 1 needs `(c, h)` for every categorical cell `c`, and these
  designs do not depend on the plan. Dose `k >= 2` needs `(c, beta_<k^j, h)` for every plan,
  branch, cell and earlier-piece combination. The point route needs the same designs again at
  every shifted value.
- Store per-row factor values at the evaluation points, not one `(n, B)` matrix per design (M4).
  Keep the observed-design `ConditionalDensity` of each dose for the support report and
  `warn_if_unresolved`. Change `Mechanism.densities` to key by `(node, component)`.
- Add a witness that each counterfactual-design prediction comes from the row's held-out fold
  model, the W7 analogue. Add a mutation that predicts those designs with an all-rows model.
- Pin a `dumps`/`loads`, `subset` and `retarget` round trip of the new stored arrays.

## HIGH

### H1. Reusing `_PieceBranch`'s identity shortcut gives a wrong ratio (counterexample)

Evidence. 11.3 says the piece indicators "sum over the declared pieces as `_PieceBranch` does"
(plan :458). The scalar branches add an identity piece as a ratio of exactly one. These are
`_PieceBranch.ratio` at `policy.py:1122-1125`, the `Piecewise` uncovered set at `:1056-1059`,
the `Shift` cap hold at `:985` and the `Scale` cap hold at `:1015`. A ratio of one is right only
when nothing else in the conditioning moves. In the joint formula the identity piece of dose `k`
contributes `g(c, ..., b_k, ... | h) / g(c', b | h)`, and that is not 1 when `c != c'` or
`beta_<k != b_<k`.

Counterexample. Take `F ~ Bern(p)` and `D | F = f ~ g_f`. The policy sets the flag to 1 and
leaves the dose alone (an identity piece, or a `Shift` whose cap holds the row). The true ratio
at `(1, b)` is `[(1 - p) g_0(b) + p g_1(b)] / [p g_1(b)]`. The per-component shortcut gives
`1 / p`, which is wrong whenever `g_0 != g_1`.

Remediation. In the joint formula, treat each identity piece and each cap-held set as an
explicit piece: inverse = identity, derivative = 1, and bounds as declared. Never add an
indicator of one. Translate `Shift`, `Scale` and `Piecewise` caps into explicit pieces for the
joint evaluator. Add witness W17: a flag move plus a capped dose shift, with `g_D(. | c)`
depending on `c`. Add mutation M14: the identity-piece shortcut. W17 must catch M14 above
`CAUGHT`.

### H2. The per-component check verifies observed frames only; the formula reads counterfactual frames

Evidence. `check_continuous_policy` runs `_check_partition`, `_check_monotone` and
`_check_ties`. Each reads `frame()`, the row's **observed** frame (`policy.py:1349-1361`,
`:1384`, `:1402-1403`, `:1426-1427`). `_joint_branch` builds that frame from the natural values
(`policy.py:1738-1806`). The density formula instead evaluates dose `k`'s bounds, inverse and
derivative at `(c, beta_<k, h)`, and it evaluates the categorical map at `(c, beta)`. Rows with
`C_i != c`, and every `beta_<k` that is not an observed dose, are never checked. A piece set
can partition `D2` at the observed `D1` and overlap at `beta_1`. In that case `assign` takes the
last matching piece, while the ratio counts both pieces. 11.1 claims that "the check stays per
component" (plan :417), but the check covers the assign direction only. Piece bounds that read
earlier doses, which 11.2 allows, are where this case is likely.

Remediation. Run the partition, monotone, inverse and derivative checks of each dose component
on every frame that the ratio evaluation uses. These frames are each categorical cell
substituted for `C`, and each `beta_<k` the formula produces. On the point route they include
the frames at shifted values. Check that the categorical map returns a level at each of those
frames. Pin one refusal test: pieces that partition `D2` at the observed `D1` and overlap at a
`beta_1`.

### H3. Witnesses W13 to W16 and mutations M10 to M13 are blind to several terms

Evidence and remediation, one row each. Several terms vanish at the truth. The rev 1 review
found the same pattern in W4 (H4 there).

| gap | why it is blind | remediation |
| --- | --- | --- |
| M12 and M13 against W15 | W15 "dose 2 shifted by an amount that reads the natural dose 1" does not move dose 1. Then `beta_1 = b_1`, so a reading of the shifted dose 1 equals a reading of the natural dose 1, and both mutations change nothing | W15's policy also moves dose 1, and `g_2` depends on `d_1`. The oracle computes the shifted-dose-1 estimand, and the law makes it differ by at least `1e-2` |
| M10 (Jacobian dropped) | every planned coarse-law map is a shift with `|J| = 1` | add a `Scale` on dose 1 and on dose 2, and a dose-2 factor that reads the natural dose 1 (for example `D2 * s(D1)`). Use a geometric grid, such as `{1, 2, 4, 8}` with edges at `0.75 x` the point, so that every power-of-two scale is exact under `exact_bins` (widths proportional to the points). Run M10 once per dose |
| ordered inverse frame | no mutation evaluates dose 2's inverse, bounds or derivative at the observed `b_1` instead of `beta_1` | add mutation M15 against W15, with dose 1 moved |
| candidate-`c` frame on the density route | the M3 analogue is missing: dose maps evaluated with the observed (assigned) flag instead of the candidate `c` | run the W4 plan (flag set to 1, dose gated on the natural flag) on the density route as part of W13. Add mutation M16 |
| categorical map that reads a natural dose | W16's flag map reads no dose. Evaluating `1{d^C(c, ., h) = c'}` at the observed `b` instead of at `beta(c, b)` is invisible | add witness W18: a flag map that reads the natural dose, with the dose moved (the numeric-check policy above). Add mutation M17 |
| targeting terms on the density route | the point `ratio_at` and the longitudinal fluctuation weights vanish on the exact law with a saturated `Qbar` (rev 1 H4; stage 2 measured M7b at `7e-16` on W1) | add W8-density: a misspecified outcome on a sample, point and longitudinal, `abs(mean IC) < 1e-10` after targeting. Add mutation M18, `ratio_at` evaluated at the observed value, caught on W8-density |

`exact_bins` is valid for several densities when four conditions hold. The hazard learner is
saturated over `(covariates, bin)` (`CellProbabilities`). The frames realize the law by integer
counts. Every conditioning cell `(c, beta_<k, h)` with a positive earlier factor has positive
probability, so it is in training. Each dose's grid gives widths proportional to that dose's
Jacobians. An unseen cell predicts the marginal default
(`discrete_law_longitudinal_multivalue.py:215-220`). That default is harmless only when the
earlier factor is exactly 0, so the implementation must multiply the factors in order. L2
covers grid selection.

### H4. "Nothing is deferred" is contradicted by the stage 1 and 2 refusals that name X37

Evidence. Rev 3 removes `VECTOR_DENSITY_ROW` and "every refusal that names it" (plan :419). It
lists three remaining refusals (plan :421-430). The branch has 26 references to X37
(`grep -rn VECTOR_DENSITY_ROW src`), and the plan gives no disposition for most of them:

| refusal | where | disposition on the merits |
| --- | --- | --- |
| `delta=`, `strata=`, `intermediate=` on (a2) | `tmle.py:1605-1616` | **ship**. The scalar continuous policy fit supports a missingness or intermediate mechanism read at the assigned dose (`scope-and-refusals.md:337`) and baseline-stratum policy parameters (`:415`). A vector adds component columns to those designs, a fixed-dimension step |
| every assessment except `support` and `score_equations`, and every sensitivity row | `assessment.py:523-527` | enumerate. Port what the scalar continuous policy fit supports, such as the simulated common-cause surface for policy means and contrasts (`scope-and-refusals.md:415`). Give each remaining row a theoretical reason |
| a randomizer on one component | `policy.py:736-742` | **ship by reduction**. Independent component randomizers equal one joint randomizer over the product of the branches, with product probabilities (a finite partition) |
| `RiskRatioTilt` in a component | `policy.py:730-735` | see H5 |
| a triangular map | `policy.py:1827-1831` | replaced by `order` (11.2); rewrite the text |
| known mechanism, `treatment_delta=` | `causal_data.py:1806-1819` | keep, with the **general** reason. The package refuses a known density for any continuous treatment (`scope-and-refusals.md:52`), and `treatment_delta=` with `policies=` (`:50`). Cite those rows, not X37 |
| other estimands, other estimators, the spine | `tmle.py:1597-1604`, `causal_data.py:151-154`, `policy.py:2597-2604`, `study.py:1736-1753` | estimands: `ey_policy` and `ate_policy` are every policy estimand (`targets/builtin.py:765-775`), so the refusal reads "a policy fit reports these". Estimators: give CTMLE and DRTMLE the reason the scalar policy route gives. Spine: 11.5 |

Remediation. Add a table to 11.1 with one row per X37 reference: ship (with witness), or refuse
(with the theoretical reason and the scope-and-refusals row that already holds it for a scalar
treatment). Add a test that `VECTOR_DENSITY_ROW` and the string `X37` do not occur under `src/`
or `docs/`.

### H5. The stated reason for refusing `RiskRatioTilt` is wrong; the tilt reduces to a joint randomizer

Evidence. Plan :422-424 says the tilt "is defined through `g(c | h)` (it depends on `P`)" and is
"the same refusal the scalar route has". The package's own contract says the opposite.
`RiskRatioTilt` "draws a two-point randomizer of known law ... a randomized modified treatment
policy whose law does not depend on the data (Hoffman et al. 2024, Example 8)"
(`policy.py:589-596`). It ships at binary nodes: the `rr_tilt` scenario of `longitudinal-mtp`
(`canonical_longitudinal_mtp.py:18-20`) and `SURVIVAL_PLAN` (`tests/longitudinal_mtp.py`).
Only the induced density reads `g`, and that holds for every MTP. The scalar route refuses a
tilt on a **dose** only (`policy.py:1326-1330`). For a binary component and `delta < 1`, the
tilt is a randomizer between "keep" and "set to 0" with probabilities `(delta, 1 - delta)`.
For `delta > 1` it is a randomizer between "keep" and "set to 1" with probabilities
`(1/delta, 1 - 1/delta)`. `JointPolicy` already supports a known randomizer (W11).

Remediation. Accept `RiskRatioTilt` on a binary categorical component. Desugar it to the joint
randomizer, composed with any joint-level randomizer as a product. Add an exact-law witness on
both routes. Keep refusing a tilt on a dose (the scalar text) and on a non-binary component.

### H6. The study cannot see a ratio-formula defect in the point estimate

Evidence. Every density-route cell in 11.6 is `correctly_specified` (plan :500-505). With a
correct outcome regression, a ratio error moves the variance only, because the bias term is
the ratio error times the outcome error. The sibling study keeps two families that put the
ratio on the estimate: `double_robustness` and `inverse_necessity`, which uses "the outcome is
misspecified so the ratio carries the estimate" (`longitudinal_mtp_properties.py:8-27`).
`oracle_density_bins.py` (module docstring) sizes the oracle bins for exactly those
wrong-outcome cells. The ordered-map cell runs on the classifier route only (plan :505). That
route never evaluates the ordered inverse, the conditioning on `beta_1` or the Jacobian, so the
new mathematics of 11.2 and 11.3 has no study cell.

Remediation. Add `double_robustness/{point,longitudinal}_vector_density__outcome_wrong` cells:
oracle density, misspecified outcome, and power and bias computed in the design test. Use a plan
that moves the flag, has a many-to-one categorical preimage, a non-unit Jacobian and an ordered
read. Run `longitudinal_vector_ordered` on the density route, and keep the classifier cell
beside it. Add an `inverse_necessity`-style control: the density ratio with the preimage sum
cut to `c = c'`, or the dose-2 density conditioned on `b_1`, with the outcome wrong. Size R for
pass probability at least 0.90 under the brief's table, and size every control by exact-law
power. Per the user's rule, study time is not a reason to omit these cells.

## MEDIUM

### M1. `g_bounds` at a mixed node: consistent with the scalar continuous node, inconsistent with the categorical part

Evidence. At a scalar continuous node the ratio is unbounded and the treatment factor is one
(`sequential.py:867-869`). The point continuous ratio is also unbounded (`policy.py:1967-1972`).
11.3 copies this rule. A categorical node bounds its probability through the running
denominator (`sequential.py:1196-1201`, `:314-366`). A point categorical policy rebuilds the
ratio from the bounded mechanism (`design_at`, `policy.py:2417-2443`), so (a1) and W2 truncate
`g_C`. Consider a mixed node whose policy moves only the flag. Its ratio at `(1, b)` contains
`1 / g_C(1 | h)` with no bound, while the same policy at an all-categorical node is bounded.
`truncation_curve(mechanism=True)` cannot sweep it.

Remediation. Split the mixed-node density ratio. On the longitudinal route, put `g_C(C | H)` in
the bounded cumulative denominator, as `_categorical_node` does. The numerator is
`g^d(C, D | H) / prod_k g_k(D_k | D_<k, C, H)`. On the point route, bound `g_C` in the
numerator and the denominator, as `design_at` does. The classifier route cannot split, so state
that the two routes differ when a bound binds. Run W14 (route equality) on a law where no bound
binds. Add a witness: a flag-only `JointPolicy` at a mixed node equals the categorical-node fit,
with the bound binding. The support report reads `g_C` as categorical probabilities.

### M2. The spine (11.5) is under-specified and misses `density_bins`

Evidence.
- `density_bins` is in `_LONGITUDINAL_POINT_ONLY` (`methods.py:497-514`, entry at `:500`), so
  the longitudinal spine refuses it. `LTMLE` takes it (`estimator.py:2801`). The density route
  on the spine therefore cannot set the bin count. 11.5 says the tables are updated because
  `ratio` "is no longer point-only". `ratio` is in none of these tables; `density_bins` is the
  point-only field that matters.
- The class names are `PointTreatment` and `LongitudinalTreatment` (`study.py:383`, `:673`),
  not `PointTreatmentDesign` and `LongitudinalDesign`.
- `PointTreatment.treatment_kind` (`study.py:473`) decides the supported axes at
  `study.py:2197`, `:2605`, `:2802` and `:2823`. A vector design needs the fail-closed treatment
  of rev 2 H1 there.
- `ratio` on `CollaborativeTMLEMethod` and `DRTMLEMethod` (`methods.py:748`, `:874`) needs
  routing or a pre-fit refusal. `TMLE` ignores `ratio="classifier"` without `policies=`
  (`tmle.py:1643` is the only other reader), so on the spine it is an unused declaration.
  Refuse it, per the CLAUDE.md rule on explicit refusals.
- Known mechanism with `ratio="classifier"` refuses (`tmle.py:1643`). The spine must refuse
  that combination at `identify` or `estimate`, before any learner.

Remediation. Add `ratio` to `ModelSpec` and `SHORTCUTS["models"]`. `ModelSpec` is the right
home, beside `density_bins`, because both choose how the treatment-mechanism nuisance is
modelled. Route `ratio` and `density_bins` in both branches of `TMLEMethod.estimator_kwargs`
(`methods.py:649`), and remove `density_bins` from `_LONGITUDINAL_POINT_ONLY`. Add a spine
witness for a categorical point policy with `ratio="classifier"`, which exists at
`_nuisance.py:1311-1319`. Add `MethodAvailability` rows for vector designs. Fix the class
names.

### M3. The density route needs a natural-extension verdict row and its own remainder statement

Evidence. Rev 2 needed no row because the classifier route is published support (plan
:298-302). The density route and ordered maps rest on the scalar Equation (3) applied factor by
factor (M1 of the rev 1 review: change of variables is not on the Eligibility list,
`roadmap.md:241`). Section 11 has no linear-remainder statement, which the brief requires of
every plan that ships an interval. Section 4.4 covers the classifier only.

Remediation. Add a row to `natural-extension-verdicts.md` in the pattern of rows (a) to (c).
Base: Equation (3) and the Section 4 discrete formula. Steps: the chain rule, a finite partition
over categorical preimages, and Equation (3) per conditional factor. Include the objection
search and the inherited conditions. State in 11.3 that the remainder is not exposed: no
regression is fitted on an estimated index, because `beta` is a known function of observed
values. Also state the rate condition. The ratio error combines `K + 1` factor errors, and the
dose-`k` density conditions on `k - 1` continuous doses, so its learner rate degrades with `k`.
The product condition of Theorem 3 (page 853) applies to the combined ratio.

### M4. Memory and storage are not budgeted

Evidence. Each dose density builds its own long table of `n (B + 1) / 2` records
(`density.py:118-145`). Fold-parallel fits multiply it by `n_jobs`. The counterfactual designs
of B1 scale with `|cells| x prod_k J_k x branches x (1 + C)` on the point route, and the cell
cap is 20 (`validate.py:74`). At `n = 100k` and `B = 93`, one `(n, B)` matrix takes 74 MB. The
study's oracle bins grow as `n^(2/3)` (`oracle_density_bins.py`, 807 at `n = 8,000`). A node now
holds 2 densities and the longitudinal law has 2 nodes. The brief's memory trap (X12) applies.

Remediation. Store factor values per row, not matrices (B1). Extend `_refuse_unaffordable` to
the sum over a node's doses and to `n_jobs` concurrent folds. In the design test, compute the
peak RSS per worker and the worker count before declaration.

### M5. The supplied-ratio pairs cannot tell the routes apart; the classifier parity check is missing

Evidence. A pair hands `lmtp` the package's ratio, so "the paired difference measures the
recursion and the fluctuation alone" (`canonical_longitudinal_mtp.py:24-29`). That code is the
same on both routes, so `longitudinal_vector_mixed_classifier` (plan :508-510) repeats
`longitudinal_vector_mixed` with different ratio values. The new code paths are the ratio and
the vector stack, and no pair compares them. `lmtp` is the pinned comparator for the stacked
classifier at a vector node, and its shift function reads the natural values of every `trt`
column, so it can also express an ordered map.

Remediation. Replace `longitudinal_vector_mixed_classifier` with an unsupplied
classifier-ratio pair. Each side fits its own stacked ratio at one fold with a matched
unpenalized GLM and `trim = 1`. Check the parity of the stacked design (component columns,
history) against the pinned `R/density_ratios.R` before declaration. Include an ordered-map
plan. If exactness cannot hold, declare the pair margin-read and state why.

### M6. Refusing general joint maps is a declaration limit; state it as one or ship joint pieces

Evidence. 11.1 refuses a later-dose read or a cycle because "no per-component check exists"
(plan :425-427). That is a limit of the check, not of the theory: a piecewise diffeomorphic
joint map has a density by multivariate change of variables. Any acyclic read graph can be
ordered, so a later-dose read is a reorder, not an error.

Remediation. Option A, preferred under the user's rule: add a `JointPiece(map, inverse,
abs_det_jacobian)` over all doses. Check it like `_check_monotone`: inverse round trip, a
finite-difference determinant and a nonzero determinant on a grid of the observed doses. Use
it in the density formula, and on the classifier route as an assign map. Option B: keep the
refusal and word it as "no checkable declaration exists for a non-triangular map". The
`DataError` for a later-dose read names the `order` that resolves it. In both options, state
that `order` governs which values a map may read. The density factorization is always the
categorical components first and then the doses in `order`, and any factorization gives the
same joint density.

### M7. The frame rule is enforced by matching exception messages

Evidence. `_guarded` turns a read of a forbidden dose into a `DataError` only when the
exception text contains the column name (`policy.py:1814-1831`). A map that reads through
`h.get("D2", 0)`, or that catches its own `KeyError`, reads a default silently. Ordered maps
make this rule load-bearing, because a later-dose read changes the Jacobian.

Remediation. Pass each map a frame proxy that raises `DataError` on any access, `get`
included, to a component outside its readable set. Pin a test with a `get`-style read.

## LOW

| id | finding | evidence | remediation |
| --- | --- | --- | --- |
| L1 | wrong class names in 11.5 | `study.py:383`, `:673` | `PointTreatment`, `LongitudinalTreatment` |
| L2 | `exact_bins` picks the first grid that contains the present values | `tests/longitudinal_mtp.py:115-133` | select each component's grid by name, so a geometric grid for scale witnesses (H3) is not displaced by the unit grid |
| L3 | resolution warning per dose | `density.py:624-645`, `warn_if_unresolved` | call it for each dose at its own shifted values, and report every factor's `min_density` |
| L4 | `order` and categorical components | plan :434-437 | say whether `order` may list a categorical component. If it may, say that the listed position has no effect, because categorical maps read every natural value |
| L5 | positivity for ordered maps | plan 10.1, `_warn_outside_cell_support` | cell ranges cannot show conditional support of `D2 given D1`. Warn when the formula's denominator is 0 at a row that a branch moves, and name the condition in the contract |
| L6 | field name | the engine passes `policy_ratio=self.ratio` (`tmle.py:3184`) | `ModelSpec.ratio` is acceptable. Keep the shortcut name `ratio`, and pin it in the `SHORTCUTS` invariant test |
| L7 | sources | JASA PDF not reachable in the cloud | have the local thread confirm that Assumption 4 and Equation (3) are scalar in the published text before the docs call the vector formula an extension of them |
| L8 | W14 equality | M1 | run W14 only on a law where no bound binds, and say so |

## Answers to the seven questions

| question | answer |
| --- | --- |
| 1. 11.3 formula | Correct (proof sketch and numeric check above). This covers the ordered inverse, the categorical preimage indicator at `(c, beta(c, b))`, the piece-combination sum (a tree, with `j_k`'s interval read at `beta_<k`), randomizers and the triangular Jacobian. The defects are in implementation: B1 (evaluation designs), H1 (identity shortcut counterexample) and H2 (unchecked frames). The treatment-factor-of-one rule matches the scalar continuous node and the point continuous `PolicySet`. It does not match the categorical node or (a1) (M1) |
| 2. ordered maps | The frame rules are sufficient: for fixed `c` the map is triangular and finite-to-one. They are not necessary (M6). Holes: the check covers observed frames only (H2), piece bounds that read earlier doses are evaluated at `beta_<k` without a check (H2), and the frame rule rests on exception text (M7). Ties are checked per component on observed rows only, and H2's frame grid covers them |
| 3. binned consistency, memory, linear remainder | The conditional densities have the same structure: bins per dose from the at-risk rows, with consistency needing a growing count and a consistent hazard learner in the larger covariate space. The rate degrades with `k` (M3). The memory per dose and per counterfactual design is not budgeted (M4, B1). The linear-remainder pattern is not present: `beta` is a known function of observed values, and no regression is fitted on an estimated index. Section 11 must state this (M3) |
| 4. witnesses | The blind spots are M10, M12, M13, the candidate-`c` frame, the categorical map that reads a dose, and the targeting terms (H3, H1). `exact_bins` is valid for several densities under the conditions in H3, with per-component grid selection (L2) |
| 5. spine | `ModelSpec.ratio` is the right home. Also route `density_bins` to `LTMLE` and fix the class names. Handle known mechanism, CTMLE and DRTMLE, the unused declaration on a non-policy study, and the categorical classifier route (M2) |
| 6. study | R sizing follows the brief. Supplied-ratio pairing cannot test a route (M5). The cells are cut contrary to the rule: no density cell with a wrong outcome, and the ordered cell on the classifier only (H6) |
| 7. still deferred | The X37 refusals without a disposition (H4). `RiskRatioTilt` on a binary component (H5). The per-component randomizer (H4). Non-triangular joint maps (M6). `density_bins` on the longitudinal spine (M2) |
