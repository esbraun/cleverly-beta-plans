# X429 Solve adaptive IPTW in small outcome units
Rev 1, 2027-01-01

## 0. Sources read

Library 948ca9026c303d566b3a8d54fbdd62de0bc185c8. I = src/cleverly/estimators/iptw.py,
T = its sibling tmle.py, G = targeting.py. M, N and S are mechanism.py,
iterative.py and _score.py in src/cleverly/fluctuation. Test paths below
are under tests/unit unless qualified. Plans 2f0915562.
I:755-768,1575-1709 give the estimator and loop. M:730-812 gives clipping.
N:1726-1762 tests gradient per total weight and also step size.
S:163-185 gives the outer denominator. docs/technical-reference/adaptive-iptw.md:63-108
lists keys and forms. X422/independent-plan-review.md:9-19 and
independent-review/inner_tolerance.py supply the scaling trial (2 residual
failures in 1,024 at ordinary scale). No external paper accessed or needed.
X396 plan absent at this pin. Use branch code for that intersection.

## 1. Scope

S3. Preserve numbers and intervals where available, statuses, thresholds,
warnings on genuine caps, options and refusals. No new refusal text.
In probes/check.py, 20 paired samples of 600 per mechanism, BASE caps
0/0/6/20/0 times at 1/.01/.002/.0001/1e6 for both declared and learned g.
Each cap emits ConvergenceWarning (I:1867-1880). All ATE labels experimental.
At .0001 draw zero gives .00009785141417 with interval
[.00006702962685,.0001282976225] if declared, .00009792796516 without
interval if learned. Largest back-scaled ATE drift 1.46e-8. These are
conditional frequencies, not a prevalence estimate. No change of origin,
nuisance fit, public stopping rule, common solver or X422 text.

## 2. Rule and theory

At I:1667-1686 call a private _iptw_tilt(indicator,g,h,weights,scale,*,bounds)
in I every entered round for every key. For each stratum let
d = scale / np.mean(weights), using this round's existing scale vector.
Set d = np.where(d > 0, d, 1.). Call solve_bounded_mechanism exactly
as now with h / d in place of h. Use its bounded propensity and failure.
Set epsilon = np.asarray(fluctuation.epsilon, dtype=float) / d immediately.
Return (fluctuation.propensity, epsilon, fluctuation.failure).
Use epsilon for steps.append, the fold slab with each original fold h,
and X413's raw_tilt with original g and h before assigning g. No second
division, no fold-specific scaling. Never expose the inner score or SE.
Leave I:1687-1692 unchanged. Refit and recompute raw h, score, scale and
trace before testing again. Preserve the 1e-300 floor and zero-column
behavior. No claim beyond finite representable ratios and coefficients.

For positive total mass write E_w for the weighted average. J is the key
indicator, Y its target, q its reduced regression, h=q/g times block
indicators. d_j=E_w|h_j| on active columns. Dividing h by d and solving
for b=d*epsilon preserves every linear predictor, hence likelihood, clipping
and roots. A zero scale means zero on positive mass. The normalized gradient
per mass equals the signed outer ratio above its floor at fixed h. The
bounded score uses a row mean with mean-one fit weights. Newton can also
exit on a small step. Only the recomputed outer test decides success.
This argument needs neither a unique coefficient nor learner equivariance.

Under consistency, exchangeability, positivity and applicable missing-at-random
conditions, write p=P(J=1|W), m=E[Y|J=1,W] under the target law P.
The mean is Pm, with sums for stochastic policies and subtraction for ATE.
For F=q+J(Y-q)/g, the targeted estimate E_w[JY/g] equals E_w F plus
E_w[h(J-g)] summed over blocks. One-step uses initial E_w F.
Conditioning gives PF-Pm=P[(p-g)(m-q)/g]. For q0=E[m|p] within block,
subtract P[(p-g)(m-q0)/p]. The difference is
P[(p-g)^2(m-q0)/(gp)+(p-g)(q0-q)/g], quadratic/product under bounded
residuals and positivity by Cauchy-Schwarz. The linear term vanishes
under H1 (m=q0) or H2 (g a function of p) by conditioning. Known p
permits the latter construction, subject to existing fold regularity.
With negligible drift, score and empirical replacement at root-n scale,
the remaining empirical term has curve F(p,q0)-Pm by subtraction,
weighted by normalized mass and summed by independent cluster as applicable.
Fixed tolerance alone proves no such rate. Retain I:1128-1165 including
estimated_mechanism_plugin, estimated weights and closed-form exceptions.

## 2a. Early challenge

1. On the declared true p, probes/oracle.py independently brackets the
true frozen scalar score root with the same clipping, refits and round cap.
At .0001 need 20 recoveries. Oracle and normalized solve both get 20,
worst ATE gap to oracle falls from 6.863e-8 to 3.563e-13 oracle SE.
At 1 and 1e6 normalized gaps stay below 3.56e-13. No population accuracy
claim. probes/norm.py clears all 200 check fits.

2. I:1472-1567,1713-1865 has one _solve_key call. Cover arms, strata,
weights, clusters and ATE with attack.py. Reversal and full refit
(T:4467) agree within 1e-14 in original units. Removing 30 zero rows
gives .94225449. Three folds by three repeats give .98251317, all
cached retargets match (T:10003,10111), and serialization preserves psi.
All Y=2 and one zero arm retain constant_arm_cell_plugin. One round
still caps. Test regime, stochastic, natural and composite keys with
test_adaptive_iptw_regimes.py:75,149,223,407,754 and
test_adaptive_iptw_composite.py:76,162. Derived contrasts and domain
guards unchanged (I:1882-1954,2044). Both forms run targeting, only
targeted values read final g. Complete ey_obs alone bypasses. Empty
training support stays refused where checked (I:885,1231,
test_adaptive_iptw_untrainable.py:61). Refit-based assessments and
truncation sweeps inherit the loop. Stored results never rerun it.

3. Three attacks from probes/attack.py, n=600.
- h=1e-100, g=.45, every third row follows. BASE returns epsilon zero
  at relative .11667. Repair gives -4.92476485e99, g*=1/3, score 7.41e-17.
- Three h=1, rest 1e-16. Relative residual 1.953e-10 becomes 1.041e-16.
  A column supported only at weight zero gives step zero.
- All follow, upper .9. Residual .1 and bounds_pinned remain on both.
  Separately 12 vs 588, declared .025, yields .48010802 across units
  with sparse_arm_plugin. Bounds [.35,.65] with compatible declared p
  give 1.07209588 in seven rounds.

4. Stop without merging on false convergence, changed interval eligibility
on ordinary inputs, lost recoveries, or a fold replay mismatch after
holding original-unit steps fixed. Return such a tradeoff to the owner.

## 3. Code

Only I changes in production. Preserve I:830-884,2231-2378 record units.
T:7102-7109 scales continuous outcomes, I:1087-1090 uses identity.
probes/callers.py at .0001,1,1e6 finds identical call counts and stable
first max |h| at G:1181 IPSI (2,.137354), 1956 reduced (44,.030563),
2039 projection basis (1,5.55827), 3392 missing treatment drift
(10,.101060), 3468 observation (20,.068609). Back-scaled first values
move under 4e-15. Last inner relative residuals at 1956 and 3468
are about 5.44e-8 and 3.40e-9 across units. No claim all solves converge.
None reaches the edit. Leave armwise and multinomial siblings alone.

## 4. Tests

At X415 448c5bcc1 test_estimator_invariances.py:828-889,1071-1075,1141
add separate scale-only pairs for ordinary, ctmle_ordered, iptw and atmle
at 1e-4. Pass factor into pair and compare, default 4. Use ch="scale",
no shift, divide all returned components by factor, retain warning,
assignment, status, tag and allowance checks and existing Y exclusions.
Keep IPTW tol=1e-12 and 1000 rounds here. Export that file as battery.py
on PYTHONPATH for battery_run.py. All four scale comparisons pass,
max discrepancies 1.33e-15,7.78e-16,0,2.23e-16 rounded up. BASE fails
only IPTW's warning check. No rescaling binary events or clock codes.

In test_adaptive_iptw_exact.py alongside :220 add check draw zero at
1,.0001,1e6, default rounds, both mechanisms. Require tolerance, no cap,
same status, restored psi, available SE and limits within 1e-8 absolute.
For the three fixed directions above test the actual production call
with a spy capturing normalized columns. Check the exact constant root
logit(1/3)-logit(.45) divided by h and replay each nonzero original
step against clipped propensities (rtol 1e-9, atol 1e-12). Mutate away
division on input and output separately. Check zero and live blocks
together, unequal positive weights plus zeros, and max_iter=1 warning.
Keep test_adaptive_iptw_exact.py:802 raw solver pins. At
test_adaptive_iptw_foldwise.py:250-263 patch _iptw_tilt instead. Save its returned
physical epsilon. On replay use apply_mechanism_tilt on original g,h
with that fixed epsilon and bounds, returning the replay propensity,
fixed epsilon and original failure. Keep truncation spies at
test_adaptive_iptw_truncation.py:434-449,529-540 paired in solver units.
Run these modules, repeats, status, refute, regimes, composite, refusal
and untrainable tests, then the battery and recorded-before checks.

## 5. Studies

probes/count.py uses committed tables and X422's registry counter
(tests/studies/evidence/registry.py:1198-1201). Library summary,
properties, equivalence and agreement counts respectively are

- adaptive_iptw 3/123/0/0
- adaptive_iptw_pairing 94/0/94/94
- adaptive_iptw_regime_missing_crossfit 3/6/0/0
- adaptive_iptw_repeats 3/29/0/0

All four can move. Excluding explicit one_step and untargeted names
leaves 78/103,130/158,69/94,69/94 candidates, not observed changes.
Diagnostics can reach more. Missing replicates.parquet and
property-replicates.parquet throughout and repeats/sizing-replicates.parquet
prevent individual movement counts. No registered draws.

At scale 1 across 20 known fits maximum BASE shift in BASE SE units
is 3.541e-13 ATE, 7.962e-15 SE, 3.844e-13 endpoints. Studies read
unrounded values and can see stops. Shared tol 1e-8, cap 100
(tests/studies/canonical_adaptive_iptw.py:80-86). Main properties
show up to one nonconvergence per cell, ungated per adaptive_iptw_properties.py:49
in that directory. Other two property tables show zero. Pairing
rejects targeted caps (canonical_adaptive_iptw_pairing.py:1024).
Only reference failures listed, 1 allowed 10. Among 57 gated targeted
agreement rows minimum q99 slack is 9.78027e-5 (agreement.csv:61).
No evidence of a gate reversal. The ordinary probe is not a bound.
The flexible bias reds (method-evidence/red-cells.md:1147-1149) concern
another problem. Under docs/development/method-benchmarking.md:680-715
all stand, neither fix nor invalidation. No new formula, default, pairing
or threshold. No new study, comparator, sizing, red rule or Google job.
Registered budget 0 CPU-h. Timed final attack smoke 27.751 CPU-s (.00771 h).

## 6. Plots and assessment

All operations retain existing eligibility, fields and interpretation.
Readers may display updated values, steps and stops. No new class,
method, engine, target, support key, KINDS or result matrix entry.

## 7. Docs

In docs/technical-reference/adaptive-iptw.md:85-98 explain internal
scaling and original epsilon units. Leave X422 alone. Add Recorded before
rows with current manifest hashes in tests/canonical/recorded-before.md
and notes in docs/technical-reference/method-evidence/adaptive-iptw.md
and its -pairing, -regime-missing-crossfit and -repeats siblings.
No X429 entry in docs/roadmap.md to remove.

## 8. Order

Independent challenge first. Land tests against X415, then I, then
notes and checks. Preserve X385 constant checks (2f0ed822f I:2037),
X396 policy variance (b825d47a0 I:2075,2424) and X413 raw tilt
(be5b42774 I:1671,2103). Test raw tilt before clipping and unchanged
one-step handling. X413/mapping.md:34-35,51 owns fit_setting/limits_bind,
not_solved for unsolved scores and thin_data/few_rows. No label work.
Repeat challenge for rule changes and independently review the build.

## 9. Open questions

Scale all rounds? Yes, to avoid a unit-dependent switch. Tighten inner
tolerance for custom outer rules? No. Preserve their behavior and
report genuine misses. No owner decision needed on the evidence here.
