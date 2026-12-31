# X379 — Recover finite polynomial propensity fits
Rev 1, 2026-12-30

## 0. Sources read

Library anchors below are at `65054849c4e3a314496f4161411c34eb5f405296`. Relative source paths
start at `src/cleverly/`. Probes and their output live beside this plan in `probes/`.

- `learners/parametric.py:67-226,252-314,390-470` defines the diagnostics, weighted solve,
  probability interface, clipped polynomial and derivative. `estimators/ep.py:78,286,629`
  imports the same solver, including a fixed offset.
- `estimators/ctmle.py:2402-2442,4145-4219,4393-4484,6075-6161` records fits by arm and fold.
  `estimators/_oat_stack.py:341-370,443-496,563-626,640-734,852-902,980-1045` reconstructs
  probabilities and derivatives, solves the triangular system and checks its blocks and path.
- `docs/technical-reference/collaborative-tmle.md:1066-1156,1325-1369` gives the existing
  claim, assumptions, score system, remainder and limits. Only finite-dimensional identities
  below are needed. No external paper used or independently verified.
- `CLAUDE.md:20-76`, `docs/roadmap.md:228-244,367-383`,
  `docs/architecture-invariants.md:33-108`, `docs/development/contributing.md:130-164`,
  `docs/development/testing-strategy.md:140-156,315-332` and
  `docs/development/method-benchmarking.md:680-699` govern witnesses, parity and reruns.
  X379 is a plans row. No matching entry in this library roadmap.
- Plans `rows/X379/scope.md` and all opening probes, `rows/X388/plan.md:34-48`,
  `guide/early-challenge.md`, `guide/science.md`, `guide/studies.md:243-379` and
  `guide/step-prompts.md:75-141`. X388 motivates trying stable coordinates only after failure.

## 1. Scope

Recover the existing unpenalized fit of the exact `ParametricMechanism` class, including
the nominally singular −7 and −9, SD .1 cases. Preserve its declared degree, clipping,
raw coefficients and score. Carry the numerical coordinates through the existing interval.
No switch, penalty, feature selection, change to outcome fits, EP, targeting, support or bootstrap policy.

Keep S3. `reproduce.py` on seeds 0–199 per cell, 400 rows each, gave these refusal counts.

| centre, SD | Haswell | Sandybridge |
| --- | ---: | ---: |
| ordinary controls, centre 0 or SD 1, six cells | 0/1200 | 0/1200 |
| −4, .1 | 90 | 113 |
| −4, .3 | 0 | 5 |
| −7, .3 | 24 | 43 |
| −9, .3 | 41 | 75 |
| −7 and −9, .1 each | 200 each | 200 each |

These are paired stress frequencies. User prevalence is unknown. Today a direct failure
raises `DataError` suggesting separation, with no estimate, interval, label or warning.
`visible.py` saw nine such C-TMLE failures on Haswell. Ordinary seed 0 gave ATE .00549446
[.00247775, .00854699], `sparse_arm_plugin`, no warning. Successful parents can already
omit a candidate or draw. Their sensitivity matters even when the direct failure is visible.

Keep existing validation messages. For the new branches use `DataError` with prefix
`ParametricMechanism: ` and these exact suffixes in the order specified below.

1. `nonfinite polynomial design or total weight.`
2. `complete or quasi-complete separation on positive-weight rows. No finite maximum exists.`
3. `singular polynomial design. Too few distinct positive-weight logits for this degree.`
4. `the centered polynomial fit is numerically unresolved. Check the spread and weights.`
5. `the fitted polynomial cannot be represented accurately on the original coefficient scale.`

## 2. Theory and exact rule

**What is estimated.** Write v = logit(clip(q)), z = (1,v,…,v^d) and p = expit(zγ).
The nuisance maximizes the weighted Bernoulli log likelihood, with fractional y allowed.
Its score is Σw z′(y−p)/Σw and negative derivative Σw p(1−p) z′z/Σw.
For positive spread s, B = (1,u,…,u^d), u = (v−m)/s, is zT for triangular
T with diagonal s^(−j), j=0,…,d. Thus γ=Tb, the same logits and likelihood,
score T′U and information T′IT. A full rank design makes the loss strictly convex at
finite coefficients. Near-parallel raw columns can fail a numerical rank test despite this.

**Admission.** Only on `type(self) is ParametricMechanism`. Preserve design, target, weight,
length, range and positive-total validation before numerical recovery. Reject nonfinite
design or total with 1. Use the already clipped float64 v column. On w>0 sort distinct
v by exact equality. A knot is pure 0 or 1 only if every y there equals that endpoint.
All other knots are mixed, including any interior response. Compute

- L = number of mixed knots plus one per consecutive pair in the ordered list of pure
  knots for which the parity of the intervening mixed count differs from the indicator
  that the pure labels differ.
- If there is a pure knot and L ≤ d, raise 2. Otherwise if the knot count ≤ d, raise 3.
  Check before accepting even a raw success. No epsilon on labels, weights or ties.

Proof. A direction of recession has a polynomial value ≥0 at ones, ≤0 at zeros and
zero at interior targets, with at least one strict inequality for improvement. Mixed
knots force roots. Any additional pure zeros can be made strict by adding an arbitrarily
small polynomial interpolating zero at mixed roots and the desired sign at pure roots.
There are at most d distinct roots of the nonzero direction, so this fits the degree and
preserves every strict sign. Between strict pure signs the total root multiplicity must
have their change parity. Put simple roots at all mixed knots, add one interior root per
parity mismatch and choose the global sign. This attains L, including exterior mixed knots.
Such a direction improves the likelihood forever. Conversely an unbounded sequence of
bounded loss has a converging subsequence of unit directions. A wrong strict sign or
nonzero interior direction would make one positive-weight loss diverge. Full rank rules
out zero on every knot. Thus absence of separation with full rank guarantees a finite
unique minimizer. Vandermonde rank follows since a degree d polynomial with more than d
distinct roots vanishes identically.

**Solve.** Use float64 throughout. Retain the original call at `learners/parametric.py:277`
with all rows and the original weights and order. Return the original arrays and diagnostics
on success. After validation, only its numerical `DataError` (singular or exhausted) or
`np.linalg.LinAlgError` enters one retry. No matching on error text. No retry on configuration
or data errors, or on a failed downstream stack.

1. Restrict to positive rows, same order. t=w/max(w), m=`np.average(v,weights=t)`,
   s=√`np.average((v-m)**2,weights=t)`. Require all t and s positive. Build B with
   `column_stack([u**j for j in range(d+1)])`. Call unchanged `logistic_newton(B,y,t,
   label="ParametricMechanism")` from zero, no offset. Its weighted RMS scaling gives
   unit length in the normalized measure, with the existing inclusive information
   floor 1e−12, 100 iterations, 50 halvings and strict relative step tolerance 1e−12.
2. Check the returned b independently. Set η=Bb, p=expit(η), S=B divided columnwise
   by √average(B²,axis=0,weights=t), H=S′diag(t p(1−p))S/Σt and r=S′(t(y−p))/Σt.
   Require positive RMS, `_reciprocal_condition(H) >= 1e-12` and
   max |S solve(H,r)| ≤ 1e−8. This is the full next correction in training log odds,
   guarding against tiny halved steps. Newton already refines the nonlinear residual.
   No extra accepted update or projection helper. Fail any check, nonfinite intermediate,
   overflow, invalid operation, zero division, solve error or retry DataError with 4.
   Allow underflow subject to those checks. Do not leak numerical warnings.
3. Compose `Polynomial(b)(Polynomial([-m/s,1/s])).coef` with numpy.polynomial and
   right-pad with zeros to d+1. Reject arithmetic failure, nonfinite coefficients or
   evaluations, or max |zγ−η| > 1e−8 on positive training rows with 5. Both 1e−8 checks
   are numerical tolerances in log odds. A perturbation of that size changes expit by
   at most 2.5e−9 since its derivative is at most 1/4. The correction is a diagnostic,
   not an a priori error bound. Require a finite raw score norm using z, t and p.
4. Store raw γ as `coef_` and diagnostics `coef`, the infinity norm of that raw score
   in both places, and the retry iterations, convergence and equilibrated condition.
   Store (m,s,tuple(b)) as the retry record. Predict on every row with B at stored m,s
   and b, including held-out and zero-weight rows. Never recenter at prediction.
   For nonfinite retry prediction design or logit raise 4. Preserve `predict_proba`.
   Publish fitted attributes together only on success. A successful raw refit clears
   retry state by replacing diagnostics. Preserve existing failed-refit semantics.

**Interval.** In each recovered arm j and fold k only, use b as that block of θ,
B in every score and prediction, and derivative columns 0 then
`j*u**(j-1)/s` for powers j=1,…,d inside the original strict clip, zero outside and
at equality. Freeze m,s throughout the stack. Use the original raw basis and coefficients
for every other block. Keep fold training and held-out masks, mass, fluctuation, clipping,
1e−12 diagonal condition and 1e−10 targeted-gap checks, arm failures and propagation.

For the per-arm mean ψ, the existing causal assumptions and positivity still identify
E Q₀(a,W). The stack estimates E Q*; equality to the causal target retains the conditions
in `collaborative-tmle.md:1141-1156`. With D block diagonal (T on rescued γ, identity
elsewhere), θ=Dθ̃ and Ũ=D′U. The Jacobian becomes D′AD. Hence −(D′AD)⁻¹D′U =
−D⁻¹A⁻¹U, identical in every ψ row, including its generated-design contribution.
This identity holds separately for each realized sample. It requires no derivative of
a data-chosen coordinate system. Contrasts retain their existing transformations.
The bias identity E[(1−g₀/G̃)(Q*−Q₀)] is unchanged. A misspecified mechanism can
leave a term linear in outcome error. The existing fixed-dimensional stack includes
that derivative. No new reduced-index argument, interval regime or H1/H2 claim.
All other withholding rules remain in force.

## 2a. Early challenge

**1. Can it work?** Yes. Before designing the stack, `oracle.py` required recovery of
55/80 Haswell and 57/80 Sandybridge sample fits (20 seeds each at −4/.1, −7/.3,
−7/.1, −9/.1). Known centre and scale with identical Newton safeguards and estimated
coordinates both recovered all. Against a separate QR score root initialized at true
log odds the maximum probability errors were ≤2.28e−15 and ≤2.34e−15 respectively.
Planting fractional means with coefficients (.2,1,−.17,.03) in known coordinates gave
≤2.23e−16 for both. Truth here refers to the finite sample optimum for fractional
responses. The noisy sample need not equal its generating probability.

`small.py` finds a final relative step 1.83e−10 and score 6.74e−14 at −4/.1 seed 0.
`score.py` accepts after exhaustion if every RMS-scaled score component is within
64 machine eps times the weighted mean of |S_j| max(1,|S| |β|), retaining the rank
gate. On Haswell this fits all 800 intermediate draws within 1.90e−11 probability of
centered fits, but 0/400 narrow tails. At −9/.1 seed 0 the first rcond is 2.14e−13
and score .0545. Relaxing the stopping rule cannot help. A separated cut also reaches
score 5.55e−19. Keep separation independent of the score. `panel.py` recovers 555
and 636 refusals respectively, preserving all 1,845 and 1,764 raw successes.

**2. Routes.** Search `src/cleverly` and `tests/studies` for `ParametricMechanism`,
`logistic_newton`, `FoldCoefficients`, `stack_from_fit` and generic fit adapters.

| route | disposition and witness in §4 |
| --- | --- |
| bare, cloned or wrapped exact learner in any slot, including stratified fits | T1–T3 via `learners/_fitting.py:745-849`. Subclasses and other designs untouched |
| outcome, EP debias with offset, EP log-ratio final | untouched T2. Other same-named solvers stay separate |
| per-arm full, strata, observation factors, empty regions, constant observation indicator | T3 at `estimators/ctmle.py:6075-6157`. Skip empty test regions, refuse empty training, keep constant shortcut |
| weights, zero mass, one-value y, separated or unconverged solves | T1,T3. Existing zero-total refusal. Interior constant on full rank can fit. Endpoint constant separates |
| clustered OAT | still refused before stack, `estimators/ctmle.py:2191`, T3. Other grouped wrappers retain groups |
| folds, repeats, arm contrasts, multi-arm, retarget, saved draw lookup | T4,T5. Every fit decides locally. Reading saved coefficients never triggers a solve |
| ensembles, bootstrap, validation refits, deletion and other resampled fits | T6 through the same clone boundary. Keep existing dropping and failure rules |
| targeting failure, unsupported composition, missing stack or singular block | untouched T5, including `stack_failure_plugin`, DataWarning and contrast propagation |

**3. Hardest inputs.**

- Tail, Haswell seed 0 at −9/.1. `stack.py` shows learner-only rescue leaves .ci
  unavailable with DataWarning. Carrying coordinates gives ATE 2.845214e−6
  [2.094335e−6,3.605635e−6], `sparse_arm_plugin`. Five folds, two repeats rescue 20/20
  mechanisms and give 2.798013e−6 [1.984972e−6,3.618270e−6], `influence_curve`.
  At SD .001 the raw conversion loses 8.07e−6 log odds and 1.97e−6 probability
  (`binary.py`), so still refuse. At .1 the same seed loses only 1.01e−11 log odds.
- Ties and weights. At logits (−2,−1,0,1,2), labels 01010, d=3, L=4 and
  rcond .049605. Zero the last weight and L=3, separated. At (−2,−1,0,0,1,2)
  with 001011 the mixed centre forces a root, L=1, quasi-separated. `attack.py`
  and `score.py` check the rule against 972 linear programs over five knots.
- Successful parents, Haswell −4/.1 seed 2 (`attack.py`). Super Learner retains poly,
  first prediction .4875 → .50741021. TMLE ATE .18306422310551018 unchanged,
  failed bootstrap draws 4/10 → 0/10, percentile interval [.12600366,.23904366]
  → [.13352323,.23817205]. Among six stress seeds three already successful
  ensembles changed predictions and all three successful bootstraps changed intervals.
  `learners/super_learner.py:419-476,597` warns on dropped candidates and refits retained
  ones. `inference/bootstrap.py:21,177-211` counts failed draws. Preserve both policies.

**4. Stop.** No merge if a separated case is accepted, an unchanged ordinary solve
moves, a previously available ordinary result or supported interval disappears, a stack
fails the independent curve check, or either kernel still misses a finite scope case.
Return the paired witness for independent challenge. No tolerance tuning or label change
to pass it. A second failed rule or need for new theory goes to the owner.

## 3. Code

- `learners/parametric.py:67-93,252-298,390-470`. Add an optional immutable
  `retry` tuple to `ParametricFitDiagnostics` default None. Use private helpers for
  admission, retry and centered powers, and exact-class dispatch at the shared fit call.
  Leave `logistic_newton` and `ParametricOutcome` alone. Override mechanism prediction
  only for a retry record. Preserve the public raw design and derivative methods.
- `estimators/_oat_stack.py:640-734`. Add optional immutable `retry` grid to
  `FoldCoefficients`, None for all raw. Otherwise mirror mechanism arm-major and fold-minor
  shape with None entries for raw fits. Copy from each arm diagnostic by k and j, keeping
  raw `mechanism`. Validate dimensions, width, finite entries and positive s. Invalid
  records raise `StackRecordError` with `invalid polynomial retry record` on stack read.
- `estimators/_oat_stack.py:184-228,341-349,865-901`. Pass that optional grid into
  `FoldStackProblem`. Pack b for those gamma slices at stack reconstruction.
  In `_arm_state` use the raw basis column 1 and raw derivative column 1 as level and
  strict mask to build B and its derivative. Use the current θ slice for multiplication,
  including perturbed θ. All-raw calls keep their existing arithmetic. No new registry
  entry or saved-version handling. `estimators/serialize.py:131,322-347` saves the record.
- `probes/retry.py` is an in-memory numerical sketch. Its transient attributes, shortened
  messages, source substitution and partial validation are probe machinery only. Implement
  the typed fields, checks and failures specified above.

## 4. Tests

Use compact cases in existing unit modules. For natural stalls whose incidence varies,
also inject one first-call numerical failure on a well-conditioned sample. Check the
second call's actual design. Never require a specific raw failure count across kernels.

1. **T1** `tests/unit/test_parametric_learners.py:97-153`. Plant the §2a fractional
   cubic, weighted and unweighted. Assert probabilities to absolute 1e−10, the raw
   weighted score against independent multiplication, recorded condition and next step.
   Check the three separation examples above, all 0 and all 1, alternating labels,
   mixed fractional knots, clipped duplicate logits ±30 and ±40, degree 1,2,3,4,
   nonfinite and all-zero inputs. Flip a zero row to positive to change the verdict.
   Keep a nearly separated finite fractional failure distinct from separation
   (`attack.py` uses 1e−14 and 1−1e−14). Force a tiny halved step with large residual,
   a failed second solve and a corrupt conversion. Require 4,4,5 respectively.
2. **T2** Run `panel.py` and `curves.py` controls (including `n379b.py`) against the
   finished code on both kernels. For a raw success compare dtype, shape and bytes of
   coefficients, probabilities and every numeric diagnostic against the original call.
   Match EP and outcome coefficients, exceptions and offsets. Fit a clone after a rescue,
   pickle, then refit the same instance on ordinary data and check state replacement.
3. **T3** `attack.py`. Append zero-weight q=.99 to the −9 case, multiply weights by
   1e−80 and 1e80 (observed max probability change 0). Check held-out extrapolation
   with training m,s, underflow of positive normalized mass and no leakage across folds.
   Test empty and constant factor branches with a fit spy. Constant outcome .2 makes the
   generated design collinear. Check clustered OAT refusal and intact group splits in
   an ensemble. Scaling Y and bounds by 1000 changed back-scaled ATE by <3e−20.
4. **T4** Extend `tests/unit/test_oat_crossfit_stack.py:1-32` and
   `tests/unit/test_oat_repeated_stack.py:68-79`. Check in sample, 5 folds, 1 and 3
   repeats, mixed retry slices and a three-arm fit. In `curves.py` differentiate every
   mean equation with central step 1e−6 in stable coordinates and solve the full system
   independently. Re-express raw sibling polynomials at the known origin and spread
   for this check. Raw-coordinate differencing alone gave 2.8e−5 curve error at −4.
   Stable comparison gave ≤1.11e−8 there and ≤3.2e−13 at −7 and −9. Require max
   absolute curve difference <1e−7 on these seeds and fitted targeted gap ≤1e−10.
   Mutate the 1/s derivative, clip mask, training mask, fold index and sign of the
   generated-design block separately. Require nonzero differences exceeding tolerance
   on an interior, clipped and off-truth panel. Force every fit to retry on the ordinary
   reference law too and compare every arm curve, covariance and interval to 1e−8.
5. **T5** Save/load the weighted three-repeat result and reconstruct every draw, including
   raw and rescued siblings. `attack.py` reports ATE 3.067347e−6, identical CI and draw-0
   gap 0. Exercise malformed records, a moved retarget bound, missing diagnostics,
   one failed block and unconverged fluctuation. Check sibling arm, contrasts and
   warnings. `binary.py` at n=4000 rescued six of seven Haswell failures, one failed
   conversion. Seed 2 gives ATE .0004287471, RR 1.02515847 and OR 1.02560582.
   Check ratios from arm means, intervals and status. Keep seed 1,5,7 successes equal.
6. **T6** Reproduce §2a's parents and use `parents.py` as a forced-drop control.
   Compare matched retained draws by id, candidate risks, counts, warnings and intervals.
   Keep full-data refit errors visible, including a retained candidate failing its final
   fit. Exercise one assessment refit and one deletion with a spy on cloned learners.
   No changes to draw seeds, success thresholds, warnings or refit selection policy.

## 5. Studies

`registry_scan.py` reads `tests/studies/evidence/registry.py:610`, the 251 manifests,
their tests-side Python files and the relevant committed summary, performance and property
rows. Three studies reference the mechanism or stack. The three design-width studies
reference only the unchanged outcome (`tests/studies/_design_width_law.py:59,125`).
The Riesz hits call a different function (`tests/studies/riesz_regimen.py:209,240`).
The remaining 248 in total are off the changed path. No runner was skipped on that path.

| registered slug suffix after `ctmle-oat-per-arm-parametric` | primary rows × R | property rows | paired output rows per kernel | mechanism / outcome calls per side per kernel | both kernels CPU seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| none | 5 × 800 | 41 | 138 | 122 / 58 | 48.06 |
| `-crossfit` | 5 × 1200 | 32 | 111 | 338 / 304 | 22.08 |
| `-extensions` | 11 × 1600 | 73 | 252 | 304 / 150 plus 6 ShippedOutcome | 49.72 |

Every primary has its full count and every property row reports zero failed replicates.
The studies fit the mechanism directly, with no dropped candidate or bootstrap rerouting
(`tests/studies/canonical_ctmle_oat_per_arm_parametric.py:689-734,777-792`,
`canonical_ctmle_oat_per_arm_parametric_crossfit.py:643-674,720-735` and
`canonical_ctmle_oat_per_arm_parametric_extensions.py:918-954,1015-1031` in that directory).
A refused learner would cost a replication (`tests/studies/evidence/replication.py:1-24`).
No historical drop identified to restore. Both `replicates.parquet` and
`property-replicates.parquet` are sparse-absent in all three directories. Exact historical
movement is unverified, including whether any raw success would trip the new separation test.

`pairs.py` reads committed scenario and cell names and reruns declared ids 0,1,2
(`REPS=3`) on each side. `pairs-Haswell.txt` and `pairs-Sandybridge.txt` list every
group, size, solve count including quadrature, timings and unmatched cells (none).
All primary and property cells including bands, ladders, negative and derived controls
were exercised. Compare within kernel. No retry, zero changed studies out of three,
max absolute delta 0 on all returned numbers including estimates, SEs and interval fields
where present. Coefficient bytes, diagnostics and labels matched. No claim of rerunning
aggregate verdicts, historical bytes or every seed.

**All three stand.** No study fix, new claim or reason to doubt a gate. Add all three
manifest digests and reasons to `tests/canonical/recorded-before.md:10-20` and linked
**Recorded before** notes. Zero new or regenerated studies, zero study CPU-hours.
No calibration, power, comparator, joint pass calculation or sharding declaration is
needed for this numerical repair. Do not certify a nuisance. The comparison smoke took
119.86 CPU seconds (.0333 CPU-hour excluding imports, `totals.txt`). Budget .1 CPU-hour
for its repeat including startup, one serial shard, one thread, within 8 hours on
4 cores and 14 GB. Keep the two kernels sequential. Recheck before handoff. Investigate
any changed row by seed before proceeding. A projected invalid gate requires fresh
declaration at existing sizes and red-cell diagnosis under `guide/studies.md:243-305`.
Never move margins or trade controls for a pass.

## 6. Plots and assessment

No result class, fitted method, target family, estimand, engine, public option, support
key, KINDS entry, exemption or plot matrix row added. Every existing plot, refutation,
validation and sensitivity operation keeps its dispatch, input fields and support. They
read the same results and labels. Numbers can follow a rescued fit or refit. Test T5/T6
for stored and refitted paths. No operation reads a new user choice.

## 7. Docs

Update the module, fit and diagnostics docstrings and
`docs/technical-reference/nuisance-learners.md:242-248,451` with the weighted retry,
separation, conditional diagnostics and conversion limits. State that users choose
and validate nuisances, link that page's validation tools and explain the limits of
estimator labels. Update `docs/technical-reference/collaborative-tmle.md:1066,1350-1369`
with the coordinate identity, failure cases and effects on retained candidates and draws.
Under `docs/technical-reference/method-evidence/` update
`outcome-adaptive-per-arm-c-tmle-parametric.md` and its `-crossfit.md` and
`-extensions.md` siblings per §5. No library roadmap entry to remove.

## 8. Order and dependencies

1. Independent plan challenge before library edits. Check each major or blocker and
   repeat review if the rule changes. No dependency on X388 merging.
2. Build T1–T3 with the learner and T4–T6 with the stack in one change. Run the actual
   library against the numerical probes, replacing the in-memory prototype side.
   Use absolute repository roots for `src` then the library on PYTHONPATH, one numerical
   thread and fresh interpreters with `OPENBLAS_CORETYPE` Haswell and Sandybridge.
3. Repeat the paired screen, add standing records and docs. Run targeted parametric,
   OAT stack, repeated, support, EP and recorded-before tests, lint, format, mypy,
   static tier, docs impact and docs build. Use full checkout CI for artifact-dependent
   fast tests and request full-ci for platform sensitivity. Independent finished review
   before release. Keep any unresolved rule change for the owner.

## 9. Open questions and recommendations

- Recover numerical singularities? Yes, subject to both stable solve and representation
  checks. True rank loss and separation have different actionable messages.
- Accept parent movement? Yes, only downstream of a rescued component. Keeping an
  accidental failure would encode the processor in the selection or resampling policy.
- Share X388 code? No. Reuse the principle of equilibrated rank and residual checks.
  Logistic Newton already scales and iterates. A polynomial needs translation before
  taking powers and a fold-specific transformation in the derivative.

