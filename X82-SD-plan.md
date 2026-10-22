# X82 follow-up SD declaration: SNMM cell SN1 in `refuter-calibration-longitudinal` (rev 2)

- Row: X82 follow-up SD (X82-plan.md rev 5, sections 5.13, 7.1 row SD, 8.2, 8.5 row SN1).
- Depends on: Part D (#401, merged) and SL (`refuter-calibration-longitudinal`, thread
  cmsg_01SGEzGjUnRawkmyRzYxJfL9J4PAn98ZaiMNJRE2e3Gsy5, branch `claude/project-thread-jnqygt`).
  SD adds one cell to SL's study after SL merges. The SL thread agreed the split and asked for a
  full rerun of the study (690 s wall on 4 cores for SL alone).
- Branch: `claude/project-thread-oewvq8` in both repos.

## Rev 2 changes

The X82 planning thread approved rev 1 with two notes. Rev 2 applies both, and amends plan 8.5.

| note | change |
| --- | --- |
| 1: the misspecified `m_{2,1}` threatens the SE, so every SE-based reading | section 6 lists the subset and the control readings under that cause (the placebo `t` uses no SE). A pre-run check measured the SE first (section 2.1) |
| 2: the design test pins the fingerprints | the design test asserts that the SN1 row of `cells.csv` carries the GLM fingerprint for the outcome, treatment and resolved regression learners |
| amendment | X82-plan.md 8.5 row SN1 reads "law E of SL" in place of "as Part D's primary study" |

## 1. The cell

| item | declaration | reason |
| --- | --- | --- |
| cell | `SN1 = Cell("end_of_study", READINGS_ALL, "snmm")` | plan 8.5 |
| estimator | `StructuralNestedMean({"always": 1, "never": 0}, reference="never", outcome_learner=GLM(family="gaussian"), treatment_learner=GLM(), n_folds=5, simultaneous=False, random_state=<trial fit seed>)`; intercept-only blips (the default features) | GLM, cross-fitted: the audit row reads "no" (5.13), so placebo, subset and control are all V within scope |
| estimand | `ate_regimen[always vs never]` | the same alias as S1, B1 to B3; a regimen contrast has the 0 null on the placebo law and on a control |
| law | SL's law E, not Part D's primary-study law | deviation from the 8.5 text "as Part D's primary study". Law E is linear and the SNMM with intercept blips is correctly specified on it: node-2 blip 0.5, node-1 blip 0.5 + 0.4 x 0.5 = 0.7, contrast 1.2 (`END_OF_STUDY_ATE`). The study record holds one `n` and one law set, and law E already carries the valid and confounded controls. The primary study's laws are binary-outcome finite laws without a declared control |
| n, T, R, folds | 1,000; 2; 20; 5 | SL's study constants |
| size readings | placebo `t`, subset `rho`, negative-control `z`; 200 trials, pass at <= 17 rejections | plan 8.2, 8.3 |
| power readings | stale rows (share 0.10), subset x0.5 and x2 SE (rescaled), confounded control `NCU` (delta 1.25); trials 0 to 49, pass at >= 38 detections | plan 8.2 |

`regression_learner` is unset, so it resolves to the outcome learner. The fit configuration now
records that resolved learner (cleverly-tmle `ac913478`): before, it recorded `default-library`,
and no GLM-restricted registry row could cover an SNMM fit.

## 2. Sizing

The SL sizing probe (`tests/diagnostics/x82_sl_sizing/run.py`) gains SN1. Probe on 4 draws of
200,000 rows (`reviews/x82-sd/sn1_size.out`):

| quantity | mean | SD over draws | required |
| --- | --- | --- | --- |
| stale-row placebo shift (placebo SD at n) | 1.196 | 0.048 | 0.850 |
| confounded-control contrast (control SE at n) | 4.479 | 0.110 | 3.605 |
| valid control (control SE at n) | 0.030 | 0.026 | about 0 |

The exact SNMM contrast of `NCU` is `delta sum_w P(w) g(1-g) gap(w) / sum_w P(w) g(1-g)` =
0.59073, against the static 0.59073 that `confounded_contrast` gives (g is near 0.5 in both
strata). The design test asserts the SN1 probe rows and this value.

### 2.1 Pre-run SE check

400 draws of law E at `n` = 1,000 on seeds outside every declared stream
(`reviews/x82-sd/sn1_se.py`, output `sn1_se.out`):

| target | bias (MC SE) | MC SD | mean SE | SE ratio | coverage |
| --- | --- | --- | --- | --- | --- |
| `ate_regimen[always vs never]` | -0.0019 (0.0042) | 0.0845 | 0.0873 | 1.033 | 0.953 |
| the same on the valid control `NC` | +0.0004 (0.0042) | 0.0831 | 0.0834 | 1.003 | 0.940 |

The SE ratio's Monte Carlo SD is about 0.035, so both ratios are within one SD of 1. The
omitted `q`-estimation term of the misspecified `m_{2,1}` does not show at this `n`.

## 3. Budget

One trial (fit, placebo, subset, control, and on trials 0 to 49 the stale placebo and the
confounded control) costs about 1.5 s on one core. SN1 adds about 200 x 1.5 s + 50 x 1 s = 0.1
CPU-h. The whole study reruns (SL's cells plus SN1), about 0.9 CPU-h.

## 4. Registry

On a passing cell, one `VERDICT_EVIDENCE` row per reading for `StructuralNestedMean`, with the
scope SL's rows use: law E, `n` 1,000, GLM fingerprints (outcome, treatment, resolved
regression), `folds=5`, `nodes=2`, estimand kind `ate_regimen`. Scope sentence and theory line as
plan 8.5. A blip coefficient (`blip`) and a level are outside the scope: the cell reads the
contrast only.

## 5. Witnesses and controls

| claim | witness | control |
| --- | --- | --- |
| each rule rejects its defect | the power cells (stale rows, half and double SE, `NCU`) | the size cells: a rule that always rejects fails them |
| SN1 fits the declared configuration | `cells.csv` row of SN1 from `fit_configuration`; the run stops if an axis other than the event count varies | - |
| the scope matches the run | the design test asserts the GLM fingerprint of all three learners in the SN1 `cells.csv` row | - |
| the fingerprint covers the fit | unit test: the resolved regression learner equals the outcome learner, never `default-library`; reverting `ac913478` fails it | - |

## 6. Red reading (declared before the run)

As SL: a size red is a defect suspect until diagnosed; a red with no defect goes to reporting
with an owner, and the rule's SNMM registry row stays descriptive. No rerun buys a pass. A red
SN1 subset or control cell has one candidate cause to test first: the influence-curve SE omits
the `q`-estimation term, which is nonzero when the `m_{2,1}` nuisance is misspecified (`E[A2 | W, A1]` is not logistic-linear once `L2` is
integrated out; the point stays consistent because every remainder term holds the own-node
treatment error).

## 7. Runner

Python only. After SL merges and SD's PR is up: the runner reruns the whole study with the
shared driver from a clean tree at the PR head, and commits every file the run writes,
`cells.csv` included.
