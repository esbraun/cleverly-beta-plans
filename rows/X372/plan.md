# X372 Check the default hazard walk across coefficient codings
Rev 1, 2027-01-01

Pending Google check in runner-brief-projection.md decides one rerun in §5.

## 0. Sources read
Library 30b943026fc284e62460c41dbef16d36a088a5e0. Below H means
src/cleverly/longitudinal/hazard.py and E means src/cleverly/longitudinal/estimator.py.
Other library source paths start at src/cleverly. Plans d036b844b7305aac48c214282ae3ff09081fd017.
Read scope and both evidence scripts, guide/early-challenge.md, science.md,
cautions.md §§2,4,5, studies.md sizing, design and red cells, step-prompts.md §1.
CLAUDE.md:34-45, docs/architecture-invariants.md:10-49, docs/roadmap.md:229-245,368-385
require independent witnesses. docs/development/contributing.md:152-161 and
testing-strategy.md:140-151 govern checks. docs/technical-reference/longitudinal-tmle.md:2042-2116
gives the existing equation and limitation. No outside paper used. The new argument is below.

## 1. Scope
Low severity, real false convergence. Only LTMLE hazard one_step with msm and relative
stopping. No option, refusal, label, interval or nuisance policy added. Point Newton's
inner exits and the declared rules stay outside this change.
Run probes/check.py and ordinary.py with the library source and root on PYTHONPATH.
At 120 rows the interaction moves from .216964 to .005755 under W+1. The latter
stops at zero without ConvergenceWarning. Both have DataWarning, experimental,
few_deciding_units_plugin, no interval and only diagnostic SE (.905 vs .902).
At 300 rows, ordinary two-visit data with binary modifier, uniform weights, automatic
floor and step .02, 3/12 pairs stop at different steps. All converge. Largest move
4.01e-9 SE. First pair .8009734, 95% interval [-.11310,1.71505], experimental,
no warning. These are designed checks, not prevalence or coverage estimates.

## 2. Theory and exact rule
For each cause solve E sum_c h phi (Psi_c - m_beta)=0 over plan and horizon cells.
Psi is conditional cumulative incidence averaged over the plan. Keep consistency,
sequential exchangeability, positivity, independent sampling units, fixed dimension,
regular nuisance rates and invertible projection derivative M. The curve remains
M^-1 w sum_c h phi (D1_c + Psi_c - m_beta), M the weighted mean of sum h m' phi phi',
D1 the hazard residual part. Keep existing variance corrections. Remainder is hazard
error times inverse mechanism error summed over nodes plus projection curvature.
No regression on an estimated index, hence no linear-index remainder. No coverage claim.

At each current state let x be the row per person, node and residual cause of
MSMTargets.covariate (H:4668-4776), including risk masks and projection weights.
Sum over these rows with mass w_i/n. Then s=sum mass x residual, G=sum mass x x',
L=max sqrt(x'G+ x) over positive mass, B=L sqrt(s'G+ s). Use the existing
block QR, scaled SVD and retained directions (H:5050-5080, fluctuation/_basis.py:43-65,85-103).
In exact arithmetic s is in range G. For any direction a,
|a's| <= sqrt(a'Ga) sqrt(s'G+s). Each |a'x| <= L sqrt(a'Ga), hence
a'Ga <= L sqrt(a'Ga) sum mass |a'x|. Cancel for positive norm. Null directions
score zero. Expanding the absolute sum before cell and cause cancellation only
increases it, giving the coded scale or less (H:3249-3359,3400-3459,4572-4591,5153-5165).
Thus B suffices for every recoding, including mixing causes by the triangle inequality.
It can be conservative. Floating rank truncation limits this argument to retained
directions. Keep the raw screen too. No promise of equal paths or identical estimates.

Keep raw trace R=max abs(score)/max(scale,1e-300) and the default metric exactly.
For relative MSM only, on initial and accepted states with finite R <= tol compute B
at that state with flattened score in existing order. Stop successfully iff R and B
are finite and both <= tol, including equality. Use tol itself, no RULE_TOL cap.
With nonfinite R or B or a QR/SVD LinAlgError stop unsuccessfully, with numerical
ConvergenceWarning when warn is true. Zero retained rank follows the existing empty
norm (B=0), still requiring R. Keep all proposal, loss, step, norm, cap and tie rules.
Recompute both tests at the reported state after best restoration, even on zero steps
or budget exhaustion. Always use the existing failure classifier H:4094-4111 on failure.
If only B fails, report “coefficient score bound {B:.3g} exceeds {tol:g} although
the coded relative score is {R:.3g}”. Keep warning category, advice and stack level.
No altered inference decision beyond existing downstream reads of the new fit.

## 2a. Early challenge
1. Before the remaining design, probes/oracle.py compared exact projection by independent
Newton with saturated hazards and additive starts under identical safeguards
(tests/unit/test_hazard_msm.py:40-54,121-142,151-196,225-248). Need errors below
1e-8 from .2536 and .3095. Saturated errors 1.11e-15 and 6.883e-15 at zero steps.
BASE errors 3.048e-12 and 4.901e-13. Guard errors 1.335e-12 and 4.901e-13.
This preserves accuracy. The gain sought is rejection of false success.
2. Routes and checks, with test IDs in §4.
- Covered T1-T3. E:11824-12004,12043,13888-13968 runs each split. E:5052-5072
  enters H:6389-6477 once per joint walk including trims, paths, pooled hazards,
  observation weights, clusters, competing causes, held or empty cells and short stops.
- Covered T3. E:13008-13091 refits, E:12449,12635 bootstrap and replicate paths
  where admitted, E:16704-16774 replay from stored hazards. Preserve existing refusals
  including cross-fitted replicate refit E:8866-8901.
- Covered T3. Result, cell and coefficient verdicts E:3845-3847,
  longitudinal/sequential.py:1461, longitudinal/msm.py:582-585. Saved copies
  estimators/serialize.py:322-347 and contrasts E:2991-3051 consume the fit without
  retargeting. No migration. Validation/summary T4.
- Untouched H:5753 and longitudinal/hazard_backward.py:986 without combination,
  per-horizon H:4117, declared H:5089-5133. Existing refusals for MSM with
  MTP H:284, separable E:5029-5032, iterative, isotonic and node bounds
  (technical reference:2058-2061). SurvivalCTMLE excludes msm (longitudinal/collaborative.py:2569).
3. Hardest inputs from guard.py, attack.py and count.py. The in-memory prototype puts
the screened statistic in the trace for inspection only, on finite relative cases.
- Rare shift now .214568 at 537 steps vs .216964 at 20000, both warn and withhold
  as dictated by the existing one-value rule. Gap .00265 diagnostic SE. The
  identity ridge H:4985-4990 still depends on coding. Do not replace it in this fix.
- Ordinary pair 0 goes from 30/28 to 31/31, gap 2.3e-12 SE. Across 24 fits 9
  change step count, no lost intervals. Scaling W by .01 gives 80.09734037 at
  29 steps. Reversal gives .80097340354. A tighter test cannot ensure equal steps.
- Twenty nodes, tol=.001, loss_nodes first fresh sample goes 0 to 29 steps,
  max change .543 plug-in SE. All nine loose-tolerance pairs converge without a
  status change. Gate risk remains open.
4. Stop without shipping if the hidden equation still passes, exact-law tolerance
fails, ordinary intervals disappear, or the change needs a new inferential argument.

## 3. Code
Move H:5050-5080 bodies to private module functions taking combination instead of self.
Keep _TermRule._whitened and _statistic as delegating methods for declared callers and
mutation tests. No extra metric construction. In walk_curve H:5229-5358 share one
private verdict helper between met and final classification. Skip QR while raw fails.
Retain raw score, scale, trace, relative_score, thresholds and rule_ratio semantics.
Add trailing HazardFit field coding_bound: float | None = None at H:1677-1709,
set only to final B when evaluated (infinity on numerical failure). Update docstrings.
In longitudinal/_summary.py:1287-1317 append the largest evaluated bound if present.
Keep validation/longitudinal.py:1294-1329 raw per term and joint convergence.
E:7660-7682 passes that verdict to existing score conditions. X413 mapping.md:35
and plan.md:108 own not_solved for unsolved scores. Preserve current labels and
warnings until that integration. No new reason or floor. X385 plan.md:178,210
owns constant outcomes and X396 plan.md:211 downstream contrast cautions.
Reconcile against branch work ed1d27b30, 58e9202d2 and 1e0aa8e17 at integration.

## 4. Tests
- T1 Extend tests/unit/test_projection_basis_longitudinal.py:181-226 with check.py
  settings, internal max_steps=0 then 2. Require shifted raw pass, bound failure,
  warning and failed verdict, then positive progress. Removing the guard must fail.
  Compare B to dense SVD of stacked sqrt(mass) x on well-conditioned fixtures.
  Mutate weight mask, use initial instead of current G, test equality, zero rank,
  nonfinite and best restoration. Keep declared mutation controls.
- T2 Run oracle cases, complex-step and weighted witnesses in test_hazard_msm.py:225-358,
  test_hazard_multinode.py, ordinary shifted pairs, two causes, rescaling and reversal.
  Check ordinary intervals and coefficients within 1e-6 SE, no step equality required.
- T3 Repeat attack.py cases including ten zero weights, 40 clusters, three folds twice
  (28 and 30 steps), all-zero outcome, g lower bound .6, reverse refit and roundtrip
  (31 steps), contrast -.155028. Add pooled, trim, empty path, fitted-bound replay,
  admitted bootstrap and replicate refit checks against direct walks.
- T4 Assert failure in score rows and summary even with small raw score, correct
  bound and warning category. Verify no new fields populated on direct or declared walks.

## 5. Studies
probes/count.py scans tests/studies and registry imports and reads committed CSVs.
Of 253 registrations four have exposed families. Counts are primary/property summary
rows in scope, upper bounds including shared controls, never counts of changed draws.
- hazard-msm 12/68 and hazard-multinode 4/4 stand. tests/studies/canonical_hazard_msm.py:84,254-263
  and canonical_hazard_multinode.py:86-101,551-565 use 1e-10. On regular designs
  the remaining local coefficient correction is M^-1 times a score of tolerance order.
  No evidence of a verdict-sized effect or target red cell.
- projection-thin-cells 6/28 stands, reporting. projection_thin_cells_law.py:393-417.
- working-model-few-events 6/30 provisional. working_model_few_events_law.py:352-370,432-464
  includes three loose cells. Run project.py on Google before settling this call.
  Three smoke bundles in 27.8 CPU seconds imply .62 CPU-hours for 240. Fresh paired
  keys replace registered keys by instruction. Project shifts onto gates.csv using
  working_model_few_events.py:464-534 at original sizes. Any failed projected gate
  triggers diagnosis and affected-cell rerun at original size after review, no
  weakening or extra draws. Otherwise stands. No projected result licenses a claim.
The design-width MSM is untimed and outcome-floor MSM separate from its hazard arms
(_design_width_longitudinal_law.py:521-540,647, outcome_floor_targeting_law.py:403,596,693).
Absent replicates.parquet and property-replicates parquet files including five thin
parts prevent draw counts. No registered seeds used. No unconditional rerun.
Apply docs/development/method-benchmarking.md:680-717. This repairs enforcement of
the existing relative tolerance. Same default choice, metric, tolerance and inference
formula, existing registered evidence, no new calibration claim or study.

## 6. Plots and assessment
No new result class, method, target, engine, estimand, support key, KINDS or matrix entry.
Plots and assessment use existing results and refits. Values can move. No operation
changes eligibility or input type. T3/T4 check the changed inputs.

## 7. Docs
Update docs/technical-reference/longitudinal-tmle.md:2055-2116 including the
bit-identity and coding caveats. Describe the bound, raw trace and remaining metric
sensitivity. For standing studies add Recorded before to tests/canonical/recorded-before.md
and corresponding docs/technical-reference/method-evidence/{hazard-msm,hazard-multinode,
projection-thin-cells,working-model-few-events}.md with manifest pins. No X372 entry
in docs/roadmap.md at BASE. No label edits.

## 8. Order
Independent challenge before code. Resolve §5, test first, implement, reconcile overlaps,
run targeted tests, static, lint, types, docs impact and full-checkout CI. Independent
finished review before study regeneration. Check X413 propagation after merge.

## 9. Open questions
Keep the metric and point solver unchanged. The bound addresses false certification,
not ridge sensitivity. Accept small extra work on ordinary fits. Resolve only the loose
gate question by Google projection. Escalate any ordinary loss before proceeding.
