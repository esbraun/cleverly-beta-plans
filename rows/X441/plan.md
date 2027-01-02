# X441 — A risk interval when a group has no observed outcome in the arm
Rev 2, 2027-01-02

**Power near the floor.** At true coverage 92.5%, above the 92% floor, a gate passes only 40.1% of the time.
All five at that rate pass together only 1.03% of the time. At the reviewed rates the joint pass chance exceeds
99.99%. Keep the fixed gates.

## 0. Sources read

Library a0147fe7e7bd241bb5d44eae9f6a5ea352815a26, code relative to src/cleverly. Plans
ee33ac552ba1625ffe664d98ecfc99ca29939404, X441 scope, independent-plan-review.md,
evidence/review/{trial.patch,cells.patch,cellv.py,rdv.py} and evidence/plan below. X426 plan §§2–3, first build
review and build-report-2 give the endpoint calculation. X426, X428 and X433 study readings give historical
coverage. Follow CLAUDE.md, docs/architecture-invariants.md:33-53, guide/science, early-challenge, cautions and
studies. Only the runner references in §5 use X416 at 2ec9914f3, absent at the library pin.

## 1. Scope

S2. X426 observed 14,336/16,000 hits for the treated risk in small12. probes/reproduce.txt shows .041462
[.030344,.056417] for .0602, experimental, influence_curve and OutcomeTailWarning. Keep points, eligibility,
labels, warnings and refusals. No option. Change only kind level in the existing binary MAR scan, including
eligible fixed regimes. Keep natural means, differences, ratios, PAR, PAF and nonzero tilt on their own rules.
Retain derived variance transport. No protection claimed for mixed cuts or wrong response models.

## 2. Theory and exact rule D

Assume consistency, conditional exchangeability given W, MAR given W,A and positive treatment and response
probabilities g,p. With Q_a=E[Y|W,A=a,R=1], fixed policy h identifies B=E sum h_a Q_a. Differentiating the W
law gives sum hQ−B. The outcome score adds h_A R(Y−Q_A)/(g_A p_A) since conditioning cancels gp. These form the
curve. For natural O=E Q_A use Q_A−O+R(Y−Q_A)/p_A. Averaging fitted residuals conditional on W,A leaves E sum
h(1−gp/(ĝ p̂))(Q̂−Q) for fitted B plus expected curve minus B. For O average over W,A and omit g. Product
remainder, no fitted-index linear term. Retain negligible score, product o_p(n^−1/2), consistent curves, valid
cross-fitting or empirical process control, bounded weights, finite variance and independent units. Smooth
links on compact interiors add a quadratic remainder.

Use z=reference_quantile(alpha). S² sums squared unit totals of (s IC_x+t IC_y)/(K n_f) over all rows,
including substitutions on nonresponders. Use already weighted curves, K blocks of sizes n_f, one for in-sample
or stacked fits. Sum within cluster across folds before squaring. Exclude node and df corrections. S' changes
slopes only. Use (1,0), (1,−1), (1/x,−1/y), (1/[x(1−x)],−1/[y(1−y)]) for risk, difference, log RR and log OR.
Natural log RR substitutes o for y and moves received treatment. Average signed link moves before magnitude D,
pooling means first for functions of averages.

C_j is the squared unit norm of the joint signed residuals on all positive-weight active observed followers of
j, including outside the prefix (inference/_hidden.py:1260-1281). At an empty cut E=(D+zS')²−z²S², so
z²(S²+E/z²)=(D+zS')². Today A_j=max(0,best/z²−C_j), best the largest squared reach including any slope floor.
If E wins and is positive the shortfall on this proxy is min(E,z²C_j). No inside residual funds that second
debit. Cross terms prevent identifying C_j as a distinct part of S². This holds for all links and both fold
conventions, independent or grouped. PAR and PAF use (−1,1) and (−1/o,b/o²) with the same debit where empty
noise applies, subject to their floors. Slope-only cuts have no noise subtraction. _cluster_bound is identity
(_hidden.py:379-451,859-1048). Retain these passing outputs and test their parity.

1. Keep every BASE calculation. In _mar_bound initialize an extra maximum free=0 per j. Only for level, on both
   endpoints of every empty cut, take d,moved,baseline as D,S',S after :1333-1344. For a valid range-logit move
   of averaged x to x', use D=x(1−x)|logit(x')−logit(x)| and S'=S x(1−x)/[x'(1−x')]. On existing guard fallback
   use the absolute linear move and S'=S. Keep ties, masks and orders.
2. For finite inputs take r=D if S'=0, r=zS' if D=0. Otherwise solve Φ((D−r)/S')+Φ((−D−r)/S')=alpha using
   scipy.special.ndtr and 56 vectorized bisections on [0,D+zS']. Set mid=lo+(hi−lo)/2. Raise lo to mid if the
   sum exceeds alpha, else lower hi to mid. Return hi. Skip nonfinite inputs, upper brackets or squared
   contributions to free. Locally suppress overflow and underflow.
3. Across orders, blocks and directions set free=max(free,(r/z)²−S²). Sum max(A_j,free) over levels. No residual credit
   on free. Keep responder credit and slope floor. Deduct node variance once after summation and retain the
   earlier allowance as a minimum. Preserve fit alpha, t reference, subsequent CI readers and split pooling.

For fixed S'>0 the tail sum decreases continuously from 1 to 0 and is at most alpha at D+zS'. Its D derivative
[φ((D−r)/S')−φ((D+r)/S')]/S' is nonnegative. Thus the root is the smallest symmetric radius for absolute shifts
through D at that noise. At 95% and large D/S' it approaches D+1.645S'. Selection and changing gradients
preclude a general coverage guarantee. **Two empty levels** can shift a regime in the same direction. The
shifts add, while the rule sums squared allowances and can fall short.

Assume fixed levels and folds, uniformly o_p(n^−1/2) empty mass, bounded smooth gradients and component Gram
norm O_p(1/n). Then D=o_p(n^−1/2), S'=O_p(n^−1/2) and S'²−S²=o_p(1/n). The positive new increment times z² is
bounded by the positive part of D²+2zDS'+z²(S'²−S²), hence o_p(1/n). Finite sums, maxima and node deduction
preserve that order. Independence alone does not establish the mass assumption.

## 2a. Early challenge

1. Need +2.4 points to reach .92. On 50 pilot fits oracle.py retained the fitted complement, guards and old
   limits, replacing empty endpoints by true .9. Hits rose from 46 to 48, versus 49 with D. The review
   independently reproduced D.
2. routes.md and attack.py cover weights, clusters, repeats, refits, saved results, arm reversal and later
   ratios. Test validation folds and tilt at integration. BASE refused a constant outcome. Preserve existing
   withholding and solver status.
3. Against .0602, IDs of four still miss at .060036. Every 23rd weight zero gives .060305, retarget .060255
   with identical addition .0000219567. Three repeats give .061173 versus .057123 before, with no second
   addition on the median.
4. Stop for narrowing on matched inputs, changed points or eligibility, incorrect split or node accounting,
   unresolved red gates or a required new limit theorem.

## 3. Code

Only production edit in inference/_hidden.py:1214-1347 with a private array helper beside :1073-1099. Keep
:292-377,454-501,1131-1211 and estimators/tmle.py:12488-12518, 13474-13513,13604-13611,14135. Preserve
inference/influence.py:3048-3057,6540-6589, inference/results.py:1669,1878,2659 and
sensitivity/_tilt_targeting.py:969.

## 4. Tests

Extend tests/unit/test_policy_ratio_interval.py:1978,2081-2374. Independently enumerate cuts using r=S'
sqrt(scipy.stats.ncx2.ppf(1−alpha,1,(D/S')²)) for positive noise. Check D/S' in {0,.1,1,10,1000,100000} at
alpha=.05 with absolute and relative tolerances 1e−11. At 1e8 the quantile can fail, check the one-tail limit
instead. At z=2,D=.3,S'=.2 get .6380315302368. Test zero noise, alpha>.5 and fallback. Mirror a fixed empty
small12 fixture by replacing observed Y with 1−Y, leaving missing values and splits fixed. Require risk 1−x and
[1−high,1−low] for both arms to 1e−11. Mutate tail sign, S² subtraction, repeated credit, moved slope, raw
versus targeted surface, zero-weight mask and signed fold pooling. Require nonzero witnesses. Test poles, raw
zero, blocked ties, mixed and single responses, both constants, row reversal with weights ×37, cluster .03−.02
squared=.0001 versus .0013 independent, one unit across folds, replicate groups, strata, failed solves, §2a
cases, zero and nonzero tilt, log variance scaling by 1/x², tests, covariance, bands, serialization and
contrast parity.

## 5. Frozen confirmation after build review

One Google study, 88,000 fits, n=2,000, nominal 95%. No SE calibration or learner gate. Use
tests/studies/mar_hidden.py:63-175 at the pin for generation, truths and fits. Order j=0..6 as follows. The
first five gate treated risk, the last two report widths.

| j | law | fitting | draws |
|---|---|---|---:|
|0|small12|in sample|16000|
|1|small8|in sample|16000|
|2|small12|in sample, id Z=floor(row/4) from zero|16000|
|3|small12|five stacked folds|16000|
|4|small8|five stacked folds|16000|
|5|moderate, cell 9|in sample|4000|
|6|poor, cell 10|in sample|4000|

Draw independent binary W,A with probabilities p=.012 or .008 and .5. Draw R then Y independently given W,A
with probabilities (.02,.9) if A=W=1, (.9,.05) elsewhere. Hide Y at R=0. Group independent rows without
copying. b=.05, u=.05+.85p, o=(b+u)/2. For smooth laws use :113-132 and quadrature :63-75. Use logistic C=1e6,
max_iter=500, pairwise interactions for outcome and response only on binary W, simultaneous=False,
random_state=71, n_folds=5, cross_fit only j=3,4. Request ey0,ey1,ey_obs,ate,rr,or,par,paf. Record in order
b,u,u−b,u/b,u(1−b)/(b(1−u)),b/o,o−b,1−b/o using native outputs and ratio("ey0","ey_obs",kind="rr"). On j=0
replay treated risk without free as paired control. On j=5,6 replay both risks without free for widths. Reuse the
same solves, points, guards and reader, disabling only free. No separate control fits or keys.

Use numpy.random.default_rng([root,j+1,i,441,2]), zero-based i in cell order, root 441725681 declared, 441725683 smoke (16
per cell). Audit collisions including zero padding before declaration. Freeze
tests/studies/evidence/shards.py:91-157,171-299 Plan with losses "account", one Task per (j,i), label x441,
cell as decimal j, seed root and full key in request coordinates, Output per child including replays (736,000
declared children). Assign shard 1+(floor(i/100) mod 8), smoke 1+(i mod 8). Use Plan.keys and Plan.checkpoints, run
:751 and sealed merge :595. Test resume, attempts against kills, exact keys, missing children, duplicate and
wrong merges. Keep shared runner integrity guards. Use report-only smoke with assertions on schema and replay.
For each child use Output("x441",str(j),i,arm) with arm ey0,ey1,ate,rr,or,natural,par,paf then old_ey1
for j=0 or old_ey0,old_ey1 for j=5,6. Require one read per declared child, including losses.

From draw one, retain every missing interval as a row with withheld=1, missing limits, covered=0 and reason.
Continue without replacement or retry for withholding. Keep any reference limits and would_cover separately.
Count fit failures against every child. Use reading.py:195-279 read on untouched rows and failures via
read_merged before summaries. Check status, reason, indicators and attempts before coercion, reading.coverage
:78 with sentinel "zero", finite ordered shown limits, positive SE and inclusive truth. Require exact census.
For each gate let H,W,L count shown hits, withheld and failed. Require H+shown misses+W+L=16000. Use
delivered_floor H>=14809 for D and worst_upper H+W+L<14809 for the paired control, using requested counts even
for losses. Missing results oppose either gate. Other outputs use report. Reject invalid records. Publish
counts by reason even on red. No interim verdict. Diagnose every red, no extra draws, changed margins or
conservative exception. Repair defects under fresh declaration.

Report H/requested with exact two-sided 99% limits, misses each side, bias, SE/spread, empty,
homogeneous and mixed focal subsets, caution subsets, and coverage by name for **natural-course ratio b/o and
RR u/b**, including grouped and both small8 cells. Publish median and 95th percentile of paired risk width
ratios (new length / old length, linear quantiles) on both smooth laws among jointly shown pairs with
positive old width, reporting exclusions by reason. Focal means W=A=1 in binary cells only.

power.py uses the .92 exact lower-limit gate. With rates (.95567,.955,.946,.965,.966) from the screen and
review, control .896, summed binomial failure probabilities are below 8.13e−28 including the dependent control.
Even all five at .946 give <4.07e−27. Using 280/300 for small8 instead gives joint power >=.99995. These are
design assumptions. smoke.txt gives 7.44 CPU-hours using small12 for small8 and stacked extrap timing for
stacked fits. Reserve 15 including checks. No external matching implementation known.

count.txt flags 43 primary and 400 broader property rows in 14/253 registrations. Under
docs/development/method-benchmarking.md:680-718 retain historical readings. X426 cells 0–4,8–15 can move 26
risk outputs. Cell 14 risk was descriptive, production floors cannot lose hits, controls 5–7 bypass the scan.
Disable free on future cell 15 replay. X428 and X433 score only PAR/PAF, zero of 34 and 14 directly changed. Keep
X424. No invalidated verdict identified. Exact movements need absent fit data. Record affected studies in
tests/canonical/recorded-before.md and their evidence pages.

## 6. Plots and assessment

No new public kind, key or option. Exercise existing plot matrix, capability sweep, bootstrap marks, validation
and refutation refits with revised limits.

## 7. Docs

In docs/technical-reference/inference.md:449-520 name Armstrong and Kolesár (2018), “Optimal Inference in a
Class of Regression Models”, Econometrica, cv_α(t), for the radius only. Attribution from the review. The paper was
unavailable here. Verify published locator and DOI before citation. State the two-empty-level limit from §2 and
absence of conditional guarantees. In policy-ratio-interval.md:8-33 publish moderate treated-risk median 1.02
and 95th percentile 1.23 from the screen. Link the study from evidence.md and
method-evidence/validation-grid.md. No X441 roadmap entry at pin.

## 8. Order

Rule cleared. Build after X426/X428/X433. Reconcile X385 pair restoration and X396 policy credit. X413
thin_data / poor_overlap uses _pre_mar_std_error before pooling and on refresh. Test joined paths, then
independent build and design review before registration.

## 9. Open question

Extend to ratios now? Keep D for levels only. The other seven small12 outputs covered 94.17–95.67%. Require all five gates and the
paired control before shipping.
