# R1 plan review 2 (plan rev 2)

**Verdict: amend then implement.**

Plans commit read: `43e6abad` (`rows/R1/plan.md` rev 2, `plan-review.md` with its remediation
tables including "Local Econometrica read (plans #996)", `sources.md` rev 2,
`sources-econometrica.md`, `proto/rev2/`, `proto/review1/`). Diff read:
`git diff d04b3f6b 43e6abad -- rows/R1/plan.md rows/R1/sources.md`. Code read at cleverly-tmle
`305c37c`. Sources: `cns.txt` (CNS arXiv v5) lines 600-1012. Scope: the fixes and the sections they
touched; unchanged sections (2.3, 2.5, 2.6 apart from the guard, 5.5, 5.6, 6.2, 6.3) were not
re-reviewed. Accepted decisions (v2 governs, targeted SE, R-P1, D8, pooled `epsilon`, TMLE
engine, no compatibility code, v5 locators) were not reopened.

Counts: **2 blockers, 2 major, 4 minor, 3 nits.**

Reviewer scripts (scratch, cited below; each runs in under 30 s with
`/home/user/cleverly-tmle/.venv/bin/python <script> [args]`; they `exec` the plan's own
`proto/rev2` helpers), in
`rows/R1/proto/review2/`:
`rate.py`, `qwarm.py`, `qwarm_add.py`, `flexridge.py`, `flexrem.py`, `scoresd.py`,
`cos_vs_bs.py`, `limitfluct.py`. The scratch directory is not durable. Before the next revision,
copy them to `rows/R1/proto/review2/` (the plan's owner does that, since this review edits only
this file).

## Previous findings

| finding | fix holds? | note |
| --- | --- | --- |
| B1.1 dense dictionary | **holds** | The full tensor cosine system of ECDF-transformed columns, crossed with the joint categorical cells, is dense in `L2` of any law on the cube, so it spans the limit class of any consistent flexible learner. Assumption 1 holds with `Gamma = L2(X_j)`. Assumptions 4 and 8 hold: every column is bounded by `2^{d_c/2}`, and by `2^{d_c/2}/sqrt(eta f_min)` after D18 scaling (see nit N2 on the categorical-level floor). The schedule numbers check: `J = 4/5/6` at 3,124/7,775/16,806, `p = 33/51`, projection errors 0.046/0.034 (PL), 0.055/0.036 (DL), 0.051/0.038 (NA) reproduced by `cosine.py`. `max_size` is set from the largest training size, so the `Sieve.at` cap cannot bind. See m3 on the "no worse" claim |
| B1.2 support condition | **holds** | The 2.7 assumption table matches `cns.txt` 649-995 (Assumptions 1-11, Theorems 1-3 as printed). The approximation-rate product and the both-nuisances-consistent condition are stated. The `sieve`/`sieve_unbounded`/`fixed` classification is right |
| B1.3 detecting cell, adopted part | **does not hold as gated** | C-additive is a sound control: its finite-n bias stays at its limit (ATE 0.0381-0.0387 against the limit 0.0391 at every rung and both `c1`, `qwarm_add.py`). But D-Qwrong's gate fails by design (M-1) |
| B1.3 rejected sub-item (additive + `FLEX` as must-fail) | **rejection holds in principle** | With a consistent outcome fit, the additive dictionary's `A_n` is a mean-zero root-n term, so a bias gate cannot fail. The supporting numbers (`flexbias.py`, `flexvar.py`) use an unpenalized fit (`1e-10` ridge), not the declared `FLEX`, whose limit is biased (B-2). Re-derive them with the declared learner |
| B1.4 rate-cell power | **does not hold** | The must-fail R-additive passes the slope gate at the declared ladder (B-1) |
| Econometrica 1: penalty scale (D20) | **decision unsupported** | M-2 |
| Econometrica 2: D13 `b^low` rule | holds | appendix tuning only; T-APPENDIX pins it |
| Econometrica 3: conditions; `l(n)` (D21) | **holds** | `r/epsilon_n ~ c1 l(n) sqrt(2)` diverges because `Phi^{-1}(1-c2/2p) ~ sqrt(2 ln p)` and `l -> inf`, so `epsilon_n = o(r)`. `l(n) = O(ln ln n) = o(n^c)` gives `r = o(n^c epsilon_n)`. `p <= 4,096`, or polynomial in `n`. T-ELL values check (1.0880, 1.1746, 1.3587). The finite-grid CV inherits the common rate (finite union). The scalar-penalty default is the theorem configuration (D22): no finding |
| Econometrica 3: cosine for Assumptions 4, 8 | holds | as B1.1 |
| Econometrica 4a-4c (D23, D12, D24) | holds | D24 checked against (3.3) at `cns.txt` 618-628: the constant is a global unpenalized term beside centered columns. Dropping it keeps the exact cell factor |
| M1 catalog, default deny | **holds, with two gaps** | Every class in `S study.py` 2364-3471 has a row, and R-G0 is the default. But the shipping MTP row misnames the policy class (m1), and missing-treatment designs have no row (m2) |
| M2 `SHIFT2` | **holds** | `omega_plugin[0] = alpha_star[0] alpha[1]` and the all-starred `alpha_star[0] alpha_star[1]` differ wherever `alpha_1(a_1) != alpha_1(min(a_1+1, 3))`. For example, at `a_1 = 0` `alpha_1 = 0` and `alpha_star_1 = g_1(0)/g_1(1) > 0` under `G1` (`tests/discrete_law_longitudinal_mtp.py:40`). Those rows enter the pooled outer regression. The functional matches the module's Díaz et al. (2023) g-formula, because the map reads only the dose |
| M3 pilots and sizing | **holds** | The 0.76 per-draw SD reproduces `0.07 = (2.576+1.96) x 0.76/sqrt(2400)`. 1,200 pilot draws give 0.022, inside the guide's "well inside the band". Pilot costs check (riesz-direct 1,200 x about 104 s = 34.7 CPU-h). The pilots cannot repair B-1 or M-1, because the defects are in the statistic and not in R |
| M4 bounded MTP law | **holds** | `g` in `[0.4, 1.6]`. P-smooth inverse and derivative check, and the supremum is `2 g(1)/g(1) = 2`. The P-cap ratio matches `Shift`'s keep-own-dose cap (`policy.py:276-280`). See m1 for its catalog routing |
| m1 `A_j`/`R_j` | holds | |
| m2 `evaluate_stored_representer` | holds | |
| m3 clipped guard, routing | holds | The `s_c(+/-inf)` formulas are right. Every failure name matches `_classify` (`iterative.py:1320-1331`) |
| m4 kinds, families | holds | |
| m5 docs pages | holds | |
| m6 clipping, longitudinal clusters/repeats, handoff | holds | |
| m7 both-wrong power on NA | holds | `dense.py` mainterms NA: 2.326 / 0.923 / 2.264 SD |
| m8 wording | holds | |
| n1-n4 | hold | |
| budgets (5.7) | arithmetic holds | 67 + 160 + 58 + 19 = 304, pilots 58.4, total 362 estimated, 385 + 74 = 459 budgeted. Each 400 draws adds 38 CPU-h. See m4 for what they omit |

## Findings

### B-1 (blocker). The representer-rate gate cannot fail for the non-spanning control at the declared ladder, so it passes for the wrong reason

**Evidence.** Plan 5.3 (`plan.md:1038`, `:1044-1056`) gates every D-sieve row on a 99% upper bound
of the slope of `log ||alpha-hat - alpha_0||` below -0.10 over n = 1,000-4,000. R-additive on
DL-point "must fail" it, because "its error tends to that floor, so its slope tends to 0". That
holds only asymptotically. At these sizes both dictionaries' errors are dominated by Lasso
estimation error, which falls for any dictionary. `rate.py <c1> DL 40` uses the default scalar
learner, the cosine tensor `J(n)` and the rev-1 additive dictionary, with 40 training draws per
rung and relative `L2(g)` error per arm:

```text
c1=0.5  sieve    arm1 err=[0.252,0.205,0.151] slope=-0.370 | arm0 [0.270,0.199,0.162] -0.371
c1=0.5  additive arm1 err=[0.306,0.260,0.226] slope=-0.218 | arm0 [0.305,0.198,0.152] -0.501
c1=1.0  additive arm1 err=[0.329,0.315,0.300] slope=-0.067 | arm0 [0.283,0.199,0.159] -0.414
c1=0.25 additive arm1 err=[0.247,0.210,0.187] slope=-0.203 | arm0 [0.331,0.205,0.153] -0.554
```

On the control arm the additive floor is only 0.077, and R-additive's slope (-0.41 to -0.55) is
steeper than D-sieve's. On the treated arm it passes for `c1 <= 3/4`. On the ATE representer
(arms on disjoint supports), the `c1 = 1/2` errors 0.432, 0.327 and 0.272 give a slope of -0.33.
No threshold separates the two dictionaries on the control arm, so the 5.3 fallback ("the
dictionary schedule or the threshold is revised") cannot repair the gate. The prior review's B1.4
remediation is therefore not met. The gated slope shows that error decreases. It does not show
that the dictionary spans. The plan also leaves the statistic unspecified: per arm or the ATE
representer, and mean of logs or log of means. Per-draw errors at n = 1,000 are heavy tailed (MC
SE 0.06-0.11 over 40 draws for D-sieve and R-additive at `c1 <= 1/2`).

**Remediation.** Gate non-density by level, where a non-spanning dictionary fails by
construction. Any fit in a span is at least as far from `alpha_0` as the projection, so
`||alpha-hat - alpha_0|| >= ||alpha-bar_span - alpha_0||` in the same weighted norm.

1. Move the must-fail control to DL-na, where the additive floors are 0.264 (treated) and 0.309
   (control) (`dense.py`).
2. Gate D-sieve on DL-na at n = 4,000: the 99% upper bound of the mean per-draw relative error
   must be below a threshold fixed between the pilot's D-sieve error (about 0.13-0.14 at scalar
   `c1 <= 1/2`, `scalarpen.py` and `cos_vs_bs.py`) and the floor, for example 0.20.
3. Have the design test assert that R-additive's error is at least its exact floor on every draw.
   That makes failure certain, with no pilot needed.
4. Keep the slope as a D-sieve-only "error decreases" gate, worded as such, or as reporting.
   Declare the statistic: per-arm representer, mean per-draw error, least-squares slope of log
   mean error.
5. Run the pilots for the new cells. R-additive moves from DL-point to DL-na. Re-budget.

### B-2 (blocker). `FLEX` as declared is not consistent, so the `riesz-direct` gates rest on a false claim

**Evidence.** Plan 5.1 (`plan.md:918-926`) declares `FLEX` with "fixed L2 penalty `1e-3 n`" and
states it "is correctly specified and converges at about `sqrt(p/n)`". `cost4.py`'s
`ridge_logit` implements that penalty (`H = X'WX + lam n I`), a penalty of `0.5e-3` per
observation that never vanishes. The basis is unscaled cubic B-splines, whose second moments
shrink like `k^{-2}` as the knots grow, so the shrinkage grows with n. `flexridge.py` fits the
population limit of the declared learner (arm-specific, crossed with `W3`, `k(n)` as declared):

```text
DL n=1000 k=4: arm1 ||Qbar-Q0||=0.0926; arm0 0.0483 | plug-in ATE bias -1.26 SD
DL n=4000 k=6: arm1 ||Qbar-Q0||=0.1100; arm0 0.0540 | plug-in ATE bias -3.69 SD
NA n=4000 k=6: arm1 ||Qbar-Q0||=0.0609; arm0 0.0695 | plug-in ATE bias -5.07 SD
(same script, penalty 1e-9: ||Qbar-Q0|| = 0.0000 at every n)
```

The resulting direct-TMLE remainder `E[(alpha-hat - alpha_0)(Q_0 - Qbar)]`, with the default
learner at `c1 = 1/2` over 15 draws (`flexrem.py`), is +0.216 SD (MC SE 0.053) on DL-point and
+0.239 SD (0.040) on NA at n = 4,000, against -0.05 and +0.07 at n = 1,000. It grows with n and
sits at the 0.25-SD bias gate of every D-sieve row. Bias and calibration on `riesz-direct` would
then fail, or pass narrowly, because of the outcome learner and not the representer. The study is
titled "beside a flexible outcome fit" and assumes "a consistent outcome fit" (6.4). The expected
readings "bias 0" (C-fixed, `:1039`) and "limit bias exactly 0" (R-additive-flex, `:1040`), and
the 2.7 sentence "`FLEX` makes the limit bias exactly 0", all come from the unpenalized
`flexbias.py`/`flexvar.py` and are false for the declared learner. A smaller point: on DL-mtp the
ECDF of `A` is a quadratic of `a`, so `A = F^{-1}(u)` is not a cubic spline in `u`, and "each
regression's linear predictor lies in `FLEX`'s span" holds only approximately there.

**Remediation.** Declare `FLEX` with a penalty that vanishes per observation: a fixed total
penalty such as `1e-3` on the summed loss, or scaled columns with `lambda_n = o(1)` chosen so that
`||Qbar_n - Q_0|| = o(n^{-1/4})`. Have each `riesz-direct` design test compute the declared
learner's population limit error per arm and rung by quadrature. Require it below a declared
bound, for example `||Qbar - Q_0|| <= 0.005`, and require the implied remainder with the
projection `alpha-bar_p` below 0.05 SD. Re-derive the C-fixed and R-additive-flex expected
readings, and the 2.7 sentences, with the declared learner. Re-measure the `FLEX` cost.

### M-1 (major). D-Qwrong's gate fails by design on `ey1`, and on every estimand if the inner CV picks `c1 >= 1`

**Evidence.** The D-Qwrong threshold (`plan.md:967`) is a quarter of C-additive's exact limit raw
bias: 0.0098 (`ate`), 0.00713 (`ey0`) and 0.00265 (`ey1`), from limits 0.0391 / 0.0285 / 0.0106
(`limitfluct.py`). The same script confirms that the first-order limit is exact once the limiting
logistic `epsilon` is solved, so there is no finding on that method. The threshold ignores the
dense learner's own finite-sample shrinkage bias, which with an inconsistent `Q` is of the
representer's order. `qwarm.py <c1> 30` computes the D-Qwrong remainder per estimand. UB adds the
99% MC half-width at R = 3,200 from the efficient SD:

```text
c1=0.5  n=1000: ey1 +0.00226 UB 0.00325 > thr 0.00265 | ey0 UB 0.00321 | ate UB 0.00583
c1=0.5  n=2000: ey1 +0.00202 UB 0.00272 > thr 0.00265 | ey0 UB 0.00475 | ate UB 0.00703
c1=0.5  n=4000: ey1 +0.00179 UB 0.00229              | ey0 UB 0.00437 | ate UB 0.00634
c1=1.0  n=1000: ey1 UB 0.00649 | ey0 UB 0.01133 | ate UB 0.01719   (all > thr)
c1=1.0  n=4000: ey1 UB 0.00409 | ey0 UB 0.00831 | ate UB 0.01209   (all > thr)
c1=0.25 n=1000: ey1 UB 0.00123 | ey0 UB 0.00428 | ate UB 0.00441   (all < thr)
```

The plan's prototype (`qwrong_cos.py`) fixes `c1 = 1/2` and reports the ATE only. The shipped
default picks `c1` by inner CV from `{5/4, 1, 3/4, 1/2}`, so whether the gate passes depends on
which grid point CV selects. The plan also says "raw bias tends to 0", but D-Qwrong's raw ATE bias
is flat at `c1 = 1/2` (0.0044, 0.0060, 0.0056), so the label "consistency against the control"
overstates what the gate shows. C-additive is robust: its finite-n bias is within 3% of its limit
at both `c1` values (`qwarm_add.py`).

**Remediation.** Fix M-2's grid first, so the CV-selected penalty is not pinned at the grid edge.
Then gate D-Qwrong against a declared separation from the control that the pilot shows it meets
at the CV-selected `c1`: for example, D-Qwrong's 99% UB below half of C-additive's 99% LB per
estimand on the same draws. Alternatively, gate `ate` and `ey0` only and report `ey1`, whose
control margin (0.0106) is within a factor of 2-5 of the dense learner's shrinkage bias. Have
the D-Qwrong pilot record the selected `c1` frequencies, and rename the gate "bias below the
non-spanning control".

### M-2 (major). D20's reason for the printed penalty scale is false for the scalar default, and the prototype's best penalty lies at or below the grid's lower edge

**Evidence.** 2.4 (`plan.md:322-337`) argues that the printed `r` at `c1 = 1` "puts the penalty at"
the noise level of the maximal score coordinate. That level is
`Phi^{-1}(1-c2/2p)/sqrt(n)` times the score coordinates' SD, and the argument takes that SD to be
1, which is what A.1.1's loadings `D-hat` estimate. The default has no loadings (D22). With
unit-second-moment cosine columns on law NA, `scoresd.py` gives a per-column SD of
`bt_k(X) alpha_0(X) - bt_k(X*)` of 1.35-1.59 (treated) and 1.80-2.11 (control). The printed
`c1 = 1` is therefore 0.5-0.7 of the noise level, and the argument would point to a larger `c1`.
The data point the other way. `scalarpen.py`, the plan's own script, prints a `c1 = 1/4` row that
the plan does not report:

```text
1000 J 4 scalar c1=1: 0.234; scalar c1=1/2: 0.174; scalar c1=1/4: 0.191
4000 J 5 scalar c1=1: 0.185; scalar c1=1/2: 0.137; scalar c1=1/4: 0.129
```

At n = 4,000 the best tested value is below the grid `{5/4, 1, 3/4, 1/2}`. The replication code's
grid in printed units, `{5/8, 1/2, 3/8, 1/4}`, contains it. The scale also drives M-1: the
D-Qwrong bias falls from 0.0157 to 0.0044 to -0.0029 (ATE, n = 1,000) as `c1` goes 1, 1/2, 1/4.
As the plan itself says, theory does not choose the scale. The choice is empirical, and the
evidence offered for it is one-sided.

**Remediation.** Restate D20 as an empirical choice. Widen the CV grid so that it brackets the
prototype optimum and contains both operating points, for example
`{5/4, 1, 3/4, 1/2, 3/8, 1/4}`, which keeps Assumption 5 (finite union). Re-run `scalarpen.py`
and `qwrong_cos.py` with the CV-selected `c1` on the inner folds rather than a fixed `c1`.
Record the selection frequencies in the pilots, and pin the grid in T-PENSCALE. Report every row
a cited script prints.

### m1 (minor). The shipping MTP row names the wrong class for `Piece` maps, so the gated P-smooth cell would fall to R-G0

`plan.md:168` ships "`Piecewise` of `Piece` maps without `to_atom` (588, 428), each with a
declared cap". At `305c37c`, `Piecewise` holds `(lower, upper, Shift | Scale)` triples
(`policy.py:588-627`). `Piece` objects are held by `ModifiedPolicy(pieces=...)`
(`policy.py:692-735`), which has no cap. P-smooth (5.3), "one `Piece` with its inverse", is
therefore a `ModifiedPolicy`. A predicate written from the row as printed sends it to R-G0 (default
deny), and the gated cell refuses. **Remediation:** split the row into `Piecewise` of uncapped
`Shift`/`Scale` pieces and continuous-treatment `ModifiedPolicy` of `Piece`s without `to_atom`.
Route a label-map (categorical) `ModifiedPolicy` explicitly. Add both to the T-REF-ALL fixture
table.

### m2 (minor). Treatment-missing-at-random designs have no catalog row and are absent from T-REF-ALL

`BackdoorMeanContrast.treatment_missingness` (`study.py:3847`) identifies arm means under a
composite recording indicator (`study.py:575-580`, `:4623-4640`). The catalog does not mention it.
If the shipping point rows match on estimand class and axis, a functional with
`treatment_missingness` set reaches the direct cell `1(A=a)` on rows where `A` is unrecorded, a
composition no row decides. T-REF-ALL's design list (`plan.md:845-848`) has no missing-treatment
fixture, so it cannot catch this. **Remediation:** add a row (refuse with a named R2 record, or
ship with the composite component) and add the design to T-REF-ALL. Make the shipping predicates
require `treatment_missingness is None`, so that anything else falls to R-G0.

### m3 (minor). "Its fitted error is no worse" compares different tunings; under the same tuning the cosine tensor is worse

`plan.md:429-431` compares cosine with the scalar default (0.170 / 0.166 / 0.140) against the
B-spline tensor with the appendix tuning (`qwrong.py`). With the same default tuning
(`cos_vs_bs.py`, NA treated arm, `c1 = 1/2`, 10 draws):

```text
1000: cos J=4 0.187; cos J=5 0.194; bspl k=0 0.173; bspl k=1 0.386
4000: cos J=4 0.126; cos J=5 0.129; bspl k=0 0.089; bspl k=1 0.158
```

The cosine projection floor on NA is also 5x the 4-per-column B-spline tensor's (0.051 vs 0.0096,
`cosine.py`/`dense.py`): the non-periodic boundary costs approximation. The choice of cosine is
still right, since Assumption 4 decides it and the plan's reason stands. **Remediation:** state the
trade-off (bounded columns, about 40% larger error at n = 4,000 on NA than the fixed cubic tensor),
cite like-for-like numbers, and size the B-1 level threshold from the cosine pilot.

### m4 (minor). The default direct representer's scope and budget gaps are not stated

`p = 1 + L J^{d_c}` reaches 4,097 at `d_c = 6` (`L = 1`) or at `d_c = 5` with four categorical
cells. Every later LTMLE node accumulates history columns, so the default `DirectRiesz()` (Q1, the
method's default) refuses R-D4 on many ordinary covariate sets. The studies evidence
`d_c <= 2` only. 6.4 labels "direct with the default dictionary ... supported" with no dimension
qualifier. The 5.7 budgets also omit the pilot extensions that 5.1 mandates ("extended by 1,200
draws" for an arm below 0.90) and the cells B-1 adds. **Remediation:** put the evidenced
dimension in the direct support row's condition text, and say in the technical reference and
`capabilities.md` when the default refuses. Add a contingency line to 5.7 for pilot extensions
and the B-1/B-2 cells.

### N1 (nit). `plan.md:7` says "Sources: `rows/R1/sources.md` (Rev 1)"; it is Rev 2.

### N2 (nit). The 2.4 bound `2^{d_c/2}/sqrt(eta f_min)` (`plan.md:424`) also needs a floor on each joint categorical level's probability, since `s_k^2 >= P(level) eta f_min`.

### N3 (nit). The prototype numbers quoted for D-Qwrong and the rate slope (`plan.md:973-976`, `:1052-1053`) are at fixed `c1 = 1/2`, not the default's CV; say so where they are cited.

## Checks with no finding

- Assumption 1 against the shipped flexible learners' limit class. The cosine tensor is dense in
  `L2(X_j)` (uniform approximation of continuous functions on the cube), so it spans any subset,
  including every consistent learner's limit. Categorical columns are crossed exactly, and a
  discrete column treated as continuous is spanned once `J` reaches its level count. No finding
  beyond B-2, which concerns `FLEX`'s consistency and not the span.
- Assumption 5 with `l(n)`: holds (table above). The inflation is justified as the standard
  device for CNS's "shrink slightly slower than `epsilon_n`" (`cns.txt` 910-923), and it is
  immaterial at study sizes (at most 1.09).
- The logistic fluctuation does not change the first-order limit biases used for the controls:
  the limiting `epsilon` is at most 0.046 on NA (`limitfluct.py`).
- C-additive's failure probability is about 1 at every rung and `c1` (`qwarm_add.py`).
- Dynamic regimen node 1 (`d1 = 1(W > 0)`) has a representer with a jump at `W = 0`. Its
  projection error is 0.037 at `J = 4` and falls like `J^{-1/2}`, under the design test's 0.10,
  and within Assumption 11 with a GLM `Q` (`xi = 1/2` needs `d_gamma > 1/4`). Gating it while
  P-cap stays in reporting is consistent with the error magnitudes.
- Code anchors used by the new rows (`study.py` class lines 2364-3471, 5312, 6922-6935, 7000-7010;
  `effect_modification.py:107`; `policy.py:270, 350, 428, 588, 692`; `iterative.py:715-733,
  1305-1331`) are accurate, except for the class conflation in m1.

## Remediation (plan rev 3)

Plan `rows/R1/plan.md` rev 3, 2026-11-29. New prototypes in `rows/R1/proto/rev3/` (`common.py`,
`napoint.py`, `gridedge.py`, `flex.py`, `flexvar3.py`, `cost6.py`, `flexcost.py`); each runs with
`/home/user/cleverly-tmle/.venv/bin/python <script> [args]` from any directory. Adopted 11 of 11,
rejected 0. One remedy goes beyond what this review asked (B-2: the `FLEX` knot rule also changes),
for the measured reason given in its row.

| finding | decision | what changed in the plan | evidence |
| --- | --- | --- | --- |
| B-1 | adopted | 5.3: the slope gate is gone. New **representer-level** gate on DL-na at n = 4,000: per arm, 99% UB of the mean per-draw relative error below 0.20. R-additive moved from DL-point to DL-na (it shares the fit of the former R-additive-flex reporting cell) and must fail; the design test asserts, per draw and arm, error >= that draw's exact floor and floor > 0.25, so failure is certain and needs no pilot. The statistic is declared (per arm, quadrature norm from stored `rho`, scales and knots, mean over draws, mean over the draw's folds). The slope (least-squares slope of log mean error) is reporting for every D-sieve row and R-additive, because no control can fail it at the ladder. The level gate's pass probability comes from the DL-na calibration pilot. Re-checked: it cannot pass for the wrong reason through the outcome side (it reads the stored fit); a dictionary with a floor under 0.20 would pass, which the 0.10 projection check and D-Qwrong's paired gate cover; it is not at risk of failing by design (margins 0.07 and 0.04) | `napoint.py NA 200`: D-sieve CV error at 4,000 is 0.127 (per-draw SD 0.020) treated and 0.160 (SD 0.074) control; R-additive 0.274 and 0.321, per-draw floors 0.263 and 0.309 in all 200 draws, smallest excess over the floor +0.0035. `napoint.py DL 200`: additive slopes -0.21 and -0.35 against D-sieve's -0.35 and -0.35, which confirms the finding at the CV-selected `c1` |
| B-2 | adopted | 5.1: `FLEX` minimizes the summed loss plus `(1e-3/2)||beta||^2`, so the per-observation penalty `5e-4/m` vanishes. Its knot rule becomes `k(m) = max(0, floor(m^{1/5}) - 3)` on the training size (0, 1, 2 at the ladder; unbounded). Every `riesz-direct` design test computes `FLEX`'s population limit per arm and rung and requires `||Q-bar - Q_0|| <= 0.005` and an implied remainder with `alpha-bar_p` of at most 0.05 SD, with the rev-2 penalty as mutation witness. 2.7, C-fixed and R-additive readings re-derived with the declared learner; "limit bias exactly 0" removed everywhere; DL-mtp's approximate span stated and bounded. `FLEX` cost re-measured. The knot change is beyond this review's remedy: with the vanishing penalty, the rev-2 knot rule's 128-200 columns per arm against 400-2,000 rows gave `||Q-hat - Q_0||` of 0.11-0.18 and an NA remainder of +0.29 SD (MC SE 0.05) at n = 1,000 | `flex.py 20`, part A: limit error <= 0.0001 per arm and rung on DL, DL-mar and NA, implied remainder <= 0.0002 SD; DL-mtp limit error < 1e-5. Part B: `||Q-hat - Q_0||` 0.064-0.091; ATE remainder -0.06 to -0.01 SD, every value within 1.3 MC SE of 0. `flex.py 10 rev2` for the old knot rule. `flexvar3.py`: C-fixed limit bias 0.0005-0.0006 SD, SE ratio 1.033-1.037; R-additive 0.0015-0.0017 SD, 1.053. `flexcost.py`: 0.03, 0.07, 0.22 s per fit |
| M-1 | adopted | 5.2: D-Qwrong is gated as "bias below the non-spanning control", paired on the same draws: per estimand and rung, 99% UB of `|raw bias|` below `tau_e = 0.5 min(LB_e, L_e)`, with `LB_e` C-additive's 99% LB and `L_e` its exact limit. C-additive gets a detection check (99% LB > `L_e/2`), which replaces its now-automatic failure of D-Qwrong's gate. "Raw bias tends to 0" replaced by the measured statement (falls in raw units, flat in SD units). The pilot records selection counts, and the pass probability is computed from the pilot's realized selections. Re-checked: the `min` with the exact limit stops an inflated control from loosening the gate; a harness that returned no bias fails the detection check; a correct-`Q` mistake is excluded by the design test; failure by design: largest UB/`tau` is 0.72 | `napoint.py NA 200` (CV over the six-value grid): D-Qwrong UB / `tau` are `ey1` 0.00338/0.00472, 0.00217/0.00485, 0.00149/0.00497; `ey0` 0.00732/0.01341, 0.00426/0.01357, 0.00307/0.01370; `ate` 0.01007/0.01844, 0.00598/0.01865, 0.00424/0.01882 at n = 1,000, 2,000, 4,000; C-additive within 2% of its limit (`ate` 0.0384 against 0.0391) |
| M-2 | adopted | 2.4 and D20: the noise-level argument is deleted and the scale is stated as an empirical choice, with the score-SD evidence. The grid is `{5/4, 1, 3/4, 1/2, 3/8, 1/4}` (CNS's printed grid plus three of the code's four values); every row of `scalarpen.py` is reported, and the CV results replace the fixed-`c1` ones. T-PENSCALE pins the grid; the appendix tuning keeps A.1.2's printed grid; `planned_fits` and the finite-union text count six candidates | `napoint.py NA 200` table in 2.4 (fixed and CV errors, selection counts). The lower edge does not bind: `gridedge.py 100` shows error rising below 1/4 except on NA's treated arm at 4,000, where it is flat (0.124, 0.125, 0.130 at 1/4, 3/16, 1/8). `cost6.py`: the six-value default stays below the rev-2 per-fit bounds |
| m1 | adopted | 1.2: the MTP row is split. `Shift`/`Scale` (uncapped or with a numeric cap) and `Piecewise` of uncapped `Shift`/`Scale` pieces form one row; a continuous `ModifiedPolicy(pieces=...)` of `Piece`s without `to_atom` and without `randomizer` forms the other (P-smooth is this row). A categorical label map, `pieces` on a categorical node and a randomized `ModifiedPolicy` route to R-G6, whose text names them. T-REF-ALL gets a fixture of each kind. 6.4 lists the non-studied direct MTP policies as experimental | `policy.py:588-627` (`Piecewise` refuses a capped piece), `:692-760` (`ModifiedPolicy`: `pieces`, `apply`, `randomizer`) |
| m2 | adopted (refuse) | new R-G8 (IMPLEMENTATION_GAP, R2) for any point estimand with `treatment_missingness` set; every shipping predicate requires `treatment_missingness is None`; T-REF-ALL adds a point binary design with `treatment_missingness`. Refusal rather than shipping because the shipped composite indicator is supported only on in-sample fits (`study.py:575-580`), so a cross-fitted Riesz version would have no parity target | `study.py:575-580, 3847, 4623-4640` |
| m3 | adopted | 2.4: "no worse" deleted. The trade-off (bounded columns; about 40% larger fitted error than the fixed cubic tensor at n = 4,000; 5x projection floor) is stated with the like-for-like table, and the level-gate threshold is sized from the cosine fits. Summary and Q3 rows updated | `proto/review2/cos_vs_bs.py` numbers; `cosine.py`, `dense.py` floors |
| m4 | adopted | 6.4: the direct support row's text states the evidenced dimension (`d_c <= 2`, `L <= 4`, `p <= 101`) and when R-D4 refuses (examples at `J = 4` and 5); the technical reference gains a refusal table by `d_c`, `L` and size, and `capabilities.md` a sentence. 2.4, the summary and Q1 say the same. 5.7 adds a contingency row for pilot extensions (37 CPU-h estimated, 48 budgeted); 8.2's pilot-step costs include it | 5.7 |
| N1 | adopted | header: Sources `rows/R1/sources.md` (Rev 2) | |
| N2 | adopted | the bound is `2^{d_c/2}/sqrt(eta f_min pi_min)`, with `pi_min` the joint categorical level floor, in 2.4, the 2.7 table and T-DICT | `s_k^2 >= P(level) eta f_min` |
| N3 | adopted | every D-Qwrong and representer-error number cited is now at the CV-selected `c1`, and each fixed-`c1` number says so (`scalarpen.py`, `cos_vs_bs.py`, the review's `qwarm.py` and `rate.py`) | |

**Budgets (5.7).** Runs 67 + 142 + 58 + 19 = 286 CPU-h; pilots 15.5 + 13.1 + 7.3 + 1.2 = 37.1;
**323 estimated, 411 budgeted**, plus a 48 CPU-h contingency for pilot extensions (459 at most).
Rev 2 was 362 and 460. `riesz-direct` falls from 160 to 142 (R-additive no longer refits on
DL-point) and its pilots from 34.4 to 13.1 (no rate-gate pilots at three rungs). Each further
400 draws adds about 36 CPU-h.
