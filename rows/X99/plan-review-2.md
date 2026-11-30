# X99 plan review 2 (rev 2)

**Verdict: amend then implement.**

Read: plan rev 2, `rows/X99/plan.md` and `rows/X99/design_numbers.py` at plans `0d53e0f0`, and
`git diff df87ebab 0d53e0f0 -- rows/X99/plan.md rows/X99/design_numbers.py`, against review 1
(`rows/X99/plan-review.md` at `0d53e0f0`) and its remediation table. Code at cleverly-tmle
`0950da67`. This is a narrow repeat review: only the fixes and the sections they touched.

Counts: **0 blockers, 4 majors, 4 minors, 2 nits.**

The stage-A weight fix (M1), the fold-wise stage B (M2), the censoring-free SNM law (M5) and the
double-robustness argument that replaced review 1's M4 witness all hold. The majors are:

- one of the new mutations cannot fail as written (M14);
- the new joint-Wald rule is stricter than the repository's calibration band, and its pass
  probability is computed only at exactly nominal size;
- the new law El cannot be built;
- the learned stage B of N-sl has a library that cannot fit its target.

## Review 1 findings: fix verdicts

| finding | fix verdict | note |
| --- | --- | --- |
| M1 | correct and complete | The MSM weight $h$ is read in three places only, none of them a learner: the stacked loss weight `weights * model.weights[:, k] * counterfactual` (`longitudinal/msm.py:706`), the projection (`:974`) and the curve (`weighted_design`, `:1051`). `prepare_node` uses the cumulative mechanism only in `_counterfactual_weight`, which is the loss weight (`sequential.py:3916-4065`, the `cumulative` reads at `:4053-4063`). Every learner, including the mechanism learners at `sequential.py:1899`, `:2710` and `:3091`, takes `data.weights`, which stays $w^{obs}$. So $\kappa$ reaches the stage-A loss and the curve, and nothing else. The plan's anchor `msm.py:715` should be `:706` (n10) |
| M2 | correct; one test detail (m7) | It matches the shipped pass. `untargeted_fold_recursions` (`sequential.py:5607-5745`) runs each fold's recursion on its training rows and stitches the held-out rows. The pooled pass then takes the stitched values as initials and the targeted later value as the pseudo-outcome (`longitudinal/msm.py:788-817`). Stage B does the same: $F^{(k)}$ comes from fold $k$'s untargeted models only, its regressions run on fold $k$'s training rows, and the pooled solve starts from $F_n$. `keep_first` is new: the existing `arm_nodes` and `fold_arm_predictions` admit only the horizon node (`sequential.py:5195-5201`). M18 needs the censoring before $t$ perturbed on the held-out rows (the out-of-fold $\hat\pi$ of fold $k$'s training rows is fitted on rows that include fold $k$'s held-out rows), and B13 does perturb it. M19 breaks fold purity through the pooled $\varepsilon$ |
| M3 | incomplete (M1 below) | M15, D-$\pi$ and D-R can fail, and branches (i) and (ii) of B11 are exact (command 3: the correct weight gives error 0 with main-terms stage-B regressions). **M14 cannot fail**: a constant logit shift is absorbed exactly by the intercept of $\varphi$ |
| M4 | correct; one clause cannot fail (m6) | The double-robustness argument is right. With $\pi$ right and the scores solved on an exact law, the mean of $R^*_1$ is the IPCW mean of $F_n$, so a windowed (wrong) stage-B regression leaves B1 exact. Command 3 shows the same with a wrong stage-B regression. M16 at oracle $g$, $\pi$ fails B2: at $s = 3$ the order-1 window holds $W, L_2, L_3, A_1..A_3$ and not $L_1$ (`window_arm_start`, `data.py:3244-3254`), while $F = w(1, L_1)\gamma_4$ reads $L_1$ directly. The B1 clause under a "wrong" $\hat\pi$ uses a model that is not wrong on Mk4 |
| M5 | correct | `make(cens=False)` sets $C_2 = C_3 = 1$, and $C_1 = 1$ because `pre_censor=False`, so P0 is censoring-free. `_refuse_design` (`structural.py:1636-1653`) refuses competing, survival, repeated, censoring (`:1645`), held, known-mechanism, Markov and mixed designs, and P0 is none of them. P0's $\beta_2$ equals P's (command 1) |
| m6 | correct | node-1 $W$ coefficient 0.2071; every number that the law change moved was updated (property 1, the P row, B3, B6, B8, C-pre, C-V). The C-later ratio is now 0.100-0.105, which still reads "0.10-0.11" |
| m7 | correct | |
| m8 | correct | `policy_frame` never holds $A_t$ (`data.py:3380-3400`). It reads the unwindowed `history_names` (`:3296-3312`), so it is right under `markov_order` too |
| m9 | correct | $(-0.64, 0.03, 0.59)$ SD reproduced |
| m10, m11 | correct | |
| m12 | the R and pass numbers reproduce; the Wald rule is unsound (M2 below) | |
| m13 | correct | the `missing` values match the LTMLE rule (`_support.py:1536-1543`) |
| m14, m15, m16 | correct | |
| m17 | the product factor is correct; law El cannot be built (M3 below) | |
| n1, n2, n3 | correct | |
| n4 | the comparison is right, but the stated difference is wrong (n9) | |

## Commands

1. `cd /tmp/claude-0/x99review2 && time .venv/bin/python design_numbers.py` (a copy of the plans
   file at `0d53e0f0`)

   ```text
   P beta2 [ 0.22   -0.0355 -0.0513] beta2 at w=1 [ 0.1968 -0.0381 -0.0222] beta1 [0.0903 0.2071]
     IC sd [2.829 3.156 3.138] SE ratio with later-node terms dropped [0.105 0.1   0.1  ]
   Q beta2 [ 0.22   -0.0355 -0.0513] beta2 at w=1 [ 0.1968 -0.0381 -0.0222] beta1 [0.0903 0.2071]
     IC sd [3.431 3.766 3.765] SE ratio with later-node terms dropped [0.101 0.102 0.094]
     complete-case bias [-0.0348  0.0017  0.0353] bias/SD n=4000 [-0.64  0.03  0.59]
   P0 (no censoring) beta2 [ 0.22   -0.0355 -0.0513] (censoring does not move the truth)
   C-V node-2 bias [-0.0431 -0.0002  0.0257] bias/SD n=4000 [-0.96 -0.    0.52]
     anchor 0.80 at 1600: R=4000 row 0.99957 family of 42 SE-ratio rows 0.982
     anchor 0.80 at 1600: R=4400 row 0.99987 family of 42 SE-ratio rows 0.994
     anchor 0.95 at 2400: R=4000 row 0.99896 family of 42 SE-ratio rows 0.957
     anchor 0.95 at 2400: R=4400 row 0.99964 family of 42 SE-ratio rows 0.985
     joint Wald size rule (99% Clopper-Pearson inside [0.03, 0.07]) R=4000: 0.9967, 7 rows 0.977
     joint Wald size rule (99% Clopper-Pearson inside [0.03, 0.07]) R=4400: 0.9986, 7 rows 0.990
   Gateaux check on law Q: 212 support points, max abs gap 3.552713678800501e-14
   real 0m10.287s  (user 0m2.665s)
   ```

   Every plan number reproduces. The family is $0.994 \times 0.990 = 0.984$ and
   $0.985 \times 0.990 = 0.975$, and R = 4,000 gives $0.957 \times 0.977 = 0.935$. The wall time
   was 10 s on a shared machine, with 2.7 s of user time.

2. M14 on law Q, node 2, exactly (`/tmp/claude-0/x99review2/m14.py`, which imports
   `design_numbers`). Stage A's node-3 initial is the true $\bar Q_3$ shifted on the logit
   scale. The per-cell logistic fluctuation has design $\varphi_2 = (1, L_2, A_1)$ and loss weight
   $w\kappa$ (correct) or $w$ (M14), solved on the sub-panel law. Node 2 is exact, and the result
   is projected on the full law.

   ```text
   shift logit + 0.3 (the plan's M14):
   correct (w*kappa) node-2 error [ 0. -0. -0.] in SD at n=4000 [ 0. -0. -0.]
   M14 (w only) node-2 error [ 0. -0. -0.] in SD at n=4000 [ 0. -0. -0.]
     (both solve to epsilon = (-0.300, 0, 0) in each cell)
   shift logit + 0.3 + 0.4 W:
   correct (w*kappa) node-2 error [ 0. -0.  0.] in SD at n=4000 [ 0. -0.  0.]
   M14 (w only) node-2 error [-0.007002  0.001684  0.003717] in SD at n=4000 [-0.129  0.028  0.062]
   ```

3. M15 and branch (ii) on law Q, node 2, exactly (`/tmp/claude-0/x99review2/m15.py`). The 9
   stage-B components are $w\varphi\gamma_2$ and $\mathrm{vech}(w\varphi\varphi^\top)$, each with a
   main-terms linear initial on $(1, W, A_1)$ among $C_1 = 1$. Each takes an intercept logistic
   fluctuation on its observed range, with loss weight $C_1/\pi_1$ (correct) or $C_1$ (M15:
   $\bar\pi_0 \equiv 1$).

   ```text
   component 2 initial outside its observed range, clipped: {(0, 0): -0.0138, (0, 1): 0.905, (1, 0): 0.0329, (1, 1): 0.9518}
   component 5 initial outside its observed range, clipped: {(0, 0): -0.0587, ...}
   component 7 initial outside its observed range, clipped: {(0, 0): -0.0556, ...}
   component 8 initial outside its observed range, clipped: {(0, 0): -0.0587, ...}
   correct C1/pi1 node-2 error [-0.  0.  0.] SD units [-0.  0.  0.]
   M15 C1 only node-2 error [-0.014146 -0.00326   0.014511] SD units [-0.261 -0.055  0.244]
   initial (untargeted, main terms) error [-0.013689 -0.00297   0.013413]
   ```

4. Joint-Wald pass probability against the true rejection rate (`/tmp/claude-0/x99review2/wald.py`:
   exact binomial, 99% Clopper-Pearson, the plan's band, and the repository's
   `Margins.calibration_coverage = (0.92, 0.98)`, `tests/studies/evidence/registry.py:59`):

   ```text
   R=4400 true rate 0.05:  plan band [0.03,0.07] row 0.9986 x7 0.990 | shipped [0.92,0.98] row 1.000000 x7 1.0000
   R=4400 true rate 0.053: plan band row 0.9810 x7 0.874 | shipped row 0.999998 x7 1.0000
   R=4400 true rate 0.055: plan band row 0.9301 x7 0.602 | shipped row 0.999975 x7 0.9998
   R=4400 true rate 0.058: plan band row 0.7277 x7 0.108 | shipped row 0.999214 x7 0.9945
   R=4400 true rate 0.06:  plan band row 0.5164 x7 0.010 | shipped row 0.995100 x7 0.9662
   R=4000 true rate 0.05:  plan band row 0.9967 x7 0.977 | shipped row 1.000000 x7 1.0000
   ```

   The size of a $\chi^2_{df}$ Wald test at 0.05 when every SE is understated by the factor $r$
   (`python -c` with `scipy.stats.chi2`; columns $r = 0.97, 0.98, 0.99, 1.00$):

   ```text
   df 2: 0.0597 0.0563 0.0531 0.05
   df 3: 0.0615 0.0574 0.0536 0.05
   df 6: 0.0655 0.0599 0.0548 0.05
   ```

## New findings

### M1 (major). M14 cannot fail: a constant logit shift lies in the span of the fluctuation

**Evidence.** B11 runs M14 "under an initial $\bar Q$ off by `logit + 0.3` at node $t+1$ on Q".
Every $\varphi_t$ includes the intercept, so the stage-A logistic submodel moves the logit by
$\varepsilon^\top\varphi$. It removes a constant shift exactly ($\varepsilon = (-0.3, 0, 0)$ in
each cell) whatever the loss weight. The targeted fit is then exact with and without $\kappa$
(command 2, first block). M14 is the only check on the stage-A $\kappa$ loss weight:

- D-$\pi$ and B11 (i) use saturated $\bar Q$, at which the loss weight is irrelevant;
- N-sl reads it only as a learned-$\bar Q$ bias.

As written, that loss weight therefore has no witness, which review 1's M3 asked for. B2's nonzero-fluctuation
variant uses the same shift, and it still serves B2's purpose ($\varepsilon \ne 0$).

**Remediation.** Make M14's perturbation leave the fluctuation span and correlate with $\kappa$: a
shift that reads a column $\kappa$ reads and $\varphi_t$ does not, for example
`logit + 0.3 + 0.4 W` at node 3 of Q. Then M14 moves the node-2 intercept by $-0.0070$ (0.13 SD),
and the correct construction stays exact (command 2, second block). Have the law module print the
gap and the design test assert it is at least 1e-3.

### M2 (major). The joint-Wald size rule is stricter than the repository's calibration band, and its pass probability is computed only at exact nominal size

**Evidence.** Section 5.4 reads the 7 joint Wald rows by "the 99% Clopper-Pearson interval of the
rejection rate at level 0.05 inside [0.03, 0.07]". The repository reads joint rows by
`simultaneous_coverage_verdicts`. That function holds the exact coverage interval inside
`Margins.calibration_coverage = (0.92, 0.98)` (`tests/studies/evidence/property_verdicts.py:872-935`,
`registry.py:59`), so it allows rejection rates of 0.02 to 0.08. Neither the guide (`guide/studies.md`
"Sizing") nor the plan gives a source for [0.03, 0.07]. `design_numbers.pass_probabilities`
evaluates the rule only at a true rate of exactly 0.05. Yet a 2% SE understatement, well inside the
SE-ratio band [0.93, 1.07], gives a 3-df size of 0.057. A 6-df Wald test (K-cf's node 2) reaches
0.060 (command 4). At R = 4,400 the 7 Wald rows then pass together with probability 0.60 at 0.055,
0.11 at 0.058 and 0.01 at 0.060. So the family figure 0.975-0.984 holds only for exact size: a
correct estimator whose SE ratio is 0.98 would likely put a red Wald row in the registered study.

**Remediation.** Read the joint Wald rows by the shipped rule (`calibration_coverage`, through
`simultaneous_coverage_verdicts` or the same interval), or derive a band from the SE-ratio
tolerance and state its source. Recompute the family figure at the size implied by the SE-ratio
band edges, not only at 0.05. With the shipped band the 7 rows pass with probability at least 0.994
up to a true rate of 0.058 (command 4). The SE-ratio rows alone give 0.957 at R = 4,000 from the 2,400
anchor (command 1), so R = 4,000 may again meet the 0.95 rule: re-derive R and the budget.

### M3 (major). Law El cannot be built: `eliminate=` needs a competing-risk outcome, and Q has an end-of-study outcome

**Evidence.** Section 4 defines El as "Q with a competing absorbing event at node 1, declared in
`eliminate=`". `LongitudinalData.eliminating` raises `DataError("eliminate= prevents competing
causes, and this fit declares none ...")` unless `is_competing` (`data.py:2963-3005`). Q's outcome
is a single end-of-study $Y$. After elimination with one cause left, the data become a single-cause
survival fit (`data.py:3031-3050`). El therefore has no end-of-study form. It carries B1's
eliminated-cause row and M17, the only witness for review 1's m17. This is the same kind of defect
as review 1's M5.

**Remediation.** Define El as V (the survival law) with a second cause at node 1, whose hazard reads
$(W, A_1)$, declared in `eliminate=`. Report the risk of the remaining cause at node 3, with the
truth and the M17 gap from the law module. Keep B1 and M17 on it as planned (PR 3).

### M4 (major). N-sl's stage-B library cannot fit the stage-B target, so the pre-node remainder is first order and the plug-in SE is not justified in the one learned stage-B cell

**Evidence.** Law N puts $\sin(\pi W_1)$ and $W_1^2$ terms in $Y$ and $A_2$ (table 5.2). At node 2
the stage-B target is $E[F(H_2) \mid W_1, W_2, A_1]$ with $F \ni w\varphi\gamma_2$. The blip
$\gamma_2$ is a probability-scale contrast of an outcome that reads $\sin(\pi W_1)$, so the target
carries it nonlinearly. N-sl's stage-B `pseudo_learner` is "a Super Learner of main-terms and
degree-2 linear regressions" (section 5.3), and no member can represent $\sin(\pi W_1)$. On
$U(-1, 1)$ the best quadratic leaves 39% of its variance:
$1 - (3/\pi)^2 (1/3) / (1/2) = 0.39$. The pre-node $\hat\pi$ (degree-2 logistic) is correctly
specified, so the point stays consistent by stage B's double robustness. But
$\mathcal R_{\mathrm{pre}} = E[(\pi_0/\hat\pi - 1)(R_0 - R_\infty)]$ is then
$O_p(n^{-1/2})$, not $o_p(n^{-1/2})$, and section 2.6's product-rate premise fails for this cell.
The estimator gains a $\hat\pi$-estimation term that the boxed curve omits, so the curve variance
is generally conservative. The SE-ratio rows can then fall below 0.93 with no code defect, or
pass by a margin the cell does not explain. N-sl is the only cell with a learned stage B, which
was the point of review 1's M2.

**Remediation.** Give the stage-B `pseudo_learner` a member that can fit the target, such as the
same shallow regularized booster that $\bar Q$ uses, or a spline basis in $W_1$. Have the design
test compute, by Gauss-Legendre on N, the $L_2$ error of the library's limit for each component,
and require it to be small enough that the limiting SE ratio is within 0.01 of 1. If the cell should
also test a misspecified stage B, add that as a separate robustness cell whose bias, not SE ratio,
is gated (as D-R).

### m5 (minor). The stage-B initials need a bound rule: a linear initial leaves its component's range

Section 2.5 scales each component "to [0, 1] by its own observed range (the shipped `OutcomeScaler`
rule)" and fluctuates on the logit scale. A linear-regression initial need not lie in that range.
On Q with the main-terms initials of B11 (ii) and D-R, 4 of the 9 components fall outside it
(command 3). The logit is then undefined. State the range (for example the union of $F_n$ and every
$F^{(k)}$ on the rows at risk) and clip $R^0_s$ into it with the `q_bounds` margin, as the shipped
pass bounds its initials. Double robustness survives the clip: command 3's correct-weight error is
0 with clipped initials.

### m6 (minor). M16's B1 clause under a "wrong $\hat\pi_{<4}$" uses a correct model

B19 makes $\hat\pi$ wrong as "main terms without $A_{s-1}$". Mk4's $C_s$ reads $(W, L_s, A_s)$, so
dropping $A_{s-1}$ from the windowed design ($W, L_{s-1}, L_s, A_{s-1}, A_s$) leaves the true model,
and B1 under M16 stays exact. B2 at oracle nuisances still catches the window, so the defect is
covered, but this clause cannot fail. Drop $A_s$ (or $W$) instead, as B11 (i) drops $A_1$ on Q.

### m7 (minor). B13's perturbation also moves the sub-panel's weight renormalisation

To catch M18, B13 has to perturb the censoring before $t$ on fold $k$'s held-out rows. That changes
which rows enter the sub-panel, and `subset` renormalises the observation weights to mean one over
the selected rows (`data.py:2515-2580`). Under non-uniform $w^{obs}$, fold $k$'s training weights
are then rescaled by a scalar that depends on held-out data. An unpenalised GLM is invariant to that
scalar; a penalised or tree learner is not, so "unchanged to 1e-12" can fail for the correct
construction. Run B13 with uniform $w^{obs}$ or unpenalised GLM learners, or perturb in a way that
keeps the sub-panel's weight sum. Compare `fold_first[k]` on the training rows, which both
sub-panels hold. Say that the scalar is a fixed-dimension index, harmless to section 2.6.

### m8 (minor). The thresholds of the new mutations are asserted, not computed

M14, M15, M16 and M17 each assert "at least 1e-3", but `design_numbers.py` computes none of them.
That is how M14 shipped with a gap of zero (M1). This review computed two of them: M15 is 0.014
(command 3), and M14 with the remediated shift is 0.0070 (command 2). Have the law module compute
every mutation gap, and have the design test assert each one against its floor before PR 2, so that
a missed floor leads to a redesign of the law, not to a test edit.

### n9 (nit). B15's stated difference is incomplete

Under `markov_order=1` the windowed `history_design(4)` is $W, L_3, L_4, A_2, A_3$
(`window_arm_start`, `data.py:3244-3254`). It differs from `full_history_design(4)` by $L_1$, $L_2$
and $A_1$, not only by "the $L_1$ column".

### n10 (nit). An anchor and a subscript

The stage-A loss weight is `longitudinal/msm.py:706`, not `msm.py:715` (section 2.5 step 5; `msm.py`
is ambiguous there). In stage B's $F^{(k)}$, "$\bar Q^{(k)r_t}_t$" should read "$\bar Q^{(k)r}_t$".

## Scratch

`/tmp/claude-0/x99review2/m14.py`, `m15.py` and `wald.py` hold commands 2-4. They import a copy of
`design_numbers.py` at `0d53e0f0`.

## Remediation (plan rev 3)

All 10 findings adopted; none rejected.

| finding | outcome | sections changed | note |
| --- | --- | --- | --- |
| M1 | adopted | 4 (B11) | M14's node-3 initial is now `logit + 0.3 + 0.4 W`; gap $-0.0070$ (0.13 SD) and constant-shift gap 0, both from `design_numbers.m14_gap` |
| M2 | adopted | 5.4, 5.5, `design_numbers.pass_probabilities` | Wald rows are read by `simultaneous_coverage_verdicts` / `calibration_coverage`. At nominal size R = 4,000 would pass the 0.95 rule (0.957), but at a uniform $r = 0.98$ the 7 Wald rows pass jointly only 0.937 there and 0.962 at 4,400, so R stays 4,400. The design test recomputes the figure at the pilots' $r$ and raises R if needed. The SE-ratio band edges ($r = 0.93$, size 0.088-0.098) cannot pass any band of the shipped rule, so they set no R |
| M3 | adopted | 4 (El) | El is V with a second cause at node 1, hazard on $(W, A_1)$, eliminated; it reports the remaining cause's risk at node 3 |
| M4 | adopted | 2.6, 5.3 (N-sl), 5.6 | stage-B library gains a cubic B-spline member in $W_1$ (leaves $1.3 \times 10^{-4}$ of $\sin(\pi W_1)$'s variance; the quadratic leaves 0.39) and the booster; design-test bound on the limiting SE ratio (within 0.01); the plug-in SE is justified because $\hat\pi$ is a correctly specified parametric model, so $\mathcal R_{\mathrm{pre}} = o_p(n^{-1/2})$ once stage B is $L_2$-consistent; budget 171 CPU-h (214 with contingency) |
| m5 | adopted | 2.5 stage B | fixed range from $F_n$ and every $F^{(k)}$; clip into $[10^{-3}, 1 - 10^{-3}]$, share reported; double robustness checked by `m15_gap` (error 0) |
| m6 | adopted | 4 (B19) | wrong $\hat\pi$ drops $A_s$ |
| m7 | adopted | 2.6, 4 (B13) | uniform $w^{obs}$, plus non-uniform with unpenalised GLMs; compared on training rows; scalar named as a fixed-dimension index |
| m8 | adopted | 4 (B11), `design_numbers.py` | M14 and M15 gaps computed (`m14_gap`, `m15_gap`); every mutation gap computed by the law module and asserted by the design test before its PR |
| n9 | adopted | 4 (B15) | $L_1$, $L_2$, $A_1$ |
| n10 | adopted | 2.5 | `longitudinal/msm.py:706`; $\bar Q^{(k)r}_t$ |
