# P1 plan review, PR 3 (plan `rows/P1/plan-pr3.md` rev 1, code at `origin/main` `8a1f61b6`)

**Verdict: APPROVE WITH CHANGES.** No blockers. My own derivation of the weighted reductions and of
the H1/H2 remainder argument matches 2.1. All the law P figures in 5.1 and the per-arm sizing table
in 5.4 reproduce. The OVB representer is covered by CCNSS Theorem 2, as for the MSM axis. The
changes below fall into four groups:

- a slope witness that nearly vanishes in the registered cell (S1);
- a `g_r2` weight witness that the discrete law cannot show (S2);
- an Indicators bridge that fails as written (S3);
- an R-dr-tools placement that names three sites with no producing fit (S5).

Counts: blocking 0, should-fix 9, nit 9.

Scratch scripts are in `/tmp/claude-0/-home-user/f9635f3d-2d15-5643-88e8-7d8ff09fe129/scratchpad/pr3review/`.
Run them with `/home/user/cleverly-tmle/.venv/bin/python`. The sizing scripts import from the
worktree `.../scratchpad/wt-pr3` at `8a1f61b6`.

## Verified plan claims

| claim | verdict | evidence |
| --- | --- | --- |
| Weighted reductions: `Q_r,j,a` and `g_r2,j,a` take `phi_j` in their targets, `g_r1,a` stays unweighted | agree, independently derived | outcome branch: the remainder is `E0[phi_j D (g0-gn)/gn]`. Decompose `phi_j D` on the level sets of `g0`. The level-set part is what `D_A` with the weighted `Q_r` removes (the balancing property at `g0` licenses conditioning on `A = a`), and the leftover is `F_{j,a}`. Mechanism branch: the leftover `E[phi_j r D]` minus the `D_Y` term gives `h_{j,a}`. Because `h` is orthogonal to every function of `Qbar0`, the denominator `g_r1 = E[g0 | Qbar0]` carries no weight |
| `R_3 = P0[F_{j,a}(g0-gn)/g0]` and `h_{j,a}` of 2.1; both linear in one error | right | as above; it matches `theorem.md:480-492` with `D -> phi_j D` |
| H2: a declared mechanism makes the interval hold although equation (9) moves `g*` off `g0` | right | `g*-g0` moves along `Q_r,j,a/g0`, which is a function of `g0`. `E[F | g0] = 0`, so the term is 0. At two arms the columns are functions of `g_1`. Above two arms each column `g_a` is tilted alone (`theorem.md:170-178, 246-258`), so the same holds per arm |
| Weighted H1 (case 3) | right for the outcome branch. With an intercept in the basis, "for every j" is stronger than the arm-mean H1 | N2 |
| `beta = (0.07302, 0.08141)`; wrong-GLM limit `(-0.3055, 0.6693, -0.6684, 0.3739)` | reproduced | `lawP.py`, 120x120 Gauss-Hermite on the `g0` index and its orthogonal coordinate |
| Efficient SD `(0.0128, 0.0136)`; SD of `D*-D_A` `(0.0157, 0.0159)` | reproduced | `lawP.py`. The SD of `D*` alone (the TMLE projection at the same wrong `Qbar` and known `g`) is `(0.0167, 0.0176)`; see Q3 |
| Plug-in displacement `+5.35 / -0.15` SD | reproduced (S1) | `lawP.py` |
| `L_2(F)`: arm 1 `0.275, 0.246`; arm 0 `0.266, 0.220`; `L_2(Q_r,slope - W1 Q_r,int) = 0.135` | reproduced | `lawP.py` |
| `dr_slow` ladder `-0.71/-0.90/-1.15`, `-0.52/-0.66/-0.84` | reproduced (16k intercept `-1.14`) | `lawP.py`. The `W2`, `W1 W2` and `W1` offsets give the symmetric zeros 6.2 describes: `W2` gives a slope of 0.00, `W1 W2` an intercept of 0.01, `W1` a slope of 0.00 |
| Conservative ratio 1.19 / 1.00 | reproduced | `lawP.py`, `c'I^{-1}c` with `S = (1, W1, W2)(A-g0)` |
| Sizing, one row per arm: 3,600 / 7,200 / 6,400 / 5,600 / 10,800 / 20,400 / 13,200 | reproduced exactly | `size.py`, `fam([[a],[b]])`, identical at `rho = 0` and `0.5` |
| Primary 2,400 at pilot coverage 0.95 | reproduced | `primary_replicates(M, {"p": 3040}, 3200, implementations=1)` |
| `bias_equivalent_probability` at R = 2,400: 1.000 at 0.10, 0.990 at 0.15 | reproduced per row | `bp.py`. Over the 6 rows: 0.99999 and 0.941 (N6) |
| Ladder discrimination; shrunken-SE control | right, with a mislabelled call (N6) | `bias_discriminated_probability(M, 0.52, 1000) = 1 - 1e-9`; growth (S15, smallest vs largest rung) has differences of 0.43 and 0.32 SD at an SE of 0.045 |
| Cost guesses | conservative | the shipped `drtmle_one_wrong` medians are 0.16 s (in sample, 4k), 0.08 s (1k) and 0.34 s (16k) (`tests/canonical/drtmle_one_wrong/property-replicates.parquet`). The plan guesses 0.5 / 0.12 / 2.0 |
| Representer `e_j'M^{-1} phi(V) s(A)/g_A`; `m(O, alpha)`; CCNSS Theorem 2 covers it; `M` free of the omitted confounder | right | `M = E[phi(V)phi(V)']` reads observed `V` only. The shipped MSM branch is `submodel.observed @ M^{-1}e_j` (`omitted_variable.py:2112-2134`) |
| The `M`-hat term is nonzero here and zero for a marginal MSM | right | `_gram_influence` adds `-2w[(phi'z)(phi'b) - nu^2]`. The bracket is zero only when each row's Gram contribution equals `M` |
| `_FEATURE_MECHANISMS` has `intermediate`, `msm`, `stratum` (`:1549-1560`); a plug-in `nu^2` with any feature withholds limits (`:1796-1798`) | right | read |
| Benchmark of a modifier is refused by a shipped rule | right | `_axis_benchmark_refusal` already maps `"effect_modification"` to "basis of the modifiers" (`omitted_variable.py:3451`) |
| `per_arm_parametric_support` refuses `effect_modification` (`ctmle.py:788-791`), so the status is `generated_design_plugin` | right | `ctmle.py:2012-2072` |
| Anchors `study.py:6202-6247`, `refute.py:1098-1105`, `assessment.py:348, 392-411, 797-820, 5856-5869`, `omitted_variable.py:405-430, 642-678, 2064-2110`, `_inference_status.py:79-97`, `reduced.py:442/1074/1153`, `targeting.py:800`, `positivity.py:1225/1424`, `_support_rows.py:102-110/313/3417` | right | opened each. The R-dr-tools anchors are wrong (S5) |

## Should-fix

### S1. On law P the slope's wrong-`Qbar` witness nearly vanishes; use law L's wrong GLM on `(A, W1)`

At the plan's wrong GLM on `(A, W1, A W1)`, the plug-in moves the intercept +5.35 SD and the slope
only -0.15 SD (reproduced). The interaction `A W1` carries most of the slope's modification even
without `W2`. In `dr_known_4k` a no-targeting slope would therefore pass the slope bias row (inside
±0.25). `dr_known__wrong_q_witness` is declared on the intercept only. The SE calibration still
catches that mutant, but the bias evidence for the slope then rests on a coincidence, which is the
plan's own lesson 6.2.

**Fix.** Use the wrong learner of law L itself, a logistic GLM on `(A, W1)` (the shipped
`drtmle_one_wrong` "wrong" learner). Then reuse that piece, recompute the figures and declare the
witness on both terms. My recomputation (`lawP_AW1.py`):

| quantity | intercept | slope |
| --- | --- | --- |
| GLM limit | `(-0.2473, 0.6678, -0.4731)` | |
| efficient SD; SD of `D*-D_A`; SD of `D*` | 0.0128; 0.0157; 0.0167 | 0.0136; 0.0159; 0.0177 |
| plug-in displacement | +5.35 | **-4.95** |
| `L_2(F)` arm 1, arm 0 | 0.259, 0.282 | 0.221, 0.243 |
| ladder 1k / 4k / 16k | -0.71 / -0.91 / -1.15 | -0.54 / -0.69 / -0.88 |
| conservative ratio | 1.19 | 1.00 |

None of the declared readings changes materially. If the plan keeps `(A, W1, A W1)` instead,
declare the slope's plug-in displacement and name the SE calibration as the slope's only witness.

### S2. The `D_Y` test cannot see a `phi_j` taken outside `g_r2`, because the discrete `Qbar` has no ties

The 2.1 witness table puts the weight inside `Q_r,j` and inside `g_r2,j` under "a discrete variant
with tied propensities". `g_r2` conditions on `Qbar(a, W)`, not on `g`. In `tests/discrete_law.py`,
`Q[:, 1] = (0.70, 0.50, 0.80)` and `Q[:, 0] = (0.40, 0.20, 0.60)` are distinct. So each level set
of `Qbar0(a, .)` holds one `w`, and `E[phi_j r | Qbar0] = phi_j E[r | Qbar0]` on every row. The
mutant that weights after the regression is then identical to the right construction in the
"wrong `g`, oracle `Qbar`" test. Only the drop-`phi_j` mutant departs.

The same algebra blunts the propensity tie. On `{w = 0, w = 1}`, `w^2 = w`, so the
drop-`phi_j` slope `Q_r` equals the weighted one there: both are `-0.0375` under `Q + 0.1 w`. That
mutant departs only on the `w = 2` rows. The plan's 0.0375 figure is right for the
weight-after mutant.

**Fix.** Give the `D_Y` test a variant with a tie in `Qbar0(a, .)` across two `w` with different
`phi`. One example is `Q[1, a] = Q[0, a]` on the arm whose `g` is wrong, with integral cell counts
checked. Assert that the weight-after mutant departs on the tied rows. State in 4.1 which mutant
each tie witnesses.

### S3. The Indicators bridge fails as written: the default basis has an intercept, and `sigma^2` is not masked

`Indicators` defaults to `intercept=True` (`bases.py:947-964`). Its coefficients are then the
reference stratum's CATE and differences from it, not the stratum CATEs. The representer of a
difference reads two strata. Even with `intercept=False`, the shipped stratum bound masks the
residual to the stratum (`support = support * stratum`, `omitted_variable.py:1719-1721`) before
`sigma^2` averages over every row. 3.5 builds the projection bound on the unmasked support, so
`sigma^2` differs by the stratum share of the residual variance, and so do the bound, the
robustness value and the contour.

**Fix.** State the projection's residual mask: the targeted rows times `1{e_j'M^{-1}phi(V) != 0}`,
per coefficient. This is the package's own rule ("the residual masked to the rows the representer
reads"), and it reduces to the full support for a `Linear` basis. State the bridge for
`Indicators(V, intercept=False)`, or for the intercept only under `intercept=True`. Run it on an
exact law, where both fits' fluctuations are zero. Away from the truth, the stratified ATE fit and
the projection fit target different covariates, so their `Qbar*` differ and `sigma^2` matches only
to a tolerance.

### S4. 3.5 step 2 squares `phi`, and the MSM Gram code would double `M`

The projection's observed covariate is already `phi(V) s(A)/g` (`effect_modification_submodel`,
`submodel.py:1214-1290`, through `msm_submodel`). "`e_j'M^{-1}phi(V)` times the difference of the
arm columns of the clever covariate" therefore reads `phi phi'`. The representer is
`submodel.observed @ M^{-1}e_j`, which is the shipped MSM line unchanged. `_AxisInputs.build`
forms `M` as `sum_a h phi_a phi_a'`. Fed the numerators `c_a = ±phi`, that sum gives `2 M`.
`_gram_influence` also uses one array for two jobs: as the arm numerators in `K b` and as the Gram
design in the bracket.

**Fix.** Say that the effect-modification inputs carry two arrays. One is the `(n, K, p)` numerators
`c_a(V)` for `K b`. The other is `phi(V)`, with `M = P_n^w[phi phi']`, for the inverse and the
bracket `(phi'z)(phi'b)`. The Gateaux test of 4.4 then covers the bracket. Add the oracle mutant
"`M` doubled", which the drop-`M^{-1}` mutant does not cover.

### S5. R-dr-tools: three of the five entries have no producing fit, and the anchors are stale

- `study.assess_score` (`study.py:5700-5765`) and `study.targeting_curve` (`:5875-5935`) always
  fit their own `TMLE(**TMLEMethod()...)`.
- `score_assessment` (`effect_curves.py:1887-1889`) and the pooled targeting fit
  (`_pooled_targeting.py:225-229`) receive `data`.
- None of the four sees a DRTMLE or C-TMLE projection fit, so `refuse_curve_tools(data, method)`
  has no `method` to read there.
- The only entry that holds the producing fit is `EffectCurveResult.diagnostics`
  (`effect_curves.py:733-735`, `self.fit`).
- The plan's anchors `effect_curves.py:1668` and `_pooled_targeting.py:186` are not the call sites.

**Fix.** Raise R-dr-tools only where a producing fit exists: the curve's `diagnostics`, plus any
curve tool that reads `self.fit`. Leave the study-level score tools unchanged and test that they
still run on a study whose projection was fit by DRTMLE. Correct the anchors to
`effect_curves.py:735, :1889`, `_pooled_targeting.py:229` and `study.py:5711, :5886`.

### S6. The refutation truths are stated for the plain projection only

The 1.6 refutation table runs over every TMLE projection kind of the sweep
(`test_projection_composition_operations.py:22-31`). That list includes `projection+strata`,
`projection+strata+log_ratio`, `projection+missing_treatment` and the two CDE kinds. 3.4 gives the
truth `M_n^{-1}P_n[phi tau_sim]` and the log-ratio root, which do not cover these kinds:

- a stratified projection reports stratum coefficients, which need a per-stratum Gram and moment;
- a CDE projection's generated truth must hold the simulated outcome's intermediate at `z`
  (`refute.py:2934-2966` already threads `intermediate`);
- the held design refuses a missing treatment (`refute.py:2925-2931`), and plasmode refuses two
  observation mechanisms (`:2154-2165`).

**Fix.** List the truth, or the shipped refusal that applies, for each kind and estimand. Test the
stratum and CDE truths against an independent finite sum, as for the plain kind.

### S7. The withheld groups must read the plug-in SE, and the `dr_glm` reading is gated in one place and not in another

`dr_slow_*`, `dr_glm_4k`, `dr_both_4k` and `ctmle_points_4k` take a withholding status, so
`std_error` is not reported. The shipped `one_wrong_rule` applies the S4 union band to
`first_order` cells (`property_verdicts.py:3617-3629`). Its C clauses (coverage floor, SE above the
band) also read `se_ratio`. 5.3 calls `dr_glm` "published, not gated", while 5.5 reads it as
`conservative` under the C rule and calls a miss a "defect suspect".

**Fix.**
- State that these groups record `plugin_std_error` and `plugin_interval` as their SE and
  coverage columns. The C-TMLE studies are the precedent.
- Pick one status for `dr_glm`. I recommend gating the intercept as `conservative` and the slope as
  `valid`, since the predicted ratio there is 1.00.
- The design test pins the prediction.

### S8. The mechanism-branch vanishing condition is missing from 2.1 and from the status text

Cases 1 to 4 give the outcome branch's conditions. The mechanism branch has its own condition: its
term vanishes when `Qbar_n - Qbar_0` is a function of `Qbar_0`. Because `h` is orthogonal to
functions of `Qbar0`, that condition carries no `phi_j`. The `reduced_regression_plugin` reason
names only the outcome-branch term.

**Fix.** Add the condition as the mechanism branch's H1 in 2.1, and in the docs page that 9 adds.
Add to the status reason: "or, with a wrong treatment model, the error of `Qbar_n` is a function of
`Qbar_0`".

### S9. The docs' efficiency comparison (coordinator Q3) needs the TMLE projection at the same wrong `Qbar`

On law P with a declared mechanism and the wrong `Qbar`, the SDs are as follows:

- DR-TMLE projection: `0.0157 / 0.0159`;
- TMLE projection: `0.0167 / 0.0176`;
- the efficient bound, which needs a correct `Qbar`: `0.0128 / 0.0136`.

The DR-TMLE is 6% and 10% tighter than the TMLE here. 11.3 compares it with the efficient bound
only, which makes it look worse than the alternative it replaces.

**Fix.** State all three numbers in `conditional-effects.md` and in the user-guide paragraph.
Publish the SD of `D*` beside the reported SE in `dr_known__d_star_reading` (already planned).
On the slope the ratio of the two is 1.107, outside the calibration band, so that reading can also
serve as a gated `D_A` control for the slope (N5).

## Nits

- **N1.** 2.1 says "the `p`-column covariate" for equation (9). At two arms the shipped route tilts
  `g_1` along `2p` columns `(-Q_r,j,0/g_0, +Q_r,j,1/g_1)`. A multi-arm pair tilts `g_t` and `g_r`,
  `p` columns each. Say `2p`, and note that `beta` needs only the `p` combinations
  `sum_a s(a) P_n D_A,j,a`.
- **N2.** Case 3: "stronger than the arm-mean H1" holds when the basis contains a constant. Without
  one, neither condition implies the other.
- **N3.** The H2 interval also needs `Q_r,j,a` to be consistent for `E[phi_j D | g0]` (BCLG's
  condition). If it is not, the reported curve subtracts `D_A` where the estimator carries
  `c D_A`, with `c` the regression coefficient of the truth on the fit. That is a variance error,
  not bias. The limit text of `T49.drtmle.known` names cubic reduced regressions. Add this
  condition beside them.
- **N4.** 2.2 says the per-arm design "differs from `g_n(a given W)` only off H1". The two designs
  differ whenever `g` is not a function of `Qbar(a, W)`, which is unrelated to H1. Reword the
  sentence.
- **N5.** On `dr_known_4k`, a fit that omits the `D_A` subtraction reports SE ratios of 1.064
  (intercept, inside the band) and 1.107 (slope, above it). A fit that skips equation (9) but
  subtracts `D_A` reports 0.94 and 0.90. Only the slope's calibration witnesses `D_A` in the
  study. Say so, or gate the slope `d_star` reading as a control.
- **N6.** 5.3 cites `bias_discriminated_probability(0.5, 500) = 0.9987` for rungs run at R = 1,000
  whose smallest displacement is 0.52. The right call is `(0.52, 1000)`, about `1 - 1e-9`. Over the
  six gated bias rows, the family probability at a true bias of 0.15 is 0.941, not 0.990. State the
  design bias that the R of 2,400 is sized against.
- **N7.** The one-arm column of 5.4 depends on the correlation used, which the plan does not state.
  At the quadrature correlation of intercept and slope (`-0.012`), I get 3,200 / 5,200 / 5,200
  (`tau 0.006`) / none / none / 10,800 / none. State the `rho`.
- **N8.** The 4.1 finite-sample `D_A` witness (`P_n D_A,j > 1e-3` for both terms at n = 2,000)
  holds with probability about 0.83 at a random seed (the SDs of `P_n D_A` are 0.0078 and 0.0105).
  Fix the seed in the test and say the threshold was checked at it.
- **N9.** 1.6 does not list `target_weights=True` or fixed weights for the OVB, and
  `_axis_target_moved` (`omitted_variable.py:3462-3476`) has no effect-modification branch. Add
  the row and the branch, or a sentence saying why neither is needed. The curve-family OVB rows
  other than `truncation_curve` also stay refused. Say that in 1.3.

## Answers to the open questions

1. **The weighted reductions and their H1.** Agreed: this is the construction the proof needs.
   `phi_j` enters the targets of `Q_r` and `g_r2`, and `g_r1` stays unweighted, because the
   mechanism-branch residual `h` is orthogonal to every function of `Qbar0` and leaves the
   denominator as `E[g0 | Qbar0]`. Weighted H1 is the right outcome-branch condition. Add the
   unweighted mechanism-branch condition (S8) and the `Q_r` consistency of H2 (N3).
2. **Stricter status.** The coordinator accepted it with `reopened_by` P1 then F42. I agree. The
   status reason should cite the guide's rule and `theorem.md`'s route table, so a reader sees why
   the scalar contract differs.
3. **Worth its surface.** Kept by the coordinator. The docs should state the three SDs of S9. With
   a declared mechanism the DR-TMLE is tighter than the TMLE projection on law P. With an estimated
   mechanism it gives a point only. That is the honest recommendation.
4. **R-ovb-ratio's code.** I agree with the coordinator: follow the MSM precedent,
   `IMPLEMENTATION_GAP`. A nonlinear functional has a linearized representer, through the
   derivative of `U(beta)`, so a bound is not ill posed; it is simply not derived here. Reword the
   text away from "has no Riesz representer" to "is not linear in the outcome regression, and the
   linearized bound is not derived". The shipped MSM text has the same wording problem, and PR 4's
   recode can fix both.
5. **EP-curve recoding.** The coordinator keeps recoding in PR 4. So R-curve-ep keeps the
   reason and roadmap of the row it replaces, and PR 4 moves it. R-curve-refute is a new
   refusal created by PR 3's own capability, because `refute` now runs on the fit, so
   `API_REDIRECTION` is honest there. If that still counts as recoding, it waits for PR 4 too.
6. **Refused compositions.** These stay refused, with follow-ups under P1, per the coordinator. I
   agree. The composite route is "the same theorem on a recoded treatment" (`theorem.md:556-566`),
   but its observation-mechanism step has a linear term of its own (`theorem.md:205-224`). The
   follow-up therefore needs its own remainder audit, not just the per-term weights.

## Review 2 (plan rev 2, code at `origin/main` `8a1f61b6`)

**Verdict: APPROVE.** All nine should-fix items are resolved, and every changed number I checked
reproduces. The two additions the drafter found are correct and needed. Four nits remain (R2-N1 to
R2-N4). They are text fixes that can land with the implementation and need no further review.

### Changed numbers

| number | verdict | evidence |
| --- | --- | --- |
| Wrong-GLM limit `(-0.2473, 0.6678, -0.4731)` on `(A, W1)` | reproduced | `lawP_AW1.py` |
| Plug-in +5.35 / -4.95 SD; SD of `D*` 0.0167 / 0.0177; `L_2(F)` 0.259, 0.282 / 0.221, 0.243; IC correlation 0.002 | reproduced | `lawP_AW1.py` |
| Slow-g ladder -0.71 / -0.91 / -1.15 and -0.54 / -0.69 / -0.88; offsets `W2` (slope -0.03 to -0.04), `W1 W2` (intercept 0.01), `W1` (slope 0.01 to 0.02) | reproduced in 5.1. **Stale in 5.3** (R2-N1) | `lawP_AW1.py`. The growth figures 0.44 and 0.34 SD match 5.1 |
| 8 gated bias rows: 0.99999 at a design bias of 0.10, 0.922 at 0.15 | reproduced | `0.98991^8 = 0.922`, `bp.py` |
| `g_r2` tie witness on L-Q: 0.0341 on the tied rows; the weight-after mutant gives 0 / -0.0354; drop-`phi_j` gives -0.0354 | reproduced by hand | `P(w=0 | tie) = 0.625`, `r_1 = (-0.1111, 0.0909, 0)`. `E[w r_1 | tie] = 0.375 x 0.0909 = 0.0341` and `E[r_1 | tie] = -0.0354`, so both mutants depart on both tied rows. The cell counts (180, 120, 60, 140), (96, 24, 54, 126), (60, 90, 10, 40) are right and integral |
| `d_star` ratios 1.063 / 1.113; equation (9) skipped, 0.94 / 0.90; gate probability 0.76 at R = 3,600 and 0.98 at 7,200 | reproduced | `0.0167/0.0157`, `0.0177/0.0159`. The normal approximation of the SE-ratio interval gives `Phi(0.043 sqrt(2R)/1.113 - 2.576)`. I agree with not gating it |
| `dr_glm` predicted coverage 0.980 / 0.950 | right | `2 Phi(1.96 x 1.19) - 1` |
| One-arm sizing column at a correlation of 0.002 | matches my run at 0 | `size.py` |

### S1 to S9

| finding | resolved | note |
| --- | --- | --- |
| S1 | yes | The witness is gated on both terms. The design-test floors are 3 SD for the witness and 0.4 SD for the ladder at 1k |
| S2 | yes | L-Q carries the `g_r2` tie, and 4.1 states which mutant each variant witnesses |
| S3 | yes | The mask is set per coefficient and tested with an unmasked mutant. The bridge uses `intercept=False` on an exact law, and covers only the intercept under `intercept=True` |
| S4 | yes | Two input arrays; representer `submodel.observed @ M^{-1}e_j`; a "`M` doubled" mutant |
| S5 | yes | R-dr-tools is raised only at `EffectCurveResult.diagnostics`. The four other entries are tested and stay unchanged. The anchors are corrected |
| S6 | yes | The truth table is per kind. The stratum truth `M_{n,s}^{-1}P_n[phi tau_sim | S=s]` matches `conditional-effects.md:561-564`. The ATT/ATC-only scope of the missing-treatment refusal is right (`refute.py:2922-2931`) |
| S7 | yes | The plug-in SE columns are named. `dr_glm` is gated: intercept `conservative`, slope `valid`. The 5.3 and 5.5 readings now agree |
| S8 | yes | Case 4 is added, and the status reason lists all four unverifiable conditions |
| S9 | yes | All three SDs appear in 5.1 and in the docs plan |

The rev 1 nits N1 to N9 are all applied, and the coordinator's answers to Q2 to Q6 are recorded.
R-ovb-ratio now uses `IMPLEMENTATION_GAP` X82 through `_axis_gap`, and R-curve-ep keeps the
shipped reason and text until PR 4.

### The two additions

- **`correction_check` per term.** This is correct and needed. The point-family `corrections`
  row is `methods=("drtmle",)` (`assessment.py:451-457`), and a projection fit is a point-family
  fit, so deleting the method refusal opens `correction_check` (`validation/drtmle.py:587`) on a
  fit whose identities are per arm and term. One row per (arm, term) is the right shape, because
  each solved equation is its own identity, as `theorem.md:181-183` argues for `D_A` against
  `D_Delta`. The tests ask for every `P_n D_A,j,a` and `P_n D_Y,j,a` to be nonzero before
  targeting on the law P draw, which keeps the check from passing trivially.
- **The curve-family `corrections` row.** This is correct. The shipped text
  (`assessment.py:784-796`) says a projection curve "is fitted by TMLE", which becomes false for
  a DRTMLE producing fit. Routing that fit to its own `corrections` matches the truncation row.
  The reworded text for the remaining curves misses C-TMLE (R2-N3).

### Remaining nits

- **R2-N1.** The `dr_slow__ladder_control` row of 5.3 still expects rev 1's ladder (intercept
  -0.90, slope -0.52 / -0.66 / -0.84). Copy 5.1's -0.71 / -0.91 / -1.15 and -0.54 / -0.69 / -0.88.
- **R2-N2.** 6.1 says `tau = 0.055`, while 5.4 now reads 0.054 at a correlation of 0.002.
- **R2-N3.** The reworded curve-family `corrections` text names TMLE and EP curves only. A C-TMLE
  projection curve also solves no doubly-robust correction equations and keeps this row, so the
  text should name it too, for example "a projection curve fitted by TMLE or the per-arm C-TMLE,
  and an EP curve fitted by one debiasing regression, solve no doubly-robust correction
  equations". Add a test on the C-TMLE curve's text.
- **R2-N4.** The `target_weights=True` row says that no projection fit carries the option, because
  every row loads `p` columns. That is false for `Indicators(V, intercept=False)`: each row loads
  exactly one column, so `weighted_form` (`submodel.py:1561-1569`) admits it. When it does refuse,
  it raises a `ValueError` at targeting, after the learners have fit. Either let the bound run on
  that case and test it against `target_weights=False` (the estimating equation is the same), or
  add an explicit refusal before any learner for projection fits.
