# X5 plan review 5 (rev 5)

**Verdict: amend then implement.**

Plan read: `rows/X5/plan.md` rev 5 at plans commit `924d3411`, through the review-4 remediation
table and `git diff bc74082b 924d3411 -- rows/X5/plan.md`. Code read at cleverly-tmle `305c37ce`
(`tests/studies/evidence/registry.py`, `red_cells.py`, `failures.py`, `property_failures.py`,
`property_verdicts.py`, `tests/unit/test_red_cell_ledger.py`, `src/cleverly/fluctuation/iterative.py`,
`src/cleverly/fluctuation/mechanism.py`).

Counts: blocker 0, major 1, minor 4, nit 3.

Every review-4 finding is addressed, and the numbers re-run as stated. `family5.py`,
`family5_static.py` and `engine_diag.py` reproduce their committed outputs byte for byte, and so
do the 0.964, 0.982 and 0.989 family passes, the 134,500 equivalents and 93 CPU-hours, the
inner-cap counts and the replays in `rerun_r4_*`. The major finding concerns the new collapse
rule. 5.1 and the remediation table say the IPSI family has no feasible R without it. That is
not so: the plan's own b_u ≥ 0.25 rule already reads S h1+r1 ie[2], the one row that made the
family infeasible, and the family then passes with 0.957 at R = 4,400. So the collapse rule does
not restore feasibility. What it does is cut R from 4,400 to 2,000 by turning 16 more rows into
readings. Its 0.5 threshold falls where it decides the cost, and in the static family it buys
nothing. The minor findings are these:

- A red rung of the new reporting study needs a red-cell owner, and the plan does not plan one.
- The pilots hide a singular-Hessian code that fires on every p1 fit.
- The S0 p1 refusal is described by its symptom, not its cause.
- The refusal path has no upper limit.

## Scratch scripts

The scripts are in `rows/X5/scripts/review5/`. Run them from that folder with
`/home/user/cleverly-tmle/.venv/bin/python` and `OMP_NUM_THREADS=1`. They import the plan's
scripts from `../plan/`. Their outputs are kept beside them.

- `r5_declared.py` (`r5_declared.txt`): `family5.py`'s reading on the engine-solver pilots
  (`own6_S_ipsi.txt`, `own6_S0_ipsi.txt`). For each cell that has a collapsed row it gives the
  declared rows left and their largest b_u. It gives the family pass at R = 2,000 and the
  smallest R that reaches 0.95 for collapse thresholds of 0.3 to 0.6. It also gives the family
  R with no collapse rule, where only the plan's b_u ≥ 0.25 rule reads a row.
- `r5_static_all.py` (`r5_static_all.txt`): the static family pass at R = 2,000, with the
  collapse rule and with every row declared.
- `r5_singular.py <law> <cell> [R] [seed]` (`r5_singular_S_p1.txt`), run with `POP_TILT=engine`:
  for each engine inner solve that returns a failure code, it logs the tilt's column count, the
  code, the Hessian condition and each column's RMS.
- `r5_nan148.py [passes]` (`r5_nan148.txt`), run with `POP_TILT=engine`: replays S0 p1 replicate
  148 (seed 21). For the g tilt of each pass it prints the logit-g range, the rows at 0 or 1, the
  score and the failure code. It then repeats the replay with the g-tilt offset clipped at
  `_LOGIT_GUARD`, as `solve_mechanism` clips it.

## Re-checked numbers (no finding)

| item | command | output | verdict |
| --- | --- | --- | --- |
| IPSI family sizing | `family5.py` (both inputs) | identical to `family5_ipsi.txt` and `family5_ipsi_engine.txt`: 162 rows, 13 collapsed, 149 declared, two predictive rows (S h1+r1 de[2] +0.104, S0 b2+p2 ie[2] −0.097); 0.9640 at R = 2,000, 0.9820 with no refusals, 0.8600 at the bound 0.01 | reproduced |
| static family sizing | `family5_static.py` | 105 rows, 4 collapsed (iie of h1, g1+h1, q1+h1, h1+r1, own/eff 0.447 to 0.473); 0.9889 at R = 2,000, 0.9975 with no refusals | reproduced |
| every affected cell keeps a declared row | `r5_declared.py` | the S IPSI cells h1, q1+h1 and h1+p1 keep 4 of 6 rows, and h1+r1 keeps 3 (te[0.5], de[2], te[2]; b_u 0.185); the S0 cells h1 and h1+p1 keep 4 (b_u ≤ 0.153); no cell is left with none; the static cells keep ide and ite | right |
| what the collapse rule leaves gated | `own6_S_ipsi.txt` | te stays declared in every h cell (own/eff 0.87 to 1.01), and de stays declared except h1+r1 de[0.5]; te = de + ie, so an ie defect still moves a declared te row | no collapsed row is a must-fail or truth row; must-fail rows are not collapsed (static h2+b3 iie own/eff 0.987, S0 0.965) |
| failure leg | `failures.py` docstring, `property_failures.py:955-964` | fills at each split between the surviving minimum and maximum, with the margin's scale held at the complete case; the Student endpoint uses the filled spread | the script's shift of k × 3.5 / R, with k = ceil(0.003 R) on every row, is conservative: the measured share is at most 0.001, and only cells that refuse a fit carry a leg. The wider filled spread adds about 0.001 own SD at k = 6 |
| inner cap and failure codes | `engine_diag.py own6_*.txt` | identical to `engine_diag.txt`: 1,546,662 solves, at most 9 steps, none at 50, no line search exhausted, 11,730 non-finite steps, all in the two refused fits ((2,000 − 18) × 3 = 5,946 for p1) | reproduced. See minor 3 for the code it does not total |
| stall replays | `stall_nan_S0_p1.txt`, `r5_nan148.py` | replicate 148: non-finite g tilt at pass 18; replicate 958 converges in 1,170 passes | the counts are reproduced. See minor 4 for the cause |
| g+p mechanism | `rerun_r4_gap_basis_n2000.txt`, `rerun_r4_gap_xfit_n2000.txt` | te[2] fit +0.317, basis +0.065, oracle +0.066; cross-fitted +0.376 | matches 5.4 |
| relative rule at n = 500 | `rerun_r4_relrule_n500.txt` | 16/93/318 and 22/196/978 | matches 2.3 |
| g_slow coverage probabilities | `r4_coverage.txt` | bias 0.18: 0.9971, 0.9544, 0.5178 at SE ratio 0.95, 0.93, 0.90; bias 0.23: 0.9883, 0.8842, 0.3280 | matches 5.4 |
| capture script (review-4 nit 1) | `g1b1_engine_solver.py` | runs; engine score 5.55e-17 at 50 and 2,000 steps | resolved |
| cost | arithmetic | 45 cells × 2,000 = 90,000; 8,000 + 90,000 + 8,000 + 4,000 + 20,500 + 2,000 + 2,000 = 134,500 × 2.5 s = 93.4 h | right at R = 2,000 (but see major 1) |
| reporting policy | `registry.py:277-280` | `"reporting"` publishes red verdicts and still enforces schema, provenance, convergence and replication accounting | the study form is right. See minor 5 for the ledger |
| `max_iter` witness | 4.1 | a draw that needs more than 20 passes, converging under `Targeting()` and refusing at `max_iter=5` | a nonzero witness of both the resolution and the explicit cap; resolved |

## Review-4 findings

| finding | status | evidence |
| --- | --- | --- |
| 1 (major) IPSI family sized at a point mean | resolved in the sizing, with a new problem | rows more than 3 MC SE from zero are now read predictively, and a row with b_u ≥ 0.25 becomes a reading whether or not it is flagged, so the two branches agree. The added collapse rule rests on a feasibility claim that is false (major 1) |
| 2 (minor) g+p mechanism | resolved | the 2.5 and 5.4 text and the re-runs above |
| 3 (minor) g_slow gate has no harness form | resolved, with a gap | it is now a separate `reporting` study with its own family and no slope row; probabilities are stated at SE ratio 0.95, 0.93 and 0.90. The red-cell ledger needs an owner for a red rung (minor 5) |
| 4 (minor) witness, per-cell bound, stall outcome | resolved in part | the witness and the per-cell bound with its imputation leg are in. The stall outcome has no upper limit (minor 2), and the one stall is explained by its symptom (minor 4) |
| 5 (minor) inner cap and non-finite steps unrecorded | resolved in part | the steps, the cap and the non-finite steps are now recorded, but the singular-Hessian code is left out of the totals (minor 3) |
| nits 1-4 | resolved | `g1b1_engine_solver.py` runs; appendix A separates the solvers; 2.3 gives the measured reason; `ownsd.py` reports fits at the cap and fits with ≥ 500 passes separately |

## New findings

### 1. major: the collapse rule is justified by a feasibility claim that the plan's own b_u rule contradicts

Locators: 5.1 (the paragraph "The consistent cells of a study form one family ... A row is a
declared row of the family unless its own SD has collapsed", and lines 827-829, "Read with every
row declared ... Both families therefore run at R = 2,000"), 5.3 consistent paragraph, 5.4
consistent paragraph (line 1134), 5.4 cost, and the review-4 remediation table row 1 ("That alone
gives no R with a family pass of 0.95 (0.90 at 13,200)").

Evidence:

- The remediation table says the predictive reading plus the b_u ≥ 0.25 rule "alone gives no R
  with a family pass of 0.95 (0.90 at 13,200)". The 0.90 figure is review 4's reading with
  every row declared. Under the b_u rule, S h1+r1 ie[2] (b_u 0.266) is read and not declared.
  It is the only one of the 162 rows with b_u ≥ 0.25 (`r5_declared.txt`), and the other 161
  rows give:

  ```
  R=2000: family P 0.7796    R=3600: 0.9357
  R=2800: 0.8858             R=4000: 0.9494
  R=3200: 0.9158             R=4400: 0.9565
  ```

  So the family is feasible at R = 4,400 with one row read, at the rev-4 cost of 154,800
  robustness fits (199,300 equivalents, 138 CPU-hours). The collapse rule is not needed for
  feasibility. Its effect is to bring R from 4,400 to 2,000 by reading 12 more IPSI rows and 4
  static rows.
- The 0.5 threshold falls where it decides the cost. Its stated basis is "the 0.25 own-SD margin
  then tests a bias below 0.125 efficient SD". No resolution in efficient SD is declared that
  would make 0.125 the line, and the h1+b2 precedent it cites is a collapse of 0.04 to 0.10.
  Moved to 0.4, the threshold keeps S0 h1 ie[2] and S0 h1+p1 ie[2] (own/eff 0.425 and 0.427,
  means −0.102 and −0.115) and S h1+r1 de[0.5] (0.486) declared. The family then needs
  R = 2,800 (0.956), against 0.905 at 2,000. Rows at 0.486 are read while S h1 de[0.5] at 0.506,
  q1+h1 de[0.5] at 0.515 and h1+p1 de[0.5] at 0.507 stay declared, so the cut runs through one
  cluster of rows.
- In the static family the rule buys nothing: 0.9889 with the four iie rows read and 0.9887 with
  them declared (`r5_static_all.txt`). Yet those four rows are the study's only gated
  finite-sample evidence for the h-robustness of iie, which 5.1 now rests on "the exact-law pins
  ... and these readings".
- `guide/studies.md` (Red cells, "Never game") rules out any change whose effect is to make a
  test easier to pass, including relabelling cells. A rule fixed in advance on a scientific ground
  is not gaming. But a threshold whose value is justified only by the cost it saves, and whose
  stated basis is a false feasibility claim, cannot be told apart from gaming. The rows involved
  are small in efficient SD (at most 0.063), so the risk is a gate that is weaker than it looks,
  not a hidden defect. A collapsed ie defect still moves te, which stays declared.

Remediation: correct the feasibility statement in 5.1, 5.4 and the remediation record. Then
choose one of the following, with its numbers:

- Keep the b_u rule alone and run the IPSI consistent family at R = 4,400 (138 CPU-hours,
  budget about 180).
- Keep a collapse rule, but anchor its threshold to a criterion stated without reference to
  the family pass. Show the R it implies beside the R = 4,400 alternative. Do not apply it where
  it changes no sizing (the static iie rows), or say why those rows should be readings anyway.

If the 45 CPU-hours are the real reason, put the trade in front of Eric as a cost decision. Do not
present it as a statistical necessity.

### 2. minor: the refusal path has no upper limit, and the family probability leaves out the bound being exceeded

Locators: 2.3 ("A cell whose refused share exceeds 0.005 has its refused fits replayed at a larger
cap ... Fits that do not are counted as refusals under the bound, and their stall is diagnosed; the
cap is not raised for them"), 5.1 (the failure leg, "k is the refused count at the measured refused
share").

Evidence: rev 4 required a refused share of at most 0.005 in every cell of the engine pilot. Rev 5
removed that requirement and put a replay in its place. A cell whose fits do not converge at a
larger cap now goes to the run at any measured share. The harness reddens a cell once its
failures exceed floor(0.01 R) = 20 at R = 2,000 (`failures.py:147-160`). The family probability
of 5.1 takes k = ceil(share × R) as fixed and leaves out that event. At a share of 0.003 the
omission is negligible (P(Bin(2000, 0.003) > 20) < 1e-6). At 0.005 it is about 0.002, and at
0.008 about 0.13. The design test re-sizes "by the same rule", so it would declare such a cell
without seeing that risk. The plan's pilots refuse at most 0.001 per cell, so nothing moves now.
Also, "fits that converge there raise the cap" does not say what is raised. The engine's
resolution of the default is a constant, so raising it changes the engine for every user, while
an explicit `max_iter` in the study changes only the study.

Remediation: include P(failures > floor(0.01 R)) in each cell's factor of the family probability.
Keep a declaration limit on the refused share after the replay (0.005, say). A cell above it is
diagnosed and fixed or redesigned, not declared. Say whether a raised cap changes the engine's
resolved default or the study's explicit `max_iter`.

### 3. minor: the engine-solver pilots report a singular Hessian on every p1 fit, which the plan omits and no test of step 9 covers

Locators: 2.3 ("The engine-solver pilots also record each inner solve ... no line search is
exhausted. Non-finite steps occur only in the two refused fits"), 2.3 static step 9 (rank-revealed
basis), 4.1 `test_mediation_targeting.py` (the rank-revealed test on the iie-null H_Z columns),
`engine_diag.py`.

Evidence:

- `own6_S_ipsi.txt` and `own6_S0_ipsi.txt` print "singular-Hessian notes 1000" for S p1, h1+p1,
  r1+p1 and b1+p1, and 1,013, 1,013 and 1,000 for S0 p1, h1+p1 and b4+p1. That is one note per
  fit, and more in the two cells with a refused fit. `engine_diag.py` does not total this code,
  and the plan does not mention it.
- `r5_singular_S_p1.txt` shows the note comes from the 5-column g tilt of the first pass. With
  intercept-only pseudo-regressions, ū(1, W) = ū(0, W), so q1 and both δ q1 / D² columns are
  identically zero (column RMS `[0.0, 0.0, 0.15, 0.0, 0.15]`, condition number inf). The solve
  still converges, because `_solve_step` falls back to `pinv`.
- In the shipped g-tilt path, `solve_mechanism` copies `detail.failure` into the result's
  `failure` even when the solve converged (`mechanism.py:471-476`). The pilots therefore do not
  exercise step 9's rank-revealed basis on the g tilt. If the engine routes the g tilt through
  `solve_mechanism` without that basis, every p1 fit carries a `singular_hessian` failure, and
  six consistent cells could refuse every fit. The 4.1 test of step 9 covers only the iie-null
  H_Z columns.

Remediation: say in 2.3 that the p1 g tilt has three exactly zero columns, and that the pilots
solved it through the solver's `pinv` fallback, not the rank-revealed basis. Make step 9 name the
g tilt. Add a p1 draw to the rank-revealed unit test of 4.1, asserting that the g tilt converges
with no failure code, as a nonzero witness for a basis that drops zero columns. Have the design
test total `singular_hessian` with the other codes.

### 4. minor: the S0 p1 stall is explained by its symptom; the cause is a drift of g across passes, and the engine's offsets differ

Locators: 2.3 ("The one refused fit of S0 p1 (replicate 148) and of S0 h1+p1 is a g tilt with a
non-finite Newton step, at pass 18 for p1 ... the engine refuses it at that step"), 2.3 Bounds
("Offsets pass through `shrink_probabilities` ... with `submodel_alpha`").

Evidence: `r5_nan148.txt` replays replicate 148. Every per-pass g score is below 1e-13 through
pass 17. Meanwhile the largest logit g climbs from 1.59 at pass 0 to 13.1 at pass 14 and 17.0 at
pass 17. At pass 18 sixteen rows reach g = 1 and the step is non-finite. So the fit is a
cumulative runaway of the iterated g tilt, which resembles separation, and not a failure of one
inner solve. The pilot passes `lg(G)` to `_newton_logistic` unclipped. The engine shrinks offsets
with `submodel_alpha` (Bounds), and `solve_mechanism` clips g at `_LOGIT_GUARD = 1e-12`. Clipping
only the g-tilt offset at that guard still fails at pass 18 in the replay. That shows the
non-finite value enters through the script's own unclipped update. How the engine ends this
draw, whether by `nonfinite_step`, `bounds_pinned` or the 2,000-pass cap, has not been tested.
It is a refusal either way, so the refused counts stand. But "the engine refuses it at that step"
is not shown, and review 4 asked for the stall to be diagnosed.

Remediation: describe the stall as a drift of g toward 1 across passes, with logit g at 17 by pass
17, and give the cause in the p1 configuration (only the δ q2 / D² columns tilt g). Say that the
failure code the engine reports for it is read by the design test, not predicted here.

### 5. minor: a red slow-g rung needs a red-cell owner, which the plan does not provide

Locators: 5.4 g_slow ("A reporting study publishes red verdicts and never gates publication on
them, so a red rung blocks nothing"), 5.6 (the g_slow bullet), 8 PR 2 step 3.

Evidence: `tests/unit/test_red_cell_ledger.py:97-98` asserts that
`red_cells.findings(rows, OWNERS, ...)` is empty. `findings` reports "is red and has no owner"
for every red property row of any study, reporting studies included (`red_cells.py:1488`). It
also reports an owner declared for a row that is not red (1489), so an owner cannot be declared
ahead of the run. The owner must also be an id in the roadmap's Red-cell owners table
(1491-1495). A red rung therefore fails the fast suite until `OWNERS` and the roadmap gain a
row. `guide/studies.md` (Red cells) adds that a red row other than a calibration finite-sample
red is a defect suspect, and is diagnosed before it becomes an owner row. 5.6 says neither.

Remediation: in 5.6, say that a red rung is diagnosed first, and if no defect is found it is
owned in `red_cells.OWNERS` by a named roadmap id, for example the X5 remainder row that PR 2
step 5 rewrites, added in the PR that registers the result. In 8 PR 2, list the ledger page and
`OWNERS` among the files that a red result touches.

### Nits

1. 5.6 line 1230 ("A consistent row whose b_u reaches 0.25 at the engine pilot, flagged or not,
   becomes a reading before declaration") drops the diagnosis that 5.1 requires before a flagged
   row moves ("A flagged row is diagnosed against the remainder before declaration"). Add
   "after the diagnosis of 5.1", so that an unflagged row with b_u ≥ 0.25 is not read without
   one.
2. The slow-g claim rule ("predicted pass at R = 2,000, from those measurements, is at least
   0.99") does not say whether the prediction is plug-in or predictive. At R_p = 1,000 the SE
   ratio's 99% interval is about ±0.06, and the pass probability falls from 0.997 to 0.52
   between SE ratio 0.95 and 0.90. A plug-in reading repeats review 4's major 1 in miniature.
   The study is reporting, so only the contract sentence is at stake. Say predictive, or say
   that the risk is accepted.
3. Appendix A's script list says `engine_diag.py` reports "inner steps and failure codes".
   It totals three of the four codes that `ownsd.py` prints (see minor 3).

## Open questions

None new. If major 1 is settled by cost rather than by a statistical criterion, the trade between
R = 4,400 and the collapse rule is a decision for Eric.

## Remediation (rev 6)

The plan is now rev 6. Scripts and outputs are in `rows/X5/scripts/plan/`. New this step:
`family6.py` with `family6_ipsi.txt` (the IPSI family under the b_u rule alone, with the
failure leg and the per-cell allowance factor), `family6_static.py` with `family6_static.txt`,
and `rerun_r5_nan148.txt` (review 5's `r5_nan148.py` re-run for 25 passes). `engine_diag.py`
was extended, and `engine_diag.txt` re-generated, so that it totals every failure code.

| finding | decision | change and reason |
| --- | --- | --- |
| Major 1 | adopted | The own/eff < 0.5 collapse rule is removed from both families. The b_u ≥ 0.25 rule stands alone. Re-run: one IPSI row reaches it, S h1+r1 ie[2] (−0.185 ± 0.032, b_u 0.266), which is now diagnosed per 5.6 and then read. The other 161 rows give a family pass of 0.78 at R = 2,000, 0.949 at 4,000 and 0.957 at 4,400, counting the refusal leg and the allowance factor, so the consistent family runs at R = 4,400 (5.1, 5.4). At the 0.005 declaration limit on the refused share it would need 5,600. The "no feasible R / 0.90 at 13,200" claim is gone from the plan. The static family declares all 105 rows, giving 0.989 at 2,000, and keeps its h-cell iie rows as gated evidence (5.3). The R = 400 static pilots are too small to apply the b_u rule, and 5.1 says so. Cost, recomputed: 154,800 robustness fits, 199,300 fit equivalents, 138 CPU-hours, budget 180 (5.4). |
| Minor 2 | adopted | 2.3 restores a declaration limit of 0.005 on the refused share. The family probability now multiplies in P(Binomial(R, 0.003) ≤ floor(0.01 R)) for each of the 27 cells; this factor is ≥ 0.999999 at R ≥ 2,800 (`family6_ipsi.txt`). "Raise the cap" means an explicit `Targeting(max_iter=N)` in the study's declaration. The engine default stays 2,000 (methods.py:2283 precedent). A share still above the limit at the larger cap is diagnosed and then fixed or redesigned. |
| Minor 3 | adopted | `engine_diag.txt` now totals all four codes: 1,546,662 inner solves, 11,730 non-finite steps and 7,026 singular-Hessian codes (one per fit in the p1 cells, plus 13), each solved through the pinv fallback, with 0 at the cap and 0 line searches exhausted. 2.3 step 9 says that under p1 the q1 and δq1/D² g-tilt columns are exactly zero at the first pass, so the rank-revealed basis drops them. 4.1 adds a unit test on a fixed S p1 draw: the g tilt converges with no failure code. 3.4 notes that `solve_mechanism` copies `detail.failure` on a converged solve (mechanism.py:471-476). The targeting loop refuses only a non-converged solve or a non-finite step, never a `singular_hessian` code from a converged solve. |
| Minor 4 | adopted | 2.3 describes replicate 148 as a drift of g across passes: its logit goes from 1.59 to 13.1 at pass 14 and to 17.0 at pass 17, and by pass 18 sixteen rows sit at 1 (re-run: `rerun_r5_nan148.txt`). Clipping the g offset at the engine's 1e-12 guard still fails. The plan states that the engine's refusal of this replicate is expected but unverified until the engine pilot, and that the design test reads its code rather than predicting it. Replicate 958 converges in 1,170 passes. The S0 h1+p1 refused fit was not replayed, and the plan claims nothing about it. |
| Minor 5 | adopted | 5.6 states the red-rung procedure for `mediation-incremental-slow-g`: diagnose first. If no defect is found, the rung stays red under the reporting policy and gains an owner in `red_cells.CLAIMS` naming the X5 remainder roadmap id. That id goes into the roadmap's Red-cell owners table, and the ledger page `docs/technical-reference/method-evidence/red-cells.md` is updated, all in the PR that registers the result, so that `test_red_cell_ledger.py` passes. 8 PR 2 step 3 lists these files. |
| Nit 1 | adopted | 5.6's b_u bullet now reads that a row whose b_u reaches 0.25 is diagnosed per 5.1, then read. |
| Nit 2 | adopted | The slow-g claim rule is predictive, over the pilot's sampling distribution of the SE ratio and bias, not a plug-in. |
| Nit 3 | adopted | Appendix A lists all four codes that `engine_diag.py` totals. |

Open question: none. The coordinator settled major 1 on the statistical criterion (R = 4,400),
so no cost trade-off goes to the user.
