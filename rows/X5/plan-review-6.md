# X5 plan review 6 (rev 6)

**Verdict: amend then implement.**

Plan read: `rows/X5/plan.md` rev 6 at plans commit `bdd1e844`, through the review-5 remediation
table and `git diff 39dab7b1 bdd1e844 -- rows/X5/plan.md`. Code read at cleverly-tmle `305c37ce`
(`src/cleverly/fluctuation/mechanism.py`, `src/cleverly/fluctuation/iterative.py`,
`src/cleverly/estimators/targeting.py` (the shipped IPSI loop), `tests/studies/evidence/failures.py`,
`registry.py`, `red_cells.py`, `tests/unit/test_red_cell_ledger.py`, `docs/roadmap.md` "Red-cell
owners").

Counts: blocker 0, major 1, minor 2, nit 3.

Every review-5 finding is addressed. `family6.py`, `family6_static.py` and `engine_diag.py`
reproduce their committed outputs byte for byte. `family6.py` at a share of 0.005 gives the stated
5,600. The cost arithmetic and the red-cell anchors are right. The major finding is new with rev 6.
With the b_u ≥ 0.25 rule as the only reading rule, the design test's re-sizing has a cliff. A row
whose engine-pilot b_u lands just below 0.25 stays declared and is read predictively. The family
then needs R = 8,000 to 22,000, and the plan gives no ceiling and no path for that case. The row
that sits on the cliff is S h1+r1 ie[2], the row the rule reads today. The minor findings are these:

- The 7,026 singular-Hessian codes are not all first-pass zero columns. Twenty-six of them are
  near-collinear pass-1 g tilts in converged fits. The tolerance of the step-9 basis decides
  whether those keep the code or leave a score residual above 1e-10.
- The share parameter of the 5.1 sizing rule is a fixed 0.003. The text calls it the largest
  measured share, and it points to a 2.3 number that 2.3 no longer gives.

## Scratch scripts

The scripts are in `rows/X5/scripts/review6/`. Run them from that folder with
`/home/user/cleverly-tmle/.venv/bin/python` and `OMP_NUM_THREADS=1`, and set `POP_TILT=engine` for
the replays. They import the plan's scripts from `../plan/`. Their outputs are kept beside them.

- `r6_threshold.py` (`r6_threshold.txt`): `family6.py`'s family, with S h1+r1 ie[2] set to
  |mean| = b for b from 0.13 to 0.185. The row is declared and read predictively when b_u < 0.25.
  For each b the script gives the smallest R with a family pass of 0.95, and the IPSI study's
  CPU-hours at that R.
- `r6_sing148.py [passes] [replicate]`: every `singular_hessian` solve of one S0 p1 replicate,
  with its pass, its position and its column RMS.
- `r6_sing_all.py <cell> [R]` (`r6_sing_S0_p1.txt`, `r6_sing_S0_h1p1.txt`): for each fit of an S0
  cell (seed 21, R = 1,000, a cap of 2,000), the count of `singular_hessian` codes. Every fit with a
  count other than one is listed with the pass of each code.
- `r6_pass1_cond.py [R]` (`r6_pass1_cond_S0_p1.txt`): for S0 p1, the singular values of the pass-1
  g-tilt columns and that solve's Hessian condition, over 1,000 fits.
- `r6_drop37.py` (`r6_drop37.txt`): S0 p1 replicate 37's pass-1 g tilt, solved on the full columns
  and on SVD bases at relative tolerances of 1e-10 to 1e-5. For each basis it gives the code and
  the largest score on the original columns.
- `r6_nan148_rerun25.txt`: review 5's `r5_nan148.py 25`, re-run in full.

## Re-checked numbers (no finding)

| item | command | output | verdict |
| --- | --- | --- | --- |
| IPSI family under the b_u rule alone | `family6.py own6_S_ipsi.txt own6_S0_ipsi.txt` | identical to `family6_ipsi.txt`: 27 cells, 162 rows, one read (S h1+r1 ie[2], −0.185); 0.7795 at 2,000, 0.9494 at 4,000, 0.9565 at 4,400 | reproduced |
| refused share at the 0.005 limit | `family6.py ... 0.005` | first R ≥ 0.95 is 5,600 (0.9556) | matches 5.1 |
| allowance factor | `family6_ipsi.txt` | binomial factor 0.999963 at 2,000, 0.999999 at 2,800, 1.000000 from 3,200 | matches the remediation table |
| static family | `family6_static.py` | identical to `family6_static.txt`: 105 rows declared, 0.9886 at 2,000; at R_p = 400 the b_u rule would read S h2 iie (b_u 0.257) | matches 5.1 and 5.3; the plan's deferral to the R_p = 1,000 engine pilot is stated |
| failure codes | `engine_diag.py own6_*` | identical to `engine_diag.txt`: 1,546,662 solves, 11,730 non-finite, 7,026 singular Hessian, 0 at the cap, 0 line searches exhausted | reproduced (see finding 2 for the attribution) |
| cost | arithmetic | 27 × 4,400 + 18 × 2,000 = 154,800; + 8,000 + 8,000 + 4,000 + 20,500 + 2,000 + 2,000 = 199,300 × 2.5 s = 138.4 h | right; at 5,600 it would be 231,700 equivalents, 161 h, inside the 180 budget |
| `solve_mechanism` failure copy | `mechanism.py:471-476`, `iterative.py:162-176` | `detail.failure` is copied whatever `converged` says, and `NewtonDetail.observe` sets `singular_hessian` at a condition above 1e12 on any iteration, and keeps it | 3.4 describes it correctly. The shipped IPSI loop (`targeting.py:1141`) does report the last mechanism failure as the fit's failure, so the plan's rule "never refuse on `singular_hessian` from a converged solve" is a new rule for the new loop, as the plan says it is |
| p1 unit test (4.1) | `r5_singular_S_p1.txt`, `r6_sing148.py` | the S p1 first-pass g tilt has columns 0, 1 and 3 exactly zero and cond inf; S p1 has exactly one code per fit | the witness is sound on S |
| replicate 148 | `r6_sing148.py 2000`, `r6_nan148_rerun25.txt` | one `singular_hessian` (pass 0), 53 clean solves, 5,946 non-finite; logit g 1.59 → 13.1 (pass 14) → 17.0 (pass 17), 16 rows at 1 by pass 18; the clipped replay is also non-finite at pass 18 | the 2.3 description is right |
| red-rung owner procedure | `red_cells.py:255`, `988-1015`, `1488-1495`; `test_red_cell_ledger.py:80-98`; roadmap "Red-cell owners" | owners come from `CLAIMS`, flattened into `OWNERS`; the test fails on a red row with no owner, on an owner whose row is not red, and on an owner id that the roadmap table does not list | 5.6 and 8 PR 2 step 3 match the code (see nit 2) |

## Review-5 findings

| finding | status | evidence |
| --- | --- | --- |
| 1 (major) collapse rule justified by a false feasibility claim | resolved, with a new problem | the collapse rule and the "no feasible R" claim are gone from 5.1, 5.3, 5.4 and appendix A. The static iie rows are declared, and the IPSI family runs at 4,400 on the numbers above. Dropping the rule leaves the design test's re-sizing open-ended (major 1) |
| 2 (minor) refusal path has no upper limit | resolved | 2.3 restores the 0.005 declaration limit and says that a raised cap is a study `Targeting(max_iter=N)`, not an engine default. 5.1 adds the allowance factor. The share parameter is still unclear (finding 3) |
| 3 (minor) singular Hessian omitted | resolved in part | the codes are totalled. 3.4 states the failure copy, step 9 names the g tilt, and 4.1 has the p1 test. The attribution of the codes is wrong for 26 of them, and the step-9 tolerance matters for those (finding 2) |
| 4 (minor) S0 p1 stall described by symptom | resolved | 2.3 now describes a drift across passes, with the numbers re-run above, and leaves the engine's code to the design test |
| 5 (minor) red slow-g rung needs an owner | resolved | 5.6 and 8 PR 2 step 3 follow the ledger's rules (see nit 2 for two details) |
| nits 1-3 | resolved | 5.6's b_u bullet names the diagnosis, the slow-g rule is predictive, and appendix A lists all four codes |

## New findings

### 1. major: under the b_u rule alone the design test's re-sizing has a cliff just below b_u = 0.25, with no ceiling and no path

Locators: 5.1 ("Every effect row of a consistent cell is a declared row, except a row whose 99%
upper bound b_u ... reaches 0.25"; "The design test re-sizes both families from its engine pilot by
the same rule"), 5.4 consistent paragraph and cost ("so it runs at R = 4,400"; "Budget: 180
CPU-hours"), 8 PR 2 step 3.

Evidence:

- A row with b_u ≥ 0.25 is read. A row just below it is declared and, being more than 3 MC SE from
  zero, read predictively. Its predictive pass then needs a very large R, because the N(mean,
  1/R_p) integral puts weight on true biases between 0.2 and 0.25. With S h1+r1 ie[2] set to
  |mean| = b and the other 161 rows as in `family6.py` (`r6_threshold.txt`):

  ```
  |mean| 0.185 (b_u 0.266): read      R 4,400   138 CPU-h
  |mean| 0.170 (b_u 0.251): read      R 4,400   138 CPU-h
  |mean| 0.168 (b_u 0.249): declared  R 22,000  468 CPU-h
  |mean| 0.165 (b_u 0.246): declared  R 17,200  378 CPU-h
  |mean| 0.160 (b_u 0.241): declared  R 12,400  288 CPU-h
  |mean| 0.150 (b_u 0.231): declared  R 8,000   206 CPU-h
  |mean| 0.140 (b_u 0.221): declared  R 6,000   168 CPU-h
  ```

- The row that sits there is the one the rule reads today: −0.185 ± 0.032 on the script's
  pilot, 0.016 above the cliff. 5.3 says the engine pilot "includes the learner estimation error
  that these pilots leave out". So the engine pilot is not the same measurement. If it read the
  row about half an MC SE lower, the IPSI study would need two to three times the 180 budget. If
  its draws were independent of the script pilot's, with −0.185 as the true bias, the chance of a
  reading in [0.13, 0.168] would be about 0.25. The other h-cell ie rows (q1+h1 −0.125, h1+p1
  −0.118, S0 h1+p1 −0.115) would push R up the same way if they moved up by 0.02 to 0.03.
- The collapse rule of rev 5 read these rows whatever their b_u, so rev 5 had no such case.
  Rev 6 removes that rule, and the plan does not say what the design test does when the rule
  "by the same rule" returns an R the budget cannot carry. The guide has a path for the
  calibration analogue (studies.md "Calibration budgets across arms": extend the pilot of an arm
  whose pass probability is low, then decide), but none for a bias family. Changing a threshold or
  a reading after the engine pilot has been seen would be the relabelling that "Never game"
  forbids. So the path has to be declared now.

Remediation: before implementation, state in 5.1 and 5.4 what happens when the re-sized R goes
above a stated ceiling, and choose one of these:

- A declared ceiling (an R_max and the budget it implies). The plan says now what happens to a
  row whose declared reading needs more than R_max. For example, an extended engine pilot of that
  row at R_p = 4,000, after which the b_u rule is applied again. The extended pilot is fixed before
  the first pilot is read.
- Accept the larger budget in advance, with the worst case from the table above, as a cost
  decision for Eric.

Put the sensitivity table, or its worst line, in 5.4, so that the 138 CPU-hours reads as a central
case and not a bound.

### 2. minor: 26 of the 7,026 singular-Hessian codes are near-collinear pass-1 g tilts, and the step-9 tolerance decides whether they keep the code or leave a score residual

Locators: 2.3 ("`singular_hessian` is returned 7,026 times, once per fit in every cell with p1 ...
and 13 more in the two refused fits: it is the first-pass g tilt, whose q1 and δ q1 / D² columns are
exactly zero"; "the engine solves it in the reduced basis of step 9 instead"), 2.3 step 9 ("SVD
with a relative tolerance, or QR with column pivoting"; "the solved scores are unchanged because the
dropped direction is a linear combination of solved ones"), 3.4 ("the reduced basis removes that
case"), and the review-5 remediation table row for minor 3.

Evidence:

- The extra codes are 13 in each of S0 p1 and S0 h1+p1, so 26 in all, not "13 more", and they are
  not in the refused fits. Replicate 148 carries one code, at pass 0, like every other fit
  (`r6_sing148.py 2000`). In S0 p1 the 13 extras sit in 13 converged fits (replicates 37, 151,
  219, 289, 470, 519, 539, 604, 658, 763, 953, 961 and 995), all at the pass-1 g tilt, whose five
  columns are all nonzero (RMS about 0.24, 0.22, 0.13, 0.22, 0.13; `r6_sing_S0_p1.txt`). S0 h1+p1
  shows the same 13 replicates. Its refused fit, replicate 466, also carries one code
  (`r6_sing_S0_h1p1.txt`).
- The pass-1 g tilt of S0 p1 is near-collinear in every fit. The smallest column singular value is
  about 1e-6 of the largest, and the Hessian condition has a median of 2.3e10, a p90 of 2.0e11 and a
  maximum of 1.1e13. It crosses the engine's 1e12 threshold (`_ILL_CONDITIONED`) in 12 to 13 fits
  of 1,000 (`r6_pass1_cond_S0_p1.txt`). The dependence is near, not exact. So "the reduced basis
  removes that case" depends on a tolerance the plan does not fix. On replicate 37
  (`r6_drop37.txt`), an SVD basis at a relative tolerance of 1e-8 or tighter keeps all five
  directions and still returns `singular_hessian` (score 3.9e-13). A tolerance of 1e-6 or looser
  drops one direction and clears the code, but leaves a score of 2.4e-9 on the original columns.
  That is above the plan's 1e-10 score assertions (8 PR 1 step 5, appendix A), and above
  `Targeting.tol` under the relative rule. In the near-collinear case, "the dropped direction is a
  linear combination of solved ones" holds only to that residual.
- Under 3.4's rule these solves converge and are not refused, so the refused counts and the sizing
  stand. But at a tight tolerance the design test will see about 1.3% of fits in two S0 cells
  carrying `singular_hessian` on a reduced basis, which the plan says cannot happen. At a loose
  tolerance a 1e-10 score assertion fails.

Remediation: correct the attribution in 2.3 and in the remediation record: 7,000 first-pass codes
on exactly zero columns, plus 26 at the S0 pass-1 g tilt, near-collinear in converged fits. Fix the
step-9 tolerance, for example one at rounding level that drops exact zeros and coincident columns
only. Say in 3.4 that a converged solve whose Hessian is ill-conditioned but full rank keeps
`singular_hessian` as a diagnostic, recorded and not refused. Also say whether a converged fit's
result reports that code, as the shipped IPSI loop does at `targeting.py:1141`. If the tolerance is
looser than that, state which score the 1e-10 assertions read.

### 3. minor: the share in the 5.1 sizing rule is a fixed 0.003, called the largest measured share, with a dangling reference

Locators: 5.1 ("k = ⌈0.003 R⌉, at the largest refused share measured (2.3)"; "with refusals
Binomial(R, 0.003)"), 5.3 and 5.4 ("at a refused share of 0.003"), 2.3 (the 0.005 limit; "every
cell refuses at most one fit of 1,000").

Evidence: 2.3 in rev 6 no longer states 0.003. It gives a measured share of at most 0.001 and a
declaration limit of 0.005. 5.1 then fixes the share at 0.003 in both factors, while its wording
("at the largest refused share measured") reads as if the design test would put in its own
measurement. The two readings give different R once a measured share falls in (0.003, 0.005].
At 0.005, `family6.py` needs 5,600 rather than 4,400, and the plan quotes that figure. So the
design test cannot apply "the same rule" without choosing one reading.

Remediation: state the share the design test uses, for example s = max(0.003, the largest
per-cell share in the engine pilot), in both the failure leg and the allowance factor. Drop the
reference to 2.3, or point it at the 0.005 limit.

### Nits

1. `rerun_r5_nan148.txt` holds only the unclipped half of `r5_nan148.py 25`. The script prints both
   replays, and the clipped one is cut off. 2.3's "clipping only the g offset at that guard still
   fails at pass 18" therefore rests on review 5's file, not on the re-run that 2.3 cites. The full
   re-run is in `scripts/review6/r6_nan148_rerun25.txt`. Commit the whole output.
2. 5.6 and 8 PR 2 step 3: the ledger page is generated, so "the ledger page is updated" should
   name `python -m tests.studies.evidence.red_cells`, which `test_red_cell_ledger.py:281` checks.
   The roadmap's owner ids are dedicated rows such as `X13-finite-sample` or `X54-cluster-floor`,
   each with a work and an acceptance cell. Name the id the way those rows are named (an X5-prefixed
   slow-g id) and give its acceptance, rather than the bare X5 item.
3. 5.1, the consistent bullet: its last two lines ("other number moves a consistent row ...") are
   indented eight spaces. That is harmless in rendering, because they continue the paragraph, but
   it is a stray from the edit.

## Open questions

If major 1 is settled by accepting a larger budget, not by a declared ceiling and pilot
extension, that is a cost decision for Eric.

## Remediation (rev 7)

The plan is now rev 7. Scripts and outputs are in `rows/X5/scripts/plan/`. New this step:
- `family7.py` with `family7.txt`: the share s, the ceilings R_max, the fixed path, the cliff
  sweep and the worst-case costs.
- `step9_tol.py` with `step9_tol_S.txt` and `step9_tol_S0.txt`: the rounding-level basis of step
  9 on the first two g tilts of 1,000 p1 fits per law.
- `rerun_r6_sing_S0_h1p1.txt`: review 6's `r6_sing_all.py h1+p1`, re-run.

`rerun_r5_nan148.txt` was regenerated in full. Several review-6 outputs were re-run and matched
byte for byte: `r6_threshold.py`, `r6_drop37.py`, `r6_sing_all.py h1+p1` and `r5_nan148.py 25`
(the last against `r6_nan148_rerun25.txt`).

| finding | decision | change and reason |
| --- | --- | --- |
| Major 1 | adopted: a declared ceiling and a fixed path | 5.1 declares, before any engine pilot, R_max = 5,600 for the IPSI family and 4,000 for the static family. 5,600 is the R that the IPSI family needs on the plan's pilots at s = 0.005, the most the declaration limit admits (`family7.txt`), so the coordinator's value stands. 4,000 is the static study's calibration R, the largest R it declares; on the plan's pilots the static family needs 2,000 at s = 0.003 and 2,400 at 0.005. When no R ≤ R_max passes, one fixed path follows. (1) Drivers are taken greedily: the declared row with the smallest P(equivalent) at R_max, until the family without them passes. (2) Each driver's cell gets an extended pilot at R_p = 4,000 with the study's learners, and the driver rows are re-read by the same b_u and predictive rules; the cell's other rows keep their engine-pilot values. (3) A driver that still forces R > R_max is read, after a 5.6 diagnosis and with the reason stated, and its cell keeps its other declared rows (5.1, 5.6). 5.1 states that the threshold, the rule, R_max and the path are fixed now and cannot change after a pilot is seen ("Never game"). 5.1 also carries the cliff table for S h1+r1 ie[2]. Without a ceiling R reaches 22,000 at 0.168; with the path the family ends at 4,400 to 5,200 for every b from 0.13 to 0.185, assuming the extended pilot reads the same b. At R_p = 4,000 the row stays declared up to |mean| 0.164 (s = 0.003). 5.4 marks 138 CPU-hours as the central case. IPSI at R_max costs 231,700 equivalents (161 h). The worst case adds 27 extended pilots (108,000 fits), for 339,700 equivalents, 236 CPU-hours; the budget is now 250. Static worst case: 35 cells at 4,000 plus 35 extended pilots, 339,000 equivalents, 141 CPU-hours; the budget is now 150, up from 80. |
| Minor 1 | adopted | 2.3 now attributes the codes correctly. 7,000 are first-pass g tilts with exactly zero columns, one per p1 fit; the two refused fits carry one each, among them. The other 26 are the second-pass g tilt of the same 13 converged replicates in S0 p1 and S0 h1+p1 (re-run: `step9_tol_S0.txt` gives 13 at pass 1, and `rerun_r6_sing_S0_h1p1.txt` gives replicate 466 one code). Those tilts are near-collinear but full rank. Step 9 now fixes the tolerance at max(n, k) · ε · s_max (rounding level, numpy's `matrix_rank` default). Over 1,000 fits each of S p1 and S0 p1 it drops only singular values ≤ 7e-17 relative and keeps every direction ≥ 3e-7, and every score on the original columns is ≤ 1.11e-12 (S0 p1 pass 0; 9.34e-13 at pass 1) [corrected in rev 7.1, review 7 nit 2]. So the 1e-10 assertions hold unchanged. A tolerance of 1e-6 would leave 2.4e-9 on replicate 37 (`r6_drop37.txt`). 3.4: a converged solve that is full rank but ill-conditioned keeps `singular_hessian` as a diagnostic. It is recorded as a count per code and per tilt in `MediationResult.diagnostics()`, never refused, and not put in the fit's `failure`, which holds only the refusal that ended a fit. 3.4 names the difference from the shipped loop (`targeting.py:1141`). 4.1 adds replicate 37 as a witness for the tolerance. |
| Minor 2 | adopted | One rule in 5.1: s = max(0.003, the largest per-cell refused share in the design test's pilots, the extended pilots included), used in both the failure leg and the allowance factor, and at most 0.005 by the declaration limit. The dangling pointer to 2.3 is removed; 0.003 is stated as a floor, three times the largest measured share. 5.3 and 5.4 now say "s = 0.003". 5.1 gives R at s = 0.003, 0.004 and 0.005 (4,400, 4,800, 5,600). |
| Nit 1 | adopted | `rerun_r5_nan148.txt` regenerated in full: both replays, identical to `r6_nan148_rerun25.txt`. Appendix A says so. |
| Nit 2 | adopted | 5.6 and 8 PR 2 step 3 name the ledger command `python -m tests.studies.evidence.red_cells` (checked at `test_red_cell_ledger.py:281`). They give the owner its own id, `X5-slow-g`, named like `X13-finite-sample`, with its work and an acceptance in the X13 form: it closes on a rung re-declared by a rule chosen before its run that passes, not on a larger run. They also add the third ledger failure state (an id the roadmap table does not list). |
| Nit 3 | adopted | The consistent bullet of 5.1 is re-indented (and now names the fixed path as the only other move). |

Open question: none. The coordinator settled major 1 by a declared ceiling, not by a budget
decision, so nothing goes to Eric.
