# Review: `X21-pairing-plan.md` rev 1 (`adaptive-iptw-pairing`)

Reviewer: Opus design review, 2026-11-01. Sources read: the plan; `X21-plan.md` rev 3.9/4.0
(3.5, 3.6); drtmle 538a3a2 `R/adaptive_iptw.R`, `R/estimate.R`, `R/fluctuate.R`,
`R/inf_functions.R`; `src/cleverly/estimators/iptw.py`, `reduced.py`, `_strata.py`; the gate study
modules and design test; `tests/studies/evidence/{performance,comparison,registry}.py`.
Probe: `_x21p_review_probe.py`, log `_x21p_review_probe.log` (no R in the cloud, so R's
`glm.fit` and the drtmle loop are emulated in numpy with R's own convergence rule).

**Verdict: ready after fixes.** The fold injection is sound, the D9 core claim is true, and the
known-mechanism cross-fit pairs as claimed (PD 0.007 SE, ST 0.002 SE). Six major findings change
the design before implementation: the 1e-8 nuisance gate will fail on R's default `glm`
convergence, the paired instrument cannot detect a targeting defect, the estimated-key SE
reading reverses rev 3.4 without saying so, D9 is drawn too wide (composite cross-fit can
pair), the design test's mutation control is backwards, and the recodes are not built
independently where it matters most. No blocker: the plan's smoke step would surface M1, but
the fix is known now.

## Major

**M1. The 1e-8 nuisance gate fails on R's default `glm` convergence.**
`estimateQrn` calls `stats::glm(..., family = family)` with no `control`
(`estimate.R:1173-1180`), so drtmle's `Qrn` stops at `glm.control(epsilon = 1e-8)`: relative
deviance change below 1e-8. Python's `DesignBasisGLM` uses `newton-cholesky`, `tol=1e-12`
(`adaptive_iptw_laws.py:296-298`). Probe A emulates `glm.fit` exactly (R's `mustart`, IRLS,
`|dev - devold|/(|dev| + 0.1) < epsilon`) and compares it with a tight fit on the plan's designs,
400 draws: PD arm 0 (degree 3, n = 2,000): median 3e-12, 90% 1.6e-9, **max 5.7e-8, 3.0% of calls
above 1e-8**. CN natural course: 0.25% above. PD arm 1: max 1.7e-12. A cross-fitted call runs 10
`glm` fits, and a PD draw has 6 to 8 such calls (arms, `never`, `d`), so most PD replicates
would cross 1e-8 somewhere. `failure_bound` 0.01 then turns every PD cell red. The gap is R's
stopping rule, not a cleverly defect, and its effect on an estimate (about 1e-8) is far below
any margin.
*Fix.* Make the gate compare Python's initial `Qr` with the runner's **hand rebuild at
`glm.control(epsilon = 1e-14, maxit = 100)`** (the fold check already refits each fold), to
1e-8. Keep the fold check at default control against `iptw_os_nuisance$Qrn` to 1e-10. Record
`max |Qrn_drtmle - Qr_tight|` per replicate as a descriptive column, not a gate. Probe A belongs
in design test (d)'s rationale.

**M2. The paired rows cannot see a targeting defect, and the witness floor has no criterion.**
Similarity tests the *mean* paired difference within 0.15 pooled SD (`comparison.py:218, 361-370`).
The movement `targeted - untargeted` has mean near zero across replicates under H2
and in the unbiased in-sample cells. So a dropped tilt or a sign error gives large per-replicate
differences whose mean is near 0, and similarity passes. The RMSE leg (1.10) catches it only
when the movement is a large share of the SD. Probe D measures mean |targeted - HT| / SD in
sample: CN 1.7-2.8, PD regimes 1.8-2.6, C/MA/RM 0.45-1.0, **M 0.06-0.15, P arm 1 0.008**. On M
and P arm 1, even an RMSE leg would not move. Section 3 item 4 sets `TARGETING_WITNESS_FLOOR`
"from the smoke run", which is after the data and names no criterion. It also says nothing about
what a miss does.
*Fix.* (a) Add a per-replicate agreement statistic: for each cell, the 99th percentile of
`|cleverly - drtmle| / SE`, gated at a declared bound (1e-4 in sample and 0.05 for
known-mechanism cross-fit, from the probes: about 1e-6 and 0.007-0.012). The runner can write it
as an `extra_artifacts` table with a verdict, or make it a recorded per-replicate failure like
the nuisance gate. That instrument resolves movements of 0.01 SD. (b) State the floor as a
multiple of that bound (for example a movement of at least 10 times the agreement bound), and
label any key below it "targeting not witnessed" on the page. (c) Add `p_rate` and `m_rate` in
sample, or replace `p_insample`'s correct GLM with them. The MLE mechanism nearly solves the
score on P arm 1, so the correct GLM leaves targeting nothing to do there.

**M3. Estimated-key SE and coverage: an unflagged reversal, a false framework claim, and a
catch-all reading.**
(i) Rev 3.4 "Pairing rule" (`X21-plan.md` 3.5): SEs pair only for H2 keys, and for an estimated
key "no verdict reads it". Rev 1 puts the estimated keys' SEs into truth rows and paired legs and
does not say it changed the rule. (ii) cleverly raises `CapabilityError` on `.std_error` and
`.ci` of an estimated fit (checked on `p_insample`). The row writer must therefore fill
`std_error` and `covered` from `plugin_std_error` and `plugin_interval`, which publishes, under
implementation `adaptive_iptw`, an interval the package refuses to report. (iii) "SEs enter the
paired calibration leg on the H2 scenarios" is not what the framework does. `equivalence()`
runs the coverage and calibration legs on every paired cell unless the estimand is in
`incomparable_se` (`comparison.py:386, 402-416`). That set is keyed by estimand, and `ate`
occurs in both H2 and estimated scenarios. (iv) "Conservative on non-H1 laws M and PD" is
unsupported. The gate design test says law M uses the Theorem 1 SD itself, with no projection
(`test_adaptive_iptw_study_design.py:36-38`). Under `rate_scaled` the omitted term is a
first-order *bias*, which can under-cover. (v) "Any red row whose only failed legs are coverage
or SE ratio is not a defect" absorbs every such row with no prediction.
*Fix.* Preferred: restore rev 3.4. The estimated scenarios are point-only: the truth rows read
bias only, and the paired rows read similarity, RMSE and the M2 agreement statistic. This needs
a small scenario-level switch in the evidence framework (for example a `point_only_scenarios`
field read by `performance._cell` and `equivalence`), declared in the plan. Fallback: keep the
legs, but (1) name the columns' source (`plugin_std_error`) on the page, (2) predict each
estimated cell's SE ratio in design test (d) with the gate's item-7 machinery and pre-declare the
expected-red cells by name, and (3) frame drtmle's coverage rows as evidence for D8 (drtmle
publishes these intervals).

**M4. D9 is drawn too wide. Composite cross-fit can pair, on one condition the plan states
wrongly.**
D9 is true for a data-dependent learner. `estimateQrn` trains fold `k` on
`train_gn <- lapply(gn, "[", -validRows)` (`estimate.R:1074`), which is `g^(-m)`, while cleverly
uses `g^(-k,-m)` (technical page S5). But the criterion is whether `g^(-k,-m) = g^(-m)`. The
gate's own C cells use oracle learners that ignore the data
(`mar_arm_indexed_laws.py` `LawTreatment.fit` and `LawResponse.fit` return `self`), so every
slab entry is the same composite `g`, as with a known mechanism. Probe B': C l1 cross-fitted with
the oracle factors, cleverly against the drtmle emulation on shared folds, gives **max 0.012 SE**
(one-step 0) at degree 2. The condition: at the gate's degree 3, the same comparison gives
**0.64 SE**. Plan lines 89-91 say a saturated design gets aliased coefficients in R and equal
predictions. That holds in sample and at round 0. After the first cross-fitted tilt it fails:
drtmle tilts each row along its own fold's `Qr_m / g` (`fluctuate.R:96`, `QrnStar` assembled per
fold at `adaptive_iptw.R:248-254`), so its training design holds up to `K` times as many
distinct values and R fits the full cubic. cleverly's slab keeps `m` values, so the cap binds
every round (`DesignBasisGLM.fit`, `adaptive_iptw_laws.py:288`).
*Fix.* (a) In every R call, pass `glm_Qr` at cleverly's **effective** degree
(`min(degree, distinct - 1)` on the round-0 training design), not the declared degree. Correct
lines 89-91. (b) Pair the cross-fitted composite paths that D9 does not touch: `c_l1` and `c_l3`
cross-fitted with oracle factors (the gate's own cells), MA arms cross-fitted with
`LawTreatment` and `LawResponse`, and CN cross-fitted with a fixed perturbed response table
(`LawResponse(pi=...)`, so targeting moves). These pair at the known-mechanism tolerance. (c)
Reword D9: "a different estimator when the mechanism learner depends on the training data". Say
that the leave-two-out refit itself (`fit_fold_mechanisms`) stays unpaired, because a
data-independent learner makes it invisible. (d) Add the finite-law cross-fitted call to design
test (b). The degree-3 case is a natural mutation control there.

**M5. Design test (b): the mutation control is backwards, and the in-sample bound is at the noise
floor.**
"Emulation with the production-covariate tilt for the slab ... must exceed the bound." The
production covariate at row `i` is `Qr_{fold(i)}(g_i) / g_i`, which is drtmle's `H1`
(`fluctuate.R:96`). With a known mechanism, a cleverly variant that tilts the slab along it *is*
drtmle's algorithm, so that mutant agrees better, not worse (see `_tilt_fold_slab`'s docstring,
`iptw.py:825-827`). Separately, the bound "1e-6 SE in sample" equals the planning probe's own
maximum: `_x21p_d9_probe.log`, in-sample `ey0` max **9.9e-7 SE** over 20 draws. The D3 stop
rules differ, so more draws and call kinds will cross it.
*Fix.* Use mutations that must move the pair: a flipped tilt sign, no `Qr` refit (one round),
in-sample `Qr` inside a cross-fitted fit, shuffled folds, and degree 3 on a finite law (M4).
Either set the in-sample bound to 1e-4 SE, or emulate cleverly's relative stop rule, which
should agree to about 1e-10.

**M6. The recodes are not independent where the arithmetic lives.**
"Python supplies only `perm` and the mechanism at each key (`gn`)". The key mechanism is itself
a cleverly computation: `g_d = sum_a g(a | W) 1{d(W) = a}` from `arm_weights`, the composite
product from `composite_state` (`iptw.py:1549-1566, 1582`), and the natural-course
`pi(A, W)` read at the realised arm (`iptw.py:1585-1599`). If Python hands R the finished
product, the R side never builds it.
*Fix.* Python ships the factor matrices: `g(a | W)` for every arm, `pi(a, W)` for every arm, and
`P(Delta_A = 1 | W)`, each clipped as cleverly clips it. R composes every key's `gn` from its own
rule, density and indicator code. The runner then compares its composed `gn` with Python's
`mechanism_initial`, captured by the same subclass, to 1e-12 before calling drtmle, as a fatal
check.

## Minor

**m1. ST overall `ate` and its SE are unspecified.** cleverly's overall arm mean is the HT mean
over all rows with each stratum's own `g*`, and its curve is centred at the overall mean
(`_owner_values`, `iptw.py:771-806`, `rows=None`). So `ate` equals `sum_s (n_s/n) ate[V=s]`
exactly. Probe C gives a difference of 0.0. Probe E pairs every ST key at 0.002 SE or less
against per-stratum emulated calls with per-stratum permutations. State that the runner forms
`ate` as that weighted sum and its curve as the stacked per-stratum `x - d` centred at the
overall mean, on `n` (between-stratum term included, not `sum (n_s/n)^2 Var_s`). Stratum SEs:
`embed_stratum_curve` scales by `n / n_s` (`_strata.py:62-71`), which matches drtmle's
per-stratum `cov.t` up to D4. cleverly's shared round loop across strata (`iptw.py:1440`) against
R's per-stratum loops is a D3-sized difference.

**m2. Stub assertions.** The lexical argument is sound. `sample` is free in the copy's body only
at `adaptive_iptw.R:129`. Callees (`estimateQrn`, `fluctuateG`, `future_lapply`) resolve their
own free variables in their own namespaces, so `future.seed = TRUE`'s RNG handling (it advances
`.Random.seed` through future's internals) never reaches the stub. Default arguments are
evaluated in the call frame, whose parent is the stub environment and then `namespace:drtmle`,
so nothing else changes. Fix the details. The stub must run exactly once when `cvFolds > 1` and
never when `cvFolds = 1`. The check `identical(body(copy), body(drtmle::adaptive_iptw))` is
vacuous, because the copy is never edited. Replace it with
`sum(all.names(body(drtmle::adaptive_iptw)) == "sample") == 1`, `identical(ls(env), "sample")`
and `identical(sort(perm), seq_len(n))`. The runner must draw nothing from R's RNG.

**m3. One permutation per Python fit.** cleverly uses one fold vector per fit, so every R call
that a fit's keys map to (`never`, `d`, both `s` arms) must receive the same `perm`. "For each R
call unit" reads otherwise.

**m4. D2 must be checked as a precondition, not assumed.** drtmle floors `g*` only at `tolg` and
trims the offset to `[tolg, 1 - tolg]` (`fluctuate.R:97, 126`). cleverly clips both sides at
every step. Assert `bound_active == 0` for every key on the Python side, and assert that R's
final `gn` lies inside `[tolg, 1 - tolg]`. Law M has Gaussian tails (gate item 3 counts expected
clipped rows). The natural-course key's bounds are `(nuisance_bound, nextafter(1, 0))`
(`iptw.py:1590-1599`), not `g_bounds`. Its `tolg = 0.01` matches only because
`DEFAULT_NUISANCE_BOUND = 0.01` (`tmle.py:324`), so say so.

**m5. The sizing family.** (d) borrows "gate design-test values for the counterparts", but the
in-sample `rate_scaled` PD, CN in sample and M in sample have no gate counterpart: the gate cells
are cross-fitted (`canonical_adaptive_iptw.py` `fit_pd_regimes`, `fit_cn`, `fit_m`). Compute `b`
for each new cell with the gate's support code. Under `reporting`, the family should also count
drtmle's truth rows, since every red row needs an owner. With R = 1,000 and `|b| <= 0.1`, a bias
row passes with probability above 0.99, so R is very likely to stand.

**m6. The page should list what nothing pairs.** Data-dependent cross-fitted mechanisms: the
leave-two-out refits, natural course with an estimated `pi`, missing treatment with
`CellFrequency` (gate `ma_crossfit`), and multi-arm cross-fit (gate M uses 5 folds). Also P rate
and M rate, which the plan drops without a reason. After M4, the losses reduce to the
leave-two-out difference itself.

**m7. A missed witness has no action.** Say whether a key below the floor is fatal, red, or
labelled "not witnessed" (M2 b).

## Nits

- n1. The gate record's `PENDING_REASON` names `draw_folds.R` and `print_fixtures.R`, which this
  plan drops (`canonical_adaptive_iptw.py:61-69`). The registration edit clears it, so say so in
  section 6 and fix the technical page's "Validation" paragraph in the same change.
- n2. Section 0 item 3 quotes "at most 0.0072 SE (mean -0.0006 SE)" for `ey1`, and `ey0` is
  0.0032. Quote both.
- n3. Section 2: drtmle's `iptw_tmle_nuisance` fields are `gn` and `QrnStar`
  (`adaptive_iptw.R:305`). The plan's "`gn` star" is right in meaning, so name the field.
- n4. R = 1,000 rests on "project memory". Let (d) compute it and cite (d).

## Verified as stated

- `sample` appears once in `adaptive_iptw` (`:129`). `split(perm, rep(1:K, length = n))` puts
  `perm[i]` in fold `((i - 1) mod K) + 1`, and the Python transcription matches.
- With `gn` supplied, drtmle fits only `Qr`. The fluctuation is one pooled logistic fit over all
  rows with `H1 = Qr / g` (`fluctuate.R:93-131`). The curves are `I Y / g - psi - Qr / g (I - g)`
  (`inf_functions.R:118-154`), the same as cleverly's `x - d - psi` (`iptw.py:755-768, 797`).
- D5 (`trainDeltaY` twice, `estimate.R:1177-1178`) is harmless, because `A == a` is `NA`, then
  `FALSE`, wherever `A` is missing.
- Known-mechanism cross-fit gap: PD 0.007 SE (planning probe), ST 0.002 SE and C oracle at degree
  2 0.012 SE (probes E, B'). One-step forms agree to rounding.
