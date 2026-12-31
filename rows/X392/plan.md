# X392 · Inference for log-ratio calibration and projection
Rev 1, 2026-12-30

## 0. Sources read

Library f692d5fe2474410363e82ca6718dda70aaa77f76 throughout. Short source paths start at src/cleverly.
- CLAUDE.md, docs/architecture-invariants.md:33-51,367, docs/development/contributing.md:152-164 and testing-strategy.md:315-370 give compatibility, resource and nonzero-witness requirements. docs/development/method-benchmarking.md:680-718,738-753 governs reruns.
- docs/technical-reference/conditional-effects.md:98-143,484-500,766-794,1129-1145,1239-1244 gives targets, current claim and evidence limits. Code locators for the equations and dispatch follow in section 3 below.
- In plans, rows/X392/scope.md, findings.md, early.md, decision-needed.md and row.md record the defect, prior tests at e49b9c95 and accepted cost. In the folder of X381 at plans commit `4603ade1`, `decision.md` lines 10 and 20, `build-report.md` lines 42-44 and `build-report-merge.md` lines 13-19 delimit the unmerged coordinate work.
- guide/early-challenge.md, science.md, studies.md (Sizing, Design rules, Red cells) and step-prompts.md section 1 govern this plan. The derivation below is direct. No external paper or inaccessible source is needed for it. Missing study rows are identified in section 5.

## 1. Scope

S4 stands. Change inference for the calibration intercept and slope of each fixed log score in `assess_score` (A)
and every coefficient of a point TMLE conditional log-risk-ratio projection (P) with an actually used, unchanged known assignment law.
Keep the plug-in point, risk equations, evidence policy and all existing safeguards. Keep each interval they allow.
No new option. Both routes remain `experimental` (_support_families/_projection.py:122-141, _support.py:2712,2960).
The procedure can **lose intervals on ordinary data**. In the low-event trials it lost 5 of 703 previously shown and gained one.
In most designs almost none is lost. When one arm has hardly any events at one end of the score,
about one in five disappeared at 120 rows and one in forty at 600. On the scope's law we lost
74 of 387 and gained 31 at 120 rows, and lost 5 of 211 with a logistic learner at 600 rows.
Never weaken or bypass a check or select a matrix by interval availability.

Today the 24,000-row A example prints slope 1.965456, SE .038742, 95% [1.88952,2.04139],
`influence_curve`, experimental, only OutcomeTailWarning for binary Y. No warning diagnoses the wrong denominator.
The ordinary P example needs no warning to exhibit the problem. In the balanced n=600 log comparison all 120 use the
plug-in derivative, 60/120 enter this change (30 A and 30 P), all experimental. In higher-event declared trials
at 80, 120 and 600 rows 178/178 successful slope SEs moved, no losses, two common errors.
These fractions describe the design only (probes/reproduce.py, ordinary.txt, recount.py, paired.txt, events.txt).
Only the short reproduction and counts were repeated from the first attempt. The reproduction matches exactly.

No expansion of eligibility. Keep existing errors, including ambiguity beside varying weights, invalid ratios,
rank, separation and unsupported options. No new public capability refusal. Section 2 gives the numerical failure text.
Estimated or perturbed mechanisms, observation mechanisms, intermediate interventions, difference projections,
DR corrections, EP, longitudinal and marginal working models receive no new inference claim or formula.

## 2. Theory and exact rule

**Population.** Work under the weighted row law Lf = E[wf]/Ew with nonnegative mass w.
For independent clusters read the expectations as expectations of within-cluster sums. Within a stratum
include its indicator in w. Take a fixed finite column X of baseline functions (for A, (1,S) for each
external score), ordered arms t,r and nonnegative bounded outcomes in original units. Assume consistency,
conditional exchangeability and overlap for both arms in this law given W including X. Write g0a and Q0a
for its assignment probabilities and conditional means. Under these assumptions the arm means given W
identify the counterfactual means. Minimize
`L[(Q0t+Q0r) log(1+exp(X'b)) - Q0t X'b]` at a unique finite b0.
Write e_b = expit(X'b), h_b = e_b(1-e_b). The truth derivative is
`J0 = L[XX' h_b0 (Q0t+Q0r)]`. Require J0 positive definite. The target is a projection even if the log ratio is nonlinear.

**Expansion.** For final targeted q define d_a(q,g) = q_a + I(T=a)(Y-q_a)/g_a,
U_b = X[(d_t+d_r)e_b-d_t]. In the target law, at fixed nuisance functions,
`E_L[d_a|W]-Q0a = (1-g0a/g_a)(q_a-Q0a)`.
Thus the drift at b0 is L of X times the two errors with coefficients e_b0−1 and e_b0.
The same identity with XX'h and both coefficients one proves the derivative identity.
This is product drift, zero for known g0 even at a wrong q limit. With wrong q and estimated g there
can be a first-order g term. There is no estimated index or additional linear remainder in this repair.
It ships on the known path only. Elsewhere retain current statuses and conditions, including both
nuisance limits and the product-rate condition on the estimated path. No new H1 or H2 exception.

For a settled relative solve, the empirical plug-in projection equation is zero and the targeting score
adds the weighted residual part of U with the same e. Hence their sum is zero to solver error.
Assume error o_p(M^−1/2), M independent units, consistent local root, fixed dimension, bounded scores and basis, overlap bounded
away from zero, finite square-integrable envelopes for scores and integrable derivative envelopes,
independent sampling units with a CLT for their sums and no dominant weights or clusters.
Require stable common L2 limits q∞ in these weighted score norms, derivative LLN and stochastic
equicontinuity at that limit. For fixed cross-fitting splits this follows for the initial fit by conditioning
on each training complement and bounding the variance of the centered held-out difference by its
vanishing cluster L2 norm. Use cluster-disjoint folds and a smooth fixed-dimensional regular final update
(uniform local empirical-process bound for its finite parameters). In sample require Donsker or equivalent stability.
Then evaluating U at b0 with fitted q instead of q∞ costs zero population drift plus o_p(M^−1/2)
centered error. The integrated empirical derivative to the fitted root tends to J0 by the identity and LLN.
The bounded logistic second derivative gives a quadratic Taylor error in beta. Inverting gives the row influence `−(w/Ew) J0^−1 U_b0(q∞,g0)`. Sum rows inside each independent cluster
with denominator expected cluster mass for the cluster convention. This is a sampling curve, with no
efficiency claim at wrong q. Weight normalization contributes zero because the moment is centered.

For separate fold solves apply this expansion per positive-mass fold with common limits and nonvanishing
mass shares. The pooled plug-in score in each fold expanded about its own root has derivative tending to
the same plug-in B∞. Summing gives B∞ times the difference between pooled root and mass-weighted
fold roots plus o_p(M^−1/2). Invert B∞ to recover the pooled expansion. Stacked targeting solves once.
No new theorem for adaptive scores, growing bases, nonregular roots, unsolved or deliberately early stops,
repeat medians, bootstrap or few-cluster coverage. Preserve their existing computations and caveats.

**Eligibility, before slicing.** Require all of the following for a given targeting group.
1. A log_ratio or P effect_modification_ratio (including STRATIFIED_RATIO_GROUP).
2. `divides_by_declaration(data)` on the whole prepared fit and the nuisance actually used reports
   `treatment_mechanism == "known"`. Constant sample weights qualify. Varying weights require target-law
   probabilities. A varying-weight sample-law declaration estimates the tilted mechanism and stays outside.
3. No missing outcome or treatment, intermediate, two_phase, case_control, nuisance missingness or
   treatment_observation mechanism or missingness override. An all-observed indicator alone is harmless.
4. `nuisance.propensity.truncate(bounds)` for the actual group moves no unit (test `any(tr.units)`,
   including zero-weight rows). Use fit.config.g_bounds for A. Any failed condition uses the entire old path.

**Computation.** For each eligible coefficient block on its own rows at its final beta take B, the existing
plug-in Jacobian with total q_t+q_r (effect_modification.py:813-828, effect_curves.py:2578-2587).
Use the same X, e, local weights and units. Let v=w/sum(w) on that slice. Accumulate
`A1 = sum v_i X_i X_i' h_i (d_it+d_ir)` over positive mass only. Skip zeros before arithmetic.
Do not clip signed totals, pool across scores or use a cluster mass in this sum.
- Symmetrize A1 and B by averaging with transpose. Divide each entry of both by sqrt(Bjj) sqrt(Bkk)
  for the spectral calculation. Require finite inputs on contributing rows, positive mass, positive diagonal
  and successful Cholesky of scaled B. Use scipy.linalg.eigvalsh(scaled A1, scaled B), minimum m.
- Set f=norm(v,2) (row weights even for clusters). Starting at k=1, halve while `1-k+k*m < f`,
  accepting equality. If f rounds to at least one and m<f take k=0. Stop at zero on underflow.
  Set J=(1−k)B+k A1 in the working coordinates. Verify finite and Cholesky of J scaled as above.
  On invalid input, nonfinite spectrum or failed factorization in this helper raise DataError
  “Cannot form a positive log-ratio inference Jacobian on these rows.” No ridge or retry with another matrix.
  Existing fit errors before the helper retain precedence.
- Use J only for the inference solves, P metric and common map in section 3. Keep the positive local
  slopes tied to the actual plug-in fit. Changing those would change the leverage experiment.
  Neither guards, confidence levels, requested contrasts nor whether a result is displayed enter k.

Indeed the smallest eigenvalue relative to B is 1−k+k m. The rule takes the largest safe dyadic
fraction, gives a strict positive lower bound and terminates for f<1. This stabilizes the matrix without guaranteeing coverage. With B→B∞ positive definite, A1→J0, f²≤max v→0, full replacement wins
with probability tending to one. Congruence by a nonsingular basis change preserves the pencil and k
in exact arithmetic. Common weight scaling cancels. Scaling Y and q by a positive constant scales both
matrices and numerator equally. The slope transforms inversely with score units for the same fitted
projection. Changing the supplied score in the assessment loss can change the targeting fit itself.

## 2a. Early challenge

**1. Can it work?** Yes. Before the route audit, checked the standing oracle and paired measurements
(probes/oracle.py, oracle.txt, verify.txt). Uniform S on ±(.1,1,3), g=.5, binary means (r,t)=.5(1−e,e),
e=expit(2S). Multiply both predictions by 1+.84 h/max(h), h the cross product of
x(expit(2x)−.5) and (1,1,1) on the three positive magnitudes x. Truth beta=(0,2).
Differentiate the stacked projection and logistic targeting equations numerically at their joint root,
including A's arm and risk moments. Solve separately for contamination at each of 24 atoms.
The old slope spread divided by this spread is .613903 A and .612802 P (P implies .770285 normal coverage).
Required multipliers 1/.613903 and 1/.612802. Replacing only the total by truth and using section 2
both recover unit ratios within 1e−8 with the same floor. On 150 random six-cell laws at local roots,
old ratios span .922378–1.22625 A and .329788–6.13259 P, 6 and 141 outside ±5%.
Both alternatives within 2e−9 of one, relative curve error below 4e−9. This checks a derivative at a root.
Holding safeguards fixed at n=24,000, A SE becomes .061944 [1.84405,2.08686] against oracle
[1.84320,2.08772]. P slope 1.965996 has SE .061918 [1.84464,2.08735] against [1.84377,2.08823].

**2. Routes.** The following are also the integration test list for section 4. probes/routes.py (R),
limits.py (L), readers.py (D) and like-named .txt files pair the actual paths with an in-memory
prototype. Stack inspection substitutes for argument plumbing. The tests must exercise real plumbing. The final R/L/D runs construct the inverse vector before slicing and agree with slice-first probes at printed precision.
Every successful paired fit kept its points. A and P below mean covered unless explicitly excluded.

- R ordinary, swapped pair, three arms (2,0), D one-step targeting and ten folds, L linear fluctuation,
  all-observed indicator and constant sample declaration. R paired A with sin(S) gives separate minima
  .9999582/.9993967 and paired risk SE .01027446. D ten-fold pair has seven experimental rows
  and exactly cancelling risk curves. Preserve reduced-span retries and their labels.
- R target weights with 120/600 zeros and ×11 give P/A slope SEs .11963852/.12370114.
  Sample tilt, estimated, missing Y, difference, L CDE and clipped retarget stay untouched.
  Ambiguous weights, missing treatment with declaration and ordinary fit moving 188 propensities refuse.
- R 60 clusters of ten, D one zero-mass cluster and five clusters (few_cluster_plugin still supplies inference).
  R linearized JK1, 20 groups of 30, P .09360940→.08900489 and A .09026552→.09045125.
  Cluster jackknife and replicate variance refits refuse. L direct P, refit and default retarget agree
  (.11102777, .09153741→.09063322). Retarget (.4,.6) clips and stays .07963972.
- L stacked five folds uses one matrix, P fold targeting uses pooled plus five. P strata use
  1200/600/600 rows separately. D three positive modifier rows give two usable folds of five,
  plus pooled, slope separated_score_plugin. Keep skipped folds skipped. Single three-fold split,
  nonlinear fold evaluation and strata plus fold targeting refuse. A uses one pooled update and
  refuses strata, fold targeting, repeats, bootstrap, targeting weights and declared stopping rules.
  L P permits declared stopping and one-column targeting weights, rejects multiple loads per row.
- R P three repeats and ten bootstrap draws, D two repeats with three bootstrap draws yield eight
  solves including originals. Recompute per fresh fit. R saved covariance, sum contrast, heterogeneity
  and curve bands work. Keep repeat scalar vs matrix conventions (.13355848 vs .13353925).
  A pickle round-trip retains values. D lost P inference stays lost after dumps/loads and contrast. D A smooth contrast also withholds.
- R empty and constant arm cells retain P few_deciding_units_plugin and constant_arm_cell_plugin,
  A singular or separation errors. All-zero or all-one binary Y and rank failures still error.
  L A nonsettlement errors. D P outer max_iter_reached with successful inner solve can still report
  influence_curve on both versions. Apply J to returned blocks, retain warning and failure metadata
  (estimators/tmle.py:848-868). No promotion of convergence.
- R continuous rescaling with matching bounds preserves P/A slope SEs .07260487/.0741428.
  L fixed learner with S units .001,1,1000 gives P slope×unit .15306606 and SE×unit .09787323.
  A SE×unit .090168,.090262,.089710 reflects the changed loss. At 1e−10 D P refuses collinearity
  and raw A returns slope .00296202 with SE .03543987→201572883.41. This raw-coordinate fit
  cannot validate A. Require X381 first and repeat in its coordinates. Leave P rank policy to X388.

**3. Three hardest inputs.**
1. These 40-row draws led to the blend. The independent review tested it on fresh draws
   (one blend in 11,099 fits). Scope seed 5135, n=40, ten negative totals, m≈−.17616, k=.5, P slope 26.288469,
   no interval even with truth. Raw signed substitution fails in 2/150, 12/150 need blending.
   A reaches 67/150 with no indefinite matrix, 83 common failures. No indefinite example from n=120 up.
2. Few-event draw 17 at n=200. P −2.050822 loses [−4.09452,−.00712], A −2.081461 loses
   [−3.56767,−.59525]. Both k=1, silent shares .93264/.92767, both withheld with truth too.
   Across trials P loses 3/278 and gains one, A loses 2/425, one common failed fit.
3. L weighted fold P, 300 clusters of four, 200 zero weights split 36/37/46/39/42.
   Pooled m=1.024087, fold m=.842138,.807315,.820278,1.053980,1.177556.
   Slope .11481731, SE .10391095→.09887314. Sharing a pooled J would miss the local changes.

**4. Stop without shipping** if the independent derivative disagrees at a regular solved law,
the oracle cannot provide the necessary correction, or a verified implementation cannot preserve
the point and existing safeguards. Diagnose any such failure first. Lost intervals alone are accepted.

## 3. Code

- Preserve refusal and refit branches at estimators/tmle.py:2645-2648,5286-5299,5355-5376,5503-5516,5643-5660,6280,10845-10870,12842-12873, estimators/drtmle.py:385 and estimators/two_phase.py:1059.

- Dispatch from study.py:5960-5978,7717-7807. Share a private eligibility routine alongside the
  new matrix helper in inference/influence.py:7233-7277, imported locally by effect_curves.py.
  Return the bounded propensity values or None. Reuse data/known_mechanism.py:354-406,
  data/causal_data.py:1348-1365 and the fitted nuisance conventions in estimators/_nuisance.py:280-380,
  1094,1189-1194,3388-3432. No public configuration or stored state.
- A uses _pooled_targeting.py:182-189,236-297 and effect_curves.py:2521-2527.
  After constructing B at effect_curves.py:2585, insert the eligible assignment to jacobian with total d_t+d_r (pooled.targeted_t + pooled.targeted_r) before the solve at 2587. It also feeds _ScoreLoading.jacobian at 2600.
  Use X381's working basis after integration, before its map back. Keep the separate A fluctuation metric at 2870, slope at 2599,
  risk, paired column, targets, alternation, retries and auxiliary point iteration unchanged
  (effect_curves.py:2104,2201-2296,2333-2416,2614-2651,2684-2734,2844-2916).
- P in estimators/tmle.py:10140,10255-10306,10378-10399,10601-10646 compute once per eligible
  group from prepared data, targeted nuisance and bounds. Build `ratio_inverse`, a length-n zero vector.
  For positive-weight recipients of each arm a in targeted.effect_modification.pair set its entries to
  1/tr.values[i,nuisance.propensity.column_for(a)] using arm codes, not labels. Leave other arms zero.
  Carry as optional keyword default None to pooled _estimates_for, _fold_estimates and _stratum_estimates
  and their calls (10670-10758,10955-11004,12541-12618). In _estimates_for:12067-12084,12114-12236
  slice exactly once with index like treatment. Pass via a trailing optional TargetContext field and
  its means branch (targets/base.py:472,626,681-694) to effect_modification_coefficients.
  The mean, variance calibration and stratum CV calls at 10943,11270,12718 are outside this route
  (11125-11159). No reconstruction from a clever covariate which may vanish.
- In inference/influence.py:7369-7486 default J to fit.jacobian. For eligible P before 7404 use the helper
  with total predictions[:,t]+predictions[:,r]+residual*ratio_inverse using original units at 7372-7373.
  Both residual signs positive. No second weight or e factor. Use J in dgetrf, metric at 7439 and
  _corrected_coefficients at 7481 even when only the first-order path runs for the solve.
  Leave 7380,7453 difference corrections and 7444 local slope alone. Preserve design, Newton and
  targeting (effect_modification.py:327-370,655-659,801-852, estimators/targeting.py:944-1127).
- Both routes keep local pulls from fitted equations. The inverse mapping from score perturbation
  to coefficient change uses J throughout. Keep the existing joint linear and guard stages, empty cells,
  silent outcomes, deciding units and cluster aggregations (inference/_projection_leverage.py:880-895,
  1110-1158,1614-1627,1736,1760-1780,1880-1892, inference/_silent_outcomes.py:52,452-469).
  Risk equations are unchanged. Joint correction or withholding can affect other reported rows.
- Accumulate in float64 blocks of at most 4096 rows, no n×p×p array or new whole n×p copy.
  Charge eligible P workspace in estimators/_memory.py:229-253,333-386,788-830 and caller
  estimators/tmle.py:6636-6695. Add a private flag for potentially qualifying declared full-data log fits
  before truncation is known. Reserve per concurrent draw 8(12n+12p²+3 min(n,4096)p+2n×arms) bytes
  with resampled row bound and p terms. Release temporary matrices between slices. Check peak in tests.

## 4. Tests

- Add tests/unit/test_log_ratio_inference.py beside test_effect_modification_exact.py:181-270 and
  test_score_assessment_tmle.py. Use the 24 weighted atoms above, positive mass for every outcome.
  Independently differentiate all stacked equations in both coordinates, both arms and both fits.
  Assert the full first-order curves and covariance at rtol 1e−6, atol 1e−8. Require the old slope
  spread error >.35. Add a nonsymmetric law with varying g, wrong q, nonzero intercept-slope coupling,
  a nonzero plug-in residual and both signs of observed residual. Check both coefficients and the
  off-diagonal against direct sums. Mutate each residual sign, drop either counterfactual, use initial q,
  interchange propensity columns, divide through e, double weights and include third-arm residuals.
  Require nonzero separation above tolerance for each mutation. Include saturation and zero design rows.
- L pencil test uses w=(1,1,1,1,0), X=(1,x), x=(−1,−1,1,1,100), e=.5, B=.25 I,
  totals (1,1,t,t,−1e20). At t=.500001,.5,.499999,−3,−100 require k=1,1,.5,1/8,1/256.
  Last relative minimum .60546875. Repeat under diag(1,1e−10) and [[1,3],[0,−2]].
  Test one effective row p=1, near-unit floor, invalid B, nonfinite values and factorization failure.
  Pin seed 5135 by k and positivity, allowing conditioning error in m. No data-dependent fallback.
- Parameterize section 2a's R/L/D cases, including negative dispatch assertions via helper spy and
  unchanged outputs for excluded paths. L varies declared probabilities on fixed rows as a plumbing
  stress, with no calibration inference from those data. Verify local J from indexed raw rows,
  weighted cluster sums, centered replicate deviations, all repeat and bootstrap calls and seed stability.
  Test zero-mass fold skip and undefined fold carry. Contrast with a deliberate pooled-index mutation.
- Compare first order, joint corrected curves and deciding vectors against independent block solves.
  Substitute B separately at LU, metric, final map and A loading, and signed totals at local pulls.
  Each active mutation must fail a test with nonzero correction. Pin D draw 17, the gain in smoke.txt (stacked known unequal_share J=10, first two draws),
  constant cells and a nonzero paired contrast with active guard. Test both mapping orders on JK1.
  Preserve saved historical bytes on read, fresh round-trip inference, support, warnings and refusal text.
  Check memory guard at either side of projected peak, including a resampled draw. Run affected unit,
  exact-law, documentation, capability and study design/record suites and required repository checks.

## 5. Studies

**Screen.** Paths in this section under tests/studies unless specified. At the pinned base run
probes/inventory.py, count.py from the repository parent. Crossed registered() (evidence/registry.py:594-610)
with runner, property and manifest source hits, scanned committed rows by batches, joined group definitions
and reconciled the compressed record. See inventory.txt and count.txt. Of 250 registrations, 234 have no
source hit. No claim of replaying those replicate tables. Sixteen candidates, fifteen complete, two exposed.
Counts measure exposure. smoke.py and summary.py measure movement at rtol 1e−9,
atol 1e−12 (paired screen .058 CPU h). No new study or label. Exact derivatives test the repair.

**Unaffected.** No screen fits in the following studies. All their primary, property and floor cells are
excluded by construction, including the following property counts. No affected gates omitted.
- conditional_projection.py:439,469,530,822 (43,200 log), projection_compositions.py:354-478,665-666
  (408,000 log), projection_evidence.py:583-621 (88,800 log), score_assessment.py:649,711-721
  (164,000 log). None combine log with the actual declared divisor on the repaired path.
- score_assessment_compositions.py:8-14, projection_methods.py:515-517,
  replicate_thin_projections_law.py:229-260, working_model_few_events_law.py:391-424,
  targeting_curves.py:872-886, inverse_weight_calibration_families.py:554-568 use other targets
  or differences on the shared code. ep_cate.py:542-554, ep_crr.py:316-324 and
  ep_outcome_types.py:525-529,701-704,734-738 use EP or observational difference comparisons.
- ep_assessment stands. The independent review read 7,200 primary difference projections and
  2,300 property rows of EP difference curves. Neither uses log ratios or declared probabilities.

**projection_thin_cells stands.** On the ratio laws the learner includes the binary logit's W, treatment,
treatment×W and treatment×V terms, so both derivatives have the same limit
(projection_thin_cells_law.py:163-187,258-284,296-331). Conditional kept-fit gates and first-order mutation
at projection_thin_cells.py:51-93,224-227,279,312,560-589,624-706,805,919-928 and
projection_thin_cells_properties.py:83-112. Both readings move. Each has packed_ratio V 60k, intercept 10k,
rows_ratio_32 and rows_ratio_60 V 10k each. Total 180k property plus 2k primary packed_ratio.
Replayed 400 packed pairs and 30 each primary and rows cell. No exposed gate missed. All 400 corrected
slope SEs moved, no coverage flips, no attempt changes. Projecting paired changes onto committed statistics
gives coverage .961217 (lower .95914 > .94), RMS ratio 1.0358 [1.0174,1.0583] inside [.93,1.07],
withholding .000033 < .01, width ratio 1.000095 < 1.005 and first-order control .888 (upper .8913).
These projections only screen the verdict. No fix to its claim or projected failure. Extend recorded-before.

**few_cluster_point_estimands rerun, invalidated.** The primary estimated ATT (3,000) stays.
For projection_log_ratio both known configurations fit main-terms logistic regression despite latent
cluster heterogeneity. probes/laws_check.py uses population logistic scores and two targeting equations
at the true projection, integrating the latent and size distribution. At 10 and 16 quadrature nodes
the eigenvalues of B relative to J0 on equal10 are .974286,.993459 and equal10_share 1.020426,1.024400.
The limiting defect directly affects the statistic setting a shipped floor. The nearest current all-draw
lower bound above the package floor is .920628 at stacked equal10_share W1 J=20. A short screen alone
does not project failure. The defective variance on a gated path is the reason to rerun.

- 7 laws × 9 counts × 2 known fits × 2 coefficients = 252 positive cells with 2,016,000 draws,
  504 moment blocks and 25,200 audit rows, 2,628 withheld. Five readings give 10,080,000 arm observations.
  No full per-draw property table is expected. First ten draws per known configuration at every key
  move 2,518/2,520 positive SEs, four losses, two gains, zero point changes. All 1,540 at or above
  current package entries 9/10 move (_inference_status.py:170,715,754). Estimated sibling cells
  excluded from this paired comparison enter the timed smoke and regeneration. No other floor affected.
- Keep the registered binary laws equal10, equal10_arms, equal10_crd, equal10_share, unequal_arms,
  unequal_informative, unequal_share. J=6,7,8,9,10,15,20,30,39 independent clusters, 10 rows each
  or uniform 2–18 with informative size. Normal row covariates and cluster latent, arm-specific logits,
  share covariate on share laws, five treated per cluster on crd. Compare intercept and W1 to exact
  row-weighted integrated risks projected by the population equations. Pin all functions and constants
  at f692d5fe (few_cluster_point_laws.py:1-27,40-54,189-200,351-376,419-444,525-559,799-819,
  few_cluster_floor_tmle.py:155,304-311,511-517,542-569). No external comparator.
- Replace **all 63 complete keys** for this option. In sample and pooled stacked five-fold TMLE, declared
  and estimated for each. Keep 8,000 per configuration per key, 2,016,000 fits. Same property stream,
  draw_seed 20261130 root, labels and replicate 0…7999 shared within draw. Keep the pilot and licensing.
  few_cluster_point_estimands.py:77-87,296-303,341-362,436,605-635,681,721-800,819-827.
  Preserve the paired IID t control for ignored clustering and the shown positive SE ceiling for inflation.
  Normal, t with J−1 df and Wang inflation remain diagnostics for reference and inflation effects.
- Keep t_reference, withheld as misses, zero-SE rule, lost fits over 1% red. Exact 99% all-draw
  coverage lower ≥.90 (7,269 hits at full R), bias 99% interval within ±.25 SD. Require ≥2 paired shown,
  positive shown SE ratio upper ≤1.20 everywhere, IID/cluster SE upper <.80 on licensed intercepts
  (both arms laws, both share laws, crd). No slope licensed. Only isolated unlicensed first-clause
  failure reads unpowered. few_cluster_floor.py:393-429,1276-1339,2054-2094,
  evidence/property_verdicts.py:2620-2652, few_cluster_point_estimands_properties.py:128-163,185-245.
- Sizing retains the registered floor design, no new calibration gate. probes/sizing.py uses adequacy
  .925 coverage, .10 SD bias, .70 control and 1.10 positive with per-draw SD .22/.84
  (few_cluster_floor.py:2259-2271,2298-2316,2389-2456). Binomial pass .9999999695, bias ≈1,
  control powers Φ(.10√8000/SD−2.576) both >.999999999. Sum of miss probabilities gives ≥.99999996
  per adequate cell and ≥.9999846 over all 504 including estimated siblings, conditional on full draws.
  This design calculation does not predict that genuinely inadequate low rungs will pass.
- Diagnose every red first, including failures, on fresh paired seeds. Check skew, guard losses,
  centering, clustering, solver and harness. A defect blocks registration pending repair and fresh
  declaration of affected cells. No extra draws, moved gates, relabeling or dropped cells. Apply existing
  kind_floor from contrast floor through the last red, threshold if top red. Keep historical maximum
  protection and current safeguards. No floor reduction here. Record red owners below floor.
  Before the run we expect slope coverage to fall by 0.5 to 1 percentage point at 9 and 10 clusters
  (independent-plan-review.md). A red there raises the entry by the existing rule. Only a defect-free calibration miss with 99% SE interval containing
  one and coverage upper ≥.95 could go to reporting with a roadmap owner. Otherwise suspect defect.

**Execution.** Register only the invalidated record in tests/canonical/reruns-pending.md. Name reason in declaration,
brief and registration. Pin inheritance to f692d5fe manifest SHA256
`7254b9abb44574107a1d44929cb75066aa7114195439355b4e4cc9ab1beafcaa`.
Verify hashes, schema, seeds and declared runtime (Python 3.13.14, numpy 2.5.4, sklearn 1.9.1,
pandas 3.1.1, joblib 1.6.0, scipy 1.18.1, manifest.json:5-18). Smoke used numpy 2.5.5. Pin reviewed source and environment at declaration.
tests/canonical/few_cluster_point_estimands/regenerate.py:9-16 only refits primary and reuses property data. Add a dedicated
replacement mode to few_cluster_point_estimands.py:942-1025,1108-1120,1202-1382.
Run the existing sharded worker on exactly the filtered keys, checkpoint each ROW_CHUNK.
Require exact done set. In a separate combiner replace by declared key across summary, accounting,
failures, moments, audit, replacements and timing (including deleting stale failures for replaced keys).
Retain other records with separate provenance. Enforce existing full cell uniqueness and completeness,
recompute routes, maxima, owners, gates, manifest and pages from merged record. Test missing/extra keys,
resume, unchanged inherited rows and audit replay. Preserve other historical screens and primary.
Use tests/unit/test_few_cluster_point_estimands_record.py:124-177,215-290,338. If inheritance
cannot be verified, block partial registration and re-budget the full run before launch (historical 1,228 CPU h).

probes/budget.py timed two draws per key with all fits, one numerical thread, no losses.
26.684 CPU h extrapolated, reserve twice that plus 4 for single-worker combination (57.37 total).
Seven shards in law order above cost 4.43,3.56,3.39,3.54,3.73,4.08,3.96 CPU h before reserve.
One key per worker, longest first. Four-worker waves 4/4/1 take ≤3.37 h doubled on four cores.
Cap workers at 3 GB each plus 2 GB parent, stream merge by key under 14 GB. Verify RSS and timings
on one complete largest key before scale-out, split further by keys if needed. No formal runs here.

## 6. Plots and assessment
No new result class, fitted method, engine, target family, estimand, support key, option, KINDS or
plot matrix entry. Existing plots and assessment operations keep dispatch.
Readers of estimates inherit changed intervals, covariance, withholding and bands, including
estimators/base.py:1110,1256,2266,2325, inference/results.py:832,1084,1668,1763 and
effect_curves.py:1483,1495,1525,1732. Test R/D and draw a fresh curve and its saved copy.
Keep pooled and per-fold reports and status stamping (estimators/tmle.py:10737-10769). No recomputation on load (estimators/serialize.py:322-347). Refits and sensitivity sweep retargets
re-enter the gate each time (estimators/tmle.py:4460-4485,9976-10018, sensitivity/positivity.py:1721-1729).

## 7. Documentation
Add to docs/technical-reference/conditional-effects.md after the projection formula, qualify the two-limit statement at 129-132 with the known case and link from
score calibration before Conditions. Leave X381's 488-493 alone. Use this text also in evidence.md:727-741.

> With complete point-treatment data and unchanged known assignment probabilities in the target
> population, log-ratio calibration and projection use residual-corrected arm totals for the interval
> derivative. The point estimate stays the same. A small sample can give negative totals. We blend
> toward the fitted derivative when needed for stability. These intervals remain experimental.
> Existing safeguards can withhold an interval even on ordinary data. In trials with few events,
> 5 of 703 previously reported intervals disappeared and one became available.
> In most designs almost none is lost. When one arm has hardly any events at one end of the score,
> about one in five disappeared at 120 rows and one in forty at 600. On the scope's law we lost
> 74 of 387 and gained 31 at 120 rows, and lost 5 of 211 with a logistic learner at 600 rows.
> We expect slope coverage to fall by 0.5 to 1 percentage point at 9 and 10 clusters. We never weaken
> or bypass safeguards or choose a matrix according to whether it gives an interval.

Give section 2 assumptions and formula there and update inference/influence.py:7280-7327.
Update tests/canonical/recorded-before.md:11-22,64,242 and technical-reference/method-evidence/
projection-thin-cells.md:274-277 and few-cluster-point-estimands.md:150-208,381-408 with provenance.
Update reruns-pending and generated evidence on registration. docs/roadmap.md:228-255,367-387
has no X392 entry to remove. Remove any later entry on delivery and retain any required red owners.

## 8. Order and dependencies
Independent challenge first. Integrate after X381, preserving its normalized axes, seven joint rows,
guard, maps and paired handling. Rebase around X356 difference corrections and X388 rank work if landed.
Then tests, helper, P plumbing, A insertion, docs, full checks, independent finished review before launch.
Run last after shared changes settle. Register all declared outputs. No migrations.

## 9. Open questions
None blocking. Keep S4 and existing labels. Recommend the targeted rerun with verified inheritance.
The ordinary interval cost is decided. Do not reopen it.
