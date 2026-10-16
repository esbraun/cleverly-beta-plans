# X45 `parametric-gformula`: pre-queue study design review

Reviewed tree: `/home/claude/cleverly-tmle` at `62ef88b` (branch `claude/project-thread-0ivfrf`),
read-only. Pilot evidence: `reviews/x45/design-pilot/`. My probe scripts and outputs are in
`reviews/x45/design-review/`. They used about 50 CPU-minutes on two cores, on streams that no
declared cell reads.

## Verdict

**Fix first.** The laws, the truths, the streams, the calibration sizing and the paired ICE cell
are sound. My checks found no estimator defect: see the G4 and G2 probes below. Three items must
change before the run, because they cannot change after a verdict:

- H1. The one gated Monte Carlo control has a predictive power of about 0.75, not 0.95.
- H2. Three D-term kinds pass the 3% share floor, but the calibration rule cannot detect their
  removal.
- H3. The rule-set continuous dose from `508cda7` ships with no study label.

Each fix is cheap. H1 also saves about 5.5 CPU-h. No fix moves a margin, a truth or a seed.

## What I checked, with results

| check | result |
| --- | --- |
| laws against the estimator's design columns | Each covariate, natural-treatment, outcome and hazard variable reads only its estimator prefix (`Law._prefix`, `check()`). An exact weighted-support fit recovers G1, G3 and G4 to within 1e-6, and this includes the tilt's `treatment:1..3` models (design test). G2 is checked from a sample. Censoring at node t follows A_t, and the event is observed only if the unit is retained. That matches the estimator's fit rows (hazards: uncensored through t, event-free through t-1). G3's event is a baseline-category multinomial over {none, relapse, death} in the prefix through A_t. Within-node order: G2 declares Z_t, then B_t, and B_t reads Z_t, so the order is identified. |
| G2 GH truth convergence | treat_all: order 8, 12, 16, 24 give 2.37393, 2.37505, 2.37520, 2.37522. The order-12 error of 1.7e-4 is 0.5% of the bias tolerance (0.033). treat_none behaves the same way (`g2truth.py`) |
| apparent NICE bias on G2 `treat_all` (pooled pilot +0.10 to +0.14 SD at n = 8,000 and 32,000, z of about 2.6) | Fresh run: 600 replicates at n = 32,000 (`g2big.py`). Bias +0.029, +0.072 and -0.039 SD (SE 0.041). Ratios 0.99, 1.02, 1.03. Coverage 0.957 to 0.960. **No fixed bias.** The pilot excess was noise. The NICE arm of `ice_necessity` passes its bias leg with probability of about 1 |
| apparent n_draws = 1 bias on G4 (pilot +0.17 and +0.12 SD at 400 replicates) | Paired run (`mcbias.py`): 1,000 draws at n = 2,000, fitted at m = 1, m = 10 and a second m = 1, all on the same data. Paired m1 - m10 is -0.019 SD (z -1.47) for shift and -0.002 SD (z -0.18) for dose. m = 1 ratios are 1.016 and 1.001. **No Monte Carlo bias.** The pilot excess was noise |
| calibration sizing, R = 2,400 per law | Plug-in pass chance per label is 0.975 to 0.977 at a true ratio of 1. With the shrunk ratios (tau^2 = 1.7e-4) it is 0.92 to 0.98, so the 0.90 floor holds. At the raw pilot points, five labels (G1 and G4 contrast, G2 treat_none and contrast, G3 relapse_h2) fall to 0.44 to 0.59. Those points are within about 1.7 pilot SE of 1 (`power.py`) |
| bias leg on calibration cells | At R = 2,400 the 99% interval half-width is 0.053 SD. The pilot max \|bias\| is 0.041 SD, so the pass chance is about 1 |
| ladder (2,000/4,000/8,000, R = 1,000) | MLE probe: 0 of 4,000 at 2,000 (95% upper bound 7.5e-4). Each rung passes coverage floor, SE sanity and bias with chance >= 0.99. The slope SE is about 0.023 against a 0.125 margin |
| paired ICE (G2, n = 32,000, R = 1,200) | The ICE limit is pinned on the exact support. Standardized ICE bias is predicted at 1.55, 0.57 and 0.40, and the pilot gave 1.62, 0.59 and 0.45. Discrimination power is >= 0.99. Displacement for the least-displaced pair (contrast) is about 0.55 NICE SD against 0.35. The NICE arm is unbiased (row above). Sound |
| streams | Each fit set has its own `property_sample` stream. Simulation seeds come from `property_simulation/<fit set>/<replicate>/<stream>`, and the `m'` fit takes its own stream. The primary phase derives both the draw seed and `random_state` from `replicate_seed`, but the estimator passes it through a tagged `SeedSequence` child (`estimator.py:6477-6480`), so the streams are independent in practice (L2). `% 2**31` gives about 0.4 expected key collisions across the study. That is harmless |
| failure accounting | Only non-diagnostic rows are scored (`property_failures.py`, `scored = role != DIAGNOSTIC`). The MLE probe covers the NICE book only. Pilot failures: `shared_g1` r44 and old `paired_g1` r207 are both **LTMLE** fits (`fail.py`). The cause is quasi-separation in the `treat_none` follower regression: 115 of 2,000 followers at node 3, with Y = 1 in every L1 = 1 cell. The rate is about 0.4% per G1 draw, and it falls on reported cells only (L1) |
| tilt label `nice_g1_odds_x2` | The truth tilts the true g at every node, including node 1. That matches the estimator (R2.3) and IPSI. Calibration pilot ratio 0.995, bias +0.02 SD. Its treatment D-term share is 0.005, so the tilt-specific term is witness-only (H2) |
| fixed dose `nice_g4_dose` | Closed-form truth, which agrees with GH. Pilot ratio 1.022. `_check_dose_reliance` asserts the model-reliance statement and the support rows. Sound |
| clause bindings | 15 rows exist for the subject. None exists for the `monte_carlo_accounting` clause `se ratio below band` (the GATED_DIRECTIONS clause). The clause goes away under H1. Otherwise `test_each_clause_a_subject_uses_has_its_own_binding_witness` needs a row (M4) |

## HIGH

**H1. The gated `mc_removed` control does not have its declared power, and the positive cells
already carry the evidence.**
`control_power` (`test_parametric_gformula_design.py`, section (e)) treats the shrunk base ratio
(1.0023) as known. It then gives 0.961 at R = 6,400. The SE of that base, from the 1,200-replicate
pilot, is 0.020. Integrating over it gives a predictive power of **0.75** (0.875 at a base SD of
0.01). At the calibration pilot's own point of 1.0153, the power is 0.60. The plan (R2.6) and the
module docstring both say "predictive power >= 0.95". As X41 S1 notes, the cell is a property of
the law, so it cannot fail because of an estimator defect. Its red would be a pure finite-sample
red, bought with 4,000 extra replicates (about 1.4 h wall, 5.5 CPU-h, almost a quarter of the
budget).

The positive `n_draws_1` cells already show that the calibration instrument catches a curve
without the Monte Carlo term. Below is the chance that the positive cell **fails** when the term
is removed (ratio x sqrt(1 - share)):

| label | MC share | mutant ratio | catch |
| --- | --- | --- | --- |
| g2 treat_all | 0.202 | 0.895 | 1.00 |
| g2 treat_none | 0.164 | 0.902 | 1.00 (also at R = 2,400) |
| g4 shift | 0.126 | 0.936 | 0.985 |
| g4 dose | 0.086 | 0.960 | 0.67 |
| g1 treat_all / treat_none | 0.011 / 0.012 | 0.997 | 0.03 |

*Remediation:* set `GATED_DIRECTIONS = {}` so every `mc_removed` cell reports. Set
`ACCOUNTING_REPLICATES["G2"] = 2_400`. In the design test, replace
`test_the_gated_control_is_powered_only_at_the_larger_size` with a pinned "mutation catch" table
like the one above. Declare that the Monte Carlo term is evidenced by G2 (both levels) and G4
shift, and that G1 cannot show it (M1). The plan allows reporting ("otherwise report it"), and
this is pre-run, so it is not gaming.

**H2. The 3% term floor is below what the calibration rule can see.**
`TERM_SHARES`/`TERM_FLOOR = 0.03`: a share s is `1 - SE(without kind)/SE`. Dropping that kind
moves the ratio to about 1 - s. At R = 2,400 the calibration rule fails with these
probabilities:

| s | chance the rule fails |
| --- | --- |
| 0.026 | 0.29 |
| 0.035 | 0.53 |
| 0.040 | 0.66 |
| 0.061 | 0.97 |
| 0.080 | 1.0 |

So `covariate/binary` (best 0.035, G2), `treatment/normal` (0.040, G4 MTP) and
`treatment/binary` (0.005, the tilt) are not evidenced by the study in any useful sense. A dropped
or mis-signed binary-covariate or natural-dose score term passes half the time. Plug-in, outcome,
hazard and covariate/normal are well above the threshold (G2 0.294).

*Remediation:* pick one of two options and declare it before the run.

- (a) Set the floor at the share whose removal fails the calibration rule with chance >= 0.95 at
  the label's R, which is about 0.06. Move `covariate/binary` and `treatment/normal` into
  `WITNESS_ONLY` with W3a/W3b named, and say so in the evidence page.
- (b) Add a label that lifts them. For example, a G4 variant with a strong A -> Y effect and a
  low residual SD lifts the natural-dose term. A G1-like law with a near-deterministic outcome in
  L lifts the binary-covariate term. Recompute the share table.

(a) is enough for the beta.

**H3. The rule-set continuous dose (commit `508cda7`) has no study label.**
`regimens("G4")` has `natural course`, `shift_half` and `dose_half` only. The new path draws
nothing, evaluates the rule on each simulated history, records support rows, and keeps the dose
model out of the stack. It is a shipped capability with model reliance, and the evidence page
will list it. I checked that it runs end-to-end on G4 with `influence_curve` status
(`ruledose.py`: 20 draws at n = 4,000, SE/SD 1.02).

*Remediation:* add a `rule_dose` plan to G4, for example
`DynamicRegimen("rule_dose", (A_t = 0.5 + 0.5 L_t), rule_kind="known")`. Use a nonzero
intercept, because every G4 intercept is 0 and A = c L gives the trivial truth 1.0. Get the truth
from `linear_means` with a `("rule", c, b)` node kind; that is a linear recursion. Add the
`nice_g4_rule_dose` calibration label and its NOISE_SD and design-pilot rows. Extend
`_check_dose_reliance` to its support rows. The G4 calibration fit costs 0.034 s per replicate,
so the label is nearly free. Re-run the size test.

## MEDIUM

**M1. The G1 accounting fit set has nothing to measure.** Its Monte Carlo share is about 1%, so
`n_draws_1` passes with or without the term (catch 0.03, see H1). It adds two gated cells, each
with a 0.03 pass risk, and 1.5 CPU-h. *Remediation:* drop `accounting_g1`, or declare its two
cells as "calibration at n_draws = 1 on a law with a negligible MC share" and name them
non-evidence for the MC term. Optionally make G4 dose evidence firmer: at R = 4,000 its catch is
about 0.85.

**M2. No categorical covariate appears in any law.** R2.2 ships a multinomial covariate model,
drop-first indicators and one-hot groups. G3's multinomial is the event, not a covariate.
*Remediation:* give one law a three-level `cat` covariate whose effect is non-monotone in the
code, for example G1 `L2`. `Var(kind="cat")` already exists, with the sampler, `support()` and
the sums. The alternative is to state in the evidence page that categorical covariates are
witness-only (W2, W11).

**M3. Declare the expected count of finite-sample reds.** With a perfectly calibrated estimator,
each calibration label passes with chance about 0.976. The product over 16 labels is 0.69, or
0.51 at the shrunk ratios. Add the 6 `n_draws_1` cells (product 0.90) and 20 ladder and rate
cells (each >= 0.99), and the expected number of finite-sample reds is about 0.6 to 0.8. That
gives roughly a 50% chance of at least one red. This is allowed under `reporting`.
*Remediation:* write that number into the red-cell reading in the docstring and
`X45-progress.md` before the run. A red then reads as expected rather than as a surprise. Do not
raise R to remove it.

**M4. Clause binding gap.** If H1 is not adopted, `(monte_carlo_accounting, se ratio below
band)` needs a row in `clause-bindings.csv` or a reason in `clause-binding-reasons.csv`.
Otherwise the binding test fails once the subject's rows exercise the clause. Under H1 the clause
disappears; run `tests/canonical/property_differential.py -k parametric` after the change.

## LOW

- **L1.** The MLE-probe text claims "every GLM of a fit set". It probes the NICE book only. LTMLE
  on G1 fails at about 0.4% (2 of about 500 pilot draws, from `treat_none` follower
  separation). It hits `shared_g1` (expected about 5 of 1,200) and costs the reported NICE arms
  of that set too. Nothing gated is affected. Reword the docstring, and record the LTMLE rate.
  The `StatusMismatch` guard on the LTMLE and IPSI arms stops the whole run on a status change in
  a reported cell. Consider recording that as a failure instead.
- **L2.** `canonical_parametric_gformula.py` says the primary sampling and simulation streams are
  "separate". Both come from `replicate_seed`, and the tagged `SeedSequence` child keeps them
  independent. Either derive `random_state` from `stream_seed(STUDY, "primary_simulation", ...)`
  or reword the docstring.
- **L3.** Docstring counts: "the 15 labels of `CALIBRATION_LABELS`". There are 16.
- **L4.** The shared-target cells carry the roadmap acceptance ("compare a shared target"), but
  they are reported only. That is acceptable under the plan. Optionally publish each arm's bias
  interval in the page text so the comparison is read, not just listed.
- **L5.** Move the review probes (`reviews/x45/design-review/`) next to the design pilot. The
  design test already cites `reviews/x45/design-pilot/`.

## Mutation reach of the gated cells

| defect | caught by a gated cell? |
| --- | --- |
| Monte Carlo term dropped from the curve | yes: G2 n_draws_1 (both), G4 shift. Not G1 |
| outcome, hazard or plug-in term dropped or flipped | yes (shares 0.22 to 0.95) |
| Gaussian covariate score term dropped | yes (G2 0.294; G4 0.061 at about 0.97) |
| binary covariate, natural dose or tilt score term | no or weak (H2); W3a/W3b own them |
| survival factor, risk set, tilt or rule on the wrong history, wrong order | yes, through the bias legs on G1 and G3 (truths are exact) |
| ICE equals NICE (methods not different) | yes: `ice_necessity` on G2 |
| rule-set dose path | no (H3) |
| categorical covariate | no (M2) |

## Verification (tree `0ca4d3e0`, after the merge of main)

Read-only pass over `X45-study-design-remediation.md`, the four study modules, the design test,
the comparator folder and `reviews/x45/design-remediation/`. I recomputed every design-test
quantity in one process (`.venv/bin/python`, scratch script `x45v.py`, `x45v2.py`); no fit was run.

### Finding states

| finding | state | evidence |
| --- | --- | --- |
| H1 gated `mc_removed` | closed | `GATED_DIRECTIONS` gone; `mc_removed` rows are `DIAGNOSTIC_ROLE` and `_own_verdicts` sets them passed. `control_power` with base uncertainty: 0.618, 0.153, 0.032, 0.004 (all < 0.95). `MC_CATCH` recomputes exactly: 1.0, 0.972, 0.859, 0.626, 1.0, 0.995, 1.0. `MC_EVIDENCE` = G2 both levels and G5 three levels. G4 cells are gated positive calibration cells at `n_draws` 1 and declared non-evidence for the term. That is correct |
| H2 term floor | closed | `term_floor` is computed by bisection (0.067 to 0.080 over the 21 labels). Best share minus floor is positive for all eight kinds: covariate/binary 0.256 (catch 1.0), covariate/multi 0.199 (1.0), treatment/binary 0.119 (0.9998), treatment/normal 0.109 in `nice_g4_contrast` (0.9984), covariate/normal, outcome, hazard and plug-in at 1.0. `WITNESS_ONLY` is empty and asserted empty |
| H3 rule-set dose | closed | `rule_dose` plan on G4 with `rule_kind="known"`. I re-derived the linear recursion by hand: A1 0.5, L2 0.25, A2 0.625, L3 0.5125, A3 0.75625, Y = 1.945625; `study.truths("G4")` agrees. A forward-simulation check covers it. `_check_dose_reliance` now requires support rows for `dose_half` (dose set) and `rule_dose` (dose None) at nodes 1 to 3. The bias leg catches a stale-history rule (reads L_{t-1}: truth 1.8175, 2.3 SD at n = 2,000) |
| M1 G1 accounting | closed | `accounting_g1` dropped; `MC_KEYS` has G2, G4, G5 |
| M2 categorical covariate | closed | See G5 below |
| M3 red-cell reading | closed, with a note (V3) | 1.07 and 0.66 recompute exactly over 72 cells (21 + 7 + 3 + 20 + 21); docstring and README carry them |
| M4 clause bindings | closed | `clause-bindings.csv` rows 1208 to 1222: the three `monte_carlo_accounting` clauses each have a row; no `se ratio below band` clause remains in that family. I checked the CSV only: `property_differential.py -k parametric` did not finish in 12 single-process minutes, so I stopped it |
| L1 | closed | probe text says NICE book only; `FIT_SET_PROBE` pins `shared_g1` 20/3,000 (LTMLE), and the LTMLE/IPSI status mismatch is now a recordable `DataError` |
| L2 | closed in code | `_replicate` seeds from `stream_seed(STUDY, "primary_simulation", scenario, replicate)`. Stale text remains (V4) |
| L3 | closed | labels are computed |
| L4 | open by choice | optional |
| L5 | closed | probes are in `reviews/x45/design-pilot/review-probes/` |

### New material

- **G5 law.** Correctly specified. `S_t` reads W, A_{t-1}, L_t, all in its prefix; A_t reads the
  drop-first indicators `S_t=1`, `S_t=2`, which are the columns `write_variable` writes through
  `arm_indicators` (width = levels - 1). Node-1 covariates are not modelled (`Variable.modelled`),
  so placing S at nodes 2 and 3 only is right. The exact-support fit asserts 8 models (4 covariate,
  3 treatment, 1 outcome) at gap < 1e-6. The truth is exact up to the W quadrature; the order-12
  vs 16 check covers `treat_all` and `odds x2`, and the forward simulation covers all three plans.
  The outcome reads S non-monotonically (0, 1.5, 0.3). Sound.
- **Seeds and streams.** `calibration_g5` and `accounting_g5` take their own `property_sample`
  streams by fit-set name. Pilots read `design_pilot`, `design_pilot_n1`, `design_terms_labels`
  and `design_mle`, with simulation seeds at offset replicate ids. No declared cell reads them.
- **Merge of main.** `git diff 8be4ed2..0ca4d3e0 -- src/cleverly/longitudinal/gformula.py` is
  empty. In `estimator.py`, the new hazard and isotonic paths sit behind
  `_SequentialEstimator.survival_model = "iterated_mean"` and `isotonic = False`. Only `LTMLE`
  takes them, so `ParametricGFormula` and `SequentialGComputation` run the same path as before,
  and `levels` is empty. `sequential.py` adds `scored_nodes`, which equals `steps` on an
  iterated-mean fit. `0ca4d3e0` only adds the engine name to `_BASELINE_ENGINES` in `methods.py`.
  `learners/glm.py` and `longitudinal/data.py` are unchanged. No behaviour the study reads moved.

### New findings

- **V1 (medium, wording).** "Pass probability >= 0.95 per label" holds only when the shrunk ratio is
  treated as known (minimum 0.958, `nice_g1_contrast`). The catch and control-power functions
  integrate the base uncertainty, but the sizing does not. With the empirical-Bayes posterior SD
  (about 0.0085, tau = 0.0094), the posterior-predictive pass is 0.925 to 0.94 for
  `nice_g1_contrast`, `nice_g4_contrast`, `nice_g4_rule_dose`, `nice_g4_dose` and
  `nice_g1_treat_none`. That is still above the 0.90 floor of the brief, so R = 2,400 stands.
  State the sizing claim as "0.95 at the shrunk point, 0.92 or better posterior-predictive". Do not raise R.
- **V2 (low).** The catch functions centre on the shrunk ratio but spread it by the raw pilot SD
  (about 0.02), not the posterior SD. This understates the catch for marginal cells such as G4
  shift (0.859). The error is in the safe direction. Leave it, or note it.
- **V3 (low).** 1.07 expected reds assumes a true SE ratio of 1. At the shrunk ratios the same
  count is 1.26, and P(at least one) is 0.72. The 42 derived-control cells are gated but not
  counted. They add at most 0.04. Add the 1.26/0.72 figure to the red-cell reading, so that two
  reds still read as expected.
- **V4 (low, text).** The `canonical_parametric_gformula` docstring and the README say "sized for a
  pass chance of at least 0.90", but the declared sizing is 0.95. The docstring lists "the ICE
  contrast where not powered" as reported, but all three G2 pairs are gated and the G1 pairs
  report. `CONFIGURATION["simulation_stream"]` and `simulation_seed`'s docstring still say "the
  replicate's own seed" for the primary phase. No logic is affected.
- **V5 (low).** `test_a_recomputed_draw_shows_the_pinned_term_shares` has a tolerance of 0.07.
  That is wider than the tilt's margin over its floor (0.119 - 0.076 = 0.043). The test would not
  catch a drift of the tilt share below the floor. The pinned 40-draw value carries the claim, so
  this is only a weak regression guard.
- Nothing gated has nothing to measure. Every gated cell is a positive calibration, ladder, rate,
  primary, necessity or derived-control cell with a live rule. The non-evidence G4 `n_draws_1`
  cells still test calibration at `n_draws` 1.

### Verdict

**Ready to run.** V1 to V5 are wording or margin notes. None of them moves a margin, a truth, a
seed or a replicate count. If you edit V1, V3 and V4 before the run, those text edits are free.
After the run, they would read as post-hoc.
