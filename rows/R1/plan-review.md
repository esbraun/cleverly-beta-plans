# R1 plan review (plan rev 1)

**Verdict: amend then implement.**

Plans commit read: `d04b3f6b`. Code read at cleverly-tmle `305c37c`. Sources read: `b2.txt`
(Balkus et al. v2), `cns.txt` (CNS arXiv v5). Reviewer: adversarial statistical and code review,
2026-11-29.

Counts: **1 blocker, 4 major, 8 minor, 4 nit.**

Scratch scripts cited below (kept): 
`rows/R1/proto/review1/span.py`,
`.../r1review/bias.py`, `.../r1review/size.py`. Each one runs in under 5 s with
`/home/user/cleverly-tmle/.venv/bin/python <script>`.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `steps.reverse()` at `sequential.py:5073` and `:5968`; `steps[0]` is node 1 (2.1) | confirmed |
| `_fluctuate_node` `sequential.py:4048-4207` is an intercept logistic with the weight in the loss (D15) | confirmed (docstring at 4068-4073; intercept submodel at 4164-4206) |
| `submodel="weighted"` with `omega > 0` reproduces `_fluctuate_node` exactly (2.6, T-PAR-L) | confirmed for the default path. The loss weight is `data.weights * node.counterfactual` (`sequential.py:5942`). The score is summed over `fitted_on = following` (`:6114-6118`), where `counterfactual = clever`. The plug-in sign is 1 on every at-risk row. Off-risk rows differ (LTMLE moves them, `sign(0) = 0` does not), but `carried = np.where(node.at_risk, ...)` discards them (`:5967`) |
| constant-target short circuit at `sequential.py:4179-4196` (2.6) | confirmed |
| targeted curve forms at `sequential.py:4741-4750` and `influence.py:3384-3393`; `_residual` at 3298 (2.3) | confirmed |
| `weighted_form` `submodel.py:1543-1572` (sign regressor, `|.|` in the weight, sign plug-in) and its overlap `ValueError` at 1565-1570 (2.6, R-O4) | confirmed |
| `mean_submodel` observed column `1{A=a}/(g pi q)`, arm block `1/(g pi q)` (3.4) | confirmed (`submodel.py:399-482`) |
| `solve_fluctuation` 558, `Fluctuation` 345, `OutcomeScaler` `utils/bounds.py:202`, `STATUS_RECORDS` `_inference_status.py:525` | confirmed |
| `SAMPLE_BASIS_REFUSAL` `bases.py:73`; `Sieve` with a callable schedule `bases.py:1633-1700` | confirmed; see B1 on the cap `min(size, basis.max_size)` at `bases.py:1717` |
| `riesz_tmle` refusal records at `study.py:6925-6935`, dose-response at 7000-7010, continuous survival keeps `CONTINUOUS_METHOD_REFUSAL` (6945-6970), trial at 7016-7040 (1.2, 3.3) | confirmed |
| `_method` `constructors` `study.py:7853-7865`, dispatch 7544-7556, `_estimate_point` 7880, `_point_parameter_keys` 7992 | confirmed |
| `_check_result` `serialize.py:53-71` is an isinstance gate; no allowlist decoder exists | confirmed |
| `_FAMILY_METHODS` `assessment.py:351`; `Replayability.evaluate_stored_representer` `assessment.py:2212-2240` | line numbers confirmed; the field's meaning is misread (finding m2) |
| `SplitPlan` 526, `validate` 964, `missing_training_support` 1045, `check_integrity` 1082; `refuse_after_repeats` `exceptions.py:332` | confirmed |
| `KINDS` `_capability_sweep_support.py:3199`; plot matrix `FAMILIES` 419, `EXPECTED` 593; `AREAS` `docs_map.py:201` | confirmed |
| `Margins` defaults `(0.93, 1.07)`, `(0.92, 0.98)`, 99% (`registry.py:16-40`); `scenario_n` allows a ladder in one record | confirmed |
| test pins `test_causal_study.py:943-958`, `test_capability_row_predicates.py:2275-2282`, `test_conditional_contrast.py:149` | confirmed |
| v2 Theorem 2 indexes outermost first, prefix product, bounded stage maps (b2.txt 465-519) | confirmed |
| v2 Algorithm 1: fit all `Q` first, loop `t = T..1`, covariate `omega_t`, no intercept, `1/n` mean (b2.txt 702-722) | confirmed |
| v2 Remark 2: remainder `sum_t E[(omega_n,t - omega_t)(Qtilde_n,t - Q*_n,t)]`, conditions (i) bounded representers, (ii), (iii) (b2.txt 802-821) | confirmed |
| v2 Remark 1 "may be more numerically stable", no estimator or rate (b2.txt 520-551) | confirmed |
| CNS (2.3), (2.5), (2.6), (3.3), (3.8), Theorems 1-3, Assumptions 1, 7, 9, 11, Appendix A.1.1-A.1.2 values `(1, 0.1, 0.1)`, `Dhat + 0.2I`, 10 iterations, `dim(b^low) = dim(b)/40`, CV over the outer folds (cns.txt 471-522, 600-700, 925-1030, 1749-1850) | confirmed |
| D12 leakage: CNS's `CV(c1)` sums held-out losses over the outer folds, so row `i` votes on the `c1` of the model that predicts it (cns.txt A.1.2) | confirmed; the inner-fold remedy is correct (check 13: no finding beyond nit n4) |
| 2.5: the unconditional stage problem over `L2(X_j)` on the at-risk law recovers Theorem 2's conditional `alpha_t` | confirmed. `E[m(f)] = E[E[m(f) | V]] = E[alpha_t f]`, with `V` a subset of `X_j` and `alpha_t` `X_j`-measurable. The representer is unique in `L2(X_j)`. The remainder's weighted norm (earlier `omega`) is equivalent to the at-risk `L2` norm under positivity |
| 2.4: "the cell factor is exact" | confirmed. Cell and off-cell elements have disjoint supports, so `G` is block diagonal and the off-cell block of `M` is 0. The Lasso puts zero on off-cell elements in sample as well as at the population optimum |
| 2.6 logistic no-finite-root condition `s(-inf) <= 0` or `s(+inf) >= 0` with the stated `s(+inf)` | confirmed for the unclipped score: `s` is strictly decreasing, and its limits are as written. See m3 on the solver's clipping |
| 2.7 fixed dictionary: `A_n` is linear in the regression error, so the interval is withheld | confirmed: CNS Assumption 1(ii) fails, so no theorem applies |
| 2.7 default sieve: product remainder, interval shown | **refuted** (B1) |
| 5.1 pass probabilities 0.949 / 0.969 / 0.954 | reproduced with `c = 1.07` (size.py); the method is not the guide's (M3) |
| 5.1 bias half-width 0.046 SD and coverage lower bound 0.940 at R = 3,200 | confirmed (`2.576/sqrt(3200) = 0.0455`; `0.95 - 2.576 sqrt(0.0475/3200) = 0.940`) |

## Findings

### B1 (blocker). The default "sieve" does not span the regression class, so the default direct interval has no theory and the verdict in 2.7 is wrong

**Evidence.** Plan 2.4 defines `q_j` as an intercept, ECDF main terms, univariate cubic B-splines
of each continuous column, indicators, and "pairwise products of the main terms". Only the
univariate spline knots grow. The span is additive splines plus fixed bilinear terms, which is not
dense in `L2(X_j)` for a history with two or more columns. CNS Assumption 1(ii) (cns.txt 649-650)
requires that "for any alpha in Gamma ... there is p and rho" approximating it. For learners that
"nonparametrically estimate E[Y|X]", the dictionary must reach "any function of X ... with a full
set of approximating functions included as p grows" (cns.txt 676-681). So `alpha-bar` stays away
from `alpha_0`, and `A_n = E[(alpha-bar - alpha_0)(Qtilde - Q*)]` is linear in the `FLEX`
regression error. This is the same linear-remainder form that 2.7 assigns to `fixed`.

The approximation error does not shrink as the knots grow. `span.py` computes the population
projection of the treated-arm `alpha_0 = 1/g` onto the plan's sieve (weight `g`, 64x64
Gauss-Legendre on `W1, W2`, `W3` enumerated):

```text
PL knots=2 p=17  ||alpha0-alphabar||_L2(g)=0.1432  rel=0.1046
PL knots=16 p=45 ||alpha0-alphabar||_L2(g)=0.1432  rel=0.1046
DL knots=2 p=17  ||alpha0-alphabar||_L2(g)=0.2086  rel=0.1433
DL knots=16 p=45 ||alpha0-alphabar||_L2(g)=0.2066  rel=0.1419
```

The registered laws cannot see the defect. `bias.py` puts the plan's sieve (8 knots) against a
main-terms logistic `Q` (cell D-Qwrong):

```text
PL Qwrong(main terms)+plan sieve: ATE limit bias=-0.00054  bias/SD at n=4000: -0.033
DL Qwrong(main terms)+plan sieve: ATE limit bias=0.00017  bias/SD at n=4000: 0.010
```

D-Qwrong would pass its bias gate even though the representer is inconsistent. The gate passes
for the wrong reason. On `riesz-regimen` the node-2 representer `1/(g_2 c_2)` is a non-additive
function of `(W, A1, L1)` that the sieve also misses. With a correctly specified GLM `Q`
(D-both, the regimen direct cells), `A_n ~ c'(beta_hat - beta)` is a root-n term missing from the
curve, so the calibration rows can fail, or pass by a small `c`, for a reason the record never
names.

Two lesser points belong to the same defect. The plan writes `alpha-bar_n` for the projection at
the fit's size, while CNS's `alpha-bar` is the projection onto `Gamma` (cns.txt 471, 690-693). The
claim that `A_n = o_P(n^{-1/2})` therefore needs an approximation-rate condition,
`||alpha-bar_p - alpha_0|| * ||Qtilde - Q*|| = o_P(n^{-1/2})`. That is CNS Assumption 2 taken
relative to `alpha_0`, and the support condition text must state it. Also, `Sieve.at` truncates to
`min(size, basis.max_size)` (`bases.py:1717`), so the "growing" schedule is capped by the declared
largest basis.

**Remediation (before C3 and before any study declaration).**
1. Make the default dictionary dense. Use tensor-product B-splines over the ECDF-transformed
   continuous history columns, fully crossed with the categorical cells, with knots `k(n)` and an
   interaction order that reaches the full tensor. Alternatively, use a declared
   growing-interaction-order schedule that reaches it. Set `max_size` from the largest admissible
   `n` so the cap never binds. Re-derive `p` and the per-fit cost; the 0.8 s direct cost is not
   measured either.
2. State the support condition as Assumption 1 (dense dictionary, `b_j` in the learner's limit
   class), Assumption 2 relative to `alpha_0`, and the approximation-rate product. Classify a user
   `Sieve` as `sieve` only when its largest member is a full tensor. Classify any other declared
   sieve as `fixed` (withheld).
3. Add a detecting cell to `riesz-direct`. Use a law where `1/g` is strongly non-additive (for
   example a three-way `W1 W2 W3` term in `logit g`) with the `FLEX` outcome. Run the rev-1
   additive sieve there as a mutation control that must fail (bias growing with `n`) and the
   dense sieve as the gated arm. Compute the control's power from the exact projection, as
   `span.py` does, before the declaration.
4. Give the representer-rate cell (5.3) a predeclared power check against a nonvanishing floor of
   0.14 to 0.21, so that a flat slope reads as a defect and not as noise.

### M1 (major). The catalog does not cover every estimand that reaches the new availability hook

**Evidence.** `available_methods` sends every point and longitudinal functional, including
`axis == "learned_rule"`, through the record at `study.py:6925-6935` (see `study.py:6759-6800`).
The public estimands include `LearnedRuleValue` (2794), `LearnedRuleContrast`, `OptimalRuleValue`
(2869) and `OptimalRuleContrast`, and none of them is in 1.2. A point-treatment `RegimeMean` with
static or deterministic dynamic regimes is also missing. Only "one-point stochastic" is named
(R-G3), and the `RegimeMean` docstring at `study.py:2673-2690` admits point regimes. Longitudinal
MTP and policy nodes (out of scope in 1.4) have no refusal record in 1.3, and neither do
longitudinal stochastic regimens. A `RegimeMean` with `horizons` or `restricted_horizons` on a
binned `TimeToEvent` is presumably R-X4, but 1.2 does not say so. The plan's
`_riesz_availability()` "returns available or the record of 1.3" with no default-deny branch.

**Remediation.** Extend 1.2 and 1.3 with one row per remaining estimand and design: ships,
refused with a record, or "unchanged" with its record. Make `_riesz_availability()` refuse by
default with a named IMPLEMENTATION_GAP record (R2) for any functional it does not recognize. Add
a T-REF case that walks every exported estimand class and asserts a record.

### M2 (major). The all-starred mutation cannot fail on any law in the R1 catalog

**Evidence.** For indicator stages, `alpha[k] = alpha_star[k]` on every row that followed stages
`k > j`. So `omega_plugin[j] = alpha_star[j] prod_{k>j} alpha[k]` and the all-starred
`prod_{k>=j} alpha_star[k]` differ only on rows outside stage `j+1`'s at-risk set. Those rows'
plug-ins are discarded by the shipped stratified recursion (`sequential.py:5967`, regressions
fitted on `following`, `:6114-6118`). They also never enter `Qtilde_{n,j+1}` at the cell in the
exact-law remainder. For `J = 1` (point MTP), `omega_plugin = alpha_star` and nothing can differ.
The plan's exact laws (4.0: binary or three-level indicator stages, censoring) therefore give a
mutation that cannot move T-REMAINDER or T-STAR. RieszCML's own comment, as quoted in sources.md
section 3, says that indicator tests cannot tell the two apart. The roadmap requires the
`alpha_star` and all-starred mutations as instruments, and CLAUDE.md requires a witness that fails
when the component is wrong.

**Remediation.** Add an exact law for a custom two-stage `NestedFunctional` (the plan already
ships custom functionals) whose inner stage is a density-ratio (shift) stage nested inside an
outer stage. Alternatively, use a regression that pools over the treatment at an inner stage, so
that off-cell plug-ins enter the outer regression. Run T-STAR's all-starred mutation there, and
record in the test that it is inert on the indicator-stage catalog laws and why. Keep the
observed-state plug-in mutation on the point-mean laws, where it does bite.

### M3 (major). Calibration sizing is a formula with one fitted constant, not a computed pass probability

**Evidence.** Plan 5.1 fits an SD inflation `c = 1.07` to the guide's 0.95 at R = 2,400. The
guide's other two points imply different constants (`size.py`):

```text
R=800 guide p=0.16 -> fitted c=1.008
R=1600 guide p=0.80 -> fitted c=1.027
R=2400 guide p=0.95 -> fitted c=1.069
c=1.10 R=3200 row=0.988 K3=0.965 K4=0.953 K6=0.931
c=1.15 R=3200 row=0.978 K3=0.936 K4=0.916 K6=0.876
```

The SE ratio's sampling SD depends on the law, the outcome and the representer's tails. Direct
fits with heavy-tailed `alpha` are where it is largest. `riesz-regimen`'s family (K = 6) clears
0.95 only for `c <= 1.07`. guide/studies.md "Sizing" asks for pass probabilities computed in the
design test, and for the arm-pooled rule only where pilots make each arm's predictive SD well
inside the band. No pilot exists for `riesz-point`, `riesz-direct` or `riesz-regimen`, and "the
design test recomputes these numbers" from the same formula is circular.

**Remediation.** Run a pilot on a disjoint seed stream for each calibration row: at least 400
draws, more where the guide's rule needs it. Bootstrap the SE ratio's sampling SD per row and size
R by the arm-pooled predictive rule, or per arm at target where pilots are too small, as the guide
says. Have the design test read the committed pilots. Size again after B1 changes the dictionary.

### M4 (major). The DL-mtp law has an unbounded representer, outside the cited theory

**Evidence.** With `A | W ~ N(mu(W), 1)` and `d(a, w) = a + 0.5`, the representer is
`alpha_0 = g(A - 0.5 | W)/g(A | W) = exp(0.5 (A - mu(W)) - 0.125)`, which is unbounded in `A`.
Remark 2 condition (i) requires bounded representers (b2.txt 820), and CNS Theorem 3 uses
Assumption 9, "`alpha-bar(X)` bounded" (cns.txt 976). The direct-MTP calibration row (5.3, K = 3)
would rest the support label on a cell where neither theorem applies. The ECDF transform also
compresses the tail where the exponential grows, and the shift moves the top training rows past
the ECDF's support.

**Remediation.** Gate on a law with a bounded density ratio, for example `A` on a bounded support
with a shift that stays inside it (truncated normal or uniform, or a shift capped at the upper
limit), and compute the exact bound in the design test. If the Gaussian law is wanted, keep it as
a `reporting` cell labelled "outside Remark 2 (i)".

### m1 (minor). The row set of the moment problem is not pinned by a test

2.1 defines `R_j` as the rows the regression is trained on (at risk and residual observed). 2.4
takes `M_j` and `G_j` over "the at-risk rows". These sets differ for MAR (all rows against `C = 1`)
and for every stratified LTMLE node (uncensored and followed through `t-1`, against followers;
`NodeInputs` docstring `sequential.py:620-660`). If the moment is taken over `R_j`, the direct
representer comes out as the constant `1/mean` on followers, or as `1(A=a)/P(A=a | W, C=1)`, and
nothing fails. **Remediation:** name the moment set `A_j` explicitly in 2.1 and in `RieszStageFit`.
Add a T-DMAP mutation in which the moment over `R_j` changes `alpha` at an MAR stage and an LTMLE
node.

### m2 (minor). `evaluate_stored_representer` does not mean what 3.3 uses it for

The field reads "Whether the stored representer can evaluate another parameter"
(`assessment.py:2223`). A direct `rho` represents its own stage functional and cannot
evaluate another parameter. **Remediation:** keep the field false. Record "stored representer
reproduces `alpha`, `alpha_star`" (T-PROV) under `summarize_existing_artifacts`, or under a new
documented field if one is needed.

### m3 (minor). The no-root guard and the solver read different limits, and non-convergence is unspecified

`solve_fluctuation` clips every iterate to `[1 - alpha, alpha]`, with `alpha = 0.9995`
(`iterative.py:684, 708, 1324-1326, 1376`). The plan's guard uses the limits 0 and 1. At a
boundary, such as `Z = 1` on every `omega > 0` row, the two can disagree, and the plan does not say
what a pinned or non-converged `Fluctuation` (its `failure`) does. **Remediation:** evaluate the
guard at the clipped limits, and route a solver failure to `CleverlyError` (D8) or to a named
status. Test both against the shipped classification.

### m4 (minor). Sweep kinds and plot families miss default and edge configurations

The analytic longitudinal default (covariate submodel) has no `KINDS` entry; only
`analytic-regimen-weighted` has one. The direct saturated dictionary, the analytic weighted point
form and a direct OR kind are absent. It is not said whether `riesz:analytic-clustered` is a point
or a longitudinal fit. The plot matrix has no repeats family (6.3 says `repeats` draws only with
repeats), no withheld-interval family (`fixed` dictionary) and no analytic regimen, MAR or MTP
family. **Remediation:** add these kinds and families, with `EXPECTED` entries.

### m5 (minor). The docs page list is incomplete

The new public `RieszTMLEMethod` and the `cleverly.riesz` contracts need `docs/api/methods.md`
(its list runs from line 10, and its engine table from line 40), `docs/api/object-index.rst` and
an API page for the namespace. `docs/user-guide/methods-learners.md` has the method table (lines
12-16). `docs/technical-reference/conditional-effects.md:861` stays true, but 7.1 should list it as
"unchanged". The grep for `riesz_tmle` and R1 over `docs/` and `tests/` found nothing else.
**Remediation:** add these rows to 7.1.

### m6 (minor). Some roadmap R1 obligations are not carried into the plan

The roadmap asks direct fits to report "clipping", which 6.5 omits. Report the share of targeted
predictions pinned at the bounds. "Longitudinal evidence covers ... clusters, repeats" has no
longitudinal parity or unit case (T-PAR-L lists no clusters, and T-REPEATS is not tied to a
longitudinal fit). The handoff needs "path-based reasons for omitted validation studies".
**Remediation:** add the clipping diagnostic, longitudinal cluster and repeat cases to
T-PAR-L/T-REPEATS, and the handoff item to 8.

### m7 (minor). The both-wrong bias controls are far below their target power on PL, and the ATE can cancel

With the fixed main-terms dictionary and the main-terms `Q`, the PL ATE bias at n = 4,000 is 0.17
SD, against the declared 0.6 (`bias.py fix`):
`PL Qwrong(main terms)+fixed main-terms dict: ATE limit bias=0.00287 bias/SD at n=4000: 0.174`.
The plan already allows tuning before the declaration. The linear-remainder audit shows that arm
terms can cancel in a contrast. **Remediation:** gate the both-wrong controls on the arm means as
well as the ATE, and tune the law until the design test shows at least 0.6 SD on the gated
estimand.

### m8 (minor). The Q5 answer is acceptable, but the wording must change

A post-load type walk runs after cloudpickle has already executed the stream. It is a validity
check, not "allowlist decoding". **Remediation:** amend the roadmap and the persistence docs to say
exactly what ships, and keep "restricted unpickler" in the R2 list.

### n1 (nit). T-PAR-LC's "agree to O(1/n)" is not a test tolerance. Give a numeric bound computed on the law.

### n2 (nit). The display name "TMLE with a learned Riesz representer" (`_summary/vocabulary.py:208`) is wrong for analytic and provided fits.

### n3 (nit). The per-node loop at `sequential.py:5920-5967` is in `_pooled_targeting` (5837), which `_fit_regimen_crossfit` calls, not in `_fit_regimen_crossfit` itself.

### n4 (nit). Inner-fold `c1` CV should compute `r_L = c1 (n_inner)^{-1/2} Phi^{-1}(1 - c2/2p)` at the inner training size, and the plan should say so. Inner folds should be drawn over cluster units on the stage's at-risk rows.

## Check-by-check summary

1. Code claims: every cited `file:line` was opened. All are accurate except the locator in n3
   and the semantics of the field in m2.
2. Theory: the estimands, identification, curve and Remark 2 remainder are right. The
   analytic verdict (product remainder) is right. The fixed-dictionary verdict is right. The
   default-sieve verdict fails (B1).
3. Sources: the Balkus v2 and CNS v5 locators say what the plan says (table above).
4. Scope: the standard-step compositions are fine. Unlisted estimands lack refusals (M1). No
   choice trades statistical quality for study time.
5. Tests: the all-starred witness is vacuous (M2), and the moment row set has no mutation (m1).
   Every other vanishing component has a witness.
6. Studies: sizing is not computed from pilots (M3). DL-mtp is outside the theory (M4). D-Qwrong
   cannot detect B1. The both-wrong control is underpowered on the current PL law (m7). The
   red-cell reading is declared (no finding).
7. Plots and assessment: every public plot and every `ASSESSMENT_CAPABILITIES` operation for the
   point and longitudinal families has an answer. The operations listed only for the
   `effect_modification` family (`calibration`, `stability`, `targeting_curve`,
   `risk_comparison`, `modifier_stability`) do not apply, because `ConditionalContrast` is
   refused. Gaps are in m4 and m2.
8. Docs: m5.
9. Open questions:
   - Q1: direct is the right default, once B1 is fixed.
   - Q2: experimental is right. The weighted form evaluates its own submodel at `X*`
     consistently and solves the same score.
   - Q3: no. The interaction structure must change before the first declaration (B1).
   - Q4: agree, no.
   - Q5: agree, with the wording fix in m8.
   - Q6: agree, no tutorial.
   - Q7: agree, for keys whose T-PAR-* identity is exact, including the weighted and clustered
     variants.
10. Direct Riesz specification: 2.5 is correct, the MTP map `f(d(A,W), W)` with cell 1 is
    correct, and "cell factor exact" is correct. The moment set is ambiguous (m1), and the MTP
    study law is unbounded (M4).
11. Sieve and Assumption 1: fails (B1).
12. Submodel: weighted parity with `_fluctuate_node` holds on the default path (table). The
    covariate default (Algorithm 1) is right. The no-root guard is algebraically right, but see
    m3.
13. Inner CV of `c1`: the leakage argument is right, and the inner CV respects clusters and the
    outer plan (n4 detail).
14. Repeats, clusters, Hájek weights and masks are carried consistently: the weighted moment
    gives the weighted-law representer, residuals are masked off `R_j`, and repeats use the
    median rule. No finding beyond m1.
15. Roadmap coverage: m6 and m8. Every other contract, artifact, persistence item, diagnostic,
    instrument and study is present.

## Remediation (plan rev 2, 2026-11-29)

Rev 2 of `plan.md` answers every finding. 17 findings: 16 adopted in full; B1 adopted except one
sub-item of its remediation 3, rejected with the reason below. Evidence scripts are kept in
`rows/R1/proto/rev2/` (listed in plan
5.1).

| finding | decision | sections changed | reason for a rejection, or note |
| --- | --- | --- | --- |
| B1.1 dense dictionary | adopted | Summary, 0, 0.1 (D13, D18), 2.4, 3.1, 3.2, 4.3 (T-DICT, T-DENSE, T-SCALE), 9 (Q3) | full tensor of cubic B-splines of the ECDF-transformed continuous columns, fully crossed with the joint categorical cells; `max_size` set from the fit's largest training size so `Sieve.at`'s cap never binds; `p = 1 + L (k+4)^{d_c}`, refused above 4,096 (R-D4). The schedule is `k(n) = max(0, floor(n^{1/5}) - 4)`, slower than `n^{1/5}`, because in the prototype more knots raised the Lasso's error at study sizes (`tunecheck2.py`). Rev 2 also scales each column to unit second moment, which CNS section 3 requires (its "standardized" columns) and rev 1 omitted; without it the prototype's Lasso returned the `b^low` fit. Cost re-derived and measured (`cost5.py`) |
| B1.2 support condition | adopted | 2.7, 6.4 | Assumption 1 with `Gamma = L2(X_j)`, Assumption 2 relative to `alpha_0`, the approximation-rate product, Remark 2 (i)-(iii) with both nuisances consistent, Assumption 7. A user `Sieve` is `sieve` only when its largest member is a full tensor; any other declared sieve is `fixed` (withheld) |
| B1.3 detecting cell | adopted in part | 2.7, 5.2, 5.3 | Adopted: a law with a strongly non-additive `1/g` (law NA, three-way `W1 W2 (2 W3 - 1)` term) and the dense sieve as the gated arm with `FLEX` (DL-na in `riesz-direct`); the rev-1 additive dictionary as a must-fail mutation control, with power computed from the exact projection (`dense.py`). **Rejected: running that control with the `FLEX` outcome and gating it on bias growing with n.** Measured: `FLEX` contains NA's outcome regression exactly, so the additive dictionary's limit ATE bias with `FLEX` is 0 to 1e-4 SD (`flexbias.py`), and the term it omits is a mean-zero root-n term whose SE ratio is 1.053 on NA and 1.004 on PL (`flexvar.py`), inside the calibration band. That control cannot fail. The must-fail control instead pairs the additive dictionary with a main-terms `Q` on NA (C-additive in `riesz-point`), where the limit bias is 2.41 SD at n = 4,000 against 0.000 for the dense dictionary; the `FLEX` pairing stays as a reporting cell with that expected reading. Theory also changed the gated arm's statistic: with an inconsistent `Q` the remainder is of the representer's order, slower than `n^{-1/2}`, so D-Qwrong gets a consistency gate (slope of log raw bias) rather than a 0.25-SD bias gate (prototype: 0.61-0.74 SD, raw bias slope -0.36, `qwrong.py`) |
| B1.4 rate-cell power | adopted | 5.3 | R-additive control on DL-point against the additive floor (0.142 / 0.077); pass and failure probabilities from 1,200-draw pilots, each at least 0.95. Threshold moved from -0.125 to -0.10 because the prototype's dense slope on NA is about -0.17 (`qwrong.py`); the pilots decide before declaration |
| M1 | adopted | 1.2, 1.3 (R-G0, R-G3, R-G5, R-G6, R-G7, R-X1, R-X4), 1.4, 3.3, 4.5 (T-REF-ALL), 7.2 | one ordered row per estimand and design; default deny R-G0; T-REF-ALL fails on an exported estimand class without an entry. R-X3 removed: no mediation estimand exists at `305c37c` |
| M2 | adopted | 4 (`SHIFT2`), 4.1 (T-REMAINDER, T-STAR-INERT, T-CF), 4.6, 8.1 | two-stage custom `NestedFunctional` with density-ratio stages at both nodes and an outer regression pooled over the treatment; the all-starred mutation runs there, and T-STAR-INERT asserts and explains its inertness on the indicator-stage laws; the observed-state mutation stays on the point-mean laws |
| M3 | adopted | 5.1, 5.2-5.5, 5.7, 8.2 | 1,200-draw pilot per calibration row (and per pilot-sized power cell) on `<slug>-pilot`, run on the frozen heads after the dense dictionary lands; the design test reads the committed pilots and applies the guide's arm-pooled rule or per-arm-at-target rule; R = 3,200 is provisional for budgets |
| M4 | adopted | 2.2, 5.3, 6.4 | DL-mtp on `[0, 1]` with `g` in `[0.4, 1.6]`; P-smooth (smooth bijection, supremum 2.00) gated; P-cap (`Shift(0.2, cap=1.0)`, supremum 2.40, ratio discontinuous, projection error 0.21 at `k = 0, 1`) a reporting cell (`mtp.py`); the Gaussian law dropped |
| m1 | adopted | 2.1, 2.4, 3.1, 3.2, 3.4, 3.5, 4.1 (T-DMAP-ROWS) | moment rows `A_j` named and stored; mutation over `R_j` at a MAR stage and an LTMLE node |
| m2 | adopted | 3.3, 4.3 (T-PROV), 6.2 | `evaluate_stored_representer` false; reproduction recorded under `summarize_existing_artifacts` |
| m3 | adopted | 2.6, 0.1 (D19), 3.3, 4.4 (T-D8, T-CONV) | guard at the clipped limits `[1 - a, a]`; solver failures routed by the shipped classification to `CleverlyError` or the new status `riesz_score_unsolved` |
| m4 | adopted | 6.1 | kinds for the analytic longitudinal default, saturated, analytic weighted point, direct OR, point and longitudinal clustered, point and longitudinal repeats; plot families for repeats, withheld interval, analytic regimen, MAR and MTP |
| m5 | adopted | 7.1 | `docs/api/methods.md`, `docs/api/object-index.rst`, new `docs/api/riesz.md`, `docs/user-guide/methods-learners.md`, `conditional-effects.md:861` listed as unchanged |
| m6 | adopted | 6.5, 4.2 (T-PAR-L), 4.5 (T-REPEATS), 8.2 | clipping diagnostic; longitudinal clustered and weighted parity; longitudinal repeats; handoff item for path-based reasons |
| m7 | adopted | 5.2 | `riesz-point` moves to law NA; both-wrong controls gated on `ey1`, `ey0` and `ate`, each at least 0.92 SD (`nawrong.py`, `dense.py`); the design test asserts at least 0.6 SD on each |
| m8 | adopted | 1.1, 6.6, 7.1, 7.2, 9 (Q5) | "post-load validity check", not allowlist decoding; restricted unpickler kept in the R2 list |
| n1 | adopted | 4.2 (T-PAR-LC) | numeric bound `0.1 SE` on a seeded fixture, fixed before implementation |
| n2 | adopted | 3.3 | display name "Riesz-representer TMLE" with the strategy in the summary line |
| n3 | adopted | 3.4 | loop located in `_pooled_targeting` (5837), called by `_fit_regimen_crossfit` |
| n4 | adopted | 0.1 (D12), 2.4, 3.5, 4.3 (T-LEAK) | inner `r_L` at the inner training size; inner folds over cluster units of `A_j` |

Revised study budgets (Python, provisional R = 3,200; estimate / budget in CPU-h): `riesz-point`
67 / 85, `riesz-direct` 143 / 180, `riesz-regimen` 58 / 75, `riesz-weak-overlap` 19 / 25, pilots
58 / 74; total 345 / 440 (rev 1: 103). Each further 400 draws adds about 36 CPU-h. RieszCML: 4,
local.

### Local Econometrica read (plans #996)

`rows/R1/sources-econometrica.md` (the authors' 2021 manuscript and the journal's replication
code; the typeset article was not obtained, so arXiv v5 locators stay). Plan still Rev 2,
2026-11-29. New prototype scripts in `rows/R1/proto/rev2/`: `cosine.py`, `cosine2.py`,
`scalarpen.py`, `qwrong_cos.py`.

| point | decision | sections changed | reason |
| --- | --- | --- | --- |
| 1. penalty scale | printed scale kept; the code's halving not adopted (D20, T-PENSCALE) | 0, 0.1, 2.4, 4.3 | in the halved form the KKT bound is `|(G rho - M)_k| <= r`, and the printed `r` puts the penalty at the noise level of the maximal score coordinate; the code's comment double counts, because the printed factor 2 multiplies the score term as well as the penalty; theory does not choose between them (both meet Assumption 5 once inflated); the printed grid still contains the code's operating point (code `c = 0.5` = printed `c1 = 1/2`), which the inner CV can select |
| 2. D13 | revised: the code's `ceiling(p/4)` rule at `p <= 60`, `ceiling(p/40)` above, for the appendix tuning only | 0.1 (D13), 2.4, 4.3 (T-APPENDIX) | a cell-only start computes the first loadings from a constant representer; the default tuning has no `b^low`, because it solves one scalar-penalty Lasso per `c1` |
| 3. conditions | adopted: every CNS assumption restated with how R1 meets it; Theorem 1 (1-6), Theorem 2 (1, 5-7), Theorem 3 (1-5, 8-11, 7 for `V-hat`) | Summary, 0, 2.4, 2.7, 6.4 | three changes make the default meet the theorems as printed rather than rest on a stated gap or a study. **Assumption 5:** `r` is multiplied by `l(n) = max(1, ln ln n / ln ln 1000)`, which diverges subpolynomially, so `epsilon_n = o(r)` and `r = o(n^c epsilon_n)` hold; `l` is at most 1.09 at the study sizes (D21). **Loadings:** the theorems analyse one scalar penalty and no source read covers A.1.1's data-driven loadings, so the default is the scalar-penalty theorem configuration, which the prototype found as accurate (NA treated arm 0.174 / 0.137 scalar against 0.188 / 0.148 loaded at n = 1,000 / 4,000, `scalarpen.py`); A.1.1 stays as experimental `tuning="appendix"` with a `riesz-direct` reporting cell (D22). **Assumptions 4 and 8:** found while restating them; they need columns bounded uniformly in `p`, which a B-spline tensor scaled to unit second moment is not (supremum of order `k^{d/2}`). The default sieve becomes the tensor cosine sieve, bounded by `2^{d_c/2}` before scaling, with the same column counts and cost, no worse fitted error (0.170 / 0.166 / 0.140 at n = 1,000 / 2,000 / 4,000, `qwrong_cos.py`) and limit D-Qwrong bias 0.011 SD (`cosine2.py`). Consequences: D-Qwrong's slope gate became a gate against the additive control's limit bias, because the default's raw bias was flat within Monte Carlo error over the rungs; `riesz-direct` budget 180 -> 200 CPU-h (estimate 160); total 440 -> 460 (estimate 362) |
| 4a. warm start | kept, recorded (D23, T-DIRECT) | 0.1, 2.4 | the problem is convex, so a warm start changes iterations only; the test pins equality with a cold start |
| 4b. D12 | confirmed by the code (`c1` picked once on the whole sample) | 0.1 (D12), 2.4 | none needed |
| 4c. (3.3) constant | not used (D24, T-SCALE) | 0.1, 2.4; `sources.md` section 2 (now Rev 2) | `(n - n_l)^{-1} sum m(W_i, 1)` is the unpenalized constant beside centered columns; R1's columns are uncentered and cell-restricted, so the cell column carries the constant, as in A.1.1 and the code; a global constant would put the value `m(W, 1) = 1` on off-cell rows, where `alpha_0 = 0` |
