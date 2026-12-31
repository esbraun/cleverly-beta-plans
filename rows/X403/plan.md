# X403 — Show one split as a diagnostic
Rev 1, 2026-12-30

## 0. Sources read

Base tmle 65054849c4e3a314496f4161411c34eb5f405296. Code paths below start at
src/cleverly unless prefixed by docs or tests. All probes run from the workspace
root with tmle/src and tmle first on PYTHONPATH, bytecode disabled and one
numerical thread. The script paths below are relative to this row.

- scope.md, row.md and progress.md define the two questions and priority.
  plans guide/early-challenge.md questions 1–4 and guide/step-prompts.md §1
  govern review. guide/science.md governs extensions, inference and evidence.
  guide/studies.md, Red cells through Design rules, governs study decisions.
- CLAUDE.md:8–27, docs/architecture-invariants.md:33–53,363–369,589,
  docs/roadmap.md:228,367 and docs/development/contributing.md:152
  cover API breaks, evidence, status precedence, persistence and checks.
  docs/development/testing-strategy.md:140,315 and method-benchmarking.md:680
  distinguish a presentation change from a reason to regenerate evidence.
- tests/unit/test_few_folds.py:49–101,143–171,276–285 and
  docs/technical-reference/cv-tmle.md:1095–1118 give the seeded fixture,
  exceptions, retarget and measured endpoints. Three and four are policy
  interpolations. No outside theory or new coverage claim is needed.
- [X391 plan](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X391/plan.md), lines 17–28 and 81–86, and X384/scope.md (Finding and Questions)
  describe pending work. Neither is presumed implemented.

## 1. Scope and choice

**Yes.** Restrict the component accessors. Keep every ordinary report, its
supported labels, its intervals, all existing fit refusals and the four node
plot routes. Treat selecting a component as diagnostic use. It requires an
explicit extra access and is never how a tutorial obtains its reported CI.

probes/reproduce.py (data seed 3, fit seed 0, n=240) found 60/60 first-parameter
draws with intervals across TMLE, LTMLE, SDR and IPSI at K=2,3,4,5,10 and R=3.
All 12 solo fits at 2–4 refused, yet all 36 embedded draws gave intervals.
At two folds TMLE draw 0 shows 0.06324146, 95% CI [−0.06364581,0.18723808],
p=0.329664, experimental. The median is 0.04949619. At five folds it prints
0.060 with CI [−0.063,0.180], p=0.339150 on access, supported by T05.binary.
Only OutcomeTailWarning occurred on these repeated TMLE fits. The printout
never says one split. Keep S3. All 20 repeated fits expose the route, zero
headline results change, and the default R=1 has no repeated component
(estimators/tmle.py:2423, longitudinal/estimator.py:7934,13597,13942).
This is a configuration count. No user-frequency or coverage inference.

| Form | Decision |
| --- | --- |
| Interval plus explicit one-split experimental label and reason, no median row | At K=5 a separate retarget can supply an interval. At K=2 even a perfect label leaves .ci and .pvalue callable where a solo fit refuses. A draw can also lack the report's leverage correction (estimators/tmle.py:1706). No uniform warranted interval. |
| Point and descriptive spread | Choose this first feasible form. It costs selected draws their CI, test, evidence record and full estimate methods even above the floor. At 2–4 a blip node loses its standalone result API. Retain the measurements and the combined report. |
| Documentation only | Still prints the interval alone. Even the minimum of removing T05.binary would require code. Adding that correction alone leaves all 36 low-fold intervals. |

No new fit refusal, runtime warning, option, learner check or statistical status.
Do not refuse the point. No change to structural nested mean records, standalone
TMLE.retarget, the CV comparison report, interval arithmetic or fold eligibility.

## 2. Rule and statistical argument

1. Store the original tuple as `_repeats` on TMLEResult and LongitudinalResult,
   including subclasses. Use its **actual length**. With zero or one entry
   return it unchanged from `repeats`. With two or more, always return a tuple
   of diagnostic records in storage order, including even counts, copies,
   learned-rule means and exempt engines. Never branch on requested folds,
   row count, labels, convergence, learner, draw equality or evidence status.
2. Use frozen slotted records. In every diagnostic `estimates` map replace
   each stored value e by `SplitPoint(psi=float(e.psi), plugin_spread=e.plugin_std_error,
   context="one split")`. Make context fixed, visible in str and repr even
   on a detached point. Print the field name plugin_spread. Keep original keys, order,
   omissions, NaNs and None for absent mappings. No intersection with the
   report. Never evaluate ci, pvalue, a transform or a test to build a view.
   No support, row, evidence, components, status granting inference, interval
   (including plugin_interval), variance method, wald_test, summary or
   ParameterEstimate protocol. Absent attributes give ordinary AttributeError.
   The point is on its reported scale. Spread is the existing root variance
   diagnostic on its stored scale (inference/influence.py:3269,3665).
3. Point draw fields are context, estimates, nuisance, fluctuations, folds,
   seed, psi and `diagnostics`. Copy psi from the existing mapping. Replace
   inference with diagnostics keyed exactly as DrawInference, each a frozen
   record with fixed context "one split", source_status, spread, curve,
   uncorrected_spread copied from status, se, curve, shipped_se respectively.
   These are upstream diagnostics, never a permission for inference. Preserve
   missing entries and None. Do not substitute them for e.plugin_std_error.
   Fix context on both draw types to "one split".
   Longitudinal fields are context, estimates and the fields at
   longitudinal/estimator.py:2298–2311 except replay_recipe, replaced_support
   and replaced_components. No raw record link, generic delegation or estimator.
   Use fresh maps for points, psi and diagnostics. Keep existing nuisance,
   fitted learner, fit and fluctuation objects by reference. Keep the current
   numeric arrays once. No public changes to repeat_spread() or its scale,
   missing-name and nonfinite rules (inference/results.py:1963–2010).
4. Blip projections use one shared split (longitudinal/blip.py:1725–1738,2497).
   Keep NodeFits privately as `_node_fits`. Public node_fits is a lazy sequence
   with no slim attribute. For each rebuilt fit where learners/crossfit.py:1641
   few_folds(fit.folds) holds, return a frozen `NodeSplit` with fixed context
   "one split", folds, data, estimates projected by rule 2 and a private
   repr-excluded fit for plotting only. Expose no result methods, estimator,
   repeats, direct lookup of raw estimates or forwarding. For all other nodes
   return the rebuilt fit unchanged. Apply on integer, negative, iteration,
   slice (tuple), and node_fit(time or column) via the same indexing path.
   Keep the original bounds and name errors. Do not expose exempt engines
   through low-fold nodes. Keep top-level blip coefficients and tests intact.
5. Materialize repeated views on access without caching. Only internal records
   feed combinations, identity checks and replays. No edits to the records or
   their support propagation. Keep private fields out of repr. This is a public
   API boundary, with no secrecy guarantee against private access or pickle
   inspection. No legacy aliases, saved-object migration or old-format tests.

For unchanged data and seeds let D be the ordered raw draws and F the complete
report computation. The returned object keeps D and F(D), adding only read
functions P(D). Every downstream calculation still has the identical inputs in
the identical order. In particular the existing median combines inference-scale
values t by m=median(t) and variances by median(v_r+(t_r−m)²) before later
adjustments (inference/influence.py:5856–5880). One v_r lacks the other
displacements. No claim that it is always smaller. Changing only P leaves every
estimand, identification condition, estimating equation, influence curve and
remainder identical. The added statistical error is identically zero for every
nuisance, with no linear remainder. No new inference or external theorem.

## 2a. Early challenge

**1. Can it work?** Before route design, probes/oracle.py and view.py tested
the scalar boundary. In tests/unit/test_few_folds.py:49–59, conditional on A1=a,
L2=a+√2 Z for standard normal Z. Integrating expit(.4 L2+.3)−expit(.4 L2)
over Z and averaging a=0,1 gives true randomized ATE 0.067461901.
An oracle with that truth, membership and every split still has to obey the
solo gate. Required and attainable gain is six misattributed inference
interfaces removed with zero point loss, zero error change. The prototype
matched all six original points exactly and exposed none of the five checked
inference/label paths. At K=2 and 5 the medians were 0.04949619 and 0.06003364,
split SDs 0.00802636 and 0.00061931. At five, retarget gave the identical
first point and interval with T02.binary instead of T05.binary. At two it
refused. Raw median variances 0.00383789 and 0.00379347 differ from final
0.00391702 and 0.00386375. Reconstructing from visible splits would be wrong.
This tests projection and the information boundary, not future integrated code.

**2. Reachability.** probes/routes.py and routes.txt index possible readers,
including counts, tests and docs. Search also for constructor and replace
keywords, alias variables and getattr. Letters refer to §4.

| Route | Disposition |
| --- | --- |
| K=1, single fits including fold-targeted plus evaluated and design-capped exceptions | untouched A. Existing solo 2–4 refusal including permuted copies remains |
| K=2–5,10, supplied, frozen, repeated or coincident, weighted, clustered, even/odd | covered A,B. Invalid split plans and lone low-fold retargets refused upstream |
| Constant outcome, empty cells, unconverged and withheld draws | pre-fit error stays refused, returned names and omissions covered B |
| Median, mean over rules, projections, ratios, contrasts, bands and restricted means | covered C. Unsupported compositions retain existing refusals |
| Saved fits, ranking copies, bootstrap, refits, truncation and sliced refuter splits | covered C,D. Existing bootstrap incompatibilities untouched |
| Node fits, slim path, summaries, figures, assessments | covered E,F. Unrelated structural records untouched |

**3. Hardest inputs**, probes/edges.py.

- Loaded two-fold blip node 1. Accessor, slice and slim all gave 0.49051622,
  [0.36166864,0.61936380], p=8.56×10⁻¹⁴, experimental. Hiding one accessor fails.
- Two-fold three-draw paired levels. RR 1.09347331, contrast 0.04949619,
  covariance off-diagonal 0.0001303606. Clearing projected dictionaries,
  round-trip and frozen refit gave maximum absolute difference 0. A loaded
  LTMLE replay returned a frame at .01 and .05.
- Ten requested folds on three clusters yielded three and only one partition
  even with R=3, hence refusal. Twelve clusters at five folds gave split SD
  0.00311577. Sixty zero weights among 240 rows gave 0.00848989.

**4. Stop.** No change if baseline no longer reproduces. Return to the owner
if isolating the records changes a report, earns or loses ordinary support,
breaks a documented plot, needs new inference theory or cannot close a public
alias. No default suppression of ordinary results. Stop after two failed rules
or an unresolved blocker after the second challenge round.

## 3. Code and readers

- Put SplitPoint and its map constructor in inference/results.py beside
  repeat_spread:1963. Keep estimators/_nuisance.py:1212–1313 DrawInference
  and RepeatFit and longitudinal/estimator.py:2236–2314 LongitudinalRepeat as
  full internal types. Define PointSplit and LongitudinalSplit beside them.
  Add the properties at estimators/base.py:826 and longitudinal/estimator.py:2709.
  No new result family, estimator, engine, target, estimand, support key or
  public factory. Use local imports where needed to avoid import cycles.
- Rename the result field and constructor/replace keywords only, never the
  estimator option or config count. Use _repeats for all raw tuple reads in
  the two result classes and their fitting engines. Point creation, stamping,
  leverage and bands at estimators/tmle.py:1653–1669,1724–1738,5508–5519,
  5620–5647,5714–5718,6310. Preserve carry_support in inference/influence.py:1502.
  Keep _draws_of, projection status and ratio checks on full estimates
  (estimators/base.py:1178,1222,1526,1684). Preserve CTMLE's extra spreads
  (estimators/ctmle.py:2625), two-phase replacements and bands
  (estimators/two_phase.py:1706–1712,1910,2182), ranking copies
  (exposure_ranking.py:500–515) and field-based Riesz conversion
  (riesz/result.py:299). Keep the single-draw retarget gate at
  estimators/tmle.py:10028–10047. CVTargeting aggregates at :7002–7055
  stay combined. The first split's fold scalars stay descriptive.
- Longitudinal combination and _following_report at longitudinal/estimator.py:2355–2380,
  9538–9610,9663–9673, derived draws :2836–2851,3194, restricted copies
  :12033–12085 and bands :12640 keep all curves, original supports and statuses.
  Use _repeats also for recipe access :2781,3259, replay identity and all
  replays :16099,16179,16477–16580,16696–16802, assessment.py:2698,
  study.py:4453,9915–9939 family narrowing and replacements.
- Identity-sensitive sensitivity/omitted_variable.py:1080,1468,1536,2009,2500
  must take and compare the same private objects throughout. Use raw draws
  also for typed RepeatFit arguments in sensitivity/_outcome_moments.py:43,121.
  Nuisance-only readers need no estimates (sensitivity/_derived.py:53,
  validation/score.py:687, validation/longitudinal.py:990,1069,
  estimators/serialize.py:114). Preserve single-copy arrays, joblib state and
  version warnings at estimators/serialize.py:118,195,322,347.
- Keep the weak rebuild cache and panel-free storage private in
  longitudinal/blip.py:2416–2478. Add NodeSplit and a public sequence view
  there. Rename the field and construction at :1458,2546. Project at :2777,
  use _node_fits for internal reports :2883,2925,3023 and
  longitudinal/_blip_summary.py:156. Switch assessment.py:6489 and validation/
  _learner_assessment.py:800,987,1134, _learner_families.py:1559–1599,
  _weight_longitudinal.py:1299 and _weight_refusals.py:217 (getattr)
  to the private sequence. Keep slim reads slim.
- Migrate every full-record test or instrument to _repeats or _node_fits,
  including tests/diagnostics/x46_sizing/run.py:110,180. Retain public tests
  for actual public behavior. Use probes/routes.txt as the source inventory,
  checking replace calls separately. No dual reading or aliases.

## 4. Tests

A. Extend tests/unit/test_few_folds.py:91,143,276 with the reproduction grid.
Assert actual points and spreads, detached context and absence of an inference
interface including nested components, plugin intervals and DrawInference.
A deliberately returned raw estimate must fail. Retain T05 on the report and
T02 on the independent retarget. Test a supplied plan, sliced refit, in-sample,
design cap and the 4/5 transition. Run at the shipped floor.

B. Replay edges.py. Constant binary Y still raises DataError. R=2 SD 0.00025468.
Scaling continuous Y and declared bounds by 1000 moves SD 0.000903148 to
0.903148. Test an omitted name, nonfinite draw, zero ratio denominator,
one stored failure, empty node and nonconvergence. Preserve all upstream
errors, nonfinite spreads and status precedence. Inject a falsely supported
component and a finite spread under withholding. Neither authorizes inference.
Keep tests/unit/test_fold_targeted_support.py:360,446,470 checking internal
lowering and test the separate restricted surface.

C. Compare full results before/after access and save/load, including arrays,
statuses, labels, intervals, derived covariance, logged ratios, transformed
contrasts, bands, restricted means and both truncation grids. Exercise
tests/unit/test_longitudinal_repeats.py:421–444,751,818,900,
test_longitudinal_truncation_refit.py:1685, test_cde_projection.py:572,
test_clustered_leverage.py:692 and test_adaptive_iptw_repeats.py. Force
nonzero displacement and swap a noncentral curve to show the joint check
detects a wrong pairing. Test CausalStudy narrowing and learned-rule means.

D. Round-trip via dumps/loads and save/load, retained learners both ways,
all frozen seeds/folds, bounds replay and stored copies. Cover repeated CTMLE
stack failure, original spread and uncorrected spread, ranking reconstruction,
two-phase R=1, Riesz and a sensitivity calculation using draw 2. No tests of
old artifacts. Compare floating results with absolute and relative tolerances.

E. Extend tests/unit/test_blip_node_fits.py:139–191,242–255 and
test_blip_projection_record.py:148–198,227. Test all paths in rule 4,
including post-load, name, slice, negative index, iteration and slim bypass.
Check no eager panel retention, cache reuse, panel equality and unchanged
score, nuisance, support and truncation output. Exercise K=1,2,4,5.

F. Run §6 plots and tutorial callbacks. Keep existing plot and assessment
matrix coverage. Run affected tests locally, static tier, Ruff, mypy, docs
impact, prose and docs build, full fast suite in a complete checkout and
slow tutorial checks if changed. No wording or historical-name tests.

## 5. Studies

probes/studies.py joins tests/studies/evidence/registry.py:121,610 to manifests,
reader sources and committed CSV rows. probes/screen.csv gives every slug,
row count, direct identifier hits, sparse count and possible readers. Of 251
studies and 770,661 rows, zero explicit changed fields. 48 manifest matches
include structural-nested-mean-repeated with its own record. The other 47
possible consumers cover 27,208 rows. A dependency need not execute a reader.

probes/impact.py takes the recorded cell names of longitudinal-repeated-crossfit
and exercises tests/studies/evidence/properties.py:528 with fresh n=1000 smoke
fits, seeds 40310–40315, across law_d_ltmle, law_d_sdr, law_i, law_s, law_c,
law_m. Nine single_draw_reading, three single_draw increments and five
second_draw_control cells gave 0/17 changed rows on the private path and
17/17 writer failures on the point-only control. A positivity warning on SDR
does not change the comparison. Use private records in tests/studies/

- longitudinal_repeated_crossfit_properties.py:381,407,456,576–593 for
  first-draw calibration, displacement, increments and control estimates,
- evidence/simultaneous.py:471–478 for its diagnostic replacement and band,
  curve_levels_replay.py:508 for the trace, blip_projection.py:679,692 for
  the fitted steps and panel,
- _learned_rule_split_mean_law.py:162 and
  ctmle_oat_per_arm_parametric_crossfit_properties.py:172 and
  ctmle_oat_per_arm_parametric_extensions_properties.py:193 for raw spreads.

Keep repeated_crossfit_properties.py:184–194 on public folds and psi.
No recorded study numbers expected to move after migration, 0 reruns,
0 Recorded before entries. Classify all as presentation-only conditional on
that migration. No study licenses the diagnostic interface here. No claim
lift, red-cell fix or invalidation. Existing label rows remain on reports.
This is a source and committed-row screen with a targeted smoke. It fits no
declared-size gates or floor cells. All such cells remain unverified here.
Every study has sparse files (906 across the inventory), including
longitudinal-repeated-crossfit property-replicates.parquet and replicates.parquet.
No historical replicate comparison or claim that every runner runs. Before
merge exercise the migrated readers on a full checkout. Any moved statistic
requires diagnosis and reclassification under method-benchmarking.md:680.

First screen 55.328125 CPU s (0.01537 h), writer smoke 3.734375 s (0.00104 h),
edges 1.765625 s (0.00049 h), excluding interpreter startup and smoke imports.
The final scalar-view rerun took 2.984375 s for writer smoke and 1.484375 s
for edges. Each ran serially. No new study, comparator, law, ladder, pass probability,
power calculation or red-cell declaration applies. Budget 0 regeneration CPU-h,
zero shards under the 8 h, 4-core, 14 GB limit. Never relax a gate.

## 6. Plots and assessment

- plotting/_diagnostics.py:1105–1113,1252–1263 needs draw psi and the
  **combined** interval. Keep it on public data. Test actual point coordinates
  and the combined limits for both repeated cases in
  tests/unit/test_plotting_result_matrix.py:443,461. _overlap.py:377,
  _overlap_time.py:206,441, _weights.py:306 and _riesz.py:112,167 read
  propensity, fits or stages. Preserve those fields.
- At plotting/_core.py:2027 add a private unwrap for NodeSplit only.
  Apply before dispatch in _overlap.py:334, _weights.py:250 and
  _diagnostics.py:519,968. Retain API_REDIRECTION on the parent, dropping
  the assertion of LongitudinalResult in the alternative. Draw overlap,
  weights, calibration and learners on the node, keeping the existing GLM
  learner refusal and testing a learner library that draws.
- No other plot receives private access. Parent assessment, refutation,
  sensitivity and validation stay on their existing inputs. The node view
  is diagnostic only. Keep the parent refutation refusal IMPLEMENTATION_GAP
  X82 at assessment.py:829–846. Correct its invalid .refute redirect to
  “For a full node fit use result.node_fit(t).diagnostics.refute(...) to
  check regimen cells. A node with two to four folds provides plots only
  for assessment.” See longitudinal/estimator.py:3798 and assessment.py:4774.
  Update _summary/vocabulary.py:6230 to describe node diagnostics.
  No new fitted kind in KINDS or matrix. Views cannot be fit independently.
- docs/examples/interventions.ipynb:729 reads nuisance.propensity.
  cross-fitting.ipynb:1273 calls plotting.repeats and
  tests/unit/tutorial_semantics/cross_fitting.py:250–278 independently
  retargets nuisances and checks displacement. plots.ipynb:1445 describes
  the plot. No tutorial requires a public split CI. Preserve their workflows.

## 7. Documentation

Update result, draw, node, plot and Riesz docstrings at §3 and §6 anchors.
In docs update architecture-invariants.md:367 (private status precedence),
api/results-assessment.md:74, user-guide/methods-learners.md:1174 and
user-guide/longitudinal-estimators.md:477,677–725 with point access,
diagnostic spread, report inference and node boundaries. Keep the separate
structural example at :326. Update user-guide/plots.md:88 and
api/plotting.md:150 for node dispatch. Update technical-reference/
cv-tmle.md:247,804,1110, longitudinal-tmle.md:3537,3596,3627,
collaborative-tmle.md:1236, adaptive-iptw.md:247 and blip-projections.md:129,378.
Show a working point, repeat_spread() and combined interval. Explain why
retarget at eligible folds answers separately. No X403 entry was found in
docs/roadmap.md to remove. No new implementation gap or learner claim.

## 8. Order and dependencies

Independent challenge first. Resolve findings, repeat challenge on rule
changes. Implement private storage and migrate consumers together, then
expose views and plot adapters, update tests and docs in the same change.
Require independent finished-change review before handoff. No study launch.

X391 under review owns fold-evaluation withholding, including per-name
decisions in RepeatFit and DrawInference, unions and CVTargeting. Keep those
records whole and project last. A failing noncentral draw must still veto
combined inference where X391 requires it. Preserve its diagnostic fold
curve spread as such (the same plan, lines 84 and 147), never as an inferential SE.
Pass through missing diagnostic fields as None. X384 waits and owns the
variance of the median. Its inputs
are the complete private draws including hidden variance terms. No variance
formula is pinned against that change. Rebase and test the combined cases
against whichever rule lands first. Neither plan needs the other's public API.

## 9. Open questions and recommendations

- Should a split at five folds keep a supported label? No. Use a separate
  eligible fit or retarget for independent classification. The diagnostic
  remains the same type across K.
- Should every blip node lose full access? No. Restrict just the embedded
  below-floor fits. All four plot entry points remain usable.
- Are selected component intervals ordinary reports? Treat them as diagnostics
  per estimators/_nuisance.py:1286 and longitudinal/estimator.py:2256.
  If the owner counts them as ordinary, stop before build. In the observed
  grid the choice is 60 suppressed split intervals versus 60 explicitly
  relabelled ones, including 36 below the solo floor. Neither option transfers
  a median label. Leave all 20 combined reports intact.
