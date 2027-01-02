# X433 Sampling noise for an empty group in the independent PAF
Rev 1, 2027-01-02

## 0. Sources read
BASE 325a6ae3d36588dd45c34cb3aa1e6276390457f7, code relative to src/cleverly.
CLAUDE.md Scientific changes and tests, docs/architecture-invariants.md:33,
roadmap.md:229,368, development/testing-strategy.md:323 and
development/method-benchmarking.md:680-715 give evidence and rerun rules.
Plans 205068e3c0f8dddef599885edf68b8959abb3d1d, X433 folder and guide
early-challenge, science, studies, cautions, step-prompts §1. X428 plan rev 2 §2,
independent-plan-review-rev2 and build-report give the proxy and subset gate.
X426 independent-build-review:24-32 gives its pending extension. X399 plan §2,
build-report:57-70 and independent-build-review:23 give the tilt contract.
No external comparator identified. Independent derivation and row arithmetic below.

## 1. Scope
S3. Binary native plug-in PAF with both records, independent rows, including
eligible shared TMLE solves, complete or MAR, strata and X399 sensitivity.
X424 is zero tilt (tests/studies/x424.md:1). Empty means zero positive-mass
observed followers of a whole ranked prefix. An observed zero counts.
A larger covariate cell can have responses outside this group. Do not claim
invariance by arbitrary user strata. Preserve PAR, all nonempty cuts, grouped
inference, statuses, warnings, refusals and point estimates. No new option or
refusal. No repair for disagreeing responders (reported 1/20 for exactly two,
unverified without raw rows). All mixed in cell 6 gave 8/29.

## 2. Theory and rule
Independent observations, fixed nonnegative weights with positive limiting
mean, expectations under the normalized weighted law. Assume consistency,
no interference, exchangeability for reference r given W, positive treatment
g and response P conditional on their histories. Q is responder risk given A,W.
For missing outcomes assume MAR or fix the log odds shift t by arm for
nonresponders. Total probability gives M=PQ+(1-P)h, h=expit(logit Q+t).
Average M_r over W for B and M_A over W,A for O. Complete O uses Y.
Target 1-B/O for O>0 (targets/builtin.py:681-701).

Differentiating Q on observed responses R divides by P. Differentiating P
gives R-P. Thus Z=M_Q R(Y-Q)/P+(Q-h)(R-P), M_Q=P+(1-P)h(1-h)/(Q(1-Q))
by continuity at endpoints. Differentiate the outer expectations too.
Before weight over mean weight the curves are M_r-B+1[A=r]Z/g_r
and M_A-O+Z, the latter Y-O for complete data. Use separate solves.
With e=(Q0-Q,P0-P), E0 Z=M_Q P0 e_Q/P+(Q-h)e_P conditionally.
Subtract M0-M by Taylor expansion to get M_Q e_Q e_P/P minus
integral from 0 to 1 of (1-s)e' Hess M((Q,P)+se)e ds.
For B add (g0/g-1)E0 Z inside the W average. For increments u,v of B,O,
subtract -u/O+Bv/O² from the fraction change to leave v(Ou-Bv)/(O²(O+v)).
No linear estimated-index remainder. Require negligible scores and displayed
remainders o_p(n^-1/2), bounded shifts, denominators separated from zero,
consistent finite-variance curves, CLT, empirical process control or valid splits.

One pooled solve, in sample or stacked cross-fit, has k=1. For k disjoint
validation solves the target estimate averages k ratios. In local order let
I,N be the actual paired weighted curves divided by local row count, once.
Hold them fixed. Independent mean-zero unit-variance multipliers on people
perturb both means together. The derivative multiplies row i in fold f by
(-I_i/O_f+B_f N_i/O_f²)/k. Summing squares gives S², including the negative
cross term. Different folds share no row multipliers. No independence of
trained learners assumed. This is a raw proxy, without centring corrections,
node supplements or df. Use every solve row before any arm mask.

Keep inference/_hidden.py:852-984 rankings, ties, masks, slope and endpoint
floors, credits and X399 substitutions. On each empty cut only, try both
T=0 and 1 separately across all folds. Replace reference contributions
on the cut for a=r and natural contributions for A=a by T times their local
weight shares. M(T,P)=T even at tilt. Keep :285-365 compensated arithmetic,
reference clipping and rejection at O'<=8 ulp(max(O,removed,added)) in any
touched fold. Keep :428-434 finite checks. Let d be absolute mean signed
B/O-B'/O' across folds, untouched changes zero. S' substitutes moved
means in the same norm. At the boundary displacement and noise can align.
With normal z=reference_quantile(alpha), solving E+(zS)²=(d+zS')² gives
E=(d+zS')²-(zS)². Retain max(d²,E), ignoring nonfinite E. S'=0 cannot
increase reach. This is X426's rule. Share _empty_squared(d,zS,zSprime)
at :393, keeping each link's gradients and floors. Keep maximum reach per
arm, divide by z and square, subtract existing signed residual credit per
arm once, truncate at zero and sum. Subtract node once as today.
No equality claimed for final skew limits or coverage after selection.

For fixed arms and folds assume bounded weights and slopes, fold mass of
order n, uniformly O_p(log n) empty cut mass and S and both component
norms O_p(n^-1/2). Then each mean move and d are O_p(log n/n).
Smooth slopes and the norm triangle inequality give |S'-S|=O_p(log n/n^1.5).
Expanding E gives d²+2dzS'+z²(S'-S)(S'+S)=o_p(1/n) uniformly.
Maxima and positive parts are nonexpansive. Summing over fixed arms
preserves this order for the increment. Retain existing nonempty-cut
regularity and variance assumptions. No uniform promise near a pole.

## 2a. Early challenge
1. probes/check.py 220 6 4, fresh keys. Change only noise, replay actual
limits. Oracle uses true (.155,.0925) for moved slopes alone, retaining
all guards. Five folds 77/83 to 83, in sample 76/83 to 83, oracle 83 each.
Perfect coverage clears the 99% lower
gate at 83 (need 83). Committed 1333/1480 needs 1389, a gain of 56. Fixed S'=S
gets 81 and 80. Empty median widths 2.306 to 2.697 and 2.303 to 2.699.
Overall five folds 214 to 220, mean width 7.081 to 7.238. Neither set
changed any of 137 widths with focal responses. No grouped dispatch.
2. Routes and required tests in §§3-4. Attack prototype covers local solves,
repeats and reload. Fold evaluation tested algebraically. Preserve current
fold refusals and every non-inferential exit, including failed solves.
3. Hardest witnesses. Five-fold draw 108, truth -.675676, point .393159,
lower -.534754 to -.687636, fixed noise -.594316. At O=.5 withdrawing
all and inserting 8 or 9 spacings gives 8.882e-16 rejected and 9.992e-16
accepted. Two disjoint folds, B=.5 O=1 z=2, I=(.1,.1), N=(.2,±.2)
give zS=0 or .2. Losing covariance or merging people fails.
4. Stop on failed sum or noise identity, changed protected paths, ordinary
interval loss, required new theorem or unresolved study red. No fallback
change to labels. Independent challenge before coding.

## 3. Code
At estimators/tmle.py:12509,13555-13602 retain grouped and delayed dispatch.
For independent fractions with both surfaces whose weighted averages match
B,O to 1e-12 absolute as at :13577, pass iid=(I,N) from the same ref and obs
expressions as :13586. Otherwise keep the old call. No new early continue.
At sensitivity/_tilt_targeting.py:689-722,817,910-928 after X399 pass
arm_means(target.group)[1][:,ref]/size and natural_course()[1]/size with
the same check on its two tilted surfaces. Restore the original split's PAF
contrast at zero (:945), including independent. No new PAR path.
At inference/results.py:1137 add optional keyword iid default None. Only
forward for fractions to observed_variance, including the independent
second call at :1193. Leave the first grouped call alone. Extend the private
fold tuple at inference/influence.py:2415 by iid. At :2430-2460 concatenate
each column in fold_record order only when all have it and grouped is None.
Retain local n divisors. Never synthesize missing folds. Preserve singleton
design routing including delayed stamps (:1355).

At _hidden.py:852 add iid=None. If ratio, independent fraction and iid
present, build _cluster_noise(group,arange(len(group)),I,N,len(B),z)
once (:372). Do not set units or grouped. At :949 supply noise only if
any selected v is NaN. Otherwise execute the old call exactly. Keep
_ratio_reach:398-444 intact. No sorting, summation or credit switch.
PAR never gets iid even if X399 supplies a component. No prefix empty
means identical scalar operations and identical outputs. Preserve X399
scalar return on integration. No stored closure or old artifact migration.

## 4. Tests and routes
Add tests/unit/test_independent_paf_noise.py. Extend test_policy_ratio_interval.py
:1308,1356,1852 direct enumerator and spies to accept noise. Keep grouped
tests in test_cluster_attributable.py:50-164. Require deliberate failures.
- Enumerate W,A,R,Y at §5 probabilities. Perturb each atom's mass and
  compare derivatives including both residuals, tilt and normalized weights.
  Perturb Q,P,g separately and jointly for the remainder. Compare explicit
  row squares at original and moved means against Gram, unequal fold sizes,
  trailing masked fold, both endpoints and opposite signed moves. Break each
  sign, n, k, arm mask, P surface, received indicator and pole test in turn.
  Force block size one, ties, zero moved noise, nonfinite extra, slope win,
  and full credit. Deleting E must restore the draw 108 miss.
- Compare paired BASE and head hex points, limits, SE, curves, warnings,
  statuses and exports for PAR, all cuts seen, grouped and refused routes.
  Exercise all-zero, all-one (both DataError on BASE probe), X385 constant
  levels, complete fold evaluation, missing fold refusal, singletons, delayed
  t, replicates, multiple arms, strata, eligible C-TMLE and DR fits.
  Preserve estimators/iptw.py:2170 with no iid, arbitrary functions and
  _hidden.py:818-820 without ratios. Preserve failed-fit statuses.
- probes/attack.py draw 108 in sample, reversal within 5e-15, every 13th
  weight zero then ×37 identical [-.714642,1.489185].
  Refit and retarget from their own solves. Added variance .303431064 both
  on retarget, lower differs 3.57e-6 (BASE 4.18e-6). Compare additions,
  full saved reload limits and zero tilt. Three splits .423006, verify
  median with split leverage (:3041,6416), no second payment. Check
  independent stratum squared-weight net mixture (estimators/_strata.py:969),
  mapped slope -2 gives fourfold bound (:2478), covariance diagonal,
  inversion and bands. Preserve :3104-3119,3171,3734 node subtraction,
  skew and df. Test bootstrap refits, leave resampling itself untouched.

## 5. Studies
Google only. tests/canonical/x424/agreement.csv cell 6, 147 misses above,
3822/4000 overall. probes/count.py reads 18 PAF summary rows in eight
studies. Clustered MAR and three adaptive IPTW rows unaffected. Up to 14
others exposed including DR pairing (exclude one-step without both solves).
Canonical TMLE and CV, five-fold CV, repeated, MAR, both OAT studies and
adaptive pairing stand. Points and curves fixed, no evidence of a failed
new verdict or comparable adverse margin shift. Existing .8875 OAT is
not targeted. policy_ratio_interval stands, five native coverage rows
and six descriptive tilted rows (tests/studies/policy_ratio_interval.py:803,
840-857, legacy control fixed). missingness_tilt_inference has no PAF
summary. Record exposed studies in recorded-before.md and method evidence.
No registered fits replayed. Only extrap, fold5 and initial laws screened
for X424 impact. All other gates above unscreened. Lean rows.parquet and
replicates.parquet absent, so no exact per-fit movement counts. Recheck
newly registered X399 controls before declaration. X428 grouped unchanged.

X424 rerun pending, invalidated under method-benchmarking.md:680-715.
Initial mutation replaces K by G and both surfaces by U. probes/initial.py
uses fresh randomness with the exact request. Hits 191 to 212/220 project
3485+4000×21/220=3867, failing <3724. Noise masks wrong surfaces.
Do not launch as if powered. Preserve all eight laws, gates and 4000 each,
including that control, flag the projected red for independent design review.
Require a diagnosis before queueing. Use a separate crossed diagnostic
(correct/initial × noise on/off) on fresh draws to isolate masking.
No substitution for the original gate. If unresolved, block release.
Use existing x424.py run/merge after redeclaration with fresh roots
433928676 and 433928677 for run and smoke. Timing 40 fits 4.865 CPU-s
projects 1.08 CPU-h. No registered seed in screens.

New coverage-only study per cautions §4. Port probes/study.py and register
its criteria, manifest hashes and test of merge. One n=2000, no ladder.
Four independent cells, 4000 each. First two X424 fold5 and extrap per
tests/studies/x424.md:8-29, then small12 at -1 with five pooled folds,
then fold5 disabling only noise to expose omission. W,A independent
Bernoulli(.012), Bernoulli(.5) for small12. Response .02 and Q=.9 in
A=W=1, .9 and .05 elsewhere. M as §2, B=M(.05,.9), O=.994B+.006M(.9,.02).
probes/tilt.py emulates X399 on BASE. Of 100 empty in 140, -1 gives
90 to 97, median width .410 to .515, +2 stays 99. No claim across tilts.

Require finite ordered results, control hook exercised, exact two-sided
99% lower coverage >=.92 for each production cell overall and separately
at realized count with no response at A=W=1. Control lower <.92 on
empty only. Zero count fails. At .95 production, .92 control, integrate
binomial counts with p=(1-.25×.002)^2000 or (1-.006×.02)^2000.
Expected 1471 or 3146. Conditional-gate success .979882 twice and
.999992, control .995695, overall .99999993 each, union bound .955452.
Report both tails, mean, median and p95 width separately, including
mixed and silent subsets. No calibration or learner claim. BASE timing
40 fits 8.334 CPU-s projects .93 CPU-h. BASE lacks X399 public limits,
so integrated smoke mandatory. Reserve 2 CPU-h per job. Before launch
check keys, hooks, merge, actual caution fields and all gate boundaries.
Diagnose every red, confirm shortfalls on >=3000 disjoint draws before
narration. Fix defects and redeclare. No top-ups or relaxed thresholds.

## 6. Plots and assessment
No new public kind, key or capability. Plot and export a changed limit,
exercise missingness_tilt, check_interval refits and contrast inheritance.
Readers of the point alone stay fixed. No matrix entry.

## 7. Docs
Edit docs/technical-reference/{inference,policy-ratio-interval,evidence}.md,
method-evidence/missing-outcome-attributable-effects-tmle.md and the tilt
guide. Explain empty prefixes, possible wider limits, disagreement gap,
user responsibility for learner validation and separate subgroup widths.
No X433 entry found in roadmap. No label change.

## 8. Order
Independent challenge first. Integrate X424, X426 repair, X428 and X399.
Reconcile X385 constant eligibility and X396 policy credits (b825d47a0
already ancestral). Meet X413 at split creation and inheritance per its
plan §§2-3. Count thin_data/poor_overlap before augmentation, retain
few_events and limits_bind rules, deduplicate across derived outputs.
Replay actual counts including silent fits, unknown is not silent.
Escalate silent ordinary coverage below .90. Independent build and
declaration reviews before Google, evidence and release review after.

## 9. Open questions
Include tilted fits? Yes for X399 eligible PAF. Change the control?
Keep the original gate and resolve masking before launch. Extend to two
disagreeing responders? No. No evidence for that extrapolation.
