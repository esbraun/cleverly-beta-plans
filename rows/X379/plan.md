# X379 — Recover finite polynomial propensity fits
Rev 2, 2026-12-31. Cleared to build ([reading](independent-plan-review-repeat.md)). [Amendment checks](independent-plan-review-check.md).

## 0. Sources read

Checked at `810f4aebbc2b856677c9b838e4770b27380f66d1`, including X369 changes to support
and summary. Source paths start at `src/cleverly/`. Probes live in `probes/`.
`learners/parametric.py:67-226` defines diagnostics and Newton, shared with
`estimators/ep.py:78,286,629`. Per-arm records in `estimators/ctmle.py:4145-4241,4375-4486`
feed `estimators/_oat_stack.py:341-370,443-496,563-626,640-734,852-902,980-1045`.
The interval claims and assumptions are in
`docs/technical-reference/collaborative-tmle.md:1066-1156,1325-1369`.

## 1. Scope

Recover the existing unpenalized fit of the exact `ParametricMechanism` class, including
the nominally singular −7 and −9, SD .1 cases. Preserve its declared degree, clipping,
raw coefficients and score. Carry the numerical coordinates through the existing interval.
No switch, penalty, feature selection, change to outcome fits, EP, targeting, support or bootstrap policy.

Keep S3. A direct failure raises DataError suggesting separation and gives no estimate
or interval. The review observed 769/800 refusals (96%) at −4/.1, n=4000 with one
covariate and five folds. Its 12% at −2/0, n=1000 with three covariates did not
replicate exactly. Haswell gave 83/500 (16.6%) with five folds. At the actual ten-fold
default (`estimators/tmle.py:2420-2423`), the first 100 seeds gave 96 and 20 refusals
on Haswell, 100 and 32 on Sandybridge respectively. These rates describe those laws.

Recover numerical singularities subject to §2. Accept changes to otherwise successful
parents through retained candidates and bootstrap draws. Do not share code with X388.

Keep existing validation messages. For the new branches use `DataError` with prefix
`ParametricMechanism: ` and these exact suffixes in the order specified below.

1. `nonfinite polynomial design or total weight.`
2. `complete or quasi-complete separation on positive-weight rows. No finite maximum exists.`
3. `singular polynomial design. Too few distinct positive-weight logits for this degree.`
4. `the centered polynomial fit is numerically unresolved. Check the spread and weights.`
5. `the fitted polynomial is unresolved at the rounding scale of the input predictions.`

## 2. Theory and exact rule

**What is estimated.** Write v = logit(clip(q)), z = (1,v,…,v^d) and p = expit(zγ).
The nuisance maximizes the weighted Bernoulli log likelihood, with fractional y allowed.
Its score is Σw z′(y−p)/Σw and negative derivative Σw p(1−p) z′z/Σw.
For positive spread s, B = (1,u,…,u^d), u = (v−m)/s, is zT for triangular
T with diagonal s^(−j), j=0,…,d. Thus γ=Tb, the same logits and likelihood,
score T′U and information T′IT. A full rank design makes the loss strictly convex at
finite coefficients. Near-parallel raw columns can fail a numerical rank test despite this.

**Admission.** Only on `type(self) is ParametricMechanism`. Preserve design, target, weight,
range and positive-total validation before numerical recovery. After `_fit_weights` require
one flattened target per row (DataError, same prefix, `expected one target per row.`).
Reject nonfinite design or total with 1. Use the already clipped float64 v column. On w>0 sort distinct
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
3. Check input resolution on positive training rows only. For clipped q, dv/dq =
   1/[q(1−q)]. Relative input error ε gives a first-order logit error ε/(1−q) =
   ε(1+exp(v)). Budget another ε|v| for rounding v. Set ε = `np.finfo(float).eps`,
   ρ = ε max_i (|v_i|+1+exp(v_i)). Holding m,s,b fixed, dη/dv = P′(u)/s,
   P′(u) = Σ from j=1 to d of j b_j u^(j−1), summed in increasing order.
   Require **s > 16ρ** and **ρ max_i |P′(u_i)| / s ≤ 1e−8**, else 5.
   Use separate maxima, including clipped knots. A flat P can hide adjacent inputs.
   The factor 16 requires four bits of spread above the noise budget even then.
   The second limit matches the next-step tolerance in log odds. A logit change
   of 1e−8 changes probability by at most 2.5e−9 since expit′ ≤ 1/4. This is
   a first-order diagnostic at fixed coefficients, with no guarantee about refitting
   or extrapolation. Apply step 2 arithmetic failures throughout steps 3–4 as error 4.
   Compose `Polynomial(b)(Polynomial([-m/s,1/s])).coef` with numpy.polynomial,
   right-pad to d+1, require finite γ and finite z′[t(y−p)]/Σt. Never evaluate
   zγ for acceptance. Cancellation in the expansion can dwarf the fitted logit.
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
E Q₀(a,W). The stack estimates E Q*. Equality to the causal target retains the conditions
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

**1. Can it work?** `challenge.py` checks the 2,400-fit panel against a QR
Chebyshev score root using Levenberg–Marquardt. All 555 and 636 recoveries agree
within 1.67e−15 probability. All 1,845 and 1,764 raw successes match bytewise.
A looser stopping rule alone cannot fix −9/.1 seed 0 (initial rcond 2.14e−13)
or distinguish a separated cut with score 5.55e−19 (`score.py`).

**2. Routes.** Traced both concrete and generic callers.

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

- At −9/.1 seed 0 on Haswell, learner-only recovery loses the interval (`stack.py`).
  Stable stacking gives ATE 2.845214e−6 [2.094335e−6,3.605635e−6], `sparse_arm_plugin`.
  At SD .001 accept the stable fit despite raw losses of 8.07e−6 log odds.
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

**4. Stop.** No merge if a separated case is accepted, a raw success
moves, a previously available ordinary result or interval disappears, a stack
fails the independent curve check, or either kernel still misses a finite scope case.
Return the paired witness for independent challenge. No tolerance tuning or label change
to pass it. A second failed rule or need for new theory goes to the owner.

## 3. Code

- `learners/parametric.py:67-93,252-298,390-470`. Add an optional immutable
  `retry: tuple[float,float,tuple[float,...]] | None = None` at the end of
  `ParametricFitDiagnostics`. Use private helpers for
  admission, retry and centered powers, and exact-class dispatch at the shared fit call.
  Leave `logistic_newton` and `ParametricOutcome` alone. Override mechanism prediction
  only for a retry record. Preserve the public raw design and derivative methods.
- `estimators/_oat_stack.py:640-734`. Add optional immutable `retry` grid to
  `FoldCoefficients`, None for all raw. Otherwise mirror mechanism arm-major and fold-minor
  shape with None entries for raw fits. Copy `getattr(arm_entry,"retry",None)`, keeping
  raw `mechanism`. Validate dimensions, width, finite entries and positive s. Invalid
  records raise `StackRecordError` with `invalid polynomial retry record` on stack read.
- `estimators/_oat_stack.py:184-228,341-349,865-901`. Pass that optional grid into
  `FoldStackProblem`. Pack b for those gamma slices at stack reconstruction.
  In `_arm_state` use the raw basis column 1 and raw derivative column 1 as level and
  strict mask to build B and its derivative. Use the current θ slice for multiplication,
  including perturbed θ. All-raw calls keep their existing arithmetic. No new registry
  entry or saved-version handling. `estimators/serialize.py:131,322-347` saves the record.
- **Reader audit.** `parametric.py:298,314` currently multiplies raw γ again for
  predict and routes predict_proba through it. Use stored coordinates on every retry
  prediction, including cloned fits, targeting inputs and held-out calls. C-TMLE
  (`ctmle.py:4215-4219,4375,6150-6155`) saves diagnostics and the stack. Keep raw
  values in `coef_`, diagnostics and `record.mechanism` for display and serialization.
  Keep the default dataclass repr. It adds retry=None or the centered record. Summary prints the learner
  name and degree, no raw numbers (`_summary/vocabulary.py:319`, `ctmle.py:1739`).
  Width reads degree (`_design_width.py:985`). No other runtime reader found.
- **Two study readers.** In `tests/studies/oat_parametric_quadrature.py:286-302`
  and `oat_multi_arm_quadrature.py:390-406`, population_fit predicts g then packs
  `mechanism.coef_` with a raw template. Shipped curves, kappa and closed forms
  multiply again. For each retry bind the fitted arm's m,s and degree in private
  basis and derivative callables on ArmDesign and pack b. Share the §2 helpers,
  leave raw arms untouched. This covers direct arm.basis calls outside _arm_state.
- `amend.py` patches `retry.py` in memory. Implement typed fields and all specified
  checks. Do not ship source substitution, transient attributes or audit arrays.

## 4. Tests

Use compact cases in existing unit modules. For natural stalls whose incidence varies,
also inject one first-call numerical failure on a well-conditioned sample. Check the
second call's actual design. Never require a specific raw failure count across kernels.

1. **T1** `tests/unit/test_parametric_learners.py:97-153`. Plant expit of the cubic
   (.2,1,−.17,.03) on (v+9)/.1 (`oracle.py`, seed 0), with unit and linearly
   increasing weights .4 to 1.6. Assert probabilities to absolute 1e−10, the raw
   weighted score against independent multiplication, recorded condition and next step.
   Check the three separation examples above, all 0 and all 1, alternating labels,
   mixed fractional knots, clipped duplicate logits ±30 and ±40, degree 1,2,3,4,
   nonfinite and all-zero inputs. Flip a zero row to positive to change the verdict.
   Keep a nearly separated finite fractional failure distinct from separation
   (`attack.py` uses 1e−14 and 1−1e−14). Force a tiny halved step with large residual,
   a failed second solve and nonfinite expansion (all 4). Require 5 for ±3 spacings
   of noise and adjacent degree-one inputs (including y=.5) at −.85, 4, 9, 13.
   Test equality at both resolution limits. Run `challenge.py` for edge and weight
   cases, separation and held-out predictions with doubled logit spread. Preserve
   the existing degree-one raw success at .5 and its next float. No new raw gate.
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
   Follow `readers.py` on both eight-node quadratures. Force retries and poison
   coef_ with NaN after publication. Compare g to expit(basis @ b) at 1e−10,
   including a second prediction, and compare corrected and shipped curves to 1e−8.
   Replay `folds.py` law 0 seed 117. Swapping the smallest scale for the largest
   moved a probability by .490 on Haswell. Require >1e−5 under this mutation.
5. **T5** Save/load the weighted three-repeat result and reconstruct every draw, including
   raw and rescued siblings. `attack.py` reports ATE 3.067347e−6, identical CI and draw-0
   gap 0. Exercise malformed records, a moved retarget bound, missing diagnostics,
   one failed block and unconverged fluctuation. Check sibling arm, contrasts and
   warnings. `binary.py` at n=4000 must recover seed 0 too, formerly lost to
   conversion. Seed 2 gives ATE .0004287471, RR 1.02515847 and OR 1.02560582.
   Check ratios from arm means, intervals and status. Keep seed 1,5,7 successes equal.
6. **T6** Reproduce §2a's parents and use `parents.py` as a forced-drop control.
   Compare matched retained draws by id, candidate risks, counts, warnings and intervals.
   Keep full-data refit errors visible, including a retained candidate failing its final
   fit. Exercise one assessment refit and one deletion with a spy on cloned learners.
   No changes to draw seeds, success thresholds, warnings or refit selection policy.

## 5. Studies

**All three stand.** The 21 primary rows have full counts (27,600 replications).
All 146 property rows report zero failures. A direct refusal costs a replication.
None of these studies can silently recover a dropped candidate or bootstrap draw.
Thus there is no missing fit to restore across the entire record. Admitted raw
successes keep their arithmetic. This is the reason to retain the evidence.

`registry_scan.py` checked 251 manifests against `tests/studies/evidence/registry.py`,
source and committed tables. The other 248 are off this path, including the three
design-width studies (outcome only) and four Riesz hits (different solver).

| registered slug suffix after `ctmle-oat-per-arm-parametric` | primary rows × R | property rows | paired output rows per kernel | mechanism / outcome calls per side per kernel | both kernels CPU seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| none | 5 × 800 | 41 | 138 | 122 / 58 | 48.06 |
| `-crossfit` | 5 × 1200 | 32 | 111 | 338 / 304 | 22.08 |
| `-extensions` | 11 × 1600 | 73 | 252 | 304 / 150 plus 6 ShippedOutcome | 49.72 |

See `tests/studies/evidence/replication.py:1-24` and the three
`tests/studies/canonical_ctmle_oat_per_arm_parametric*` runners (base 689-734,
crossfit 643-674, extensions 918-954). The sparse checkout lacks both replicate
parquets for each study. Individual historical decisions remain unverified.

`pairs.py` reruns ids 0,1,2 (REPS=3) on each side by committed scenario and
cell, including quadrature and derived controls. The amendment rerun matched all
501 rows per kernel, zero retries and no missing cells. Compare within kernel,
including coefficient bytes, diagnostics, estimates, intervals and labels.
Timings in the table are from the original paired screen.

No study fix, new claim or reason to doubt a gate. Add all three
manifest digests and reasons to `tests/canonical/recorded-before.md:10-20` and linked
**Recorded before** notes. Zero new or regenerated studies, zero study CPU-hours.
Budget .1 CPU-hour for the paired repeat including startup (original 119.86 CPU
seconds excluding imports), one serial shard, one thread. Investigate any change by
seed. A projected invalid gate requires fresh declaration at existing sizes and
red-cell diagnosis under `guide/studies.md:243-305`.
Never move margins or trade controls for a pass.

### Recovery evidence

The review measured .967 coverage in 999 recovered scaled fits at −7/.1
(n=400), .980 in 400 with five folds, and .972 in 681 recovered binary fits
at −4/.1 (n=4000). Its lowest was .931 in 305 five-fold recoveries at −3/.05.
These are conditional simulation frequencies. No coverage guarantee follows.

`amend.py` uses the review's `cover.py` and `coverx.py` in serial. For each
seed a retry marks a main failure. Rev 1 refuses the fit if any retry’s
raw gap exceeds 1e−8, and rev 2 uses the full §2 test. Count each fit once.
Measure coverage of the quadrature ATE in returned 95% intervals conditional
on a recovery. SE here is interval width / 3.92. See the check for kernel detail.

| five folds, binary, n=4000, p=1 | main refused | rev 1 | rev 2 | covered among recovered |
| --- | ---: | ---: | ---: | ---: |
| −4/.1 | 776, 790 of 800 | 116, 109 | 0, 0 | 750/776, 762/790 |
| −4/0 | 389, 397 of 400 | 75, 65 | 0, 0 | 372/389, 380/397 |
| −3/.05 | 389, 397 of 400 | 88, 82 | 0, 0 | 365/389, 372/397 |

Pairs give Haswell then Sandybridge. Among intervals lost to expansion, 270/279
and 247/256 covered. At −4/.1, two covariates, n=1000 in sample on Haswell,
mean SE / empirical SD was 2.92 among recoveries. Maximum SE was .241 there
and .226 among raw successes. Keep the tail visible.

## 6. Plots and assessment

Existing plots and assessments keep their support, fields and dispatch. Test saved
and refitted results in T5 and T6.

## 7. Docs

Update the module, fit and diagnostics docstrings and
`docs/technical-reference/nuisance-learners.md:242-248,451` with the weighted retry,
separation and conditional diagnostics. Explain cancellation in expanded coefficients,
direct users to `predict` or `predict_proba` and document saved (m,s,b). Users choose
and validate nuisances. Link that page's validation tools. Write no new sentence on a
support label (`guide/cautions.md` §5). Update `docs/technical-reference/collaborative-tmle.md:1066,1350-1369`
with the coordinate identity, failure cases and effects on retained candidates and draws.
Under `docs/technical-reference/method-evidence/` update
`outcome-adaptive-per-arm-c-tmle-parametric.md` and its `-crossfit.md` and
`-extensions.md` siblings per §5. No library roadmap entry to remove.

## 8. Order and dependencies

1. Use this revision and its checks. No X388 dependency.
2. Build T1–T3 with the learner and T4–T6 with the stack in one change. Run the actual
   library against the numerical probes, replacing the in-memory prototype side.
   Use absolute repository roots for `src` then the library on PYTHONPATH, one numerical
   thread and fresh interpreters with `OPENBLAS_CORETYPE` Haswell and Sandybridge.
3. Repeat the paired screen, add standing records and docs. Run targeted parametric,
   OAT stack, repeated, support, EP and recorded-before tests, lint, format, mypy,
   static tier, docs impact and docs build. Use full checkout CI for artifact-dependent
   fast tests and request full-ci for platform sensitivity. Independent finished review
   before release. Keep any unresolved rule change for the owner.
