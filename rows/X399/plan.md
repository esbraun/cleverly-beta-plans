# X399 Restore tilted attributable intervals
Rev 1, 2027-01-01

## 0. Sources read
Library ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Source anchors below omit src/cleverly/.
Plans c0033762af8be4a051284bddd2967cfa9b2ed17f, X399 scope and log, early-challenge,
science, studies, cautions and step-prompts §1. CLAUDE.md:24 and docs/architecture-invariants.md:33
give compatibility and evidence rules. docs/technical-reference/validation-methods.md:4254
describes the existing two reaches. The linked X352 scripts and reviews were outside the sparse
checkout. Their coverage claims are unverified here and no decision uses them.

## 1. Scope
S3. Restore the SE and interval of an otherwise eligible nonzero missingness tilt of binary
PAR and PAF. Include directed shifts. Change no estimate, licence, warning, option or refusal.
No extension to clustered or replicate variance, other contrasts or diagnostic spreads.
In 100 fits per law at n=500, W prevalence .25, treatment .4 independent, response .9 and
risk .15 except W=A=1 with risk .95 and response .8/.2/.1, any withholding at ±2 affected
0/1/18 fits respectively (probes/frequency.py). At .2 the first fit printed .065457 and
.267822 at +2, few_responders, missing SE and limits, summary explanation and OutcomeTailWarning.
These are design frequencies, not a population prevalence estimate.

## 2. Rule and derivation
For fixed finite arm shift t put h(u)=expit(logit(u)+t), M(u,p)=pu+(1-p)h(u).
Q is responder risk and p response chance given arm and W. Assume this missing-outcome
mean h(Q), consistency, exchangeability for the reference intervention, positivity, iid
units, fixed weights with finite second moments, regular fits and nonzero natural risk.
Use the fit's population measure. B=E M_ref, O=E M_A, PAR=O-B, PAF=1-B/O.
With k=M_Q and response D, R=Dk(Y-Q)/p+(Q-h(Q))(D-p).
Curves are M_ref-B+I(A=ref)R/g_ref and M_A-O+R, evaluated at their respective solves,
scaled by normalized weights. Combine with slopes (b,c)=(-1,1) or (-1/O,B/O²).
See sensitivity/_tilt_targeting.py:1,310,383,777. Differentiating Q and p gives the
two residuals and differentiating the outer mean gives the centered first term.

For each conditional block write dQ=Q0-Q, dp=p0-p. Expected fitted residual is
k p0 dQ/p + M_p dp. Subtracting M0-M leaves k dp dQ/p minus the Taylor remainder
(integral of (1-s) times the Hessian along the segment applied twice to (dQ,dp),
s from 0 to 1). For the arm add (g0/g-1) times that expected residual before subtraction.
Thus bounded derivatives and denominators give quadratic Q error and products with p
and g errors, plus quadratic ratio error. No estimated-index linear remainder. Require
these terms o_p(n^-1/2), negligible solve error and empirical process control or valid
cross-fitting. No added robustness or finite-sample coverage theorem.

Use inference/_hidden.py:519-573 unchanged. Specifically, for each arm a and row let
u=b I(a=ref), G=fitted treatment chance, L=bounded joint chance, P=arm solve response,
k=arm solve derivative, H=w|u+cG|. Restrict to H>0. Count only observed followers of a.
Order descending by each existing key at lines 549-557, keeping whole ties per :222-251.
Use both endpoints for the first two orders, only zeros for -prediction and ones for
+prediction. Empty prefixes qualify in every order. Mixed prefixes never qualify.
With m responders all v, q=1-(alpha/2)^(1/m) solves (1-q)^m=alpha/2 for a common
opposite risk. Empty gives q=1. This inversion motivates the reach, without simultaneous
or conditional guarantees for fitted cuts. For a qualifying prefix compute
- S=q sum Hk
- E=sum H[Pq+(1-P)expit(logit(q)+(1-2v)t)], taking the endpoint limit for empty.
The second follows by subtracting M(0,P) from M(q,P) or M(1-q,P) from M(1,P).
It measures movement from the observed endpoint. Starting at fitted Q would spend part
of q on an already fitted value or move beyond the risk range. Keep the fitted slope too.
Take T=max of all S and E within arm, zero if none. With Wt=sum w and z=reference_quantile(alpha),
add across arms the positive parts of (T/Wt/z)² minus sum over observed followers of
[w k (u(Y-Qarm)/L+c(Y-Qnatural)/P)/Wt]². Match :545-548 exactly, including credit
outside the prefix. This is the second return, not the sum of two supplements.
PAF keeps its delta slopes. Only the tilted mean movement is exact.

The addition cannot decrease the old bound. For fixed positive overlap, bounded weights
and interior risks, a fixed finite partition with mixed responses eventually contributes
zero. More generally, with uniform response and treatment positivity, bounded slopes,
bounded weights and Wt proportional to n, any prefix with m responders and mass O(m+log n)
has E and S of order O(log n), since q<=-log(alpha/2)/m and h(q)<=exp(|t|)q.
Then the supplement is o(1/n). State that mass condition explicitly for this argument.
Do not assume fitted ordering independent of outcomes or claim general calibration.

## 2a. Early challenge
1. probes/oracle.py before the plan, conditional on two successes with true subgroup risk
.18 and response .01 (probability .0324 given two responses). PAR/PAF truths .054122/.425749.
Slope lower limits .074043/.474284 need drops .019921/.048535. Replacing the two-response
exact q by true opposite risk .82, preserving cuts and credit, gives .051015/.428820.
The ratio still misses. True nonlinear population movements are .038578/.133695.
The proposed q=.841886 gives .047394/.420439 and both cover. A feasibility witness only.
2. Covered by probes/attack.py and §4 tests. In sample, pooled folds, repeats, refit,
save/load, zero weights, reversed rows and fixed weight units. Fold evaluation refused
at estimators/tmle.py:7670 with “The cross-fitted estimator requires cv_evaluation=False.”
Keep X53 and fold targeting guard :7658. Cluster and replicate bypass :777 of tilt targeting,
design/t references bypass inference/results.py:1133. Ineligible, one-value whole-arm
statuses and non-TMLE routes keep sensitivity/missingness.py:671 and
sensitivity/_tilt_targeting.py:409. Unconverged solves retain warning at missingness.py:975.
Other ratios, policy contrasts, MAR and saved original estimates untouched.
3. Hardest inputs (supplement SDs include an empty reference arm in the synthetic checks).
- No responders, shift 2, Q=.99, P=.01, G=.4, slope .042234 becomes .288620.
- Two successes with fitted Q=.5 give .113588 to .221596, same final as Q=.99.
  Mixed 1/0 gives .204085 from empty reference only. The mixed arm gets zero.
- Three pooled folds repeated three times on the witness give PAF .572679, SE .089239,
  limits [.385660,.748712] after reload and refit. Cluster IDs in groups of four instead
  bypass the supplement, SE .046018. No clustered rescue claimed.
4. Stop for any changed point, loss of an available interval, failed independent arithmetic,
or confirmed unresolved coverage defect. If ratio propagation fails, retain BASE pending
owner decision on PAR alone. No second threshold.

## 3. Code
In inference/results.py:1149 select the second return iff natural.tilt is not None as
_PolicyInterval.bound. Keep the tuple for controls. Delete withhold_tilt at _hidden.py:576.
Remove _PolicyInterval.exact and its mixture/map propagation (influence.py:2393-2440),
_split_withheld, _tilt_factor, _withheld_tilt and their field exclusion and median assignment
(:2855,2965-2982,4385,6433-34). Keep node subtraction once (:3050), split variance
(:2985), median and subsequent leverage (sensitivity/missingness.py:984), skew limits
(influence.py:3434-3469). No change to untilted attributable callers at estimators/tmle.py:13466
and estimators/iptw.py:2117 or pooled records at influence.py:2418.
Remove withheld plumbing in sensitivity/missingness.py:538,593-645,803,861-874,907-909.
Emit tilted SE and both limits directly and read every inferential nonzero key once.
Remove withheld argument and branch in sensitivity/_objects.py:420,491,521,537 and
summary header in sensitivity/_summaries.py:1558. Keep original, diagnostic, targeted
and targeted_descriptive decisions. No compatibility shim or edits to historical scorers.

## 4. Tests
Update tests/unit/test_policy_ratio_interval.py:300,507,645,942,1054 and
test_missingness_tilt_targeted.py:274. Compare both public ends to a direct calculation
using (odds times exp(t)) and the fitted skew reference. Pin the nonzero witness in §2a,
both signs by complementing, empty and mixed, q at alpha .1 and .05, directed (0,2),
t=0 and ±1e-7. Force failure for slope alone, reversed sign, missing mass omitted,
credit before cancellation, natural residual replaced by arm residual and double addition.
Keep test_natural_credit at :476. Compare split medians to manual medians of augmented
variances plus squared center deviations including even counts. Confirm cluster, replicate,
stamped df and original results identical, zero weights ignored and ties invariant under
reversal and weight scaling by 37. Refit and reload, compare sweep, frame and summary.
Test an unsolved draw still warns, and a whole constant arm retains its existing status.

## 5. Studies
probes/count.py reads committed summaries. policy_ratio_interval has 13 reads, 52000
intervals, 832 withheld in tilt_few. missingness_tilt_inference has three PAR reads,
25200 intervals, one withheld on later refit (docs/technical-reference/method-evidence/missingness-tilt.md:9).
Missing rows.parquet, replicates.parquet and property-replicates.parquet prevent individual
audits. Even old endpoints alone cannot reconstruct both reaches. No registered seeds drawn.
Under docs/development/method-benchmarking.md:680-712 both historical results stand.
The second study's property gates read ATE (tests/studies/missingness_tilt_properties.py:4).
First study ordinary one-draw PAR intervals only expand, so lower coverage and tail gates
cannot worsen. Its no-addition control stays fixed. PAF shift rows are descriptive.
The tilt_few shown-only claim is retired, not transferred. The old slope control would
become identical to production (tests/studies/policy_ratio_interval.py:489,771,830).
Repeating that instrument would test the wrong control. Replace this comparison under
fresh declaration below. Record both studies in tests/canonical/recorded-before.md.
No rerun to lift labels.

Register x399 for coverage only, no SE calibration claim. probes/study.py and
runner-brief-tilt.md specify Google execution after review. One n=2000, +2, 4000
per independent cell, W probabilities (.75,.25), A independent .4, (Q,p)=(.05,.9)
except treated W>0 (.22,.65 ordinary or .22,.01 few). Logistic interactions for Q,p,
main effect for g. Compute truth by enumeration. Gate both targets in both cells.
Independent few law slope-only PAR must fail the same coverage gate. Report its PAF.
Report multi separately, W (.5,.25,.25), two sparse strata, five pooled folds and
depth-three outcome tree. Publish lengths, misses by tail, event agreement and warnings.
No learner certification. No external comparator identified. Independent checks in §4.

Require >=3724/4000 hits (exact two-sided 99% lower limit >=.92), complete finite output
and exact key set. At .95 each passes with .99999993. At assumed .905 slope coverage
control power .999999997. Union bound >.9999997 for the five statistical gates under
those assumptions. No assumption of independence within fit. Time 5.534 CPU seconds
for ten per cell gives .615 CPU-hours. No study launched. Diagnose every red first,
including mixed responders and nonlinear PAF. Fix defects under fresh declaration.
No extra draws to turn a red green. No calibration exception. Report departures and
escalate unresolved misses below .90 without caution, including multi, before shipping.

## 6. Plots and assessment
No new classes, methods, engines, families, estimands, keys, KINDS or matrix entries.
Draw MissingnessTilt.plot (_objects.py:575) with finite restored endpoints. Test
tipping_gamma(use_ci=True) against a direct grid including the restored shift
(missingness.py:2046), retaining licence refusals. Point search :1668 unchanged.
Other plots, refutations, validation and sensitivity operations read unchanged original fits.

## 7. Docs
Update docs/api/sensitivity-validation.md:72, docs/user-guide/sensitivity.md:441,
docs/technical-reference/validation-methods.md:4254, policy-ratio-interval.md:20,76,91
and method-evidence/missingness-tilt.md:9 under that reference. Separate historical
withholding from current evidence. Explain mixed responders, ratio linearization,
assumptions and user responsibility for learner validation. Add study evidence and
registration links. No X399 entry in docs/roadmap.md. Keep X53.

## 8. Order
Independent challenge before code, then tests, build, independent review and declaration
review before Google. Recheck X385 constant-cell eligibility and X396 policy records on
integration. Their branches b3db01331 and b825d47a0 share inference code. Keep their
eligibility and credit rules. X413 at 1e0aa8e17 supplies counts. At its sensitivity
reader carry input thin_data/few_events and not_solved when present (X413 plan:251),
without new triggers. Preserve current licence logic. Start no label work.

## 9. Questions
Use endpoint or fitted start? Endpoint plus slope as above. Expand to mixed outcomes?
No, the inversion needs agreement. Treat PAF as fully nonlinear? No, show its residual
risk separately and require the coverage check before release.
