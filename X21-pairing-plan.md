# X21 follow-up: the `adaptive-iptw-pairing` study (rev 2, 2026-11-01)

Rev 2 answers the Opus review of rev 1 (`X21-pairing-plan-review.md`, verdict "ready after
fixes"). Section 8 lists each finding and its disposition; the sections below are rewritten
where a finding changed them.

Owner: cloud thread u07id6 (cleverly-tmle branch `claude/project-thread-u07id6`). Source plan:
`X21-plan.md` rev 3.9 + rev 4.0, sections 3.5 "Cross-fit pairing", "Pairing rule", "Recode
pairing" and 3.6 (recovered from plans history at `d3480fb^`). TRACKER row 14 lists the study as
"pending (non-blocking, X81 follow-ups)". This plan replaces 3.6's study design where the two
differ, and says why.

## 0. What changed since rev 3.9, and what it forces

1. **Nothing of the pairing study was written.** `draw_folds.R`, `run_study.R` and
   `print_fixtures.R` do not exist on main (`tests/canonical/adaptive_iptw/` holds only the gate
   study's artifacts and `regenerate.py`). No W9 pending fixture exists in
   `tests/canonical/option_fixtures/registry.py`. The study is written from scratch.
2. **Rev 4.0 (fold-wise reduced regression) changed the cross-fitted estimator.** With an
   estimated mechanism, fold `k`'s reduced regression `Qr_k` trains at a row of fold `m` on
   `g^(-k,-m)(W)`. `drtmle::adaptive_iptw` with a supplied out-of-fold `gn` trains `Qr_k` on
   `g^(-m)(W)`, a model that saw fold `k`: exactly the leak rev 4.0 removed
   (`X21-red-cell-diagnosis.md`, about 0.4 SD on law WT). **A cross-fitted fit with an estimated
   mechanism whose learner depends on the training data is therefore a different estimator
   from drtmle's, and it is not paired.** This is a new declared difference, D9 (section 5).
   The condition is the learner, not "estimated": a learner that ignores the training data
   (the gate's oracle `LawTreatment`/`LawResponse`, or a fixed response table) makes every slab
   entry the same `g`, as with a known mechanism, so those cross-fitted cells pair (review M4).
   The data-dependent cross-fitted rows of the 3.5 pairing table (PD `rate_scaled`, CN and MA
   with `CellFrequency`, P, M) move to their in-sample counterparts.
3. **Known mechanism, cross-fitted.** The initial `Qr_k` and the one-step form are identical
   (every slab entry is the known `g`). The targeted form differs after the first step:
   cleverly moves fold `k`'s slab along fold `k`'s own covariate `Qr_k / g`, drtmle moves every
   row along its own fold's `Qr_m / g`. The gap is a product of the step `epsilon` (order
   `n^-1/2`) and `Qr_k - Qr_m` (order `n^-1/2`), so order `1/n`. Planning probe
   `_x21p_d9_probe.py` (numpy emulation of `adaptive_iptw`'s loop, law PD known, n = 2,000,
   20 draws, the study's fold construction): cross-fitted targeted `|cleverly - drtmle|` at most
   0.0072 SE (mean -0.0006 SE); one-step 1e-14; untargeted 0. In sample: at most 1e-6 SE (the
   stop rules D3 differ). So known-mechanism cross-fitted keys pair under the 0.15 SD similarity
   margin, and D9 records the order-`1/n` targeted gap.

## 1. Folds: shadow `sample`, no R phase 0

`adaptive_iptw` draws its folds inline (`R/adaptive_iptw.R:129` at 538a3a2):
`validRows <- split(sample(seq_len(n)), rep(1:cvFolds, length = n))`. It calls `sample` nowhere
else (whole file read). Rev 3.6 drew the folds in an R phase 0 that runs before Python. That
needs a three-phase driver (R, Python, R) that the shipped `tests/canonical/regenerate.py` does
not have.

This plan drops phase 0. Python draws, for each cross-fitted fit (one per draw; every R call
that fit's keys map to receives the same permutation, review m3), a uniform permutation `perm`
of `1..n` from the replicate's stream and assigns row `perm[i]` to fold `(i - 1) mod K` (0-based in
Python). That is exactly the partition `split(perm, rep(1:K, length = n))` produces, so the fold
law is drtmle's own (a uniform permutation, dealt round-robin). Python fits through a
study-only `FixedFoldAdaptiveIPTW` (the `FixedFoldDRTMLE` seam, `canonical_drtmle.py:219`) and
writes `perm` into the samples file. The R runner calls a copy of `drtmle::adaptive_iptw` whose
enclosing environment is a child of the drtmle namespace holding one binding, a `sample` stub:

- the stub asserts its only argument is `seq_len(n)` and that it runs once per call, and returns
  `perm`; any other use stops the run (`study_fatal_error`). The runner also checks that `perm`
  is a permutation, that `sample` occurs once in drtmle's body (counted on the parsed body),
  that the scope holds only the stub, and after each cross-fitted call that the stub ran once
  (review m2);
- the runner asserts `identical(body(copy), body(drtmle::adaptive_iptw))` and
  `identical(formals(copy), formals(drtmle::adaptive_iptw))` at start: only the lookup of
  `sample` changes, as the DR-TMLE runner's `make_validRows` patch changes only fold
  construction;
- independent check on every call: the runner rebuilds the initial `Qr` by hand (one `glm` per
  fold on the training rows with the call's `glm_Qr`, R's default `glm.control()`) and compares
  it with `fit$iptw_os_nuisance$Qrn` to 1e-10. A mismatch is fatal: it means the folds did not
  reach drtmle (review M1: the comparison is with the default-control fit, which is what drtmle
  runs; the converged fit is the nuisance gate's).

For ST (per-stratum R calls) Python draws one permutation per stratum and deals each stratum
round-robin, so the global assignment is a valid K-fold split and each stratum's rows reproduce
that stratum's R call. Rejected: reimplementing R's `sample` in Python (fragile; rev 3.8);
editing the function body (changes the comparator).

## 2. Scenarios

One record, `scenario_n` per scenario, one replication count `R` for all. Every Python fit uses
the gate's construction (`_estimator`: `DesignBasisGLM(degree)`, `g_bounds=(0.01, 0.99)`,
`tol=1e-8`, `max_iter=100`) and the gate's learners, so the paired estimator is the shipped one.
"cf" = cross-fitted at `K = 10` with the section-1 folds; "in" = `cross_fit=False`, `cvFolds = 1`.

| scenario | law, mechanism, n | fit | keys | R calls per draw (`family`) | pairs |
| --- | --- | --- | --- | --- | --- |
| `pd_known_arms` | PD known (H2), 2,000, cf | arms, targeted | `ey0`, `ey1`, `ate`, `rr`, `or` | `a_0 = c(0, 1)`, `gn = list(1 - g, g)` (binomial) | point, SE |
| `pd_known_arms_one_step` | same draws | arms, one-step | same | reads `iptw_os` of the same call | point, SE |
| `pd_known_regimes` | PD known, same draws | regimes, targeted | `ey_regime[never, d, s]`, `ate_regime[d vs never]`, `ate_regime[s vs never]` | `never`: `A`, `a_0 = 0`, `gn = 1 - g`; `d`: `A' = 1{A = d(W)}`, `a_0 = 1`, `gn = g_d`; `s`: one call per arm `a`, `Y' = s(a \| W) Y`, `a_0 = a`, `gn = g(a \| W)` (gaussian) | point, SE |
| `pd_known_regimes_one_step` | same draws | regimes, one-step | same | same calls, `iptw_os` | point, SE |
| `st_known` | ST known, 3,000, cf (per-stratum perms) | arms | `ate`, `ate[V=0..2]` | per stratum, `a_0 = c(0, 1)` (binomial) | point, SE |
| `p_insample` | P correct GLM, 3,000, in | arms | `ey0`, `ey1`, `ate` | one call | point |
| `p_rate_insample` | P `rate` GLM, same draws | arms | same | one call | point |
| `m_insample` | M correct multinomial, 2,000, in | arms (3) | `ey[...]`, `ate[... vs high]` | `a_0` = the three levels | point |
| `m_rate_insample` | M shrunk multinomial (`2 n^-1/3`), same draws | arms (3) | same | same | point |
| `c_l1_insample`, `c_l3_insample` | C oracle (declared estimated), 2,000, in | arms | gate's C keys | standard composite call: `A`, `Y` with `NA`, `gn` = Python's composite | point |
| `pd_regimes_insample` | PD `rate_scaled`, 2,000, in | regimes | as `pd_known_regimes` | as `pd_known_regimes`, Python's `gn` | point |
| `cn_insample` | CN (gate learners), 2,000, in | natural course | `ey_obs`, `ey0`, `par`, `paf` | `ey_obs`: `A' = Delta`, `W' = (A, W)`, `a_0 = 1`, `gn = pi`; `ey0`: composite call | point |
| `rm` | RM (gate learners), 3,000, in | regimes | `ey_regime[d]`, `ey_regime[s]`, `ate_regime[s vs d]` | `d` recode with `Y` `NA`; `s` per arm (gaussian) | point |
| `ma_arms`, `ma_regime` | MA oracle factors, 2,000, in (same draws) | arms; regime `d` | `ey0`, `ey1`, `ate`; `ey_regime[d]` | composite call with `A` `NA` where `DeltaA = 0`; `d` recode | point |
| `c_l1_crossfit`, `c_l3_crossfit` | C oracle factors, 2,000, cf | arms | gate's C keys | composite call, `cvFolds = 10` | point |
| `c_l1_crossfit_one_step`, `c_l3_crossfit_one_step` | same draws as the targeted cell | arms, one-step | same | `iptw_os` | point |
| `cn_crossfit` | C l1 oracle treatment, fixed response table moved by `2 n^-1/3 (1 + a)` on the logit, 2,000, cf | natural course | `ey_obs`, `ey0`, `par`, `paf` | as `cn_insample`, `cvFolds = 10` | point |
| `cn_crossfit_one_step` | same draws as `cn_crossfit` | natural course, one-step | same | `iptw_os` | point |
| `ma_crossfit` | MA oracle factors, 2,000, cf | arms | `ey0`, `ey1`, `ate` | as `ma_arms`, `cvFolds = 10` | point |
| `ma_crossfit_one_step` | same draws as `ma_crossfit` | arms, one-step | same | `iptw_os` | point |

Every R call passes `glm_Qr` equal to the scenario's `DesignBasisGLM` basis, `"qlogis(gn) +
I(qlogis(gn)^2) + ..."`, at cleverly's **effective** degree: `min(degree, distinct - 1)` on the
call's round-0 training design, the cap `DesignBasisGLM.fit` applies (review M4 a). The
standardization is an affine reparametrization, so the unpenalized fits agree. The declared
degree would not do: after the first cross-fitted tilt drtmle's training design holds up to `K`
times as many distinct values (each row moved along its own fold's covariate), so R would fit
the full cubic while the package's cap still binds. `tolIC = 1e-8`, `maxIter = 100`, `tolg` =
the key's lower bound (`g_bounds[0]`, the composite floor, or for the natural-course key the
nuisance floor `DEFAULT_NUISANCE_BOUND = 0.01`, `tmle.py:324`), `family` explicit on every call
(drtmle's default flips to gaussian when `Y` holds `NA`).

Recodes are built in R from the raw columns (`A`, `Y`, `Delta`, `DeltaA`, `W`), the rule
`d(W)` and the density `s(a | W)` written from the law's formula in R. Python supplies `perm`,
the raw fitted factors (treatment factor per arm, outcome observation factor per arm, treatment
observation factor, the simplex flag, `g_bounds` and the nuisance floor) and, for the checks
only, each key's mechanism, initial `Qr` and bounds. R composes each key's mechanism itself
(review M6): the treatment factor truncated into `g_bounds` (two arms on the simplex through
`g1`, arm 0 its complement; otherwise column by column), times each observation factor clipped
to `[floor, 1]`; an arm key reads its column, a deterministic regime its rule's arm, the
natural course the outcome observation factor at the realised arm; then the key's bounds. The
composed mechanism must equal the package's to 1e-12 (fatal), and drtmle receives R's. So every
regime, composite and natural-course key is built twice, independently.

Contrasts, ratios, `par` and `paf` are runner computations from drtmle's arm estimates. Their
SEs come from curves the runner rebuilds from `iptw_tmle_nuisance` (`gn` star, `QrnStar`) and
`iptw_os_nuisance`; the runner asserts that each rebuilt single-key variance equals drtmle's
`cov` to 1e-10 before using it. The study page says which values are drtmle output and which are
runner computations. Ratios report on the scale cleverly's rows use (read from the row's
`inference_scale`).

Not paired, and why (one line each on the page, review m6): cross-fitted mechanisms whose learner
reads the training data (D9), that is the leave-two-out refit itself: PD `rate_scaled`, CN with
an estimated response model, MA with `CellFrequency` (gate `ma_crossfit`), P and M cross-fitted
(gate M uses 5 folds); WT and CL (drtmle's `adaptive_iptw` takes no weights or clusters);
VL0/VL1 (condition cells, no implementation question); `bias/flexible` (the booster is
cross-fitted). The data-independent cross-fitted cells above pair the fold machinery that D9
leaves alone.

## 3. Gates on every replicate

1. **Nuisance gate (the 1e-8 rule of 3.5).** Python writes its initial `Qr` for every key (a
   study subclass captures `_Solved.regression_initial` and `mechanism_initial`; no package
   change). The R runner computes `max |Qr_python - iptw_os_nuisance$Qrn|` over the key's rows.
   Above 1e-8, the runner raises inside `study_stage("nuisance_gate", ...)`, so the replicate is
   a recorded reference failure: excluded from pairing, counted against `failure_bound` 0.01, and
   filled at the adverse bound. More than 1% of a cell lost turns it red. Declared before the
   run.
2. **Fold check** (section 1), fatal.
3. **Curve check** (section 2), fatal.
4. **Composition check** (section 2), fatal.
5. **Range check** (review m4): drtmle's final mechanism lies in `[tolg, 1 - tolg]`, fatal. On
   the Python side a fit whose bounds bind at any row (`bound_active`) raises before its sample
   is written (D2 as a precondition).
6. **Targeting witness** (review M2 b, m7): per key, the mean `|estimate - initial_estimate| /
   SE` must reach `WITNESS_MULTIPLE = 10` times the key's agreement bound. A key below it is
   labelled "targeting not witnessed" on the page; no verdict reads the label. Declared before
   any run, so it is not set from data.

## 4. Verdicts and size

Policy `reporting`; `comparison = "matching implementation"`; `reference = "drtmle"`;
`failure_bound = {"adaptive_iptw": 0.01, "drtmle": 0.01}`; implementation names
`adaptive_iptw` and `drtmle`.

- **Agreement (the pairing verdict, review M2 a).** `agreement()` in the study module, recomputed
  by a fast-tier test from the committed replicate rows: per key, the 99th percentile over
  replicates of `|cleverly - drtmle| / SE` (inference scale, the package's SE) and of the
  relative SE difference must stay under the scenario's bound; every package replicate needs a
  drtmle pair; initial estimates agree to 1e-10. Bounds: `AGREEMENT_EXACT = 1e-4` in sample and
  for every one-step form; `AGREEMENT_CROSSFIT = 0.05` for a cross-fitted targeted fit (D9: the
  order-`1/n` gap after the first round). The four composite cross-fitted targeted cells
  (`c_l1_crossfit`, `c_l3_crossfit`, `cn_crossfit`, `ma_crossfit`, set `DESCRIPTIVE`) report
  their gaps with no verdict: on a composite with three to six values the two loops reach
  different solutions of the same score, heavy-tailed (section 9). Their one-step forms read the
  same folds and the same initial `Qr` and carry the verdict at 1e-4. The similarity rule (mean difference inside 0.15
  pooled SD) and the NI legs still run, but they cannot see a dropped tilt whose mean is near 0.
- Truth rows and SEs of estimated-mechanism keys (review M3): **decision with Eric** (card in
  thread u07id6). Recommended: restore rev 3.4, the estimated scenarios are point-only (truth
  rows read bias only; paired rows read similarity, RMSE and agreement), through a small
  `point_only_scenarios` field in the evidence framework (a shared edit). Fallback: keep the
  legs, name the columns' source (`plugin_std_error`) on the page, predict each estimated
  cell's SE ratio and pre-declare the expected red cells by name. Until the answer, the H2
  scenarios (`pd_known_*`, `st_known`) are the only ones whose SE legs carry a claim.
- Design test `tests/unit/test_adaptive_iptw_pairing_design.py` (no R; review M5): (a) the dealt
  folds equal `split(perm, rep(1:K, length = n))` and `order(position)` returns `perm`; (b) the
  runner's tables (degree, one-step, cross-fitted, arm labels, gate constants) equal the
  module's; (c) mutation controls with a numpy transcription of drtmle's loop (exact
  fluctuation steps, the study's own draws): the faithful loop agrees with the package inside
  each bound, and each defect crosses the bound of the class built to see it. A flipped tilt
  and a single round cross 1e-4 in sample (`p_rate_insample`: flipped ~1e3 SE, one round
  4e-3 to 0.6 SE); shuffled folds and `Qr` trained in sample cross 1e-4 in the cross-fitted
  one-step forms (`pd_known_arms_one_step`: 1e-2 to 9e-2 SE; `c_l1_crossfit_one_step`: shuffled
  above 1e-3, in-sample `Qr` above 1e-4); a flipped tilt crosses 0.05 cross-fitted. The
  declared-degree mutation (M4) moves `c_l1_crossfit` by 0.02 to 0.06 SE, which the 0.05 bound
  sees only on some draws, so the effective degree is guarded directly: the nuisance gate
  compares the package's per-fold `Qr` with R's fit at R's degree on every call. (d) the
  agreement rule reads its bound and fails a missing drtmle replicate.
- Size (review m5, n4): the Python bias pilot (section 9) computes `b` for each cell, including
  the new in-sample cells that have no gate counterpart; the family counts drtmle's truth rows
  too. `R = 1,000` stands if every `|b| <= 0.1` (a bias row then passes with probability above
  0.99); the pilot cites the value.

Budget: see section 9 (measured on the 30-replicate cloud pilot).

## 5. Declared differences added to `docs/technical-reference/adaptive-iptw.md`

| id | drtmle 1.1.2 | AdaptiveIPTW |
| --- | --- | --- |
| D9 | cross-fitted `Qr_k` trains on the supplied out-of-fold `gn`, which saw fold `k` when the mechanism learner read the training data; the targeted step moves every row along its own fold's `Qr / g` | fold `k` trains on leave-two-folds-out designs (rev 4.0) and moves its slab along its own `Qr_k / g`. With a known mechanism or a learner that ignores the training data, the initial fit and the one-step form are equal and the targeted form differs at order `1/n`. With a learner that reads the training data they are different estimators, and the leave-two-out refit itself stays unpaired |

## 6. Files

cleverly-tmle (branch `claude/project-thread-u07id6`):
`tests/studies/canonical_adaptive_iptw_pairing.py` (record, scenarios, fits, rows, samples),
`tests/studies/adaptive_iptw_pairing_properties.py` (no property cells; the module the driver
needs), `tests/canonical/adaptive_iptw_pairing/{regenerate.py, run_study.R, README.md}`,
`tests/unit/test_adaptive_iptw_pairing_design.py`, descriptions in
`tests/studies/evidence/descriptions.py`, the record in the registry, the gate record's
`pending_reference`/`pending_reason` cleared at registration (result-neutral, declared in
`tests/canonical/provenance-revisions.md` if the manifest records it; the gate's
`PENDING_REASON` names `draw_folds.R` and `print_fixtures.R`, which this plan drops, so the same
edit fixes the technical page's "Validation" paragraph, review n1), docs (study page,
validation grid row, technical page D9 and Validation, red-cell ledger if any red).

## 7. Sequence

1. Plan review (Opus medium), fix findings.
2. Implement; cloud: design test, the 30-replicate pilot with a local R 4.3 and drtmle 538a3a2
   (section 9), the Python bias pilot, targeted tests, ruff, mypy.
3. Eric's answer on M3; declaration commit; second Opus medium review of the declared study.
4. Local queue item A (smoke, disposable): the declared driver with `--replicates 20` in the
   pinned image. Reads: the fatal checks hold, zero nuisance-gate failures, the measured cost.
5. Local queue item B: the declared run. Results back to this thread; register; PR; merge.

## 8. Review of rev 1: dispositions

| finding | disposition |
| --- | --- |
| M1 fold check against the converged fit | Fixed: the fold check compares drtmle with a default-control `glm` rebuilt on the supplied folds (1e-10, fatal); the nuisance gate compares the package with the converged `glm` (1e-8). |
| M2 paired rows blind to a targeting defect | Fixed: per-replicate agreement statistic with declared bounds (section 4); witness as a multiple of the bound with a label (section 3 item 6); `p_rate_insample` and `m_rate_insample` added. |
| M3 estimated-key SE and coverage | Open: decision card to Eric (section 4). |
| M4 D9 too wide | Fixed: effective degree in every R call; cross-fitted cells with data-independent learners added (C l1, C l3, C l1 one-step, CN with a fixed response table, MA); D9 reworded (section 5). |
| M5 mutation control backwards | Fixed: mutations that must move the pair (section 4, design test c); in-sample bound 1e-4. |
| M6 recodes not independent | Fixed: R composes each key's mechanism from the raw factors; composition check 1e-12, fatal. |
| m1 ST pooled `ate` | Fixed: the runner pools the strata's arm means by `n_s / n` and their curves. |
| m2 stub checks | Fixed (section 1). |
| m3 one permutation per fit | Fixed (section 1). |
| m4 D2 as a precondition | Fixed (section 3 item 5). |
| m5 sizing family | Python bias pilot (section 9). |
| m6 page lists what nothing pairs | Fixed (section 2, last paragraph); the page copies it. |
| m7 witness action | Fixed: label only. |
| n1 gate `PENDING_REASON` | Fixed at registration (section 6). |
| n2 quote `ey0` and `ey1` | `ey0` at most 0.0032 SE, `ey1` 0.0072 SE (mean -0.0006 SE) in `_x21p_d9_probe.log`. |
| n3 `iptw_tmle_nuisance` fields | `gn` and `QrnStar` (`adaptive_iptw.R:305`). |
| n4 R from memory | Cited from the pilot (section 9). |

## 9. Cloud pilot (2026-11-01, before declaration)

Local R 4.3.3 with drtmle 538a3a2 sources (stubbed SuperLearner, real `trimLogit`), the study's
Python phase and runner unchanged, 30 replicates of the 20 scenarios then defined, plus 10
replicates of the four one-step composite cross-fitted cells. Every fatal check held; no
nuisance-gate miss; 2,370 drtmle rows for 2,370 package rows.

| class | 99th-percentile `\|cleverly - drtmle\| / SE` | relative SE gap |
| --- | --- | --- |
| in sample, every call kind | at most 1.9e-6 | at most 1e-7 |
| one-step, cross-fitted (PD known; C l1, C l3, CN, MA composites) | at most 2e-8 | at most 3e-9 |
| targeted, cross-fitted, PD known (arms, regimes) and ST | 0.003 to 0.013 | at most 0.0012 |
| targeted, cross-fitted, C l1 composite | 0.015 | 0.003 |
| targeted, cross-fitted, C l3, CN, MA composites | 0.07 to 0.22 (`c_l3` `ey[low]`), heavy-tailed | up to 0.02 |

The last row decided `DESCRIPTIVE` (section 4), for C l3, CN and MA only (rev 2.1: C l1 keeps its
verdict at 0.05). Review 2 (`X21-pairing-plan-review-2.md`) pinned the gap on D9: on the worst
C l3 replicates the numpy transcription of drtmle's loop matches R to every printed digit, and a
numpy slab loop matches the package. Two conditions make it larger than order `1/n`: close
mechanism levels (C l3 arm `low`: 0.1375, 0.15, 0.17), where drtmle's per-row tilts nearly merge
the clusters its degree-2 `Qr` reads (31 rounds against the package's 4), and a large first
step (CN, -0.20 against about -0.05 on PD). (An earlier note here said the transcription
differed from both by about 1 SE; that comparison used draws that no longer matched the pilot's,
because scenarios had been inserted before it.) The set was chosen after the pilot, against the
bound declared before it; the page says so. The fast tier pins the package's side: the design
test's slab loop reproduces the package on a C l3 draw, and the per-row rule does not. Witness: one key under ten times its bound
(`pd_known_regimes` `ey_regime[s]`, mean movement 0.48 SE against 0.5); in sample the smallest
movements are `p_insample` `ey1` (0.0075 SE) and `m_insample` (0.07 SE), both well above
10 x 1e-4.

Cost: Python 8 s per replicate of every scenario on one core (about 2.5 CPU-hours at
R = 1,000 with the one-step cells); R 2.8 CPU-s per scenario-replicate (about 19 CPU-hours at
24 scenarios). Samples file about 1.7 GB. R workers hold about 0.9 GB each.

**Python bias pilot** (review m5, n4; 300 replicates of the 20 pre-one-step-composite scenarios,
on replicate indices 100,000 and up so no declared draw is reused; script
`_x21p_bias_pilot.py`). Over 82 cells the largest `|b|` is 0.116 (`pd_known_regimes`
`ate_regime[s vs never]`), with Monte Carlo SE 0.058, so every cell is consistent with `|b| <=
0.1`; 5 cells exceed 0.1 in the point estimate and none 0.2. The bias leg passes when the 99%
interval of the standardized bias lies inside +-0.25 (`Margins.standardized_bias`); at R = 1,000
the half-width is about 0.081, so a row with `b = 0.1` passes with probability 0.985 and one with
`b = 0` with probability above 0.9999. The family is dominated by `b` near 0, and drtmle's rows
carry the same `b` (the pilot gaps are at most 0.24 SE on any replicate). **R = 1,000 stands.**
Coverage in the pilot ranges 0.93 to 0.97 on every arm and contrast key.

## 10. Review of rev 2: dispositions (rev 2.1)

| finding | disposition |
| --- | --- |
| Major 1: composite gap is D9; C l1 needlessly dropped | Minimum fix: C l1 keeps its 0.05 verdict; `DESCRIPTIVE` = C l3, CN, MA; section 9, module, README and D9 wording corrected; fast-tier slab-loop witness added. The preferred fix (an R slab loop from drtmle's own `estimateQrn` and `fluctuateG`, paired at 1e-4) is a follow-up, not a precondition. |
| Major 2: agreement not in the run; a lost replicate reddens a key | `extra_artifacts` writes `agreement.csv`; `account_failures` counts lost fits against each side's bound; quantiles over replicates both sides returned. No `scientific_failures` hook (that would need an `EXCLUDED_HOOKS` entry). |
| Major 3: no convergence check | Python: a targeted fit that stops at the cap raises (recorded failure). R: final score within `tolIC`, else recorded failure. |
| Major 4: manifest module list | Added `discrete_law_mar.py`, `discrete_law_multi.py`, `failures.py` and the four `src/` modules. |
| M3 | Still with Eric; declaration waits on the answer; the 20-replicate smoke goes ahead. |
| m1 stale text | Fixed (module docstring, `not_paired`, README, runner comments). |
| m2 range check | Initial and final mechanism strictly inside `(tolg, 1 - tolg)`; a miss is a recorded failure (it is a data event, not a defect). |
| m3 pilot overlap | Seeds moved to 20262103 / 2026210301, so no pilot draw is a declared draw. |
| m4 composition overstated | Module docstring now says the check verifies the arithmetic; the truncation constants are inputs. |
| m5 mutation limits | Accepted: controls run on one draw and target systematic defects; the runner's own ratio, `paf` and ST pooling algebra has no mutation control (noted here). |
| m6 clip budget for new in-sample cells | The Python precondition raises on any binding bound; the 300-replicate bias pilot raised none on any scenario. |
| m7 | Bias pilot cited (section 9). |
| nits | `all.names` check added; scope note: the stub scope holds `sample` and the call counter `calls`. |
