# X99 plan review 3 (rev 3)

**Verdict: amend then implement.**

Read: plan rev 3, `rows/X99/plan.md` and `rows/X99/design_numbers.py` at plans `4b383bc9`, and
`git diff 0d53e0f0 4b383bc9 -- rows/X99/plan.md rows/X99/design_numbers.py`, against review 2
(`rows/X99/plan-review-2.md` at `4b383bc9`) and its remediation table. Code at cleverly-tmle
`0950da67`. This is a narrow repeat review: only the rev 3 fixes and what they touched.

Counts: **0 blockers, 4 majors, 4 minors, 1 nit.**

Every number that rev 3 quotes reproduces (commands 1-2). The M14 witness, El's legality, the spline
fit of $\sin(\pi W_1)$, B19's wrong censoring model and B13's renormalisation all hold. The majors
concern the joint-Wald sizing and the stage-B clip:

- at the SE scale $r = 0.98$ that rev 3 sizes R for, the SE-ratio rows fail, not the Wald rows;
- the pilot rule that raises R is inverted and too noisy to resolve the $r$ it acts on;
- section 5.5 names in advance a cause for a red Wald row that the numbers rule out;
- the new clip breaks the exactness of B11 (i), the $R$-right half of double robustness.

## Review 2 findings: fix verdicts

| finding | fix verdict | note |
| --- | --- | --- |
| M1 | correct and complete | `m14_gap(0.4)`: M14 error $(-0.007002, 0.001684, 0.003717)$, $(-0.129, 0.028, 0.062)$ SD; the correct construction's error is $1.1 \times 10^{-16}$, and `m14_gap(0)` gives $5.6 \times 10^{-17}$ for both (commands 1, 3). $W$ enters $\kappa = 1/P(C_1 \mid W, A_1)$ and not $\varphi_2 = (1, L_2, A_1)$. B11 is an exact-law test, so its power does not depend on R. The gap is 7 times the 1e-3 floor and $10^{7}$ times B1's 1e-9 tolerance. No finding |
| M2 | rule identified correctly; the sizing built on it is wrong (new 1-3, 8) | `simultaneous_coverage_verdicts` (`tests/studies/evidence/property_verdicts.py:872-935`) reads a positive-role joint cell by `coverage.within(*margins.calibration_coverage)`. The interval is the Clopper-Pearson interval at `Margins.confidence_level = 0.99` (`performance.py:196`, `inference.py:67-80`, `registry.py:35, 59`). `_wald_band_pass` computes the same interval on the rejection count, which is the complement and gives the same interval. `WALD_DF = (5,5,7,8,7,5,5)` matches the cells' coefficient counts (sum 42). The quoted 0.957, 0.937, 0.962, 0.981, 0.990, 0.758, 0.958 and the sizes 0.061 and 0.088-0.098 all reproduce (commands 1-2) |
| M3 | legal; one witness lost (new 5) | V with a second cause is a competing-risk fit, so `eliminating` passes its `is_competing` check (`data.py:3000`). It eliminates one of two causes, leaving the single-cause survival fit (`data.py:3031-3050`). A cause with events only at node 1 is allowed: nodes 2 and 3 become `no_competing_nodes`, with the factor exactly 1 (`sequential.py:410-430`). M17 can still fail. But V has $C_1 \equiv 1$, so El's product has a trivial censoring half |
| M4 | numbers and theory correct; the bound and the member need specifying (new 7) | `sine_miss`: quadratic 0.392, spline $1.30 \times 10^{-4}$ (command 1). The argument is right: a root-$n$ $\hat\pi$ times an $L_2$-consistent $R$ gives $\mathcal R_{\mathrm{pre}} = o_p(n^{-1/2})$. The spline member is not a shipped learner, and section 3 does not include it. The 90 s rate is plausible: one shallow booster fit at $n = 3600$ takes 34-57 ms, so 540 stage-B booster fits take 19-31 s (command 5) |
| m5 | incomplete (new 4) | the clip keeps the $\pi$-right branch exact ($9 \times 10^{-17}$, command 3) and breaks the $R$-right branch |
| m6 | correct | Mk4's $A_s$ reads $(W, L_s, A_{s-1})$, so $A_s$ is not a function of the other window columns, and the $C_s$ model without it is wrong |
| m7 | correct | `GLM` is unpenalised Newton from zero with a step tolerance (`learners/glm.py:76-135`). A scalar weight scales the gradient and the Hessian alike, so the iterates are the same |
| m8 | partly (new 6) | M14 and M15 are computed. M16, M17 and B19's B1 gap under a wrong $\hat\pi$ are not, and the assertion is placed in the PR 4 design test, after the PRs that ship those mutations |
| n9 | correct | |
| n10 | correct | `longitudinal/msm.py:706` is the stacked loss weight; $\bar Q^{(k)r}_t$ fixed |

## Commands

Scratch: `/tmp/claude-0/x99review3` (`design_numbers.py` is the plans file at `4b383bc9`).

1. `cd /tmp/claude-0/x99review3 && time /home/user/cleverly-tmle/.venv/bin/python design_numbers.py`

   ```text
   P beta2 [ 0.22   -0.0355 -0.0513] beta2 at w=1 [ 0.1968 -0.0381 -0.0222] beta1 [0.0903 0.2071]
     IC sd [2.829 3.156 3.138] SE ratio with later-node terms dropped [0.105 0.1   0.1  ]
   Q beta2 [ 0.22   -0.0355 -0.0513] beta2 at w=1 [ 0.1968 -0.0381 -0.0222] beta1 [0.0903 0.2071]
     IC sd [3.431 3.766 3.765] SE ratio with later-node terms dropped [0.101 0.102 0.094]
     complete-case bias [-0.0348  0.0017  0.0353] bias/SD n=4000 [-0.64  0.03  0.59]
   P0 (no censoring) beta2 [ 0.22   -0.0355 -0.0513] (censoring does not move the truth)
   C-V node-2 bias [-0.0431 -0.0002  0.0257] bias/SD n=4000 [-0.96 -0.    0.52]
     R=3600: 7 Wald rows at nominal size 1.0000; anchor 1600: row 0.99867, 42 rows 0.946, family 0.946; anchor 2400: row 0.99711, 42 rows 0.886, family 0.886
     R=4000: 7 Wald rows at nominal size 1.0000; anchor 1600: row 0.99957, 42 rows 0.982, family 0.982; anchor 2400: row 0.99896, 42 rows 0.957, family 0.957
     R=4400: 7 Wald rows at nominal size 1.0000; anchor 1600: row 0.99987, 42 rows 0.994, family 0.994; anchor 2400: row 0.99964, 42 rows 0.985, family 0.985
     R=4000, 7 Wald rows when every SE is scaled by r: r=0.93: 0.000, r=0.96: 0.000, r=0.97: 0.230, r=0.98: 0.937, r=1.02: 1.000, r=1.03: 1.000, r=1.04: 0.980, r=1.07: 0.000
     sizes at r=0.98 by df: {5: np.float64(0.0592), 7: np.float64(0.0606), 8: np.float64(0.0613)}
   M14 on Q node 2, initial logit+0.3+0.0W: correct error [ 0.  0. -0.], M14 error [ 0.  0. -0.] ([ 0.  0. -0.] SD)
   .../design_numbers.py:222: RuntimeWarning: xtol=0.000000 is too small, no further improvement in the approximate solution is possible.
   M14 on Q node 2, initial logit+0.3+0.4W: correct error [ 0. -0. -0.], M14 error [-0.007002  0.001684  0.003717] ([-0.129  0.028  0.062] SD)
   M15 on Q node 2 (branch ii): correct error [-0.  0.  0.], M15 error [-0.014146 -0.00326   0.014511] ([-0.261 -0.055  0.244] SD); untargeted [-0.013689 -0.00297   0.013413]; components clipped [2, 5, 7, 8]
   sin(pi W1) variance left: quadratic 0.392, cubic B-spline (3 interior knots) 1.30e-04
   Gateaux check on law Q: 212 support points, max abs gap 3.552713678800501e-14
   real 0m2.865s  user 0m3.745s
   ```

2. `wald3.py`: the Wald figures rev 3 quotes at other R and $r$, the $r$ at which each df's size
   reaches 0.08, the pilot precision of $\hat r$, and the R that the raise rule would pick
   (`time .venv/bin/python wald3.py`, 63 s).

   ```text
   R=4400 r=0.98: 7 Wald rows 0.962
   R=4800 r=0.98: 7 Wald rows 0.981
   R=5200 r=0.98: 7 Wald rows 0.990
   R=4400 r=0.975: 7 Wald rows 0.758
   R=6000 r=0.975: 7 Wald rows 0.958
   R=4000 r=0.98: 7 Wald rows 0.937
   R=4400 r=1.0: 7 Wald rows 1.000
   size at r=0.93 by df {5: 0.0882, 7: 0.0952, 8: 0.0984}
   df 5: size 0.08 at r=0.9426; size 0.075 at r=0.9508
   df 7: size 0.08 at r=0.9498; size 0.075 at r=0.9570
   df 8: size 0.08 at r=0.9525; size 0.075 at r=0.9593
   pilot R=400: SD of r-hat ~ 0.0354
     simulated SD of sample SD 0.0353; P(r-hat<0.975 | r=1) 0.249; P(<0.96) 0.133
   r-hat=0.99: first R (<=40000) with 7 Wald rows >=0.95: 4400
   r-hat=0.98: first R (<=40000) with 7 Wald rows >=0.95: 4400
   r-hat=0.975: first R (<=40000) with 7 Wald rows >=0.95: 6000
   r-hat=0.97: first R (<=40000) with 7 Wald rows >=0.95: 9200
   r-hat=0.965: first R (<=40000) with 7 Wald rows >=0.95: 16800
   r-hat=0.96: first R (<=40000) with 7 Wald rows >=0.95: None
   ```

3. `fam.py`: the SE-ratio rows at a true ratio $r$, under the same normal model that
   `pass_probabilities` fits to each guide anchor. The estimate $\hat r \sim N(r, s/\sqrt R)$ and
   the row passes when $\hat r \pm z_{0.995} s/\sqrt R$ lies in $[0.93, 1.07]$. The family is
   computed at $r = 0.98$, followed by the first R that reaches 0.95
   (`time .venv/bin/python fam.py`, 2.8 s).

   ```text
   R=4400 r=0.98 anchor 1600: SE-ratio row 0.97688 (at r=1 0.99987), 42 rows 0.374, 7 Wald 0.962, family 0.360
   R=4400 r=0.98 anchor 2400: SE-ratio row 0.96493 (at r=1 0.99964), 42 rows 0.223, 7 Wald 0.962, family 0.215
   R=4800 r=0.98 anchor 1600: SE-ratio row 0.98597 (at r=1 0.99996), 42 rows 0.552, 7 Wald 0.981, family 0.542
   R=4800 r=0.98 anchor 2400: SE-ratio row 0.97757 (at r=1 0.99988), 42 rows 0.386, 7 Wald 0.981, family 0.378
   R=5200 r=0.98 anchor 1600: SE-ratio row 0.99161 (at r=1 0.99999), 42 rows 0.702, 7 Wald 0.990, family 0.695
   R=5200 r=0.98 anchor 2400: SE-ratio row 0.98585 (at r=1 0.99996), 42 rows 0.550, 7 Wald 0.990, family 0.544
   first R (multiple of 400) with family >= 0.95 at r=0.98, rows independent:
     anchor 1600: R=6800 family 0.960
     anchor 2400: R=7200 family 0.951
   ```

   The r = 1 column reproduces `pass_probabilities` (0.99987, 0.99964), so this is the same model.

4. `clip_i.py`: B11 (i) on Q at node 2, with saturated stage-B initials ($R^0 = E[F \mid W, A_1]$
   exactly) and a wrong $\hat\pi$, under rev 3's clip rule. The plan's wrong model is a logistic
   of $C_1$ on $W$ without $A_1$, fitted on the law. The script then repeats the fit with the range
   padded (`.venv/bin/python clip_i.py`).

   ```text
   scaled ER range per component (min,max): [(0.150708, 0.878754), (0.007375, 0.58015), (0.0, 0.966743), (0.0, 1.0), (0.300111, 0.731059), (0.0, 1.0), (0.300111, 0.731059), (0.0, 0.731059), (0.0, 1.0)]
   branch (i), saturated initials, wrong pi (weight 1), clip margin 0.001: node-2 error [ 3.815e-05 -1.883e-05 -1.627e-05]; components clipped [2, 3, 5, 7, 8]
   branch (i), saturated initials, wrong pi (weight 1), clip margin 1e-06: node-2 error [ 4.e-08 -2.e-08 -2.e-08]; components clipped [2, 3, 5, 7, 8]
   W support [0, 1]
   branch (i), plan's wrong pi (C1 ~ W), clip margin 0.001: node-2 error [ 1.685e-05  1.709e-05 -3.732e-05]
   padded range, branch (i) wrong pi: error [-0.  0.  0.]; clipped []
   ```

   Full-precision correct-construction errors
   (`python -W ignore -c "... d.m14_gap(sw) ... d.m15_gap() ..."`):

   ```text
   0.0 correct max abs 5.551115123125783e-17 M14 max abs 5.551115123125783e-17
   0.4 correct max abs 1.1102230246251565e-16 M14 max abs 0.007001645367279291
   m15 correct max abs 9.020562075079397e-17
   ```

5. `hgb.py`: `HistGradientBoostingRegressor(max_depth=2, max_iter=100, early_stopping=True)` on
   $n = 3600$, three columns. The run was repeated with `OMP_NUM_THREADS=1`.

   ```text
   shallow booster fit, n=3600: 34.4 ms; 9 components x 10 folds x 6 SL fits = 540 fits -> 18.6 s   (1 thread)
   shallow booster fit, n=3600: 56.5 ms; 9 components x 10 folds x 6 SL fits = 540 fits -> 30.5 s   (default)
   ```

## New findings

### 1 (major). At $r = 0.98$ the SE-ratio rows fail, not the Wald rows, so the stated reason for R = 4,400 is false

**Evidence.** Section 5.4 says that "R is set by the Wald rows instead, because a joint Wald test
reads a uniform SE scale $r$ more sharply than the SE-ratio band". It picks R = 4,400 because the
7 Wald rows pass with probability 0.962 at $r = 0.98$. At R = 4,400 the SE-ratio estimate has
Monte Carlo SD $s/\sqrt R \approx 0.011$ (the anchor fit). Its 99% interval therefore lies inside
[0.93, 1.07] only when $\hat r \in [0.959, 1.041]$. A row at a true $r = 0.98$ fails with
probability 0.023-0.035, against $1 - 0.962^{1/7} \approx 0.006$ for one Wald row. All 42
SE-ratio rows pass together with probability 0.22-0.37, and the family 0.22-0.36 (command 3).
Protecting the whole family against $r = 0.98$ takes R = 6,800-7,200. `pass_probabilities`
evaluates the SE-ratio rows only at $r = 1$. The design test, which recomputes "the family figure
at those $r$ with `pass_probabilities`", would therefore report a family figure far too high
whenever $r \ne 1$.

**Remediation.** Choose one convention and apply it to all 49 rows:

- (a) the guide's: size every row at $r = 1$. R = 4,000 already gives 0.957-0.982 (or keep
  4,400 for 0.985-0.994). Drop the $r = 0.98$ argument and say that a cell whose SE is about 2% low
  can turn any of its rows red, which is the bands' purpose.
- (b) declare a design $r^\ast$ with a source, extend `pass_probabilities` to evaluate the SE-ratio
  rows at $r$ (the `pr` of `fam.py`), and re-derive R and the budget. At $r^\ast = 0.98$, N-sl
  alone at R = 7,200 costs $7200 \times 90$ s = 180 CPU-h.

The finding is major rather than a nit because rev 3 records the $r = 0.98$ premise as the reason
review 2's M2 is closed.

### 2 (major). The pilot rule that raises R is inverted, cannot resolve $r$, and can have no solution

**Evidence.** Section 5.4: "The design test estimates $r$ per cell from the pilots (the ratio of the
Monte Carlo SD to the mean SE), recomputes the family figure at those $r$ ... the declaration then
raises R to the first multiple of 400 that meets it." The rule has four defects:

- *It is inverted.* `pass_probabilities` scales each SE by $r$, with size
  $\chi^2_{df}(r^2 q_{0.95})$, so $r$ = SE/SD. The shipped SE ratio is also mean reported SE over
  empirical SD (`performance.py:157`, `inference.coverage_for_se_ratio`). The plan's SD/SE is
  $1/r$. A 2% understatement would then enter as $r = 1.02$, which passes, and R would never be
  raised when it should be.
- *The pilots cannot resolve $r$.* With 400 pilot draws per cell, $\hat r$ has SD 0.035. Yet the
  rule's output changes over $\hat r \in [0.96, 0.99]$: R = 4,400 at 0.98, 6,000 at 0.975, 9,200
  at 0.97 and 16,800 at 0.965 (command 2). At a true $r = 1$, $P(\hat r < 0.975) = 0.25$.
- *There may be no R.* At $P(\hat r < 0.96) = 0.13$ no R exists, because the 8-df size passes 0.075
  at $r = 0.959$ and 0.08 at $r = 0.953$. The rule names no stop for that case.
- *Some things are unspecified.* There is no cap on R or on the budget, and no statement of whether
  the 5-8 coefficients of a cell are pooled. `pass_probabilities()` also takes no per-cell $r$.

**Remediation.** Under convention (a) of finding 1, drop the rule: the pilots then read dispersion
and rate only, as the guide has them. Under (b), define $\hat r$ as SE/SD, pooled over the cell's
coefficients. Act on a declared confidence bound and not on the point estimate. Cap R at a stated
budget. If the bound needs more than the cap, or lies below the $r$ at which the size reaches 0.08,
stop for diagnosis before the declaration instead of raising R. Give `pass_probabilities` an `r`
argument per cell.

### 3 (major). Section 5.5 explains a red Wald row with green SE-ratio rows by the one cause that cannot produce that pattern

**Evidence.** Rev 3 adds: "A red joint Wald row whose cell's SE-ratio rows are green is read as a
uniform SE understatement of that cell, smaller than the SE-ratio band resolves". By finding 1, a
uniform understatement turns SE-ratio rows red first (0.965 per row against 0.994 per Wald row at
$r = 0.98$). The joint Wald row is the study's only test of the off-diagonal covariance: across
nodes (the stack of section 2.3, B12's block-diagonal mutation) and between a node's own
coefficients. A wrong correlation with right diagonals gives exactly the pattern of green SE-ratio
rows and a red Wald row. The declared reading names the opposite cause in advance. Under the
guide's red-cell reading it also invites the row to be excused.

**Remediation.** State that the row stays red and gating. Route it to diagnosis with the
cell's empirical and mean reported correlation matrices of the coefficients. Also report the Wald
size recomputed with the empirical SDs on the diagonal. Allow the scale reading only if the
correlations agree, or drop the sentence.

### 4 (major). The stage-B clip breaks B11 (i): saturated initials of structurally constant components are clipped, so the $R$-right branch is no longer exact

**Evidence.** Rev 3 (section 2.5) scales each component by the data range $[l_j, u_j]$ and clips
the scaled initial into $[10^{-3}, 1 - 10^{-3}]$, stating that "the clip changes only the initial,
so double robustness survives it". That holds in the $\pi$-right direction (`m15_gap`,
$9 \times 10^{-17}$). It fails in the other direction.

Several components of $F = (w\varphi\gamma, \mathrm{vech}(w\varphi\varphi^\top))$ with
$\varphi_2 = (1, L_2, A_1)$ have conditional means that sit exactly at the ends of their range. On
Q, five of the nine (components 2, 3, 5, 7, 8) have $E[F_j \mid W, A_1]$ at a scaled value of
exactly 0 or 1, because $A_1 \in \{0, 1\}$ and $w L_2 A_1 = 0$ when $A_1 = 0$. The saturated,
correct initial of B11 (i) is therefore moved by $\delta(u_j - l_j)$. With the plan's wrong
$\hat\pi$ (logistic of $C_1$ on $W$ alone), the intercept fluctuation cannot undo that move cell by
cell. The node-2 error is $(1.7, 1.7, -3.7) \times 10^{-5}$ (command 4), against B11's "exact to
1e-9", so the correct construction fails its own exact test. The bias is negligible in D-$\pi$
($< 10^{-3}$ SD), so no study verdict is at risk.

**Remediation.** Pad the scaling range beyond the data range, for example $[l_j - 10\delta r_j,
u_j + 10\delta r_j]$ with $r_j = u_j - l_j$. Every value inside the data range then maps into
$(\delta, 1 - \delta)$, so only initials outside the data range are clipped. That restores
exactness in both directions (command 4, last line: error 0, nothing clipped). The clip then
touches only extrapolating regression initials, the $\pi$-right case that `m15_gap` covers.
Correct the double-robustness sentence and add branch (i) under the clip to the law module's
computed checks.

### 5 (minor). El on V has no censoring before node 2, so half of the product is unwitnessed

V is the survival version of P, so $C_1 \equiv 1$ (`make`: `C1 = 1` unless `pre_censor`). On El
the stage-B $\pi_1$ is then $1 \times P(D_1 = 0 \mid W, A_1)$. M17 (the censoring factor alone)
still fails, because it drops the competing factor. The converse defect, the competing factor alone
in place of the product, would pass every El check: rev 2's El on Q carried a nontrivial censoring
factor, and the rebuild lost it. Give El Q's node-1 censoring as well
($P(C_1 = 1) = \mathrm{expit}(2 - 2W + 1.5A_1)$), check that `eliminating` keeps the declared
censoring (`retained = self.uncensored`, `data.py:3050`), and add the converse mutation with its
computed gap.

### 6 (minor). The mutation-gap floors are asserted by a test that lands after the mutations

B11 now says every mutation gap "is computed by the law module and asserted against its floor
(1e-3) by the design test before the PR that ships the mutation's test". The study design test is
PR 4 (section 8). M14 and M15 ship in PR 2 and M17 in PR 3. The M16 gap at oracle nuisances and the
B19 B1 gap under the wrong $\hat\pi$ are also not computed in `design_numbers.py`. Put the floor
assertion in the exact-law test module that ships with each mutation, reading
`tests/discrete_law_blip.py`. Compute the M16, B19 (wrong $\hat\pi$) and M17 gaps in the law module
in the same PR, or in `design_numbers.py` before PR 2.

### 7 (minor). N-sl's spline member and SE-ratio bound need specifying

- *The member exists nowhere yet.* `cleverly.bases.BSpline` (`src/cleverly/bases.py:850`) is an
  effect-modifier basis, not a learner. `learners/screeners.py:212` uses sklearn's
  `SplineTransformer` only internally. The member is therefore study code, an sklearn pipeline: a
  cubic `SplineTransformer` with knots $(-1, -0.5, 0, 0.5, 1)$ on the $W_1$ column, crossed with
  the four $(W_2, A_1)$ indicators, then `LinearRegression`. Section 3 rightly leaves it out, since
  it is not library code. Section 5.3 should name its construction and the study file that builds
  it, and state that it selects columns by position in the stage-B design.
- *"L2-consistent" needs care.* A fixed-knot basis and a fixed-iteration booster are not
  consistent. N-sl is justified by the computed bound, not by section 2.6's consistency clause, and
  the cell should say so.
- *The transfer to the Super Learner does not follow.* The bound is computed at the spline
  member's limit and then carried over "by the Super Learner oracle inequality". The oracle
  inequality bounds the $L_2$ miss, but the SE ratio depends on the direction of
  $R_\infty - R_0$. Bound the $\hat\pi$-estimation term by Cauchy-Schwarz,
  $|\Gamma| \le \|S\|\,\|R_\infty - R_0\|_2$, at $(1 + \delta)$ times the member's miss. Say
  whether "SE ratio" means SDs or variances (it should mean SDs, as elsewhere).

### 8 (minor). How the Wald rows reach `simultaneous_coverage_verdicts` is unstated

The function reads only rows whose property is `simultaneous_coverage` (`simultaneous.FAMILY`) and
dispatches on role. A positive role is read by `calibration_coverage` and a `control` role by
`high < 0.95` (`property_verdicts.py:900-935`). It also needs `coverage_ci_lower` and
`coverage_ci_upper` from the performance summary. The shipped rows are max-$t$ band rows with a
`JointLaw` truth of zero. Say how X99's Wald rows enter: property, role `positive`, `covered` set
to $T \le \chi^2_{df, 0.95}$, and truth 0. Alternatively, call `clopper_pearson` and
`Interval.within(*margins.calibration_coverage)` directly and cite them.

### 9 (nit). One more held-out scalar, and the script header

The fixed stage-B range $[l_j, u_j]$ is taken over $F_n$ on all rows at risk, so it too depends on
held-out data. It is a fixed-dimension index like `subset`'s renormalisation. Name it in section
2.6 next to that scalar; it does not move B13's unscaled initial fits. `design_numbers.py` says
"about 5 s" and runs in 2.9 s. It prints an `fsolve` `RuntimeWarning` from `m14_gap`, which is
harmless (residual at machine precision, command 4), but the design test should assert the solve
residual rather than rely on the warning.

## Scratch

`/tmp/claude-0/x99review3`: `design_numbers.py` (plans `4b383bc9`), `wald3.py`, `fam.py`,
`clip_i.py`, `hgb.py` hold commands 1-5.

## Remediation (plan rev 4)

All 9 findings adopted; none rejected.

| finding | outcome | sections changed | note |
| --- | --- | --- | --- |
| 1 | adopted, convention (a) | 5.4, `design_numbers.pass_probabilities` | every row sized at $r = 1$ (SE/SD) by the guide, with $c = 0.572$ as X5 5.1 and the shipped `calibration_pass` and `joint_band_pass_probability` halves; R = 4,000 (family 0.957; 3,600 gives 0.885); the $r = 0.98$ argument dropped |
| 2 | adopted | 5.4, 5.6 | the guide's fallback as a fixed path: plug-in at the pilots' SE/SD, one extended pilot at R_x = 2,000, departure confirmed by the cell's pooled $\hat r$ at level $1 - 0.01/7$, which stops the declaration (R is never raised for it); $c$ re-estimated with ceiling R_max = 4,400 (holds to $c = 0.639$) and a stop beyond; worst-case extended pilots budgeted (228 CPU-h, 285 with contingency) |
| 3 | adopted | 5.5 | a red Wald row stays red and gating; diagnosed with the empirical and reported correlation matrices and the Wald size recomputed with empirical SDs; a scale reading only when the correlations agree |
| 4 | adopted | 2.5, 4 (B11), `design_numbers.b11_i_clip` | range padded by $10\delta$ of its width; B11 (i) error 0 (unpadded $3.7 \times 10^{-5}$); $\pi$-right branch still 0 |
| 5 | adopted | 4 (El, B11 M20, B15) | El carries Q's $C_1$; M20 (competing factor alone) gap $+0.016$ in B1, 0.33 in B2; `retained` check in B15 |
| 6 | adopted | 4 (Mk4, B11, B19), `design_numbers.mk4_numbers`, `el_numbers` | M16 B2 gap 10.6, B19 B1 gap 0.0018 (Mk4 retuned to clear the floor), M17 0.0064 / 0.20; floors asserted in the exact-law module of the shipping PR (PR 2, PR 3) |
| 7 | adopted | 2.6, 5.3 (N-sl) | spline member specified as study code in `tests/studies/blip_projection.py`; N-sl rests on the computed bound, not the consistency clause; the oracle carry-over replaced by a Cauchy-Schwarz bound on the norm; SE ratio is a ratio of SDs |
| 8 | adopted | 5.4 | Wald rows enter as `simultaneous_coverage`, role `positive`, truth 0, `covered` $= 1\{T \le \chi^2_{df,0.95}\}$ |
| 9 | adopted | 2.6, `design_numbers.py` | the range named as a held-out fixed-dimension index; `m14_gap` asserts its solve residual; header runtime corrected |
