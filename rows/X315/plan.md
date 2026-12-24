# X315 Narrow the calibrated variance on well-supported fits

Rev 3, 2026-12-24 (pair ranks in §3 and safety sizing in §5)

## 0. Sources and evidence boundary

Library anchors below are at `b8da26d12e79ef2aeb272c4f4359bf7341aab83f`. Paths beginning
with `estimators/` are relative to `src/cleverly/`. Plans baseline `801776f56d24`.

* [Scope](scope.md) and its probes identify the paired shift. The 40-draw on/off check
  (`tests/diagnostics/x315_calibrated_variance/run.py:29-77`) identifies the intervention,
  not its mechanism. `docs/roadmap.md:653`, `tests/studies/evidence/red_cells.py:1287ff`
  and `docs/technical-reference/method-evidence/red-cells.md:164,178-181,885-886,898-903`
  enumerate **12** owner rows. The latter page's introduction at line 89 undercounts them.
* `estimators/_propensity_calibration.py:113-228,231-322,325-390,427ff` gives the actual
  count-constrained weighted PAVA, bounded shape, pair and stratum rules.
  `docs/architecture-invariants.md:10-51,1016-1046` and
  `docs/technical-reference/inference.md:695-753` give the contract.
* Historical plans `e26c9ef7c2fe:rows/X151/fixes/F18/plan.md` §§3-5,8 and
  `861e276f:rows/X151/fixes/F18/step6/declaration.md` §§3-5 record the decision to keep
  targeting and within-level shape, the original scale laws and M1. The controlling
  thresholds are in `tests/studies/sparse_arm_support.py:95-144,290-315,630-652,680-702`.
  [X313's declaration](../X313/sas/declaration.md) changes the clustered confirmation and
  carries the iid evidence. The fresh check below is independent of that registration.
* `docs/development/method-benchmarking.md:135-208,673-730`,
  `docs/development/testing-strategy.md:249-305` and [the study rules](../../guide/studies.md)
  govern the rerun, failure accounting and design reviews. This change uses finite-sample
  algebra below. It makes no claim from an external isotonic efficiency theorem.

## 1. Scope and stop conditions

Keep the default and public switch. Investigate a single change to the minimum number of
carriers in the existing variance calibration on eligible in-sample fits. First run only the
[mechanism diagnostic](diagnostic-design.md), after its own review. Refuse to ship a new
rule if the mechanism check fails, any affected family fails its paired relevance check, or
fresh sparse protection fails. Revise the design, investigate sources of the discrepancy
and repeat review before further development. Do not step down a guard or search k to fit
a verdict. If an owned gate proves unattainable with valid inference, document why, keep the
owner and seek Eric's explicit acceptance. Prior acceptance of the reds is not closure.

No public route, support extension, variance override, learner gate or new refusal. The
unchanged raw option still reads `raw_propensity_variance`. The decision text for an
unsupported inference claim is “The block-size diagnostic does not establish calibration
on this law.” Preserve X313's leverage and df work, X314's DR-TMLE work and X26's other
refusal findings. Fixed propensity, adaptive policy and other ineligible routes stay as shipped.

## 2. Statistical argument

For a population mean under arm a, under the fit's existing consistency, exchangeability
and positivity conditions, ψ_a=E Q_a(W). The full-data curve is
I_a(Y−Q_a)/g_a + Q_a−ψ_a. ATE subtracts two such curves. On log RR take D_a/ψ_a−D_r/ψ_r,
on log OR replace each denominator by ψ(1−ψ). For an effect conditional on membership in
arm b, the mean of potential outcome c is E[I_b Q_c]/P(b), with curve
[I_b(Q_c−ψ)+I_c(g_b/g_c)(Y−Q_c)]/P(b). Subtract in the declared direction.
Thus the counterfactual carrier is r for ATT and a for ATC. For a bound ψ±C√(σ²ν²)
keep the signed derivative ±C(ν²D_σ²+σ²D_ν²)/(2√(σ²ν²)) added to D_ψ, including the
existing mechanism contribution. Change only the calibrated part that the implementation
reads (`src/cleverly/sensitivity/omitted_variable.py:1480,1519`). Do not multiply the whole
bound SE by a base-estimate correction.

Design I identifies population means by the known prevalence mixture. Its variance sums
the two conditional curve variances weighted by squared prevalence shares divided by
stratum sizes when prevalence is known. If its supplied SE is positive, retain the extra
prevalence direction in `estimators/two_phase.py:2059-2074`. Two-phase sampling under its existing conditional sampling assumption and
positive sampling probabilities uses the cohort curve m(V)+C/π(V)(D−m(V)), C indicating
selection. Preserve the implementation's projection, estimated tilt and centring, with
the first pass entirely raw (`estimators/two_phase.py:1716-1761,2036-2076`).

The mean plug-in remainder in the convention ψ(Q)−ψ₀+P₀D(Q,g) is
E₀[(1−g₀/g)(Q−Q₀)]. For the transported conditional mean the analogous residual term
uses g₀,b−g₀,c g_b/g_c divided by P(b), with the usual normalization error. Smooth maps
add the existing Taylor remainder, two-phase augmentation the existing sampling product.
No new reduced regression enters a point equation. There is **no new linear-remainder
case** or new H1/H2 inference claim. Existing restrictions on the base estimator and
bound expansion remain. The score is still solved with the original bounded fit.

For a realized level L write M=Σw, s the bounded shape and T=ΣwI/s divided by M.
Before final caps the variance inverse is 1/(sT), hence ΣwI/(sT)=M. The odds subtract
one, so their sum over carriers is the other arm's mass. Merging retains this identity
on the union and keeps within-level ratios. With a fixed homogeneous block of m iid rows,
unit weights, s=p and t>0 carriers, ΣI/(sT)²=m²/t. Relative to m/p this is mp/t.
A second-order expansion around mp gives an excess approximately (1−p)/(mp)
when mp is large and the zero-count tail negligible. This is a variance proxy. In a
fixed heterogeneous block with independent assignments and s_i=p_i,
Var(T)=Σw_i²(1−p_i)/p_i divided by M². Weighted, outcome-ascertained, fitted and
selected blocks do **not** satisfy that calculation automatically. The actual variance
also has residual magnitudes, mixed terms, design projection, bounds, leverage and df.
A post-hoc division by 1+(1−p)/20 would discard these features and break alignment.
Use the diagnostic's exact split and independent partition control. For a fixed positive
overlap law, enlarging a fixed minimum keeps its fraction of the sample vanishing. This
observation alone is no consistency proof. The proposal retains the existing variance
assumptions, including convergence of the variance curve to the same limit in mean square.
If that assumption holds for each of the two constructions it also holds after switching,
since the squared error is bounded by their sum. No general finite-sample guarantee.

## 3. Frozen candidate and code

Keep `src/cleverly/_inference_status.py:289-309` unchanged. Use 20 as baseline and
160 as the candidate, the existing in-sample information floor expressed here in
**positive-weight carrier rows**, never as a replacement for the effective count used
to label estimates. With homogeneous equally weighted blocks this raises the minimum
information by eight and the leading reciprocal-noise scale falls by that factor.
Unequal weights need direct verification. Eight is the precision contrast implied by
these two existing constants. It is independent of all study margins.

1. Preserve all eligibility checks in `estimators/tmle.py:9930-9996`. Permit the larger
   minimum only when `self.cross_fit` is false, there is one repeat, no
   cluster or estimation stratum and no declared or actual treatment or outcome
   missingness. Require both `delta_name` and `treatment_delta_name` absent in addition
   to checking `has_missing_outcome` and `has_missing_treatment`, including the case
   of all indicators one. Exclude `data.replicates` and test the inner refit where
   `with_replicate_weights` drops that field but retains the PSU cluster
   (`data/causal_data.py:1210,1231,1341-1347,2073-2078`).
   This includes ordinary weighted samples, design-I case-control and the measured
   second pass of two-phase sampling. It excludes matched sets and all fold-targeted
   fits. Do not use the presence of weights as an exclusion. Verify these predicates
   against the actual inner data, including case-control sampling versus an estimation
   stratum. Preserve replicate-weight designs at baseline where a different sampling
   structure is declared. No dispatch by study, estimator name, target list, outcome,
   learner, seed, result, support label or gate.
2. On an eligible fit form the original 20 partitions for **every marginal arm**.
   Keep the entire fit at 20 if any arm has fewer than 160 positive-weight rows, any
   level lacks positive mass or positive carriers, or any weighted level frequency
   is below one eighth of that arm's overall weighted frequency. This last screen
   protects a region requiring more than eightfold inverse reweighting relative to
   the arm average, even when the global arm is large. A fixed count there spans
   more than eight times the population mass at the average rate. Sacrificing another
   factor of eight in resolution there is inappropriate. In particular the scale
   law's true low-to-average ratio is .0065/(.3×.9+.7×.0065)=.024, well below .125.
   Apply the same screen to both orientations of every reference pair on its two-arm
   subpopulation. For K>2 check every unordered pair in both directions to avoid
   reference-dependent selection for the means. Reuse identical binary calculations.
   Equality at a cutoff qualifies. This is a conservative local-resolution heuristic,
   not a fitted test of positivity. Show old and new status transitions even when
   eligibility holds. A new unsupported fit presented as supported, or material
   deterioration on low-support strata, blocks shipment pending diagnosis.
3. **No support transitions through pooling.** If still eligible, build both candidate
   mechanisms before choosing one. For each possible reference, compute all of the
   following from the two actual variance arrays, after the numeric bounds or auto cap
   and after encoding the pair odds as ratios (`_propensity_calibration.py:477-527`).
   Use the original row order and the same float operations as the count path.
   In particular do not substitute the theoretical pre-cap balance or a raw score.
   For a marginal arm a the weighted block h on its rows is w/gᵛ_a. For every
   ordered pair (a,b) exposed by this reference (a or b, never a pair of placeholder
   columns), take carrier block h=w/gᵛ_a × gᵛ_b on a using the **conditional**
   matrix, and flat block w on b. Reconstruct the pooled label block by scattering
   the two into their original rows. Record the unpooled carrier count separately.
   Test the pooled label for ATT and ATC, not the carrier-only factor count, against
   the in-sample floor. A change through 160 in the latter alone is not a label
   transition. Check all reference choices so that tiny rounding differences in the
   encoded columns cannot make the selection depend on the requested reference.
4. Let K(h)=(Σh²)²/Σh⁴. For each marginal and each pooled pair compare
   `K(h)<160` under 20 and 160. For each marginal, carrier and flat **separately**
   compare the library concentration flag under 20 and 160. In the pinned version
   the flag is 1−2A+B < 1/ARM_LEVERAGE_COUNT_FLOOR. With H=h/w (zero if w=0),
   ℓ=wH²/ΣwH² and q=w²H²/Σw²H², A=Σℓq and B=Σℓ². These terms use only the mechanism
   and sampling weights available **before** targeted residuals, means and gradients.
   Share the exact weight construction and readers used in
   `_arm_leverage.py:270-374,489-529` and
   `inference/influence.py:1356-1398,1644-1711,1769-1773`. Pass no residual to the
   leverage calculation. Its residual field does not enter concentration. A single
   draw's derived record uses any concentrated member. The smallest arm label count
   governs its ordinary contrasts (`_arm_leverage.py:851-918,967-995`). Verify these
   predicates again after integrating X313, using the then-active library definition.
   If any flag differs in **either** direction, any count needed for the decision
   is undefined/nonfinite or any required block is degenerate, keep **20 everywhere**.
   A pair below floor in both versions with unchanged concentration is no veto.
   Compare the pre-precedence flags even if a stronger status masks a sparse label.
   This protects these exact count and concentration checks. Other changes in actual
   status, refusals or completed inference are separate release blockers for diagnosis.
5. Otherwise use 160 across the fit. Preserve the lower-neighbour tie rule,
   raw ranking, bounded shape, numeric clipping, auto cap and positive-weight count.
   Factor the guard into a private pure helper at the variance construction site,
   sharing count utilities without introducing a circular import. Cache pair
   calibrations within the call and stream candidate references. No extra targeting
   or fitting. Return **one** selected mechanism. Verify ordinary counts read the
   stored fluctuation (`tmle.py:5213-5225,5255-5260`), the no-fluctuation fallback
   recomputes exactly that decision (`tmle.py:9981-10016`), and the mapped two-phase
   results retain the same support inputs (`two_phase.py:1455-1468`). Keep curve
   alignment at raw means (`tmle.py:9197-9208,9307,10820,11128`). Do not change
   floors, correction, df, multiplier, refusal accounting or bound strength.
   Record reasons in diagnostics only.
   For K>2 a conditional raw rank can be 0/0 when both pair probabilities
   vanish. On any row of the pair, including zero-weight rows used in
   sorting, this vetoes pooling fit-wide. Off-pair rows do not veto it.
   At fixed 20 assign only those undefined ranks the already bounded
   conditional pair shape share (one half for equal clips). Leave all
   defined ranks, including zero, unchanged. Pin on-pair, off-pair and
   zero-weight cases, including cross-fitted and fixed-20 small-arm fits.

## 4. Independent checks

Extend `tests/unit/test_propensity_calibration.py` and focused design/sampling tests.
Use fixed vectors and exact rational calculations independent of the production merge.
At equal masses with 80 and 120 carriers out of 200, sorted scores .45 and .55, 20
retains two levels while 160 pools. The fitted shape differs from both empirical rates.
Check inverse sums and nonconstant shape ratios before clipping, the cap and numeric
clipping separately, and alignment at a nonzero raw score. For a rare first region use
20 of 2,000 and a large well-supported second region. Force the unconditional-160
mutation to erase the split and require the guarded result to match 20. Test both sides
and equality of each cutoff, zero weights, tied scores, permuted rows, weight rescaling,
a weighted split where unit counts reverse the decision, and a third arm where the
pair screen alone binds. Swap carrier/reference to expose wrong odds and require
reference-invariant means. Compute all support transitions from the shipped counts.

Pin the 400-row counterexample. Use unit weights, two ordered score groups of 200,
20 and 180 treated, raw .4 and .6, no active clipping. Each orientation clears the
carrier and relative-frequency screens. For either marginal the ratio of rare to
common inverse weights is 9 at 20 and 1.5 at 160. K=(20r²+180)²/(20r⁴+180)
therefore goes from 24.6575342466 to 180. Require the exact flags and the sparse
label on both means and the difference at 20 and Guarded, with diffuse residuals.
Bypass the transition guard and require pooling, support promotion and the erroneous
narrowing. For equal conditional residual variance the arm sum of squared inverse
weights drops from 20×10²+180×(10/9)² to 20×(20/7)²+180×(40/21)²
(the pooled T is 350/400). Use opposite unit residual
signs balanced within each carrier group so centring cannot mask the change.

Also test each veto independently at the weight-reader boundary (marginal, pooled
odds in each orientation, concentration with equal label flags, stronger status masking
a flag, a degenerate block). Include an always-sparse unrelated pair that does not
veto, and a carrier-only crossing with a stable pooled label. Assert permutation of
the reference and subsetting requested estimands preserve the decision. Exercise
mutations of the stored count mechanism and the recomputed fallback separately.
Test declared all-observed indicators and the inner replicate refit. Use exact
discrete flags, masks, labels, counts of rows, branch ids and key sets. Use absolute
1e-10 plus relative 1e-9 for continuous parity, never for threshold comparisons.

Require unchanged raw targeting and first pass including fitted sampling probabilities,
band centers, estimates and bound centers. Verify a nonzero signed contrast, log ratio,
ATC bound covariance and both signed bound ends. Force one count path back to 20, the
first-pass calibration on, and the design-I stratum variance to iid separately. Each
mutation must fail. Pin no changes to cross-fit, cluster, strata, matched, known-g,
opt-out, missingness, policies, DR-TMLE and CTMLE. Exercise summary fields, repeats,
status precedence, under-floor cases and refused bounds. Keep all old witnesses. Audit
shared pin edits, tier assignment, proof of necessity and stale-owner tests in review.

## 5. Evidence and study decisions

### Development

[Diagnostic design](diagnostic-design.md) specifies the fresh five-sample paired run,
estimands, controls, power and stop conditions. No registry use. If the fixed guarded
version rarely changes one family, stop before certification. Explain whether a sparse
screen, design projection, old finite-sample conservatism or the critical value dominates.
Do not substitute the unrestricted version. The original registry seeds are for the
prescribed reruns alone. A diagnostic cannot make any old red green.

### Fresh sparse confirmation

Before any expensive regeneration, use the shipped sparse-arm fit, truth, labels, parity,
coverage, ratio bootstrap and controls on independent streams. This is a new paired safety
check, not a replacement of the original registered sizes or a new support claim.
Pin a single head including any intervening X313 changes. The baseline is that same head
forced to its original minimum. Require exact branch identity at 20 on every cross-fitted
or clustered draw by construction, test this by a second independently forced fit on
the first 20 draws per law and every discrepancy, and compare the mechanism arguments
on every draw. No changed support, refusal, estimate, SE, df or cover indicator permitted
on this path. Floating checks use §4 tolerance with exact discrete fields.

* `tests/studies/sparse_arm_support_laws.py:1-43,80-124,222ff` and
  `sparse_arm_support.py:522-526,630-652` define the mix. At n=8,000, 120 of 400
  groups of size 20 have treatment probability .9, the rest .0065 (36.4 expected
  low-region treated and 240 high-region controls). Preserve the full law, fitted
  learners and folds. Use `scale_L0.0065_noid`, `scale_rigidQ` (omit v from Q),
  `scale_noise30` (30 extra g covariates) and `ladder_n4000` (60 of 200, .013,
  again 36.4 low-region treated) at R=3,600 each, and the clustered
  `scale_L0.0065_id` at 6,000, respecting X313's stricter design. The low-region
  sparsity is intentional. Record per-fold carrier rows, distinct clusters, events,
  learner errors and truth checks. For EY1 and ATE **both** lower limits of the
  two-sided 99% intervals must reach .92, exact binomial supported coverage and
  the registered percentile bootstrap of mean half-width divided by its own t
  quantile per draw over empirical SD. Report EY0, support denominators, below-floor
  and near-floor bands, label precedence and all failures. No exclusion beyond the
  original support definition. Require ≥95% support on these five laws.
* On the first 2,000 own-draw pairs of the iid scale law refit M1 with calibration off.
  Require the ratio of means of the registered finite paired widths
  (`sparse_arm_support.py:2338-2355`, each half-width over its own critical value)
  to be ≤.95 for each target.
  Preserve X313's clustered `uncal_scale` reading and .95 bar at its declared prefix
  when integrated. Check mutation implementations differ as intended and report
  supported and joint-support widths. No inference from a nominally null arm that
  still applies calibration.
* Planning at .95 coverage and ratio 1, with .90/√N SD of log ratio and N=3,420
  supported, the exact coverage gate allows ≤233 misses (pass .9999985). Ratio
  success is approximately Φ(log(1/.92)√N/.90−2.576)=.9978. At N=5,700 the
  probabilities exceed .99999. With eight and two readings the union lower bound
  for these clauses exceeds .981. The preceding 400-step rung N=3,040 gives
  about .9943 per ratio, near the .95 family boundary. Existing support is ≥.996
  on the five laws (`tests/canonical/sparse_arm_support/registered-report.txt:20-29`).
  At a .99 planning share the probability of falling below .95 is under 1e-20
  per law by the binomial Chernoff bound. M1's observed width ratios .839 and
  .844 leave >10 SE at a conservative .01 SE of the ratio, so power exceeds
  .999 under that normal model. Confirm every planning dispersion and mutation
  (including clustered) from independent pilot/held data in the declaration.
  Use the smallest 400-step qualifying size under the guide's predictive rule,
  recompute the union bound or joint probability with the actual controls, require
  .95 calibration family and .90 whole-study probability, and review a changed
  design **before** generating acceptance draws. Existing registered reruns retain R.
* Also pair `scale_IS` (R=2,000) and `A3_ATT` (R=2,000) on fresh data with
  both actual versions, recording floor 160, supported counts, transitions, interval
  differences, discordant covers and errors. Scale_IS with the separated low block
  must trigger the sparse guard. Review any miss of that protection on a fit with
  the separated low block. Retain the original reporting designation, including the
  known ATT limitation. Never treat an empty supported set as a successful test.
  The n=32,000, default learner, M2/M3 and null reporting routes remain unchanged
  by cross-fit identity. The historical unshipped DR variant proves nothing here.

Use fixed-length keys as in the diagnostic with phase 3 for sizing and 4 for safety,
separate law numbers, and separate resampling streams. Preserve control pairing.
At .45 core-sec per scale fit (`sparse_arm_support.py:380ff`) the five fresh cells
consume about 2.6 core-h. Allow 8 core-h for controls, paired in-sample fits, checks
and summaries. The registered sparse study itself **stands** for the identical paths.
The changed in-sample cells `A3`, `A3_0.12`, `IS_S0.03_3`, `IS_iid_equal100_noid`
and weighted/rare reporting cells need a paired invalidation screen before that
classification is final, using their own existing coverage gates and counts. Preserve
any proven X313 carries only for truly unchanged cells. Reopen as invalidated and
regenerate affected evidence under the original gates if a verdict is at risk. Never
relabel a reporting cell as calibrated.

### Fresh safety where pooling actually changes supported fits

These are **additional paired safety gates**, independent of the five cross-fit
confirmations, the study-impact probes and all registered acceptance streams.
Require both a near-floor marginal witness and a weighted conditional witness.
Use independent fresh keys (laws 21 and 22, phases 3 and 4 as above), identical
samples, fitting seeds and targeted values within each 20 / Guarded / unrestricted
160 comparison. Execute 160 separately when the guard falls back. Retain guarded
and unguarded transitions, counts, flags, statuses, interval endpoints, widths,
errors, and both directional cover discordances by draw. Apply the deterministic
B1 shrinkage and bypass mutation in §4 before any run and at aggregation. Its
analytic power against dropping the veto is one.

* **Law 21.** Use `sparse_arm_support.py:598-602,690-702`'s in-sample
  `A3_0.12`, n=2,000, with its original fit and truth routines. Arm 2 has
  probability .20 in 30 groups of 20 and .12 in the other 70 (288 expected
  carriers), the other arms split the balance. Keep all five coverage gates and
  additionally test changed, supported `ey[2.0]` and `ate[2.0 vs 0.0]`.
  The registered median label count 202.214 and .926 supported share
  (`registered-report.txt:40-42`) motivate the choice. Neither number predicts
  a changed partition. Confirm that independently in the pilot.
* **Law 22.** n=1,120 independent rows. X uniform on [−1,1], Z an independent
  equiprobable sign and sampling weight .8 or 1.2 independently with equal
  probability, normalized as in the library. Treatment is Bernoulli with
  p=expit(1.3X). Outcome is Bernoulli with Q_a=expit(−.3+.6a+.45X+.2Z).
  Fit in-sample TMLE with unpenalized logistic g on X,Z and logistic Q on A,X,Z,
  auto bounds, no simultaneous band. Read both ATT and ATC. Their truths are the
  averages of Q₁−Q₀ weighted respectively by p and 1−p, normalized by .5.
  Recompute by quadrature and independent integration. Positivity exceeds .21
  in each direction and both outcomes have probability above .27, with 560
  expected rows per arm and over 150 expected per arm-outcome. The independent
  weight preserves the targets while changing concentration. No saturated
  discrete-score identity. At true scores write a=E(1/p), b=E(1/p²), c=E(1/p³).
  Expand with E exp(j·1.3X)=sinh(1.3j)/(1.3j). The marginal and pooled-odds
  K/n limits are respectively a²/c and (a−1)²/(c−4b+6a−3), each times
  E(w²)²/E(w⁴)=1.04²/1.2416. They give about 274 and 329 effective rows.
  These are scale checks, not a substitute for the pilot's actual changed share.

For each required changed target define the subset **before reading cover**. Require
both versions support inference under the sparse study's rule, the 20 label count
in [160,320), a transition to k=160, changed target carrier membership as defined
in the diagnostic, and at least one consumed positive-weight inverse or odds weight
different beyond §4 tolerance. Freeze the same subset for both readings. Report
[160,640/3) separately. Use all planned draws in the denominator for the changed
and supported fractions. A missing or failed fit, a disagreement in center or any
promotion or loss of support between 20 and Guarded fails the safety check. Include
full-sample support, including concordant sparse draws, in the transition tables.
Report carrier-only K separately from the pooled label for ATT/ATC. Independently
reproduce the production guard decision on every key. No fallback can count as
changed, and selecting on SE direction or whether an interval covers is forbidden.

Each of the four changed subsets must contain ≥3,600 draws **and** ≥20% of its
planned sample. On these common draws require both exact 99% coverage lower ends
≥.92 and the observed paired net cover loss (20 covers minus Guarded covers divided
by matched n) ≤.005, the existing ATT protection scale. Also require the existing
.92 lower-end coverage test on each version over **all** supported fits for each
of Law 21's five estimands and both Law 22 targets. Report paired uncertainty
and the four discordance cells on each reading. This is an operational deterioration
stop, not a confidence claim of .005 noninferiority. A failed bar, too little
changed support or a missed control stops shipment for reviewed redesign. Keep
every previously reporting cell reporting.

Plan a separately reviewed 400-draw pilot per law, used only for estimating support,
change, cover discordance, dispersion, failures, controls and runtime. Size before acceptance, without looking at
its seeds. For illustration, at R=16,000, changed-and-supported probability .30,
at least 3,600 such draws is overwhelmingly likely (binomial lower tail <1e-70).
At 3,600 and coverage .95 each lower-end gate passes with probability .9999993.
With equal .002 probabilities of each discordance, net loss SD ≈.00105 and a
.005 stop lies 4.74 SD away. For example even a one-sided Bernstein bound for
loss ≥.005 is exp[−3600×.005²/(2(.004+.005/3))] <.00036 per target. Under
these assumptions and at least 3,600 supported per full reading, the union of
these coverage and paired misses is below .002. Do not rely on that illustration.
Freeze the [pilot rev 2 sizing rule](safety-pilot.md) before opening pilot
keys. After the pilot publish both forecasts over the same grid. **Correct-method design
power determines R.** Predict actual supported and changed counts, finite
control pairs and paired width control effects with pilot uncertainty.
Use the guide's pooled calibration prediction when precise. If the
target-centered predictive family cannot qualify anywhere because of
pilot center uncertainty but its fixed-center counterpart can, use .95
coverage and ratio 1 with measured dispersion across the entire calibration
family. Include finite-bootstrap sensitivity. For 21/22 explicitly use
.95 marginal coverage and (.948,.002,.002,.048) for both, 20 only,
Guarded only and neither on changed pairs. This is an additional design
alternative, since nominal coverage alone says nothing about discordance.
Include analytic failure risks and the pilot declaration's prospective
residual-risk assumption with separate reviewed justification. Proved
execution identities require complete valid execution. Every observed
stop remains binding.

Also report unrestricted predictive sensitivity including uncertain
centers, paired discordance and stochastic failure risk even after zero
pilot events, plus observed fixed-center pass. Do not size by the
unrestricted sensitivity alone. Apply the pilot's prespecified departure
checks, including mandatory independent extension and diagnosis for any
required plug-in reading below .90. Stop on unresolved signals, inadequate
risk justification or infeasible power. Use exact or bounded joint
calculations accounting for shared draws. Select minimum-cost qualifying
400-step sizes with ≥.90 per calibration reading, ≥.95 calibration family
and ≥.90 whole safety. Review before acceptance. No lower floor, removed
witness, gate change or increase of R after a result.
Reserve about 5 additional core-hours at .17 core-sec for each of up to 98,400
fits including pilot, subject to measured rates, slot and spend approval.

### Registered fixes and exact readings

Rerun these four studies for **fix**, with existing law modules, rungs, learners,
seeds, failure controls, publication policies and thresholds. The diagnostic's table
specifies the affected laws. Require the original full verdict code on all cells,
including controls, not a hand reconstruction. `tests/studies/evidence/registry.py:25-59`
and `property_verdicts.py:1483-1558` specify the 99% intervals and margins.

| Study | Mandatory reading | Comparator and initial CPU allowance |
| --- | --- | --- |
| `case_control_known_prevalence` | R=1,200 primary, 3,600 calibration, 2,000 cases per design. Design I EY0 at J=1 and 3 and log RR at J=1. Keep design II and all other targets and controls. | None. Allow 3 core-h. |
| `two_phase_tmle` | R=1,200 primary, 3,600 calibration, n=4,000. Augmented case-cohort ATE, declared, parametric and booster sampling. Preserve shift and reweighted evidence. | R txshift 0.4.0 on shifts only. Allow 50 core-h Python pending smoke timing. |
| `multi_arm_tmle3` | R=800, n=1,500. Truth rows ATE, OR, RR medium vs high plus RR low vs high. Require standardized bias interval inside ±.25, exact coverage lower ≥.90 and SE/SD interval within [.80,1.20]. Keep all other truth, comparison and property checks. | tmle3 ed72f8a and sl3 0e8f236. Allow 2 core-h. |
| `omitted_variable_bound_plugin` | n=1,000, R=10,000 primary and property. Both `binary_unbalanced_atc_{lower,upper}__correctly_specified`. Keep the other seven scenarios, all parameter draws and reconstructed controls. | None. Allow 30 core-h, reforecast from actual property and extra-artifact timing. |

For every owned property calibration cell require both 99% intervals inside
[.93,1.07] for SE/SD and [.92,.98] for coverage, including existing worst-case
failure accounting. With .01 allowance, 20/10,000 refusals are within count but
the lower ATC end fails worst-case despite complete-case upper 1.0690. The upper
fails even complete-case (1.0707). Keep refusal keys and both readings. The
n=4,000 R=5,000 contraction probe cannot replace either. Preserve X26's independent
multinomial cross-fit refusal rows. The four multi-arm red truth rows are not a
failure of the correctly specified property arm. The three two-phase accepted rows
remain shown failing until replaced. Case-control and OVB reporting records still
require every owned cell to pass for closure.

At a calibrated ratio with planning log SD 1/√(2R), the two-sided normal ratio
pass probability is Φ(√(2R)log(1.07)−2.576)−Φ(√(2R)log(.93)+2.576),
about .9991 at 3,600 and >.99999 at 10,000. The exact .95 coverage pass probability
at 3,600 is .9999993. Multi-arm's broader truth ratio screen at R=800 gives >.99999
at ratio 1 but only about .82 at 1.10, so residual over-width is a real risk.
These are planning illustrations, not predictions of all registered verdicts.
Use each existing design test and independent pilot dispersions to recalculate
per-cell and joint forecasts in each rerun review. Do not enlarge the legacy R.
Case-control iid controls target lost design centring (J=1 and 3 EY0 powers
.976/.995, `test_case_control_known_prevalence_design.py:617ff`). Keep the
unweighted and matched-bias controls. Two-phase shrunken, noisy, wrong fixed-weight
and complete-case controls target variance, sampling correction and selection
(`test_two_phase_tmle_design.py:555ff`, noise and shift inflation ≥.99).
OVB drop/add mechanism controls have design power ≥.99
(`test_omitted_variable_plugin_design.py:626ff`). Check multi-arm both-wrong,
null, power and pointwise-band controls in its unchanged study. Do not certify a
learner. A red stops release for diagnosis under the original rule. No retries,
publication-policy changes, quiet exemptions, replacement laws or oracle substitutions.

Use the existing compatible paired reference route for multi-arm. Prefer reviewed
exact carry of unaffected shift subjects, R rows and harness with provenance,
pairing, checksums and proven equality in two-phase. Its declared wrapper
(`tests/canonical/two_phase_tmle/regenerate.py:25-41`) and shared driver
(`tests/canonical/regenerate.py:2527-2542`) do not permit ordinary skip-reference
with extras. If carry lacks a supported, reviewed path, use the pending-reference
declaration and later reference-only route, retaining reference provenance and
historical evidence as historical. State “Python property evidence, comparator runs
pending” wherever appropriate. R never blocks the Python fix.

### Impact of the shared code

[Study impact](study-impact.md) is the keyed registration inventory and rationale at
the plan pin. Its per-study classifications control the summary below. Refresh against
the final head before declaration and again before PR. In addition
to the four fix reruns classify by actual path, including auxiliary TMLE fits, with
one manifest-linked entry per changed study in the implementation record and PR.

* **Unaffected** by construction are clustered and cross-fitted paths (including
  X313's clustered cells and iid cross-fitted carry), matched, stratified, missing
  data, known mechanism, continuous, policy, intermediate, MSM and learned-rule
  routes, DR-TMLE, CTMLE, Riesz and adaptive IPTW engines. X321's O1 has a missing
  outcome indicator (`tests/studies/ovb_limit_coverage.py:269-288`), O2–5 use
  excluded targets and S paths are learned rules. O1 remains excluded even with
  all indicators observed by the declaration check in §3. Coordinate any exception
  with X321 before relying on its limit evidence.
* **Stands provisionally** where only a variance can move, including case-control
  and two-phase small, ordinary tmle3, in-sample options, known sample weights,
  weighted fits, default bands, small-sample/asymmetric Wald, trial, refutation,
  sensitivity, variable-importance and other eligible auxiliary fits. Screen all
  remaining F18 entries of `tests/canonical/recorded-before.md` and post-F18
  registrations for the same predicate. For close margins or a material change,
  a separately reviewed paired probe on the registered law, n and original keys,
  up to about 2 core-h per study, projects the
  registered verdict, including failure and status transitions. If a passing verdict
  is plausibly false, classify it **rerun, invalidated** and repair in this row.
  Otherwise add the Recorded before row and note. Do not replay merely because
  bytes move. Preserve X313's pending ownership. Keep the required rerun ledger
  consistent with the reviewed regeneration order.

## 6. Plots and assessment

No result class, method, engine, target family, estimand, support key, option,
KINDS entry or new exemption. Existing plots and refutation, validation and sensitivity
operations retain their availability. Confirm interval-bearing displays use the new
reported uncertainty, support and df, including validation records and marginal
bounds that read counts. Recheck current plot and capability matrices on affected
kinds. An unchanged interface does not imply identical printed limits.

## 7. Documentation

Include `docs/technical-reference/index.md:37` and `docs/technical-reference/evidence.md:117-121`.
Update the estimator and method docstrings, inference and point-treatment technical
references, architecture invariant, four method-evidence pages, red-cell ledger,
validation grid, delivered roadmap and roadmap owner table, canonical READMEs,
support rows and dispositions, study limitations, tests and notebook outputs found by
docs impact. Correct the stale count by generation. Remove accepted-red pins only
where the corresponding result is actually green. State the support screen, sparse
evidence, heterogeneity and selection limits and pending comparators. Keep unrelated
owners and user responsibility for choosing and checking learners. No new roadmap
entry or claim of universal narrowing.

## 8. Order, authority and resources

Land this revision via plans PR and repeat fresh plan review after substantive
changes. Implement the diagnostic only, review code and declaration independently,
then fresh design review to no blocker or should-fix. Perform the reviewed smoke and
run through a separate run-only agent. Read diagnostics before any default change.
After a positive result implement the frozen rule, repeat fresh implementation
review, assess impact, then declare, review, smoke and run safety and registered
fixes in that order. Review every rerun and pilot separately, including computed
cell sizes, controls, joint pass chances, provenance, budget and checkpoint recovery.
If a study needs a different design, revise and review it before draws. Preserve X313's
own pinned run and align with whichever reviewed head lands first. Recheck X321 and
other concurrent changes on sync. Review results, register without hiding failures,
refresh docs, run targeted checks and docs impact, then follow PR and CI rules.
No library PR before Python evidence is committed and the acceptance conditions hold.

All study work, including pilots, smoke fits and reruns, is **GCP only via
`tools/study_vm.py`**. The three slots and $50 are shared, not per row. No reservation
is implied by the CPU estimates. Check coordinator allocation, remaining spend and
time limit before each launch. If the next safe unit cannot fit, pause for scheduling
or budget, never reduce evidence. A separate mechanical brief pins clean pushed HEAD,
cells, commands, versions, single-thread math libraries, scratch, checkpoint branch,
push schedule, snapshots, relaunch to empty output, result locations, merge checks
and cleanup. The runner keeps its session alive with foreground polling every few
minutes until completion, resumes from checkpoints after restart and pushes partials
and checkpoints as it goes. No seed, code, law, threshold or artifact edits by runners.
Keep identifiers and private settings out of both repos.

## 9. Open issues

The main unresolved question is whether the variance shift reflects assignment noise,
sampling composition or fitted heterogeneity. Use the paired decomposition before
claiming any one cause. If the sparse guard screens out a scoped family, return to
the statistical design rather than relax it post hoc. Only Eric may accept an
unresolved red after the row establishes why it persists. Verify the final X313 pin
and the supported comparator path before declaring the registered reruns.
