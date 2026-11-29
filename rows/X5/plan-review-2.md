# X5 plan review 2 (rev 2)

**Verdict: amend then implement.**

Plan read: `rows/X5/plan.md` rev 2 at plans commit `23eb3f0d650c3fa805dc8f3033e092cb281c4e67`
(the diff `89e362b5..23eb3f0d -- rows/X5/plan.md` and the review-1 remediation table). Code read
at cleverly-tmle `305c37ce`.

Counts: blocker 2, major 2, minor 5, nit 3.

The theory, the IPSI targeting specification and the finite-law tables hold: I re-ran them and
they reproduce to the printed digits. The new problems are all in the study design of section 5.
The must-fail rule and its SD unit are not the harness's. One must-fail prediction comes from a
Newton solve that diverged. The g_slow ladder cannot see C4. The M10 witness, as written, fails
for a correct engine.

## Scratch scripts

The scripts are in `rows/X5/scripts/review2/`. They sit beside copies of the plan's scripts
(`pop.py`, `lawS.py`, `disc.py` and others), which they import. Each runs as
`cd /tmp/claude-0/x5review2/s && /home/user/cleverly-tmle/.venv/bin/python <script> [args]`.
`-I` is dropped because the scripts import their siblings. I also re-ran the plan's own
`robust_disc.py 8`, `check_disc.py`, `gslow.py`, `nog.py`, `nog2.py`, `os_g.py` and `sizing2.py`
from the copies.

- `r2_rule.py`: the plan's must-fail rule ("not equivalent") against the harness rule
  `bias_discriminated` (`tests/studies/repeated_sizing.py:198`).
- `r2_own.py <law> <static|ipsi> "<cells>"`: for each must-fail cell, the predicted bias in
  efficient SD (the plan's unit) and in the SD of D at the wrong limits. The second is a proxy
  for the cell's own empirical SD, which the harness standardizes by. The script also gives the
  discrimination probability at R = 1,000.
- `r2_scan.py <law> <static|ipsi> "<cells>"`: each declared cell under the plan's undamped
  Newton tilt and under a backtracking Newton tilt (`r2_q2c_lib.py`). It flags any static tilt
  that the undamped solver leaves unsolved.
- `r2_q2.py`, `r2_q2b.py`, `r2_q2c.py`, `r2_q2s.py`, `r2_q2s2.py`: the q-error stall in the IPSI
  loop and in the static q2+p2 cell, diagnosed.
- `r2_trunc.py`: g1 against the static truncation bound.
- `r2_q3.py`: the q3 Lemma-1-u arm. `r2_m19.py`: the M19 witness on the finite law.
- `r2_gt.py`: the IPSI g-tilt bias / t² over the ladder's t range. I stopped it after four
  values, because its 1e-15 tolerance made it slow.

## Re-checked numbers (no finding)

| item | command | output | verdict |
| --- | --- | --- | --- |
| finite-law static and IPSI robustness tables (2.4, 2.5) | `robust_disc.py 8` | every row equals the plan's, e.g. `g+q 1.38e-03 1.73e-03 6.39e-04 1.03e-03`, `g 1.11e-16 5.55e-17 3.79e-04 1.51e-04`, `q+b 7.78e-03 3.13e-03 4.29e-03 1.69e-03`; consistent cells ≤ 4.11e-15 | reproduced |
| Gateaux check | `check_disc.py` | `max \|Gateaux - EIF\|: 1.7556457676537462e-10` | reproduced (1.8e-10) |
| IPSI covariate table (2.3) against `pop.py` `gcols`/`ucols`/`qcols`/`bcols`, and the fixed h, r, Δv, Δs, q2 | read | g: q1, δq1/D², δq2/D²; ū: 1, J; q: Δv, JΔv, JΔs; b: q/r, Jq/r, gδ/h·q/r; DV, DS, Q2 from the initial b̂, q̂ | consistent with the plan |
| IPSI g-alone reading cell | `r2_own.py S ipsi "g1"` | `largest te[0.5]: bias/effSD -0.123`; own-SD proxy −0.106 | reproduced (−0.12); a reading cell is right |
| no-g-tilt control | `nog2.py` | `S g logit -2.0*2W1W2 no g tilt ... te[0.5]:+2.01 ... te[2.0]:-1.91`; with tilt `te[0.5]:-0.12`; S0 no tilt `te[0.5]:+1.95 ... te[2.0]:-1.75` | reproduced; the SE-ratio argument also holds (`nog.py`: SE ratio 1.0000-1.0006) |
| q3 Lemma-1-u arm | `r2_q3.py` | `plan ide: +0.000 ... ite: +0.000`; `lemma1 ide: +0.528 ... iie: -0.006 ... ite: +0.682 (ownSD-proxy +0.590)` | reproduced; it discriminates under either unit |
| M19 witness | `r2_m19.py` | `plan ... [-0. -0. -0.]`; `lemma1 ... [-0.003516 -0.003226 -0.004272]` | a valid nonzero witness |
| sizing (5.1) | `sizing2.py` | `c reproducing p(2400)=0.95: 0.572`; `4000 row 0.9990 ... k=22:0.977 k=27:0.972`; `3600 ... k=22:0.938 k=27:0.924` | reproduced; R = 4,000 for both families is right |
| consistent robustness family | arithmetic | 22 + 13 cells × 3 = 105 rows; 0.9999^105 = 0.990 | right |
| power cells | from the 5.2 tables, Φ(\|ψ\|/SD − 1.96) | ide 0.15511/0.03030 → 0.999; iie → 1.000; de[0.5] 0.02944/0.00639 → 0.996; ie[2] 0.02043/0.00616 → 0.912; ie[0.5] → 0.518 | right |
| g_slow table | `gslow.py` | `r=0.200 n= 8000 t=1.149 ... te[0.5]:-0.236 ... =0.016`; `r=0.333 n= 500 ... -0.045`, `n= 2000 ... +0.062`, `n= 8000 ... +0.083 ... =0.996` | reproduced; the reading is finding 4 |
| C = 6.93 | arithmetic | 2 · 500^{1/5} = 6.931 | right |
| static must-fail predictions other than q2+p2 | `r2_scan.py S static ...`, `r2_scan.py S0 static ...` | undamped and damped agree, e.g. `S g1+q1 ... (-1.65 +0.17 -2.01)`, `S0 g1+b4 ... (-0.26 -0.89 -0.79)` | reproduced |
| IPSI robustness predictions | `r2_scan.py S ipsi ...` | damped equals undamped in every cell, e.g. `S g1+b1 ... (-0.11 -0.04 -0.27 +0.05 +0.11 +0.28)`, `S q1+p1 ... (+0.00 ...)` | reproduced |
| X82 part L | `docs/roadmap.md` X82 table | parts up to K are used, and K is dose response | L is free |
| docs pages of finding 9 | `ls` | all exist | right |

## Review-1 findings

| finding | status | evidence |
| --- | --- | --- |
| 1 (major) static must-fail pairs and g+q cell | partly resolved | The pair list is right (table reproduced), and g1+q1 and g1+b1 cells exist. The one q+pseudo cell, q2+p2, has a prediction that comes from a diverged solve; solved, it is −0.01 SD (new finding 2) |
| 2 (major) predictions for must-fail, power, g_slow | partly resolved | Every number is given and reproduces, and power is right. The must-fail predictions use the wrong rule and the wrong SD unit (new finding 1). One is wrong (new finding 2). The g_slow ladder does not measure what 2.5 says it measures (new finding 4) |
| 3 (major) IPSI targeting | resolved | per-block table, fixed nuisances, M18, enumerated table; the code of `pop.py` matches the table. Minor wording in new finding 9 |
| 4 (major) ṽ cross-fitting and M10 | partly resolved | The fold rule in 2.3 step 6 is right. The new M10 witness in 4.1 asserts something that a correct engine violates (new finding 3) |
| 5 (minor) c and family R | resolved | c = 0.572, R = 4,000, 0.972 and 0.977 reproduced |
| 6 (minor) CPU hours | resolved | rebuilt from 1.27 s, and the smoke replaces it. A residual undercount is in new finding 8 |
| 7 (minor) Lemma-1-u contrast | resolved | q3 arm: +0.53/+0.68 under Lemma 1, 0 under the plan's u; it discriminates in either unit |
| 8 (minor) FAMILY_THEORY | resolved | no entry, as dose response |
| 9 (minor) docs pages | resolved | pages listed and they exist; X82 part L is free. Routing detail in new finding 7 |
| 10 (minor) locators | resolved | [1] 4.2 p.11; [2] by published number (sources-published.md accepted, not re-read) |
| 11 (minor) A3 | resolved | 2.1, 3.1 |
| 12 (minor) collinear H_Z | resolved | 2.3 step 9, 4.1 unit test |
| 13 (minor) continuous Y | resolved | S-cont, Beta precision 4, variance b(1−b)/5 is right; 27 rows |
| 14 (minor) assessment detail, centring | resolved | one status and text per row; 5.5 centring |
| nits 1-4 | resolved | null-ide, step 8, [2] locators, seed streams |

## New findings

### 1. blocker: the must-fail rule and its SD unit are not the harness's, and five must-fail cells cannot fail

Evidence:

- 5.1 declares "a must-fail cell where the predicted bias is at least 0.27 SD on some effect
  (P(fail) ≥ 0.999)". That probability is 1 − P(the bias interval lies inside ±0.25). The
  harness judges a control by `bias_discriminated`: the 99% interval must lie wholly outside
  ±0.25 (`tests/studies/evidence/inference.py` `BiasVerdict.discriminated`, sized by
  `repeated_sizing.bias_discriminated_probability`, `:198`; `mtp_study_tools.py:233-239` gives
  0.372 for power 0.90 at R = 1,000). Every registered control in the code base uses it
  (`known_mechanism_properties.py:420`, `ctmle_selector_properties.py:226`,
  `property_verdicts.py:257-284`).
- "Not equivalent" can also pass for the wrong reason. A cell whose true bias is 0.236 SD, inside
  the margin, is "not equivalent" with probability 0.98. `r2_rule.py`:

  ```
  bias 0.236: P(not equivalent) 0.9835   P(discriminated) 0.0013
  bias 0.270: P(not equivalent) 0.9993   P(discriminated) 0.0260
  bias 0.277: P(not equivalent) 0.9997   P(discriminated) 0.0425
  bias 0.299: P(not equivalent) 1.0000   P(discriminated) 0.1524
  bias 0.305: P(not equivalent) 1.0000   P(discriminated) 0.2014
  bias 0.349: P(not equivalent) 1.0000   P(discriminated) 0.7105
  bias 0.400: P(not equivalent) 1.0000   P(discriminated) 0.9849
  discriminated threshold for P>=0.90: 0.372  P>=0.999: 0.429
  ```

- Under the harness rule, with the plan's own efficient-SD predictions, these declared must-fail
  cells fail to discriminate:
  - IPSI S g1+b1 (0.277): 0.043.
  - IPSI S g2+b3 (0.349): 0.71.
  - IPSI S0 g1+b4 (0.305): 0.20.
  - IPSI S0 g2+b3 (0.299): 0.15.
  - Static h2+b3 (0.40) is marginal at 0.985.
- The harness standardizes by the cell's own empirical SD (`standardized_bias_verdict`, scale =
  `np.std(errors)`; `registry.py:39`: "within this many empirical standard deviations"), not by
  the efficient SD at the truth that 5 uses. Under misspecification, and with the large g1
  perturbation, the own SD is larger. The SD of D at the wrong limits is a proxy for it
  (`r2_own.py`):

  ```
  S g1+b1   largest ite: bias/effSD -0.714 ... SD(D at limits)/effSD 3.770 bias/ownSD -0.189 P(disc|ownSD) 0.000
  S r1+b1   largest ite: bias/effSD -0.531 ... SD(D at limits)/effSD 2.437 bias/ownSD -0.218 P(disc|ownSD) 0.000
  S0 g1+b4  largest iie: bias/effSD -0.888 ... SD(D at limits)/effSD 5.666 bias/ownSD -0.157 P(disc|ownSD) 0.000
  S g1+b1 (ipsi) largest te[2.0]: bias/effSD +0.277 ... bias/ownSD +0.238 P(disc|ownSD) 0.002
  S r1+b1 (ipsi) largest te[2.0]: bias/effSD -0.564 ... SD(D at limits)/effSD 2.407 bias/ownSD -0.234 P(disc|ownSD) 0.001
  S0 g1+b4 (ipsi) largest te[0.5]: bias/effSD -0.305 ... bias/ownSD -0.261 P(disc|ownSD) 0.013
  ```

  The proxy is crude. It uses D at untargeted, untruncated nuisances, and it is 0 in the h1+b2
  cells, where it is useless. Still, the direction is clear: the g1 cells' own SD is several
  efficient SDs. On the grid, E_W[g/g1 + (1−g)/(1−g1)] = 3.45 against 2 at the truth
  (`r2_trunc.py`).

Remediation:

- Declare every must-fail cell under `bias_discriminated`.
- Compute each prediction in the cell's own SD: the design test's pilot SD of the cell's
  estimates, not the efficient SD.
- Require a predicted own-SD bias of at least 0.43 for P ≥ 0.999 (0.372 for 0.90), and redefine
  the reading band as (0.10, 0.43).
- Redesign or relabel every cell below the threshold. These include, at least, IPSI g1+b1, g2+b3
  and both S0 g+b cells, and, if the pilot confirms the proxy, static g1+b1, r1+b1 and S0 g1+b4.
  A smaller g perturbation keeps the own SD near the efficient SD.

### 2. blocker: the q2+p2 must-fail prediction comes from a diverged Newton solve; solved, the cell has no bias

Evidence: the plan's `pop.tilt` is an undamped Newton iteration. In the static q2+p2 cell, its q
tilt diverges and stops with the q-score unsolved (`r2_q2s2.py`):

```
  undamped tilt ncol=3 |beta|max=2.49e+10 max|score|=2.91e-02
  damped tilt ncol=3 |beta|max=161 max|score|=1.41e-16
```

The declared prediction (−0.95, +0.12, −1.14) is that unsolved state. With the scores solved, as
the engine's backtracking `_newton_logistic` (`fluctuation/iterative.py:1395`, backtracking at
`+44-61`) would solve them, the cell is unbiased (`r2_scan.py S static ...`):

```
S q2+p2      undamped (-0.95 +0.12 -1.14)  damped (-0.01 +0.00 -0.01)  undamped worst tilt score 2.9e-02  <-- undamped tilt unsolved
```

Every other static cell on S and S0 agrees between the two solvers. q2+p2 is the only q+pseudo
must-fail cell, so the pair that review 1 asked for has no working control. The other q+p
combinations I tried stay below detection after targeting:

```
S q1+p1 (+0.02 +0.04 +0.06)   S q1+p2 (+0.01 -0.00 +0.01)   S q2+p1 (-0.03 -0.04 -0.07)
S q3+p1 (+0.12 +0.09 +0.23)   S q3+p2 (-0.01 -0.01 -0.02)
```

Remediation:

- Recompute every prediction with a backtracking solver, and have the design test assert that
  every tilt score is solved (below 1e-10) before it reads a prediction.
- Make q+p an exact-law-only failure (it is pinned in `test_remainder_mediation.py`) plus a
  reading cell, or find a q+p design whose solved own-SD bias is at least 0.43.
- Correct the 2.4/5.3 statement that every failing pair has a must-fail cell.

### 3. major: the M10 fold-dependency witness fails for a correct engine

Evidence:

- 2.3 step 6 builds ṽ_j's pseudo-outcome from "the fold-j initial models with the pooled tilt
  coefficients". It says that V_j enters "only through the finite-dimensional pooled
  coefficients". The pooled q and b coefficients are fitted on all validation rows, V_j included.
- 4.1 asserts that after Y and M are perturbed on V_j, "fold j's û_j, ṽ_j, ū_j, Δv_j, Δs_j and
  q2_j predictions before the pooled tilt are bitwise unchanged". ṽ_j has no "before the pooled
  tilt": its pseudo-outcome is built after the q and b tilts. Perturbing Y on V_j moves β, which
  moves ṽ_j, so a correct engine fails the assertion.
- In IPSI, ū moves inside the loop the same way: ũ_j carries the pooled q and b coefficients. û_j,
  Δv_j, Δs_j and q2_j come from the initial fold-j models, so for them the assertion is right.

Remediation:

- Split the witness. For û_j, Δv_j, Δs_j and q2_j, keep the bitwise check.
- For ṽ_j and for the ū_j refit or tilt pseudo-outcome, pin the pooled coefficients to their
  unperturbed values through the test hook, then assert bitwise invariance. The M10 mutation
  must still break it.
- State in 2.3 step 6 that this is the form of the conditional argument.

### 4. major: the g_slow ladder cannot measure C4, and 2.5 says it does

Evidence:

- C4 holds at r = 1/3 and fails at r = 1/5. 5.4 reads "the r = 1/5 rows show the bias growing in
  SD units as n rises, as C4's failure predicts". But the r = 1/3 rows grow too (`gslow.py`):

  ```
  r=0.333 n=  500 ... n^.5*||g1-g||^2=0.335 ... worst te[0.5] -0.045
  r=0.333 n= 2000 ... n^.5*||g1-g||^2=0.280 ... worst te[2.0] +0.062
  r=0.333 n= 8000 ... n^.5*||g1-g||^2=0.227 ... worst te[2.0] +0.083
  r=0.200 n=  500 ... -0.062 ; n= 2000 ... -0.124 ; n= 8000 ... -0.236
  ```

  √n‖ĝ − g‖² falls at r = 1/3 while the bias in SD units rises. So at these t the bias is not in
  the t² regime that 2.5 and A.3 cite.
- bias / t² falls by a factor of 1.7 over the ladder's range (`r2_gt.py`):

  ```
  t=0.05 te[0.5]: b/t^2 -0.00187 te[2.0]: b/t^2 +0.00204
  t=0.35 te[0.5]: b/t^2 -0.00111 te[2.0]: b/t^2 +0.00126
  ```

  A.3 itself shows −0.0019 to −0.00099, which is not "constant" as 2.5 says.
- The g-tilt bias saturates in t: −0.10 at g logit error 1·2W1W2 and −0.12 at 2·2W1W2
  (`nog2.py`).
- So neither rate crosses the margin at n ≤ 8000, both rise, and a larger C will not separate
  them. The gate (r = 1/3 calibrates) passes whether or not C4 matters. 2.5's "the g_slow ladder
  of 5.4 measures C4" is unsupported.

Remediation:

- Restate the ladder as a slow-g robustness check: r = 1/3 gates bias and coverage, and
  r = 1/5 reads.
- Remove the claim that the study measures C4. Say that C4 is a theory condition that the study
  does not test, and that the exact-law t² test of 4.1 pins second-order behaviour only as
  t → 0.
- Either drop "constant" from 2.5, or quote the t range where it holds (t ≤ 0.1).

### 5. minor: the IPSI q-error "non-convergence" is the same solver artifact

Evidence: 2.3 says that a logit error of 2 in q along (2A − 1) "did not converge in 2,000
passes, which is why that perturbation is used only in a static cell". With the plan's undamped
steps the loop stalls (`r2_q2.py`: `passes 199 max|score| 2.4e-02`). With full undamped solves
it also stalls (`r2_q2b.py`: `max|score| 1.4e-02`). With backtracking it converges and is
consistent (`r2_q2c.py`):

```
damped Newton, q logit +2.0(2a-1): passes 4 max|score| 3.0e-13 max|bias| 2.96e-13
damped Newton, q logit -3.0(2a-1): passes 8 max|score| 7.5e-17 max|bias| 2.22e-16
```

Remediation:

- Delete the sentence.
- In 2.3, specify that each per-pass tilt step uses the backtracking Newton step of
  `_newton_logistic`, or the line search of `solve_mechanism`.
- Add q2 to the IPSI consistent cells. A strong q error is the cell most likely to expose a loop
  defect.

### 6. minor: g1 leaves the static truncation bound, and the grid TMLE does not truncate

Evidence: `r2_trunc.py`:

```
bound 0.0147; true g in [0.1701,0.8299]; g1 in [0.0132,0.9959]
P_W(min(g1,1-g1)<bound) = 0.0103; P_W(<0.05) = 0.0676
```

The static engine truncates g at 5/(√n log n) (2.3 Bounds), so every static g1 cell runs an
estimator that differs from the one predicted.

Remediation: put the truncation in the design test's population TMLE, or use a g perturbation
that stays inside the bound. The latter also helps finding 1.

### 7. minor: the with-tilt g1 arm is declared "a pass" but g1 is a reading cell

Evidence: 5.4 `g_targeting_necessity` says that the with-tilt arm (−0.12 SD on te[0.5]) is "a
pass". The robustness table makes g1 a reading cell with no colour, because theory says that it
fails. Gating it as equivalent contradicts 2.5 and 5.6.

Remediation: make the with-tilt arm a reading, and gate only the no-tilt arm (discriminated, te
±2.0 SD).

### 8. minor: the IPSI cost and family probabilities are undercounted or missing

Evidence: 5.4 counts 42,000 robustness and control fits. The declared cells are 28 on S (16
consistent, 6 must-fail, 6 reading) and 16 on S0, which is 44,000 by themselves. To that add
4,000 g_targeting fits, 2,000 plug-in fits, and 6,000 g_slow fits, which 5.4 counts at n = 2000
cost although half of them are at n = 8000. That is about 50 CPU-hours, not 42, and still
inside the 80 budget. The IPSI consistent family (26 cells × 6 effects = 156 rows) states no
pass probability: 0.9999^156 = 0.984 at 0.05 SD. The power cells give no R.

Remediation: recount, state the IPSI consistent-family probability, and give the power cells'
R.

### 9. minor: assessment routing and the ū wording

Evidence:

- Section 6 routes `truncation_curve` and `simulated_confounding` to X82 part L. A static
  mediation fit has g, h and r bounds, so a truncation curve is well posed. That is an X5
  engine gap, not a refutation or sensitivity check of X82. Dose response routes its simulated
  confounder to X66 part (l) (`docs/development/example-notebooks.md:331`).
- 2.3 IPSI says "ū_j on ũ_j(M_i, A_i, W_i)". The initial ū_j trains on û_j, and ũ is the tilt
  pseudo-outcome, as `pop.py` does.

Remediation:

- Route `truncation_curve` to IMPLEMENTATION_GAP X5, and `simulated_confounding` to X66 as dose
  response does, or say why X82 part L holds both.
- Write "ū_j on û_j; the tilt then uses ũ".

### Nits

1. 2.5's "TMLE by 0.04 SD" is block-level (θ1,δ), while the effect-level figure is 0.12
   (te[0.5]). `os_g.py` also uses +2·2W1W2, the opposite sign to g1. Say "block" and use g1's
   sign.
2. 5.3 says the q3 arm and the plug-in arm share their parent's draws, which is right. Give the
   g_targeting_necessity arms the same sentence.
3. 5.1 lists the cells run at R = 1,000 but not the power cells.

## Open questions

- **12 (perturbed-oracle must-fail cells): accept, with conditions.** A robustness configuration
  is a statement about nuisance limits, not about learners. A declared truth-plus-logit-error
  nuisance is a fixed limit with no estimation error, so it is a legitimate wrong nuisance for
  both consistent and must-fail cells. It is not the "substituting an oracle" that
  `guide/studies.md` forbids, because it is declared before any run and makes no red cell
  easier. Built this way, a cell tests the claim it is meant to test: that the pair lies outside
  the robust set and that the study detects a failure of the predicted size. For example, g1+q1
  with b, h and r right and the plan's u isolates the corrected term ∫u(q1 − q)(1 − g'/g1').
  That cell cannot tell the corrected remainder from the typeset one, since both predict a
  failure, so the exact-law test carries that claim. The conditions:
  1. The oracle enters through the learner interface and the fold path, so the cell exercises
     the cross-fitted targeting.
  2. The prediction is computed with the shipped solver and truncation (findings 2, 6), in own-SD
     units under `bias_discriminated` (finding 1).
  3. Each perturbation keeps g inside the bounds, so the own SD does not swamp the bias.
  4. The evidence page names the perturbed-oracle cells, and claims nothing about detecting
     realistic learner misspecification.
- **New question: how should a theoretically failing pair be handled when it is undetectable
  after targeting (q+p static; g alone, g+q IPSI)?** Recommendation: exact-law pin plus a reading
  cell, stated in the contract as "not robust in theory; the study cannot see it at n = 2000".
  Do not tune a perturbation until a cell fails.

## Remediation (rev 3)

Rev 3 of `rows/X5/plan.md` (2026-11-29). New scripts and their outputs are in
`rows/X5/scripts/plan/`: `final3.py` (limits with the backtracking solver and truncation),
`ownsd.py` (Monte Carlo own-SD pilot), `classify3.py`, `sizing3.py`, `nog3.py`, `gslow3.py`,
`gslow4.py`.

| finding | decision | where | note |
| --- | --- | --- | --- |
| 1 (blocker) must-fail rule and SD unit | adopted | 5 intro, 5.1, 5.3, 5.4, A.2, A.4 | Every cell is declared under `bias_discriminated` and the bias rule in own SD. A prediction is the population limit (shipped solver, truncation) over the pilot's own/eff, shown beside the pilot's finite-n mean; must fail needs P(discriminated) ≥ 0.999 at both. Robustness, control and ladder cells move to R = 2,000 (threshold 0.377, reading band (0.123, 0.377)), on two measured grounds given in 5.1. Static h2+b3 (0.41, pilot 0.39) becomes detectable at R = 2,000. The cells that fall short are readings: static g1+b1 (0.35), S0 h2+b3 (pilot 0.36), and the IPSI g+b cells; each such pair is carried by another must-fail cell or by the exact-law pin. g1 is redefined at κ = 1, inside the bound (finding 6) |
| 2 (blocker) q2+p2 from a diverged solve | adopted | 2.3, 4.1, 5.3, OQ 13 | All predictions recomputed with backtracking; the design test asserts every tilt score < 1e-10. A second hazard turned up: rounding in the backtracking test stalled the b tilt of IPSI g1+b1 at 3e-4; the script now also accepts a score-lowering step, and 2.3 and 4.1 require the engine to solve that cell. q2+p2 is −0.01 solved and is dropped; q+p has no detectable cell (largest q3+p1, 0.19), so it is an exact-law pin plus the q3+p1 reading, and the contract says so. 5.3 states what carries each failing pair |
| 3 (major) M10 witness | adopted | 2.3 step 6, 2.3 IPSI, 4.1 | Witness split: bitwise for û, Δv, Δs, q2 and the initial ū; for ṽ and the ũ-based ū fits, pooled coefficients pinned through a test hook, plus an unpinned control showing ṽ moves. Step 6 states the conditional argument's form |
| 4 (major) g_slow cannot measure C4 | adopted (withdraw) | 2.5, 5.4, A.3 | Computed (`gslow4.py`): with the largest t inside the bound at n = 500 (0.85), r = 1/5 reaches 0.38 SD only between n = 512,000 and 2,048,000 while r = 1/3 stays ≤ 0.09; larger t saturates and leaves the bound. A separating ladder would run at more than a hundred times the largest study n (8000), and its outcome is the population value the exact computation already gives, so the claim is withdrawn on that ground, not cost. C4 is carried by [2] Theorem 4.1, the exact-law t² pin, and the no-g-tilt control. The ladder is a slow-g robustness check; "constant" is qualified to t ≤ 0.1 |
| 5 (minor) IPSI q-error non-convergence | adopted | 2.3, 4.1, 5.4 | Sentence deleted; each per-pass tilt is a full backtracking solve; q2 converges in one pass and joins the IPSI consistent cells; a targeting unit test witnesses the damping |
| 6 (minor) g1 outside the truncation bound | adopted | 5.3, A.2 | Both remedies: g1 = logit g − 2W1W2 ∈ [0.087, 0.972] inside 0.0147, and the population TMLE truncates g, h, r (static) and h, r (IPSI) |
| 7 (minor) with-tilt arm declared a pass | adopted | 5.4 | With-tilt arm is a reading; only the no-tilt arm gates (must fail) |
| 8 (minor) cost and family probabilities | adopted | 5.3, 5.4 | Recounted from the declared cells at R = 2,000; IPSI consistent-family probability stated; power cells' R given |
| 9 (minor) routing and ū wording | adopted | 2.3, 6, 7, 8 | truncation_curve → IMPLEMENTATION_GAP X5; simulated_confounding → X66 part (m), as dose response uses (l); "ū_j on û_j; the tilt then uses ũ" |
| nit 1 | adopted | 2.5 | Block-level figures at g1's sign and κ = 1 (one-step 0.33 SD, TMLE 0.03 SD on θ1,δ); effect level 0.08 |
| nit 2 | adopted | 5.4 | Shared-draws sentence for the g_targeting_necessity arms |
| nit 3 | adopted | 5.1, 5.3, 5.4 | Power cells run at R = 1,000 |
| OQ 12 | adopted | 9 (OQ 12), 5.3 | The four conditions, each tied to where the plan meets it |
| new OQ | adopted | 9 (OQ 13), 4.1, 5.1 | Exact-law pin plus reading cell and the contract line; no perturbation tuned; one larger in-bound IPSI g+b perturbation checked once |

Adopted 14, rejected 0.
