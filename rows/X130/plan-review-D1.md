# X130 Part D: plan review D1

**Verdict: amend then implement.** Eight major findings, eleven minor and five nits. None needs a
replan. Most majors are refusal texts whose stated reasons are false against the code, and study
labels or gates that cannot fail for the reason they claim. Each has a contained fix.

- **Read:** `rows/X130/plan-D.md` rev D1 at plans commit `f5c31185`
  (`claude/project-thread-vt4nh2-d`), with the probes in `d-probe/`.
- **Code:** cleverly-tmle `origin/main` `628f4134` and the Part C branch `1fa0486e`, each read in a
  temporary worktree that was deleted afterwards.
- **Counts:** 8 major, 11 minor, 5 nits.
- **New probe:** `k1.py`, below, under "Probe run for this review".

## Verified plan claims

| claim | verdict |
| --- | --- |
| `_LATER_PARTS` sends the seven families to D (`_learner_refusals.py:43-52`) | true |
| R-B2 refuses two-phase and case-control point fits but not replicate weights (F-D1) | true: `_sampling_design` (`_learner_refusals.py:151-154`) reads only `two_phase` and `case_control` |
| `MediationResult` keeps no estimator; the fallback of an unset `mediated_*` learner (`mediation.py:910-919`) | true |
| mediation windows: `g` on `W`, `h` on `(M, W)`, `q` on `(A, W)`, `r` on `(A, M, W)` | true (`_mediation_nuisance.py:fit_fold`) |
| `u` regresses on `(Z, A, W)` (2.3) | **false**: `u_j` regresses `b_j(a',1,M,W) - b_j(a',0,M,W)` on `(A, W)` (`_mediation_nuisance.py:296-301`, module docstring lines 6-9). See m1 |
| the `u`, `v` targets are "built from fold `j`'s `b` and `q`, neither fitted on row `i`" | true for `u`; **not exact for `v`**, whose target uses block `k`'s *pooled* tilt coefficients (`_mediation_targeting.py`, docstring item 3). See m1 |
| the robustness table (`mediation.py:42-46`); `h` with `b` correct is consistent | true |
| `record.p1` is out of fold and unbounded | true (`engine.py:293-300`: "before any bound") |
| a user treatment learner needs `cross_fit=True` (R-D6) | true (`engine.py:461`, `:611`) |
| `ContinuousLongitudinalTMLE.refit` refuses (`longitudinal.py:727`) | true |
| `BlipProjection.refit(data, *, random_state, frozen_folds, frozen_seeds, g_bounds)` (`blip.py:1517`) | true |
| ATMLE stores out-of-fold `g` and `Pi` (`atmle.py:1622-1631`) | half true: both are cross-fitted, but the stored `source_probability` is `pi(W) = P(S=1 | W)`, not `Pi(W, a)`. See m2 |
| an EP curve has no standard error or interval (`ep.py:36-40`) | true, but `EPFit.nuisance_fit` is a projection `TMLEResult` with SEs (`ep.py:1391-1440`). See M7 |
| dose-response bandwidths are "chosen for the full sample" (R-D8) | **false**: bandwidths and doses are declared (`dose_response.py:1-15`, `:570-602`). See M6 |
| drift, gap and swaps read refit point estimates against the *original* SE | true (`_learner_assessment.py:845`, `:952`, `:1258`, all `original.plugin_std_error`). This bears on m3 |
| the continuous-survival subset is unstudied (2.5, Q4) | **false**: `refuter-calibration-continuous-survival` registered the subset `rho` verdict with a false-alarm rate of 0.080 to 0.095 (`validation/_interpretation.py:1430-1478`). See M3 |
| G1 pass probability 0.993 | true: `binom` on [33, 69] of 1,000 at 0.05 gives 0.9929. Power at 0.065 is 0.278 (1 - 0.7223), which the plan leaves as "printed" (m9) |
| family product about 0.965 | true: 0.993² × 0.995² × 0.999² × 0.99 = 0.9645 |
| pilot stop rule `[7, 36]` of 400 | passes with probability 0.9995 at 0.05 |
| P-hdrop stop below 32 of 40 | false-stop probability 1.3e-4 at a true rate of 0.95, 0.015 at 0.90 |
| G2 floor 172 of 200 | passes with probability 1.0000 at 0.95, 0.973 at 0.90 |
| budget lines (CS ladder 54 CPU-h, P-hSL line 30 CPU-h, direct simulations 6.5) | arithmetic true |

## Probe run for this review

`scratchpad/probe/k1.py`, 20 fresh data sets of law S at `n = 2000` (seeds 9,400,000 + i). It fits
the declared `h2` and runs Part C's `history_test` with `M + 1 = 1600`. Command:

```
PYTHONPATH=<partC>/src python k1.py 20
```

Output:

```
{"K1_own_input": {"flag_bonf": 0, "flag_5pct": 0, "min_p": 0.5714, "sets": 20},
 "K2_intercept": {"flag_bonf": 0, "flag_5pct": 0, "min_p": 1.0, "sets": 20}, "cpu_s": 15.2}
```

The plan's "about 1" for K1 and K2 failing G2 is plausible. It has no reading in the plan or
the pilot, though (n2).

## Findings

### M1 (major). G1 and G5 bypass Part D's wiring, so they re-test Part C's function

**Evidence.**

- oracle-M and oracle-CS are "the true g, h, q, r fed to `history_test`" (5.2) and "1,000
  oracle-M data sets through `history_test`" (C-M1).
- Part C's G1 and T5(a) already validate the statistic, the redraws, the tie break and the stop
  (plan-C 2.4, "What the null means").

**Failure.** What Part D adds is which stored array, which level column, which rows and which
window `learners()` hands to the test. Suppose `learners()` read `oof.h[:, 0]` instead of
`[:, 1]`, the bounded instead of the raw probability, or `(Z, M, W)` as `h`'s window. G1 and G5
would still pass with probability 0.993, because they never reach `learners()`. A level gate that
cannot see the component it gates on is vacuous for that component.

**Fix.**

- Feed the oracle through the shipped surface: an oracle learner whose `predict_proba` returns
  `ml.Oracle("S", m)` (and `OMEGA`'s logit on CS), so that the stored out-of-fold `h` equals the
  true `h`.
- Run `learners(checks=("history",))` on those fits.
- The exact null then holds through Part D's extraction, and G1 and G5 gate it.
- State each level gate's power at 0.065 (m9). Against gross wiring errors the power is about 1,
  and that is the claim the gate supports.

### M2 (major). The "valid adaptive mechanism witness" labels of P-hSL and P-gSL-CS rest on an entry test that cannot see the mechanism

**Evidence.**

- 5.2 gives P-hSL and P-gSL-CS the status "valid adaptive mechanism witness; entry", which is
  the direct-simulation coverage of the estimate.
- On law S, `b` is correct in P-hSL. By DHRvdL Theorem 2 (ii) and the pinned robustness table
  (`mediation.py:42-46`: consistent when any one of the nuisances is wrong), the estimate covers
  whatever `h` is.
- The same holds on law CS: the hazards and the censoring hazard are correct, so the propensity's
  error is multiplied by zero.

**Failure.** The entry passes for an arbitrarily miscalibrated `h` or propensity. Yet G3a and
G7a, the second half of G2 and G6 (the detection CP bound must lie above P-hSL's upper bound),
and the docs' "P-hSL's false-flag rate" all treat these as valid mechanisms. If the SL is in fact
off on law S, the "false-flag rate" is a true-flag rate printed as a false one. Part B's B3 S1
found exactly this: a declared-valid pipeline that was not.

**Fix.**

- Set the status from the nuisance itself. Both laws give it in closed form.
- Print, over the `R = 1000` direct simulation, `||ĥ - h||_{2,P}` and the calibration of `ĥ`
  against the true `h`. Do the same for the propensity, against P-ok-M's and P-ok-CS's
  parametric errors. This is `guide/studies.md`, "report its nuisance error there".
- Declare now how an SL whose error does not shrink at the parametric pipeline's order is
  reported ("an adaptive mechanism with measured error e; its flag rate is reported with e").
  Never call it a false-flag rate in that case.

### M3 (major). The continuous-survival ladder is not unstudied: its scalar rung carries a registered verdict that over-rejects

**Evidence.**

- `validation/_continuous_survival_refute.py:21-24`: "the subset `rho` on a risk difference
  print a verdict inside the scope that `refuter-calibration-continuous-survival` measured".
- `_interpretation.py:1466-1477`: "measured its false-alarm rate at 0.080 to 0.095, above the
  nominal 0.05, so about one fit in eleven fails this check with nothing wrong". This is for the
  default libraries and the four risk differences at `t = 1.12` and `2.32`.
- `_subsample_check` maps a refute verdict to `flagged = not passed`
  (`_learner_assessment.py:2143`).

**Failure.**

- Plan 1.2.2 and 2.5 call the CS ladder "a reading, with no separation claim, not studied".
- Inside the registered scope, the scalar rung of `learners()`'s ladder would flag valid fits
  at about 9%. That is not the "confident fail" of the 2026-12-02 decision, and the plan neither
  quotes the rate nor says which rung inherits the verdict.
- Q4 is framed as if there were no evidence at all.

**Fix.**

- Cite the registered study in 0 and 2.5.
- State that the ladder in `learners()` on a CS fit is `flagged=None` at every rung (Part B's
  ladder rule), with the measured 0.080 to 0.095 quoted in its reading.
- Reframe Q4 against this evidence (see the answer to Q4).

### M4 (major). Design-unit thinning ignores the design strata, which empties strata in the training sets

**Evidence.**

- 2.4 applies Part C's global rule `K = {u : keys[u] < share}`, which is independent Bernoulli
  thinning of units.
- BRR and Fay have two PSUs per stratum. JKn and the bootstrap declare `strata=`, which the
  library already uses "to balance cross-fitting folds within strata"
  (`data/replicates.py:248-249`).
- Case-control design I has case and control counts "fixed by design", and its variance centres
  "within each outcome stratum, because the counts are fixed" (`estimators/two_phase.py:29-33`).
- The van der Laan (2008) weights encode the fixed control-to-case ratio `J`.

**Failure.**

- At share 1/4 a two-PSU stratum loses both PSUs with probability 0.75² = 0.56. More than half
  of the strata then vanish from the nuisance training data.
- Survey strata are chosen because they differ in covariates and outcome, so the share-1/4 fits
  extrapolate into the missing strata. Drift then reads extrapolation, not a learning curve, and
  can flag a correct learner.
- For design I, Bernoulli row thinning randomizes the case fraction while the rows keep weights
  built for the fixed `J`. The thinned weighted training law matches the target prevalence only
  as a ratio estimate, not exactly.
- 2.7 claims a design "of the same kind". That holds for neither design.

**Fix.**

- Thin within design strata: keep, in each stratum `h`, the `max(1, round(share × n_h))` units
  with the smallest keys. This is nested across shares, like Part C's rule.
- The strata are:
  - survey strata, where declared (from `ReplicateWeights.strata`). Where none are declared,
    BRR and Fay half-sample pairs if derivable; otherwise the plan says that the PSU thinning is
    unstratified;
  - the outcome stratum for case-control design I;
  - the phase-two sampling strata for two-phase designs;
  - whole matched sets for design II, as planned.
- T3 gets a mutation: global Bernoulli keys empty a stratum at share 1/4 on a 2-PSU BRR witness.
- With this rule, 2.7's derivation is one line: within-stratum uniform thinning keeps each
  stratum's conditional law and the weights' target. Mark it as this plan's own derivation.

### M5 (major). R-D9's reason contradicts 2.7: on a Bernoulli two-phase design a subsample of phase-one units is the same design at size `m`

**Evidence.**

- 2.7's own argument: with Bernoulli or Poisson phase two, the phase-two indicators are
  conditionally independent, so uniform thinning of phase-one units "keeps a two-phase sample
  with the same sampling probabilities".
- The estimator's variance "models phase two as independent sampling given V"
  (`two_phase.py:24-25`).
- So the phase-one units with their phase-two data are i.i.d. draws of one law, and Politis and
  Romano apply with the phase-one unit as the unit.

**Failure.** R-D9's text says that a subsample of such a design "is not such a draw", which is
false for two-phase sampling. Design I sampled within outcome strata gives a stratified design of
the same kind (M4). Only the survey replicate designs, with their finite-population structure,
lack a reference. The repo rule is "refuse ... and explain what is missing", and this text
explains something untrue.

**Fix.** Either:

- run the ladder on two-phase fits as a reading, with the phase-one unit and fold labels kept;
  and on design I with within-outcome-stratum subsampling and the stratum-centred SE; or
- make R-D9 design-specific and true. For example: "the subsample reference is not derived for a
  `<replicate-weight | matched case-control>` design: its reference treats `<PSUs within strata
  | matched sets>` as i.i.d., which X130 has not shown."

I recommend the first for two-phase sampling and design I, and the refusal for replicate weights
and design II.

### M6 (major). R-D8's reason is false: the bandwidths are declared, not chosen

**Evidence.**

- `estimators/dose_response.py:1-15`: each "declared `(bandwidth, dose)` pair" is targeted.
- `:570-602`: lookup by a declared bandwidth.
- No data-adaptive bandwidth exists in the estimator.
- At a fixed bandwidth the kernel-smoothed mean is pathwise differentiable with a √n influence
  curve (the module states the pairs' stacked influence curves). A subsample of size `m` targets
  the same parameter.

**Failure.**

- R-D8 says "a bandwidth chosen for the full sample". That is untrue, and it refuses a
  composition that is well-posed by the same argument the ladder uses on every √n estimand.
- The one real issue, the support guard ("every pair's kernel lies inside each ...",
  `dose_response.py:1017`), can refuse a subsample. That is a failed refit, which Part A's ladder
  already counts.

**Fix.** Run the ladder on a declared pair, as a reading (`flagged=None`), counting
guard-refused draws as failures. If a refusal is kept, its text must name a true gap, for example
"the subsample's kernel-support guard selects draws, and X130 has not shown what that selection
does to the reference". Note that Q2's recommended answer is otherwise sound.

### M7 (major). R-D4 refuses an EP curve for a reason the code does not bear out, and its alternative misdescribes a new fit as "the EP fit's own"

**Evidence.**

- `EPFit.nuisance_fit` is "the projection TMLE whose cross-fitted nuisances the EP fit read"
  (`ep.py:1398-1400`).
- It is a `TMLEResult` with estimands (projection coefficients) and SEs.
- `EPFit.diagnostics` already returns `nuisance_fit.diagnostics` (`ep.py:1436-1439`).

**Failure.**

- "The checks that refit have no unit" is false. The stored nuisance fit has a unit, and its
  nuisances *are* the EP curve's, fold for fold.
- R-D4's alternative ("fit a point TMLE with the same learners ... its nuisances are the EP fit's
  own") is false. A new fit draws new folds and seeds, so the user checks other nuisances than
  the curve used.
- Refusing also withholds every single-fit check from nuisances already stored as a TMLE result.

**Fix.** Route `curve.diagnostics.learners()` on an EP curve to
`curve.fit.nuisance_fit.diagnostics.learners(estimand=<coefficient>)`. The first line says: "These
checks read the projection TMLE whose cross-fitted nuisances the EP curve read; the refit checks
read its coefficients, not the EP curve, which reports no SE." Every check is then on a TMLE
result, so the 2026-11-30 list is respected either way. Whether EP curves get the tools at all is
Eric's scope call (Q1).

### M8 (major). R-D7 and Q6 rest on two wrong premises

**The premises.**

- First premise: a refit that reruns a selection "mixes" responses and must be refused.
- Second premise: a refit with the selection frozen is "a different estimator".

**Evidence.**

- The plan accepts the first situation elsewhere. The continuous-survival drift reruns the hazard
  library's CV selection on thinned data, and "the reading says so" (2.4). CTMLE's collaborative
  selection reruns in Part A's refits.
- ATMLE's selection is two lassos over a fixed dictionary on pseudo-outcomes built from the
  nuisances (`atmle.py:15-18`, `select_working_model` at `:671`). It is an estimator part, and it
  is stored per fold (`working_models`, `:1601`, `:1644`).
- A refit with the stored working models frozen is the TMLE of the fixed projection
  `Psi_{M_w}`. That is the parameter whose influence curve the reported SE already uses
  (`std_error` at `:1589-1593` ignores the selection).
- So the frozen refit is a refit device like frozen folds and seeds. It is not an estimator
  offered to users.

**Failure.** Q6 (a) withholds drift, the gap, the swaps and the ladder from ATMLE. The frozen
version gives exactly the reading a learner check wants, the nuisances' response with the
estimator's own selection held. Its ladder is consistent with how the reported SE was computed.

**Fix.**

- Recommend Q6 (c): an internal refit option that takes the fitted per-fold working models.
- Share-1 exactness then holds by construction.
- Each reading says: "the working model is held at the fit's selection; the selection's own
  variability is the estimator's, not a learner's, and no check reads it."
- R-D7 becomes a refusal only for an artifact without stored working models.

### m1 (minor). Section 2.3 misstates the pseudo-regressions

**Evidence.** `u` regresses on `(A, W)`, not `(Z, A, W)`. The `v` target uses block `k`'s pooled
`q` and `b` tilt coefficients, which are fitted on every row including row `i`. The incremental
functional's four pseudo-regressions (`ubar`, `dv`, `ds`, `q2`, `_mediation_nuisance.py:14-20`)
are not covered.

**Fix.**

- Correct the covariates.
- State that `v`'s pairing is out of sample except through two scalar coefficients. That is an
  `O(1/n)` per-row leakage, negligible to first order. Say so as a derivation note.
- Either test the incremental pseudo-regressions by the same rule or list them as untested.

### m2 (minor). ATMLE's history-test rows and windows are wrong for its main design

**Evidence.**

- With external controls only, `Pi(W, 0)` is fitted on the control rows and `Pi(W, 1) = 1` is
  fixed (`atmle.py:1720-1725`, `Nuisances` docstring `:845-848`).
- The stored `source_probability` is `pi(W)`, a separate `source_learner` fit (`:1739`), not
  `Pi(W, a)`.
- The two samples usually have fixed sizes, so the `S_i` are not independent given
  `(W_i, A_i)`. Even a fixed true `Pi` gives no exact redraw null; the direction is expected to
  be conservative.

**Fix.**

- Store the raw out-of-fold `Pi(W, a)`.
- Test `Pi(W, 0)` on the controls with window `W` when the external data are controls only;
  otherwise test `Pi` on `(W, A)`.
- Add `pi(W)` as a mechanism, both in calibration and in the history test.
- Make the reading say that the null treats source membership as Bernoulli given `(W, A)`, which
  fixed sample sizes break.

### m3 (minor). Replicate refits inside each share refit change nothing that is read

**Evidence.** Drift, the gap and the swaps read only refit point estimates and the original
`plugin_std_error` (code cited in the claims table). On a replicate fit that is the linearized
replicate SE (`_inference_status.py:1450`), not the refit replicate SE.

**Failure.** 3.3's `(R + 1)` multiplier, its "17 ×" witness and the 1,000-fit warning cost 17
times the compute for no reading. "In units of the replicate SE" (1.2.7, 2.7) misnames the unit.

**Fix.**

- Refit shares with `replicate_variance="linearized"`. The point estimate is identical.
- Assert psi exactness at share 1, and plugin SE exactness.
- Name the unit "the fit's linearized design SE".
- Drop the multiplier and the warning.
- F-D1's `plan_only` observation then needs no count fix.

### m4 (minor). The two-phase roles are not listed

**Evidence.** `sampling_learner` (`pi`, fitted on the cohort) and `phase_one_learner` (`G(V)`,
fitted on phase-two rows) are nuisance fits (`two_phase.py:9-22`). 2.4 and 2.7 list no roles for
designs. The fixed-size caveat is also misstated: marginal inclusion probabilities are kept
exactly, and the estimator's own variance already assumes Bernoulli sampling (`:24-25`).

**Fix.**

- List both roles for thinning, the swaps and the T3 sites.
- Replace the fixed-size line with: "the estimator's variance models Bernoulli phase-two
  sampling; thinning keeps each unit's inclusion probability".

### m5 (minor). In-sample and estimated-weight fits are unspecified

**Evidence.** Part C: "In-sample fits test nothing" (plan-C T5(f)). Plan D's T1 includes an
in-sample mediation fit and a blip fit with `weights_kind="estimated"`, but says nothing about
what the history test and the `u`/`v` slopes do on them.

**Fix.**

- State Part C's rule: no history test and no slope test on in-sample fits, each with an omission
  text.
- Say whether an estimated-weight blip fit is "weighted" under R-D10, and test it.

### m6 (minor). Two fast-tier tests are mis-tiered or unsupported

**T4(b).**

- 2,000 oracle mediation fits with four history tests each. The probe rate (0.3 s per fit plus
  about 0.2 s per test, `k1.py`: 15.2 s for 20 fits and 40 tests) gives about 30 to 40 minutes.
  That breaks `tests/ci-budget.json`.
- It is G1's job anyway (M1).
- **Fix:** keep a small deterministic wiring test in the fast tier.

**T5.**

- "SE at least twice its empirical SD over 200 seeds" has no probe behind it for `u` or `v` on
  law S. Part C's 3× was measured for a linear model at 155 rows.
- **Fix:** make it a pilot reading, or probe it before declaring the factor.

### m7 (minor). The effect-modification first line is false

**Evidence.** "a coefficient's reading is the curve's at the features". Drift of the curve at
`v` is `phi(v)'Δβ / sqrt(phi(v)'Σ phi(v))`, not one coefficient's `Δβ_j / se_j`.

**Fix.** "These checks read coefficient `<name>` of the fit this curve came from; the curve at a
modifier value is a combination of coefficients, and its reading is not this one."

### m8 (minor). Q3's recommendation does not match the ATMLE pattern

**Evidence.** The continuous-longitudinal engine is node-indexed by visit ("A node is a visit",
`longitudinal.py:15-17`). Its treatment mechanism at a decision visit is therefore a binary
mechanism on one row per unit, which is Part C's per-node form. ATMLE gets single-fit checks
with its refits refused, so the plan's own pattern supports single-fit checks here too. Only the
visit, death and censoring intensities need X131 Part C.

**Fix.** See the answer to Q3. R-D2's text should name the missing piece per check: refits need
X105 (d), intensities need a time-rescaling test, and the treatment mechanism needs stored
out-of-fold probabilities.

### m9 (minor). The level gates' power is not stated

**Evidence.** The "power at 0.065" column says "printed" for G1 and G5. Computed: 0.278 at
0.065, and 0.342 at 0.035, with [33, 69] of 1,000.

**Fix.** State both numbers. Say that the gates are wiring gates (M1), with power about 1
against gross wiring errors, and that they are not instruments for a 1.5-point level shift. That
is the Part A, B and C lesson the plan cites.

### m10 (minor). Two process facts are wrong

- **The split is not file-disjoint.** D1 and D2 both touch `_learner_assessment.py` (dispatch),
  `validation/refute.py` (R-D8), `assessment.py` and the docs pages, not only
  `_learner_refusals.py`.
- **The X132 note is a plans file.** 1.5 adds the X132 note "in the implementation commit".
  `rows/X132/scope.md` is in the plans repo, and plans never enter a cleverly-tmle commit
  (standing rule). It must be a plans PR.

### m11 (minor). Q8 (b) as written would flag CTMLE's selected propensity

**Evidence.** Decision 2026-12-03 (X132): CTMLE's collaboratively selected propensity reads every
row's outcome, so "no test level holds", and it is reported with numbers only.

**Fix.** The same reasoning applies to a history test of that propensity. If Q8 (b) is chosen,
CTMLE's selected propensity prints `S`, `S*` and the p-value with no flag. The effect-modification
route to a per-arm CTMLE inherits that.

### Nits

- **n1.** `cs_history.py` used `M + 1 = 200`, while 1.2.2 and C-S1 say 400. Rerun or note it.
- **n2.** Add K1 to K4 to the pilot, with a stop if any is flagged at more than the 99% upper
  bound for 5%. This review's probe read K1 0/20 and K2 0/20 at Bonferroni.
- **n3.** The primary (1,000 draws of P-ok-M) duplicates P-ok-M's `R = 1000` direct simulation.
  Share the draws or say why both exist.
- **n4.** The F-D1 fix must also edit `SAMPLING_DESIGN_CONDITION`'s "(two-phase or
  case-control)" and its "Part D" sentence (`_learner_refusals.py:143-148`).
- **n5.** State that the mediation history test reads the pre-bound `g`, `h`, `q`, `r`, as CS's
  `p1` is. Check that `oof` stores them before `g_bounds`.

## Theory per family (summary)

- **Mediation.** The history windows are right. The redraw null is a conditional randomization
  test given the window, exact for a fixed true mechanism whatever the causal order. The rate
  condition is cited correctly. The `u`/`v` slopes are sound with m1's corrections.
- **Continuous survival.**
  - The propensity test is sound (baseline, i.i.d., `p1` unbounded).
  - Unit thinning through the hazard selections is well-posed if the inner CV folds are drawn on
    the kept units (T2 and T3 guard this).
  - The ladder needs M3.
- **Blip.** Part C per node is sound. Refit through `BlipProjection.refit` with the frozen folds
  exists. Settle m5 for estimated weights.
- **Effect modification.** The routing is sound. The first line is wrong (m7). EP: M7.
- **ATMLE.** The refusal reasoning is wrong (M8). The windows and rows need m2.
- **Dose response.** The storage is sound and needed. The ladder refusal is wrong (M6).
- **Sampling designs.** Thinning is well-posed for each design's nuisance target once it is
  stratified by the design (M4). The estimate and its variance are untouched, since only the
  nuisance training is thinned. The ladder: M5. The unit: m3.
- **Continuous longitudinal.** Refusing the refits is right. The single-fit treatment checks are
  supportable (m8).

## Open questions: recommendations on merit

| Q | recommendation | Eric's call or technical |
| --- | --- | --- |
| Q0 | (a) two PRs. D2 changes storage and needs no study. Fix the "disjoint" claim (m10) and the D2-before-X82 K ownership of the dose storage | technical |
| Q1 | Neither (a) nor (b) as written: route to `EPFit.nuisance_fit` (M7). Every check, the refit checks included, then reads a TMLE result whose nuisances are the curve's own. A check *on the EP curve itself* would need a limit law for the curve (EPL Section 5 proves rates only, `ep.py:36-40`) to give drift or the ladder a unit; it has none, so no check reads the curve | **Eric's call** (whether X130's TMLE-only scope covers EP, which `guide/science.md` calls TMLE-related) |
| Q2 | (a), storage plus the checks, and the ladder runs at a declared pair (M6). Not (b): a modified-treatment-policy redirect estimates another parameter with other nuisances | technical |
| Q3 | (b), narrowed: store out-of-fold treatment probabilities per decision-visit node, and ship calibration and Part C's per-node history test of the treatment mechanism now. The visit, death and censoring intensities wait for X131 Part C; the refit checks wait for X105 (d) (m8). It gives a confident-fail check where none exists, by the pattern already used for ATMLE | technical |
| Q4 | (b), amended: a CS ladder cell (P-ins-CS against P-ok-CS at 200 each, about 54 CPU-h), because the only existing CS measurement over-rejects (M3). Replace P-hSL's ladder line with an adaptive cross-fitted outcome regression (P-bSL) on 200 data sets, printed, with its direct simulation. `h` enters only multiplied by `b`'s error, so P-hSL's ladder repeats P-ok-M's. Users' fits are adaptive in `b`, and Part C's pilot showed that such a pipeline reads `rho > 1` often. The blip ladder stays a `flagged=None` reading with "not measured" | technical |
| Q5 | (a) with stratified design-unit thinning (M4), the two-phase roles (m4), the linearized unit (m3), and the ladder on two-phase and design I (M5). And (b): fix F-D1 now (n4) | technical |
| Q6 | (c), refits with the fitted working models frozen (M8) | technical |
| Q7 | (a), A4 stays in the A-series | technical |
| Q8 | (b), the point history test in Part D, with a C-S1-like cell on law L1 (about 1 CPU-h). The plan's own probe shows that the slope is blind to a reduced mechanism, and point fits are the most used. Apply m11 to CTMLE | **Eric's call** (it changes what the merged Parts A and B report on point fits); on merit, do it |

## Dependencies and budget

- **Dependencies are right.** Part C merges first (`units`, `history_test`, per-node dispatch).
  X131 Part A is optional. The X82 K and L overlap is noted.
- **Coordination.** D2 should own the dose-response storage that X82 K will reuse.
- **Budget.** It is about 17 CPU-h as declared. The arithmetic checks, and the probe rates for
  the redraws are consistent. With Q4 (b) as amended it is about 17 + 54 + 30 ≈ 100 CPU-h. Cost
  is not a criterion here.
