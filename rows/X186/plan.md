# X186 Condition binary TMLE support on the logistic bound
Rev 2, 2026-12-21

## 0. Sources read

Library anchors below refer to `fbfcb13694e7ea7b97a41133b30e1a111b7b2ddd`. Source paths under
`src/cleverly/` and study paths under `tests/studies/` are abbreviated.

- Private `rows/X186/scope.md` and `external-review/external-follow-up-audit/probes/D/grid_fit.py:11-42`
  give EFA-002, the paired fit and independent control. The audited tree was `e42b72ba6b8a`.
  The coordinator reproduced the following on the planning base, n = 1000, two covariates,
  seed 712. Omitted and explicit 0.9995 gave ATE interval (0.04378624, 0.16498872).
  At 0.65 it was (0.04356685, 0.16517895). All three said supported, T01.binary,
  empty limits, with no warning in the summary. Changing only the propensity bounds to
  (0.35, 0.65) correctly gave experimental with a g_bounds reason.
- `_support_rows.py:80-128,337-377,3108-3109,9465-9473` and `support_cases.py:460` identify the
  ordinary row and its kinds. `canonical_tmle.py:47-64,239-260` and
  `canonical_properties.py:453-466` fit the binary case in sample at g_bounds (0.01, 0.99)
  and inherit the estimator's logistic default. The P1 bootstrap cell
  (`canonical_full_refit_bootstrap.py:91`, `full_refit_bootstrap_properties.py:280-297`)
  also inherits it. The t-band ordinary_binary cell (`band_t_reference.py:186`) uses
  `band_t_reference_properties.py:158-172` through `default_band_properties.py:121-127,197`
  to call the canonical binary fit. Distinguish the separate default-splitting fit at
  `band_t_reference.py:642-654`. No one of these cells varies the outcome clip.
- `canonical_ctmle_derivative.py:95-96,247-296,313-318,530-535` passes alpha=0.995
  in Python for the declared pair and the pipeline. The properties share this factory
  (`ctmle_derivative_properties.py:340-359`). All five `support_cases.py:1413-1431`
  cases use it. In contrast, the C09 lasso and learners cases at lines 2236-2249 use
  `canonical_ctmle_sequences.py:747-765,800-834,893-925`, whose Python constructors
  omit alpha. The comparator at line 426 and fixed replay witness
  (`tests/canonical/ctmle_sequence_witness/harness.py:43-44,235`) use 0.995.
  Neither licenses that bound for the Python sequence estimator. The separate
  `ctmle_sequence_properties.py:439-467` constructor also omits alpha.
- `CLAUDE.md`, `docs/roadmap.md:224-246,363-400`, `docs/architecture-invariants.md:53-91`,
  `docs/development/contributing.md:90-103`, `testing-strategy.md:216-232` and
  `method-benchmarking.md:625-640` govern claims, unchanged defaults and evidence reuse.
  Private guides `process.md:18-50`, `science.md:15-26,58-87` and `studies.md:246-267`
  govern review and scientific checks. This correction needs no new literature claim.

## 1. Scope

License point TMLE estimates only for measured effective logistic bounds. Keep every legal
fit and its inference status, estimates, curves, intervals and diagnostics. No new refusal.
For the audit case use the existing unmatched-key text
“No registered study covers this configuration. Nearest row: T01.binary (canonical-tmle),
differing on options (submodel_alpha).” Keep any applicable additional reasons. Show
experimental and the public keyword in the summary. Make no claim about coverage loss.

## 2. Theory

No estimand, identification condition, influence curve or inference rule changes.
For the audit ATE, under consistency, conditional exchangeability and positivity, average
Q1(W) − Q0(W), with Qa the arm-specific outcome mean. The curve adds
[A/g − (1−A)/(1−g)](Y−QA) to the centered contrast, g = P(A=1|W).
For arm a, taking the true expectation of the estimated regression plus its weighted
residual and subtracting the truth gives E[(1−g0a/ĝa)(Q̂a−Q0a)], where g0a is the true
arm probability. Difference the two arms. This is a product, with no reduced regression
on an estimated index and no new linear-remainder case. Existing variant restrictions
stay in force. Changing the clip can move both the initial offset and updated predictions.
Neither convergence nor an inactive clip on one sample establishes evidence for that
procedure. Neither direction of change inherits coverage by monotonicity.

## 3. Code and evidence boundary

1. `methods.py:776-780,961,1348,1831-1852,1894-1924` maps the shortcut and nested
   Targeting to estimator alpha, Inference.alpha to alpha_sig and g_bounds separately.
   `estimators/tmle.py:1810-1822,1914,1944,2253-2265,8197,9177-9194` stores the settings
   and records targeting_spec. `estimators/targeting.py:710-789` passes spec.alpha
   through ordinary and ruled solves. `fluctuation/iterative.py:237-244,707-738,864,1203`
   and `one_step.py:132,244` shrink observed and arm predictions, including carried fits.
   `utils/bounds.py:89-99` enforces [1−alpha, alpha].
2. Add a sparse numeric option to `_support.py:2165-2188,2270-2280,2387-2399` in point_key.
   On consuming paths, omission encodes the measured binary64 value 0.9995,
   independent of the runtime default. Otherwise record the actual effective
   `options["submodel_alpha"]`. On nonconsuming paths omit it unconditionally.
   Document this in `_support_rows.py:80-128`. Override `point_row(options=...)`
   with `{"submodel_alpha": 0.995}` on C10.in_sample, stacked, multi_arm,
   missing_outcome and clustered (2560-2605). Leave C09.lasso and C09.learners
   (2842-2851), ordinary rows and other measured default keys unchanged. No
   global list of acceptable values. Exact option agreement binds each value to
   its own row and kinds (`_support.py:1126-1153,3319-3368`). No new row, range,
   tolerance, rounding, sample-dependent exception or change to solver inputs.

   Normalize the accepted Real before comparison and before building the key.
   NumPy mixed equality can round the reference to float32 and `_option` at
   lines 1277-1283 converts that scalar to text. Widen float16/32 and convert
   float64 to Python float exactly. For wider floats compare integer ratios
   before narrowing. Keep a nonrepresentable value as an exact numeric key
   (e.g. Fraction from its integer ratio, also preserving rational inputs).
   Pass that numeric option through directly at line 2398 without changing
   serialization of unrelated options. Never infer equality from a lossy cast.
3. Use a shared effective-use predicate. Include logistic point TMLE for binary and scaled
   continuous outcomes, all treatment types and splits, pooled, folded, weighted,
   one-step and iterative variants, missingness, known g, designs, policies and tilts.
   C-TMLE and DR-TMLE use the same specification (`estimators/ctmle.py:3917,4354,4856`,
   `estimators/tmle.py:9522-9716`, `estimators/targeting.py:1883`). Keep the option for
   direct and analytic logistic Riesz (`riesz/engine.py:649-686`, `riesz/targeting.py:236-247`).
   The analytic twin at `_support.py:4720-4749` must retain it after dropping Riesz settings.
   Exclude AdaptiveIPTW (`estimators/iptw.py:182-186,1634`), which only tilts g.
   Ordinary linear returns before shrinkage. Check the separate learned rule input
   (`estimators/tmle.py:8011`, `interventions/learned.py:1060-1100`,
   `interventions/_rule_learners.py:401-418,556`, `estimators/ep.py:1305`).
   Where admitted, a live EP loss also reads the bound even if the outer update is linear.
   Frozen replay skips learning. Retargeting the same fit reuses regimes
   (tmle.py:8640), so retain the original learning exposure there. Leave standalone EP curve labels (`estimators/ep.py:856`),
   mediation, longitudinal and structural classifiers outside this point-row decision.
4. Exempt complete observed-law-only fits via `TMLE._fits_no_learner` at
   `estimators/tmle.py:2924-2950`. Do not exempt a joint fit or a missing-outcome
   natural-course solve. On retarget the actual branch at lines 8690-8733 also depends
   on `nuisance.fits_outcome`. Pass that fact as an optional internal keyword from
   lines 4986, 8480, 8514-8540 through `_support.py:5074,4673,2165` when the original
   nuisance is available. Use the actual observed-law test there, including when
   retargeting richer nuisances to ey_obs. Avoid reimplementing the composition list.
   Initial classification (line 4638), design reclassification (`estimators/two_phase.py:1840,2112`)
   and projection bands (`estimators/base.py:1934`) must agree with their solves.
5. Trace unmatched support through `_support.py:3386-3438,3506-3523,3560-3576,4832-4857`
   and `_summary/_estimates.py:160-194`. Preserve the bare keyword inside options.
   For otherwise tied nearest rows prefer the same engine when it exposes
   the bound mismatch. In particular an omitted C10 fit option differs from the
   explicit measured 0.995. A different engine with no option can hide that fact.
   Name submodel_alpha even for fit-only options across engines and analytic twins.
   If no nearest comparison exposes a known bound mismatch, state it separately
   against the relevant procedure. Do not invent a difference from a tied row
   with the same bound or change unrelated reasons. A rowless fit gets no row evidence.
   Keep independent g_bounds handling at lines 4018-4064, including the existing
   requirement for a matched row before making a row-specific truncation comparison.

## 4. Tests

- Add the public paired witness to the support tests. Use the probe law and logistic
  learners with C = infinity, ATE(reference=0), cross_fit=False, g_bounds=(.01,.99).
  Check omitted, explicit shortcut and nested .9995 give identical numbers, keys and
  supported row/evidence. Check .65 yields a changed interval well above rounding,
  a stored .65 and predictions outside [.35,.65] before clipping. Assert experimental,
  no matched row or licensing evidence, keyword in estimate reason and rendered summary.
  Compare the .65 numbers to a direct same-bound fit and keep the interval shown.
  Avoid golden last digits. Independently vary only g_bounds as in section 0 and only
  significance alpha. Neither may introduce a submodel reason.
- In `tests/unit/test_support_key.py:75,134` and `test_support_rows.py` test both sides
  of .9995 including adjacent floats and a nonbinding alternative. Mutate a covered
  key by adding .65 and require no match, then use a synthetic exact .65 row and show
  only that bound matches. Pin the measured value against both public and engine defaults.
  Exercise T01.continuous, T02.binary, T08, one-step, C, DR, analytic and direct Riesz,
  and check nearest-row text when the method changes. Exercise supported rows with the
  actual constructors as well as key mutations. Verify inherited derived, band and
  bootstrap decisions using support builders without resampling studies.
- For each of the five derivative constructors in section 0 require the exact
  0.995 key and its own row via the case tests (`test_support_rows.py:229-241`).
  Keep point and Wald, multi_arm derived, the in_sample stated limit and the
  clustered count and size rules. Rebuild each configuration omitting alpha and
  explicitly passing 0.9995. Both must be experimental without row evidence.
  Reverse tied row order and check the keyword with a row-only option. Exercise
  a public `CollaborativeTMLEMethod(strategy="derivative", ...)` fit through
  estimate and rendered summary for both bounds. Require both actual C09 cases
  at 0.9995 to match their own point-only rows with interval withheld. Reject
  0.995 for C09 and T01.binary. Check both immediate neighbors of 0.995 on C10.
- Construct through public shortcut, nested Targeting and engine alpha. At
  0.9995 (T01) and 0.995 (C10) require np.float64 of the measured value to
  match exactly. np.float32 gives 0.9994999766349792 and 0.9950000047683716
  respectively. Require numeric options equal to their widened Python floats
  and experimental status for both narrow and equivalently widened inputs.
  Test a distinct rational that rounds to each measured float and, where
  longdouble is wider, a longdouble neighbor with the same binary64 cast.
  Neither may match. Verify exact numeric identity independently of mixed equality.
- Test unchanged linear classification and arrays, observed-law-only T01/T02
  (`test_observed_law_natural_course.py:263-274`), an active joint or MAR counterpart,
  richer-nuisance retarget and a g sweep. Check the EP learning distinction where
  reachable, mechanism-only exclusion and default mapped rows. Check the saved and
  summary reasons through `test_summary_contract.py:623`. These controls catch missing,
  overbroad and miswired gates. No new derivative, sign, mask or counterfactual formula
  needs an oracle. Check unchanged defaults and targeted support citations and row tests.
  No threshold, tier or allow-list relaxation.

## 5. Studies

Zero CPU-hours. No new or rerun study, comparator, red cell, ladder, calibration or
power calculation. The correction removes an unsupported extrapolation. The five C10 row and fit keys gain the measured option. Verify all other
measured keys stay fixed and all study inputs, arrays, verdicts, support kinds,
limits and dispositions remain unchanged, including the historical C10 limit
(`_support_rows.py:2928-2930`, `evidence/support_dispositions.py:85-87`). Stop for design review before any study if
implementation reveals a result-determining change.

## 6. Plots and assessment

No estimator, result class, fitted method, engine, target family, estimand, public option,
KINDS entry, matrix exemption or capability change. The only new key values are the
numeric effective submodel_alpha values other than 0.9995 described in section 3. All plots, refutations,
validations and sensitivities retain their inputs and operations. Displays and refits
that expose support must carry the corrected label. Check retarget and band propagation.

## 7. Documentation

Update `docs/technical-reference/point-treatment-tmle.md:849-862` (split the combined
q_bounds entry), `docs/user-guide/settings.md:104`, `docs/user-guide/methods-learners.md:1243`
and `methods.py:840` to distinguish the measured logistic setting from interval level,
propensity truncation and linear targeting. Explain in `docs/technical-reference/collaborative-tmle.md:529-534` and
`method-evidence/ctmle-derivative.md:31,83` that engine alpha=0.995 corresponds
to public submodel_alpha=0.995 on derivative fits. Omission uses 0.9995 and
is experimental there. Distinguish C09 and the replay settings. Reconcile the
older 741/800 account with the current six passing truth rows (743/800 for the
Python declared pair, evidence page lines 60-83). Keep the historical stated
limit distinct from the current reading and leave generated evidence intact.
No X186 entry exists in `docs/roadmap.md`.
Read the documentation and docstring rules before editing. Reconcile docs-impact
findings against the final diff and justify any unchanged pages in the PR.

## 8. Order and dependencies

No prerequisite row. Review and remediate this plan before implementation. Pin the
failing witness, implement and check route controls, update docs, then review the branch
including every shared-test change. Run targeted pytest with --tb=short -rfE, Ruff,
mypy, prose, docs-impact with draft body and the warning-strict docs build. Leave the
full suite to CI. Open the library PR only when ready to merge, merge on green and
report to the coordinator. Keep the private tracker and handoff current via plans PRs.

## 9. Open questions

None. Require exact measured-cell agreement even for looser bounds. A successful fit
alone supplies no evidence for widening that claim.
