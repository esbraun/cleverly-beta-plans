# X12 implementation review

Reviewer: implementation reviewer (high effort), 2026-10-06. Branch `agent/beta-x12` at 62300372,
reviewed as `git diff origin/main...HEAD` (144 files). The worktree is unedited: every mutation was
restored from a hash-verified backup, and `git status` is clean. The probes and backups are in
`cleverly-beta-plans/_x12_review/`.

Runs: the X12 fast tests passed (193, then 260 with the tilt/sim subset). The S1 and S2 design
tests passed (26, 189 s). I made six source mutations, listed below. An A/B check compared a
`Shift` fit on origin/main (`shifts=`) with the same fit on the branch (`policies=`), in sample
and cross-fitted, with a float-edge row: the JSON of `psi.hex()` and `variance.hex()` is
**byte-identical**.

## Findings

### 1. HIGH. A `Piecewise` that leaves a dose range uncovered gives a wrong density ratio, silently
- Evidence. `_PiecewiseBranch.assign` leaves an uncovered dose unchanged, so it acts as an implicit
  identity. `_PiecewiseBranch.ratio` adds an identity term only for a declared `Shift(0)` piece. So
  the arrays the fit uses do not agree with each other. Probe `_x12_review/p1_piecewise_gap.py`
  compares `Piecewise(((2.5, inf, Shift(-1, None)),))` with the same policy that declares an
  explicit identity piece. Both give the same `shifted` array. Against the brute-force discrete
  formula, the max |ratio - truth| is **1.0** for the gap version and 9e-16 for the full version.
  The mean ratio is 0.50 for the gap version and 0.98 for the full version. `check_continuous_policy`
  returns early for `Piecewise`, so R2 never runs on it. Hoffman Example 5 is naturally written as
  one moving piece.
- Required fix. Do one of two things on the observed doses, before any learner. Refuse a
  `Piecewise` whose pieces do not cover every observed dose (R2 text). Or define the uncovered
  set as an identity piece in `assign`, `ratio` and `held` alike. Then add an exact-law witness
  and a mutation control that drops the implicit identity term.

### 2. HIGH. The down-tilt branch probabilities of `RiskRatioTilt` have no witness
- Evidence. Every tilt with delta < 1 uses delta = 0.5: the point exact law
  (`RR_TILT_DELTAS`, `rr 0.5`), the longitudinal exact law, the e2e tests, and the S2 `rr_tilt`
  pairing (`TILT_COPIES = 2`). There, delta = 1 - delta. The mutation
  `((1 - delta, Identity), (delta, Constant(0)))` at policy.py:1028 **passed all 260** tilt, policy
  and MTP tests. The up-tilt is witnessed only by the point `rr 4` cell, which fails under
  `keep = 1 - 1/delta`. `rr 2` is symmetric as well.
- Required fix. Add asymmetric values, for example delta = 0.25 and 3, to the point and two-node
  exact laws. Make the mutation above a named control. Move the S2 paired tilt to delta = 0.25 with
  `TILT_COPIES = 4`, since F1 replication takes quarters. If that cannot be done, add an
  asymmetric cell and state that the 0.5 pairing cannot see the branch order. Update the design
  test and do this before the declaration.

### 3. HIGH (operational). The S2 worker memory cap is stated in the plan but not implemented
- Evidence. `tests/canonical/regenerate.py:165` defaults `--jobs` to `available_cores()`, which is
  16 on this machine. The machine has 31.7 GiB of RAM. Three fit sets of 1,000 replications each
  run at 320 bins (DR `mechanism_correct`, `targeting_necessity`, `inverse_necessity`). I measured
  one fit of `mechanism_correct` at n = 2,000 (`_x12_review/p2_mem.py`): **1.57 GiB of traced numpy
  peak** in 8.3 s, and the RSS is higher (progress note: ~2.5 GB). At 16 workers that is 25 to 40 GB,
  which is the OOM that X12 already caused on 2026-10-03. The progress note says "cap workers".
  Neither `longitudinal_mtp_properties.py` nor the record does it.
- Required fix. Cap the workers of the 320-bin fit sets in code, for example
  `n_jobs = min(jobs, 6)` for those payloads, or a memory-budgeted pool. Also declare the run
  command, with `--jobs`, in the record and the PR body. A cap on workers does not change results.

### 4. MEDIUM. `MECHANISM_ONLY_BINS = 320` is a legitimate pre-run choice, but it changes what the cell measures, and no document says so
- Legitimacy. The rule ("smallest count with |bias| + MC SE < 0.25") was declared before the
  probes. No registered artifact was seen. The hazard is an oracle, so more bins add no variance.
  So the choice is a pre-run design decision and not a pass bought after a verdict.
- What it changes. (a) The four DR arms no longer share one density configuration: three use 80
  bins and `mechanism_correct` uses 320. (b) The `mechanism_correct` arm then witnesses "TMLE with
  a nearly exact ratio". It does not witness the shipped density route, which defaults to
  `density_bins=20` with an estimated hazard; 320 bins of an estimated hazard at n = 2,000 is not
  a usable setting. (c) The probe numbers show that the binned density's approximation error
  enters **at first order** when the outcome regressions are wrong: 0.54 to 0.60 SD at 80 bins and
  0.21 to 0.24 SD at 160 bins, at the n = 2,000 scale, and growing with root n. So with a fixed bin
  count the density route is consistent only through the outcome regression. No page states this.
  `longitudinal-tmle.md:357` names `density_bins` only, and the S1 page (160 bins) and the point
  page say nothing either.
- Required fix. State in `CONFIGURATION`/`REFERENCE_METADATA`, in the evidence page, and in the
  cell description that the mechanism-only arms read 320 oracle bins, and why. Add to
  `longitudinal-tmle.md` and `point-treatment-tmle.md` that the density route's double robustness
  needs the bin count to grow with n. Cite the 80, 160 and 320 measurements. Add the condition to
  the Theorem 3 rate-condition text. Optionally add a `reporting` cell at the default 20 bins, so the
  page shows what ships by default.

### 5. MEDIUM. The `classifier_route__correctly_specified` cells use a misspecified classifier
- Evidence. S1 (`policy_point_mtp_properties.py:426-431`) and S2 (`classifier_fit`, line 221) pass
  `LogisticRegression` on `[A, W...]` with the outcome correct (`both_correct`). The true stacked
  log-odds are not linear: the cap indicators, the truncation at [0, 6], and the policy Jacobian
  all enter. So the cell measures DR through the outcome regression. It does not measure the
  classifier route, and its name claims correct specification. IC-based coverage under an
  inconsistent ratio is not guaranteed.
- Required fix. Give the classifier the closed-form log-odds features of each law, which makes it
  correctly specified. Or rename the cell (for example `classifier_route__outcome_correct`), say
  what it measures, and check its pass probability before the declaration.

### 6. MEDIUM. The declared `derivative` of a `ModifiedPolicy` piece is never checked
- Evidence. R4 checks `inverse(map(a))` and requires a finite, nonzero `derivative`. Its value is
  never checked. The probe accepted `derivative = 2.0` for map `2a`, where the true value is 0.5,
  and so used a ratio 4 times too large. The sign is safe because `abs` is applied, but the
  magnitude is not.
- Required fix. On the R4 grid, compare `derivative(b)` with a central difference of `inverse` at
  the same points (relative tolerance about 1e-5) and refuse with a DataError like R4. Add a test
  and a mutation (a wrong declared slope).

### 7. MEDIUM. `closed="right"` has no witness in the fast tier
- Evidence. The mutation `_member` -> always `[l, u)` **passed all 193** X12 tests. S1 declares two
  policies with `closed="right"`. On a numeric categorical node the doses sit on boundaries, so the
  closed end decides the answer.
- Required fix. Add an exact-law cell (point, and a longitudinal numeric categorical node) whose
  piece boundary is a support point, for `Piece` and `Piecewise` with `closed="right"`. Keep the
  mutation as a control.

### 8. MEDIUM. Vector-node scope fell short of the plan and has no owner
- Evidence. The point vector treatment of plan 6.1 (`CausalData(treatment=["Aa", "Ab"])`) is not
  implemented, and `X12-progress.md` does not record it as a deviation. A continuous component is
  refused by R13 (`longitudinal/data.py:331-340`). Plan Q5 and 6.11 promised the classifier route,
  or declared per-component pieces, for that case. Plan 6.11 says no owner row is needed only
  because "the declared route covers the case", and that route was not built. The lmtp `trt`-as-list
  parity (1.5) is therefore partial.
- Required fix. Implement the classifier route for continuous vector nodes. It needs only the
  joint `apply` and the stacked fit. Or add a main-grid roadmap row that owns the point vector
  node and continuous vector components, and record the deviation in the PR body and the parity
  table.

### 9. MEDIUM. `RiskRatioTilt` on the study route passes `identify` and fails at `estimate`
- Evidence (from the rename and docs sub-review, by probe).
  `identify(ModifiedTreatmentPolicy(policies=(RiskRatioTilt(1.0), RiskRatioTilt(0.5))))` succeeds.
  Then `.estimate()` raises `ValueError: estimand(s) ['ey_policy'] do not belong to a fit that
  declares policies= ... Report ... from a fit that declares policies=`. The fit does declare
  `policies=`. The table in `docs/user-guide/estimands.md` (after line 266) presents this workflow.
  The `study.py` docstrings at 1121-1127, 1157-1162 and 863 still say "sequence of Shift" and
  "shifts of a continuous dose".
- Required fix. Refuse tilts at `identify` with a pointer to the tilt estimand, or give them a
  typed `ey_rr_tilt`/`ate_rr_tilt` estimand. Fix the docstrings and the estimands table.

### 10. MEDIUM. The docs overstate the partition check
- Evidence. `point-treatment-tmle.md` says "The pieces must partition the real line", and
  `estimands.md` says "The fit checks that the pieces cover the real line". `_check_partition`
  checks the observed doses only. This interacts with finding 1.
- Required fix. Say "every observed dose lies in exactly one piece".

### 11. MEDIUM. Pending items that gate the run or the merge
- Roadmap. `docs/roadmap.md` still has the X12 grid row (71) and section (276-315), the X19(b)
  part, the row 1.15 dependency "X12 for ...", the line-444 sentence "After X12 ships", and the
  RM18 red-cell row naming `ate_shift[...]` with "If X12 changes the density representation". The
  density representation did not change: `learners/density.py` only adds `fit_mask`, and the point
  path is unchanged. F1 has landed, so these edits are due now.
- Owner row. `X12-crossfit-construction` is pre-declared (canonical_longitudinal_mtp.py:47) but
  no row exists under "Red-cell owners". It is also named after a row this PR deletes. Add the row
  under a lasting name before the declaration commit.
- 6.3 relabel assertion and T14. Neither the declared "regenerated `shift-policies` equals the
  committed rows after the label map (`float_precision="round_trip"`)" assertion nor the T14
  replay witness exists in the tree. My A/B is evidence that the relabel will hold, but the plan
  binds the assertion to the run. Implement it as a script or test before phase E.
- Gated hash. `tests/canonical/lmtp_shift/run_study.R` changed, and R-runner hashes are gated, so
  the fast tier stays red until the regeneration. The PR must not merge before that regeneration.
- Notebook. The outputs of `docs/examples/interventions.ipynb` were hand-substituted, and the
  `ey_policy`/`ate_policy` columns are one character out of alignment. Re-execute the notebook
  (nbconvert trap: verify that the outputs changed).

### 12. LOW. Pass probability of the S2 positive arms
- Evidence. `both_correct` at 80 bins reads 0.112 ± 0.055 SD, and the mechanism-only arms at 320
  bins read 0.110 and 0.127 ± 0.053. At 1,000 replications the 99% upper endpoint is about 0.21
  against the margin of 0.25. The shared ~0.11 offset is 2 MC SE from zero.
- Required fix. Before the declaration, compute the pass probability of each DR and positive cell
  from these means, as F1 requires for power cells. Check whether the offset is finite-sample:
  compare n = 4k with n = 8k at fixed bins.

### 13. LOW. The plan-6.12 cross-check of the S2 quadrature truth is missing
- Evidence. `functional_mtp(intervened_history=False)` witnesses the history semantics on the
  exact law. The S2 quadrature (`_continuous_mean` with `a1d`) is right by inspection: Definition 1,
  and the same functional as the estimator's observed-history frame. Plan 6.12 asked for a fast
  test that compares it on a discretized copy of the law, and that test does not exist.
- Required fix. Add the test, or record why it is omitted.

### 14. LOW. Classifier-route support report
- Evidence. With no density, `check_policy_support` reports `min_density = nan` and builds
  `assigned` from ones, so `unsupported` is always 0. The summary prints "unsupported=0", which
  reads as a clean support check.
- Required fix. Report `None`, or say "not measured on the classifier route".

### 15. LOW. Naming and STE leftovers
- Internal names: `h_shift{r}` (submodel.py:967), `shift_set` (_nuisance.py), `_reference_shift`
  (tmle.py:3007), "structured shift metadata" and "refuses a shift target" (tmle.py:2693), and
  `capabilities.md:7` "continuous shifts".
- `point-treatment-tmle.md:787` cites `policy-point-mtp` as registered evidence before it has run.
  Say "declared; run pending", as the longitudinal page does.
- STE: a 27-word sentence in architecture-invariants ("RiskRatioTilt is the exception..."), and two
  passives with no actor.
- `_REFUSED["policies"]` names only `from_frame(..., continuous_treatment=)`. `LTMLE.fit` also
  takes it.

## Verified correct (no action)
- Equation (3), generic and closed form. The point mutations M1, M2, M2-piecewise, M3, M8, M12 and
  M13 exist and fail. Guard order (identity added after the zero-density guard) matches `_ratio`.
- `Shift` bit identity. T1c covers the float-edge row and the zero-density row, and my end-to-end
  A/B against origin/main is byte-identical in sample and cross-fitted.
- Refusals. A threshold-to-a-point piece is refused by R3 on the grid, with R14 as the tie
  backstop. `apply=` on a continuous node is refused on both routes. R10 refuses a label, rule or
  `Stochastic` at a continuous node. A continuous randomizer is refused by R9.
- Classifier route. It cross-fits over units, with inner folds grouped by unit or cluster (T4
  records the groups). Its `fit_mask` restricts training to the rows at risk.
- Randomized MTPs. Dropping the randomizer weight at a continuous longitudinal node failed 3
  tests. `policy_means` mixing is the EIF of the integrated policy.
- `RiskRatioTilt` semantics match lmtp `ipsi`/`ipsi_up`/`ipsi_down` (R/shift.R:129-148), including
  the up direction `keep = 1/delta`.
- `LTMLE(msm=)` over MTP cells. Replacing the per-branch carry by the observed-dose initial in
  `_stacked_arms` failed T15 and T16 at 1 and at 5 folds, so the in-sample and X27 pooled
  cross-fitted paths are witnessed.
- Longitudinal targeting. It is pooled, on F1 helpers. T6 has the per-fold mutation. At a
  continuous node the denominator's treatment factor is 1, so `g_bounds` bounds the censoring and
  categorical factors only (6.10, 6.14).
- Rename. There is no `shifts` kwarg, alias, `__getattr__`, `ey_shift` alias or serialize field.
  `_REFUSED["policies"]` is a valid redirect to a current keyword, not a removed-keyword refusal.
- `capped_fraction`. It is restored as `None` on a categorical treatment, and an e2e witness
  covers the density and classifier routes.
- Studies. The same ratio array goes to both sides (`ratio__`/`shift__` columns,
  `lmtp_mtp_adapter.R` never fits a ratio). The 1e-6 gate applies at `n_folds = 1` only. The
  cross-fitted pairs are declared `reporting`. The power cells are sized on the exact law (S1
  0.942, S2 1.0). The seeds are new and tested. The failure rule is declared. The truths are
  quadrature checked at double the order. The design tests pass.
