# X15 implementation review (known treatment mechanism)

Reviewer: opus, 2026-10-07. Scope: `git diff 8ca83951...HEAD` in `cleverly-tmle-beta-x15`
(fdaf42cc code + tests, cbb61e6d study declarations, 67cf4dea docs). Read-only; no edit, no
commit. Probes are `_x15_impl_review_probe1.py` to `_x15_impl_review_probe5.py` in this folder
(small n; pytest at `-n 4`).

Severity: **H** blocks the PR or the run. **M** must be fixed before the registered run. **L** is
advisory.

## What I verified (no finding)

- Bit identity. I re-ran `_x15_bitid.py ... before.pkl compare` at HEAD. All 26 default-path pins
  (psi and the whole influence curve) are `0.0`.
- X15 tests at `-n 4`. The known-mechanism, node, design, `test_drtmle_missing` and refusal suites
  give 251 passed and 1 skipped. The skip is the targeting witness, which waits for results.
- Carrier. `CausalData.known_treatment` is in the explicit `subset` field list, and
  `KnownMechanism.subset` handles repeats and boolean masks. `with_treatment` keeps the declaration
  only for an identical treatment. `with_outcome` and `with_extra_covariate` carry it through
  `replace`. `LongitudinalData.subset` carries `known_mechanisms`. Serialization is plain joblib with
  no allowlist, so `KnownMechanism` and `KnownPropensity` need no registration. The saved-result
  test passes.
- IC with known g. E1 to E5 (the exact law at `Pn = P0`, the four forms, replica-fold CV, all four
  DRTMLE guards, and the analytic `D*` for means, ATE, ATT and ATC) and W5 (the `Q`-guard `g`
  fluctuation is nonzero, which kills M5) are in place. The IPSI known branch drops the mechanism
  term (`ipsi_means`) and skips `_solve_mechanism`. `ipsi_submodel` ignores the truncated
  propensity, so excluding the `ipsi` group from the bound rule is consistent.
- R `tmle` ATT/ATC pairing at the correct Qbar only. I checked the construction. `oneStepATT`
  fluctuates `g` along `(Q1 - Q0 - psi)`, so `Pn[(A - g*)(tau - psi*)] = 0`. Its g-weighted
  plug-in then has the treated-mean influence curve, which is the curve of cleverly's known-g ATT
  at the correct Qbar. The declared asymptotic equivalence holds.
- Bounds. The ATE pair, and the 0.025 ATT pair when it is requested, both refuse before any learner
  (probe 1: 0.02 refused at n = 400 for the ATE pair and for the ATT pair). The LTMLE cumulative
  rule refuses a 7-node product (unit test).
- Lifted refusals work (probe 1 and the unit tests): the TMLE and DRTMLE bootstrap, `weights=`,
  `id=` with CV, `targeting_scheme="fold"`, `intermediate=`, `incremental=`, `learned_rule=` (E7),
  nested DRTMLE (E4), `delta=` on TMLE (E6), and the evaluation companion with declared columns.
- Kept refusals fire with their pinned texts: CTMLE (estimator and study API), a continuous
  treatment, `treatment_delta` (TMLE and DRTMLE), `screen_treatment` (as `ValueError`), the
  evaluation companion without a declaration, and a mechanism declared twice.
- Sources. The locators in `docs/references.md` match `_x15_sources.md`. Section 4.2 holds the
  claim and Section 7.3, Table IV, holds the simulation. Tsiatis is dropped. Hahn is
  flagged as read from the abstract only.

## Findings

### 1. (H) LTMLE accepts a declared structural positivity violation and reports a non-conservative interval for an unidentified regimen

Evidence. Probe 3 uses a SMART whose responders (`L1 = 1`) keep their first-stage arm with
certainty. So `P(A2 = 0 | L1 = 1, A1 = 1) = 0`, and the declaration says so (`g2_0 = 0` on 980
units). The static regimen `(1, 0)` is not identified for responders. The known-mechanism fit
returns `ey_regimen[early] = 0.4859` with SE 0.0101, with no refusal and no warning. That is a pure
Qbar extrapolation, labelled as the exact curve. The estimated-g fit gives SE 0.041.

Cause. `preflight_known_mechanisms` applies the bound rule to `masks.following(time)` only. A row
whose assigned arm has declared probability 0 can never follow (a follower that took it is refused
as a contradiction). So a zero on an assigned arm never reaches the bound rule. The progress-file
deviation "zeros on followed paths fall to the cumulative bound rule" is vacuous. The same gap
covers two more cases:
- a known `Stochastic` node whose density puts mass on a declared-zero arm;
- a declared retention of 0 on an at-risk row.
The deviation that admits `[0, 1]` for SMART certainty is what makes this reachable, and the docs
present that SMART case as the motivating example.

Required fix. For each plan and node, take the rows that followed through `t - 1` and are at risk
at `t`. On those rows, refuse before any learner when one of these holds:
- the declared probability of the assigned arm is 0 at a label or rule node;
- `q_t(a | H_t) > 0` on an arm whose declared probability is 0 at a stochastic node;
- the declared retention is 0.
The message names the regimen, the node and the row count, and says that the regimen is not
identified under the declared design. Add a SMART-certainty unit test, a docs sentence in
"Known node mechanisms", and a mutation that drops the new check. No registered study moves,
because the study law has no zeros.

### 2. (M) The support preflight refuses a declared node that fits no learner

Evidence. Probe 4 declares a 3-level node `A2` and fits with `n_folds=3`. It is refused with
`LongitudinalError: treatment node 'A2' is missing level(s) [2.0] in training fold 1 ... collect
more observations`. A declared node has no training set. Plan 2.6 says "`preflight_mechanism_support`
still runs for estimated factors only". The code runs it on every node
(`estimator.py` calls it unconditionally; `sequential.py:718`).

Required fix. Skip a node in `preflight_mechanism_support` when
`data.known_mechanisms.treatment_at(time) is not None`. Add a test with a rare level at a declared
node under cross-fitting.

### 3. (M) Simulated confounding on a known fit compares two estimators, not two strengths

Evidence. In probe 5 (study law, n = 2000, the wrong Qbar of the study), every cell with treatment
strength above zero drops the declaration and refits `g` with the estimator's `treatment_learner`.
The (0, 0) anchor is the known-g fit. With an intercept-only treatment learner, which is a natural
choice when the user declared `g`, a 1% flip shows displacement **+0.056**. With a logistic learner
it shows −0.008. The surface then measures the switch of estimator, not confounding.
`known_mechanism_dropped` and the population line state the drop but do not prevent the misreading.

Required fix. The perturbation is a flip in the upper tail of a latent `N(0, 1)` that is
independent of `W` (`_perturb_treatment` and `_flip_mask`). So the perturbed treatment's mechanism
is known exactly: `g'(1 | W) = (1 - s) g0 + s (1 - g0)`, and similarly by arm. Carry that implied
declaration on each perturbed cell's data, so every cell divides by a known mechanism. If any
treatment family lacks a closed form, refuse `simulated_confounding` on a known fit for that family,
and give the reason. Add a test that pins the carried mechanism and its continuity at small `s`.
The placebo refuter can keep its drop, because a permuted `A` is independent of `W`, so the
re-estimated null is still centred.

### 4. (M) The discrete MTP refusals are liftable, and the point refusal's stated reason is inaccurate

`KNOWN_POLICIES_REFUSAL` says the policy "reads the mechanism in its estimand and in its ratio".
For a categorical treatment the plug-in `Pn Q*(d(A, W), W)` reads the observed natural treatment.
Only the ratio `g^d / g` reads `g`. Known `g` is the degenerate estimator `g_n ≡ g0`. The MTP
remainder is a product of the ratio error and the Qbar error, so it is zero, and the shipped
curve at `(Qbar_inf, g0)` is the exact IC. This is the step that C1 already uses for every other
target. The lift is a few lines: in the known branch of `fit_nuisances`, call
`PolicySet.evaluate(..., propensity=known.values)` exactly as the estimated branch does. The
classifier route stays refused. Add the policy group's pair to `_refuse_moved_known_values`.

LTMLE does the same at a categorical declared node. The ratio numerator `g^d_t(A_t | H_t)` is read
at the observed history, and that is the declared `treatment_observed[t]` matrix. A continuous node
stays refused, because it needs a known density.

Required fix (classification (a), below). Lift both. Add E4-style equality tests, where the known
fit equals a fit whose learner returns `g0`, for the point discrete MTP and the LTMLE categorical MTP
node, and add a mutation that reads the learner instead. No new study cell is needed. The equality
reduces the claim to the shipped X12 MTP evidence.

### 5. (M) The DRTMLE and LTMLE pairings have no nonzero-targeting witness

`docs/development/method-benchmarking.md` requires a nonzero targeting witness on every pairing.
Only `canonical_known_mechanism` declares `TARGETING_WITNESS_FLOOR` and `targeting_displacement`.
`canonical_known_mechanism_drtmle` and `canonical_known_node_mechanisms` declare neither, and
`test_the_targeting_witness_floor_is_declared` reads the point study only.

Required fix. Before the run, declare a floor and a displacement function for `guard_none` (and
for each guard, or justify one guard) at the wrong Qbar, and for `smart_q_wrong`. Extend the design
test to all three studies.

### 6. (M) Dropped comparators and cells are not recorded with a reason

Plan 3.6 named a `tmle3` `LF_known` multi-arm pairing, an `ltmleMSM` 3-D-array pairing and a
`known_g__learned_rule` property cell. None ships, and no study record or docstring says why.
Method-benchmarking requires that the record name each rejected candidate and the reason.

Acceptability:
- The learned-rule cell. The drop is acceptable. E7 makes the known fit equal to a learner that
  returns `g0`, and the shipped learned-rule studies cover a correct parametric `g`.
- The `ltmleMSM` pairing. The drop is acceptable. The `msm` case of
  `test_declared_factors_equal_learners_that_return_them` carries it.
- The `tmle3` multi-arm pairing. The multi-arm known path is then truth-only: three-arm accuracy
  cells, E1 on three arms, and no three-arm E4. Shipped `drtmle` takes a multi-level `a_0` with
  `gn` per level, as `canonical_multi_arm_mar_drtmle` already does. One three-arm `guard_none`
  scenario in the DRTMLE pairing is a cheap external comparator, because `guard=()` is the plain
  TMLE.

Required fix. Record the three drops, with these reasons, in the study docstrings and the
`REFERENCE_METADATA`. Add the three-arm `drtmle` scenario, or record why not. Add a three-arm E4
case.

### 7. (L) The deviations are acceptable

- Column mappings only on `PointTreatment` and `LongitudinalTreatment`. This is consistent with
  every other design field, and the arrays remain on `TMLE.fit` and `LTMLE.fit`.
- The wrong Qbar omits `W2`. This is a stronger test of C1, because Qbar ignores the randomization
  stratum itself and only `g0` corrects. The plan's own fallback, a (0.2, 0.8) allocation, made the
  control bias zero. The control bias of 0.079 (15.6 margins) is recorded before any run, and
  `wrong_outcome_known_sd` sizes the noise control at the new limit. Note the deviation in the
  PR body.
- One `known_mechanisms` field instead of two, nodes in `[0, 1]`, and the exact-law module under
  `tests/unit`. These are acceptable, with finding 1 fixed.

### 8. (L) Refusal messages that need a remedy

- `KNOWN_EVALUATION_REFUSAL` with an array declaration says "declare the same columns". The
  accepted remedy, a prepared `CausalData` companion with its own declaration, is not named.
- A declared retention of 0 on a retained follower reaches the cumulative-bound message. That
  message asks for a lower bound below 0, which `resolve_cumulative_g_bounds` rejects. Make it a
  contradiction `DataError`, as the treatment zero is.
- The `policies=` refusal text. Finding 4 rewrites or removes it.

### 9. (L) Test and record gaps behind documented claims

- `longitudinal-tmle.md` lists "survival and competing risks" and held designs as supported.
  Probe 4 shows that a `from_time_to_event` (held) container works through
  `LTMLE.fit(container, treatment_probabilities=...)`. No test pins a held or competing-risk
  declaration. Add E4 cases.
- No test pins `SimulatedConfoundingResult.known_mechanism_dropped` (finding 3 changes it anyway).
- LTMLE has no record field or summary line for a declared mechanism. Plan 1.3 asks for "its LTMLE
  counterpart". `mechanism.known_*_nodes` and the nuisance omissions exist. Add a
  `LongitudinalConfig` field or a summary line.
- `point-treatment-tmle.md` says that the g-weighted plug-in "attains" Hahn's known-score bound.
  Hahn was read from the abstract only, and the attainment is our derivation. Say "by the remainder
  algebra above".

### 10. (L) The budget is not recorded outside the plan

The repo declares the replicate counts, `n` and the seeds (`test_the_declared_numbers`). The CPU
budget (about 14.5 CPU-h, cap 24 CPU-h) and the smoke timings exist only in the plan. Before the
run, record the per-family timings from the 20-replicate smoke and the cap in `X15-progress.md`.
Run the three studies after X12's run finishes, never alongside it.

## M7b ("node read at the observed arm") — is there a law where it matters?

No, not in the current code. The two readings differ only on rows at risk at `t` that do not
follow at `t`. Every consumer masks those rows out:
- `_clever_covariate` keeps `clever` on `trained_on`;
- the fluctuation solves over `fitted_on` (`fit_regimen`, and the pooled MSM update at
  `msm.py:701`);
- the truncation counts and `validation/longitudinal.py:507` read `trained_on`;
- at a stochastic node `values` is the observed arm, so both readings agree.
So M7b is a true equivalent mutation, and the "uncatchable" claim is correct today. The fix of
finding 1 reads the assigned-arm value on the at-risk non-followers. Under that fix, M7b becomes
killable by the SMART-certainty test. Add it back to the mutation table.

## Follow-up classification

| candidate | class | reason |
| --- | --- | --- |
| Discrete point MTP (`policies=`, `treatment_kind="discrete"`) with known g | **(a) include now** | Degenerate `g_n ≡ g0`, product remainder zero, shipped curve exact. One call in the known branch, plus the bound pair and an E4 equality test (finding 4). It removes a refusal |
| LTMLE categorical MTP at a declared node | **(a) include now** | Same argument. The numerator is read from the declared matrix at the observed history (finding 4) |
| Continuous dose with a known density (point or node) | (b), only if requested | No missing result. It needs a density-function interface and its own evidence. Keep the refusal |
| `TimeToEvent` / `from_time_to_event` with a known baseline mechanism | **(a) include now** | Already works through `LTMLE.fit(container, treatment_probabilities=...)` (probe 4). Add the `from_time_to_event` keyword, a `TimeToEvent(treatment_probabilities=)` column field, and an E4 test on a held container. Plumbing only, no new theory |
| Efficient known-score ATT/ATC (g-weighted plug-in) | **(b) beta row** | The theory is complete: the Hahn (1998) Theorem 1 vs 2 comparison, and the plug-in remainder algebra of review finding 4. It is not a parity item: R `tmle` and `tmle3` `Param_ATT` both fluctuate `g`, so their ATT has the unknown-g curve, and no comparator ships the known-score form. It needs its own estimator choice, curve, variance witness and truth-only study cells, so it should not enlarge X15's declared studies. The row should read Hahn's Theorem 2 first-hand (today it rests on the abstract and Liu & Qin) |

With these classifications, the roadmap edit of progress step 2 adds only the efficient ATT/ATC row.
The MTP and `TimeToEvent` candidates ship in X15, and their roadmap candidates are not added.
