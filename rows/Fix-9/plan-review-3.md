# Fix-9 plan review 3 (rev 3)

**Verdict: amend then implement.** Blocker 0, major 2, minor 5, nit 2. PR 1 can start now.
Finding 1 must be amended before PR 4's code, and finding 2 before the PR 2 declaration.

Reviewed 2026-11-14 against `rows/Fix-9/plan.md` rev 3 and `rows/Fix-9/probes/rev3/`. Code was
read at cleverly-tmle `0ffb28e5` with `git show`. I also diffed every cited `src` file against
`origin/main` (`1b3148dd`). Since `0ffb28e5`, origin/main changed `sequential.py` (a windowed
outcome-design docstring and `_outcome_arm_start`), `methods.py` (`band_reference`) and
`validation/longitudinal.py` (hazard-MSM score rows). None of these touches a line the plan cites
or a binned-density reader. A grep of origin/main `src` for `bin_edges`, `ConditionalDensity`,
`fit_conditional_density`, `density_at`, `mass_between`, `crossing_fraction` and
`warn_if_unresolved` finds no reader beyond the plan's list. The new `longitudinal/hazard.py`
only refuses where it would need a density. I edited no repository file. The scripts cited below
are in `rows/Fix-9/probes/review3/`. Each ran in under 5 minutes in one process, with BLAS threads
set to 1.

Rev 3 resolves the rev 2 blocker, and its numbers reproduce. The density-route design (PR 1) is
sound and ready to implement. Two problems remain. PR 4's policy-step design covers only the one
policy shape the probe measured: a `Shift` whose cap is the top of the support. The booster tail
reading is declared, but its pass probability is not computed, and it is low.

## Rev 2 findings

| rev 2 finding | disposition | evidence checked |
| --- | --- | --- |
| 1 (blocker) collapse where a row's density stops inside the grid | **resolved** | I reran `bnd_r3.py` on U and B at 2,000 for seeds 0 and 1, and it matches `bnd_r4.jsonl` digit for digit. U seed 0: rev 2 min `g^/g0` 6.78e-10 and ratio error 2.22e7; floor only 0.174 and 0.0894; declared support 0.942 and 0.00672. B seed 1: 0.00211 and 13.3; 0.53 and 0.0373; 0.93 and 0.00277. Each row still integrates to one with the support: the bin masses sum to 1 within 6.6e-12 on U and 2.0e-12 on B, and a dense trapezoid integrates to 1 within 4.8e-6 over 50 rows (`masscheck.py`). The W1 and W9d witness numbers reproduce from `ictm_r3n.jsonl` and `ictmb_n.jsonl` (`gate.py`; G 0.0434 then at most 0.0183; U 0.0188 then 0.0064 and 0.0080; support-ignored U 0.0851, then 0.0525 and 0.1438) |
| 2 (major) occupancy from the wrong sample | resolved | `occupied=` travels with `edges=` (3.1, 3.4) and W10 can fail. The support-passing call sites are misplaced (new finding 3) |
| 3 (major) booster worst case | **partly resolved** | The diagnosis and the relative gap test are sound: Table 2b reproduces from `reread3.jsonl` (rev 3 on G: 16/60 above 0.5, 2/60 above 1.0, max 1.186). The declared tail reading has no computed pass probability, and on T and B the probe gives about 0.6 (new finding 2) |
| 4 (major) OQ1 framing | resolved | The columns are chosen without the truth, and the truth-selected column is labelled. Ratios: 0.40/0.026 = 15.4 and 0.25/0.026 = 9.6 on G; 0.71/0.27 = 2.6 and 0.71/0.12 = 5.9 on C |
| 5 (major) classifier stall in the row | **partly resolved** | Table 3b reproduces from `clf_T2k.jsonl` and `clf_T20k.jsonl` (`summ.py`). Default stack 0.0805, with steps 0.0459; logistic 0.0777 against 0.0439 on seeds 0-4 (W11 ratio 0.565); steps at 20,000 0.0302 over 5 draws. The fix covers only `Shift` with the cap at the support's top (new finding 1) |
| 6 W4b vacuous at 2,000 | resolved | W4b runs at 20,000 |
| 7 speed gate | resolved | The memo is not pickled, and W12 exists. Its wall-clock form is fragile (new finding 6) |
| 8 "upper bound" wording | resolved | |
| 9 quadrature exactness | resolved | `DoseResponse.fit` takes no `treatment_support`, so a row-specific support kink cannot reach the shared rule (`estimators/dose_response.py:577-640`, `642-660`) |
| 10 Díaz numbering; missing docs page | resolved | arXiv v4 locators throughout, and row (p) is added. Other docs gaps remain (new finding 4) |
| nit 1, nit 2 | resolved | T's 20,000 clause recomputes to 0.9822 with the plug-in lognormal (`gate.py`). The exponent recomputes to 0.435 (fall 0.367 per decade) |

## Findings

### 1. Major: PR 4's policy steps cover one policy shape, not the shapes whose cells PR 4 moves

**Evidence.** Plan 3.6 adds two steps per branch. One is `branch.held(x)`. The other is
`x < min(assigned dose over the fit rows)`. Each step is typed `Callable[[FloatArray], BoolArray]`,
a function of the dose alone. Table 3b and W11 measure only law T. Law T is `Shift(1, cap=4.5)`
with the cap at the top of the support `[-2, 4.5]`. Five cases are not covered.

- **(a) Identity pieces of `ModifiedPolicy` and `Piecewise` get no step.** Only `_Branch` (1703-1705,
  which returns all `False`), `_ShiftBranch` (1730) and `_ScaleBranch` (1789) define `held`.
  `_PiecewiseBranch` (1835-1906) and `_PieceBranch` (1907-2000) inherit the all-`False` default.
  `ModifiedPolicy` piece bounds are also functions of the row's history (`_PieceBranch.bounds`,
  1914-1923), so a dose-only callable cannot express them. The cells plan 5.3 says PR 4 moves are
  exactly these shapes:
  - `refuter_calibration_band` uses `ModifiedPolicy("up", pieces=_shift_pieces(P_SHIFT, point_upper))`
    (`refuter_calibration_band.py:456`) with a row-specific `Support`;
  - `mtp-boundaries` p2 is `Piece(-inf, _knee)`, `Piece(_knee, inf)` with `_knee(h) = u(h) - 1`
    (`mtp_boundaries_common.py:200-232`);
  - `mtp-pricing` uses knee pieces with UP and DOWN maps (`mtp_pricing_common.py:196-201`).

  Under the plan as written, these fits get only the bottom step.
- **(b) A cap inside the support leaves a second jump.** For `Shift(delta, cap=c)`, the
  assigned density is `g(x - delta) 1{x <= c} + g(x) 1{x > c - delta}`. So `r` jumps up by 1 at
  `c - delta` and drops by `g(c - delta)/g(c)` at `c`. On law G with `c = 3`, `r` is 2.948 just
  below the cap and 1.000 just above it (the command is below). On T the second jump falls at the
  support's end, so the probe cannot see it. `mtp-tuning`'s classifier cell caps at a
  `DoseQuantile`, inside the support (`mtp_tuning_properties.py:85-90`, `134-135`).
- **(c) Decreasing maps are not covered.** For `delta < 0`, `Scale(c < 1)` or `mtp-pricing`'s
  DOWN piece, the region with no assigned mass is at the top (`x > max assigned`), not the bottom.
  There `x < min(assigned)` holds no observed dose and gives an all-zero column.
- **(d) Tuned caps differ by fold.** A tuned cap is resolved per fold
  (`classifier_ratio(..., assigned_by_fold=)`, `density_ratio.py:63, 101-104`; `sequential.py`
  `fold_plans`, 2355-2365), so the held region differs by fold. The plan's steps are global.
- **(e) The bottom step is not a population jump on an unbounded dose.** On G or S,
  `g^d(x) = g(x - delta) > 0` everywhere. The step forces `r^ = 0` on the rows within `delta` of
  the sample minimum, about 12 rows at n = 20,000 on G, where `r0` is about 0.08. The effect is
  negligible, as measured (G 0.0252 against 0.026). But on such a dose it is an empirical step, not
  "an indicator at a known jump". Where a support is declared, `l(h) + delta` is the known location.

The step itself is a standard step. An indicator at a known discontinuity of the odds is a fixed
finite feature of the classifier's design. The product remainder `E0[(r^ - r0)(Q0 - Q^)]` is
unchanged, and no estimated index enters the design, so the linear-remainder verdict stands.
Cross-fitting covers the data-dependent location if the location is computed on each fold's
training rows. As specified, though, the steps do not reach (a) to (d).

```text
$ python3 -c "...g=lambda x: exp(-(x-1)**2/(2*1.5**2)); c=3 ..."
r just below cap 2.948, just above cap 1.000, just above cap-delta 2.249, just below cap-delta 1.249
```

**Remediation.**

- Derive the steps from the branch's `lowered(frame, n)` map, which already lists the smooth
  pieces, identity pieces and atom intervals per row. Put one indicator at each piece-interval end
  and one at its image under the piece map.
- Make the steps functions of `(x, frame)`, evaluated per row and, for a tuned plan, per fold.
- Take the empty region from the support. Use `l(h) + delta` and `u(h) + delta` from a declared
  support where there is one. Otherwise use the training rows' min and max of the assigned dose,
  on whichever side is empty. Say in the docs that on an unbounded dose this is an empirical step.
- Extend W11 with three more laws: G with `Shift(1, cap=q0.9)` (a cap inside the support), a
  negative shift, and law B's p2 (a row-specific identity piece). Add one mutation per step.
- Re-measure Table 3b's variant on those three laws before PR 4. Re-read 5.3's PR 4 list against
  the corrected design.

### 2. Major: the booster tail reading is declared without a pass probability, and it is likely to fire

**Evidence.** Plan 5.1 declares the tail reading for boosting, the stacked density and the learned
B and U cells: at most 2 of 20 draws above 1.0, and none above 3.0, at 2,000. A breach is "a defect
suspect". The probe counts on the rev 3 design (`tail.py` on `reread3.jsonl` and `lrnb.jsonl`) are
G 2/60, T 2/20, C 0/20, S 0/30, B 1/10 and U 0/10. Predictive pass probabilities, from a Jeffreys
posterior on each probe count:

| clause, 20 draws | G | T | C | S | B | U |
| --- | --- | --- | --- | --- | --- | --- |
| at most 2 above 1.0 | 0.931 | 0.597 | 0.955 | 0.979 | 0.555 | 0.878 |
| none above 3.0 | 0.866 | 0.709 | | | 0.582 | |

At the point estimate p = 0.10, the first clause passes with probability 0.677. The family passes
with probability about 0.25, so the reading will very likely route a known non-defect to diagnosis.
`guide/studies.md` (Red cells) asks for the designed chance of a red row before the run.

Three facts make the T cell worse than the plan says.

- **P1 creates the second breach on T.** On the same 20 cached T fits on the rev 3 grid, rev 2's
  second-secant reading has 1 draw above 1.0 and 8 above 0.5. Rev 3's own-secant end rule has 2 and
  10. Draws 2 and 8 go from 0.574 to 0.764 and from 0.464 to 0.838 (`hgb2k.jsonl`, keys
  `v4|cpoly` and `v4|r3`). With the pooled logistic on T, C and S, the maximum rises from 0.446 to
  0.553 (`endrule1.jsonl`). P1's case for learned fits rests on one pooled-logistic draw of G
  (0.98 to 0.31). Plan 1.2 ("Choice") reports only that the medians agree.
- **The grid claim is shown on G only.** "No floor or grid change separates these" holds on G,
  where the equal-mass grid with the rev 3 reading gives 2/60. On T the equal-mass grid was never
  read on draws 10 to 19, where the two bad draws sit. On draws 0 to 9 the shipped T maximum was
  0.66 (Table 2).
- **The 20,000 clause has no rev 3 data.** "At most 1 of 10 above 0.5" has rev 3 data only for G
  (2 draws, 0.116 and 0.138).

**Remediation.** Do not move the thresholds.

- Compute each clause's pass probability in the design test, from the probe counts.
- Declare the T and B cells "at risk" now, with an objective signature for the known cause: the
  `hgbdiag.py` share of the squared error in the five worst rows, and the fitted log probability
  in the sparse covariate-by-bin cells. A breach with that signature is reported as a learner
  limitation, with the docs line of plan section 6. A breach with any other signature is a defect
  suspect.
- Re-read the T draws 10 to 19 on the equal-mass grid from the cached fits.
- State P1's trade-off on learned fits in plan 1.2: it helps on G, hurts the tail on T, and is mixed
  with the logistic learners. The exact-mass and oracle gains (Tables 1 and 4) still justify it.

### 3. Minor: the support is passed at the wrong call sites, and the mixed density is left out

Plan 3.2 says point fits pass `support=declared_support_bounds(data)` "at 5187 and 5212-5220".
Those lines are `check_continuous_policy` and the ratio and warning block, which fit nothing. The
density fits are elsewhere:

- `_nuisance.py:2347` (`fit_mixed_density`, inner fit 2090) and 2359;
- `sequential.py:2165` and `_mixed_node_density` (2381);
- `joint_density.py:1474`.

Plan 3.4 gives `_nuisance.py` occupancy only. The continuous part of a `MixedDensity` must also take
the support. `mtp-boundaries` has a law-B atom variant (`sample_b_atom`, P5 with `to_atom`) on the
regeneration list. Fix the inventory and add a W9 case on a mixed dose.

### 4. Minor: the docs and notebook list is incomplete, and one routing claim is wrong

- `docs/examples/sequential-pricing.ipynb` fits `ratio="classifier"` (LTMLE, row-specific
  `ModifiedPolicy` bands). PR 4's bottom step changes every one-column classifier fit, so this
  notebook's refit cells move and need the slow-tier rerun. `schedules-and-intensity.ipynb` uses a
  `JointPolicy` (vector) and does not move.
- `docs/technical-reference/validation-methods.md:841` describes the binned density: "On a binned
  density, the doubly robust ν̂² is often negative". The reading changes it.
- The `Support` docstring (`policy.py:511-520`) says a declared support drives checks and
  refusals. After PR 1 it also drives the density reading, and so does the row at
  `point-treatment-tmle.md:2505`.
- Plan 1.5 says the density route "stays the only route for mixed doses with atoms". The classifier
  route takes atoms: `classifier_ratio(atoms=)` (`density_ratio.py:95-100`), and
  `evaluate_by_classifier` passes `atoms=data.dose_atoms`. Correct 1.5, and the estimands.md bullet
  on when to use the classifier.

The dose-response pages are complete. `scope-and-refusals.md:283` ("zero outside that range")
stays true.

### 5. Minor: the 20,000 clause pass probabilities are plug-in

The lognormal fitted to 20 probe gaps treats its parameters as known. With their uncertainty
included, T's 20,000 clause passes with probability 0.936 (plug-in 0.982), G with 0.980 (0.998),
B with 0.987 and U with 0.996. The plug-in family product is 0.979; the predictive one is about
0.90 (`gate.py`). Each law stays at or above 0.90, so no count changes. The design test reads the
80 and 30 pilot draws, and it should include the parameter uncertainty the same way.

### 6. Minor: W12 gates wall-clock time on another machine

The probe measured 2.0 to 4.9 s per fit against an 8 s bound, a margin of 1.6 on a different
runner. The memo-free mutation is 57 s. Make the deterministic part a count: the knots are
computed once per density instance across the two branch calls. Then set a generous wall bound,
for example 30 s, which the memo-free fit still fails.

### 7. Minor: what happens at the 200-pass cap is not specified

Raw Dirichlet levels needed 779 passes (`w3gl.py`). Learned fits peak at 107 (`passes.jsonl`).
Say what PR 1 does at the cap: keep the capped iterate, record it in the fit diagnostics, and keep
segment masses exact. Add a W3a case that hits the cap and checks that `_lookup`, `density_at` and
`mass_between` still agree.

### Nits

- 3.6: "the odds stay the ratio with respect to the same dominating measure" is the atoms argument.
  A step is a feature of the dose, and it changes no measure.
- 2.6: the fall per decade is 0.367, which rounds to 0.37. 5.1: the pilots cost 3 x 400 x 1 s plus
  2 x 400 x 3 s, which is 1.0 CPU-h, not 0.8.

## Checks with no finding

- **Code claims.** I opened every new `file:line` of rev 3 at `0ffb28e5`. Each says what the plan
  says, except the 3.2 call sites (finding 3) and `held` (finding 1):
  - `density.py` 86 and 680 (the clip);
  - `policy.py` 252-263, 269-330, 511-560, 1682-1800, 1835-2100, 4303-4470, 5180-5225, 5610-5765
    and 5767-5787;
  - `density_ratio.py` 51-193;
  - `sequential.py` 2160-2190, 2290-2305 and 2355-2370;
  - `_nuisance.py` 1996-2101 and 2347-2359;
  - `known_mechanism.py` 70-92 and `methods.py` 450-470;
  - `estimators/dose_response.py` 273-300, 577-700 and 750-775; `dose_response.py` 350-392;
  - `mtp_boundaries_common.py` 196-262; `refuter_calibration_band.py` 454-575;
    `mtp_tuning_properties.py` 80-140; `mtp_pricing_common.py` 187-201.
- **Theory (PR 1).** Per-row segments are a function of the row's `p_b`, its bounds, the grid and
  `occupied`, so every reader agrees: `check_policy_support` (policy.py 5682, 5721) reads
  `density_at` too. The contraction factor is `2 max|phi'| < 1` on effective intervals that touch.
  At the fixed point an end bin integrates to `p_b`. The reading is exact for exponentials, which
  W3b and W9c check. Rows integrate to one (`masscheck.py`). A learner that is not told the support
  still gives the straddling bin the right mass in the limit: the hazard of the bin holding `u_i` is
  1 for that row. Reading the bin over its supported part is therefore consistent and adds no
  spike. Theorem coverage of B and U is right (dose bounded, `r0` bounded). Derived and measured
  rates are labelled. The defended exponent recomputes to 0.348 and the fall 2,000 to 20,000 to
  0.457.
- **Witnesses.**
  - Each vanishing component of PR 1 has a control that can fail: the floor (W3d), the support
    (W9a, b, d), the straddling bin (W9c), the end rule (W3a mutation), the relative gap test (W4c),
    occupancy (W10) and the memo (W12).
  - The study controls are powered. The support-ignored control fails the 20,000 clause with
    probability 1 - 2.3e-5 on B and 1 on U (`ictmb_n.jsonl`: 6 and 20 of 20 draws above 0.03).
  - PR 4's coverage is finding 1.
- **Studies.**
  - The calibration family is 0.9922 per arm and 0.962 for five arms.
  - The `ic_gap` fall and 2,000 clauses pass with probability 1.0 on every law, and the 20,000
    clause recomputes to 0.998, 0.982, 1.0, 0.999 and 1.0 (plug-in).
  - The 5.1 budget lines sum to 59.2. The regeneration figures sum to 475.7.
  - The red-cell readings for `ic_gap`, calibration and DR are declared. The booster reading is
    finding 2.
- **Docs.** The dose-response pages (technical reference, two method-evidence pages and the
  notebook) are listed. The other gaps are finding 4.

## What a default flip to `"classifier"` would add

If Eric re-decides OQ1 for the classifier, warning when the gap rule finds an isolated dose
cluster, the density-route fix still ships whole. Explicit `ratio="density"` users still need it,
and so do dose-response, the continuous MSM, fits beside a declared mechanism
(`known_mechanism.py:87`) and `to_atom` pieces on vector doses. The flip adds the following on top.

- **Code.** `ratio="classifier"` is refused where no policy ratio is estimated (`methods.py:456-461`)
  and beside a declared mechanism. So the default cannot be a plain `"classifier"`. It needs a
  resolved default, `ratio=None` read as classifier where the route applies and density elsewhere,
  recorded in the result. That changes the `Literal` type in `methods.py:514`, the `TMLE`, `LTMLE`
  and `SDR` docstrings, and the refusal texts that name the route.

  The warning needs PR 1's gap detection as a public helper on the dose (for example
  `isolated_dose_clusters(values)`) with a minimum cluster size. S at 20,000 keeps a gap bin below
  one extreme dose, and the classifier is fine on S (0.12 against 0.19), so a one-row rule would
  warn falsely there.

  PR 4 becomes a prerequisite, with finding 1 fixed. Otherwise the default route keeps the stall on
  `ModifiedPolicy` caps, caps inside the support and decreasing maps.
- **Tests.** 78 of the 111 test files that build policies set no `ratio=` and would switch route,
  including the exact-law fixtures (`discrete_law_*`) that need the density route. Each needs an
  explicit `ratio="density"`; these shared-test edits are pre-approved. New witnesses:
  - the resolution table: classifier where it applies, density for dose-response, MSM and a declared
    mechanism;
  - the cluster warning: it fires on C, stays silent on G and T, and its behaviour on S is declared.
- **Studies.** The default route then needs gated evidence, not reported cells. In
  `mtp-density-tails` that means classifier calibration cells on G, T and S at R = 2,800, at 68 to
  110 s per fit, about 160 to 260 CPU-h. It also means DR cells at 8,000 (classifier cost there not
  measured) and a C cell that reads the warning.

  Every regenerated cell that uses the default moves route as well: `policy-point-mtp`,
  `longitudinal-mtp`, `longitudinal-sdr`, `shift-policies`, `mtp-boundaries`, `mtp-tuning`, the
  vector longitudinal nodes, X70's density cells and Fix-5's law-B density cells. At 2,000 those
  cells cost about 2.7 times the boosting density fits (68 s against 25 s), so each re-timing
  replaces the 475.7 CPU-h figure for those studies.
- **Docs.**
  - `estimands.md` 461-476 and 610, `methods.py` and the point and longitudinal technical
    references: the default and the resolution table.
  - `interventions.ipynb`: the default path, rerun.
  - The validation grid and the method-evidence pages of every moved study.
  - A release-notes entry.
  - The `density_bins` docstrings say the setting applies only where the density route runs.

## Scripts

In `rows/Fix-9/probes/review3/`. Run each with `/home/user/cleverly-tmle/.venv/bin/python <file>`.

- `summ.py`: Table 3b and W11.
- `tail.py`: the booster tail counts and pass probabilities.
- `gate.py`: the `ic_gap` clauses, plug-in and predictive, and the W1 and W9d numbers.
- `masscheck.py`: row integrals with the declared support. It imports the rev 3 probe modules;
  edit its `sys.path` line to point at `probes/rev3/`.

The blocker rerun used `probes/rev3/bnd_r3.py` unchanged apart from its `sys.path`:
`bnd_r3.py U 2000 default 2` and `bnd_r3.py B 2000 default 2`, about 3.5 s each.
