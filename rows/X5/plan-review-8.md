# X5 plan review 8 (rev 8)

**Verdict: revise.** The theory of the weighted per-block submodel is sound. Major 1 has to be
resolved before the fresh static pilot runs, and a further review follows under
`guide/process.md` ("Repeating a review").

Plan read: `rows/X5/plan.md` rev 8 at plans commit `72dbae69`, with
`git diff b151db5b HEAD -- rows/X5/plan.md`, `pilots/static-1/` (`diagnosis.md`,
`diagnosis-review.md`, `remedy.md`, the calibration CSVs, `classify.txt`), the new and changed
scripts in `scripts/plan/`, and `scripts/diag1-review/`. Code read at cleverly-tmle `875a173`:
`tests/studies/mediation_static.py`, `mediation_static_sizing.py`, `mediation_static_pilot.py`
(`ready`, `_calibration_outcome`), `tests/studies/evidence/property_verdicts.py` (the control
rules, 1165-1225), and `src/cleverly/fluctuation/iterative.py:1395`. Design reviews static-1 to
static-5 were read for the folded-in rules.

Counts: blocker 0, major 1, minor 6, nit 4.

The weighted q, b and v tilts solve exactly the EIF score equations in the order q → b → v. An
independent implementation that shares no code with `pop.py` gives |P D(η̃)| ≤ 2.1e-16 on a random
finite law over 17 configurations, and returns the plan's consistent set exactly. [1] Theorem 3
and the 2.4 remainder carry over, as 2.3 argues. `check_weighted.py`, `check_weighted_l1u.py`,
`family8_static.py`, `classify8.py`, `witness8.py`, `coverage_screen8.py` and the weighted
`final3.py` cells all reproduce byte for byte. 5.1's screen matches `mediation_static_sizing.py`
and design review static-5.

The findings concern what the evidence predicts and how the new cells are read:

- **Major 1.** The static-1 data predict that the fresh pilot's screen refuses the declaration.
  The plan quotes a 0.014 to 0.59 chance for one S row instead, and it has no route for a
  departure whose diagnosis finds no defect.
- **Minor 1.** The witness's "must fail" is not the harness's directional control rule.
- **Minor 2.** Four consistent q cells now duplicate other cells exactly.
- **Minors 3 to 6.** g2+b1 is marginal; the PR 2 b-tilt rule is underspecified; the worst-case
  cost leaves out the screen's pilots; and the b-cell diagnosis hypothesis has already been
  answered.

## Scratch scripts

The scripts are in `rows/X5/scripts/review8/`. Run them from that folder with
`/home/user/cleverly-tmle/.venv/bin/python` and `OMP_NUM_THREADS=1`. The `rerun_*` files come from
`rows/X5/scripts/plan/`, with `POP_STATIC_TILT=weighted` where a script reads it.

- `rerun_check_weighted.txt`, `rerun_check_weighted_l1u.txt`, `rerun_family8_static.txt`,
  `rerun_classify8.txt`, `rerun_witness8.txt`, `rerun_coverage_screen8.txt`: each is identical to
  the committed output.
- `rerun_final3_S_w.txt` is `final3.py S` on g2+b1, r1+b2, g1+q1, q1+h1 and h1. Each line equals
  its `f8_*` line.
- `indep_weighted.py` (`indep_weighted.txt`) is an independent finite-law check of 2.3 steps 3, 4
  and 7. It also runs mutations M6 (no sign) and M8 (b before q), and a v weight of 1.
- `ready_predict.py` (`ready_predict.txt`) gives the chance that 5.1's two-stage screen passes on
  the fresh pilot, given every static-1 reading under the weighted submodel.
- `witness_directional.py` (`witness_directional.txt`) gives the witness's mutation-arm verdict
  under the harness's directional control rule.
- `g2b1_retention.py` (`g2b1_retention.txt`) gives the chance that S g2+b1 stays must-fail at the
  engine pilot.

## Re-checked (no finding)

| item | anchor | result |
| --- | --- | --- |
| weighted score = clever-covariate score | 2.3 steps 3, 4, 7 | Each identity holds for any coefficient, not just at the solve. q: \|H_Z\| · 1{A=a'} sign(Δû) = H_Z. b: H_Y · 1{A=a'} = H_Y at A = a'. v: 1{A=a*} / g. All weights are ≥ 0, so each solve is a convex weighted logistic, which `_newton_logistic` takes (`iterative.py:1395-1403`). The q tilt reads only g and û, the b weight reads q̃_k, and the v tilt reads b̃_k and q̃_k, so q → b → v is one pass. M6 breaks P D (3.7e-2) and so does M8 (1.9e-2), so both mutations are live (`indep_weighted.txt`) |
| P_n D = 0 and Theorem 3 | 2.3 closing paragraph | `check_weighted.txt` max \|P D_k\| 8.5e-16 (reproduced). The independent check gives 2.1e-16. Given the training folds, sign(Δû_j), H_Y and 1/g are fixed functions, so the tilt class is finite-dimensional (three coefficients per block), as S4 needs. A right nuisance stays right under its tilt (its score is 0 at ε = 0 whatever the column), so 2.4's consistent set does not depend on the submodel. The independent law returns exactly {none, g, q, h, r, b, g+h, g+r, q+h, q+r, h+r} |
| 2.4 TMLE column, M19, M20 | 2.4 table, 4.2 | 1.61e-3, 4.73e-3, 1.87e-2, 4.19e-3, 5.12e-3, 4.83e-3, 5.86e-3; Lemma-1 u 4.98e-3; pooled g+b 6.19e-3. All match |
| g1+q1 and g1+q2 limits are 0 | 5.3 | The q tilt in the family logit q + δ·sign(Δû) absorbs a constant per-arm shift exactly whenever Δû keeps one sign. `rerun_final3_S_w.txt` reads 0.000 on every effect |
| 5.3 tables and kinds | `classify8.txt`, `own8_*.txt`, `f8_*.txt` | Every limit, prediction, pilot mean and kind matches. g2+b1 at the R = 400 bound: P(discriminated) 0.9998 |
| cell choice | `f8_S_static_w_cand.txt`, `f8_S0_static_w_cand.txt`, `own8_*cand*.txt` | 17 S and 10 S0 candidate pairs were screened on population limits. Each new must-fail cell is the largest-limit candidate of its pair (g+b: g2+b1 0.456; g+p: g2+p1 1.82; r+b: r1+b2 1.59). Only the cells chosen, plus g1+q3, got own-SD pilots. That is principled and pre-declared, not selected on pilots |
| witness sizing | `witness8.txt` | 0.9979 / 0.9977 at R = 4,000 under the non-directional rule. See minor 1 |
| 5.1 screen vs code | `mediation_static_sizing.py` (`departures`, `followup_laws`, `calibration_decision`, `calibration_replicates_of`), `mediation_static.py` constants | 3.56 = `bonferroni_z(27)`. The coverage band is 0.0123 at 4,000 and the zone 0.0089 to 0.0123. R is set at max(0.572, ĉ). The designed rates (0.978 / 0.388 / 0.120 / 0.018; 0.33) match `CALIBRATION_READY_PASS`, `CALIBRATION_CLEAN_FOLLOWUP` and design review static-5's remediation |
| central and worst cost | 5.3 | 137,000 × 1.5 s = 57.1 h; 347,000 × 1.5 s = 144.6 h ≤ 150. But see minor 5 |

## New findings

### 1. major: the static-1 evidence predicts that the fresh pilot's screen refuses, and the plan has no declared route for that outcome

Locators: 5.1 ("That last line is the open risk for law S … pooled, S iie is about 0.947 …
At a true coverage of 0.947 a row is confirmed with probability 0.014; at 0.94, with 0.59"; "Its
exits are a code fix … or a learner change"); 2.3 closing paragraph ("S0 nie 1.053, about 1.03
after"); 8 PR 1 step 7; 5.6 first bullet.

Evidence:

- **The 0.947 omits most of the pilot's draws.** It pools the 1,450 static-1 draws that
  `remedy.md` re-fitted with the 2,000 fresh ones, and so leaves out the other 2,550 draws of the
  4,000-draw extended pilot. `remedy.md` itself says that "pooled over the 6,000 study-learner
  draws, S iie covers about 0.94".
  - Pooling the 4,000-draw pilot (0.931) with the fresh draws (0.950) and adding the paired
    weighted change gives about 0.941 for S iie, 0.939 for iie_rr and 0.944 for θ(1,0).
  - The 4,000-draw pilot and the fresh reading differ by about 3 MC SE, not 2.
- **The SE-ratio leg is not covered.** 5.1 discusses only S's coverage, but the screen is
  two-sided on both legs, and the plan's own numbers fail it on S0.
  - S0 nie reads SE ratio 1.053 and coverage 0.960 at 4,000 draws, and its paired weighted
    change is −0.020 and 0.000. That predicts about 1.03 and 0.96. At 16,000 draws (SD about
    0.006 and 0.0017) these are about 5 SD from nominal, so they are confirmed.
  - S0 nde (about 1.026) and S0 nte (1.017, a total effect the submodel does not move) sit in the
    same zone.
- **Simulated pass rate.** `ready_predict.py` sets each row at its static-1 value plus the paired
  change, and runs the declared rule on a simulated fresh pilot:

  | truth state | P(no confirmed departure) | S confirmed | S0 confirmed |
  | --- | --- | --- | --- |
  | nominal (check) | 0.976 | 0.009 | 0.005 |
  | central | 0.000 to 0.001 | 0.94 to 0.97 | 0.94 to 0.97 |
  | halfway to nominal | 0.37 to 0.45 | 0.28 to 0.35 | 0.26 to 0.30 |

  The ranges span rows read independently and a shared law component at ρ = 0.5. "Halfway"
  crudely allows for the static-1 extremes being selected.
- **The per-row figure understates the risk.** The quoted 0.014 / 0.59 is for one row in
  isolation. S has three rows near 0.94 (θ(1,0), iie, iie_rr), and any of them, or the SE leg,
  can trigger stage 2. Once stage 2 runs, a row at 0.94 is confirmed with probability about 0.98.
- **Neither listed exit fits a no-defect departure.** The diagnosis finds no defect for S's tail
  or for the S0 and Sv over-estimates (`diagnosis.md`, "What this means"), so the code-fix exit
  has nothing to fix. The other exit is a learner change chosen after the screen has been read.
  Repeated until the screen passes, that selects learners on the gate, which is the spirit of
  "Never game".
  - `guide/studies.md` ("Red cells") now has a declared conservative reading for exactly the
    S0/Sv pattern: a departure on the conservative side, placed there by a pilot diagnosis with
    no defect found.
  - For S, a coverage of about 0.94 at R = 4,000 has its upper end below 0.95. That is a defect
    suspect under the guide, not a finite-sample red. The honest exit is the law redesign of
    `diagnosis.md` option 2.

Remediation: before the fresh pilot runs, and so before anything it reads is seen:

- State the predicted `ready()` pass from all the static-1 evidence, on both legs and all four
  laws, in place of the single-row figures.
- Declare the route for a confirmed departure whose diagnosis finds no defect, separately for
  each side:
  - For the conservative side (S0, Sv), either the guide's conservative reading, applied to the
    whole arm with its designed chances, or the outright refusal kept with its consequence
    stated.
  - For S's coverage shortfall, either a redesigned light-tailed calibration law (option 2,
    with S kept as the robustness law) or a stated decision to accept a refused declaration.
- Budget the cycle that follows a refusal in section 8.

The diagnosis says that the coordinator chooses the route ("Open questions" below). Whichever
route is chosen, it is fixed now, which keeps 5.1's "No threshold, stage or exit changes after the
fresh pilot is read" true.

### 2. minor (1): the witness's mutation arm "must fail" the coverage rule, but the harness's controls are directional, and under that rule the witness has power 0.42

Locators: 5.3 `submodel_witness`; 4.2 M20; 5.6 `submodel_witness` bullet; `witness8.py`.

Evidence:

- `witness8.py` reads "fails" as "the 99% interval is not inside (0.92, 0.98)".
- Every calibration control in the harness passes only when its whole interval clears the band on
  a declared side. `COVERAGE_CONTROLS` needs "coverage interval wholly below the band floor", and
  `se_ratio_leaves_band` needs the SE-ratio interval wholly outside the band. The docstring states
  why: "a study too small to resolve the direction cannot pass it" (`property_verdicts.py:1195-1225`).
- If M20's arm is wired as a harness control, it needs a Clopper-Pearson upper end below 0.92. At
  0.910 (MC SE 0.006) that happens with probability 0.42 at R = 4,000, 0.62 at 8,000 and 0.70 at
  12,000 (`witness_directional.txt`). The SE-ratio form (0.945) never clears 0.93.
- The non-directional reading is defensible here only because the shipped arm must pass on the
  same draws. That pair shows the study resolves the band. The harness has no verdict of that kind
  today.

Remediation: declare the witness as a two-arm verdict: shipped arm inside (0.92, 0.98) and
mutation arm not inside. Name it as new verdict code with its own mutation test, and say why it
is not a `COVERAGE_CONTROLS` entry. Or keep a directional control and size it: no R up to 12,000
reaches 0.9.

### 3. minor (2): under the weighted submodel the q1 and q2 consistent cells are exact copies of q-correct cells, so q+h and q+r have no cell in which q stays wrong

Locators: 5.3 consistent list (q1, q2, q1+h1, q1+r1) and the paragraph "the q versions q1 and q2 …
are removed by the q tilt itself"; 7 (method-evidence pages).

Evidence:

- Both q1 and q2 shift logit q by a constant per arm. Within the q tilt's family
  logit q + δ·sign(Δû), the MLE of δ does not depend on the starting shift whenever Δû keeps one
  sign. So q̃ is identical to the q̃ fitted from the true q, on every draw and not only in the
  limit.
- The weighted pilots show it: q1 and q2 read the same row (+0.023, −0.079, −0.032; own/eff 1.007,
  0.983, 1.021). q1+h1 equals h1 to three decimals on every effect, and q1+r1 equals r1
  (`own8_S_static_c1.txt`, `c2.txt`).
- So four of the 22 S consistent cells (12 of the 105 rows, about 8,000 or more fits) re-test the
  truth, h1 and r1. In the weighted study, "robust to q+h" and "robust to q+r" have no cell whose
  q is still wrong after targeting. Only q3 alone does.
- The cells pass; they just do not test q. The evidence pages would still list them as q
  robustness.

Remediation: say this in 5.3 and on the evidence page, and give q+h and q+r a cell in which q stays
wrong: q3+h1 and q3+r1 (limit 0 by 2.4, chosen before any engine pilot). Re-point or keep q1+h1
and q1+r1 as stated duplicates. The family pass and the costs in 5.3 move by the rows added.

### 4. minor (3): S g2+b1, the only S must-fail cell for g+b and the case 5.1 uses to justify the R floor, is marginal at the engine pilot

Locators: 5.1 ("the static g2+b1 cell on law S predicts iie −0.41 and its pilot's one-sided 95%
lower bound is 0.39"); 5.3 S table and "What carries each failing pair".

Evidence:

- At R_p = 1,000 the cell stays must-fail only if |mean| ≥ 0.377 + 0.052 = 0.429.
- That chance is 0.27 at the prediction (0.41), 0.89 at the R = 400 script pilot (0.468) and 0.75
  predictively over that pilot (`g2b1_retention.txt`).
- No other g+b candidate on S comes close (largest other limit 0.126, `f8_S_static_w_cand.txt`).
  When the cell drops, S's g+b falls back to the exact-law pin, as 5.1 allows. The plan claims
  that g+b has a must-fail cell without saying it may not.

Remediation: state the retention chance in 5.3. State that if the cell is demoted, g+b is carried
on S by the pin and a reading, and in the study by S0 g2+b4 (prediction 1.21). Use a cell with
margin as 5.1's illustration of the R floor, or keep g2+b1 and note the chance.

### 5. minor (4): the PR 2 b-tilt rule is fixed but not well defined, and the PR 2 steps it feeds point at renumbered PR 1 steps

Locators: 2.3 (IPSI) "If any IPSI effect's TMLE coverage falls below the one-step's by more than
3 paired MC SE, the b tilt becomes per-block single-column weighted tilts as in step 4 (column
1{A = a}, weight the block's b column …)"; 8 PR 2 steps 3 and 4.

Evidence:

- **The column.** For the IPSI blocks the b column is nonzero in both arms: q̃/r, J̃_δ q̃/r and
  g̃δ/h · q̃/r (2.3 IPSI table). A single column 1{A = a}, for one a, leaves the other arm's rows
  out of the solved score, so P_n D ≠ 0. The column has to be 1, or one 1{A = a} column per arm,
  each weighted by the b column. All IPSI b columns are ≥ 0, so no sign column is needed.
- **The tables.** If the rule fires, every IPSI TMLE limit, prediction and kind in 5.4 was
  computed under the unweighted b tilt, as the static ones were before rev 8 (2.4's TMLE column
  moved by up to a factor of 4.5, h+b). The plan says only "with its own review". It does not say
  that 5.4 is recomputed, and the cells re-chosen by 5.1's rules, before the engine pilot.
- **The cross-references.** PR 2 step 4 says "the same steps as PR 1 steps 5 and 7". PR 1 step 5
  is now the static engine change. It also leaves open whether the IPSI calibration family (22
  rows) gets 5.1's two-stage screen (5.1 says "the static calibration family is screened"). The
  screen's pilots are not in 5.4's cost.

Remediation:

- Write the IPSI weighted b tilt as one column 1 (or one column per arm) weighted by the block's
  b column, with its score identity.
- Add that a firing rule recomputes 5.4's limits, predictions and kinds under that form before
  the engine pilot, by 5.1's rules.
- Make PR 2 step 4 name what it repeats (design-test recompute, engine pilot, classify, sizing),
  and say whether the IPSI calibration family is screened. If it is, add the cost.

### 6. minor (5): the static worst case leaves out the calibration screen's pilots, and the plan uses two per-fit rates

Locators: 5.3 Cost ("347,000 equivalents, or 145 CPU-hours. Budget: 150"); 5.1 (screen: "about
10,600 CPU-s"; follow-ups "about 2.0, 3.1, 1.0 and 2.8 CPU-hours").

Evidence:

- The worst case counts the fixed path's extended pilots (140,000 fits). It leaves out the screen
  that rev 8 folds into 5.1: the extended truth-cell pilot (16,000 fits) and up to four follow-ups
  (48,000 fits). Under major 1 the follow-ups are likely.
- At the plan's 1.5 s a fit, the screen adds 26.7 h: 411,000 equivalents, or 171 h, against a
  budget of 150.
- The screen's own figures imply 0.66 s a fit (10,600 CPU-s / 16,000). At that rate everything,
  the screen included, is about 76 h.
- The R_p = 1,000 engine pilot (about 51,000 fits) is outside the count too, as it was in rev 7.
  That was accepted then and is not re-opened here.

Remediation: use one measured rate for the central case, the worst case and the budget, and add
the screen's pilots to the worst case. Or state that pilots outside the fixed path are budgeted
separately, and give their figure.

### 7. minor (6): the diagnosis hypothesis that 5.3 gives for the static-1 b-cell flags is already answered, and the likelier cause is untested

Locators: 5.3, the paragraph after the consistent family ("With b wrong, consistency rests on
κ̂ … the diagnosis … tests whether the ridge spline's additive limit of h and r leaves a product
term there"); 5.3 learner paragraph ("the declared limits shift by at most 0.025 efficient SD").

Evidence:

- Design review static-2 (`hrlimit.py`) computed the b-wrong limits at the spline's additive
  limit of h and r: they move by at most 0.025 efficient SD (S b3), which the plan itself cites.
- The static-1 engine pilot read S b2 and b3 iie at −0.50 to −0.56 own SD, and S0 b2 and b3 nie
  at −0.74 to −0.91. That is twenty times the limit shift, so it is a finite-n effect. The
  diagnosis the plan names will return "no product term in the limit", with the answer known
  in advance.
- The likelier mechanism is untested. With b wrong, the b tilt carries the correction, and under
  the pooled submodel a few rows absorbed it (one row carries a median 13% of the b tilt's
  information, 2.3). That is the leverage the weighted submodel removes. No paired check of a b
  cell was run, so the plan cannot say whether the 17 b-cell readings of static-1 recur. Its "105
  rows declared" comes from pilots that hold h and r at the truth.

Remediation: replace the hypothesis with the static-2 result. Run the `remedy.py` paired harness
on S b2 and b3 and S0 b2 and b3 with the study learners (about 1 CPU-h for 400 draws a cell),
weighted against pooled. State the expected number of b rows to be read at the fresh pilot. This
is a prediction only: the rules of 5.1 stay as declared.

### Nits

1. 4.1 (the paragraph after the exact-law bullets) and open question 13 still name only static
   q+p as the static pair that no cell can detect. Rev 8 adds static g+q (5.3). The Lemma-1-u
   difference now also rests on the M19 pin alone.
2. 5.3: "1.39 to 1.91 in the r cells" takes 1.912 from r1+b2, a must-fail cell. The consistent r
   cells top out at 1.858 (g1+r1 iie). "The own SD of a g1 cell stays within a factor of 1.4"
   fails for g1+r1 (1.86), g1+q3 (1.59) and S0 g1+b4 (1.54). "The contract states the cost" gives
   no sentence and no generator, unlike the other contract lines.
3. 5.3: `root_n_rate` says "correct learners". The code (`mediation_static.py` docstring) and the
   next bullet both use the study's learners. The seed-stream list names `x5s-controls`, which
   draws nothing, and omits the pilot streams `x5s-pilot`, `x5s-extpilot` and `x5s-calpilot`.
4. 2.3: "no coverage gets worse by more than its MC SE". Sv iie's paired change is −0.0075 with a
   paired MC SE of 0.0043. Name the MC SE meant (the 400-draw absolute, about 0.011), or say "by
   less than 2 paired MC SE".

## Open questions

- For the coordinator (major 1): before the fresh pilot, choose the route for a confirmed
  calibration departure whose diagnosis finds no defect. The options are the guide's conservative
  reading for S0 and Sv, a light-tailed calibration law for S (`diagnosis.md` option 2), or the
  refusal kept with the cost of the next cycle budgeted. The diagnosis left this choice to the
  coordinator, and rev 8 did not record one. None of the options needs a decision from Eric
  unless the coordinator changes the shipped interval claim.

## Remediation (rev 8.1)

Plan is rev 8.1, merged with plans main at 133cc2df. New scripts and outputs in
`rows/X5/scripts/plan/`: `bcell8.py` (`bcell8.txt`), `n8000_8.py` (`n8000_8.txt`,
`s8000_state.json`), `ready_predict8.py` (`ready_predict8.txt`), `fittime8.py` (`fittime8.txt`),
`f8_S_static_w_q3hr.txt` and `own8_S_static_c4.txt`. `family8_static.py` changed and
`family8_static.txt` re-run. The scripts that fit the engine (`bcell8.py`, `n8000_8.py` through
`diag1-review/remedy.py`, `fittime8.py`) ran on a clean `git archive` export of cleverly-tmle
875a173. The shared checkout had uncommitted edits to `_mediation_targeting.py` in its working
tree, and they were not used. CPU: about 0.5 CPU-h for the b cells and 1.9 CPU-h for n = 8000.

The route for major 1 is the one `pilots/static-1/route.md` recommends, which the coordinator asked
for while the user decides; the earlier draft's route (spline h/r, S gated at n = 8000) is replaced.
The route-dependent text is listed in plan open question 14: the calibration paragraphs of 5.1,
the learner and calibration bullets and cost of 5.3, the calibration sentence and cost of 5.4, the
first bullet of 5.6, the docs line of 7, 8 PR 1 steps 5 and 7, and results item 5 of the header.

| finding | decision | change and reason |
| --- | --- | --- |
| Major 1 | adopted (route of `route.md`) | **Route, declared in 5.1 before the fresh pilot.** <br>• The 27 calibration rows gate at n = 2000 on all four laws with correctly specified h and r (logistic regression on the true logit), the CDE study's `correctly_specified` convention, argued as in `route.md`: estimated like g, q and b, and needed because [1] Theorem 3 calibrates the Wald interval under consistent nuisances, while the spline class excludes the truth and its IC-based SE is not consistent (SE/eff 0.94 on S at n = 2000 and 8000, against 0.99). <br>• R = 8,000, declared prospectively. <br>• The screen keeps its stages, but refuses only a row confirmed wholly in the run's defect-suspect region (SE ratio below 0.952 or above 1.07, coverage below 0.926). Other confirmed departures are diagnosed and go to the run. <br>• The conservative reading is kept for every gated row, with designed chances at R = 8,000. <br>• The spline arm (first 4,000 draws, all 27 rows) and law S at n = 8000 are readings, with the limitation that the IC-based SE is not consistent when the h/r class excludes the truth. The heavy-tail under-coverage claim is withdrawn. <br>• IPSI follows the same route. <br>**Prediction** (`route_predict.py`, re-run identically as `rerun_route_predict.txt`): <br>• `ready()` passes with 1.000. <br>• The run ends with no defect suspect with 0.92 to 0.93 (readings as truth), and 1.000 shrunk to nominal or halfway. <br>• The earlier route gives 0.000, 0.29 to 0.37 and 0.09 to 0.13 on the same states. <br>**Costs:** static 194,500 equivalents (50 CPU-h), worst case 119, budget 150. IPSI 155 central and 269 worst case, budget 280. The refusal cycle is 31 CPU-h. <br>**Open question 14** is answered with this route, and names route C as the fallback. The earlier `n8000_8.txt` and `calib_correct_hr.txt` checks support it. |
| Minor 1 | adopted (two-arm verdict) | `submodel_witness` is declared as a two-arm verdict in 5.3, 4.2 M20 and 5.6. The shipped arm's 99% iie coverage interval must lie inside (0.92, 0.98), and the mutation arm's must not, with the mutation arm's coverage below the shipped arm's. It is new harness code with unit tests: the same arm twice fails, a mutation arm above the shipped arm fails, and a shipped arm outside the band fails. Pass is at least 0.996 at R = 4,000. 5.3 says why it is not a `COVERAGE_CONTROLS` entry (directional power 0.42 / 0.62 / 0.70 at 4,000 / 8,000 / 12,000). |
| Minor 2 | adopted | 5.3 states that q1 and q2 are absorbed exactly on every draw. q1, q2, q1+h1 and q1+r1 stay declared as stated duplicates, on the contract and the evidence page (7). q3+h1 and q3+r1 are added: limit 0.00 (`f8_S_static_w_q3hr.txt`), R = 400 pilots within 0.06 (`own8_S_static_c4.txt`). The family has 37 cells and 111 rows and still passes 0.996 at R = 2,000 (`family8_static.txt`). Costs move by 4,000 fits. |
| Minor 3 | adopted (keep g2+b1, note the chance) | 5.1 and 5.3 state the retention chance: 0.27 at the prediction, 0.89 at the pilot, 0.75 predictively. If the cell is demoted, g+b on S falls to the pin and a reading, and in the study to S0 g2+b4 (prediction 1.21). The R floor is the threshold rule at the declared R and stays 2,000 either way. |
| Minor 4 | adopted | The 2.3 IPSI b-tilt rule now uses column 1 with weight H_b,k ≥ 0, one per block, so the score identity holds. A firing rule recomputes 2.5 and 5.4 and re-chooses the cells before the engine pilot. 8 PR 2 step 3 says so, and step 4 names what it repeats. The IPSI calibration family follows the static route of 5.1 alike, including the screen with Bonferroni over 22. Its cost is added: 223,300 equivalents central and 387,700 worst case (269 CPU-h). The budget moves to 280 CPU-h. |
| Minor 5 | adopted | One measured rate, 0.92 CPU-s an n = 2000 fit: the largest per-fit rate static-1 measured. An n = 8000 fit counts as 4 (measured 2.9, `fittime8.txt`). 5.3 central is 194,500 equivalents, 50 CPU-h, now including the screen's stage 1 and the spline readings arm. The worst case is 464,500, 119 CPU-h, now including the screen's follow-ups, against a budget of 150. 5.1's screen costs are restated at the same rate. The engine pilot (about 58,000 fits, 15 CPU-h) and one refusal cycle (31 CPU-h) are stated in 5.3 and 8. |
| Minor 6 | adopted | 5.3 replaces the hypothesis with the static-2 result: limits move ≤ 0.025 SD, so the readings are finite-n. It records the paired check on static-1's own first 400 draws (`bcell8.txt`). From pooled to weighted: S b2/b3 iie −0.62 → −0.55 and −0.57 → −0.53, ide +0.34 → +0.31 and +0.32 → +0.30. S0 b2/b3 nie −0.98 → −0.37 and −0.80 → −0.36, nde +0.48 → +0.15 and +0.37 → +0.14. Expected at the fresh pilot: six rows read by b_u, and S0 nde near b_u 0.23 as likely drivers. The rules are unchanged. |
| Nit 1 | adopted | 4.1 and open question 13 name static g+q as well as q+p, and say that the Lemma-1-u contrast rests on the M19 pin alone. |
| Nit 2 | adopted | The r-cell range is the consistent cells' 1.39 to 1.90 (q3+r1, and g1+r1 1.86). The factor-1.4 sentence is restricted to g1 alone (1.14 to 1.36), and the second-nuisance cases are given. The cost sentence is written out, generated from the run's readings, with a unit test. |
| Nit 3 | adopted | `root_n_rate` says "the study's learners". The seed-stream list drops `x5s-controls` and names the pilot streams (`x5s-pilot`, `x5s-extpilot`, `x5s-calpilot`, with `-fit`). Rev 8.1's route gates nothing at n = 8000, so it has no n = 8000 calibration or pilot stream (corrected in rev 8.2, review 9 nit 3). |
| Nit 4 | adopted | 2.3 says "by more than 2 paired MC SE (largest fall Sv iie −0.0075, paired MC SE 0.0043)". |
