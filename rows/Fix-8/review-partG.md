# Fix-8 Part G review: `isotonic-binding` (implementation and pre-queue design)

Reviewed 2026-11-13. Code: cleverly-tmle `fix8-part-g` at `cdca040` (base `776e367`), local and
not pushed. I read it from a snapshot at `/tmp/claude-0/fix8-G-review/src` and ran it with the
main venv and `PYTHONPATH=<snapshot>/src`. My mutation ran on a separate copy of the snapshot,
which I then deleted.

Inputs:

- plan rev 2.2 with the Rev 2.2.1 amendments (sections 2.7, 3.8, 4 Part G, 5.0, 5.8 and 6);
- the "Rev 2.2 review" in `plan-review-2.md`;
- the two Part G entries of `progress.md` (the stop on law `LG`, then the implementation).

Part G changes no library code. The diff covers tests, studies, docs and the planned limit text.

## Verdicts

- **(A) Implementation (witnesses and docs): pass.**
  - The score-identity witness holds on `LG2` seed 100 and on `LG` with cell means. On `LG2`
    the second term is negative and larger than the first, so D < 0, and the never horizon-1
    level moves by about 0.22 SE at both tolerances. On `LG` the second term is below 1e-12 and
    nothing moves.
  - All three mutation controls fail as declared. My own source mutation (projecting in reverse
    horizon order) fails 4 of the 13 witness tests.
  - The rewritten docs give the identity correctly, and no Phi(-sqrt(m)) text remains anywhere.
  - Two nits: the residual's sign in the identity check (n1), and one missing condition in the
    docs (n2).
- **(B) Study design: queue.** No blocker and no major.
  - Gated cells: 1 calibration positive, its 2 derived controls, and 2 share witnesses, each at
    R = 3,600.
  - Pass probability at the pooled pre-read: calibration 0.981 (predictive 0.955). Both
    witnesses about 1. Both controls fail with probability above 0.9999.
  - m1 changes the declared red-cell reading: the plan and the design test disagree on what a
    red witness means.
  - m2 is wording in the planned limit text, which lands at registration. The nits change no
    declared quantity.

## Gated cells

| cell | role | rule | pre-read (7,200 draws) | pass probability at R = 3,600 | control power |
| --- | --- | --- | --- | --- | --- |
| `interval_calibration/projected_t1__correctly_specified` | positive | 5.0 calibration bands | coverage 0.9468, SE ratio 0.984 | **0.981** at the point. The arm-pooled predictive value is 0.955 (target 0.95). At the plan's 0.968 it would be 0.772 | - |
| `…__shrunken_se_control` (SE × 0.70) | control | must fail the bands | - | - | above 0.9999 (tested) |
| `…__noise_control` (adds one efficiency SD, 0.8796) | control | must fail the bands | - | - | above 0.9999 (tested) |
| `binding_witness/never_t1` (move > 1e-6 SE) | positive | CP 99% lower limit ≥ 0.25 | 0.358 | about 1, even at the pre-read's lower limit | - |
| `material_move/never_t1` (move ≥ 0.1 SE) | positive | CP 99% lower limit ≥ 0.10 | 0.191 | about 1 | - |
| primary truth row (never@1, R 1,600; `truth_implementations=("cleverly",)`) | truth | bias at 0.25, coverage floor 0.90, SE screen 0.80 to 1.20 | bias -0.034 SD | about 1 | - |

The reported families are `reported_levels` and `reported_large_move` (gs = 2.0). They publish
the unprojected twin, the horizon-2 levels, the always regimen, the SE-present shares, the
coverage difference with its exact conditional interval, coverage on moved draws, and the move
distribution.

## Independent checks (B)

| quantity | declared | independent |
| --- | --- | --- |
| truths (never at 1 and 2; always at 1 and 2) | 0.26074, 0.26493; 0.19717, 0.20106 | 0.260744, 0.264934; 0.197169, 0.201060 by `quad` |
| never horizon-2 increment | 0.0042, 0.22 se_1 | 0.004190, which is 0.213 of the pre-read SD 0.01967 |
| arm-pooled rule | R = 3,600 | 3,600. Family-wise predictive pass: 0.933 at 3,200, **0.955 at 3,600**, 0.970 at 4,000 (tau = 0 with one cell) |
| point pass at ratio 0.984 | - | 0.886 at 2,400, 0.965 at 3,200, **0.981 at 3,600**, 0.990 at 4,000, 0.997 at 4,800. Passing coverage = 0.9468 explicitly changes nothing: the coverage half alone is 0.99996 at 3,600 |
| sensitivity to the ratio at 3,600 | - | 0.630 at 0.963 (the pre-read's 99% lower limit), 0.822 at 0.970, 0.981 at 0.984 |
| score identity on seed 100 (never) | D < 0 through the second term | followers 0.00476, others -0.01340, D -0.00864, residual 4e-14 |

**Why R is below the review's 4,000 to 4,800.** The review sized on the plan's 2,400 draws at a
ratio of 0.968. The pooled 7,200 read 0.984, which implies about 0.99 on the 4,800 fresh draws.
The plan's draws and the fresh draws differ by about 1.4 SE, so pooling them is consistent. Those
2,400 draws read worse than the rest, so including them does not flatter the ratio. The rule is
applied as Rev 2.2.1 says, and 3,600 is the R it returns. The point pass probability of 0.981
clears the design test's `PREDICTED_PASS = 0.90` trigger. The R does rest on the pooled ratio: at
the pre-read's lower limit the pass probability would be 0.63. That is the predictive rule's
accepted risk, and the reason the rule averages over that uncertainty.

## Decisions judged

- **The identity witness: accepted.** `score_identity` reads every term off the fit's own
  node-1 steps: the clever covariate, the pseudo-outcomes, the targeted fits and the observation
  weights. It reads D off the unprojected levels. It checks that H_1 is the same at both
  horizons and refuses otherwise. It is not circular, because it ties the reported levels to the
  means of the targeted regressions and the score residuals. The `LG2` sample is a genuine
  nonzero witness: the second term is negative, it is larger than the first, and D < 0. The `LG`
  sample is the zero witness: the second term is below 1e-12, D ≥ 0 and no moves.
- **The three mutation controls: accepted.** Dropping the second term and swapping H_1 for the
  follower indicator each open a gap above 1e-3. Both are in-test mutations of the decomposition.
  Centring the interval at the unprojected level monkeypatches `_project_fits`, an implementation
  mutation, and fails `centred`. My reverse-order mutation of `_project_fits` fails 4 tests,
  including the `LG` no-move test, so the zero witness has teeth. See n1 on the residual's sign.
- **Can the gates pass for the wrong reason?**
  - **`binding_witness`.** Solver tolerance cannot carry it. The learner is pinned at tol 1e-13,
    the committed tolerance table shows identical indicators at 1e-10 and none in the dead band,
    and the smallest move is 4.8e-4 SE. A projection bug that moved too much would also pass it.
    The fast-tier projection tests (exact D^-/2, SEs unchanged) catch that, so the split is right.
  - **`material_move`.** It is measured in plug-in SEs. An SE read too small would inflate it,
    but the calibration cell's SE-ratio band guards that.
  - **`projected_t1`.** It can pass because the projected interval is almost the unprojected one
    (disagreement 0.47%). It cannot detect harm, as the review said. The study states this,
    publishing `disagree_share` and the exact paired coverage difference, and the limit quotes
    them. That is honest, not a wrong-reason pass.
- **The tolerance rule with 2 of 300 draws reproduced: acceptable, with a better choice of
  draws (n3).** The plan said the design test refits 300 draws. The implementer committed the
  300-draw table, asserts the plan's four conditions on it, and refits draws 0 and 3 at both
  tolerances to 1e-6 relative. That catches a stale table or a code change on those draws, and
  keeps about 40 s of fits out of the fast tier. It is enough for the purpose, because the table
  is the evidence and the refits only check it is current. But draws 0 and 3 move by 0.095 and
  0.053 SE. Neither crosses the material threshold, and neither is a zero-move never level. One
  draw with a move of at least 0.1 SE would exercise the indicator the study gates. Record the
  deviation from "refits 300" in the README or the plan.
- **5 of 7,200 fits stopping at max_iter: accepted, but record it in the run (n4).** At
  tol 1e-13 and max_iter 1e5, lbfgs stopping is precision exhaustion. Refits at 1e-10 agreed to
  1e-9 relative on the 3 fresh cases, and the tolerance table has none. The study fit
  (`law.fit`) does not count stalls, though, so the run will hold about 2 or 3 unreported. The
  helper `law.fit_counted` already exists, and a reported stall count would close this.
- **Share cells with placeholder SE 1 and a "share floor" S2 clause: accepted.** `covered` holds
  the event, so the summary's Clopper-Pearson interval is the share's interval at 99%. That
  matches `share_pass` in the design test and the 5.0 rule. The clause is bound (the
  implementer's `property_differential -k isotonic_binding`: 71 passed). The placeholder makes
  `se_ratio`, `bias` and `rejection_rate` meaningless on those rows. `control_row`'s docstring
  says renderers select on family, and the evidence page must do the same at registration (n5).
- **Unprojected rows via `control_row`: accepted.** The estimate is `level.unprojected` with the
  fit's SE and `CRITICAL = z(1 - alpha/2)` at alpha 0.05, so it is the same Wald interval as the
  projected row's `estimate.ci` (the witness's `centred` check pins that form). These rows are
  `DIAGNOSTIC_ROLE`.
- **The gs = 2.0 reported cell: accepted as reported only.** Coverage 0.935 sits under the 5.0
  pre-read line of 0.937, and the SE ratio is 0.937, so it cannot be gated. The paired difference
  of +0.19 points with its exact interval is the right reading. See m2 for its wording in the
  limit.
- **The rewritten Phi(-sqrt(m)) docs: accepted, with one condition to add (n2).**
  `point-survival-curve.md`, `longitudinal-tmle.md`, the property docstring and
  `user-guide/survival.md` now give the identity. The page attributes non-binding to the
  learners, and that is right: the `isotonic_t2` fit uses `CellMeans` for all four learners
  (`point_survival_curve_properties.py:280-295`). The 0.36 and 0.19 figures match the pooled
  0.358 and 0.191. The user-guide sentence is plain and accurate.
- **The planned `G31.isotonic` limit text (README): honest, with two wording fixes (m2).**
  - "Moved ... by at most {max} SE" (about 0.65) and "changed coverage by at most {disagree}" are
    exact sample statements, since |b - c|/R ≤ (b + c)/R.
  - The paired interval is quoted beside them, and Rev 2.2.1's gs2 quote is in.
  - "A flat truth and other learner pairings are untested" holds.
  - "Strictly increasing risk" names the condition the pointwise claim needs.

## Findings

### Blockers

None.

### Should-fix (major)

None.

### Minor

**m1. A red witness: the plan says shortfall, but the design test treats it as a defect (changes
the declared red-cell reading).**

- **The conflict.** Plan 5.8 says: "A red witness becomes a shortfall and the limitation states
  the measured share." But `test_no_gated_cell_reads_an_inadmissible_red` passes both witnesses
  in `GATED` to `gating_findings`. That function lets only an `interval_calibration` positive be
  a finite-sample red (`mtp_study_tools.py:360`). Any other red gated row is reported as "a red
  control or pair arm: a defect suspect", and the design test would then fail and block
  registration.
- **Fix, option 1:** keep the plan's reading. Leave the witnesses out of the `gating_findings`
  call and assert that a red witness appears as a `G31.isotonic` shortfall with its share.
- **Fix, option 2:** amend 5.8 to say a red witness is a defect or design suspect. That is
  defensible: with the law, the learners and the tolerance fixed, and pass probability about 1,
  a red witness means something changed.
- **Declaration:** either way the declared reading changes, so settle it before the study is
  queued.
- **Other parts:** Part C's stop-share witnesses go through the same call. Check that its plan
  text agrees.

**m2. Limit wording (no declaration change; text lands at registration).**

- The gs2 clause ("the moves reached {max_gs2} SE and the coverage difference read
  {difference_gs2}") should add that the unprojected interval itself under-covers on that law
  (SE ratio about 0.94). Otherwise a reader takes the gs2 coverage as calibrated.
- "Moved the horizon-1 level" should name the never regimen. The always regimen binds on 0.103
  of draws, by at most 0.11 SE, and no cell gates it.

### Nits

- **n1. The residual's sign in the identity check (no declaration change).**
  `identity_gap` (witness test) computes `followers + residual + others`. The identity is
  D = followers − residual + others, because `residual` = P_n[H dY] − P_n[H dQ*]. On seed 100
  the code's sign leaves a gap of 2|residual| (8e-14 never, 2e-12 always), while the correct sign
  leaves 6e-17 and 5e-18. Because |residual| < 1e-8 is asserted separately, the 1e-8 check
  cannot see this term. Fix the sign and tighten the check to 1e-12, so the residual term is
  witnessed too.
- **n2. A missing condition in the docs (no declaration change).** "Saturated regressions make
  the second term zero, so such a fit never binds" also needs cell-share treatment and censoring
  mechanisms with no active `g_bounds` truncation. Only then does H_1 sum to the cell count. Plan
  2.7 says "If g_1 is fitted by cell shares". Also "never binds" holds once the node-1 score is
  solved; the docs' own `LG` history (share 0.577 at lbfgs tol 1e-4) shows why that matters. Add
  both conditions in `longitudinal-tmle.md` and `point-survival-curve.md`. The `isotonic_t2`
  cell meets both, so its claim stands.
- **n3. Tolerance-table draws (no declaration change).** Reproduce one draw with a move of at
  least 0.1 SE (or swap draw 3 for one), so the fast tier refits the gated indicator. Note the
  "300 refits → committed table plus 2 refits" deviation.
- **n4. Stall count (no declaration change).** Publish a reported stall count from
  `law.fit_counted` in the study run.
- **n5. Placeholder columns (no declaration change).** The share rows' placeholder-derived
  columns (`se_ratio`, `bias`, `rejected`) must not be rendered on the evidence page. Also, the
  `moved()` event picks `>` or `>=` by `threshold == BINDING_SE`, a float equality. Pass the
  comparison explicitly.

## Checks with no finding

- **Tests.** `test_isotonic_binding_design.py` and `test_isotonic_binding_witness.py` pass: 44
  in 21 s.
- **My mutation.** `_project_fits` sorting horizons in reverse fails the D^-/2 test, the `LG`
  no-move test, the material-move test and the centring test (4 of 13).
- **Law and key.** The law's moments are checked on 400,000 rows. A study fit lands on
  `G31.isotonic` with the label `supported` (tested). Seeds are the study's own and disjoint
  from every registered study.
- **Efficiency SD 0.879628.** It matches a Monte Carlo of the efficient influence function at
  2%. It sizes the noise control, which fails with certainty.
- **Rev 2.2.1.** The pre-read trigger now covers the SE-ratio band (`PREDICTED_PASS`). The coverage
  bound wording ("changed coverage by at most") and the gs2 reported cell are all in.
- **Budget.** About 8,800 fits: 1,600 primary, plus 3,600 `lg2`, plus 3,600 `gs2`. At 0.07 s
  each that is about 0.35 CPU-h with the harness, inside the plan's 0.5.
- **Docs.** The implementer's `sphinx-build -W` succeeded, and the prose ledger is unchanged. No
  compatibility code. Docstrings use numpydoc `name : type`.

## Runner commands

```bash
cd <cleverly-tmle checkout at the pushed commit>
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python tests/canonical/isotonic_binding/regenerate.py --output /path/outside/repo/ib-run-1 --jobs 16
```

- **Before the run:** settle m1, push, and run under the run guard, which needs a clean tree with
  HEAD equal to its upstream. A smoke run: `--replicates 3 --output <scratch>`.
- **Outputs:** the artifacts, `manifest.json` and `run.log` are written to `--output` and then
  copied into `tests/canonical/isotonic_binding/`. Commit all of them.
- **Resume:** run again with a new empty `--output`. `--fresh` discards the checkpoints.
- **Cost:** under 0.5 CPU-h, a few minutes at 16 jobs. There is no comparator.
- **Order:** rebase onto the other Fix-8 parts first. `clause-bindings.csv`,
  `property_differential.py` and `UNCOMMITTED_MODULES` are likely to conflict.
