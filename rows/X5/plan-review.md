# X5 plan review (rev 1)

**Verdict: amend then implement.**

Plan read: `rows/X5/plan.md` rev 1 at plans commit `89e362b5ce316d03348fd1d53d72e9937e38c285`.
Code read at cleverly-tmle `305c37ce`. Paper texts: `/tmp/claude-0/x5src/d21.txt` (Díaz et al.,
arXiv:1912.09936v2 with supplement) and `h23.txt` (Hejazi et al., arXiv:2009.06203v4 with
supplement).

Counts: blocker 0, major 4, minor 10, nit 4.

The theory holds. I re-derived the corrected static remainder by hand and checked it by
enumeration on a law of my own. The u construction is the u of [1], and it makes q-alone
consistent as the plan says. The S4 g-tilt omission is real. The static q → b → v order solves
P_n D(η̃) = 0 exactly with u fixed at û. The majors are about the robustness contract and the
study design, the IPSI targeting specification, and the cross-fitting of ṽ.

## Scratch scripts

All of them are under `rows/X5/scripts/review1/`. The command for each is
`/home/user/cleverly-tmle/.venv/bin/python -I <script>`.

- `remainder_enum.py`: an independent enumeration. W has 3 levels and M = (M1 binary, M2 three
  levels) has 6 levels, with Z and Y binary and seed 20261129. Every nuisance is perturbed (h and
  r come from a perturbed joint law). It compares P D(η1) − θ with the typeset and corrected
  forms, then runs every single and pair misspecification, with u built by the plan's 2.3 step 2
  and by Lemma 1.
- `ipsi_span.py`: the population g tilt along S4's (M_D, M_I) and along the plan's three columns,
  at δ = 2 and seed 29112026.
- `qwrong_lawS.py`: law S of 5.2 with A dropped from q. It gives the limit bias that a Lemma-1 u
  would have, and the EIF SD of θ(1,0) at n = 2000.
- `sizing.py`: the pass probabilities of the SE-ratio rule and the robustness rule.
- `timefit.py`: the raw sklearn nuisance fits of one static replicate (n = 2000, 10 folds).
- `timecl.py`: one cleverly cross-fitted ATE fit, to measure package overhead.

Key outputs (verbatim):

```
remainder_enum.py
P D - theta at truth:            -2.220e-16
all perturbed: enumeration 0.0630590199  typeset Thm4 0.0646775446  corrected 0.0630590199  |enum-corr| 0.0e+00
  wrong none     plan-u -0.00000   Lemma1-u -0.00000
  wrong g        plan-u -0.00000   Lemma1-u +0.00000
  wrong q        plan-u -0.00000   Lemma1-u -0.01730
  wrong h        plan-u -0.00000   Lemma1-u -0.00000
  wrong r        plan-u -0.00000   Lemma1-u -0.00000
  wrong b        plan-u +0.00000   Lemma1-u +0.00000
  wrong p        plan-u +0.00000   Lemma1-u +0.00000
  wrong g+q      plan-u -0.00351   Lemma1-u -0.01799
  wrong g+h      plan-u -0.00000   Lemma1-u -0.00000
  wrong g+r      plan-u -0.00000   Lemma1-u +0.00000
  wrong g+b      plan-u -0.02914   Lemma1-u -0.02914
  wrong q+h      plan-u -0.00000   Lemma1-u -0.01960
  wrong q+r      plan-u -0.00000   Lemma1-u +0.01180
  wrong q+b      plan-u +0.00101   Lemma1-u -0.01630
  wrong h+r      plan-u -0.00000   Lemma1-u -0.00000
  wrong h+b      plan-u +0.01008   Lemma1-u +0.01008
  wrong r+b      plan-u +0.00534   Lemma1-u +0.00534
  wrong g+p      plan-u +0.06404   Lemma1-u +0.06404
  wrong q+p      plan-u -0.01070   Lemma1-u -0.01070
  wrong h+p      plan-u +0.00000   Lemma1-u +0.00000
  wrong r+p      plan-u +0.00000   Lemma1-u +0.00000
  wrong b+p      plan-u +0.00000   Lemma1-u +0.00000
Lemma 2(i) as typeset: v,b,u right; g,q,h,r wrong: -0.01250

ipsi_span.py
S4   tilt: own scores max |.| 6.1e-18; g-score theta_10 E[q1(A-g~)] = -1.12e-03; theta_1d +2.60e-18; theta_2d -3.90e-18
plan tilt: own scores max |.| 2.2e-18; g-score theta_10 E[q1(A-g~)] = +0.00e+00; theta_1d -8.67e-19; theta_2d -1.95e-18

qwrong_lawS.py
law S, q drops A: mean |q1-q|(a'=1) = 0.119; Lemma-1-u limit bias of theta(1,0) = -0.03980
EIF SD of theta(1,0) at n=2000: 0.02634; Lemma-1-u bias in SD units: -1.51

sizing.py
c that reproduces guide p(800)=0.16: 0.508;  p(800) at c=0.55: 0.075
c that reproduces guide p(1600)=0.8: 0.527;  p(1600) at c=0.55: 0.770
c that reproduces guide p(2400)=0.95: 0.572;  p(2400) at c=0.55: 0.959
c=0.55: R=3200: 1 row 0.9943, 12 rows 0.934, 18 rows 0.902; R=3600: 1 row 0.9980, 12 rows 0.976, 18 rows 0.964; R=4000: ...0.988
c=0.572: R=3200: ... 18 rows 0.868; R=3600: 1 row 0.9971, 12 rows 0.966, 18 rows 0.949; R=4000: 1 row 0.9990, 12 rows 0.988, 18 rows 0.981
robustness rule R=1000, true bias 0.05 SD: P(pass) = 0.9999
robustness rule R=1000, true bias 0.10 SD: P(pass) = 0.9849
robustness rule R=1000, true bias 0.15 SD: P(pass) = 0.7212
robustness rule R=1000, true bias 0.20 SD: P(pass) = 0.1599

timefit.py   nuisance fits for one replicate (10 folds, n=2000): 1.27 s
timecl.py    cleverly cross-fitted ATE TMLE (default folds, 2 GLM nuisances), n=2000: 0.14 s, 0.07 s, 0.06 s
```

## Verified plan claims

| claim | verdict |
| --- | --- |
| Every `file:line` anchor of sections 3 and 4 (study.py, methods.py, incremental.py, mechanism.py, _score.py, _nuisance.py, crossfit.py, influence.py, results.py, base.py, serialize.py 53-71, dose_response.py, `_support_rows.py`, assessment.py, bounds.py, the test files, docs anchors) | verified. Each line holds the named object. `_support_rows.py` is `src/cleverly/_support_rows.py`, not under `estimators/` |
| `Incremental(delta)` is the odds multiplier, gδ = δg/(δg+1−g); `binary_derivative` = δ/D² | verified (`incremental.py:161`, `:548-567`) |
| The typeset supplement Theorem 4 is wrong. The third term's weight is g*/g1*, and the term (g*/g1* − g'/g1')∫u1(q1−q) is missing | verified by hand derivation, and by enumeration on my own law (non-binary M): enum 0.0630590199 = corrected, typeset 0.0646775446. The supplement's (S4) already writes g(a')/g1(a*) for the term-(6) mean, which should be g(a')/g1(a'); the error enters there (d21.txt:1139-1143) |
| The second term's weight g(a')/g1(a*) is right | verified: (1/g1')c1 = κ1/g1* |
| Lemma 2(i) "(b,u,v) right" fails when g and q are both wrong | verified (−0.01250) |
| Theorem 2(ii) needs ‖ĝ−g‖‖q̂−q‖ as well | verified (the extra term) |
| 2.3 step 2 u equals [1]'s u | verified: E[b(a',z,M,W) \| A=a*, W] = ∫ b(a',z,m,w) p(m\|a*,w) dm = (9) at the truth |
| "A misspecified q alone does not break consistency" (plan u) | verified: with the plan's u, terms 3 and 4 of R cancel to (g*/g1*)∫(∫b1 p* − u1)(q1−q), a pseudo-error × q-error. Enumeration: plan-u 0, Lemma-1-u −0.0173 |
| The static order q → b → v needs no iteration and gives P_n D(η̃) = 0 with u fixed at û | verified. H_Z reads (g, û) only; H_Y reads (g, h, r, q̃) only; D's terms (12)-(14) at η̃ use the same q̃ and û. Using û (from b̂) rather than ũ (from b̃) changes R only by (g*/g1*)∫(b1 − b̂_lim)(q1−q)p*, which is nonzero only when b and q are both wrong (already must-fail). Theorem 3's argument (finite-dimensional tilt class given the training folds) carries over |
| S4's M_D, M_I omit θ1,0's g-score q1(A−g) | verified. M_D = −δq2/D² and M_I = δ(q2−q1)/D² (h23.txt:1903-1912) span {δq1/D², δq2/D²}. ψ_D's g-score is (q1 − δq2/D²)(A−g), and its q1 part lies outside that span. Population check: E[q1(A−g̃)] = −1.12e-3 after the S4 tilt, 0 after the plan's |
| One g column per block (q1; δq1/D²; δq2/D²) solves every block's g-score | verified (ipsi_span.py) |
| The IPSI tilt of ū (intercept + J per δ) and ũ recomputed from b̃, q̃ are needed | verified. The intercept solves θ1,0's P_n(ũ − ū) and each J column solves θ1,δ's. ũ = Σ_z b̃ q̃ enters the substitution (21) directly, so it must track b̃ and q̃ |
| No g truncation for IPSI keeps the covariates bounded | verified. gδ/g ∈ [min(1,δ), max(1,δ)] for a = 1 and 1/D for a = 0. H1 = (gδ/g)(q/r) and H2 = (gδ/h)(q/r) need only the truncated r and h. The g covariates δq/D² are bounded |
| Linear-remainder verdict: none | verified. u, v, s, ū, q2 and h regress generated or observed outcomes on fixed covariates (A, W), W or (M, W); no regression on an estimated index |
| Robustness sizing at R = 1000: P(pass) 0.9999 at 0.05 SD, 0.985 at 0.10 SD | verified (0.9999, 0.9849). It falls to 0.72 at 0.15 SD |
| c = 0.55 "fitted so p(800), p(1600), p(2400) match 0.16, 0.80, 0.95" | **not verified**: at c = 0.55 those are 0.075, 0.770, 0.959; no single c fits (0.508 to 0.572) |
| Type-I null laws give iie = 0 and ide = 0 | verified. Removing A from M1, M2 and Z gives p(m\|a,w) = p(m\|w), so iie = 0. Removing A (and A·M2) from Y and A from Z gives ide = 0. The same laws null ie_ipsi and de_ipsi |
| [1] section 4.3 (non-binary Z, p.11-12) | **not verified**: arXiv v2 has 4.1 and 4.2 only (d21.txt:353, 415, 517); the remark is the last paragraph of 4.2 |
| Sensitivity rows named in section 6 match `SensitivityFacade` (`assessment.py:7021-7246`) | verified |
| Plot list matches `PLOTS` and `OTHER_INPUTS` (`test_plotting_result_matrix.py:79-100`) | verified |
| medoutcon at `307b576`, `fit_nuisance_u` at `R/fit_mechanisms.R:596`, EIF re-centred at the TML estimate (`R/estimators.R:996-998`) | verified |

## Findings

### 1. major: the static robustness contract lists the must-fail pairs wrongly, and the study omits the g+q cell

Evidence: plan 2.4 (lines 272-273) says "The must-fail pairs are b with q, and b with h." The
enumeration above (plan u) also gives these pairs as inconsistent: **g+q (−0.00351), g+b
(−0.02914), r+b (0.00534), g+pseudo (0.06404) and q+pseudo (−0.01070)**. Analytically, with b
right and the plan's u, R = ∫u(q1−q)(1 − g'/g1'), so g+q fails. That is exactly the boundary of
the plan's own configuration "b right with g or q right", and the configuration the corrected
remainder moves (the typeset form predicts (1 − g*/g1*) in place of (1 − g'/g1')). The
`mediation_robustness` S cells (5.2, lines 570-572) have only b+q and b+h as must-fail, so no cell
shows that the configuration the plan withdraws from Lemma 2(i) really fails.

Remediation:

- Replace the sentence with the full list of failing pairs from the enumeration: g+q, g+b, q+b,
  h+b, r+b, g+pseudo and q+pseudo. Pin it in `test_remainder_mediation.py`, with every pair's
  sign and size.
- Add must-fail cells g+q and q+pseudo to the confounded S family. Add g+b too, or state why it
  is not needed. Size each cell from its predicted bias (finding 2).

### 2. major: no prediction is computed for the must-fail, power or g_slow cells

Evidence: 5.1 (lines 540-541) says each must-fail control "is designed with a predicted bias of at
least 0.5 SD beyond the design test's limit", but no number is given for b+q, b+h (S), or b+h and
g+pseudo (S0). The `power` cells (5.2 and 5.3) give no exact-law power. The g_slow ladder (5.3)
declares that "the n^{-1/3} rows must calibrate" without the slow-g constant or the predicted
size of the squared-g term at n = 500. That gate can fail by design at small n, or pass with a
constant too small to read C4. `guide/studies.md` "Sizing" (power cells) and "The path of a
study" (whether each control can show its failure) require these numbers before declaration.
They are computable: law S gives an EIF SD of θ(1,0) of 0.0263 at n = 2000 (`qwrong_lawS.py`).
The limits of the misspecified GLMs come from a large-n fit, and R comes from the closed form of
2.4.

Remediation:

- Before the design review, compute for each robustness cell the large-n limits of the declared
  wrong learners (including the tilt limits) and R/SD at n = 2000 from the 2.4 formula. Report
  the IPSI cells from the enumerated Lemma S2 (finding 3).
- Give each power cell's exact-law power.
- For g_slow, fix the perturbation constant and report the predicted bias/SD at each n for both
  rates.
- Put all of these in the design test.

### 3. major: the IPSI targeting and robustness are underspecified

Evidence:

- 2.3 IPSI (lines 199-213) says only "Tilt q. Tilt b." It does not give the per-block b-tilt
  covariates (H1 at δ = 1, H1 at each δ, H2 at each δ, in the (gδ/g)(q/r) and (gδ/h)(q/r) forms)
  or the q-tilt covariates. Those are (v(1)−v(0)) for θ1,0, (gδ/g)(v(1)−v(0)) for θ1,δ and
  (gδ/g)(s(1)−s(0)) for θ2,δ.
- It does not say whether the v-diffs, s-diffs and q2 stay at their initial fits (as u does in
  the static case) or are refitted from b̃.
- The robustness list of 2.5 (lines 298-301) is "to be confirmed", and Lemma S2 is "tested by
  enumeration" later.
- No mutation covers "ũ not recomputed from b̃, q̃", the one IPSI step 2.3 calls necessary.

The IPSI estimating equations are not pinned until all of these are written down. The study's
consistent and must-fail cells have no prediction.

Remediation:

- Write the full IPSI EIF per block as the plan implements it, with every tilt column per block
  and per δ.
- State that v, s and q2 are fixed at their initial fits, and that D uses those same fits.
- Add a mutation, ũ held at û, whose witness is the θ1,δ ū-score or the substitution identity
  P_n D = ψ(η̃).
- Enumerate the IPSI remainder at the limits on the exact law before registering
  `mediation-incremental`, and fix the consistent and must-fail lists from it.

### 4. major: the cross-fitting of ṽ is unspecified, and the M10 witness cannot fail

Evidence: step 7 (line 185) says "Fit ṽ by a cross-fitted regression of Ỹ on (A, W)", with
Ỹ_i = Σ_z b̃_{j(i)} q̃_{j(i)} built from each row's own out-of-fold models. If ṽ_j trains on those
Ỹ_i for i ∈ T_j, then rows in T_j ∩ V_k carry b̂_k, which was trained on T_k ⊇ V_j. ṽ_j then
depends on V_j through an infinite-dimensional fit, which breaks the conditional argument of
Theorem 3. Step 3's rule (line 174) covers this only if it is read as applying to v. M10's
witness, "a fold-label permutation test changes the estimate" (line 512), is met by any refold,
so it cannot fail.

Remediation:

- State that ṽ_j trains on Σ_z b̃_j(a',z,M_i,W_i) q̃_j(z|a',W_i) for i ∈ T_j, the fold-j models
  with the pooled β, and predicts on V_j. The same rule applies to every IPSI pseudo-regression.
- Replace M10's witness with a deterministic dependency test. Perturb Y (and M) on V_j and assert
  that fold j's û_j and ṽ_j predictions, before the pooled tilt, are unchanged; the mutation must
  change them.

### 5. minor: the SE-ratio sizing constant is misstated, and the 18-row static family is not computed

Evidence: Appendix B says c = 0.55 reproduces the guide's 0.16, 0.80 and 0.95. It gives 0.075,
0.770 and 0.959, and the c values that fit are 0.508, 0.527 and 0.572 (`sizing.py`). The static
`interval_calibration` has 6 rows × 3 scenarios = 18 rows. At R = 3600 its family pass is 0.964
at c = 0.55 and 0.949 at c = 0.572, below the guide's 0.95.

Remediation: compute c in the design test from pilot SE-ratio dispersion, not from the guide's
three points. If c ≥ 0.57, size the static family at R = 4000 (0.981).

### 6. minor: the CPU-hour estimates are scaled from an oracle-learner study

Evidence: `canonical_cde_tmle.py:147-150` uses oracle learners. The raw sklearn nuisance fits of
one static replicate (10 folds, n = 2000, spline h, r and pseudo fits) take 1.27 s
(`timefit.py`), before targeting. The 10.6 CPU-hour figure implies about 1.1 s per whole fit over
roughly 34,000 n = 2000-equivalent fits. The real cost is likely 30-60% higher, which is still
inside the 20 CPU-hour budget.

Remediation: replace the estimate with a cloud smoke rate, as `guide/studies.md` ("Measure
throughput") requires.

### 7. minor: the q-wrong cell is informative, but nothing in the study shows the contrast

Evidence: the plan's u predicts no bias. A Lemma-1 u would give −0.0398 on law S, which is −1.51
SD at n = 2000 (`qwrong_lawS.py`, untargeted-q approximation), far beyond the 0.25 SD limit. The
cell can therefore tell the two constructions apart, but only if the study runs the alternative.

Remediation: add a Lemma-1-u mutation arm to the q-wrong cell, as a must-fail control. Record the
predicted bias in the design test. This turns the "documented difference from medoutcon" into
Python evidence.

### 8. minor: the FAMILY_THEORY entry conflicts with "no SupportKey"

Evidence: `test_sweep_coverage.py:132` adds every FAMILY_THEORY key to the sweep universe as
`family:<id>`. `covered()` (`:162-180`) finds families only through `config.support_key`, which
mediation will not have. `test_support_rows.py:703-706` asserts that the anchors without an
evidence row are exactly {mtp, tilt}. The dose-response pattern the plan copies has no
FAMILY_THEORY entry.

Remediation: drop the FAMILY_THEORY entry, as dose-response does, or name the universe change and
the evidence.md row the entry needs.

### 9. minor: the docs page list is incomplete

Evidence: section 7 omits several pages:

- `docs/technical-reference/method-evidence/validation-grid.md`, which is gated by
  `test_method_evidence.py:3273` and is where CLAUDE.md says a shipped method is validated.
- `docs/technical-reference/scope-and-refusals.md`, which needs the new refusals.
- The user-guide pages `plots.md`, `assessment.md`, `sensitivity.md` and `refutation.md`.

`natural-extension-verdicts.md` sits in `docs/technical-reference/`, not the user guide. The
IMPLEMENTATION_GAP X82 codes of section 6 need an X82 part that names mediation, and the roadmap
edits do not list one.

Remediation: add these pages and the X82 roadmap edit to section 7.

### 10. minor: two source locators are wrong or vague

Evidence: "[1] section 4.3 (non-binary Z, p.11-12)" (lines 21 and 79) does not exist in arXiv v2;
the remark is the last paragraph of section 4.2, p.11. 2.2 cites [2]'s IPSI EIF as "main text
section on efficiency".

Remediation: cite [1] section 4.2, p.11 (arXiv). Cite [2] Theorem 2 and Lemma 3 (arXiv), which
are published Theorem 3.1 and Lemma 3.4.

### 11. minor: the IPSI identification omits mediator positivity

Evidence: 2.1 (lines 139-141) gives only 0 < g < 1. [2] A3 (published section 2.3) also needs
p(m|a,w) > 0 and p(m|a,z,w) > 0; H2 = (gδ/h)(q/r) is bounded only if h is.

Remediation: state A3 in the contract and in `_mediation_identification`.

### 12. minor: the joint q-tilt columns are collinear under the iie null

Evidence: when p(m|a',w) = p(m|a*,w), the type-I iie law gives Δu_(1,1) = Δu_(1,0). Both H_Z
columns then carry the mask 1{A=1}/g(1), so in the limit they coincide. The joint Newton solve
becomes near-singular in exactly the cell that tests the null.

Remediation: solve each multi-column tilt in a rank-revealed (QR or SVD) basis, which leaves the
solved scores unchanged. Add a unit test on the iie-null law.

### 13. minor: whether to measure continuous Y, three arms and in-sample fits (check 10g)

Experimental is right for three-arm static effects (same functional, level selection only). It is
also right for cross_fit=False, since Theorem 3 needs cross-fitting or a Donsker class. A bounded
continuous Y is the common use (medoutcon's default), and it goes through a different engine path
(quasi-binomial loss on the rescaled outcome, ratio refused).

Remediation: add one continuous-Y variant of law S to static `interval_calibration`. That is 6
more rows; recompute the family R.

### 14. minor: the assessment table and the IC centring need detail

Evidence: section 6 lists rows as "NOT_APPLICABLE / INVALID_DECLARATION" without saying which
applies, or giving the refusal text. `guide/studies.md` "Design rules" says IC centring must match
the comparator, and medoutcon re-centres the initial EIF.

Remediation:

- Give each assessment row one status and its refusal text.
- In the comparator phase, compare point estimates, plus SEs computed under medoutcon's
  centring.

### Nits

1. The ide = 0 type-I law must also remove the A·M2 term of Y. Say so.
2. In step 8, "each tilt is multi-column" fits the q and b tilts. The v tilts are one column per
   block, on separate pseudo-outcomes.
3. 2.2: give the [2] locator by number (see finding 10).
4. 5.x: name the seed streams of the check and control cells (`guide/studies.md` "Design rules").

## Open questions

1. Biometrika correction asae009: request it through the local research thread. It is not
   blocking, because the enumeration and the closed form agree (my enumeration reproduces the
   plan's correction). The docs must call the defect one of the arXiv supplement, and must not
   cite the correction unread.
2. u construction: confirm. It equals [1]'s u, and it removes the q-alone failure (−0.0173 under
   Lemma 1, 0 under the plan's u). Add the Lemma-1-u control of finding 7.
3. Completed IPSI g covariates: confirm (`ipsi_span.py`). M13 is a valid witness.
4. Refuse other stopping rules: yes.
5. Three-arm static effects and cross_fit=False stay experimental. Measure continuous Y (finding
   13).
6. No proportion-mediated estimand: agree.
7. The names and keys are acceptable.
8. Rewrite X5 in place: agree.
9. F43 for non-binary Z: agree.
10. No tutorial in X5: agree.
11. Do not wait for R1: agree. R1 refuses mediation, and `docs/roadmap.md:2010` still lists it
    as refused.

## Remediation (plan rev 2)

Every finding is adopted; none is rejected. Where the computation that a finding asked for changed
the remedy, the "how" column says so.

| finding | decision | plan section changed | how |
| --- | --- | --- | --- |
| 1 (major) | adopted | 2.4, 4.1, 5.3 | full single and pairwise table by enumeration (the same seven failing pairs as the review); every failing pair has a must-fail cell on law S, including g+q and g+b. With the dropped-covariate learners alone, five pairs predicted below detection after targeting, so most must-fail cells use declared perturbed-oracle nuisances (open question 12) |
| 2 (major) | adopted | 5.1-5.4 | predicted bias in SD units for every robustness cell from the large-n limit of the TMLE on a quadrature grid of law S; exact-law power for each power cell; g_slow constant C = 6.93 with predicted bias per rate and n, r = 1/3 rows gate, r = 1/5 rows read (predicted 0.06-0.24 SD, below the margin) |
| 3 (major) | adopted | 2.2, 2.3, 2.5, 4.2, 5.4 | IPSI EIF per block written out and checked by Gateaux; per-block b, q, ū and g columns; h, r, Δv, Δs, q2 fixed; M18 (ũ held at û); IPSI robustness table by enumeration. The computation shows the g-only failure is ≤ 0.12 SD after the g tilt, so g alone is a reading cell and a no-g-tilt bias cell replaces the SE-ratio control, which would read 1.000 |
| 4 (major) | adopted | 2.3 step 6, 4.1, 4.2 | fold rule for ṽ and every pseudo-regression; M10's witness is now the deterministic fold dependency test |
| 5 (minor) | adopted | 5.1 | c = 0.572 (reproduces the guide's R = 2,400 point, most conservative of the three) with pilot re-estimation; R = 4,000 for the 27-row and 22-row families |
| 6 (minor) | adopted | 5.3, 5.4 | estimate rebuilt from the measured 1.27 s nuisance time and the new cell counts (31 and 42 CPU-h; budgets 60 and 80); a cloud smoke rate replaces it at declaration |
| 7 (minor) | adopted | 5.3, 4.2 (M19) | Lemma-1-u arm added. The TMLE limit with q fitted without A is −0.04 SD (the review's −1.51 is untargeted), so the arm uses q3, predicted +0.68 SD, against 0.00 under the plan's u |
| 8 (minor) | adopted | 3.4 | no FAMILY_THEORY entry, as dose response |
| 9 (minor) | adopted | 7 | validation-grid, scope-and-refusals, plots, assessment, sensitivity and refutation pages; natural-extension-verdicts placed in technical-reference; X82 part L added |
| 10 (minor) | adopted | 0, 1, 2 | [1] non-binary Z cited as section 4.2, p.11 (arXiv); [2] cited by published number throughout |
| 11 (minor) | adopted | 2.1, 3.1 | A3 in the contract and in `_mediation_identification` |
| 12 (minor) | adopted | 2.3 step 9, 4.1 | rank-revealed solve; unit test on the iie-null law |
| 13 (minor) | adopted | 1, 5.2, 5.3, 9 | S-cont variant, 6 rows; family recomputed to 27 rows |
| 14 (minor) | adopted | 6, 5.5 | one status and refusal text per assessment row; comparator phase compares SEs under medoutcon's centring |
| nit 1 | adopted | 5.2 | null-ide removes A and A·M2 from Y |
| nit 2 | adopted | 2.3 step 8 | q and b tilts multi-column; v tilts one column per block |
| nit 3 | adopted | 2.2 | [2] Theorem 3.1 and Lemma 3.4 |
| nit 4 | adopted | 5.3, 5.4 | named seed streams |
