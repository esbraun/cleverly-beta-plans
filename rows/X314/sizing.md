# X314 predictive sizing before registration
Rev 2, 2026-12-24

## Decision and inputs

Freeze this calculation before reading extension draws. It implements [extension.md, decision 2](extension.md) and [plan §5](plan.md). No study is authorized here. Independently review this adaptation of [the sizing rule](../../guide/studies.md#sizing), the implementation and then the declaration with its actual inputs and results.

Use the single complete independent 6,400-draw block for each of D and W. Keep the selected 400 and the 6,800 pool descriptive. Use the frozen 400 per remaining setting except for the Dprimary prediction specified below (plans `11b74042d4ff`). Validate identities, phases, keys, exact counts, provenance and all audits from complete records. Recompute each pilot statistic on its own eligible denominator. Assume independent future draws under each fixed specification. Condition every probability on numerical reports, identity, rule agreement, correct provenance and positive finite required SEs and spreads given sufficient observations. Charge insufficient resample counts separately below. List failures and exclusions explicitly. Any failure or unresolved required pilot leg blocks sizing. Numerical nonconvergence, caps, warnings and stalls stay in the analysis. Missing or degenerate diagnostic subsets stay unresolved.

First publish extension decision 1 at 4,400, updating the primary scale as below. Diagnose every flag before declaring. Compare both D and W to the two-cell oracle variance, SE distributions, error moments and W's paired main-only contrast. Cross-tabulate final convergence with exit reason, warnings and returned scores (absolute and relative to sampling error), rounds, crossings, fallbacks, errors, SEs, widths and coverage by exit where measurable. Check the closing equations, including S's 108 final misses and extreme SEs on original draws. Distinguish the outer stop from the final score test. No causal interpretation or convergence claim. Retain the 3,000 independent eligible draws requirement for undercoverage readings.

## Gate inventory

For each of EY1 and ATE use the following future denominators. Intervals are two-sided 99%. Count a required control rejection as success.

| Setting | Denominator | Required events |
| --- | --- | --- |
| S and SW | R each | Actual sparse-label lower limit ≥ .99. In S also require the nested incremental indicator lower limit ≥ .50. |
| D and W | R each | Eligible final-unlabelled lower limit ≥ .99, once per target and setting. |
| D and W | All R and separately the admitted unlabelled count | Each of eight cells needs coverage interval within [.92,.98] and both inference-scale mean and median SE/SD intervals within [.93,1.07]. |
| Dprimary | 1,200 | Coverage lower limit ≥ .90, standardized bias interval within [−.25,.25] and mean SE/SD interval within [.80,1.20]. |
| Dnegative | 1,200 | For the .70 control, coverage upper limit < .92 and inference-scale mean and median SE/SD upper limits < .93. |
| L | 3,200 | ATE only, standardized bias upper limit < −.25. |

Preserve the descriptive ladder and DA at 3,200 each and every bypass and audit gate. Retain the S/SW unlabelled calibration gate at 3,000 eligible draws. A draw must lack the sparse label and have no superseding warning to count as eligible unlabelled. The total nonlabel count therefore bounds the eligible count from above. At every candidate through 20,000 activation implies failed detection, since passing detection permits fewer than .01R nonlabels. For any expanded search check this implication afresh. If it breaks, charge the full probability of detection passing with ≥3,000 nonlabels as a conservative upper bound on the additional miss until a reviewed conditional model exists. Below 3,000 eligible draws keep the experimental reading and investigate any resolvable shortfall.

Dprimary uses both targets' **original** points, truths and SEs, identity scale, and actual coverage from the delivered endpoints. EY1 logit bias, ratio and dispersion do not enter this gate. The design test must verify equivalence of D and Dprimary generation, n, fit, folds, guards, truth, endpoint and level-scale reporting contracts before using fresh D all-draw original summaries to predict Dprimary. At library `e8935ffeb594` see `drtmle_sparse_support_laws.py` (draw, _Means.predict, estimator), `drtmle_sparse_support.py` (primary_rows) and `evidence/performance.py` (_cell), all under tests/studies. This supplies independent, higher-precision evidence for the same quantity. Block on any mismatch. Also report the full prediction using only the separate 400 Dprimary draws. Use those 400 for the original plug-in reading. Keep registered streams separate.

## Count probabilities

For n future trials enumerate the integer acceptance set by inverting the exact Clopper–Pearson endpoints with the stated inclusive or strict comparisons. Check both adjacent counts at each boundary against the actual verdict routine. Let K(R) be the first count with lower limit ≥ .99. An empty acceptance set has miss one. If K(R) exceeds R the yield gate fails and the conditional projection is unavailable.

For x successes in P eligible pilot draws use the Jeffreys predictive count, beta-binomial with parameters n, x + ½ and P − x + ½. Sum the disjoint failing tails, evaluating rare tails directly. This integrates the binomial probability over pilot uncertainty even after P/P successes. Use separate marginals for label, incremental, yield, every coverage group and each control. For subset coverage model the conditional success probability given eligibility separately from the eligibility probability, with independent Jeffreys priors within this two-stage calculation. Conditional on any admitted n, use the subset's own x and P. Maximize the **sum of the two tails** over every integer n from K(R) to R. Record the maximizing n, cutoffs and both tails. All-fit coverage uses R. Count the yield miss separately once. No independence assumption between target or group verdicts enters the union bound.

## Ratio predictions

For each gated mean and median separately let x be log of its observed ratio and P its pilot count. Reuse the 10,000 paired complete-draw bootstrap readings with subset reselection. Require all replicates valid. Record empirical dispersion `tau` from `drtmle_sparse_support_metrics.py`, the SD of bootstrap log ratios times √P. Set c = max(.80, tau), v = c²/P. Use this floor for pilot and future sampling. Report empirical and floored values. The normal log-ratio model treats c as fixed. Inspect the bootstrap shapes, tails and sensitivity to extreme records before relying on this approximation.

### Arm pooling for the repeated settings

Adapt `mtp_study_tools.py` (tau_upper, tau_from_pilot, replicates_from_pilot and per_arm_pass) on the log scale. Form eight separate pairs of independent pilot summaries, D and W for each target, group and statistic. They share the generating law and limiting calibration target. Their fitted mechanisms and guards differ. Never count ATE and EY1, all and unlabelled, or mean and median as independent pilot arms. Preserve every cell. Diagnose individual deviations |x| > 2.576√v + .01, absolute pair-average log departure ≥ .015, and every extension flag, without screening out any observations.

Use the working model xᵢ = μ + uᵢ + eᵢ with independent normal arm deviations of variance H and pilot errors of variance vᵢ and a flat prior for μ. Write V = v₁ + v₂, d = x₁ − x₂ and qₚ for the χ²₁ quantile. Since d has variance V + 2H, freeze the project's 80% upper spread including its agreeing-arm floor,

$$
H=\tfrac12\max\{0,\ V(q_{.50}/q_{.20}-1),\ d^2/q_{.20}-V\}.
$$

Predict the **same two arms**, retaining the information in their observed difference. With H fixed, set

$$
M=\left(\sum_i 1/(H+v_i)\right)^{-1},\quad
m=M\sum_i x_i/(H+v_i),\quad w_i=H/(H+v_i).
$$

The pooled predictive log center and its pilot variance are
$b_i=w_i x_i+(1-w_i)m$ and
$a_i=w_i v_i+(1-w_i)^2 M$.
These follow by conditioning each μ + uᵢ on its own observation given μ, then integrating μ with variance M. This empirical Bayes approximation estimates H once. Require a second complete prediction **without pooling**, $(b_i,a_i)=(x_i,v_i)$, so shrinkage cannot hide an arm-specific failure. Use that same unpooled formula for primary and negative ratios in both calculations.

Also publish the historical unconditional pooled sensitivity adapted to these scales, $b_i=(x_1+x_2)/2$, $a_i=V/4+H$. It allows only sampling error $V/4$ in the pooled estimate and adds a fresh arm deviation of variance H. Under the flat-prior hierarchy above, the true log ratio of a new independent arm would have posterior mean m and variance $M+H$, with $M=(v+H)/2$ for equal v. Neither calculation replaces the same-arm prediction.

With equal v, the historical agreeing-arm SD alone is $\sqrt{.5+q_{.50}/q_{.20}-1}\sqrt v\approx2.57\sqrt v$. At √v = .010 even perfectly centered pilots then give a 16-ratio union lower bound below .95 at infinite R. This structural penalty cannot establish inadequate precision for the two fixed arms. See also `test_learned_rule_intermediate_design.py` (two-arm diagnostic) and plans `fed3a2b0b86d^:rows/Fix-5/plan.md` §6.6.

### Future interval

For n future observations let s = c/√n. Assume future center noise independent of pilot error and conditionally Gaussian bootstrap deviations with scale s. The future center has variance a + s². Only s multiplies the future interval critical value. For distance D from b to a log boundary (b − log low or log high − b), charge

$$
E_U\left[\Phi\left(\frac{s\Phi^{-1}(1-U)-D}{\sqrt{a+s^2}}\right)\right],
\qquad U\sim{\rm Beta}(50,9951).
$$

The outer order statistic bounds each interpolated tail at 10,000 replicates. Integrate as in `drtmle_sparse_support_sizing.py` by upper sums at the left endpoints of the squared probability grid (2,048 panels, first integrand one). Use the fixed upper sum for the decision and report matching right sums to expose integration slack. Use grid probabilities (j/2048)² and apply the inverse beta CDF before the normal quantile. Add applicable tails capped at one. For unlabelled ratios maximize over admitted n. The smallest n suffices for interior centers with nonnegative grid critical values since the integrand increases with s. Otherwise check the full range. Bootstrap width uses the selected sample size as a first-order approximation to complete-draw resampling with reselection. Publish the additional bound $10{,}000\,\Pr\{\mathrm{Bin}(R,K(R)/R)<2\}$ for a too-small resample, capped at one and charged once per subset. Actual unreadable intervals always fail the gate.

For standardized bias δ use the pilot estimate and approximate future center SD $\sqrt{(1+\delta^2/2)(1/P+1/n)}$. Compute normal tails outside the allowed center range after moving each applicable boundary inward by $t_{.995,n-1}/\sqrt n$. A reversed range fails. For L use just the negative upper boundary.

## Binding search and reporting

For each projection sum leg misses, including dependent and coincident views. Each cell, the eight-cell calibration family and the entire study get separate lower bounds max(0, 1 − sum of applicable misses). Use individual leg misses once in the joint sum. Keep 47 statistical legs across 21 cells plus the four resample-count charges in their respective subset cells. These are planning bounds under the specified marginal approximations. They give no unconditional guarantee of success or protection against a defective fit.

Search the common S, SW, D, W count in ascending 400 steps through 20,000. At 400 even all successes fail the .99 lower limit. Retain every evaluated step because count cutoffs can jump. Require **simultaneously** for each of the two binding predictions and the at-target design that every calibration cell reaches .90, the calibration family .95 and the joint bound .90. Select the first passing step, subject to diagnosis and review. The joint minimum protects every other gated cell. Report leg, cell, family and joint results at 4,400, the candidate and its predecessor, plus the search table and limiting legs. Pin the minimum against all smaller candidates and test boundary, paired-arm, dispersion, scale, denominator, order-statistic, all-success and omitted-leg mutations.

- At target use §5 alternatives, fixed binomial rates .95, .999, .70 for nominal coverage, detection/yield and incremental success respectively, with Dnegative coverage $2\Phi(.70\,\Phi^{-1}(.975))-1$. Ratios are one or .70 for the negative control, standardized biases zero or −.60 for L. Retain the observed dispersions with the floor.
- Plug-in uses all observed centers and proportions. In both fixed-center readings set a = 0, omit 1/P from bias variance and use exact binomial tails. Keep future width, order uncertainty and denominator maxima. Publish both sensitivities even when a pilot proportion equals one. Flag plug-in cells below .90 at 4,400 or the proposed count. Keep Dprimary's binding at-target dispersion from fresh D and publish the original 400-based at-target reading at 4,400 as well. Investigate every weak reading, including separate-primary and unconditional sensitivities.

If no step qualifies, show each prediction at 20,000 and report both the analytic and fixed-grid limits of the leg, cell, family and joint calculations. Hold fixed-count controls and primary at their actual sizes. For growing count legs use beta mass outside each allowed probability interval, or the fixed rate's position relative to the interval with .005 limiting pass probability exactly on a boundary.

For each growing ratio tail with $a>0$ the analytic limiting miss is $t=\Phi(-D/\sqrt a)$. For $a=0$ use $t=0$ inside the boundary and $t=1$ outside. In these cases the decision grid tends to $t+(1-t)/2048^2$ because its first left endpoint stays at one as s tends to zero. At the exceptional fixed boundary $D=a=0$, evaluate the order-statistic formula with any $s>0$ for both limits. The analytic miss there is $E[1-U]=9951/10001$ and the decision limit uses the original upper sum of $1-U$. Add and cap tails as above. Identify any loss due solely to quadrature separately. It cannot justify a pilot-precision fallback.

Report S/SW conditional activation separately at infinity. A positive probability of an eligible unlabelled report eventually yields 3,000 such reports almost surely. Zero probability precludes activation. Leave activation unresolved when eligibility is unknown, even with positive nonlabel probability. A detection-only extrapolation cannot certify the full study when the conditional gate can activate. Distinguish a failed lower bound from proven impossibility. Expand a feasible search under independent review before considering other changes.

No automatic fallback. To invoke the guide's small-pilot rule require demonstrated pilot imprecision even after centering affected arms at target (same measured uncertainty, limiting calibration bound below .95), adequate at-target and plug-in projections with the uncertainty removed, and independent diagnosis of every weak cell. Show both finite and limiting calculations, including which pilot variances cause the loss. A ceiling, new-arm uncertainty, a control problem or persistent departure alone cannot qualify. Any fallback needs a reviewed revision, preserved predictive results and the guide's extension requirement for a plug-in pass below .90. No automatic top-up or repeated look.

Resolve defects first. Keep any reviewed genuine shortfall gated, with named owner and all probabilities with and without it. The joint probability without it must reach .90. Preserve §5's calibration, red-cell and shipping rules, including no assumed conservative exception. Freeze exact disjoint keys, sizes and gates in a fresh independently reviewed declaration before any registered draw. Never resize on registered results.
