# X5 plan review 7 (rev 7)

**Verdict: implement, once the two minor findings and the nits below are fixed. They are minor, so
under `guide/process.md` ("Repeating a review") no further review follows.**

Plan read: `rows/X5/plan.md` rev 7 at plans commit `261aacc2`, with the review-6 remediation table
and `git diff 17414f3c 261aacc2 -- rows/X5/plan.md`. Code read at cleverly-tmle `305c37ce`
(`src/cleverly/estimators/targeting.py:1141`, `src/cleverly/fluctuation/mechanism.py:460-493`,
`src/cleverly/fluctuation/iterative.py:109`, `167-180`, `tests/studies/evidence/red_cells.py`
(`CLAIMS`, `owner_ids`, `findings`), `docs/roadmap.md` "Red-cell owners").

Counts: blocker 0, major 0, minor 2, nit 3.

Every review-6 finding is resolved. `family7.py` and `step9_tol.py` (both laws) reproduce their
committed outputs byte for byte. The cliff table, the R at s = 0.003, 0.004 and 0.005, the
ceilings and the worst-case costs all match `family7.txt`, and the arithmetic checks out. The
`X5-slow-g` owner fits the roadmap table and the ledger code. The two minor findings are these:

- The fixed path does not always end within R_max. The share s can rise with the extended pilot,
  and step 3 reads only drivers, so a family can still fail at R_max after every driver is read.
- The replicate-37 witness in 4.1 names a draw of the plan's own script sampler. The property it
  asserts appears in about 1.3% of draws, so an engine test will not reproduce it from that name.

## Scratch scripts

The scripts are in `rows/X5/scripts/review7/`. Run them from `rows/X5/scripts/plan/` with
`/home/user/cleverly-tmle/.venv/bin/python`, `OMP_NUM_THREADS=1` and `POP_TILT=engine`.

- `rerun_family7.txt`, `rerun_step9_tol_S.txt`, `rerun_step9_tol_S0.txt`: `family7.py`,
  `step9_tol.py S` and `step9_tol.py S0`, re-run. All three are identical to the committed outputs.
- `r7_share_update.py` (`r7_share_update.txt`): uses `family7.py`'s functions. It picks the drivers
  of 5.1 step 1 at s0 = 0.003 and then evaluates the family with every driver read at R_max, both
  at s0 and at a share s1 that an extended pilot could produce.

## Re-checked numbers (no finding)

| item | command or anchor | output | verdict |
| --- | --- | --- | --- |
| share s and R | `family7.py` | IPSI R 4,400 / 4,800 / 5,600 at s = 0.003 / 0.004 / 0.005 (only S h1+r1 ie[2] read by b_u); static 2,000 / 2,000 / 2,400 | matches 5.1 and the remediation table |
| cliff table (5.1) | `family7.py`, s = 0.003 | 0.185 and 0.170: 4,400 with no path. 0.168: unbounded 22,000; the row is a driver, read after its extended pilot; 4,400. 0.165: 17,200 → 4,400. 0.160: 12,400 → 5,200, declared. 0.150: 8,000 → 4,800. 0.140: 6,000 → 4,400. 0.130: 5,200 with no driver. b_u values at R_p = 1,000 right | every line matches |
| declared limit at R_p = 4,000 | `family7.py` bisection | 0.164 at s = 0.003, 0.146 at 0.005 | matches 5.1 |
| IPSI costs | arithmetic | other cells 80,500. 27 × 4,400 + 80,500 = 199,300 (138.4 h). 27 × 5,600 + 80,500 = 231,700 (160.9 h). + 27 × 4,000 = 339,700 (235.9 h) ≤ 250 | 5.4, 8, the remediation table and TRACKER agree |
| static costs | arithmetic | 129,000 + 35 × 2,000 + 35 × 4,000 = 339,000 × 1.5 s = 141.25 h ≤ 150; central 53.8 h | 5.3 and the remediation table agree |
| worst case is a bound | 5.1 path | a cell gets at most one extended pilot, and the R it runs at stays ≤ R_max whenever the path ends (but see minor 1) | holds whenever the path ends |
| step-9 tolerance | `step9_tol.py S`, `S0` | max(n, k)·ε·s_max ≈ 4.4e-13 at n = 2,000. Largest dropped 6.6e-17 (S) and 5.0e-17 (S0). Smallest kept 3.1e-7. Pass 1 of S0 p1: 5 kept, 13 `singular_hessian`, all converged. Replicate 37 pass 1: 5 kept, code, score 3.94e-13 | matches 2.3 step 9, except one bound (nit 2) |
| attribution of the 7,026 codes (2.3) | `r6_pass1_cond_S0_p1.txt`, `rerun_r6_sing_S0_h1p1.txt` (identical to review 6's file) | 7 cells × 1,000 first-pass codes plus 2 × 13 second-pass codes. Smallest singular value of the 13 is 3.1e-7 to 1.4e-6. Condition above 1e12 at the solved coefficient in 12 of the 13 (replicate 658: 9.8e11). The refused fits 148 and 466 carry one code each, at pass 0 | right |
| recording vs refusal (3.4) | `targeting.py:1141`, `mechanism.py:471-476`, `488`, `492` | the shipped loop sets `failure = mechanism.failure`. `MechanismFluctuation` carries `converged` separately, so the new loop can tell a converged solve that carries `singular_hessian` from an unconverged one | 3.4's rule can be implemented as written, and the contrast with 1141 is stated correctly |
| `X5-slow-g` owner | `roadmap.md:583` (`id \| work \| acceptance`), `:612` (`X13-finite-sample`), `red_cells.py:1436-1449` (`owner_ids`), `1488-1495` (the four states) | the id is not taken. The acceptance follows X13's form. The plan names the ledger command and all three ownership failure states | right |

## Review-6 findings

| finding | status | evidence |
| --- | --- | --- |
| 1 (major): cliff with no ceiling | resolved, with one gap (minor 1) | R_max is declared before any pilot, the path is fixed, and 5.1 carries the cliff table. 5.3 and 5.4 give the worst cases, inside budgets of 150 and 250. The numbers reproduce |
| 2 (minor): attribution and step-9 tolerance | resolved | 2.3 attributes the codes correctly. Step 9 fixes the tolerance at rounding level, and 3.4 says the code is recorded but not refused and is not the fit's `failure`. 4.1 adds a tolerance witness (see minor 2 for its form) |
| 3 (minor): share s | resolved | one s in both factors, with a floor of 0.003 and a cap of 0.005 set by the declaration limit. The dangling pointer is gone. 5.3 and 5.4 say s = 0.003 |
| nits 1-3 | resolved | `rerun_r5_nan148.txt` holds both replays. 5.6 and 8 name the ledger command and the `X5-slow-g` id. The indentation is fixed |

## New findings

### 1. minor: the fixed path need not end within R_max, because the extended pilot can raise s and step 3 reads only drivers

Locators: 5.1 (s = max(0.003, … "the extended pilots below included"); path steps 1 to 3; "The
path ends within R_max by construction, and 5.4 budgets its worst case"), 5.3 and 5.4 worst-case
costs, 2.3 (the 0.005 limit is stated for "that pilot", the engine pilot).

Evidence:

- Step 1 picks drivers until the family without them passes at R_max. That holds only at the s
  in force when step 1 runs, and the extended pilots have not run yet. After step 2, s includes
  the extended pilots, so it can rise. The non-driver rows keep their engine-pilot values, but
  their failure-leg shift ⌈sR⌉·3.5/R and the allowance factor grow with s. Step 3 reads only the
  re-read drivers. If the family without every driver fails at R_max under the new s, the path has
  no next step.
- `r7_share_update.txt` shows the case. Set S h1+r1 ie[2] at |mean| 0.150, and read q1+h1, h1+p1
  and S0 h1+p1 ie 0.03 higher than the plan's pilots. Step 1 at s = 0.003 then takes three
  drivers. With all three read, the family at R_max = 5,600 passes with 0.954 at s = 0.003, but
  with 0.941 at s = 0.004 and 0.929 at 0.005. Without the drivers it would need R 6,400 or 7,600.
  Even the plan's own family, with only the cliff row a driver, sits at exactly 0.9556 at R_max
  when s = 0.005.
- The case is unlikely. A driver cell must refuse 13 or more fits in 4,000, and the plan's pilots
  refuse at most one in 1,000. When it does happen, though, the design test has to choose a step
  after seeing the pilots, which is the gap that review 6's major closed for the likely case. Two
  related points are also not fixed. The plan does not say whether an extended pilot's share is
  read alone or pooled with its engine pilot. It also does not say whether the 0.005 limit and its
  replay path (2.3) apply to an extended pilot.

Remediation: make the path end within R_max for any s ≤ 0.005. Either of these does it:

- Run step 1 at s = 0.005, the declaration limit. The drivers then cover every s the extended
  pilots can produce, so reading all of them always passes. This adds no cost, since the worst case
  already extends every cell.
- Let step 3, once the drivers are used up, go on reading declared rows in step 1's order at the
  updated s. Reading every row always passes at R_max: the allowance factor alone is about 1 at
  s ≤ 0.005.

Also say which share an extended pilot contributes to s (its own share, or pooled with the engine
pilot), and that 2.3's rule for a share above 0.005 applies to it too. Then "by construction" is
true.

### 2. minor: the replicate-37 tolerance witness is named by a draw of the plan's own script, and its asserted property is rare and specific to that draw

Locators: 4.1 `tests/unit/test_mediation_targeting.py` ("on S0 p1 replicate 37 (seed 21) … the
basis keeps all five directions, every score … below 1e-10, the diagnostics record
`singular_hessian`, and the fit reports no failure"), 2.3 step 9.

Evidence:

- "Replicate 37 (seed 21)" is the 38th draw of `ownsd.LawF("S0").draw` under
  `np.random.default_rng(21)`, with truth nuisances and the script's p1 pseudo-regressions. The
  engine test runs cleverly's own law code, folds and pseudo-regression fits, so its draw 37 is a
  different sample.
- The asserted property is not structural, unlike the S p1 zero-column witness. Only 13 of 1,000
  S0 p1 draws carry the code at pass 1. Replicate 37's Hessian condition is 1.52e12 against the
  1e12 threshold (`r6_pass1_cond_S0_p1.txt`), while the median is 2.3e10. On an arbitrary engine
  draw the test would most likely see a condition below 1e12, no `singular_hessian`, and a failed
  assertion that the diagnostics record one.
- The part that witnesses the tolerance does not need that draw. It needs a full-rank tilt with
  σ_min/σ_max near 1e-6, where a 1e-6 tolerance drops a direction and leaves a score above 1e-10,
  and the rounding-level basis keeps it.

Remediation: define the witness so that the test can build it. Two options:

- Commit replicate 37's pass-1 g-tilt arrays (offset, columns, A, weights) as a small fixture. Test
  the step-9 basis and solve directly on them: five directions kept, score below 1e-10, and the
  inner code recorded. Then check, on a loose-tolerance mutation, that the score exceeds 1e-10.
- Or select the engine draw by a stated criterion: the first seed-21 draw whose pass-1 g tilt has
  Hessian condition above 1e12.

Keep the fit-level assertion (the code is recorded in `diagnostics()` and is not the fit's
`failure`) on whichever draw carries the code.

### Nits

1. 5.1 step 3 says that drivers are read "in the order of step 1". `family7.py`'s `greedy(d2, …)`
   instead re-ranks them by P(equivalent) at their extended-pilot values. No committed number
   changes, because every scenario in `family7.txt` has one driver. Make the script follow the
   plan, or the plan follow the script. Also state a tie-break, for example by cell and row key, so
   that step 1's order is fully deterministic.
2. 2.3 step 9 says that the rounding-level basis solves the first two g tilts "with every score on
   the original columns below 1e-12". The remediation table says ≤ 9.3e-13. `step9_tol_S0.txt`
   gives 1.11e-12 at S0 p1 pass 0, and 9.34e-13 at pass 1. Write "below 1.2e-12" or "of order
   1e-12". The 1e-10 assertions are not affected.
3. 5.1: "a family whose rows read as the plan's pilots do never reaches the ceiling". At s = 0.005
   it runs at exactly 5,600 = R_max (`family7.txt`). Write "never exceeds".

## Open questions

None. No finding needs a decision from Eric.

## Remediation (rev 7.1)

Plan is rev 7.1. Scripts and outputs in `rows/X5/scripts/plan/`: `family7.py` changed and `family7.txt` re-run (the earlier lines are unchanged; a share-update section is added), and `make_rep37_fixture.py` added, with `make_rep37_fixture.txt` and `s0_p1_rep37_gtilt.npz`. `r7_share_update.py` was re-run and its output is identical.

| finding | decision | change and reason |
| --- | --- | --- |
| Minor 1 | adopted (first option) | 5.1 step 1 now takes drivers at s = 0.005 whatever the engine pilot's s. The family pass falls monotonically as s rises (the failure-leg shift and the allowance factor), so the family without the drivers passes at every s ≤ 0.005, and reading every driver always ends within R_max; 5.1 states this. Verification: `family7.py` asserts that the path ends, and on review 7's scenarios step 1 at 0.005 takes four drivers. Moving s from 0.003 to 0.005, the family with every driver read is at 0.989 at R_max, and the path reads one driver and runs at 5,200. Step 1 at 0.003 gave 0.929 (`r7_share_update.txt`, re-run). Each pilot's share is read alone, never pooled: an extended pilot contributes its refused fits over its 4,000. 2.3's 0.005 limit and its replay path apply to extended pilots (2.3, 5.1). The worst-case costs are unchanged, because they already extend every cell. |
| Minor 2 | adopted (first option) | `make_rep37_fixture.py` writes the pass-1 g-tilt arrays of S0 p1 replicate 37 (offset, five columns, A, weights; 92 kB) and checks them. On the rounding-level basis: 5 directions, converged, `singular_hessian`, score 3.94e-13. At relative 1e-6: 4 directions, score 2.38e-9 > 1e-10. 4.1 now runs the step-9 basis and solve on the fixture, which will live at cleverly-tmle `tests/unit/mediation_fixtures/s0_p1_rep37_gtilt.npz` beside the `interval_audit_fixtures` pattern, and asserts the 1e-6 mutation. The fit-level rule (the code goes to `diagnostics()`, not to `failure`) is asserted on the loop's recording step fed that converged solve. |
| Nit 1 | adopted (script follows the plan) | Step 3 reads the drivers in step 1's order, not re-ranked, and `family7.py` now does the same. Ties are broken by law, cell and effect-row order (the key tuple in `family7.py`). |
| Nit 2 | adopted | 2.3 step 9 says "below 1.2e-12". The rev-7 remediation row in `plan-review-6.md` is corrected to ≤ 1.11e-12 (S0 p1 pass 0). |
| Nit 3 | adopted | 5.1 says "never exceeds the ceiling". |
