# X5 plan review 9 (rev 8.1)

**Verdict: amend then implement.** Keep the route of 5.1 (correctly specified h/r gated, R =
8,000, a screen that refuses only in the run's defect-suspect region, the conservative reading).
Rewrite its evidence and limitation text before the declaration, because fresh paired draws
contradict that text (majors 1 and 2). Those fixes are to text and predictions. No threshold,
stage, R or learner changes. A narrow repeat review follows (`guide/process.md`, "Repeating a
review"). The route also changes the shipped interval claim, and TRACKER still records Eric's pick
as pending. So the calibration-route part of 8 PR 1 step 5, and the fresh pilot, wait for that
pick.

Plan read: `rows/X5/plan.md` rev 8.1 at plans commit `b203fc95` (branch
`claude/project-thread-6opwy9`), with `git diff 133cc2df HEAD -- rows/X5/plan.md`. I also read
`plan-review-8.md` and its remediation table, `pilots/static-1/route.md`, `scripts/route/`, the
new `scripts/plan/` files (`calib_correct_hr`, `n8000_8`, `bcell8`, `family8_static`, `fittime8`,
`ready_predict8_r8000`), `guide/studies.md` ("Red cells", "Sizing", "Design rules"),
`guide/science.md` and `guide/process.md`. Code read at cleverly-tmle `3dbe7311b`:
`tests/studies/mediation_static.py`, `_mediation_static_law.py`, `mediation_static_sizing.py`,
`mediation_static_pilot.py`, `mediation_static_properties.py`, `canonical_cde_tmle.py`, the
`correctly_specified` rows of `canonical_cvtmle.py`, `canonical_ctmle_oat.py` and
`canonical_categorical_incremental.py`, `tests/studies/evidence/property_verdicts.py` and
`registry.py` (`Margins`).

Counts: blocker 0, major 2, minor 5, nit 4.

## Scratch scripts

The scripts are in `rows/X5/scripts/review9/`. Run them with
`/home/user/cleverly-tmle/.venv/bin/python` and `OMP_NUM_THREADS=1`. The fits use a detached
worktree of cleverly-tmle at `3dbe7311b` and `PYTHONPATH=<worktree>:../plan:../route`. About
1.2 CPU-h were used.

- `paired_fit.py` and `run_paired.sh` produce fresh paired fits of law S, with the spline h/r
  ("study") and correctly specified h/r ("param", `calib_correct_hr.TrueLogit`) on the same draws
  and fit seeds. They reuse `route_fit.one`. The streams are review-only:
  - `x5r9-paired-n2000`: 1,500 draws at n = 2000;
  - `x5r9-paired-n8000`: 600 draws at n = 8000.

  No fit was refused. The fits are kept as `S2000.jsonl.gz` and `S8000.jsonl.gz`.
- `paired_read.py` (`paired_read.txt`) gives, per S row and arm, the SE ratio, coverage, SD/eff
  and SE/eff. It also gives the paired param − study difference of the SE ratio (the same
  bootstrap resample for both arms) and of coverage.
- `tail_check.py` (`tail_check.txt`) gives each reading after the k largest-|error| draws are
  dropped, the largest |error|/SD, and the two halves of the draw range.
- `pool_state.py` (`pool_state.txt`, `review9_state.json`) adds the 1,500 n = 2000 draws to the S
  rows of `route_state_pooled.json`, in both arms.
- `screen_recompute.py` (`screen_recompute.txt` on route's state, `screen_recompute_pooled.txt`
  on the pooled state) is an independent recompute of the 5.1 screen and of the run at R = 8,000.
  It shares no code with `route_predict.py`, and the run's coverage uses an exact Clopper-Pearson
  interval.
- `r8000_c.py` (`r8000_c.txt`) gives the largest row c that R = 8,000 covers, and the Bonferroni
  z over 22 rows.

## Verified (no finding)

| claim | anchor | result |
| --- | --- | --- |
| The gated arm is not gaming | 5.1 calibration-cell bullet | The switch made the gate harder, not easier. At equal R the spline arm passes more often: route C 0.82–0.84 against route B 0.36–0.48 at R = 4,000 (`route_predict.txt`); 0.998 against 0.930 at R = 8,000 (`screen_recompute.txt`, central). On the paired draws below, correct h/r reads lower than the spline at n = 2000. The switch narrows the claim to the conditions of [1] Theorem 3, it is recorded under a fresh declaration, and the spline arm stays on the same draws as a reading. That is the guide's "design bug, fix and redeclare" route, not "substituting an oracle". See minor 1 on how the arm is described. |
| CDE precedent | `canonical_cde_tmle.py:100, 146-150` | `interval_calibration` row `correctly_specified` with exact oracle nuisances (`OracleDirectOutcome` and so on), no cross-fitting. The same row name is used in `canonical_cvtmle.py:71`, `canonical_ctmle_oat.py:47` and `canonical_categorical_incremental.py:154`. |
| Theory of the limitation | 5.1 "Why the spline…" | It holds in general. With h̃ → h_lim ≠ h and a parametric b̃, the term ∫(b̃ − b)(h_lim − h) is O_p(n^-1/2) and linear in b̃ − b. It adds an influence term that the IC-based SE omits, so calibration is not guaranteed. Its size scales with h_lim − h: logit RMS about 0.04 (`_mediation_static_law.py`, `SPLINE_C` docstring). See major 1 for what the evidence shows. |
| Refusal bounds | 5.1 "Refusal" | 0.93 + 2.5758·√(0.572/8000) = 0.9518; 0.92 + 2.5758·√(0.0475/8000) = 0.9263; z_B(27) = 3.5603 (`screen_recompute.txt`). |
| Predicted pass of B8 | 5.1 "What the evidence predicts" | Independent recompute on route's state, ρ = 0 / 0.5: `ready()` 1.000 in every state; no defect suspect 1.000 (nominal), 0.930 / 0.930 (central), 1.000 (half). That matches 0.92–0.93. On the state with the 1,500 fresh S draws pooled in: 0.923 / 0.922 central. The likeliest suspect is S_cont ide (0.054), then S_cont θ(1,1) (0.016) and S iie (0.005–0.007). |
| R = 8,000 design figures | 5.1 R bullet | The 27-row SE leg at iid spread τ: 0.972 / 0.723 / 0.323 at R = 4,000 for τ = 0 / 0.01 / 0.015, and 1.000 / 0.994 / 0.871 at 8,000. A row at 0.965 passes with 0.94 at R = 8,000 (`screen_vs_gate.txt`). Route P refuses 0.14 to 0.15 of nominal families. R = 8,000 is above the at-target R and is fixed before the fresh pilot. The guide's predictive rule would refuse correct families here (route P), so not using it is argued and not a weakening. A larger R tightens the gate on out-of-band rows. |
| Conservative reading | 5.1 bullet, `ready_predict8_r8000.txt` | Calibrated 1.000 / 0.984 at a true ratio of 1.00 / 1.03; at 1.05, calibrated 0.42 and conservative 0.58; at 1.07, 0.005 and 0.990; at 1.10, conservative 0.17 and red 0.83. This meets the guide's declaration items. |
| Costs, static | 5.3 Cost | 104,000 + 32,000 + 16,000 + 10,500 + 2,000 + 2,000 + 4,000 + 8,000 + 16,000 = 194,500 equivalents; × 0.92 s = 49.7 h. Worst case + 74,000 + 148,000 + 48,000 = 464,500 equivalents = 118.7 h, against a budget of 150. Engine pilot 58,000 fits = 14.8 h; refusal cycle 122,000 fits = 31.2 h. An n = 8000 fit took 1.64 against 0.57 CPU-s (`fittime8.txt`), so counting it as 4 is conservative. |
| Costs, IPSI | 5.4 Cost | 199,300 + 8,000 + 8,000 + 8,000 = 223,300 equivalents × 2.5 s = 155.1 h; 255,700 + 108,000 + 24,000 = 387,700 equivalents = 269.2 h, against a budget of 280. |
| R = 8,000 covers a pilot c above the floor | 5.1 | A 27-row (22-row) family keeps a pass of at least 0.95 at R = 8,000 up to c = 1.21 (1.24) (`r8000_c.txt`). The fresh S iie param c is about 0.73. |
| Review-8 folds | remediation table | Minors 1–6 and nits 1, 2 and 4 are in the text. Witness verdict: `property_verdicts.py:1311-1350` implements "shipped inside; mutation not inside and below shipped". q3+h1 and q3+r1: limit 0.000 (`f8_S_static_w_q3hr.txt`); R = 400 pilots +0.003, −0.028, −0.005 and +0.051, −0.055, +0.025; 37 cells, 111 rows, 0.9956 (`family8_static.txt`). The `bcell8.txt` table matches 5.3 to two decimals, and b_u is 0.148 + 2.576/√1000 = 0.229 for S0 b2 nde. The 2.3 IPSI b-tilt score identity holds for column 1 with weight H_b,k ≥ 0. See nit 3 for the one stale row. |
| route.md engine identity | route.md header | `git diff 5c94c6990 3dbe7311b -- src` changes only the `mediation.py` docstring. |

## Findings

### 1. major: the spline arm's "inconsistent SE" evidence and its published limitation are contradicted by paired draws

Locators:
- header result 5 (plan.md:75);
- 5.1, "Why the spline h/r cannot be the gated arm" (1003-1011) and "Readings" (1012-1024): the
  prediction "about 0.96 and 0.94 with the spline, 0.98 and 0.95 with correct h/r", and the
  limitation text;
- 5.3 learner paragraph (1253) and `root_n_and_efficiency` (1444);
- 7 docs line (1808);
- open question 14.

Evidence:

- **SE/eff is not SE consistency.** The plan reads the spline arm's SE/eff of 0.94 against 0.99 as
  inconsistency. Calibration is SE/SD. The code already declares S iie's SE/eff of 0.92–0.94 "not
  a defect" and explains it by the class limit (`mediation_static.py:147-153`). An estimator whose
  SD is below the nonparametric bound (parametric g, q and b) has a consistent SE with SE/eff below
  1 as well.
- **Paired, n = 8000.** Route's own 1,000 fresh draws: S iie 0.976/0.945 (spline) against
  0.978/0.943 (param); paired coverage differences within ±0.007 (`route_read.txt`). On 600 new
  paired draws (`paired_read.txt`):

  | row (n = 8000) | spline SE ratio, cov, SD/eff | param SE ratio, cov, SD/eff | param − spline SE ratio (SD) |
  | --- | --- | --- | --- |
  | iie | 1.024, 0.952, 0.911 | 1.020, 0.953, 0.967 | −0.004 (0.011) |
  | θ(1,0) | 1.009, 0.945, 0.952 | 1.004, 0.935, 0.989 | −0.004 (0.009) |
  | iie_rr | 1.022, 0.952, 0.915 | 1.017, 0.947, 0.971 | −0.005 (0.011) |

  - The spline SD/eff stays at 0.91. "At n = 8000 the spread catches up and the interval
    under-covers" does not replicate.
  - The pooled 0.955/0.938 that the plan quotes adds 1,000 draws fitted by `remedy.py`'s tilts at
    875a173 (`pool8000.py`, `n8000_8.txt`). Those draws have no param arm, so they are not a
    comparison of arms.
- **Paired, n = 2000.** On route's 2,000 draws the spline reads S iie 1.020 and param 0.995. On the
  1,500 new draws they read 0.951 and 0.930, a paired difference of −0.022 (0.018); θ(1,0) differs
  by −0.029 (0.014). Both sets put the correctly specified arm about 0.025 lower. "Looks calibrated
  only because the spline also shrinks the spread" has the arms backwards: the spline's SE tracks
  its smaller SD at least as well as the correct arm's SE tracks its SD.
- **Consequences.**
  - The theoretical case for gating correct h/r (minor 1, and the verified table) stands on its
    own. The empirical case and the limitation sentence do not.
  - The plan is now inconsistent with itself. `type_i_error` (a gate on rejection and on coverage
    ≥ 0.90), `power` and `root_n_rate` still use the spline h/r (5.3 learner paragraph), whose SE
    the plan calls inconsistent.
  - It also bears on the pick that is pending. `route.md` section 3 says that route E fails partly
    because "its S n = 8000 gate keeps the spline, exactly the inconsistent-SE case". On paired
    draws the spline at n = 8000 matches the correct arm, so E's predicted failure comes from its
    exact screen, not from its learner.

Remediation:

- Restate result 5 and the 5.1 and 7 limitation as follows:
  - **Theory.** With an h/r class that excludes the truth, the IC omits a first-order remainder
    term, so calibration is not guaranteed. That is the reason for the gated arm.
  - **Measured.** On paired draws, the spline's SE ratio is within 0.03 of the correct arm's at
    n = 2000 and within 0.005 at n = 8000. The spline's SE and SD both sit 4–9% below the bound on
    the θ(1,0)-path rows.
  - **Not established.** Whether the spline's SE/SD stays near 1 beyond n = 8000.
- Delete "a larger n is no exit", "looks calibrated … only because" and "under-covering … by n =
  8000".
- Predict the n = 8000 readings from paired draws only: about 1.00 to 1.02 and 0.95 in both arms
  on iie, θ(1,0) and iie_rr.
- Say that the type-I, power and rate claims hold "with the study's spline h/r", which theory does
  not guarantee either, or move their gated arm too.
- Record in 5.1 that the switch lowers the predicted pass at equal R (the verified table). That is
  the plan's strongest answer to "Never game".

### 2. major: the withdrawal of the S under-coverage finding is not supported, and the correctly specified arm carries the heavy tail

Locators:
- 5.1 "Readings" (the sentence beginning "The earlier statement that the Wald interval
  under-covers at n = 2000 … is withdrawn": "the fresh S rows cover 0.941 to 0.958 in both arms;
  the static-1 readings of 0.931 to 0.934 … read low by about 3 MC SE against every fresh set");
- 5.1 "What the evidence predicts" (its state is 2,000 draws per law);
- `route.md` section 2.

Evidence (`paired_read.txt`, `tail_check.txt`, `pool_state.txt`):

- **Fresh coverage.** On 1,500 new draws at n = 2000, S iie covers 0.932 (spline) and 0.929
  (param), and iie_rr 0.929 and 0.928. These sit at the static-1 values, so "every fresh set reads
  higher" is false.
- **Pooled.** Pooled with route's 2,000 draws (3,500 disjoint draws, the guide's "Coverage
  readings" bar of 3,000), S iie covers 0.936 in the gated param arm, 3.4 binomial SD below 0.95,
  and 0.940 with the spline. iie_rr covers 0.937 and 0.940.
- **The tail.**
  - The param arm has a draw at 7.9 SD (6.3 on θ(1,0)). The spline arm's largest is 3.7.
  - The param S iie SE ratio reads 0.886 and 0.987 on the two halves of the 1,500 draws.
  - Dropping its single largest draw moves the reading from 0.930 to 0.944.
  - The two fresh param sets differ by 0.065 on S iie (about 2.4 bootstrap SD), and bootstrap SDs
    understate under such tails.
  - This is the heavy-tailed IC that `diagnosis.md` found on law S, now in the gated arm: oracle-like
    h and r keep the extreme density ratios that the ridge spline shrinks.
- **The prediction barely moves.** Pooled, the B8 prediction is 0.922–0.923 no-suspect
  (`screen_recompute_pooled.txt`), because R = 8,000 tolerates a row at 0.974/0.936. So the route
  holds. What fails is the plan's narrative and its "about 0.95" picture of S.

Remediation:

- Keep the rev 8 finding in a corrected form: under the weighted tilts, S iie and iie_rr cover
  about 0.94 at n = 2000 with correctly specified and with spline h/r (3,500 fresh draws), with a
  heavy-tailed IC visible in the correct-h/r arm.
- Delete the "withdrawn" and "read low by about 3 MC SE" sentences.
- Rebuild the 5.1 prediction on the pooled S state (`review9_state.json`) or on a larger one.
- State in the declaration that S's stage-1 reading of its param rows is volatile: c is about 0.73
  above the floor, and one draw moves the SE ratio by about 0.015. A confirmed departure on S is
  therefore likely and is diagnosed, not refused (minor 2).
- The evidence page should publish the about-0.94 coverage of S iie as part of the calibrated
  claim: inside the band, not at nominal.

### 3. minor: "not substituting an oracle … estimated like g, q and b" overstates what the gated arm is

Locators: 5.1 calibration-cell bullet (990-1000); `calib_correct_hr.py:40-58`.

Evidence:
- `TrueLogit`'s only feature is `law.Oracle(name, role).probability(X)`, the true logit.
- g, q and b are GLMs on observed covariates. h and r here are the oracle up to a fitted
  two-parameter recalibration. Their estimation error is O_p(n^-1/2), so the arm is asymptotically
  equivalent to oracle h/r (a remainder of O_p(1/n)).
- The arm is legitimate for the reason the plan also gives: the CDE convention, which uses exact
  oracles, and Theorem 3's conditions. It is not "estimated like g, q and b".

Remediation:
- Describe it as an "oracle-feature parametric h and r, asymptotically equivalent to oracle h/r".
- Justify it by the CDE precedent and the theory.
- Word the claim as "calibrated when h and r are consistent at a parametric rate".

### 4. minor: the revised screen almost never refuses a row the run will read a defect suspect, and the diagnosis it owes is not read by code

Locators: 5.1 "Refusal" (956-966); 8 PR 1 step 5.

Evidence (`screen_recompute.txt`, one row at c = 0.572):

| true SE ratio | refused | sent to the run | run reads defect suspect |
| --- | --- | --- | --- |
| 0.90 | 0.79 | 0.21 | 1.00 |
| 0.92 | 0.18 | 0.82 | 1.00 |
| 0.93 | 0.04 | 0.96 | 0.995 |
| 0.94 | 0.006 | 0.99 | 0.92 |

- A row confirmed at stage 1 never goes to stage 2. Its 4,000-draw family-wise interval (±0.043)
  must lie wholly below 0.952, so it refuses only below about 0.909. "ready() passes 1.000" is
  therefore close to true by construction.
- This is consistent with the guide: "Sizing" asks only that a confirmed departure be diagnosed,
  and the run's band is unchanged. But the plan should not present 1.000 as evidence.
- A confirmed non-refusing departure is predicted in essentially every family under the readings
  (1.000 central; 0.58–0.84 at half).
- Its diagnosis goes only "in the declaration commit message", which `ready()` cannot read. The
  guide's "Design rules" say declared gates "must be read by code".

Remediation:
- State the operating characteristic above in 5.1 and in the design test.
- Optionally, send a stage-1-confirmed row that is not in the region to stage 2. That costs 3.1
  CPU-h a law; there, refusal needs a reading below about 0.931.
- Make `ready()` require a non-empty, non-stale `DIAGNOSED`-style entry for every confirmed
  calibration departure, as it does for flagged robustness rows.

### 5. minor: IPSI's R = 8,000 is copied from the static study, and 5.4 states two Rs

Locators: 5.4 `interval_calibration` (1491-1496); 5.1 ("Both run at R = 8,000").

Evidence:
- `guide/studies.md` "Sizing": "Never copy R from a sibling study". The case for R = 8,000 rests
  on static readings (S_cont 0.965, τ = 0.01). No IPSI pilot or computation backs it.
- The 5.4 bullet opens "R = 4,000 … family pass 0.977" and ends "at R = 8,000".
- The IPSI screen's z is 3.506 over 22 rows (`r8000_c.txt`), and its region uses IPSI's own c.

Remediation:
- Compute IPSI's designed pass at 8,000 in its own terms: 22 rows give 1.000 at SE ratio 1, and
  the spread tolerance should be stated. Or give a reason for 8,000 that does not borrow static
  readings.
- Fix the bullet's R, and name z = 3.506 and the per-row c in the IPSI screen.

### 6. minor: text that rev 8.1 left stale or ambiguous (which R, which arm, which files)

- **The R_max justification.** plan.md:1104 says "4,000 is the static study's calibration R, the
  largest R it declares for any cell". It is now 8,000, so R_max = 4,000 needs its own reason.
- **R and the pilot's c.** plan.md:921 says the design test "re-sizes if the pilot c exceeds
  0.572", but R is now fixed. State "R = max(8,000, `calibration_replicates_of(ĉ)`)" or "8,000
  covers ĉ ≤ 1.21" (`r8000_c.txt`).
- **The rate family's arm.** `root_n_rate` says "the study's learners (as calibration)", and the
  calibration cell now gates the other arm. The code derives the rate rows from the
  `root_n_and_efficiency` ladder (`property_verdicts.py:453`), which rev 8.1 gates on correct h/r.
  The rate family therefore follows that arm unless the plan says otherwise.
  - `root_n_and_efficiency`'s gate is loose (coverage lower end ≥ 0.90, SE ratio in (0.8, 1.2),
    bias equivalent; `property_verdicts.py:378-382`, `registry.py` `Margins`), so either arm
    passes it. Name the arm for each family.
- **The screen's truth cell.** 5.1's "extended truth-cell pilot" should name correct h/r. The
  engine pilot's truth cell, the reference for the robustness flags, must keep the spline.
- **Files and budgets.**
  - 8 PR 1 step 5 lists four files but not `mediation_static_properties.py`, which builds the
    families, the readings arm and the two-arm rate fits. It also leaves out the harness file for
    the conservative-reading verdict (`property_verdicts.py`, `red_cells`).
  - 5.4 says the IPSI engine pilot is "budgeted separately, in 8", but 8 gives no figure.

### 7. minor: the refusal boundaries do not all sit at the run's "more likely than not" point

Locators: 5.1 "Refusal".

Evidence:
- **Coverage.** The run's exact 99% lower end reaches 0.92 at a coverage of 0.9279, not 0.9263
  (`screen_recompute.txt`). The bound uses the variance at 0.95 and a normal interval.
- **Upper SE leg.** It refuses on an interval wholly above 1.07, while the run reads a defect
  suspect only above about 1.092. At a true ratio of 1.09 the screen refuses 0.03, while the run
  reads that row conservative with 0.59.
- The effects are small.

Remediation: use the exact-interval point and 1.07 + 2.576·√(c/R), or describe the rule as it is.

### Nits

1. **5.1 "At the run a row reads".** At R = 8,000 an under-covering row's exact interval is
   about 0.013 wide, so it cannot reach 0.95 from below 0.92. The finite-sample red exists only
   through over-coverage. Say that every coverage failure below the floor is a defect suspect.
2. **Superseded-route text.** The plan carries history the process keeps in git
   (`guide/process.md`, "Revising a plan"): 5.1's "The designed rates of the screen as it stood at
   875a173 …", "Under rev 8's screen … 0.000, 0.29 to 0.37", and open question 14's "earlier
   route". Move these to `route.md` or the review table. Rev 8.1 (eab4a668) is not yet on plans
   `main`, which "One revision, one commit on main" asks for before review.
3. **Review-8 remediation table, nit 3 row.** It says the stream list "adds
   `x5s-calibration-n8000`" and names `x5s-calpilot-n8000`. The plan correctly has neither under
   the route, so the table is stale.
4. **5.1 "Refusal".** "This moves only a stop rule before the run, to the run's own boundary". The
   rule is a family-wise interval wholly past that boundary, not the boundary itself (see minor 4).

## Open questions

- **Eric's pick (TRACKER row 105).** The route narrows the shipped claim to consistent h/r, so it
  needs Eric's choice before step 5's calibration-route code and the fresh pilot. Majors 1 and 2
  change the comparison he is shown:
  - The spline and correct arms read alike at n = 8000 on paired draws.
  - S iie covers about 0.94 at n = 2000 in both arms.
  - Route E's predicted failure comes from its exact screen, not from its learner. E′ with the
    gate-matched screen has not been computed.

## Remediation (rev 8.2)

Eric picked the route of 5.1, so the route stands and no "pending" text remains. Thresholds,
stages, the static R and the learners are unchanged; the IPSI calibration R is now sized on its own
(minor 5), and the refusal boundaries take their exact values (minor 7). New scripts in
`scripts/plan/`: `screen_exact82.py` (review 9's `screen_recompute.py` with the exact boundaries,
`screen_exact82.txt`: the family figures are unchanged, 0.922 to 0.923 central), `ipsi_r_size.py`
(`ipsi_r_size.txt`), and `route_predict.py` re-run on `review9_state.json`
(`route_predict_review9.txt`).

| finding | decision | section changed | reason |
| --- | --- | --- | --- |
| Major 1 | adopted | header result 5; 5.1 calibration-cell bullet, "What is known of the spline arm" (replaces "Why the spline h/r cannot be the gated arm"), Readings, evidence-page bullet; 5.3 learner paragraph, `root_n_rate`, `root_n_and_efficiency`; 7 static evidence page; 8 PR 1 step 5; appendix (`n8000_8.txt`) | The inconsistency claim is gone: "a larger n is no exit", "looks calibrated only because" and "under-covers by n = 8000" are deleted. The gated arm now rests on theory alone ([1] Theorem 3; the omitted ∫(b̃ − b)(h_lim − h) term) and the CDE precedent. The limitation is stated in three parts (theory, measured on paired draws, not established beyond n = 8000). The n = 8000 readings are predicted at about 1.00 to 1.02 and 0.95 in both arms. 5.1 records that the switch lowers the predicted pass at equal R: 0.80 to 0.82 against 0.25 to 0.34 at R = 4,000 on the pooled state (`route_predict_review9.txt`), and 0.999 against 0.92 at 8,000. On the inconsistency the finding names, each family's arm is named. Calibration is gated on correct h/r, as declared. `root_n_rate` and `root_n_and_efficiency` are gated on correct h/r too, because the code derives the rate rows from the efficiency ladder (`property_verdicts.py:453`), and their spline arms are readings. Type-I and power keep the spline, with the claim worded "with the study's spline h and r", for a stated reason: the measured arm difference (≤ 0.03 in SE ratio) is far inside those gates (rejection bound < 0.10, coverage ≥ 0.90, power bound > 0.80 at power ≥ 0.999). Moving them would change two families' learners for no difference that the gates can resolve. `route.md` stays as the dated pilot note and is not edited. The plan no longer cites its inconsistency wording. |
| Major 2 | adopted | 5.1 "S under-covers at n = 2000" bullet, evidence-page bullet, prediction paragraph; 7; header result 5 | The finding is restored as a documented finite-sample limitation and a reading. S iie covers 0.936 (param, 3.4 SD low) and 0.940 (spline); iie_rr covers 0.937 and 0.940 on 3,500 draws. The heavy-tail evidence is stated (7.9 SD draw, halves 0.886 and 0.987, one draw moving the SE ratio 0.930 → 0.944), with its cause. The "withdrawn" and "read low by about 3 MC SE" sentences are deleted. The prediction is rebuilt on `review9_state.json`: 0.91 to 0.92 central (`route_predict_review9.txt`) and 0.922 to 0.923 (`screen_exact82.txt`), with 1.000 at eb, half and nominal, and the likeliest suspects named. The declaration states S's stage-1 volatility (c about 0.73; one draw moves the SE ratio about 0.015), and says that a confirmed S departure is likely and is diagnosed, not refused. The evidence page publishes the about-0.94 coverage as inside the band, not nominal. |
| Minor 3 | adopted | 5.1 calibration-cell bullet; 5.3 learner paragraph; 7 | The arm is now described as an "oracle-feature parametric h and r, asymptotically equivalent to oracle h and r". It is justified by Theorem 3 and the CDE `correctly_specified` precedent (anchors at 3dbe7311b), and the claim is "calibrated when h and r are consistent at a parametric rate". The "estimated like g, q and b" wording is gone. |
| Minor 4 | adopted in part | 5.1 Refusal bullet, `ready()` bullet, operating-characteristic paragraph and table; 8 PR 1 step 5 | Adopted: the operating characteristic, recomputed with the exact boundaries. It says that `ready()` passing 1.000 follows from the rule and is not evidence. `ready()` now requires a non-empty, non-stale `DIAGNOSED` entry for every confirmed calibration departure, keyed by law, cell and row, as for flagged robustness rows (`mediation_static_pilot.py:693-719`). The commit message only repeats the notes. Rejected: the optional stage-2 routing of a confirmed row outside the region. The run, at 8,000 draws, reads a row at a true SE ratio of 0.93 or below a defect suspect with at least 0.995. So a stage-2 refusal below about 0.931 would reach the verdict the run reaches anyway. It would move that verdict earlier and add a stage rule, but it would not change what is published or diagnosed. |
| Minor 5 | adopted | 5.4 `interval_calibration`, Cost; 5.1 opening; 8 PR 2 step 4 | IPSI's R is no longer copied. `ipsi_r_size.py` gives the 22-row pass by spread τ and c: 0.977, 0.947, 0.768 and 0.398 at R = 4,000 for τ = 0 to 0.015. The smallest R is 4,000, 4,400, 5,600 and 10,800 at c = 0.572, and 6,800 to 18,400 at c = 1.0. The declared rule sizes R from IPSI's own screen stages: the smallest multiple of 400, at least 4,000, with a 22-row pass of at least 0.95 at each row's max(0.572, ĉᵢ) and the pilot spread τ̂. A need above 12,000 refuses and is diagnosed. The bullet now states one R (the rule), z = 3.506 and the per-row c. "Both run at R = 8,000" is replaced. Cost: central 215,300 equivalents (150 h), worst 395,700 (275 h), within the 280 budget. |
| Minor 6 | adopted | 5.1 R_max paragraph, opening and Stage 1; 5.3 learner paragraph, `root_n_rate`, `root_n_and_efficiency`; 5.4 Cost; 8 PR 1 step 5, PR 2 step 4 | R_max has one rule for both families: the larger of the need at s = 0.005 on the plan's pilots, and 4,000, the extended pilots' R_p. That gives 5,600 and 4,000. The 8,000 static R covers a pilot ĉ up to 1.21 (`r8000_c.txt`); above that, R rises to the family's need. Each family's arm is named. The screen's truth cell uses correct h/r, and the engine pilot's truth cell keeps the spline. Step 5 adds `mediation_static_properties.py`, `property_verdicts.py` and `red_cells.py`. The IPSI engine pilot is costed at about 47 cells, 47,000 fits and 33 CPU-hours. |
| Minor 7 | adopted | 5.1 Refusal bullet; 8 PR 1 step 5 | The coverage region is now the exact point at which the run's Clopper-Pearson 99% lower end reaches 0.92 (0.9279 at R = 8,000). The upper SE region is 1.07 + 2.576 √(c/R) (1.092), both with each row's c. Family figures are unchanged (`screen_exact82.txt`). The single row at 1.09 is now refused with 0.000, against 0.029 before. |
| Nit 1 | adopted | 5.1 "At the run a row reads" | It now says that every SE-ratio failure below 0.93 and every coverage failure below the floor is a defect suspect, and that the finite-sample red exists only through over-coverage, with the 0.013 interval width as the reason. |
| Nit 2 | adopted | 5.1 (875a173 rates paragraph, rev 8 comparison in the prediction), 9 question 14, appendix | The superseded-route text is deleted from the plan, and git and this table keep it. Question 14 now records the route as decided by Eric. Committed on the worktree branch as `X5 plan rev 8.2`. It is not pushed and not on plans `main`, so the landing step that "One revision, one commit on main" asks for, and rev 8.1's landing, are still owed before the repeat review. |
| Nit 3 | adopted | `plan-review-8.md` remediation table, nit 3 row | The row no longer claims `x5s-calibration-n8000` or `x5s-calpilot-n8000`. |
| Nit 4 | adopted | 5.1 Refusal bullet | It now reads "stops before the run only a row whose family-wise interval lies wholly past the run's own boundary". |
| Open question (Eric's pick) | closed | 9 question 14 | Eric picked the route of 5.1. E′ with the gate-matched screen was not computed, because the route is decided. |
