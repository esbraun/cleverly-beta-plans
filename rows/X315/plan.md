# X315 Narrow the calibrated variance on well-supported fits

Rev 7, 2026-12-24. [Outside repeat](independent-plan-review-2.md)
requires a yield decision before any safety budget. Retain the launch
hold pending independent review. No permission to run.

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

Keep the default and public switch. Investigate pooling compatible
calibration levels on eligible in-sample fits. Preserve the mechanism
diagnosis and repeat the relevance screen for this new candidate.
Refuse to ship a new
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
Use the diagnostic's exact split and independent partition control. The local merge rule below can retain a
large original level. Bounded numbers of component levels per merge
do not establish consistency. The proposal retains the existing variance
assumptions, including convergence of the variance curve to the same limit in mean square.
If that assumption holds for 20 and the entire adaptive candidate it also holds after switching,
since the squared error is bounded by their sum. No general finite-sample guarantee.

## 3. Candidate based on calibration error

Keep the shipped PAVA partition with minimum 20 as the finest unit.
Use 160 **positive-weight carrier rows** as a stopping target, the
existing information scale, never as a replacement for the effective
count. Pool only to estimate a common level multiplier more precisely.
This changes the rule at 19982e5de59. There is no forced 160 minimum.

### Why this loss

With the shape ratios fixed, pre-cap balance determines the scale T
uniquely on each nondegenerate level. For a fixed homogeneous block
with t binomial(m,p), expanding the binomial sum gives
E[(m+1)/(t+1)]=(1−(1−p)^(m+1))/p. To realize m(m+1)/(t+1) as a sum
of squared inverse weights when t>0 one would multiply the balanced
propensity by √[m(t+1)/(t(m+1))]. That breaks balance, has no carrier
realization at zero and ignores fitted partition selection. Changing
only the final SE would also detach the count and design calculations
from their curve. Choose instead when to balance on a union.

The [outside repeat](independent-plan-review-2.md) rules out the
previous fine-grained risk screen as a sufficient repair. Rev 7
tests a simpler alternative. Pool toward the largest precision scale
already justified by the in-sample information threshold while
retaining the original fine units and limiting actual losses rather
than estimating a separate variance for every selected block.
An estimated-noise test on every subgroup can preferentially leave
the noisiest extremes alone. Even in a fixed Gaussian null contrast,
correcting only when |Z|≤√2 removes only about .428 of E[Z²].
This calculation does not predict the realized SE. It explains why
a test of elementary mean-square improvement need not remove much
reciprocal noise.

Use one deterministic range check against gross level differences.
In the homogeneous unit-weight working calculation the relative
plug-in variance (1−p̂)/t is at most 1/20 in a fine block. For two
multipliers a,b the squared-error pooling comparison subtracts twice
the variance sum from their squared difference (the observed
difference already includes one variance sum). Its maximum noise
allowance under that working scale is 2(a²+b²)/20. Thus even at this
allowance ratios above (10+√19)/9 cannot qualify. Keep this as a
hard range screen, with no attempt to estimate the actual variance
of selected levels from their residuals. The original cap was a
precision convention, not a true bound for fitted or weighted levels.
This single extreme-pair check also bounds ratios between any two
subrun averages. The pointwise floor below is the essential protection
when a smaller error can still harm inference. Verify the new method
from scratch. The previous safety observations do not transfer.

A separate nonmerging sketch in the outside repeat gave .0047 and
.0044 for J=1 and J=3 EY0 respectively and .0042 on OVB. It gives
up exact pre-cap calibration and misses both EY0 hurdles and the
upper OVB hurdle. Keep that evidence as development context only.
No candidate will be chosen by searching this or the registered data.

### Implementation

1. Preserve all eligibility checks in `estimators/tmle.py:9930-9996`. Permit pooling only when `self.cross_fit` is false, there is one repeat, no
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
   reference-dependent selection for the means. Reuse identical fine rankings only when scores agree.
   Equality at a cutoff qualifies. This is a conservative local-resolution heuristic,
   not a fitted test of positivity. Show old and new status transitions even when
   eligibility holds. A new unsupported fit presented as supported, or material
   deterioration on low-support strata, blocks shipment pending diagnosis.
3. **Local pooling.** Separately on every marginal and oriented pair,
   start from its ordered 20 levels. Use the actual bounded shape for
   that call (the conditional share on a pair). Even a binary ranking
   tie need not be shared. Reuse only identical inputs. A union is
   admissible only if all these conditions hold.

   * No internal fine-level boundary already has ≥160 carriers on both
     sides **within this union**. Thus at most 15 fine levels can join,
     since with 16 a cut after eight already qualifies.
   * Require positive finite T on every fine level and max T / min T
     ≤ (10+√19)/9 in the prospective union. Compute extrema over
     the **original** fine levels, never over previous merge averages.
     The .32 and .38 levels cannot join 1.26. No joining through a
     chain of small discrepancies. Unsafe arithmetic or invalid input
     vetoes the fit. Ignore zero weights in moments but keep their ranks.
     No second risk screen. In particular there is no assumption that
     small scale errors are harmless on a high-variance region.

   Scan left to right for the first current block below 160 with an
   admissible adjacent union. Among admissible neighbors take the lower
   increase in weighted assignment SSE as in calibrate, left on ties.
   Merge and reconsider the changed neighborhood, including any previously
   skipped left neighbor. Stop when no merge applies. Never split a fine
   block or invoke a fresh minimum-160 PAVA here. The original distinct
   monotone rates remain ordered after contiguous averaging. Cache fine
   sums, use a linked or indexed active list and recheck only affected
   neighbors. There are at most one fewer merges than initial blocks
   and bounded work per candidate. Compute T from the union for the
   constrained rescaling below. Exact baseline arrays
   where nothing merged.

4. **Bound the change in carrier exposure.** A good estimate of T can
   still give a poor residual variance when one level has large outcome
   variance. See [the moderate error](plan4-repeat.md). Put c=√.92,
   assigning half the log distance from 1 to the .92 SD bar to this
   component. Require H_P≥c H_20 separately on every positive-weight
   carrier. H denotes the marginal inverse or the actual conditional
   **odds**. This retains ≥.92 of Σd_i H_20,i² for arbitrary d_i≥0,
   including squared residuals times squared sampling weights. A pointwise
   constraint is necessary for that bound by taking d concentrated on one
   row. Inverses alone do not protect odds near zero. Flat terms do not
   change. This is a conservative allocation, not a claim about baseline
   SD, a bound on centered curves, covariance terms, projections, leverage,
   df, total SE or coverage. No threshold depends on owner margins.

   For each final union U, project its common inverse multiplier t=1/T_U
   onto the constraints below, **once** from the original fine multipliers
   t_L=1/T_L. Use independent projections per marginal and pair orientation.
   Let δ=0 for a marginal and 1 for a pair. With reciprocal bounds l,u
   (auto l=1/_BELOW_ONE, u=∞), define H_i(z)=clip(z/s_i,l,u)−δ.
   Use the actual baseline coefficient for H_20. Find one z_L per fine
   level, preserving its shape before clipping. Set A_L=M_L T_L.
   Minimize Σ A_L(z_L−t)² subject to

       Σ A_L z_L = M_U
       min(t_L,t) ≤ z_L ≤ max(t_L,t)
       z_L ≥ s_i(δ+c H_20,i) for each carrier with δ+c H_20,i > l.

   Baseline is feasible in exact arithmetic, since δ+c H_20,i≤u.
   The objective equals the squared difference from pooled pre-cap
   coefficients weighted by w_i s_i on carriers. Positive A_L make
   the minimizer unique. With the lower constraints combined into lo_L
   and the upper hi_L, solve Σ A_L clip(τ,lo_L,hi_L)=M_U by scanning
   sorted breakpoints and solving the affine segment. This follows from
   the common equality multiplier. On a flat solution the clipped vector
   is unique. At most 30 breakpoints. This permits more correction in
   unaffected levels than a single interpolation fraction when one
   carrier binds. Before clipping, Σ w_i I_i z_L/s_i=M_U and odds
   balance follows by subtraction. Balance is on U, shape on L. This
   deliberately allows distinct multipliers inside U.

   Apply the existing final cap once to s_i/z_L. Preserve baseline bytes
   on singletons and baseline endpoints. To avoid rounding away protection
   solve with c+10⁻¹² at the lower constraints. Require positive finite
   results, pre-cap balance and box feasibility to §4 numerical tolerance.
   Check the exact c floor again on actual consumed coefficients including
   every encoded reference, both unweighted and with the actual weight
   arithmetic. Any violation or ambiguous numerical solution restores
   20 fit-wide. No post-hoc adjustment of the reported SE.

5. **No support transitions through pooling.** If still eligible, build both candidate
   mechanisms before choosing one. For each possible reference, compute all of the
   following from the two actual variance arrays, after the numeric bounds or auto cap
   and after encoding the pair odds as ratios (`_propensity_calibration.py:528-549 at 19982e5de59`).
   Use the projected proposal. Use the original row order and the same float operations as the count path.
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
6. Let K(h)=(Σh²)²/Σh⁴. For each marginal and each pooled pair compare
   `K(h)<160` under 20 and the candidate. For each marginal, carrier and flat **separately**
   compare the library concentration flag under 20 and the candidate. In the pinned version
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
7. Otherwise return the candidate arrays together. Preserve the lower-neighbour tie rule,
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
Use unrestricted U (fresh minimum 160 without the range screen,
projection or support veto) and require support promotion and the erroneous
narrowing. For equal conditional residual variance the arm sum of squared inverse
weights drops from 20×10²+180×(10/9)² to 20×(20/7)²+180×(40/21)²
(the pooled T is 350/400). Use opposite unit residual
signs balanced within each carrier group so centring cannot mask the change.

In the .4/.6 example T also blocks the merge. Use that same unprojected U to
isolate the support helper. For the **integrated** veto use 72 and
108 treated out of 200 each, fitted .38 and .52. T is 18/19 and
27/26 for treated and 32/31 and 23/24 for controls. Both pass
the range test. The marginal treated inverses after protection are
25c/9 and 50(2−c)/27 up to rounding protection. K goes from
1080/7 to about 162.61. Require fit-wide fallback. Bypass just
the support guard and expose the crossing.

For three groups of 200 with 56,72,110 treated and raw .32,.40,.55,
T=(7/8,9/10,1). Check the local treated projection gives carrier
inverse ratios (c,36/37,2+1/37−c) relative to 20, distinct from
common interpolation. Test numeric and auto bounds including cap
crossings, near-zero odds, a binding pair but slack marginal, a flat
solution and every reference. Independently enumerate box faces for
small cases. Mutate to a common fraction, recursive contraction,
unprotected odds and post-cap balancing separately. Require detection.
Pin the [20/1,600 witness](plan4-repeat.md). The protected marginal
inverses are 10c and 2+(1−c)/8. The analogous odds are 9c and
1+9(1−c)/80. Require supported movement, marginal assignment SD
ratio .96653 to rounding versus .83247 on deleting protection,
and a measured endpoint check on the independent law below.

Use exact examples for equal and unequal weights, zero variance,
dominant rows, both sides and equality of the range and 160 boundaries,
a lone incompatible island, a subrun hidden by sequential chaining,
and a non-nested fresh 160 partition. Include two fine levels with
60 of 800 and 130 of 200, raw .225 and .5 and unit weight. Their T
values 1/3 and 1.3 cannot merge despite the frequency screen passing.
Check the local decision separately from final support. Require the
omitted T screen to change that partition. Check small exhaustive
reference decisions against the optimized scanner, including left
reconsideration, conditional shapes, masks, permutations, clipped
values and exact tie handling. Show an actual accepted merge and
nonzero weight movement. Keep U as a diagnostic only.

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

### Controlling decisions and sizes

The following table replaces the prior safety and qualification sequence.
All sizes count draws per law. No run is authorized by this plan.
C denotes the exact two-sided 99% coverage interval, D the two-sided
99% percentile interval for mean h over empirical SD of estimates
(ddof=1), h the half-width divided by its own critical value. Use S's
2,000 whole-draw resamples with common indices on each common subset.
A lower bar applies to the lower endpoint. All clauses must pass.
P means the proposed rule. U is unrestricted 160 for diagnosis.
The 20 and P versions use the same integrated head.

| Stage and laws | n | R per law | Required reading |
|---|---:|---:|---|
| Development, original five laws and seven routes | original diagnostic sizes | 400–16,000 per law, fixed before data | Case-control feasibility and class bound first. All 12 paired and projected yield checks before safety |
| Independent sizing, 11–17, 21–26 | as below | 400 each 11–17, 6,400 each 21,22,24 and 9,600 each on 23,25,26 | Forecast only. Include M1 on 11, derived control on 15. Two extra smoke draws per law and stage never enter R |
| 11 noid, 12 rigidQ, 13 noise30, 14 ladder, 15 clustered | 8,000 except 14 at 4,000 | ≥3,600 each, ≥6,000 on 15 | Support ≥95%. EY1 and ATE C,D ≥.92. M1 on first 2,000 of 11, derived uncal on first 6,000 of 15, each width ratio ≤.95. Forced parity |
| 16 scale_IS, 17 A3_ATT | 8,000 and 2,000 | 2,000 each | Parity and flags, separated low block veto on 16. Coverage reporting only |
| 21 A3_0.12, 22 weighted | 2,000 and 1,120 | ≥4,000 each | 20 and P full supported C ≥.92 on all five and both targets respectively. On each specified changed subset require m≥max(3,600,ceil(.20R)), 20 and P C ≥.92 and P D ≥.92 |
| 23 gap with omitted interaction | 9,600 | ≥4,000 | For EY1 and ATE require 20 and P C,D ≥.92 on supported and common 20/P/U supported, each m≥max(3,600,ceil(.80R)). On common EY1 require U upper D <.92 |
| 24 gap with correct interaction | 9,600 | ≥4,000 | EY1 and ATE supported m≥max(3,600,ceil(.80R)), 20 and P C,D ≥.92. Show U and direction of differences |
| 25 fixed-count stress and 26 iid stress | 3,400 and 2,656 | ≥4,000 each | EY1 C,D ≥.92 on 20 and P, full m≥max(3,600,ceil(.80R)), exposed and active each m≥max(3,600,ceil(.20R)). On 25 exposed F upper D <.92. Full gates and occupancy on unshrunk learner, parity on 25 |
| Registered repairs, case-control first | fixed below | 1,200/3,600, 800, 10,000, 1,200/3,600 by named study below | All existing gates including failures unchanged. Diagnose every miss before advancing |

Freeze exact confirmation sizes by the sizing rule below in a reviewed
declaration before any confirmation seed is opened. No optional increments.
Use fresh distinct streams for smoke, independent sizing, confirmation,
controls and resampling, with deliberate within-draw pairing. Never use
old forecasts, pilot keys or registered keys to confirm. Reserve the
historical diagnostic and pilot assignments including the repair, all
active study inventories including X313 and review probes. Check full
entropy, padded keys, actual generator states and reduced integers and
resolve conflicts prospectively per [seed repair](seed-repair.md).
No probing unused rev 3 streams. Inspect integrated dependencies in
[applicability](applicability.md) before pinning.

### Development and futility, before safety sizing

[Previous evidence](diagnostic-reading-review.md) retains the mechanism
finding (J=1 EY0 assignment component .042146 of .045873 log SE,
descriptive). The former relevance verdict is retired. Rev 6 on the
[outside review's independent prototype](independent-plan-review-2.md)
gives .0024±.0006 on J=1 EY0 versus about .0254 needed. Even a positive
mean with many movements can be futile. Removing protection is unsafe,
and dropping only the floor in that prototype still gives just .013.
Do not use the safety budget to find out whether a repair is plausible.

**Claim set fixed in advance.** Target all twelve, with no exemptions
requested. No subset is selected from the development results.
Do not ship a rule on a benefit of .1–.4% merely because some movements
are positive. Added complexity needs a demonstrated repair of the
claimed failures and the full safety case. On a miss keep every red,
stop before any safety work and make the class diagnosis below.
If that diagnosis warrants seeking Eric's disposition, list every
remaining issue and proposed claim explicitly. No smaller claim goes
forward without his decision and a revised reviewed plan.

* Use the [diagnostic laws](diagnostic-design.md) with new independent
  keys. The older 160 draws illustrate the decomposition only. Rebuild
  P independently in the diagnostic, refit 20 and P, verify every mask
  and consumed component and retain all old deterministic and first-pass
  controls. Compare 20/80/160 and the bridges on a separate 160-draw
  mechanism check only if a measured path for that diagnosis changes.
  No sign-only decision. Keep ≥90% numeric per cell and 100% on J=1
  EY0, exact refusal/status/point parity and ≥50% of planned keys per
  owner with both a terminal membership change and positive-weight
  coefficient movement beyond §4 tolerance. Use the relevant marginal
  arm, union for signed contrasts or carrying pair for bounds.
* [Paired screen](yield-screen.md) controls. For **each** owner set
  d=log(maximum complete or worst-fill upper SE/SD endpoint divided
  by its band ceiling). Require one-sided 99% lower limits above d
  on mean log fall and above zero on mean SE(20)−exp(d)SE(P).
  Use all numeric pairs, including sparse, widened and unchanged.
  Publish widening shares on planned and numeric denominators,
  supported results separately and the full predictive endpoint
  check including adverse fills **before any safety pilot**.
  A projection is a transport assumption, never a fixed-seed verdict.
* Start with design I J=1 and J=3 as a single fixed feasibility wave.
  Compute both the candidate and the [class bound](yield-bound.md) on
  the same fresh data. If any of those three owner screens fails,
  complete this wave and its diagnosis only. Otherwise proceed to OVB,
  multi-arm and the shared cohort routes in that order. Apply the same
  stops after each complete law and finally to the joint forecast.
  No early look within a law and no reallocation to a near miss.
* Freeze one budget per law before new keys. Use 400-step sizes from
  400 through 16,000, least CPU with ties by total R then law order,
  using joint design power ≥.90 under declared repair alternatives
  and ≥.90 to identify clear futility under declared shortfalls.
  For orientation, design margins of .005 at SD .054 or .002 at SD
  .021 give noncentralities 5.86 and 6.02 at 4,000 pairs. These are
  resolution examples, not forecasts of this method. Show attainable
  resolution for each endpoint, including the smaller registered
  gaps, and the uncertainty in the adverse readings. Use observed
  evidence on likely misses and joint prospects even if they look
  poor. Require approval of the *diagnostic* design to distinguish
  success and futility, never assume the repair successful. If high
  power at a credible positive alternative is unavailable, revise the
  design under review before dispatch. No default to the largest R.

The case-control oracle includes every contiguous merging of the
20 levels, not just §3's greedy path, with even outcome-aware
interpolation inside the no-extrapolation, balance and exposure
constraints. A simultaneous upper limit below the required population
movement supports a specific limitation of that class. It does not
settle a fixed replay or exclude methods outside the class. A loose
bound or a candidate miss alone establishes neither. Validate the bound
in independent code and design reviews. Always stop on a failed gate.
Reopen the scientific design rather than weaken a threshold.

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
  again 36.4 low-region treated) at R≥3,600 each, and the clustered
  `scale_L0.0065_id` at R≥6,000, respecting X313's stricter design. The low-region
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
* Also pair `scale_IS` (R=2,000) and `A3_ATT` (R=2,000) on fresh data with
  both actual versions, recording floor 160, supported counts, transitions, interval
  differences, discordant covers and errors. Scale_IS with the separated low block
  must trigger the sparse guard. Review any miss of that protection on a fit with
  the separated low block. Retain the original reporting designation, including the
  known ATT limitation. Never treat an empty supported set as a successful test.
  The n=32,000, default learner, M2/M3 and null reporting routes remain unchanged
  by cross-fit identity. The historical unshipped DR variant proves nothing here.

The registered sparse study itself **stands** for the identical paths.
The changed in-sample cells `A3`, `A3_0.12`, `IS_S0.03_3`, `IS_iid_equal100_noid`
and weighted/rare reporting cells need a paired invalidation screen before that
classification is final, using their own existing coverage gates and counts. Preserve
any proven X313 carries only for truly unchanged cells. Reopen as invalidated and
regenerate affected evidence under the original gates if a verdict is at risk. Never
relabel a reporting cell as calibrated.

### Active safety on supported fits

On 21–24 fit 20, P and U for every draw with the same targeted values,
fit seeds and samples even on fallback. Rebuild decisions from original
fine levels independently. Keep full flags, pre/post-cap arrays or exact
reconstructible inputs, ratios, memberships, support and status transitions,
endpoints, h, df, failures and four paired cover cells. Verify deterministic
mutations in §4 before work and at aggregation. Never count empty subsets
as successful.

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

For EY2 and ATE2 on 21 and ATT and ATC on 22 select the changed subset
before reading coverage. Require joint support, baseline label K in
[160,320), a merged terminal carrier level and movement beyond §4 tolerance
in a consumed positive-weight inverse or odds component. Use the arm-2
component for EY2 and the union of signed components for ATE2, showing
arm 2 separately. Use the pooled label and the odds carrier for 22.
Show [160,640/3), carrier K, unchanged supported and concordant sparse
separately. No selection by SE, endpoints, direction or cover. Use the
same selected keys for both versions, the empirical SD and the bootstrap.
Independence between draws supports conditional iid sampling given the
count for a single reading. Selection can still change bias and dispersion.
Measure standardized bias, center, SD, mean h and selection against the
population truth. Diagnose any selected departure.

The .005 paired-loss cutoff and symmetric .002/.002 alternative are retired.
At a common center a nested narrowing can only lose covers. For a small
relative narrowing r at normal nominal width the loss is about
2×1.96φ(1.96)r. A .005 bar can reject removal of just over 2% excess
width even at good final coverage. The identification problem exists
regardless of the pilot counts. Report both directions, net loss and
paired uncertainty, no noninferiority claim. Require direct calibration
on changed fits and challenge the raw-level error explicitly.

* **23 and 24.** Replicate [the outside law](probes/independent_plan_review.py)
  on independent samples. Independent Bernoulli(.42) B1,B2, independent
  standard normals X and ε. L=B1 B2, g=.07 if L and .5 otherwise.
  Y=.5A+.5X+AL+ε. EY1=ATE=.6764. At n=9,600 expect 118.5408
  low carriers, 1,693.44 low rows, overall rate .424148 and low ratio
  .165. Both use in-sample TMLE, automatic bounds, no simultaneous band,
  OLS intercept,A,X,L,AL for Q and logistic C=1 on B1,B2,X for g.
  Only 24 includes L in g. Verify covariate order and nuisance predictions.
  Log low counts including 40–159, rate ratio, rank separation, raw bias,
  T, merge decisions, mixed low and high levels, flags, fallback and
  discordances. Check both region truths by enumeration. Report P-changed
  strata even here. Protecting a biased level can require abstention,
  so gate the supported population regardless of activation. Also inspect
  conditional performance by partial merge and veto for hidden harm.
* The U EY1 upper D bar is a positive defect control on 23. Require U to merge levels across the low region boundary
  on ≥50% of common EY1 keys (a terminal group containing both regions
  with at least one low carrier from a formerly low-only 20 group).
  Require positive mean of 20 minus U for summed squared treated
  inverse weights on low carriers over all common EY1 keys. Pin an exact mutation of T
  protection in §4. Do not count the .879 review ratio for rev 3 as a
  measured U effect. The ATE control and U coverage remain diagnostic,
  since even rev 3 had smoothed ATE coverage .925. Correct specification
  in 24 checks removal of the mechanism. Report the interaction contrast
  with independent uncertainty. No assumption of perfect localization.

### Heterogeneous residual challenge

* **25, conditional stress.** Exactly 200 low and 3,200 high rows,
  respectively 20 and 1,600 treated, jointly permuted uniformly.
  This conditions an iid two-region sample on its four cell totals.
  Independent Gaussian potential responses with zero means. Treated
  SD 4 in low and 1 in high, control SD 1 everywhere. Repeat with
  independent outcomes and permutations. EY1 truth zero. This is
  conditional-design evidence only.
* **26, iid companion.** n=2,656, Pr(low)=256/2656 and treatment
  probabilities .125 and .5 in low and high. Same independent potential
  responses, EY1 truth zero. Expected carriers 32 and 1,200, leaving
  margin above 20 while keeping the low level below 160. At expected
  counts T=(100/121,1), ratio 1.21 below the range ceiling and EY1 K≈312. Check the actual occupancy prospectively.
* Both use in-sample Gaussian TMLE with saturated OLS intercept,
  treatment, region and interaction, no simultaneous band, auto g
  bounds, linear targeting. Estimate treatment by cell proportions t_j/m_j
  shrunk 7% toward one half, s_j=.93t_j/m_j+.035. This is exactly
  the witness on 25. Pair the unshrunk empirical learner as the
  correctly specified control. Check raw and bounded predictions,
  convergence, all cell counts and flags and outcome-independent
  selection. Require saturation, finite estimates and no unaccounted
  clipping. Record and diagnose empty cells. Compare 20, P and the
  unprojected rev 7 candidate F on identical draws. On 25 the unshrunk
  levels have T=1. Require endpoint and coefficient parity there.
* Full means all supported 20/P draws. Exposed requires full, a
  separated low-only fine level with 20–159 treated, F jointly
  supported and merging that level into high with low inverse movement.
  Active additionally requires P to move a low carrier beyond §4
  tolerance. Gate each set directly for the shrunk learner, including
  on 26 without an upper K cutoff. Do not count fallback as active.
  Show the 160–320 band and all exclusions. Apply the full gates to
  the unshrunk fit too. On 25 require F upper D below .92 on the
  exposed set as a positive control. Show its coverage and both
  controls on 26. Report direct SE/SD alongside D for every reading.
* Independent cross-check given counts with both treated cells present.
  With q_j treated cell means and b_j=m_j/n, the point estimate is
  Z=Σ b_j q_j with variance Σ b_j² σ_j²/t_j. The centered influence
  sum of squares is Σ H_j² RSS_j + n b_low b_high(q_low−q_high)².
  Cross terms vanish by cell centering. RSS_j/σ_j² are independent
  chi-squares on t_j−1 df independent of q. Check against actual
  normalization, leverage and the reference used. For masks determined
  only by counts, mix the conditional variances over the selected
  counts for the population SD. Forecast actual coverage with the
  observed endpoint asymmetry, not the diagonal ratio. As a cross-check
  condition on residuals and Δ=q_low−q_high. For v_j=σ_j²/t_j,
  Z then has mean μ=(b_low v_low−b_high v_high)Δ/(v_low+v_high)
  and variance τ²=v_low v_high/(v_low+v_high). When endpoint distances
  d_minus=Z−lower and d_plus=upper−Z depend only on those conditioned
  quantities, conditional coverage is
  Φ((d_minus−μ)/τ)−Φ((−d_plus−μ)/τ). Verify translation invariance
  first. Forecast mask occupancy by enumerating the two binomial
  assignments conditional on region totals under the binomial region
  law, bounding any discarded tails as misses. At .95 coverage and
  scale .97 the earlier feasibility calculation applies. For F at
  scale .85 and c=.90 the normal approximation at 9,600 has
  .07√9600/.90>7.6 before the critical value. These are benchmarks,
  not expected calibration or a substitute for pilot power. Do not use a conditional shortcut where selection or limits
  violate the derivation. Confirmation always reads actual covers.

### Failure accounting and prospective sizing

Zero tolerance for changed support, refusal, point fit or parity between
20 and P, guard or truth discrepancies, uncontrolled streams, missing
records, failed deterministic controls, unilateral candidate failures,
unexpected warnings pending diagnosis and unclassified errors. For
prelisted, documented common numerical fit failures only, count a failed
planned draw once per affected family and prefix. Permit at most
floor(.005R) per law and applicable prefix. No redrawing. Known sparse
draws follow S. Unknown masks earn no support or occupancy. Require
complete and adverse readings. For lower cover add all f unknowns as
misses. For D follow the registered property failure approach over
j=0..f potentially selected unknowns, appending j rows with survivor
maximum h and survivor mean estimate or minimum h and every split of
estimates between observed extrema. Use common bootstrap indices per j
across fills and require every applicable endpoint. For paired width
controls append worst numerator maximum and denominator minimum. Report
the finite observed-range assumption and sensitivity outside it,
especially on Gaussian outcomes. These envelopes are stress tests, not
uniform guarantees. Investigate any reason a missing result would exceed
them. Never relax a registered rule. Use exact enumeration or certified
bounds, with the calculation cost checked before launch.

Size the calibration family jointly including changed and common readings.
Use independent sizing records with law-wise joint outcomes, retaining
conditional means, failures, support, change and control dependence.
Forecast each prospective count including unknowns with multinomial
sampling and a Jeffreys predictive sensitivity (aggregate distinct
categories per reading). Include binomial failure caps and prefix events,
adverse fills and count floors. Use actual conditional cover rates and
exact binomial cuts. For D and controls use the paired influence SD and
bootstrap dispersion, tails, finite B order statistics and pilot uncertainty.
Check normal approximation against resampling entire keyed draws. Retain
the correct-method benchmark (.95 coverage, D=1) separately. No nominal
substitution for count probabilities, defects, selected targets or
controls. Apply the [arm-pooled rule](../../guide/studies.md) including
its small-pilot exception only on eligible ordinary readings. Any plug-in
pass below .90 requires separate reviewed precision work and diagnosis
before proceeding. No old precision extension. Do not assume a perfect
execution rate. Show residual stop scenarios and break-even hazards
separately and state all power conditional on implementation validity.

For each law retain the complete vector of joint conditional pass
probabilities or use a union bound within law. Combine independent
laws by product, counting a shared failure once. Include controls, width
prefixes, failure and support checks. Use the least predicted CPU vector
on the 400 grid from table minima through 40,000 per adjustable law,
ties by total R then lexicographic law order. Require ≥.90 per calibration
reading, ≥.95 calibration family and ≥.90 overall with finite-bootstrap
uncertainty. No feasible vector, unstable tails, unvalidated approximations
or unresolved gap harm means stop and revisit the design under review.
Freeze numerical methods, margins, hazards, forecast alternatives,
pilot-size adequacy, resource bounds and design-test fixtures in a
separately reviewed declaration **before pilot draws**.

Feasibility examples only. With SD c/√m for a ratio, large B and
distance d from a one-sided endpoint requirement, normal pass is
Φ(d√m/c−2.576). At c=.90, D=.97, m=12,800 or U=.88,
m=20,000, d√m/c exceeds 6.28. A finite B sensitivity replaces
2.576 by 3.091 and adds the probability of ≥10 successes in
Binomial(2,000,.001) to the miss (check actual quantile interpolation).
At .94 coverage and m=12,800 a miss fraction ≤.071 passes by the
binomial KL bound against .08. Under .06 true miss, the upper tail is
bounded by exp[−m KL(.071||.06)]. With zero failures, 25,600 draws
at .60 changed or 24,000 at .90 common put expected counts above
those respective examples. For the control, even infinite confirmation
leaves pilot uncertainty of about .90/√m_p. At .88 and m_p=400 the
predictive ceiling is only Φ(.04√400/.90)≈.813. This motivates a much
larger independent pilot on 23. At .80 common and 9,600 pilot draws
the analogous argument exceeds 3.89 standard errors. Joint power and
actual feasibility still need measurement. No claims from smoothed covers.

### Registered fixes and exact readings

**Case-control first.** In development before safety sizing recompute all twelve
projections under §3 on independent development data. Use q=ΣSE(P)/ΣSE(20)
on each common reading including unchanged pairs. Preserve cross-target
dependence by resampling draw keys together. Freeze a 99% predictive range
for movement in each ratio center including development and finite
registered-sample variability. Show centers, upper endpoints, signed
headroom, failures, worst fills and joint prospects under actual verdict
code. Scaling an old upper by q is a sensitivity only. The registered
seeds give a fixed answer. For J=3 EY0 the prior center 1.05071386 and
upper 1.08365533 (case_control_known_prevalence/properties.csv:29)
require about .01268 log reduction under pure scaling. Retire the old
1.06980 projection and .512 planning chance.

After safety run and read **all** case-control before starting any other
registered fix. Every miss remains red. If only J=3 EY0 upper misses,
center narrows within projection and all coverage, failure, control,
support and parity checks pass, investigate residual conservative width.
Show actual paired mean SE, empirical SD, stratum decomposition, bootstrap
upper/center and log(U_new/1.07) remaining. Require an independent bound
on defensible additional correction or evidence the needed reduction
violates safety before taking an unresolved miss to Eric under scope
criterion 1. Proximity, Monte Carlo error and prior acceptance alone
cannot do that. Otherwise diagnose and redesign. Pause later launches
until disposition. No extra R, changed seed, margin, exemption or retry.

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

Land this revision on plans main. Answer every outside finding and
set row status to waiting for independent review with the commit.
Only an independent reviewer may clear the hold. No launch until then.
After clean plan review implement the revised diagnostic, complete
independent code and design reviews, smoke and check yield, including the class diagnosis and projections.
Only after positive evidence implement the candidate in production.
Repeat implementation and impact review. Rebuild the sizing and
safety declarations and verify the combined head. Run the independent
pilot, review the forecasts and freeze confirmation. Complete safety,
impact checks and the registered fixes in §5 order. Each study needs
a reviewed declaration, code review, §7 design review, reviewed smoke
and separate run-only worker. Diagnose and review each result before
advancing. Verify the full forecast fits the shared budget in advance.

No library PR before Python evidence passes and is committed, all
external interventions are reconciled and docs impact is reviewed.
At the final branch commit request **another independent review by
a session outside this row** via the same status and wait for a clean
review in this folder before merging. Preserve X313, X314, X317,
X321, X325 and X326 changes and existing merge agreements.
Follow the CI, main and archival gates in guide/process.md.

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

The main question is whether balanced unions can remove enough
noise while preserving coverage under misspecification. If a family
does not benefit or harm appears, stop for statistical review.
Only Eric may accept an
unresolved red after the row establishes why it persists. Verify the final X313 pin
and the supported comparator path before declaring the registered reruns.
