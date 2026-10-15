# X40 study design review: S1 `mtp-boundaries`, S2 `mtp-pricing` and `mtp-tuning`

Reviewer: Opus subagent, 2026-10-15. Worktree `/home/claude/x40-studies`, head `d13e8e75`
(library at `77e0e6d`). Inputs: `X40-plan.md` rev 3.1 sections 5 and 9, the three plan reviews,
`X40-impl-review.md`, `X40-progress-studies.md`, the study modules and the R runners.

## Verdict: fix, then run pilots

Two controls cannot show the failure they target, and the declared learned density cannot fit
the law it is scored on. Fix these before any pilot. The rest is cheap to fix before the run.

| severity | count |
| --- | ---: |
| blocker | 2 |
| major | 8 |
| minor | 8 |
| nit | 2 |

Probes (all under 5 minutes, one process, seeds outside every registered stream). Scripts and
logs are in `reviews/x40/design-review/`:

| probe | what it fits |
| --- | --- |
| `s1_pairs.py 20 2000` -> `s1_pairs.log` | 20 paired draws of each S1 necessity pair at n = 2,000 |
| `s1_jac.py` | one draw: the ratio of the Jacobian control over the declared ratio, per node |
| `s2_density.py` | two law P draws at tau = 2: oracle ratio against the 320-bin `SplineHazard` ratio |
| `s2_pairs.py` -> `s2_pairs.log` | 15 / 12 / 6 paired draws of `wrong_tau3`, `wrong_tau5`, `split_tau3` |

In the tables, "SE" is the declared arm's mean reported SE and "own SD" is the arm's own
empirical SD, which is the scale `bias_discriminated` reads (`inference.py:168-194`).

## Blockers

### B1. The S1 Jacobian control cannot fail

Evidence. `s1_pairs.log`, `jacobian_necessity`: displacement `-0.0004` SE, per-draw SD `0.08` SE
(MC SE of the mean 0.018). Control bias `-0.249` SE, declared `-0.249` SE. `s1_jac.py`: the
control's node ratio over the declared one has quantiles `0.802 0.814 0.857 0.941 1.088`
(1%, 10%, 50%, 90%, 99%) at node 1, and `0.802 ... 1.156` at node 2.

Cause. P3 `a -> u (a/u)^0.8` has inverse slope `1.25 (b/u)^0.25`. Over the assigned mass this
is nearly constant (0.80 to 0.95 after inversion). A constant factor on the clever covariate
(or on the weights) is absorbed by the fluctuation parameter, so only the small variation is
left. The smoke's "-0.0062 against -0.0069" is this effect, not a single-draw artefact. The
patch itself works (`test_the_jacobian_control_drops_the_slope_only`).

Remediation. Redesign P3 so the Jacobian varies strongly over the assigned mass. Examples: a
power of 0.5, or a map whose slope changes by a factor of 2 or more between the lower and upper
halves of the mass. If the wrong outcome's error does not track the slope, also make it do so.
Then compute the control's limit before declaration (quadrature, or the paired pilot of M2) and
require power at least 0.90 on the control's own SD. Keep the P3 positive calibration cell on
the new map.

### B2. S2 noise controls are sized to the oracle SE and cannot leave the band on the learned-density arms

Evidence. `mtp_pricing_properties.py` `_ORACLE_SD`/`NOISE_SD`. The docstring says the pilot
"replaces it with the oracle arm's mean reported SE". The noise control adds noise of SD
`k s`, where `s` is the arm's own SD. Its ratio is `rho / sqrt(1 + k^2)`. At R = 6,400 the
upper 99% end must be below 0.93, which needs a ratio of at most 0.906, so `k >= 0.47`. The
smoke reports learned-density SEs of 0.030 / 0.078 against oracle SEs of 0.0155 / 0.035
(tau 2 / 5), so `k = 0.52` / `0.45`. `s2_density.py` reads 0.0545 and 0.0315 against 0.0166 at
tau 2 (`k = 0.30`, 0.53). At `k = 0.45` the ratio is 0.912, its upper end is 0.936, and the
control is red with probability above 0.5. A red control blocks the merge under the declared
reading. Any arm whose SD exceeds about 2.1 times the oracle's has the same problem.

Remediation. Set each arm's noise SD from its own pilot (`sqrt(n)` times the arm's empirical
SD, times a factor of at least 1). Write that in the docstring and the design test. Law Q
already uses each arm's own SE, and S1 uses the efficiency bound of near-efficient oracle arms,
so neither needs a change.

## Majors

### M1. The declared learned density ignores the history-dependent support

Evidence. `s2_density.py`, two draws at tau = 2:

| region of `[l(h), u(h)]` | oracle ratio mean | `SplineHazard` ratio mean |
| --- | ---: | ---: |
| bottom 10% (exact ratio 0: no preimage under `1.12 a`) | 0.000 | 0.117 to 0.166 |
| top 10% (held region) | 2.49 to 2.54 | 3.58 to 4.14 |
| cumulative ratio, max | 7.3, 8.8 | 195.1, 52.9 |
| reported SE | 0.0166, 0.0167 | 0.0545, 0.0315 |

Cause. `SplineHazard` reads the bin position over the pooled range `[4, 10]`, and its history
term is linear. The support is `[4 + 2 L_t, 8 + 2 L_t]`. The hazard cannot reach 1 at
`u(h)`, and it gives mass to `b / 1.12 < l(h)`, where the declared support says the density is
0. The library's density layer also reads only the global grid (`learners/density.py:345-386`),
so the declared `Support` never truncates a learned density. So the 2x SE is a structural
misfit, not a single-draw artefact. A pilot would spend about 19 CPU-h (2,000 x 34.5 s) to
declare three cells `reporting`.

Remediation, before the screen. Declare the hazard on the support-relative position
`(a - l(h)) / (u(h) - l(h))`, with the `L_t` interaction on the full basis. Or have the
library truncate and renormalize a learned density to the declared support (a library change,
with a fast-tier witness). The progress note "Library changes needed: None" then changes. The
learner is still declared before any pilot, so this is not a post-verdict change. Record it in
the declaration commit.

### M2. The necessity pilots are on the wrong scale and too small

Evidence. `necessity_pilot` (S1 `mtp_boundaries_properties.py:494-525`) and
`classifier_split_pilot` (S2) standardize the control's bias by the declared arm's SE.
`bias_discriminated` standardizes by the control's own empirical SD. `s1_pairs.log`, `atom`:
0.56 by the declared SE but 0.38 by its own SD, which gives power 0.94, not 1.00. With 8 draws
at n = 8,000, the MC SE of the standardized bias is about `0.5 / sqrt(8) = 0.18`. Power 0.90
needs `|delta| >= 0.25 + (2.576 + 1.28) / sqrt(1000) = 0.372`, so the pilot cannot separate a
powered pair from an unpowered one.

Remediation. Standardize by the control's own SD in both pilots, and compute power from that.
Read the displacement from paired draws, which have low noise (0.08 to 1.1 SE per draw here).
Use at least 100 paired draws at n = 2,000 (S1 cost: about 0.15 CPU-h per pair), or derive the
limit by quadrature.

### M3. Two S1 pairs are not shown to be powered

Evidence. `s1_pairs.log` (20 draws):

| pair | control bias / own SD | MC SE | power at the point estimate |
| --- | ---: | ---: | ---: |
| branch | -0.34 | about 0.25 | 0.61 |
| atom | 0.38 | about 0.22 | 0.94 |
| ratio (unit) | 1.23 | about 0.2 | 1.00 |
| jacobian | -0.19 (equals the declared arm) | | 0 (B1) |

Remediation. Run M2's pilot before declaration. If branch or atom is below 0.90, redesign it
before declaration as the plan (5.2 item 5) requires. For example, use a wrong outcome whose
error is larger on the dropped branch's image, or a larger atom preimage share. The rule moves
no margin.

### M4. The `classifier_split` fallback is broken, and the screened learner predictably cannot leak

Evidence.
- `classifier_split_pilot(alternative=True)` mutates `SCREENED_CLASSIFIER[3]` in the parent.
  `map_parallel` uses joblib's default loky workers (`utils/parallel.py:46`). These workers
  re-import the module, so with `--jobs > 1` they fit `quadratic_logistic`. The parts are still
  labelled `split__boosted_depth4`.
- `SCREENED_CLASSIFIER[3]` also drives every other tau = 3 classifier cell: calibration,
  revenue, both cross-fit cells, DR and ratio necessity. So declaring the alternative for the
  split pair silently switches six cells to an unscreened learner.
- `s2_pairs.log`, `split_tau3` (6 draws): displacement `0.026` SE, per-draw SD 0.17, so it is
  inert. A parametric classifier with about 20 coefficients cannot memorize a unit's other
  block. The smoke reading is the expected result, not a one-draw artefact.

Remediation. Give the split pair its own classifier setting (`SPLIT_CLASSIFIER`), passed as an
argument and not through a global. Run the 400-draw pilot with the depth-4 alternative first.
If it is also inert, which is likely (`min_samples_leaf=50`, L2 1.0), take the declared exit:
no registration, and the fast-tier-only sentence. Note: `boosted(4)` with `min_samples_leaf=50`
also limits memorization, so the "more local" alternative may not be local enough to show a
leak. That is acceptable under the declared exit.

### M5. The positive arms of the S2 pairs have no pilot

Evidence. The learner screen reads only the correct-outcome calibration cell. The pair
positives use the wrong GLM, where the classifier's error enters the bias directly. In
`s2_pairs.log` (MC SE in brackets):

| positive arm | bias / SE | bias / own SD |
| --- | ---: | ---: |
| `split_tau3` unit folds | -0.95 (0.37) | about -1.0 |
| `wrong_tau3` (= DR positive) | -0.30 (0.16) | about -0.5 (0.26) |
| `wrong_tau5` | +0.16 (0.29) | |

`bias_equivalent` needs about `|delta| <= 0.17` own SD for power 0.90 at R = 1,000. Nothing in
the scaffold computes `equivalence_power` for these arms. It is used only in a unit test.

Remediation. Pilot both arms of each pair: 200 to 400 paired draws (about 0.2 CPU-h at tau = 3
one-fold). Require equivalence power at least 0.90 for the positive and necessity power at
least 0.90 for the control. A positive that fails is a design or learner finding, diagnosed
before declaration. Do not discover it in the run.

### M6. The plan's kernel-bias check (m5) is absent

Evidence. Plan 2.5, lines 405-412, requires the kernel expectations of `dPhi_n`, `f_t` and
`J_t` by quadrature at n = 2,000 before the pilot, with the undersmoothing rule. The scaffold
has no such test. `grep -n "bandwidth\|Silverman"` finds nothing in the tuning modules or in
`test_mtp_pricing_design.py`. The node-1 derivative test runs at n = 10,000 with 10%
tolerance (`test_mtp_pricing_design.py:273-290`). It is not a 1% check at n = 2,000. The
review m3 condition (`m_t` consistent near the boundary, `tuning.py` after 9074a8ee) makes this
check load-bearing for the six law Q cells.

Remediation. Add the quadrature test and the declared rule before the law Q pilot.

### M7. Under `reporting` the merge gate is prose only

See the answer on gated versus reporting below. Remediation: make the gating cells a
machine-checked list.

### M8. The declared quadratic logistic does not converge

Evidence. `s2_pairs.log`: `lbfgs failed to converge after 2000 iteration(s)` on every
`QuadraticLogistic` fit (design `[a, a^2, h, a h, 1{piece}]` unscaled, `C = 1e6`). The
screened ratio then depends on the iteration cap. The "declared classifier" is not a
well-defined estimator.

Remediation. Standardize the design inside the learner (or use `newton-cholesky`), and confirm
convergence in the design test before the screen.

## Minors

| id | finding | evidence | remediation |
| --- | --- | --- | --- |
| m1 | R runners call `lmtp_mtp_tmle` and `lmtp_sdr_with_folds` outside `study_stage`. An lmtp error is then fatal, not a recorded failure under the failure bound. Plan 5.4 requires the wrapper. Neither runner has a warning handler, so the "handler raises `study_fatal_error`" check passes vacuously | `mtp_boundaries_runner.R:33-44`, `mtp_pricing_runner.R` `fit_plan`; `grep study_stage` finds no new runner | wrap `fit_plan` in `study_stage(sprintf("%s %s", scenario, label), ...)` |
| m2 | The 18-arm pooled `R` lives in two independent literals (`mtp_pricing_properties.CALIBRATION_REPLICATES`, `mtp_tuning_properties.CALIBRATION_REPLICATES`). `pooled_replicates` refuses anything but 18 arms, but the screen can declare density arms `reporting` | `mtp_pricing_properties.py` `POOLED_ARMS`, `pooled_replicates` | one source of `R` for both records and a design test that asserts it; state whether a `reporting` arm stays in the pool (recommend: out, with `POOLED_ARMS` read from the declared positives) |
| m3 | The learned-density cells use a correct outcome model. They measure interval calibration with a learned density, not the density's consistency. Plan section 6 would replace the docs sentence on that basis | plan 6 row 1; 5.3 cell table | state the claim as calibration under a correct outcome, or add a DR cell with the density (about 6 CPU-h) |
| m4 | `default_density_tau2` uses `SplineHazard` at the default bins, not the package default learner. Its seeds come from `property_sample`, not `diagnostic` | `_default_density_row` | name it "the declared hazard at the default bins" or use the default learner; move it to the `diagnostic` stream |
| m5 | `chunk_lines` defaults to 64,000. That is 8 S1 replicates (8,000 lines) and 5 S2 replicates (12,000 lines) per read, with one carried. The chunk passes "several replicates", but it caps the local workers at 4 to 7 per chunk | `study_harness.R:939-1006` | pass `chunk_lines = 256000L` |
| m6 | Declare whether cells pre-declared `reporting` still run at full `R`. The three density arms cost about 61 CPU-h at 6,400 | `_CALIBRATION_SECONDS` | run them at the pilot's draws, or declare full `R` explicitly |
| m7 | The population-truth control's expected ratio has no design test. Only the term-dropped control has one | `test_the_derived_controls_expected_ratio` | add the fold-average analogue |
| m8 | Review remediation `79aa6b65` changes `tests/law_q_tuned.py`. It adds a node-2 floor split to the variance quadrature. It does not change truths or estimates. The expected ratios 0.612 / 0.832 may move in the third decimal | `git diff 48807eaf^ 705157d2 -- tests/law_q_tuned.py` | re-run the design tests after the merge with remediation |

## Nits

- n1. The S1 unit-ratio control's SE of 0.0007 is not a flaw. With ratio 1 on both arms of a
  contrast, the `Y` terms of the curve cancel. The control's own SD is 0.011 and its bias is 1.23
  own SD (`s1_pairs.log`). Its `covered` and `rejected` columns are meaningless, so do not
  publish them as coverage.
- n2. The tau = 3 DR pair and the `ratio_necessity` tau = 3 pair are the same two fits on
  independent streams. See the answer below.

## Answers to the pointed questions

**Gated versus reporting.** `reporting` at the record level is right, but only with a
mechanical gate. `gated` aborts publication of the whole record on any red
(`regenerate.py:1402-1408`). Each record holds rows the plan pre-declares `reporting`:
- S1: the margin-read atom pairing rows and the five-fold rows;
- S2: the density cells if the screen fails, and the default-density row;
- all three: the brief's finite-sample-red-with-owner path.

A `gated` record cannot carry these, and one red would discard a 170 CPU-h run. Eric's rule
needs the Python properties to pass. So add a declared `GATING_CELLS` per module and a fast-tier
test that reads the committed summary. The test fails on any red gating cell that lacks an owner
row satisfying the three-condition reading. These cells must gate:

| study | gating cells |
| --- | --- |
| S1 | 7 calibration positives and their 14 derived controls; 4 necessity pairs (both arms and the displacement); the Python truth rows of the primary scenarios |
| S2 `mtp-pricing` | oracle tau 2, 3, 5; classifier tau 2, 3, 5; revenue; both cross-fit cells; each cell's two controls; the DR pair; `ratio_necessity` tau 3 and 5; `classifier_split` only if registered; the density cells only if the screen qualified them |
| S2 `mtp-tuning` | all 6 positives and their 3 derived controls each |

Reporting only: the default-density row, the margin-read and five-fold paired rows, and every
pending lmtp row.

**The four smoke risks.**

| risk | reading | action |
| --- | --- | --- |
| 320-bin density at about 2x the oracle SE | design flaw: the learner ignores the declared support | M1, fix before the screen |
| S1 Jacobian control barely moving | design flaw: a near-constant factor is absorbed by targeting | B1, fix before the pilot |
| unit-ratio SE of 0.0006 | not a flaw: the `Y` terms cancel; the control is strongly discriminated on its own SD (S1 1.23; S2 10.4 and 16.2) | none (n1) |
| `classifier_split` barely moving with the quadratic logistic | predictable: a parametric learner cannot memorize; confirmed inert at 0.026 SE | M4; the fallback code is broken, fix it or take the declared exit |

**The S2 split into two records.** The split does not break the pooled rule or the family-wise
probability. The family-wise probability is a statement about the 18 positive cells passing at
one common `R` from one pilot. Record boundaries do not enter it. It needs three conditions:
- one `R` for both records (m2);
- both pilots at P = 2,000 (true today);
- the per-arm screen applied to the 18 together (true in `pooled_replicates`).

The merge gate must also require all 18 positives across both records (M7).

**The separate tau = 3 streams for DR and ratio necessity.** They cost no power, because each
family has its own 1,000 replications. Independent streams make the two verdicts independent,
which is cleaner than reading two rules off one stream. They cost 1,000 extra tau = 3 pairs,
about 0.42 CPU-h. `BUDGET` carries both (`_PAIR_SECONDS` `dr_tau3`, `wrong_tau3`), so the cost
is accounted for. The DR control passes the `UNION_MODEL_SE_BAND` screen: own SD over reported
SE is 0.93 (`s2_pairs.log`). No finding.

**Pilot sizes and the screen.** Keep 3,000 per arm for S1 and 2,000 per arm for S2. Pilot and
run costs both scale with the fit time, so the optimum barely moves. In CPU-h:

| study | 2,000 per arm | 3,000 per arm | 4,000 per arm |
| --- | ---: | ---: | ---: |
| S1, at 0.81 s per fit | 15.1 | 14.8 | 15.1 |
| S2, at 70 s per 18-arm replicate | about 163 | about 167 | |

Keep the 2,000-draw screen for the classifiers (pass probability 0.997). Do not run the density
part (about 19 CPU-h) until M1 is fixed. Run the cheap pair pilots (M2, M5) and the split pilot
(M4) before the expensive calibration pilot. They decide the redesigns.

**Project-memory checks.**

| check | result |
| --- | --- |
| `draw_and_fit` returns `replication.PhaseResult` | no finding (all three modules) |
| every R call in `study_stage` | finding (m1) |
| R warning handlers raise `study_fatal_error` | no finding: there are none |
| `chunk_lines` holds several replicates | no finding (m5 on parallel width) |
| `float_precision="round_trip"` | no finding (`mtp_study_tools.py:255`; `regenerate.py:963`) |
| results saved in parts | no finding (`run_in_parts`, atomic rename, resumable) |

The seeds are new and the pilot streams are disjoint from the study streams. No finding.

**Remediation 1 (`48807eaf..705157d2`).** No commit changes a quantity the studies measure:
- B1 touches only `msm=`;
- M3 refuses a tuned cap at an atom node, and no study cell combines the two;
- m3 adds text only, but it states the condition the law Q cells rely on (M6);
- M1 refines the law Q variance quadrature (m8).

## Other checks with no finding

- S1 laws B and B': shares and bounds by quadrature in the design test, and truths at
  `1e-10`.
- S2 law P: binding shares at every node, and MC truths with SE at most 4.8e-5. That is below
  0.1 times the bias margin of about 0.005.
- The arm-pooled rule's model and the per-arm screen. The coverage half of the rule does not
  bind at R = 6,400.
- The term-dropped controls: expected 0.612 and 0.832 give an upper end of at most 0.856 at
  R = 6,400.
- The ratio-necessity controls (S1 p2, S2 tau 3 and 5) are strongly powered.
