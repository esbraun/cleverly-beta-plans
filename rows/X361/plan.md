# X361 — Arm means with flexible DR-TMLE reductions
Rev 1, 2026-12-30

## 0. Sources read

Base `f692d5fe2474410363e82ca6718dda70aaa77f76`. Source paths below start at `src/cleverly/` unless marked otherwise.

- [Scope](scope.md), [first measurements](probes/findings.md), [second attempt](probes/second.md), [counts](probes/counts.txt). The first binary confirmations are at 32bbb935. Their large tables were not retained. [Archived readings](probes/readings.txt) are aggregate evidence only.
- `CLAUDE.md` (Compatibility, Scientific changes, Tests and tooling), `docs/roadmap.md:228–244,367–389`, `docs/architecture-invariants.md:10–108` give the evidence, nuisance, width and default rules. `docs/development/contributing.md:130–172`, `testing-strategy.md:315–370` and `method-benchmarking.md:680–718` in that directory give the checks and rerun rules.
- `docs/technical-reference/dr-tmle/theorem.md:104–149,468–506,712–726`, `nuisance-conditions.md:1–53` there and `guide/linear-remainder-audit.md:10–38` give the current contract and its limits. No published paper inspected offline. No parity, attribution or new one-wrong result rests on an unread source. Section 2 derives the changed path.
- [X359 closing note](../../archive/closed/2026-12-30-X359.md), X359 plan §2, [X356 §3](../X356/plan.md), [X383](../X383/scope.md). Use the pinned source for the projection behavior.
- Planning rules in `guide/step-prompts.md:75–141`, `early-challenge.md`, `science.md`, `studies.md:243–362`.

## 1. Scope

**Decision assumption A (amend here).** On complete guarded arm fits with a flexible reduction, use ordinary TMLE and its interval when the fit divides by declared treatment probabilities. With estimated probabilities keep the point and interval as shipped and remove support. Simple reductions retain the current point, interval and label. No user option.

Apply to point DRTMLE, all arm counts, means and their functions, both reductions and orders. Decide once for the joint fit, including any accompanying observed mean. An observed mean uses its usual observed-law formula. Keep an observed-mean-only request outside the change. Keep explicit empty guards, TMLE, projections, missing-data constructions, survival and longitudinal fits outside. No new target or support row.

**S1 stands.** On law two with a wrong main-effects outcome regression, the residual spline alone gives 1,429 hits in 2,597 supported binary ATE intervals out of 3,000 fits. Every supported score passed. At seed 50100 the residual spline gives .047241 [−.011018,.105087], supported, just a dependency FutureWarning. The pinned continuous reproduction gives .622133 [.376979,.870267] for trees at seed 36100, experimental without a fit warning, truth 1. Trees cover 141/200 and cubic 191/200.

There is no usage denominator. On the 200 paired binary draws per setting in `known.csv` and `estimated.csv` (tree, cubic with its width supplied, 100-step outcome reduction), 400/600 declared fits switch, including 181/361 supported ATEs. Of 333 supported estimated ATEs, 167 lose the label (167/600 fits). Zero plain fits switch. All otherwise admissible guarded fits using default ensembles for the reductions meet the flexible condition.

**Smallest fix.** Route through the existing empty-guard calculation. This keeps the bounded substitution estimate, ordinary safeguards and joint curve. The earlier additive correction gave 1.051923 for a binary mean and the shifted score had no root. With estimated probabilities dropping corrections has no such justification. The remaining displayed interval can still be too short.

## 2. Theory and exact decision

### Before fitting

1. Use the requested guard to validate settings. Use `missing_data_route` (`estimators/composite.py:96–151`) before considering any fallback. Only a nonempty request, no `effect_modification`, route `complete`, discrete arms and at least one counterfactual mean functional qualify. Resolve the original estimand declaration as in `estimators/drtmle.py:1932–1957` (`None` and `"all"` include arm targets). Keep this scope on cached subsets. Reject adding an arm target to an observed-only cache with the construction mismatch error in §3. Never enter from a composite view. Keep the existing projection branch first.
2. Read the families the **requested** construction trains, before calling `guard_in_force`. Univariate reads qr, gr1, gr2, each with p=1 input. Bivariate reads qr with p=1 and gr1 with p=2. Ignore gr2 there. Even a single guard trains the initial diagnostic families (`estimators/drtmle.py:863–869,1436–1444,1689–1725`, `estimators/reduced.py:982–1050`). Screen all trained families, including diagnostics, so none of those fits or their reported scores must be trusted on the ordinary branch.
3. Read `reduced_outcome_learner`, `reduced_treatment_learner`, `reduced_mechanism_residual_learner` respectively. For None substitute outcome, treatment, outcome respectively, once. Remaining None means default ensemble, flexible (`learners/super_learner.py:904–958`). Never instantiate a default to find out. Never use the qr slot as gr2's fallback.
4. **Simple requires every read slot to pass both tests below.** Record failing slot names in the order above. Unknown or failed reads are flexible. No observed or predicted outcome, realized arm allocation, training success, rank, score, clipping, estimated precision or support verdict enters the choice.

**Test I, recognized finite design.** Require `_support.donsker(z)` and one of the following exhaustive forms. Exact types only except for the explicit declaration protocol.

- LinearRegression, LogisticRegression or cleverly GLM (the three at `_support.py:1964–1971`). For GLM limit interactions to integers 1 or 2, also inside a pipeline.
- Exact sklearn Pipeline with just one of those finals and zero or one transform. Accept exact StandardScaler, PolynomialFeatures with integer degree 1–3, or SplineTransformer with string knots uniform or quantile, integer degree 0–3 and integer n_knots 2–5. Integer settings here mean built-in int excluding bool. No nesting, searches, ensembles or other steps.
- A standalone class defining **on the class itself** both `cleverly_learner_family` equal to `"parametric"` or `"donsker"` and the existing `cleverly_design_columns(p)` method. Require a deterministic exact nonnegative built-in int count excluding intercept for a fixed finite family with sample-invariant dimension. Reject bool, inherited-only or missing declarations. This relies on truthful declarations like the primary gate. A family marker alone only bounds width from below. Do not special-case study imports or class names.

**Test II, fixed dimension.** Read `design_columns(z,p,0,indicators=False)` from `_design_width.py:405–458,934–1015,1094–1141`. Require no lower-bound flag and **1 + total ≤ 4**. Reserve one intercept even if omitted. Use the helper's spline partition-of-unity convention. Check form and setting limits before expansion. Treat any exception in the recognition/count read as flexible. Ordinary declaration errors still follow normal validation. No global change to Donsker or width logic.

The gate operationalizes a fixed small number of coefficients per scalar regression with stable limits. Four is the smallest uniform envelope containing the intercept and three powers of the registered cubic, including for the two-column logistic interaction design. This is a conservative scope for retaining the old equations, not a finite-sample coverage theorem. The primary and reduced consistency, empirical process, conditioning and solve assumptions still matter. A custom learner with unverifiable width cannot get through just by declaring Donsker.

**Alternatives.** The Donsker list alone accepts arbitrarily many spline knots (`_support.py:2023–2032,2101–2133`). A strict list of the three plain types would discard a measured cubic. A list with no explicit widths on the study wrappers moves 3,902 declared table rows in the screen below. A size rule could keep many more designs. Compare 50d ≤ m, using the .02 tolerance from `_support_families/_limits.py:7–15` on each reduction's own training rows. In the unweighted in-sample experiment m is the smaller arm size for qr and n for the other two (`estimators/reduced.py:772–812`).

That tolerance is for an outcome regression. Even with independent fair assignment and fixed equal cells, regress 2A−1 on d cell indicators. Conditional on the cells, the fitted value in cell j has second moment 1/m_j. Its training mass is m_j/m. Thus the expected empirical squared norm about truth zero is exactly d/m. A .02 rule admits d=m/50 forever and need not even give convergence to zero. Selecting on realized arm counts at equality can also mix two different estimators at first order. Use the fixed rule across sample sizes, weights, clusters, strata, folds and repeats. It forgoes some precision even for benign large samples. No rescue from extra rows or an honest split.

### What is estimated

Let P be the target law (for fixed nonnegative weights w, P f = E[wf]/E[w]). Under consistency, conditional exchangeability and positivity, ψ_a = P Q₀a(W), Q₀a = E_P[Y | A=a,W]. Require the declaration g_a to be the actual conditional assignment under P, bounded away from zero. A false declaration has no protection. Use `divides_by_declaration(data)` (`data/known_mechanism.py:383–406`), never `randomized=True` alone.

For the ordinary branch, with Pn the normalized weighted empirical mean, H_a = I(A=a)/g_a and final q_a, target Pn H_a(Y−q_a)=s_a≈0, report Pn q_a. Put U_a(q)=q_a+H_a(Y−q_a). For a fresh observation, conditioning on W gives
`P U_a(q) − ψ_a = P[(1−g₀a/g_a)(q_a−Q₀a)] = 0`
for every fixed q. Hold each trained function fixed in P. With q∞ any common limit,
`ψ̂_a−ψ_a = (Pn−P)U_a(q∞) + (Pn−P)[U_a(q)−U_a(q∞)] − s_a`.
For splits read the second difference fold by fold with the corresponding empirical masses. At truth the derivative of the conditional mean contributes H_a(Y−Q₀a) and that of the marginal law Q₀a−ψ_a. At a wrong limit the difference is (1−H_a)(q∞−Q₀a), still mean zero. The reported curve uses (w/mean(w)) [U_a(q)−ψ̂_a]. This follows also by differentiating the normalizing denominator. Sum within independent clusters and use the shipped variance/reference and leverage corrections. For estimated weights the ordinary interval conditions on supplied weights.

Require s_a negligible at inverse square root of the independent unit count, finite second moments, nondegenerate variance, L2 convergence of unit contributions and a negligible scaled second difference. In sample require stochastic equicontinuity (e.g. a suitable Donsker class). With fixed folds, at fixed limiting tilt the held-out difference has conditional variance bounded on the root scale by its training-conditional second moment tending to zero. Also require equicontinuity for replacing that tilt by the common fitted tilt, since it sees validation outcomes. For clusters require a unit CLT and no dominating cluster. For fixed repeats sharing this leading term the median has it too. Retain existing split adjustment. These conditions concern primary fits even when reductions disappear.

Use the joint curves. Difference subtracts, log RR uses D₁/ψ₁−D₀/ψ₀, log OR uses D₁/[ψ₁(1−ψ₁)]−D₀/[ψ₀(1−ψ₀)] on their domains. PAR and PAF retain the observed mean and its covariance. For strata apply the same identity inside each stratum and retain the empirical stratum masses. Keep existing parameter-space and sparse statuses.

**Linear remainder.** No estimated-index reduction survives the changed numerical path. For retained guarded fits subtract only solved corrections (`inference/influence.py:6431–6460`). With estimated g, if F is outcome error minus its conditional mean given g₀, the conditioning leftover includes P[F(g₀−ĝ)/ĝ] since the multiplier is measurable given (ĝ,g₀). Indeed P[E(F | ĝ,g₀)(g₀−ĝ)/ĝ] equals that expectation by iterated conditioning. Replacing the denominator by g₀ changes it by P[F(g₀−ĝ)²/(ĝg₀)], quadratic under bounded residuals and positivity. The mirror branch has the corresponding outcome-index issue. It vanishes for zero residual (H1), preserved level sets (H2), or under the usual joint consistency and rate conditions. Width cannot establish these. No new interval is shipped on this branch. Assumption A preserves legacy display even outside verifiable H1/H2, a limit relative to `guide/science.md:57–68`, with no new validity claim. Existing withholding, including `reduced_regression_plugin` on guarded estimated replicate designs, stays.

## 2a. Early challenge

**1. Can it work?** Checked before the design ([receipt](probes/second.md)). In `probes/forms.py`, after ordinary targeting put r_a=Q₀a−q_a and subtract (H_a−1)r_a from the plug-in summand and curve with the same interval machinery. The resulting U is U_a(Q₀). This oracle knows more than an index regression. The ordinary fit sets r=0. Both comparisons keep the evaluation scale, bounds and downstream interval safeguards. On law two binary, paired seeds 70000–72999, n=1000, the old residual spline's .5543 needs +.3657 to reach .92. Oracle gain .3904, ordinary .3947. Coverage for control, treated, ATE and ATE mean SE/spread are .9543/.9550/.9447/.9994 and .9500/.9507/.9490/.9830 respectively. In the retained pilot the two ATE counts are 186 and 188 of 200.

Fresh independent prototype draws (`probes/ordinary.py`) use the residual spline request and default bounds. At n=500 seven of 3,000 declarations meet the bounds refusal. Among 2,993 intervals the three coverages are .9566/.9556/.9562, ratio 1.0124. At n=4000 all 3,000 return intervals, .9490/.9520/.9503, ratio 1.0032. These are diagnostics for ordinary inference on one law, not study gates.

**2. Which routes?** The following table is also the required integration test matrix. Replicate [attack.py](probes/attack.py), [edges.py](probes/edges.py), [repair_edges.py](probes/repair_edges.py) [orders.py](probes/orders.py) and [extra_routes.py](probes/extra_routes.py) with the built method. The probes patch in memory and do not implement the final records, warning or rendering.

| Route | Disposition and witness |
| --- | --- |
| Direct, prepared data, study API | Covered. Four probability forms give .275 at exact law. Study and direct finite fit .233489. Include planned fit cost, saved learners and reordered labels. |
| Single Q, single g, both, reversed, empty | Covered. At 50100 the first three declared spline requests match empty .053533 [−.007690,.114153], D06.none. Reversed with supplied folds gives .055305 under both orders and both reductions ([orders](probes/orders.txt)). Explicit empty unchanged. No correction rows on fallback. |
| Univariate, bivariate, either update order | Covered. Activate each slot alone. In bivariate gr2 alone cannot switch (observed .062151 with the two guards retained). Test both orders against empty. |
| Foldwise, pooled, supplied splits and repeats | Covered. Five folds give .053958 either way. Two draws .053003. Check every draw and the median, including stored curves. Constructor still refuses two foldwise folds. No fold targeting or CV evaluation. |
| Fixed weights, zeros, strata, clusters | Covered. Quarter zeros .027765, stratified .054999, 200 clusters .053955. Check within-stratum curves and t references. Sample-law declaration with tilting weights and requested guards remains refused. |
| Estimated weights and replicate designs | Covered. Ordinary conditional interval on fallback. BRR fixture has df 16 with declaration, estimated guarded retains reduced_regression_plugin. Replicate refit, jackknife, case-control and two-phase refusals unchanged. |
| Empty cells, one outcome value, unconverged | Refuse absent arms as below. All-one binary sample refused. Constant treated arm .490604 ATE, constant_arm_cell_plugin. One step of size bounded by 1e−6 in the iterative solve gives .249386, failed mean score. Never retry the other branch. |
| Contrasts, units, strata, multiple arms | Covered. Three-arm run .272034 first reported contrast. RR 1.105965, OR 1.240133 on the binary pair. Adding 42 to 10Y takes .868713 (.130268) to 8.687133 (1.302684). Also test observed mean, PAR, PAF and custom difference. |
| Saved results, refits, bands, bootstrap, retargeting | Covered. Round trip, refit and same-bound target .053533. Two valid sweep points run. Check edited estimators in both directions. Test band and four bootstrap draws against explicit empty. |
| Refuters and companion | Covered. Three placebo, three noise and three subset refits all use empty, subset n=700. All nine estimated counterparts keep both guards and are experimental. Initial companion only on fallback. |
| Estimated g | Covered. Spline .074110 [.015530,.131964] loses D07 support, unchanged arrays. Repeat with folds, outer cap, saved result, retarget, band, bootstrap and refit. |
| Missing and projection | Untouched. Randomized missing and composite yielded six and four correction rows. Cross-fitted missing refused. Declared projection still keeps Q. Check estimated projection withholding too. |

**3. Three hardest inputs.**

- **Unsupported arm.** At 50100 give all treated rows zero weight. Today the guarded learner fails. Blind routing returns .011928, SE .044831 despite no treated score information. Refuse before fitting. Conversely [limits.py](probes/limits.py) has 51 treated among 260, including one at probability .05 and none at .04. It needs no positivity invention at individual index sites. The ordinary treated mean is .782692 with sparse_arm_plugin.
- **Floor disagreement.** Cluster i by i mod 9. Changing only the effective guard gives ATE .052396 with influence_curve, fit floor 9, key floor 10. At 10 and 14 clusters arm statuses still use the guarded 15 floor. The repaired prototype reads 10 in both places, few_cluster_plugin at 9 and ordinary at 10, 14 and 15, exactly like empty.
- **Stale support.** Replace the estimated spline with linear reductions on the estimator after fitting. Retargeting silently changed .074110 experimental to .076730 supported. The cached construction check catches that and both declared directions. On the declared tree, [.25,.75] moves 126 rows and formerly changed ordinary .053533 to .058520. Reject it.

**4. Stop.** No change if ordinary routing cannot reproduce the empty-guard points, joint curves and eligible intervals, if it needs a new limit argument, or if the oracle/ordinary comparison fails on verification with unchanged safeguards. A broken implementation goes back for repair. Never choose by scores or measured coverage. Apply the two-round stop of `guide/early-challenge.md` to unresolved blockers.

## 3. Code

### Decide, fit and store

- Add a private pure decision helper next to `DRTMLE.guard_in_force` in `estimators/drtmle.py:857–871`. Return an immutable record with scope, declaration use, requested and effective guards (ordered), reduction, actual fold mode, and ordered triples (family, d or None, passed). Derive fallback and experimental flags from that record. Outside scope keep current behavior. Factor out the requested family list to avoid recursion. Call the same helper from preflight, planning, fitting, classification and cache validation. No mutation of settings, no switch after a failed fit.
- Keep constructor validation, primary split checks and all current declaration, companion, target and missing-data refusals (`drtmle.py:1048–1134,1799–2010`, `estimators/tmle.py:8094–8122`). Retain signed-slot checks against requested families on fallback, including classifiers inherited from the outcome slot. For fallback require at least one positive-weight observation per arm overall and per fitted stratum. After existing checks, raise DataError “No positive-weight row in arm {label}. Its targeting score is unidentified.” Insert “ in stratum {value}” before the first period when applicable. Keep ordinary checks on primary training splits (`estimators/_strata.py:116–157,277–346`).
- Use the effective guard at `drtmle.py:904–974,1160–1226,1272–1289,1303–1337,1436–1470,1503–1616`. On fallback run the existing empty path from the start. No inner fits, slabs, alternation, reduced learner cost or outer cap. No reduction-only leave-two-out or one-step restriction at run time. Primary fold assignments and repeats survive. Pooled and foldwise reductions are both inactive, record the existing empty pooled sentinel. Retain the ordinary initial companion predictions with its own declaration, leave ReducedFit.evaluation absent.
- Add optional keyword-only frozen record fields to the nuisance and ReducedFit (`estimators/_nuisance.py:794–840`, `drtmle.py:254,304–338,368–379`). Preserve through replace, learner stripping, draw zero and each repeat. Empty corrections, no reduced or inner payload, solved_corrections false, true primary convergence status. Use existing score, leverage, median, variance and joint band sequence (`tmle.py:5378–5489,5623–5675,7053–7078,11113–11160`). No correction calibration. Use stored joint ordinary curves in `estimators/base.py:1256–1279,1428–1446,1564–1604,1654–1690` and `inference/influence.py:5853,6156–6212,6431–6460`.
- On estimated flexible fits change no arithmetic, correction state, split policy or withholding including pooled fits. Keep the constructor settings in both branches for reproduction.

### Support and display

- On fallback use only actual primary learners in `_support.py:2418–2458`, build the existing empty key at `:3035–3041` and leave projection keys at `:3159–3187` alone. Use only existing eligibility, including D06.none and its three-arm counterpart where applicable (`_support_families/_drtmle.py:140–182,266–275,330`). No automatic support. In `point_fit_floor_family` (`_support.py:2828–2851`) return None for fallback before asking the data-free foldwise question. Match the key at `:1137–1167` and empty floor 10 throughout (`_inference_status.py:170,340,661,856–901`, `tmle.py:2258–2277,10814`).
- Add a default-false flexible-estimated flag to Classification (`_support.py:4333–4380`). Set on the result of classify_key in classify (`:7072–7123`), append the second notice below once to the experimental reasons in _configuration_support (`:4916–4956`). Propagate across point, per-target and simultaneous support including restamping (`:7193–7299,7554–7620`). Never upgrade a refusal or remove an existing limitation. Keep raw key lookup unchanged. Include mixed observed means in this joint fit decision.
- Emit one recorded UserWarning per affected public fit next to `tmle.py:5460–5469` using `_warnings.py:126–158,403–424`. Deduplicate across strata, draws and internal resamples. Render the same message in ReducedFit.describe, text, HTML and fit record. List failed slots and both guards using the stored record. Use these two messages respectively.
  - “Flexible reduced regressions ({slots}). Requested guard={requested}, effective guard=(). Ordinary TMLE uses the declared treatment probabilities. Its interval requires a correct declaration and the usual inference conditions.”
  - “Flexible reduced regressions ({slots}). Requested and effective guard={requested}. The guarded estimate is experimental. Its interval, when shown, may be too short.”
- Branch before the projection-specific mismatch explanation in `estimators/_method_summary.py:118–120,720–759,811–856`. Show no alternating solve on fallback in `validation/_fit_record.py:454–501`. Report actual weighting and refit behavior in `validation/_weight_calibration.py:2441–2446` and `validation/_learner_assessment.py:1688–1693`. No D1/D2 calibration claim from the original request alone (`validation/_interpretation.py:2115–2136`).

### Reuse

- Store and load the decision under existing version checks (`estimators/serialize.py:118–141,195–245,322–347`). No rewriting old estimates or migration promise. Refit from requested settings on the new data, including bootstrap (`drtmle.py:1626–1658`, `tmle.py:12815–12872`). Never copy the prior effective guard onto new settings.
- For cached targeting check each draw before any solve in `tmle.py:9976–10047,10110–10140,10384–10421` and the sweep entry (`drtmle.py:974–1046`, `sensitivity/positivity.py:1451–1479,1517–1534,1763,1889`). If original or current construction is in scope, require identical record, consistent reduced/inner presence as on the original route and, when declared, identical uncut probabilities by row and arm code. Missing required record or mismatch in either direction raises DataError “The cached DR-TMLE construction differs. Fit again.” Do not infer scope from a retarget subset. This is no general identity test for learners of equal width.
- For fallback apply the initial known bounds check also to new bounds before using the cached propensity (`tmle.py:5164,5333–5376`, `data/known_mechanism.py:604–632`). Count moved units with truncate(bounds).units and reuse moved_known_values_refusal unchanged. Keep the projection check separate. Use ordinary sweep costs when solved_corrections is false. Same-route retarget keeps the decision, notice and label restriction.

## 4. Tests

Make §2a executable at the public boundary. Use `tests/unit/test_known_treatment_mechanism.py:64–81,220–240,510–544,619–652,702,737,754,907–953` and a dedicated arm-routing test module. Compare estimates, cluster sums, raw and stored curves per arm and difference, covariance, SE, interval endpoints, statuses, score rows and support to explicit empty or frozen pre-change fixtures as appropriate. Exact comparisons for discrete outputs, absolute floor 1e−12 and relative 1e−10 for paired arithmetic. Use the existing exact-law solver tolerances for truth. Require the following controls.

1. At the two-arm exact law assert truth .275 for all four declaration forms. Reconstruct each row of H and U independently from the declaration and final counterfactual predictions. On the wrong-Q finite fixture require nonzero treated and control residual contributions and different counterfactual columns. Flip residual sign, swap arm columns, remove I, replace g by arm frequency, interchange subtraction order and omit the covariance in turn. Each must fail. Repeat the formula with normalized unequal weights and clusters, check zero weights give exactly zero contribution and multiplying all weights by 17 changes nothing. A wrong but admissible declaration must actually change the fit.
2. For qr, gr1 and gr2 independently use 4 and 5 quantile pieces and a never-fit flexible learner. At 4 compare with the guarded reference and require a nonzero solved term on the finite fixture. At 5 require zero reduction calls on declared fallback. On estimated g require actual fits and identical guarded values including the nonzero term, even for D11. Force guard filtering, miss the gr2 inherited slot, count bivariate gr1 as one input, screen inactive gr2 and bypass the support restriction one at a time. Each mutation must break a test. Exercise None, both markers, subclass, missing, throwing, negative, bool and floating counts, ensemble, polynomial, spline and GLM limits, ties and equal fitted ranks. Vary n, allocation, Y and weights with settings held fixed.
3. Assert the exact notices, one warning, both guards, no fictional projection, outer iterations or corrections on fallback, and no notice on simple, observed-only or empty controls. Compare cached subsets to the parent, mutate declaration, guard and reduction after serialization, test both crossing directions and unchanged guarded retarget. Refit after a genuine settings change must recompute. Check selection after bootstrap and after refutation. Retain failing ordinary scores and all ordinary statuses even when support is experimental.
4. Keep `tests/unit/test_replicate_weights.py:1389–1421,2134`, `test_cluster_jackknife.py:418` and X359's `test_drtmle_projection_once.py` as controls. Run missing, case-control, two-phase, study, serialization, support, assessment, plot, docs and full repository checks. Where `tests/studies/support_cases.py:490,1070–1241` represents a measured guarded cell with default ensembles, instantiate the actual registered reductions. Keep separate negative tests with the previous defaults. No widened tolerances or altered study gates.

## 5. Studies and measured price

### Registered evidence

[Registry totals](probes/exposure.csv) and [cell list](probes/cells.csv) come from `probes/studies.py`, `exposure.py` and `cells.py` over the committed primary and property tables of all 250 entries. Counts include controls and repeated uses of one sample. They describe settings, not independent replicates. Mapping uses runner settings and actual reduction factories for the foldwise variants. The list names every mapped row including the untested floors and gates (smoke=0). Only seven rows across three settings have a one-draw numerical smoke. No inference about historical per-fit labels from summary means.

Supply the exact existing width protocol on ColumnLogistic (p when columns is None, otherwise len(columns)) and CubicLeastSquares and CubicLogistic (3 each). See `tests/studies/canonical_drtmle.py:192–219,338–345,367–373` and `tests/studies/drtmle_one_wrong.py:297–347,431–473`. No changes to their fits. Test primary width accounting too. A wrapper lacking that declaration outside the repository falls on the flexible side.

| Disposition | Studies and basis for decision |
| --- | --- |
| Stands, same guarded fits | known-treatment-mechanism-drtmle, drtmle-one-wrong. Paired guard_qg n=2000 and q_wrong_g_known n=4000 both match, ATE .193791 and .083466. See also canonical_known_mechanism_drtmle.py:174–201. |
| Stands, simple reductions | canonical-drtmle, canonical-stratified-drtmle, canonical-multi-arm-drtmle, drtmle-foldwise-n1500, multi-arm-drtmle-foldwise, stratified-drtmle-foldwise. See canonical_stratified_drtmle.py:295–313, canonical_multi_arm_drtmle.py:272–278, multi_arm_drtmle_properties.py:222–238. |
| Stands, same floors and controls | few-cluster-floor-tmle, few-cluster-arm-means, few-cluster-point-estimands, clustered-arm-reference, clustered-unequal-cvtmle, clustered-few-cluster-tmle. See few_cluster_floor_tmle.py:571–585, few_cluster_point_estimands.py:354–355,621, clustered_arm_reference.py:449–465, clustered_unequal_properties.py:250–259, clustered_few_cluster_properties.py:233–241. |
| Stands, same diagnostics | refuter-calibration-point, small-sample-wald, default-simultaneous-bands. See refuter_calibration_point.py:516–538, small_sample_wald.py:368–377,498–503, default_band_properties.py:202–204. |
| Stands, withdraw flexible support | drtmle-foldwise, only ate__spline_qr (n=3000, R=1200). Draw zero .052793 [.016056,.089315], D11 supported becomes experimental. Same numerical double-robustness property. See drtmle_foldwise.py:112–119,156–170,188–205 and drtmle_foldwise_properties.py:579,646–668,710–733. |
| Unaffected | Remaining 232 outside mapped arm settings, including projection-methods (11 declared projection properties). No change to the projection basis or equations. |

12 primary plus 3,912 property rows declared, 58 plus 180 estimated. Predicted numerical moves zero. One estimated property row at risk of label loss. The large files marked S in all 18 named studies are absent, so the exact replicate count losing support is unknown. Recheck mapping against the build. No fix to a registered statistic, evidence of invalidation or numerical change requiring a Recorded before note. Document the support restriction separately. No rerun pending and no new study, **0 study CPU-h**. Ordinary support uses exactly the existing empty estimator and gates. There is no new calibration, comparator, power or joint-pass claim to size.

[Smoke](probes/smoke.txt) took .00334 CPU-h for eight fits and the summary scan .0134 CPU-h. One serial shard for both, one numerical thread, well within 8 h and 14 GB. The slowest new fit cost 5.094 CPU seconds, about 1.70 CPU-h for 1,200 draws if repeated. No such repeat requested. If an unexpected change invalidates a gate, stop for a fresh declaration and sizing before any run. Diagnose reds on paired fresh seeds. Only a defect-free row with 99% SE-ratio interval containing one and coverage upper end ≥.95 can be finite-sample red. No conservative exception, dropped rows, extra draws to pass or looser gates.

### Boundary experiment

In [grid.py](probes/grid.py) take V,W independent standard normals. Draw A and Y as Bernoulli with logits .6V−.4W and .5V+.5W+.75VW+A(.5+.5V+.25W). Truth by product Gauss–Hermite quadrature with 100 nodes per axis. In sample, both guards, logistic main effects (wrong Q, correct estimated g or declare truth). Change one slot at a time with cubic partners. Use empirical quantile pieces, cell averages in qr and gr2, cell proportions in gr1. This directly tests d=k including the intercept. It does not rely on the learner recognizing a spline.

100 paired draws per n, stream [361241,i,n]. ATE hits out of 100, all intervals displayed. Entries in order **4 / 5 10 20 50 100** pieces. First entry stays guarded. For declared probabilities every entry after the divider becomes 95 hits on its paired ordinary controls. Estimated hits stay as shown.

| n | slot | declared before | estimated |
| --- | --- | --- | --- |
| 500 | qr | 95 / 96 96 93 84 64 | 97 / 96 96 95 84 63 |
| 500 | gr1 | 95 / 95 95 95 93 89 | 95 / 95 95 95 96 89 |
| 500 | gr2 | 96 / 96 95 93 66 50 | 96 / 94 97 91 66 48 |
| 1000 | qr | 94 / 94 92 93 93 88 | 95 / 94 93 95 92 92 |
| 1000 | gr1 | 94 / 95 95 95 94 91 | 95 / 95 95 95 95 89 |
| 1000 | gr2 | 94 / 96 95 93 81 58 | 95 / 94 95 95 75 49 |
| 4000 | qr | 94 / 95 95 96 96 96 | 95 / 96 95 97 96 95 |
| 4000 | gr1 | 97 / 97 97 97 97 96 | 96 / 96 96 96 96 96 |
| 4000 | gr2 | 97 / 97 97 96 90 84 | 97 / 97 96 96 90 73 |

All-cubic hits in ascending n are 96/94/97 declared and 95/95/96 estimated. See [grid.txt](probes/grid.txt) for both arms, SE/spread by cell, scores, current support, paired empty labels and ratio-rule counts. At 1000 rows and 100 gr2 pieces, declared arm hits 73 and 34, ATE hits 52 of 92 supported. All 100 scores pass. A cell's MCSE can reach .05. Draws repeat across configurations. Treat as a sensitivity screen only. The 3,000-draw archived confirmation in §1 concerns the spline. No new undercoverage claim from this screen.

Run boundary.py for counts. The fixed screen retains 900 of 5400 per source, with ATE hits 856/900 declared and 861/900 estimated. The remaining 4500 have 4079 and 4054 hits. Replacing the declared fits gives 4275 hits and 2880 supported instead of 2876 (four gains). Estimated loses 2771 supported readings, zero intervals. Applying 50d ≤ m instead retains 3105 (2959 and 2961 hits), rejects 2295 (1976 and 1954 hits) and would keep 1684 extra estimated support labels. Declared totals after routing are 5131/5400 fixed and 5139/5400 ratio. The screen alone cannot choose between them. Section 2 gives the consistency objection.

Price of mistakenly switching even the good cubic, mean ATE interval width on 200 paired draws each ([counts](probes/counts.txt)) from .4123 to .6072 on continuous law two (+47%), .09127 to .09260 on D06 (+1.5%), .05961 to .06291 on law L (+5.5%). Those particular simple fits stay guarded. No level or precision guarantee for an arbitrary discarded learner.

From probes run grid.py known 100 and grid.py estimated 100, then ordinary.py, grid_read.py and boundary.py. One single-thread shard each for the first three costs .4793, .4341 and .0447 CPU-h respectively, .9581 total. Checkpoints by draw and setting. Use at most two concurrent workers, each well under 1 GB in the smoke. These exploratory counts are outside the registered study budget.

## 6. Plots and assessment

No new public result class, fitted method, engine, target family, estimand, option or support-key value. Existing point DRTMLE and empty-guard entries cover these results. Add no KINDS or exemption to `tests/unit/_capability_sweep_support.py`. Exercise a fallback and an estimated flexible result in the point fixtures of `tests/unit/test_plotting_result_matrix.py` where available. Public plots continue reading the same objects, scales, stored intervals, curves and labels. Assert plotted values against the ordinary reference and experimental annotations against the result where shown.

- `validation/score.py:813–852`, `validation/drtmle.py:680–700`. On fallback score_check tests ordinary scores and identities. No fabricated passing correction rows. Direct correction_check has zero rows. Assessment corrections is NOT_APPLICABLE with INVALID_DECLARATION “the fitted DR-TMLE guard subtracts no correction term” (`assessment.py:536,1817–1841`). Estimated flexible fits keep real score and correction checks. Neither check can restore support.
- Refuters using refit follow §3 (`validation/refute.py:5932–5968,6916–6918,7218,7434–7464,7630–7645`). Preserve placebo's new empirical arm-share declaration, subset's sliced rows and noise's existing companion removal. Check their routes as in [edges](probes/edges.txt), including captured warnings and no calibration promise from skipped guards. Stored draws and functions of the joint estimates read the fitted arrays. No rerunning a discarded correction.
- Sweep and fit assessment use the construction check and ordinary cost in §3. Other validation, sensitivity and refutation operations retain their applicability and reasons. They consume either the same fitted fields, a refit or the cached targeting entry above. Test the capability sweep against both branches.

## 7. Documentation

Follow `tests/docs_map.py:436–449`. In `docs/technical-reference/dr-tmle/` update index.md and supported-estimands.md with the decision table and observed-only, projection and missing exclusions. Put the exact dimension convention, declaration trust, default resolution and four/five examples in nuisance-conditions.md. Give the identity and linear limitation in theorem.md, guard and fold behavior in targeting.md, paired warning and score examples in diagnostics.md and the evidence boundary in validation-programme.md.

Update sibling point-treatment-tmle.md, inference.md (especially line 70 on statuses) and nuisance-learners.md. Explain conditional inference with estimated weights, bounds, cache edits, user responsibility for validating primary learners and the precision trade. In method-evidence/known-mechanism-dr-tmle.md, dr-tmle-foldwise.md and dr-tmle-one-inconsistent-nuisance.md identify which evidence still applies. Keep recorded study readings. Update DRTMLE docstrings and examples. No X361 detail found in the pinned roadmap. Remove a live X361 entry on delivery if one appears, preserve other rows.

## 8. Order and dependencies

1. Independent plan challenge before library work. Check findings with their scripts, obtain the additional challenge if the rule changes. Build from the reviewed revision.
2. First add failing numerical, boundary and route tests and the truthful study declarations. Then implement the shared decision, refusal, nuisance record, solve and cache checks together. Finish classification, warnings, assessment and docs before checking the suite and paired study smoke.
3. X359 stays closed. X356 changes how projection terms are represented at the reduced regression boundary (`estimators/reduced.py:830–892`). Arm regressions have no modifier basis. Keep the projection branch ahead of the arm decision, share only the effective-guard interface and rerun both projection suites after integration. No edits to the basis, projection normalization or term-wise score.
4. Independent finished-change review before study launch or merge. Record deviations and rerun classifications. X383 can use this reviewed split between requested and effective guards. Leave its policy and all calibrated floors to that row.

## 9. Open questions

- **How much simplicity is enough?** Use the four-coefficient envelope. The coverage screen can expose trouble but cannot certify a larger class. Accept the lost precision in §5 for unreadable widths.
- **Does an estimated interval become trustworthy after a passed score?** No. Apply A with the explicit warning even on a passed score. No support through a fold or a post-fit contrast.
- **What if the declaration is wrong?** Keep existing checks for form, law and truncation. State the identifying assumption to the user. Do not infer correctness from balance or the completed fit.

No outstanding owner decision blocks challenge.
