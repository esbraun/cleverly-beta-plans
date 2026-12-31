# X407 — Carry a declared odds tilt through every fitted policy fold
Rev 1, 2026-12-30

## 0. Sources read

Main `f692d5fe2474410363e82ca6718dda70aaa77f76`. Below, bare Python filenames
are under `src/cleverly/longitudinal/` and other source paths start at `src/cleverly/`.
X369 locations refer to the supplied tree at `8e80980f`.

- [Scope](scope.md) and [reproducer](probes/tilt_and_fitted_policy.py) give the failed pair.
  `CLAUDE.md:27`, `docs/roadmap.md:228,367` and `docs/architecture-invariants.md:33,892,941`
  require independent witnesses, common resolved policies and the existing targeting order.
- `docs/technical-reference/longitudinal-tmle.md:934-966,1286-1294` gives the integrated
  recursion and the two targets. `interventions/fitted.py:64-81,177-203` limits a fitted
  callable to a fixed returned map and fold-average inference. The argument below uses
  finite-sample equality to those paths. No external paper or new limit result is required.
- `docs/development/contributing.md:152`, `testing-strategy.md:7,315` and
  `method-benchmarking.md:680` in that directory give the checks and rerun criteria.
  Apply the plans guides on science, early challenge, studies and planning.

## 1. Scope and frequency

Restore the existing LTMLE estimate **and** its ordinary interval decision when an
`Incremental` node shares a regimen with a fitted policy or tuned map. Keep the
existing support lookup. The scripted mixed fits in §2a were
`experimental`. No option, new claim, general estimated-tilt inference or change
to nuisance selection, targeting, variance or serialization.

S3 stands. Seed 3, 400 rows, five folds, the two controls return 1.752 and 2.145.
The pair gives “X has 2 features, but LinearRegression is expecting 3 features as input.”
Reversing visits gives “node 2 of regimen 'p, fold average' is not a policy node”.
Neither error returns a value, interval or label. Neither gave a warning. In `probes/base.py tmle`
the two orders fail in all six exposures (independent rows and both cluster variances),
0/21 other fit calls fail this way. Three fitted jackknife controls separately withhold
inference on main, the X369 issue. With one fold 0/9 fail opaquely.
This is a designed denominator. No usage frequencies are available.

### Pair screen on main

`probes/grid.py tmle` and `probes/limits.py tmle`, same seed, 400 rows. Row is first
visit. Each entry gives one fold / five folds. **Y** fits, **N** refuses clearly,
**X** fails as above. T odds ×2 with known half, R risk ratio ×0.75, S known
stochastic (1/3, 2/3), H fixed shift +0.25, F fitted arm by fold, D and P the
same shift capped at the 75th percentile for fold average and population respectively.

| |T|R|S|H|F|D|P|
|---|---|---|---|---|---|---|---|
|T|Y/Y|Y/Y|Y/Y|Y/Y|N/X|N/X|Y/X|
|R|Y/Y|Y/Y|Y/Y|Y/Y|N/Y|N/Y|Y/Y|
|S|Y/Y|Y/Y|Y/Y|Y/Y|N/Y|N/Y|Y/Y|
|H|Y/Y|Y/Y|Y/Y|Y/Y|N/Y|N/Y|Y/Y|
|F|N/X|N/Y|N/Y|N/Y|N/Y|N/Y|N/N|
|D|N/X|N/Y|N/Y|N/Y|N/Y|N/Y|N/N|
|P|Y/X|Y/Y|Y/Y|Y/Y|N/N|N/N|Y/Y|

One fold lacks held-out data for F/D. F or D with P mixes targets
(`regimen.py:1438-1450,1478-1487`). Five folds lose 6/45 otherwise eligible
fits. Only T delays its density until after fold construction. R is a randomized
map (`interventions/policy.py:812-825`). Change the six X entries to Y.

## 2. Rule and proof

1. For each LTMLE dynamic regimen separately, find its non-held odds tilt visits
   and its visits containing `FittedPolicy` or nonempty `tuned_maps` (including
   components). In a mixed regimen require `divided_treatment_at(data,t)` at
   every tilt. This is the sole test of whether the declaration is fixed in the
   target law, including the degenerate exception under sampling weights
   (`data/known_mechanism.py:433-441,473-506`). Never substitute fitted g.
   Before fitting any regimen's tuner, callback or nuisance, refuse the first
   missing tilt in regimen then visit order. Use the first dependent visit there.
   Keep API_REDIRECTION, with this condition and alternative, interpolating
   regimen label and actual treatment names with repr.

   > Regimen 'p' combines an odds tilt at 'A1' with a fitted or tuned policy at 'A2'.
   > LTMLE needs a known treatment mechanism at 'A1' in the target population.
   > Declare that mechanism if known, or specify a fixed Stochastic policy at 'A1'.

   Existing independent design, malformed-input, target, split and variance checks
   still apply. In particular keep the one-fold and population-callable refusals.
   Do not suggest IPSI for this pair (`regimen.py:2423-2447`).
2. For a plan with both tilt factors and children, use the parent's current
   `_filled_matrix` declarations and `with_tilts` once per data set and regimen.
   At visit t they give q(a|h) = δₐg(a|h) / Σᵦδᵦg(b|h), in native level order,
   including the existing binary formula (`regimen.py:631-666,812-845`).
   Use the **same full row matrix** at that slot of parent and every child.
   For each such slot use exactly the known-policy rule at `regimen.py:1264-1273,2251`.
   If every reachable row is exactly one-hot, set that policy slot to None,
   insert the visit in sorted point_mass_nodes, and set that column of a copy
   of values to argmax on reachable rows and zero elsewhere. Reachable means
   uncensored and event-free through t−1. Otherwise keep q, observed arms and
   the existing off-risk fill (`sequential.py:2779`). No threshold or clipping change.
3. Clear node_factors on all those copies. Preserve each copy's remaining slots,
   assignments, doses, tuning, fold ownership, labels and original regimen objects.
   Keep the ordered converted children on the parent. Never copy another fold's
   fitted policy, evaluate a callback again, or slice by validation rows.
   No children or no tilt means today's conversion unchanged. Repeat resolution
   on each new split and each refit's own prepared panel.

Under consistency, sequential exchangeability, retention and support for positive
intervention mass, identify the mean by backward conditional expectation under
the declared interventions. At the tilt, `Qbar_t = Σₐ qₐ Q_t(a,H_t)`.
The q's are fixed functions of history, so their derivative along the unknown
law is zero. For a fixed policy write B = Qbar₁ + Σₜ Rₜ(Zₜ − Qₜ(Aₜ,Hₜ)),
where Z is the next carry or terminal outcome and R is the existing masked
cumulative intervention-to-observation ratio including retention. The tilt
contributes q(A|H) to its numerator. Keep all modified-policy factors and
bounds. The integrated curve is B − ψ before weight normalization.

For fold average the parameter is the equal mean of the training-policy values.
Use n wᵢ(Bᵢ − ψ̂ₖ)/(K Wₖ) in validation fold k of mass Wₖ
(`sequential.py:5664-5706`). For population use the all-data cap for the
reported target Φ(P,θ(P)), each training cap for its fold recursion, and keep
the existing Σ ∂θΦ IFθ term (`sequential.py:5598-5627`). No population target
for a black-box fitted rule.

Condition on the splits and returned maps. Replacing T by the known q gives
the same reachable arms, designs, weights and support at the last node.
Identical fits with the same randomness give identical carries. Induct backward
through each training recursion, then apply the unchanged targeting and tuning
operations. Thus values, curves and all functions of their cluster sums agree,
as do deletion fits by the same argument on each subset. This preserves the
entire existing remainder (including nuisance products, cap linearization and
any truncation error). The incremental remainder is identically zero. No
reduced regression on an estimated index and no new linear nuisance remainder.

## 2a. Early challenge

**1. Can it work?** Before drafting, `probes/check.py x369` replaced only the
missing child translation in memory. Required gain from zero of three returns
to three matching a truth-informed fit, with identical safeguards. The oracle
uses the true randomized g=1/2, hence explicit q=(1/3,2/3), and the same
scripted fitted arms (1,0,1,0,1). The exact law mean is 2/3 + 3/5 = 19/15.
Both encodings returned the following, with maximum absolute curve gap 4e−15.

| sampling and variance | estimate | interval |
|---|---:|---|
| independent |1.281607|1.105629–1.456726|
| 10 clusters, curve |1.391920|1.253124–1.530717|
| same, jackknife |1.391920|1.128810–1.655031|

All ten deletions matched (1.352420–1.441296), with five calls per fit.
Cluster status was `unmeasured_estimand_plugin`. This checks equality, not coverage.

**2. Routes.** Test letters refer to §4. “Covered” includes required build tests.

| route | disposition |
|---|---|
| direct fit, public RegimeMean, preview, placebo policy preflight | covered A/E. Public known A1 alone 1.270910 both ways (`public.py`). Preview still fits nothing |
| folds, unequal mass, clusters, zero weights, manual and frozen refits | covered A/B. Nine positive clusters in five folds refused when one fold has one |
| repeats | covered C population. Fold average refuses before callback (`estimator.py:9914-9927`) |
| one fold | P unchanged 0.854161, F/D refused |
| saved result, named and smooth contrasts | covered B, same-version only |
| constant outcome, empty support, convergence, units | covered D, keep status, warnings and refusals |
| bootstrap, MSM with fold average | refused as today (`estimator.py:12886-12918`) |
| continuous P jackknife | refused even with known tilt, continuous density ratio excluded (X369 `estimator.py:8325-8330`). TP cluster curve 0.859552, both variances on F |
| horizons, causes, restricted means, repeated outcomes, survival subclasses | common input conversion wherever admitted, downstream unchanged. Test a two-horizon fit B |
| SDR, IPSI, simulation, baselines, Riesz | untouched overrides or guards (`estimator.py:13941,14325,14600,15353`, `riesz/longitudinal.py:574,856`). Both sequential baselines refused five folds |
| replicate weights, bound replay, stored learners | existing eligibility unchanged. Full refits re-enter fit, stored predictions are already resolved (`estimator.py:8213,12102-12139,16128`) |

**3. Hardest inputs.**

- Deterministic g=1{W>0}. Attaching q alone left an extra design column.
  `limits.py` gave 1.079557 vs 1.086081, variances .010718 vs .011055.
  Applying §2's exact collapse (`collapse.py`) matched 1.086081 and .011055.
  With g in {0,.7}, both 1.020820 without collapse. `point.py` matched both
  orders through 20 deletions, estimates 1.231194 and 1.112123.
- Reverse order, 16 clusters, one zero mass, weights 1–3, target declarations
  (`hard.py`). Five training sizes 300,325,325,325,325. All 15 deletions
  matched, 1.331267–1.447615. Estimate 1.368182 [1.102323,1.634042].
  Reloaded difference −0.667307 [−0.880515,−0.454098].
- Population cap with two splits (`edges.py`), TP 0.851730 and PT 0.827981,
  max curve gap 5.6e−15. D instead gave 0.862739 and 0.828107 on one split.
  Missing or sample-law nonconstant weighted g called F five times before
  refusal. The early guard in `hard.py` cut this to zero in both orders.

**4. Stop** if a valid mixed plan cannot reproduce the known-policy path
including its fold-specific maps, tuning term or deletion covariance after
these checks, or an ordinary fit loses inference or support. Return the
counterexample for decision. No fallback approximation or new switch.

## 3. Code

- In `regimen.py:2391-2420,2526-2567` add one internal mixed-tilt refusal
  helper returning Refusal or None. Follow tilt_nodes' raw-plan traversal
  and invalid-shape handling. Skip broadcast, held identity visits and inputs
  without panel metadata. Use `tuned_maps` and `FittedPolicy` as at
  `regimen.py:1432-1435`. Never pair across regimens. Use §2's text.
- In `estimator.py:8954-8961,9933-9954` call it after declaration checks and
  before resolution, including preview and policy-only preflight, for LTMLE
  and subclasses using its tilt conversion with `_fits_tuned_policies` true.
  Raise CapabilityError from the refusal. In `study.py:4393-4404,8888-8905`
  use the same refusal when TMLE is unavailable for undeclared tilts, falling
  back to LTMLE_TILT_REFUSAL for other plans. Keep availability unchanged.
- In `estimator.py:8505-8517` replace only the mixed plan's final append
  with §2's immutable replacements. Put the private slot-copy and collapse
  operation beside `Plan.with_tilts` in `regimen.py:812-845`. Leave
  with_tilts itself unchanged (IPSI also calls it at `ipsi.py:181,386,588`).
  Parent and children share tilt indices by construction
  (`regimen.py:1237-1251,1746-1772,1934-1945,2000-2013`).
- First and later draws already converge here (`estimator.py:9969,9311`).
  The training recursion uses the child at `sequential.py:6326-6347` beside
  parent designs at `sequential.py:4209-4250`. This explains the width error
  and the empty policy slot. Other readers at `sequential.py:3400,3423,3442,
  3581,3695,3826` get the same repair. No changes to readers.
- Preserve X369 `estimator.py:8527-8544,10127-10144` and
  `regimen.py:1764-1789`. Hold only returned policy nodes across deletions.
  The subset's mechanism supplies q afresh. Never retain full-panel arrays
  in the refitter or replace a child regimen with the parent's declaration.

## 4. Tests

Extend `tests/unit/test_fitted_policy.py` and X369
`tests/unit/test_cluster_jackknife_fitted.py:48-72,182-219`. Use fixed seeds,
matched folds and fresh scripts. Assert identical keys, inference, support
label, warning categories, finite inference where shown, ψ, row curves,
variance and endpoints (rtol 1e−10, atol 1e−11). Check masks, assignments
and fold identity exactly, densities on reachable rows to 1e−12 absolute.

- **A** Run §2a.1 both orders against explicit Stochastic. Inspect parent
  and every child after conversion, including training rows. Require no
  residual factors, correct q and distinct scripted maps. Drop just one
  child's conversion and require the check to fail. Include varying p=.2/.8
  with q=1/3,8/9 and three equiprobable levels with factors (1,3,2),
  q=(1,3,2)/6 (`hard.py` gave 1.865434). Include two tilt slots around F
  and a separate tilt-only regimen. On the additive law, replacing δ=2 by 1
  moves the exact mean by 1/6. Check this with balanced enumeration of
  both binary arms, equally likely W=±1 and the five scripted folds.
- **B** Run independent and clustered A, plus weighted reverse and deterministic
  cases above. Compare each deletion code, refit vector, failure set and full
  matrix to the known fit and to hand deletions using the original split
  restricted to survivors and independently replayed arm scripts. Recompute
  (J−1)/J times the sum of centered outer products. Forbid a sixth callback.
  Compare both contrast directions and dumps/loads. Repeat a two-visit
  survival example with early exits, checking q only at risk and both horizons.
- **C** Run TD, DT, TP and PT as in §2a, also TP with cluster curve and
  one fold separately. Assert training caps vary, the population tuning
  contribution is nonzero and matches the oracle. Check repeated draws
  separately before aggregation. Keep the continuous jackknife refusal.
- **D** Test exact and partial point masses (§2a), δ=.001,1,1000
  (0.501511,1.085017,1.677511), Y'=100Y+30 with bounds (−870,930)
  (158.160661), Y=1 without bounds (1, constant_node_plugin, no interval).
  With max_iter=1, tol=1e−14 and step_bound=1e−8, both give 1.353223.
  Require ConvergenceWarning (relative score 0.00463 observed). Zero mass
  in frozen fold 0 raised DataError before F (learners/crossfit.py:548-566).
- **E** Missing tilt declaration and nondegenerate sample-law g with varying
  weights, each order, direct, preview and public estimate. Check reason and
  both names with raising callback, tuner and learners, including a valid
  earlier regimen. Keep refusal tests for incompatible targets, repeats,
  one fold and F(target="population"). Check separate regimens do not
  get a mixed refusal. Test public declared success (`probes/public.py`).

## 5. Studies

`probes/studies.py` on main used `tests/studies/evidence/registry.py:121-137,610`.
250 studies, 615 declared scenarios. Read every committed manifest and tracked
test-side Python module it names. Count a possible intersection even across
different modules of one study. 35 mention Incremental alone, 6 only
FittedPolicy/DoseQuantile/SupportBoundary, 209 neither, **0 both**.
The independent text screen of 191,496 rows from tracked top-level CSVs
up to 2 MB found zero joint hits (34,021 / 911 / 156,564 rows respectively).
This is a declaration and artifact screen. No cells or floors were refitted.
Large replicate files are absent. No missing manifest or module blocked
the count. Text alone could miss aliases, hence the study module check.

All 250 unaffected, 0 moved, 0 stands notes, 0 reruns. No red cell or
invalidated gate, change to supported label or new repeated-sampling claim.
No new study, ladder, comparator, margins, pass probabilities or red-cell
exceptions. Six fit calls in the §2a smoke took 2.984375 CPU s
(0.000829 CPU-h, one numerical thread, 400 rows). Study budget **0 CPU-h**,
zero shards. The smoke fits in one process within the 4-core, 14 GB, 8 h limit.

For reproduction run the probes from the workspace root with the selected
checkout's src and root first on PYTHONPATH, bytecode off and BLAS/OpenMP
threads one. Use the supplied interpreter. Run the original script and
`studies.py` on tmle without arguments. Pass `tmle` to base, grid and limits.
Pass `x369` to check, edges, hard, limits, point, guards and public with that tree
first. These assert the import root. Limits shows the initial attempt,
point uses collapse. Public exercises conversion with the original refusal.

## 6. Plots and assessment

No new result class, fitted method, engine, target family, estimand,
support key, option, sweep kind or plot matrix entry. All plots, validation,
refutation and sensitivity operations retain their gates and result inputs.
A refit receives the same conversion. In particular keep the odds-tilt
refutation check at `validation/refute.py:2790`. Preserve declarations.

## 7. Docs

Update `docs/user-guide/longitudinal-plans.md:212,522` with a working mixed
example and the known-target requirement. Explain per-fold equality and the
two target choices at `docs/technical-reference/longitudinal-tmle.md:1286`.
Preserve the callable restriction and existing evidence limits. No X407
entry exists in `docs/roadmap.md` on this base.

## 8. Order and dependencies

Independent challenge before building. Resolve findings, repeat challenge
if the rule changes. Start from merged X369, port failing tests, implement
the guard and conversion, update docs. Run targeted modules, static tier,
Ruff, mypy, docs impact, prose and docs build. Full fast suite in a full
checkout or CI. Independent finished-change review before handoff.

## 9. Open questions

None blocking. Recommend shipping the existing interval decision and keeping
the existing evidence label. Keep one-hot conversion local to the newly
resolved fold plans and their parent. No change to successful tilt-only fits.
