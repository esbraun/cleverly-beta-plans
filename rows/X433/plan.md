# X433 Empty groups in independent PAR and PAF intervals
Rev 2, 2027-01-02

## 0. Sources read
Library 5e7669c0a6f9280474e8f02e635e89fd287b9fca. Code below relative to src/cleverly.
CLAUDE.md:22-121, docs/architecture-invariants.md:33, roadmap.md:229,368,
development/testing-strategy.md:323 and method-benchmarking.md:680-715 give evidence rules.
Plans 0a7c5a059b25fedec1c08ac641924b4712727b8e, X433 scope, review and scripts,
guide/{early-challenge,science,studies,cautions,step-prompts}. X428 plan §2 and rev 2
review give the proxy and conditional gate. X426 independent-build-review:24-32 gives the
shared arithmetic. X399 plan §2 and build review:23 give the tilt and small12 check.

## 1. Scope
S2. Native binary plug-in PAR and PAF with both solves, independent rows, including
eligible shared estimators, strata, multi-arm and X399 sensitivity. Keep every point,
curve, refusal and status. No option or label work. An empty group is a whole ranked
prefix with no finite positive-mass follower. Observed zeros count. Preserve nonempty
cuts and grouped outputs. Larger cells can contain both responses and empty prefixes.
Disagreement is outside scope. X424 cell 6 mixed covered 8/29. The reported 1/20
for exactly two cannot be checked without the omitted rows.

## 2. Theory and exact rule
One response opportunity per independent person. Fixed nonnegative weights, positive
limiting mean weight, expectations under the normalized weighted law. Assume consistency,
no interference, exchangeability for reference r given W and positivity of treatment g
and response P. Given A,W let Q be responder risk and h=expit(logit Q+t) missing risk
under fixed arm shift t (zero for MAR). Total probability gives M=PQ+(1-P)h.
B=E M_r, O=E M_A. Complete O uses Y. Targets O-B and 1-B/O for O>0 for the latter
(targets/builtin.py:662-701). No external comparator identified.

Differentiate conditional Q using R(Y-Q)/P for response indicator R and P using R-P.
Z=M_Q R(Y-Q)/P+(Q-h)(R-P), M_Q=P+(1-P)h(1-h)/(Q(1-Q)) by endpoint continuity.
Differentiating outer laws gives M_r-B+1[A=r]Z/g_r and M_A-O+Z (complete Y-O)
before weight divided by mean weight. Use each solve separately. For e=(Q0-Q,P0-P),
E0 Z=M_Q P0 e_Q/P+(Q-h)e_P conditionally. Subtract M0-M by Taylor expansion to get
M_Q e_Q e_P/P minus integral from 0 to 1 of (1-s)e' Hess M((Q,P)+se)e ds.
For B add (g0/g-1)E0 Z inside the W average. For increments u,v of B,O the difference
is exactly linear. Subtract -u/O+Bv/O² from the fraction change to leave
v(Ou-Bv)/(O²(O+v)). No estimated-index linear remainder. Require negligible scores
and displayed remainders o_p(n^-1/2), bounded shifts, denominators away from zero,
consistent finite-variance curves, CLT and empirical process control or valid splits.

Let k=1 for in-sample or pooled cross-fitting. For disjoint evaluation folds use k
local solves, equally averaged. In solve order let I,N be paired weighted reference
and natural curves divided once by local row count. Apply one independent centered
unit-variance multiplier per person to both components. For person i in fold f the
coefficient is (N_i-I_i)/k for PAR or (-I_i/O_f+B_f N_i/O_f²)/k for PAF.
Variance S² sums their squares, preserving within-person covariance. No person occurs
twice. This conditional proxy assumes no independence between trained learners.
Include all rows before arm masks. No node, df, centring or replicate adjustment.

Retain inference/_hidden.py:906-981 positive mask, four orders, ties, slope floors,
residual credit and tilt endpoint floor :1022-1035. On empty prefixes try common
T=0 and 1 separately. For each fold subtract weighted targeted F for reference arm
a=r and D for received A=a on the cut and insert T times those local weight shares.
M(T,P)=T. Keep :253-269,292-372, including response pairs and reference clipping.
Let d be absolute mean signed change across folds, untouched changes zero.
PAR uses (O'-B')-(O-B) even at O'=0. PAF uses B/O-B'/O', rejecting a direction
for any touched O'<=8 ulp(max(O,removed,added)) or failed finite check :425-446.

Hold curves fixed. S' uses moved slopes, hence S'=S for PAR. Boundary displacement
can align with sampling noise. Equate (zS)²+E=(d+zS')² with normal z at fit alpha.
Use X428/X426 _empty_squared:400 only. For independent empty moves keep max(d²,E),
ignoring nonfinite E. PAR adds 2dzS to d². Keep maximum reach per arm, divide by z,
square, subtract existing signed residual credit once per arm, truncate at zero and
sum. Retain one node subtraction. This is a sensitivity allowance before credits,
without a coverage theorem for selected cuts or a final skew half-width identity.

For fixed arms and folds assume bounded weights and slopes, fold mass of order n,
uniform empty cut mass O_p(log n), component norms O_p(n^-1/2). Then moves and d
are O_p(log n/n), and smooth slopes give |S'-S|=O_p(log n/n^1.5) by triangle
inequality. Thus d²+2dzS'+z²(S'-S)(S'+S)=o_p(1/n) uniformly. Max and positive
part cannot magnify the increment. Summing over fixed arms retains this order.
Keep BASE regularity for nonempty cuts. No uniform promise near zero risk.

## 2a. Early challenge
1. X424 needs 1389/1480, up 56 from 1333, all misses above truth. Rev 1 paired
oracle replaced moved slopes only by true (.155,.0925), retaining guards. Both
oracle and rule reached 83/83 empty from 77 with five folds and 76 in sample.
PAR oracle slopes are exactly (-1,1), identical for every draw. Fresh check.py on
this BASE uses singleton noise then row credit. Small12 PAR in sample 172 to
189/200, empty 137 to 154/161, median empty width .02046 to .02760. Five folds
174 to 192/200, empty 126 to 143/151. Extrap five-fold PAF 62 to 70/70 empty,
width 2.297 to 2.690. At -1 small12 empty PAR 68 to 75/76 and PAF 69 to 75/76.
Ordinary n=400, P(W)=.1, P(A)=.25, response .7 in focal cell, .9 elsewhere,
one widening per target in 100, both 97 hits unchanged. Screens only.
2. Routes and required red tests in §§3-4,8. Preserve failed-fit exits.
3. Fresh (cell,index) witnesses. (3,9) supported PAR -.005197, upper .003743
to .007663 around truth .0051, OutcomeTailWarning. (0,4) experimental PAF
.323973, lower -.649964 to -.797706 around -.675676, also PositivityWarning.
(2,55) tilted PAR upper -.000074 to .004690. Test the pole separately at O=.5,
withdraw all, insert 8 or 9 spacings, reject 8.882e-16 and accept 9.992e-16.
4. Stop on failed identities, lost intervals, protected-route change or failure
of the new study after diagnosis. No rescue by changing labels or margins.

## 3. Implementation contract
Use private iid=(I,N) or None throughout. At estimators/tmle.py:12509-12523,
13553-13599 reuse pair, ref, obs and local curves for both binary targets.
Require the :13577 weighted sum check (absolute 1e-12, rtol zero). Keep grouped
eligibility and its existing failure exit. On independent failure retain BASE
arguments with iid=None. No second slicing. For delayed singleton designs pass
both payloads. The stamped route uses only grouped, the fallback only iid.
At sensitivity/_tilt_targeting.py:689-718,775-828,915-933 use the existing two
tilted surfaces and response_pair with the same sum check. Pass arm_means(group)
[1][:,ref]/size and natural_course()[1]/size after alignment. No new solve.
Keep grouped and replicate exclusion :778-779. Supporting them off zero requires
record construction, aligned design IDs and nonempty tilt accounting. Public
gamma zero uses the original result (sensitivity/missingness.py:849-856).
Restore the original split contrast for both targets at actual zero shift
(_tilt_targeting.py:950-959), retaining grouped restoration and existing exits.

At inference/results.py:1137-1207 add iid=None. Build component also for
independent PAR with iid. Pass fraction explicitly, including delayed fallback.
Keep grouped flags, skew and on_stamp. Extend inference/influence.py:2415 fold
tuple by trailing iid. Update all destructuring :2429-2459. Concatenate columns
in fold_record order only if all eligible and ungrouped. Otherwise drop iid,
and drop ungrouped untilted PAR components together. No mixed partial ratio.
Retain local divisors and estimators/tmle.py:14136 pooling.

At _hidden.py:859 add iid=None. Share :894-904 by choosing curves and noise IDs
from grouped first or iid with arange(len(group)). Keep units=None for independent
counts and credit. Never enter _cluster_bound for iid. Preserve grouped arithmetic.
PAF reuses :405-451, pass noise on iid only for orders containing NaN endpoints.
PAR without tilt uses :982-986 empty-only selection. With tilt keep the full
BASE binary mask and never skip :1022. In :1007-1021 use one shared calculation.
For each block map empty flags to candidates by repeating each NaN twice, others
once as :311-314. Apply :1016 only to empty positions, preserving all nonempty
distances exactly. Keep grouped assignment unchanged. For iid retain larger of
original distance and sqrt(max(0,E)) for finite E. Leave _hidden.py:825-827
and estimators/iptw.py:2170 without iid. No empty prefix means BASE arithmetic
for all reaches, credits and limits. No stored closures or migration.

## 4. Tests
Use direct atom perturbations at §5 probabilities for both means, both links,
normalized weights and tilted residuals. Perturb Q,P,g jointly and separately
for the remainder. Independently sum row squares and enumerate whole prefixes.
Compare near zero with absolute tolerance 1e-10, relative 1e-9. Break each sign,
local n, fold divisor, endpoint mask, pole inequality and response surface.
In test_cluster_attributable.py:86 fixture with independent IDs, signed changes
.4 and -.2 give d=.1 and S=sqrt(.0325)/2. Test zero moved denominator for PAR,
trailing masked fold, one-cut blocks, cancellation, nonfinite extra and full credit.
Check hex equality of points, curves, status, exports, warnings and unaffected
limits against BASE. Include every-13th zero weights, ×37, reversal within 1e-10,
singleton IDs, delayed t, replicates, strata, multi-arm, complete fold evaluation,
missing fold refusal, one-value outcomes and unsolved statuses. Check saved reload,
bootstrap refit and retarget from own curves, split median with leverage, mapped
slope -2 gives fourfold bound, covariance, inversion and bands. Retain
inference/influence.py:1355,2473,3014,3077-3091,3144,3707,6527 and
estimators/_strata.py:969 net mixture. Generic functions unchanged.

## 5. Evidence
No reruns. probes/count.py finds 26 PAR and 18 PAF summary entries across nine
directories. Exclude continuous, grouped, adaptive IPTW and one-step without
paired solves. TMLE, CV, five-fold, repeats, MAR, both OAT studies, adaptive
pairing and tilt stand. Points and curves fixed, no evidence of a failed
production verdict. policy_ratio_interval has 12 PAR and 11 PAF entries,
including historic tilted reads. Keep its archived claims and note. No registered
keys replayed. Only extrap and fold5 among X424 laws screened afresh. Other
summary gates unscreened. Lean rows.parquet and replicates.parquet missing,
so exact movement counts unavailable. No X399 results directory on BASE.

X424 production limits can only widen at fixed point and reference, so all five
coverage floors stand. Its initial control measured discrimination at the earlier
version. Rev 1 projected loss of separation (191 to 212/220). Keep that history.
Add a separate table above the registry table in tests/canonical/recorded-before.md
with columns study, manifest SHA256, change, judgement. Row x424,
a03589302dd10e65e6db4ab8c902e1fe331fcb84dc6bc1e7d6cb49675a6406c9,
X433 wider empty-group limits, production floors preserved. X424 has no registry
entry required by tests/unit/test_recorded_before.py:60-75. Pin this separate row
in test_x424_design.py. Update regular ledger entries and evidence notes where
exposed. No X424 rerun, new control or release condition.

New Google coverage study only. Port probes/study.py plus sample and fit from
check.py (no prototype) to tests/studies/x433.py. n=2000, 4800 per independent
cell, no ladder. W,A independent binary, A probability .5. Conditional response
and outcome independent. Extrap W probability .5, response .002 at A=W=1 else .9,
Q by arm then W ((.01,.30),(.05,.01)), B=.155 O=.0925. Small12 and small8 use
W probability .012 and .008, focal P=.02 Q=.9 else P=.9 Q=.05. B=M(.05,.9),
O=B+Pr(W=1)(M(.9,.02)-B)/2. Use X424 ix and lr, seed 71, no simultaneous bands.
0 extrap five stacked folds, 1 extrap in sample, 2 small12 five folds at -1,
3 small12 in sample at zero. Gate both targets overall and separately where
no focal responder. 4 repeats 0 without iid, require empty PAF failure. 5 repeats
3 without iid, require empty PAR failure. Score both on every fit. 6 small8 in
sample, reporting only (screen PAR 92 to 94/100, empty 75 to 77/80).

Require complete finite ordered limits. Pass if two-sided 99% exact lower >=.92
at realized n (4465/4800, 1653/1765, 3517/3776). Controls require lower <.92.
Zero denominator fails. At .95 production and .92 control integrate binomial
empty counts, probabilities (1-.0005)^2000 and (1-.00012)^2000. Overall success
.999999999, subset .994202 and .99999973, controls .995606 and .995425.
Union bound .967839 for 18 gates, no independence assumption across readings.
Report tails, mean/median/p95 widths separately for empty, seen, mixed and all,
and actual silent subsets. No learner certification. BASE timing 42 fits in
7.752 CPU-s projects 1.72 CPU-h, reserve 3. Diagnose any red, confirm shortfalls
on >=3000 fresh disjoint draws before narration. Fix defects and redeclare.
No top-ups or relaxed gates.

## 6. Plots and assessment
No new kind, support key or capability. Exercise plots, exported limits,
missingness_tilt, check_interval and contrast inheritance. Point readers unchanged.

## 7. Docs
Edit docs/technical-reference/{inference,policy-ratio-interval,evidence}.md,
method-evidence/{missingness-tilt,missing-outcome-attributable-effects-tmle}.md
and affected ledger pages. Explain wider limits, subgroup widths, user validation,
disagreement risk and no extra allowance for clustered nonzero tilt. At
policy-ratio-interval.md:58 say the initial control no longer separates reliably
with the extra width. No X433 roadmap entry. No label changes.

## 8. Build order
1. After focused independent reading, freeze BASE outputs. In tests/unit/
   test_independent_attributable.py add §2a three seeded red witnesses and §4
   unequal folds. Require the BASE misses before any production edit.
2. Extend test_policy_ratio_interval.py:1359-1485 enumeration with explicit norms
   as in probes/mutations.py and test_tilted_attributable.py:64-121 for both links.
   Add direct iid keyword tests first. Implement _hidden.py §3. Run the four
   mutations separately on fixture 0, require failures and restoration. Disable
   the reserve, swap I,N, drop covariance, count a zero weight and skip agreeing
   tilted PAR. Each must fail a numerical check.
3. Wire results.py and influence.py then estimators/tmle.py. Turn zero-tilt red
   witnesses green. Run test_policy_ratio_interval.py and test_cluster_attributable.py
   including delayed and grouped regressions. Check eligible shared C-TMLE and DR
   solves, X385 constant eligibility and X396 credits. Preserve X426 shared helper.
4. Wire sensitivity/_tilt_targeting.py. Turn tilt witness green. Run
   test_tilted_attributable.py and test_missingness_tilt_targeted.py. Complete §4.
   Meet X413 at split construction before augmentation for thin_data/poor_overlap,
   preserve few_events and limits_bind, verify inherited counts after integration.
   Unknown metadata is not silent. Escalate silent ordinary coverage below .90.
5. Add §5 declaration, provenance, per-fit cautions, test_x433_design.py, tiers,
   docs map and §7 pages. Test both sides of every gate, missing blocks and hook
   omission. Independent build and declaration reviews before the Google brief.
   Register evidence only after checking all gates and reporting widths.

## 9. Open questions
Share the implementation? Yes, with separate row credit. Extend clustered
nonzero tilt here? No, document it. Gate small8? No. Rerun X424? No.
