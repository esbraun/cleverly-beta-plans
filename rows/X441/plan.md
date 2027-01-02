# X441 — A risk interval when a group has no observed outcome in the arm
Rev 1, 2027-01-02

## 0. Sources read
Library a0147fe7e7bd241bb5d44eae9f6a5ea352815a26. Code anchors below
are relative to src/cleverly. Plans 8b4b913bf86e798d9122b8eaa03c108be2819f0e.
X441 scope and row files, X426 study-reading (14,336/16,000),
plan §§2–3, independent-build-review first blocker and build-report-2
(empty endpoint noise and range-logit transport), X428 and X433
study-readings (attributable results). The laws come from
tests/studies/mar_hidden.py:63-175 and X426 independent-plan-review/mar.py:95.
CLAUDE.md, docs/architecture-invariants.md:33-53, docs/roadmap.md:229,368,
docs/development/contributing.md:152, testing-strategy.md:323 and
method-benchmarking.md:680-718 govern implementation and evidence.
Follow guide/science, early-challenge, cautions, studies §§Sizing, Design
rules and Red cells, and step-prompts §1. No external result needed.
All numerical checks below are in evidence/plan. Other open rows' own
folders were outside the checkout. Branch statements rely on commit logs
and the pinned sibling plans. No claim of joined execution.

## 1. Scope
Keep S2. Repair the delivered 95% risk interval. In probes/reproduce.txt
the first public estimate is .041462 [.030344,.056417] for .0602.
It says experimental, influence_curve and OutcomeTailWarning. The supplied
supported label was not reproduced, including without PAR/PAF. Keep all
labels, eligibility, warnings, withholding and point estimates. No refusal,
new caution or option. X413 owns thin_data / poor_overlap.
Change only kind level inside the existing binary MAR scan, including fixed
regime means that reach it. Treat every treatment level symmetrically.
Keep standalone natural, differences, ratios, PAR, PAF and nonzero tilts
on their own arithmetic. Derived readers can inherit changed parent variances.
Keep mixtures of observed zeros and ones ineligible at that cut. No protection
promised for a wrong response mechanism.

## 2. Theory and exact rule D
Assume consistency, conditional exchangeability given W for the intervention,
MAR given W,A and positive treatment and observation probabilities g,p.
For Q_a=E[Y|W,A=a,R=1], fixed h identifies B=E sum_a h_a Q_a.
Differentiating the W law gives sum hQ-B. Conditional outcome scores give
h_A R(Y-Q_A)/(g_A p_A), since averaging A and R cancels gp and the residual
has zero conditional mean. The sum is the curve, orthogonal to response
and treatment scores. Natural O=E Q_A uses Q_A-O and R(Y-Q_A)/p_A.
A fitted plug-in plus its expected fitted curve less the target equals
E sum h(1-gp/(ĝ p̂))(Q̂-Q), by averaging RY conditional on W,A. For O
average over W,A and omit g. Product remainder, no fitted-index linear term.
Retain the underlying estimator's conditions including negligible score,
product o_p(n^-1/2), consistent curves, empirical process control or valid
cross-fitting, bounded weights, finite variance and independent units.
On compact interiors a smooth link adds only quadratic Taylor error.
**Accounting.** At each cut, S² is the sum over independent units of the
squares of their sums of (s IC_x + t IC_y)/(K n_f). Use every row, including
substitution terms on nonresponders, original already weighted component
curves, K blocks of sizes n_f, and signed slopes. Apply unit summation across
folds before squaring. S' changes only slopes. These are scan norms, excluding
node, df and other corrections. They can differ from the reported variance.
Use (1,0), (1,-1), (1/x,-1/y), (1/[x(1-x)],-1/[y(1-y)]) for
a risk, difference, log RR and log OR. Natural log RR substitutes o for y
and moves the received treatment in the natural solve. Average signed
link changes before taking magnitude D. For functions of pooled means
pool first. One in-sample or stacked block uses K=1.
Let z=reference_quantile(alpha). For level j let C_j be the squared unit
norm of the sum of the two signed, weighted residual terms **only** on
active positive-weight observed followers of j across the whole population
(_hidden.py:1260-1281). This need not be a separable part of S² because
of cross products. At an empty cut E=(D+zS')²-z²S², hence exactly
z²(S²+E/z²)=(D+zS')². Today's per-level addition is
A_j=max(0,max_all_reaches_squared/z²-C_j), including any slope floor.
If E wins and is positive, z²(S²+A_j) falls short of that endpoint
square by min(E,z²C_j). No inside residual funds the second debit.
This is double use of the noise budget, not literal duplication of an
orthogonal component. A different winning reach or larger existing variance
can mask it. The same identity holds for each link above, both fold
conventions and singleton or grouped units. It does not hold for a
responder-only slope bound.
PAR and PAF use (-1,1) and (-1/o,b/o²) on their own solves.
When noise is supplied, their empty net reach undergoes the same debit,
with displacement and slope floors where applicable. On slope-only paths
there is no noise subtraction. _cluster_bound returns its input.
See inference/_hidden.py:379-451,859-1048 and results.py:1137-1218.
The accounting motivates a sensitivity check. It does not prove that
adding the full worst-case radius is necessary for every target.
**Production instructions.**
1. Keep every BASE computation and guard. Inside _mar_bound initialize
   an additional maximum U=0 separately for each j. Only for kind level,
   at every qualifying empty endpoint after the existing range-logit block
   (:1333-1344), use its d, moved and baseline as D,S',S. In particular,
   D=x(1-x)|logit(x')-logit(x)| and S'=S x(1-x)/[x'(1-x')]
   for a valid move of the averaged risk. On the existing fallback use
   the absolute linear move and S'=S. Try both endpoints. No new sorting,
   count, threshold, fitted surface or search over intermediate risks.
2. For finite inputs compute r=D when S'=0, and r=zS' when D=0.
   Otherwise solve Phi((D-r)/S')+Phi((-D-r)/S')=alpha by 56 vectorized
   bisections on [0,D+zS']. Use scipy.special.ndtr. Set mid=lo+(hi-lo)/2,
   raise lo to mid if the sum exceeds alpha, else lower hi to mid.
   Use final hi. Ignore nonfinite inputs, upper brackets or squared
   contributions to U, locally suppress floating overflow and underflow.
3. Set U=max(U,(r/z)²-S²) across all orders, blocks and directions
   within j. Return the sum of max(A_j,U) over j. No C_j deduction
   on U, no change to the slope floor or responder credit. Preserve the
   current node deduction and maximum with the earlier addition once
   after summation. Preserve alpha at fitting, t reference, transformations,
   tests and repeat pooling. No recomputation for a subsequent CI request.
For fixed displacement and Gaussian noise the two tails sum to the left
side. It decreases strictly from 1 to 0 in r. At D+zS' it is at most
alpha. Its derivative in D is [phi((D-r)/S')-phi((D+r)/S')]/S' >=0.
Thus the root is the smallest symmetric radius for shifts through D
at that fixed noise. Its first derivative in D vanishes at zero.
This avoids the linear charge on tiny shifts with fixed noise. The scan
does not guarantee conditional coverage after selection or cover every
intermediate gradient. It is an empirical finite-sample safeguard.

For fixed levels and folds assume uniformly o_p(n^-1/2) empty mass
(e.g. O_p(log n) empty rows, bounded weights and proportional block totals),
bounded smooth gradients and component Gram norm O_p(1/n). Then
D=o_p(n^-1/2), S'=O_p(n^-1/2), S'²-S²=o_p(1/n) by continuity.
The positive new squared increment times z² is bounded by
[D²+2zDS'+z²(S'²-S²)]+ = o_p(1/n). Maxima, finite sums and node
deduction preserve the order. Do not infer the mass assumption from
independence after sorting on fitted values. No new limit theorem.

## 2a. Early challenge

1. **Feasibility before design.** The recorded risk needs +2.4 points
   to reach .92. On 50 new draws 46 hit, 39 had an empty group.
   oracle.py keeps the original interval, replaces the empty endpoints
   by true .9 for the added comparison and retains the fitted complement,
   guards and noise. It rescued draws 17 and 38, reaching 48. D reached
   49. This checks feasibility only. The 3,000 disjoint draws below
   resolve the gain.
2. **Routes.** See routes.md and §4. Covered by attack.py for weights,
   row reversal, grouped units, repeats, saved estimates, refits, log
   transform, arm reversal and native/later RR. Five stacked folds in
   screen.py. Validation-fold aggregation and tilt need builder tests.
   Constant outcomes refused on BASE, scaled Gaussian input rejected by
   the specified classifier. Preserve X385 restorations when joined.
   No change to unsupported paths, solver status or withheld fits.
3. **Hardest cases.** On the same empty draw, IDs of four give upper
   .060036 vs .057185 before, still below .0602. With every 23rd weight
   zero, upper .060305 just covers, retarget .060255. Both use addition
   .0000219567, with different pre-existing variances on BASE too.
   Three repeats give upper .061173 vs .057123, with zero new addition
   on the median itself. A one-SE gate gives .058025 and misses.
4. **Stop.** Reject for any narrowing of the risk on matched inputs,
   changed points or eligibility, incorrect split or node accounting,
   confirmed failure of a gate or a required new asymptotic argument.
   Return a material routine-width trade to the owner. No silent fallback.

## 3. Code

Only production edit in inference/_hidden.py:1214-1347. Add a private
array helper beside :1073-1099. Reuse :292-377,454-501,1131-1155.
Keep _Mar.make and folds :1164-1211, estimators/tmle.py:12488-12518,
13474-13513,13604-13611,14135 and inference/influence.py:3048-3057,
6540-6589 unchanged. Preserve results.py:1669,1878,2659 and
sensitivity/_tilt_targeting.py:969. Refit and rebuild from the same inputs.

## 4. Tests

Extend tests/unit/test_policy_ratio_interval.py:1978,2081-2123,2150,
2183-2209,2226-2294,2337-2374. Independent direct enumeration uses
scalar bracketing and Gaussian tails. At z=2, D=.3, S'=.2 get
.6380315302368, at zero noise .3. Check zero D, alpha above .5,
near poles, infinite raw ordering, ties across a block and positive
and negative moves. Mutate the tail sign, omit S², debit C again,
replace S' by S, swap raw and targeted fits and pool absolute fold moves.
Require a nonzero witness for each. Use a positive absolute tolerance
1e-11 and relative 1e-11 for arithmetic. Include the §2a examples.

Show zero-weight responders do not count. Reverse rows and multiply
weights by 37, compare to 1e-7 relative. Within-unit .03 and -.02
give .0001 vs .0013 independent. Split that unit across folds. Check
all-zero/all-one, one responder, mixed, zero tilt and nonzero tilt,
replicate groups, stratum restrictions, failed convergence and refusal
parity. Check log rescaling by 1/x², node subtraction, CI/test inversion,
covariance, bands and saved round-trip. Require unaltered standalone
contrast scans, pooled ratios, opposite and identical arms and mapped
repeat parity. Run the focused suites and standard contributing checks.

## 5. Studies

**Screen.** Read paired.csv with README.md. Same samples for all rules,
6,300 fits excluding pilots, 1,900.9 CPU seconds. Key root 1741938627.
Widths below are median delivered widths divided by BASE on each fit.

| rule | small12 hits / 3000 | small8 hits / 300 | small12 width | moderate width |
|---|---:|---:|---:|---:|
| BASE |2680|260|1|1|
| A all empty reaches and floors before credit |2910|286|1.302|1.143|
| B local movement credit, old slope floor |2933|288|1.315|1.219|
| C risk empty movement before credit |2910|286|1.302|1.143|
| D risk symmetric normal radius |2867|280|1.188|1.021|
| E C only for D at least S |2904|274|1.289|1|

For risk 1 D changes below/above misses from 304/16 to 117/16.
Coverage .9557 (95% Wilson .9477–.9625), empty .9583 on 2326
vs .8779. Paired gain .0623, SE .0044. A point near .95 has about
±.008 precision here, ±.025 at 300. Do not resolve one-point
differences from the latter. Only E among repairs drops below .92
(small8). BASE also falls below on the larger group, both response
changes, lower risk and reversal. D gives .953–.963 there. These are
screens, including the .933 small8 result. Confirm before interpreting.
Ordinary unchanged. Moderate risk 0 and 1 medians 1.011 and 1.021,
95th percentiles 1.109 and 1.230. Poor 1.011 and 1.000, upper
percentiles 1.187 and 1.169. A costs 1.187 for moderate difference
and 1.182 for RR. D avoids that cost. No fitted tuning coefficient.

**Disposition.** count.py, count.txt and studies.md separate 43
candidate primary reads and 400 broad property rows across 14 of 253
registrations. Exact changed replicates cannot be counted without absent
rows and cut inputs. Under method-benchmarking.md:680-718:
- X426 mar_hidden.py:25-49,135-207,222. Only ey0/ey1 in 0–4 and 8–15
  can move directly (26 of 96, 416,000 reads). Controls 5–7 disable
  the scan. Cell 15's historical no-cross control must also disable U
  for levels on any future replay. Cell 14's short arm was report-only.
  The gated difference and omission checks retain their rules. Existing
  production risk coverage floors cannot lose hits. Keep the historical
  reading, test the short arm under the fresh declaration below.
- X428 x428.py:141-143,211-227 and X433 x433.py:24-25,71-88,125-128
  score PAR/PAF only, zero direct cells of 34 and 14. Keep X424 too.
  Their own noise and credits stay fixed. No rerun of these studies.
- tmle_mar, tmle_mar_attributable, tmle_cde, drtmle_mar and
  in_sample_design_width stand. Candidate matches include unrelated
  engines, diagnostic arm widths and ATE properties. No evidence of a
  reversed calibration verdict. No claim that widening preserves an
  upper SE gate. All nine reporting studies in count.txt stand.
  Record affected historical readings in tests/canonical/recorded-before.md
  and each StudyRecord.document. Reassess any projected failed gate
  at build review. No registered-key probe on this machine.

**One new registered confirmation on Google after review.** Coverage only.
Use mar_hidden.py:63-175 draws, order, truths and fits with PAR/PAF
also requested as in probes/reproduce.py. One n=2000, 16000 independent
fits per cell. Freeze nine cells in this order:
ordinary (0), small12 (14), small8 (p=.008), reverse (all small12
risks complemented), grouped small12 (successive IDs of four independent
rows), stacked extrap (8), BASE small12 control (disable U only),
moderate (9), poor (10). Gate both ordinary risks at >=14886 hits,
treated risk in cells two through six at >=14809, control <14809
to detect the missing increment. Exact two-sided 99% lower bounds at
.925 and .92. At design coverage .95, .94 (.93 small8) and .90
control, power.py gives ordinary and control effectively 1, .94 cells
above .99999, small8 .98605 and joint >=.98604. These are assumptions,
not predictions. No SE calibration, learner or comparator claim.
Use pinned BASE as arithmetic control and independent scalar enumeration.
No external matching implementation identified.

Record all eight outputs, paired widths against BASE, both tails, missing
intervals as misses, reasons, bias, SE/spread, empty, homogeneous, mixed
and caution subsets. Report silent shortfalls and confirm on >=3000
independent draws. No conditioning the gate on success. Freeze fresh
distinct equal-length streams after collision audit, separate smoke,
160 blocks of 100 per cell round-robin across eight shards in evidence
shards.Plan. Test resume, sealed merge, lost children and wrong merge
rejection. Use reading.read before summaries. Stop on any red, diagnose
on fresh paired draws, repair and redeclare only for a defect. No
gate changes, added draws to pass, or conservative exception. Budget
11.35 CPU-hours from smoke.py, reserve 23 including paired diagnostics.
No run or runner brief in planning.

## 6. Plots and assessment

No new estimator, engine, result, option, target, estimand, support key
or plot kind. Existing forest, interval and summary readers consume revised
limits. Exercise plotting matrix, capability sweep, bootstrap marks,
refutation and validation refits and zero-tilt replay. Nonzero sensitivity
solves retain their own limits. No new exemptions.

## 7. Docs

Update docs/technical-reference/inference.md:449-520 and
policy-ratio-interval.md:8-33 with the maximum, empirical limits, widths,
both tails and uncovered cases. Add the new study page and link in
method-evidence/validation-grid.md and evidence.md. Add historical notes
as in §5. Users select and validate learners. No X441 entry found in
docs/roadmap.md, remove if introduced before delivery.

## 8. Order and dependencies

Independent challenge before code. Reconcile X385 pair restoration
3b1640ed6, X396 policy variance b825d47a0 (ancestral), X413 switch
b37aa71d1. Keep _pre_mar_std_error for thin_data / poor_overlap before
pooling and on variance replacement. Test caution counts and propagation
on joined code. Then witnesses, implementation, focused and full checks,
independent build and design review, declaration, run and reading.

## 9. Open questions

Extend to other outputs now? No. Small12 BASE coverage ranges .9417–.9567
for the other seven. Keep D for all eligible levels. Is the smooth cost
acceptable? Recommend yes at 2.1% median for risk 1, with the 23% upper
tail disclosed. Require the clustered and small8 confirmation before shipping.
