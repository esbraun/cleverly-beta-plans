# X33 study design: `survival-node-bounds` (phase 1, pre-queue)

Branch `x33-study` (local, not pushed), commit `1722aa9a`, on `origin/claude/project-thread-7ib1e3`
(8ab356f2) merged with `origin/main` (merge `aa59ec85`, no conflict). The declaration is
`X22-plan.md` II-3.4. Nothing is registered and no run is queued.

Intended location: `/home/claude/cleverly-beta-plans/X33-study-design.md`. The worktree
isolation refused that write, so this copy sits in the session scratchpad.

**Status: blocked before the declaration commit.** See section 7, item B1.

## 1. Files

| file | content |
| --- | --- |
| `tests/studies/survival_node_bounds_law.py` | the law, exact truths, iterated means, valid bounds, EIF and efficiency bounds, the 80-record exact frame, the sampler, the container |
| `tests/studies/canonical_survival_node_bounds.py` | the `StudyRecord` (`pending_reference="survtmle"`, #302 reason, `publication_policy="reporting"`), learners, `fit`, the exceedance readers, the primary runner, `PROPERTY_CELLS` |
| `tests/studies/survival_node_bounds_properties.py` | K, `reported_calibration`, W, C3, N; their verdicts and failure rules |
| `tests/unit/test_survival_node_bounds_design.py` | the design test: 18 tests, about 9 s |

The scratch scripts (pilots, sizing, smoke) are in the same scratchpad and are not committed:
`pilot_w.py`, `pilot_k.py`, `pilot_n.py`, `sim_calibration.py`, `check_seeds.py`, `smoke.py`,
`combined.py`.

## 2. Law and truths

| factor | law |
| --- | --- |
| `W1`, `W2` | independent Bernoulli(0.5). **Deviation D1**: the declaration names no marginal |
| `g(1 \| W)` | `expit(0.3 + 0.5 W1 - 0.4 W2)` |
| event hazard | `expit(-4.5 + 0.5 A + 0.6 W1 - 0.4 W2 + 0.1 t)`, t = 1..5 |
| censoring hazard | `expit(-4.0 + 0.2 A + 0.3 W1 + 0.15 t)`, applied after the event check at t; censoring at t = 5 is moot. Node t retains a unit with probability `1 - c_{t-1}`; node 1 retains every unit |

The truths are finite sums over 4 cells x 2 arms x 10 histories. The design test checks a
second route: the identified hazards of the exact observed law, then the product. The two
routes agree to 1e-14.

| parameter | truth | EIF SD |
| --- | --- | --- |
| F(3 \| 1) | 0.074861 | 0.3457 |
| F(3 \| 0) | 0.046443 | 0.3470 |
| RD(3) | 0.028418 | 0.4890 |
| F(5 \| 1) | 0.133619 | 0.4579 |
| F(5 \| 0) | 0.084109 | 0.4653 |
| RD(5) | 0.049509 | 0.6509 |

Exact-law fits of both declared models (weights on the 80 records) return every truth within
1e-3 SD at n = 2,000. The additive quasi-binomial Q is not saturated. Its exact-law
standardized bias is about 7e-4 SD.

## 3. Bounds

`l_t = 0`. Mean model: `u_t = f x max` over (a, W, horizon in {3, 5}, horizon >= t) of the
at-risk iterated mean. Hazard model: `u_t = f x max` over (a, W) of the true hazard.

| t | mean u_t, f = 1.5 | mean u_t, f = 1.1 | hazard u_t, f = 1.5 | hazard u_t, f = 1.1 |
| --- | --- | --- | --- | --- |
| 1 | 0.29909 | 0.21933 | 0.05336 | 0.03913 |
| 2 | 0.25480 | 0.18685 | 0.05875 | 0.04308 |
| 3 | 0.20404 | 0.14963 | 0.06466 | 0.04742 |
| 4 | 0.14566 | 0.10682 | 0.07114 | 0.05217 |
| 5 | 0.07823 | 0.05737 | 0.07823 | 0.05737 |

**Factor rule.** The unbounded mean fit left the 1.5 bounds on 5.1% of 800 pilot draws (MC SE
0.8%). That is below one half, so both factors drop to **1.1** (`BOUND_FACTOR`). Both factors
hold the truth (tested).

## 4. Cells

| family | cells | role |
| --- | --- | --- |
| P1, P2 | survtmle `method="mean"` / `"hazard"` pairings | comparator-pending (#302) |
| `interval_calibration` (K) | `{mean,hazard}_model_{f5_arm1, rd5}`, each with `shrunken_se_control` (0.70) and `noise_control`; exact-EIF efficiency band (0.90, 1.10) | gated |
| `reported_calibration` | `{model}_{f3_arm1, f3_arm0, f5_arm0}__reported` | diagnostic. **D2**: a new family name |
| `binding_witness` (W) | `{model}__binding`: exceedance share and moved share, each >= 0.5 | mean model gated; hazard model diagnostic. **D3** |
| `unbounded_fit` (C3) | `{model}_{f5_arm1, rd5}__unbounded`, with `rmse` and `bounded_rmse` | diagnostic |
| `bound_necessity` (N) | `f5_arm1__valid_bounds` (positive), `f5_arm1__excluding_bound` (control) | gated |

One calibration draw is fitted four times (bounded and unbounded, both models), so K, W and C3
read the same draws. Every row carries `converged`. `convergence_verdicts` fails a cell whose
unconverged share exceeds 1% (**D4**: the declared failure rule, written as a cell verdict).

The W readers work as follows. The mean model's exceedance reads the unbounded fit's targeted
predictions on each node's followers (`trained_on`). The hazard model's exceedance reads the
initial hazards of units at risk at their own arm. The moved share reads the largest
|bounded - unbounded| over the six parameters (**D5**).

**N** (**D6**). The declaration lowers `u_5` alone. At node 5 alone the exact-law limit of the
control is about 0.11 SD at n = 2,000. That is below the 0.25 margin, because the constant-H
fluctuation restores the arm-weighted mean. The built control lowers every node 1..5. Each
lowered bound sits `share = 0.5` of the way from the arm-1 at-risk mean of the true iterated
mean (horizon 5) to its maximum over W. A root needs the sampled follower mean to stay below the
lowered bound by several SDs, which forces a larger n:

| n_N, share | exact limit (SD) | sampled bias (SD) | worst root z | negative gaps | unconverged |
| --- | --- | --- | --- | --- | --- |
| 16,000, 0.3 | 0.894 | 0.92 | 2.22 | 4 / 200 | 4 / 200 |
| 16,000, 0.4 | 0.735 | 0.80 | 3.00 | 0 / 200 | 0 |
| **16,000, 0.5** | **0.585** | 0.71 | **3.71** | **0 / 600** | **0 / 600** |
| 8,000, 0.5 | 0.428 | 0.62 | 2.59 | 2 / 200 | 2 / 200 |
| 8,000, 0.6 | 0.333 | 0.54 | 3.14 | 0 / 200 | 0 |
| 8,000, 0.7 | 0.244 | 0.45 | 3.70 | 0 / 200 | 0 |

Chosen: **n_N = 16,000, share 0.5**. The SD comes from the intercept-only-g influence curve:
0.4709 / sqrt(16,000) = 0.003723. The pilot SD is 0.003585. The positive arm's sampled bias is
+0.086 SD (MC SE 0.041) at 16,000 and +0.19 SD (MC SE 0.07) at 8,000, which is a second reason
for 16,000. The peak memory of one N key is about 263 MB. **D7**: R4 named probes with
n <= 8,000.

## 5. Design numbers

| item | value | source |
| --- | --- | --- |
| n rule | **2,000**. Expected events by visit 5 (arm 0, arm 1): 1,000: 30.8, 75.3; 2,000: 61.6, 150.6; 4,000: 123.2, 301.2 | exact law |
| R, nominal behaviour, normal approximation (4 gated positives, product) | 2,600: 0.947; **2,800: 0.969**; 3,000: 0.982; 3,200: 0.990 | `calibration_pass_probability` x efficiency band |
| R, nominal, simulated with the framework's `ratio_intervals` and `clopper_pearson` (1,000 sets each), per cell | 2,600: 0.985; 2,800: 0.993; 3,000: 0.992; 3,200: 0.998 | `sim_calibration.py` |
| calibration pilot SE ratios (3,999 draws at n = 2,000) | mean f5 0.9900, mean rd5 1.0095, hazard f5 0.9894, hazard rd5 1.0088; coverage 0.945 to 0.955; efficiency 0.99 to 1.01; standardized bias <= 0.011 | `pilot_k.py` |
| **R, arm-pooled predictive rule** | **7,200** at both multiples of 200 and 400 (pooled mean 0.99943, tau 0.0153, per-cell 0.988, family-wise 0.953). Not suspect | `replicates_from_pilot` |
| the same pilot at n = 4,000 (2,000 draws) | ratios 1.0020, 1.0042, 1.0020, 1.0043; arm-pooled R = 18,400 (`tau_upper` sets tau at the smaller pilot) | `pilot_k.py` |
| W rate, mean model, f = 1.1, n = 2,000 | exceedance **0.5164** (MC SE 0.0079); moved 0.6832; the 800-draw pilot gave 0.5175 | pilot |
| W pass probability, exceedance | point: 0.969 at 3,200, **0.997 at 7,200**; predictive over the rate's MC error: 0.917 at 3,200, **0.952 at 7,200** | binomial / normal |
| W rate, hazard model (diagnostic) | exceedance 0.429, moved 0.061 | pilot |
| W at n = 4,000 | exceedance **0.3755**, moved 0.5795. W fails at 4,000 | pilot |
| N control power, R = 7,200 | `Phi(sqrt(R)(0.585 - 0.25) - 2.576)` = 1.000 | exact limit |
| N positive equivalence, R = 7,200 | >= 0.99 at bias + 2 MC SE (0.168) | pilot |
| N displacement | 0.62 SD sampled vs the 0.25 floor | pilot |
| controls (shrunken 0.70, noise) | power 1.000 at every R considered | declared factors |
| family-wise, every gated cell (K arm-pooled x W predictive x N) | 7,200: 0.908; 10,000: 0.941; **11,800: 0.950** (12,000 at 400s) | `combined.py` |
| nonconvergence | mean model 2 / 3,999; hazard model 0 | pilot |

`REPLICATES = PRIMARY_REPLICATES = CALIBRATION_REPLICATES = NECESSITY_REPLICATES = 7,200`. That
is the arm-pooled rule on K alone, as the brief states it. **D8**: one R for every family.

## 6. Smoke and budget

The smoke fitted 20 replicates per fit set on disjoint labels (`stream_seed(STUDY,
"smoke_sample", ...)` and `"smoke_primary"`). It used 4 workers and ran through `fit_drawn` and
`summarize_properties`. All 26 cells appear, with 520 property rows, 240 primary rows and zero
failures. Every fit converged. W: the mean model's exceedance was 0.50 and its moved share 0.80;
the hazard model's were 0.20 and 0.05. N's displacement was 0.61 SD. The K cells fail at
R = 20, as expected.

| key | CPU s | wall s (4 workers) |
| --- | --- | --- |
| calibration key (4 fits, n = 2,000) | 0.493 | 0.681 |
| N key (2 fits, n = 16,000) | 1.550 | 1.601 |
| primary, mean model | 0.100 | 0.102 |
| primary, hazard model | 0.128 | 0.131 |
| one replicate index, all keys | 2.271 | |

| R | CPU-hours (Python) | wall on 4 cores |
| --- | --- | --- |
| 7,200 | **4.5** | about 1.2 h |
| 12,000 | 7.6 | about 2.0 h |

This budget leaves out the survtmle P1 and P2 runs. At n = 4,000 a replicate index costs about
2.5 CPU s (fit times 0.12 s for the mean model and 0.19 s for the hazard model).

Two background processes from another session held two cores during the pilots. They had
stopped before the smoke, whose wall and CPU times agree.

## 7. Open questions for the pre-queue review

**B1 (blocker): the run stops at n = 2,000.** When an arm has no event at a visit, the shipped
LTMLE refuses the standard errors that read that node (`CapabilityError`, the constant-target
rule). The hazard model refuses F(5 | 0) and RD(5). The mean model refuses F(3 | 0) and RD(3).
The driver does not record `CapabilityError`, so the run stops. The per-draw probability is
3.03e-5 at n = 2,000 and 3e-10 at n = 4,000. The pilot hit draw 1,626. A data-only scan of the
declared streams (no fit read) finds such draws at calibration replicates **1,245**, 7,589 and
7,906. The primary streams hold none below 8,000. Options:

| option | effect |
| --- | --- |
| n = 4,000 | removes the stop; W's exceedance share falls to 0.38, so W is red |
| n = 3,000 | stop probability about 2e-7 per draw; W interpolates to about 0.46, likely red |
| keep n = 2,000 and change `SEED` | seed selection on the data; not done |
| record the refusal as a lost replicate | needs a classifier change in `cleverly.validation._failures`; an allow-list edit, not done |
| change the law (a higher baseline hazard) | a new declaration |

**B2: W is marginal at every n.** At 2,000 the rate is 0.516 +/- 0.008. As R grows, its
predictive pass probability caps near 0.98. It reaches 0.95 only at R = 7,200. So the declared
family-wise rule over every gated cell needs R = 11,800.

Other items:

1. R: the arm-pooled rule on K alone gives 7,200. The declaration's family-wise product over
   every gated cell gives 11,800 (12,000 at 400s). Which rule governs?
2. The pooled censoring fit includes node-1 rows, whose retention is 1. So the pooled logit in t
   is slightly misspecified: 0.0007 SD on an intercept-only Q, and 0 with per-node censoring.
   survtmle sets `g_dC = 1` at t = 1. This is a D10 convention gap to route for P1 and P2.
3. The 800-draw K pilot showed RD SE ratios near 1.04. The 3,999-draw pilot reads 1.009.
4. Registration still needs: `registered()`, a `descriptions.py` entry and clause bindings for
   `reported_calibration`, `binding_witness`, `unbounded_fit` and `bound_necessity`, the R
   runner and the survtmle image digest. The method-evidence page is still to write.
5. `reported_calibration` and the convergence verdict are new study-local constructs (D2, D4).
6. The memory probe fitted one key of the declared N stream (replicate 900) and read only its
   peak RSS, no estimate.

## 8. Deviations

| id | deviation | reason |
| --- | --- | --- |
| D1 | `W1`, `W2` ~ Bernoulli(0.5) | the declaration names no marginal |
| D2 | reported cells form the diagnostic family `reported_calibration` | no shipped family reports without a verdict |
| D3 | hazard-model W is diagnostic | its moved share is 0.06 at f = 1.1 and cannot pass |
| D4 | the 1% unconverged rule is a cell verdict over a `converged` row column | an unconverged fit is not a recordable error |
| D5 | W exceedance reads targeted predictions (mean) and initial hazards (hazard); moved reads the max over six parameters | the declaration does not fix the readers |
| D6 | N lowers every node, share 0.5 | node 5 alone gives 0.11 SD |
| D7 | N at n = 16,000 | root existence and the positive arm's finite-sample bias |
| D8 | one R for primary, K, W, C3 and N | the declaration sizes one R |

## 9. Amendment after the pre-queue review (working tree on `x33-study`, not committed)

**Status: stopped before the declaration commit.** The re-run pilots do not confirm R = 6,400
(section 9.4). Everything else in the review's items 1 to 8 is applied in the working tree.

### 9.1 Amended law and rules

| item | amendment |
| --- | --- |
| D1 | `P(W1 = 1) = 0.3`, `P(W2 = 1) = 0.5` |
| D9 | `g(1 \| W) = expit(-0.5 + 0.5 W1 - 0.4 W2)` (intercept 0.3 changed to -0.5) |
| D10 | node-1 retention declared known: `container(...).with_known_mechanisms(censoring_probabilities={"time>=1": ones})`. No P-cell routes a gap; comparator pending |
| n rule | smallest n in {1,000, 2,000, 4,000} with >= 40 expected events per arm by visit 5 **and** a union bound <= 1e-6 on P(no event in some arm at some visit). The bound is 2.0e-3 / 5.3e-7 / 6.6e-14 at 1,000 / 2,000 / 4,000, so n = 2,000 |
| failure bound | 0.01 for each implementation, adverse fill, declared explicitly |
| zero-event draw | `constant_node_plugin` is translated to `DataError` in `canonical_survival_node_bounds.fit` (`refuse_constant_nodes`), so the driver records a lost replicate. `cleverly.validation._failures` is untouched |
| W moved reader | `F(5 \| 1)` and `RD(5)` only (D5) |
| records | new truths F(5\|1) 0.119298, F(5\|0) 0.074794, RD(5) 0.044504, F(3\|1) 0.066562, F(3\|0) 0.041193; min arm-visit expected events 15.28 at n = 2,000; min g(1\|W) 0.289 |

### 9.2 Pilots (labels 7101, 7102, 7103; none read by a declared stream)

| pilot | draws | result |
| --- | --- | --- |
| exceedance (`x33_pilot_w.py`, 7101) | 1,200 | factor 1.5: mean model 0.1125 (< 0.5, so the factor stays 1.1), hazard 0.0233. Factor 1.1: mean exceedance 0.5892, moved (all six) 0.6783, moved (gated) 0.6758; hazard exceedance 0.4700, moved (gated) 0.0975 |
| calibration, W (`x33_pilot_k.py`, 7102) | 4,000 | SE ratios F(5\|1) / RD(5), mean model 0.9962 / 0.9915, hazard model 0.9959 / 0.9915; coverage 0.950 / 0.951 (mean), 0.9505 / 0.952 (hazard); bias <= 0.024 SD; efficiency ratio 1.00; no refusals; 1 of 4,000 mean-model fits unconverged. W (mean): exceedance 0.5923 (MC SE 0.0078), moved gated 0.6518 (0.0075), moved all six 0.6548. Hazard W: exceedance 0.456, moved gated 0.098 |
| N root (`x33_pilot_n.py`, 7103) | 600 at n = 16,000, share 0.5 | exact limit 0.604 SD (EIF SD 0.5678 / sqrt(16,000)); sampled control bias 0.64 pilot SD; worst root z 3.85; negative gaps 0; unconverged 0; positive arm +0.027 SD (MC SE 0.041) |

### 9.3 Smoke (20 replicates per fit set, disjoint labels, 2 workers)

26 cells, 520 property rows, 240 primary rows, every fit converged, no failure. CPU per key:
calibration 0.457 s, N 1.909 s, primary mean 0.094 s, primary hazard 0.118 s; one replicate index
2.58 CPU s. Budget: 5.2 CPU-h at R = 7,200 (Python only).

### 9.4 R

`replicates_from_pilot` on the 4,000-draw pilot gives **R = 7,200** (per-cell 0.989, family-wise
0.956, not suspect), not the review's 6,400. The family-wise product K x W x N (W and N are 1.000
at these R) is 0.9407 at 6,400, 0.9493 at 6,800, 0.9562 at 7,200. The review's pilot gave
SE ratios near 0.997; this pilot gives 0.9915 for the two RD cells, which moves tau. Sampling
noise of a ratio at 4,000 draws is about 0.011, so the two pilots agree. R is left to the thread.

### 9.5 Decision on R

R = 7,200 is declared. The review's pilot gave 6,400 and the pilot under the committed law code
gave 7,200. The pilots are not pooled, and the larger value is declared. `REPLICATES` and the
design test assert 7,200 from the full family-wise product (6,800: 0.9493; 7,200: 0.9562).
