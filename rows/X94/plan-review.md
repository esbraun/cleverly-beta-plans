# X94 plan review (rev 1)

**Verdict: amend then implement.**

Plans commit read: `a5d09288` (`rows/X94/plan.md` rev 1). Code read at cleverly-tmle `305c37ce3`.

Counts: 2 blockers, 6 majors, 8 minors, 3 nits.

Both blockers are in the study laws (section 5), not in the code design. Part (a) code can start
once the majors that touch it (M2, M4, M5) are in the plan. No study may be declared until B1 and
B2 are fixed.

Scratch scripts behind every number below: `/tmp/claude-0/x94-review1/` (`sa.py`, `sa2.py`,
`sa_g.py`, `sa_cl.py`, `sb.py`, `sb_g.py`, `sc.py`, `sc_g.py`, `sc_g2.py`, `sc_w.py`, `tr.py`,
`rows.py`, `rows3.py`). Each ran in at most 2 processes and took under 5 minutes.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `sequential.py:15-18` says each node regresses on followers uncensored through t (2.3) | correct |
| `sequential.py:52-62`: the cross-fitted fit fluctuates an untargeted stitched fold prediction (2.3) | correct |
| `StitchedInitial` `sequential.py:5175`, `Mechanism` `:308`, `fit_mechanism` `:1368`, `fit_regimen` `:4929`, `untargeted_fold_recursions` `:5567`, `_fit_regimen_crossfit` `:5708`, `_pooled_targeting` `:5837` | correct lines |
| R1: `_fit_regimen_crossfit` can take a precomputed `StitchedInitial` per cell | correct in structure. It is called once per (plan, cause, horizon) (`estimator.py:4024-4044` through `fit_regimen` `sequential.py:5000-5020`), so one pass per horizon holds. `_pooled_targeting` also reads `regression_target` and `constant_folds` (`sequential.py:5958-5962`), which the plan does not fill (M6) |
| weights and clusters pass through the seam unchanged | correct. The pooled fluctuation reads `data.weights` (`sequential.py:5938`), and the folds carry the cluster groups |
| `hazard.py:1303` `fit_hazards`, `:509` `InitialHazards`, `:881` `clip_logits`, `:2801` `walk_loss` | correct lines |
| `hazard.py:45-49` states the multinomial loss | wrong lines: 45-49 state the censoring convention, and the softmax submodel is at 50-55 (nit N1) |
| `hazard.py:1393` builds the design | wrong line: 1393 is a comment and the design is at 1400 (N1) |
| `hazard.py:1408-1414` is the no-event rule | wrong lines: 1408-1414 is `current_levels`, and the rule is at 1425-1428 (N1) |
| R3: the softmax network loss is the shipped walk loss | correct at unbounded nodes. `walk_loss` (`hazard.py:2801-2826`) is the weighted multinomial NLL over at-risk person-nodes. At bounded nodes it is quasi-binomial, which is a targeting reparametrisation and does not constrain the initial fit |
| R3: the hazard path assumes the sequential pseudo-hazard construction | partly. `cause_order` is moot for a joint multinomial, because λ is the same law in any order. Two readers do assume it: the nuisance report rebuilds ρ_j and indexes `initial.diagnostics[position]` once per (node, cause) (`validation/longitudinal.py:1595-1606`), and `plan_hazards` counts T×J classifications (`estimator.py:7792-7805`). See M4 and M6 |
| callers `estimator.py:8014`, `drift.py:1986`, `collaborative.py:2021`, `hazard_backward.py:1243`, `:1406` | correct. `drift` (SurvivalDRTMLE) and `collaborative` (SurvivalCTMLE) call with a baseline-only design and no `fit_rows`, so the branch would silently accept `HazardNetwork` in two estimators the plan never scopes (M2) |
| `estimator.py:10062` `LTMLE.__init__`, `:1600` replay recipe stores `outcome_learner` | correct |
| `seed_unset` gives a seeded fit its seed (3.2) | correct for learners resolved by `resolve_learner` (`super_learner.py:815-859`) |
| `learner_family` `_support.py:666` reads an unmarked class as adaptive | correct behaviour, but the function is at 660 (N1) |
| R4: the point rows name no learner and cover a cross-fitted MLP TMLE | correct. `T02.continuous` (stacked, bounded gaussian) covers M, and `T26.continuous` (stacked, missing outcome) covers M-miss (`rows3.py`) |
| R4: the hazard rows cover S-b's H fits | **wrong**. Every longitudinal row keys the level count of each node (`_support.py:1472-1477`, `:1498`). The only cross-fitted competing hazard one-step row is `G32.competing` at `('held','2','2','2','2')`, which is T = 4. S-b runs at T = 6 (`rows.py` output; M3) |
| R4: `classify_key` raises on two matches (`_support.py:1813`) | correct. `SupportRow.matches` (`:1717-1734`) only accepts a learner when it matches. Nothing can exclude a learner (minor m8, Q2) |
| R4: the joint-learner options in `SupportKey.options` are consistent with `is_covered_by` | consistent. `differing_axes` compares `options` by equality (`_support.py:446-459`), so no shipped row covers a joint fit. `("nodes", T)` repeats the treatment axis (m5) |
| `test_sweep_coverage.py` "sees the two new option values covered" (6.2) | **wrong**. `OPTION_AXES` (`test_sweep_coverage.py:57`) leaves out `options`, so nothing forces a joint kind (M5) |
| Shirakawa et al. eqs (12), (14), (16)-(17); App I (45)-(46); Lemma 4.4; Alg 3; App F 30% validation | correct (`sh2.txt` 346-433, 600-680, 1810, 2195-2234). App I uses C_t = 1 for "censored", against the package's C_t = 1 for "observed" (`data.py:15`). The plan's ĉ_t trained on 1 − C_t is consistent with the package convention, but the table cites (45) without saying so (N2) |
| Table 1 coverage 0.99 / 0.95 / 0.78 | the Deep LTMLE⋆ row. The plain Deep LTMLE row reads 0.99 / 0.96 / 0.75 (N3) |
| Kvamme and Borgan eq (7), Sec 2.2 early stopping, Logistic-Hazard | correct (`kvamme.txt` 222-259, 294-326) |
| Farrell et al. published locators | match `sources-farrell.md`, including Theorem 3 covering the ATE and policy value only and the proof's use of the exact minimiser |
| Linear-remainder verdict (2.5) | passes the `linear-remainder-audit.md` test. Every network regresses an observed or generated outcome on the history, and no regression conditions on a fitted index. The shared representation does not change that |
| R6: a separate torch CI job satisfies "Add an optional dependency" | sound (`contributing.md:246-250`). `setup-env` `packages:` installs after the lock, so the CPU index needs its own step, as the plan says |
| R6: bitwise reproducibility on CPU | realistic on one machine and build. `tr.py`: same seed at 1 thread equal True, at 4 threads equal True, 1 against 4 threads equal True (max diff 0.0), and a different seed differs |
| R5: S-a ψ_0 = 0.5 + 1/3 exactly | not exact (m1): −0.00049 |
| R5: S-a propensity in about [0.08, 0.92] | wrong: [0.113, 0.812] (m1) |
| R5: G arms fail coverage (< 0.85) on each law | **wrong on all three laws** (B1) |
| R5: sizing R = 3,200 for two gated rows, from 0.95 at R = 2,400 | plausible as a planning figure. 0.95² = 0.90 < 0.95 needs more than 2,400, and the design test computes the rest. No finding |

## Findings

### B1 (blocker). No G control can show its failure: on every law the main-terms fit covers

The gate "G's 95% coverage is below 0.85, with power at least 0.99" cannot pass, so the roadmap's
acceptance ("cover ... on a law where a main-terms learner is misspecified") is not met. In each
law the residual of the misspecified g is orthogonal, by symmetry, to the residual of the
misspecified Q. The product remainder E[(g_0 − g_n)/g_n · (Q_0 − Q_n)] therefore vanishes, and the
doubly robust TMLE stays nearly unbiased with both nuisances wrong.

- **S-a.** g misses W_2 W_3, and Q misses W_1 W_2, cos(πW_3), W_4² and W_5 W_6. Each product has
  mean zero under W_2 → −W_2. Checks:
  - `sa_g.py 2000` (own cross-fitted TMLE, n = 2,000, R = 2,000): `bias=0.0081 empSD=0.0468 meanSE=0.0469 bias/SD=0.17 coverage=0.944`.
  - `sa_cl.py 200000 3` (cleverly `TMLE(n_folds=5, LinearRegression, LogisticRegression)`):
    `bias=+0.0064 SD@2000=0.0462 bias/SD@2000=+0.14`.
- **S-b.** g misses W_2 W_3, and the hazards are even in W_2. `sb_g.py 40000 2` (cleverly hazard
  one-step, main-terms logistic, n = 40,000): |bias| / SD at n = 2,000 is at most 0.31 over all
  nine cause-1 rows (`ate ... t=6: bias=+0.0072 ... +0.31`). This is within the draw's own noise of
  about 0.22.
- **S-c at T = 5.** `sc_g.py 50000 5 2`: `always bias/SD=+0.09`, `never +0.13`, `ate -0.01`.

Remediation: redesign each law so that the predicted G bias reaches at least 2.5 SD at the
declared n, giving G coverage well under 0.85. One way is to put one nonlinear direction in both
the g residual and the Q residual. For example, `logit g` gains `+1.2 (W_4² − 1/3)` and the effect
modifier keeps `W_4²`; in S-b, the treatment-by-covariate hazard term shares a covariate with the
misspecified g term. Compute the G limit bias in the design test from a large-n main-terms fit, as
`sb_g.py` does, before the declaration. Re-run this check on the new laws.

### B2 (blocker). S-c has a practical positivity failure, so the gated J rows would measure truncation, not the learner

`sc_w.py` (true g, 10^6 units): for always-treat, the share of follower weight mass at cumulative
probability below the default bound 0.01 (`DEFAULT_LTMLE_G_BOUNDS = (0.01, 1.0)`,
`utils/bounds.py:38`) is:

- T = 5: 0.423. The IPW mean with weights bounded at 0.01 is 0.2672, against an unbounded mean of
  0.2988. The influence-function SD is 5.1.
- T = 10: 0.755. The bounded IPW mean is 0.3010, against 0.5054. The influence-function SD is
  34.0, and the maximum weight is 80,396.

Never-treat at T = 10 is 0.485. The GLM LTMLE at n = 50,000 and T = 10 moves from −0.154 (seed 3)
to +0.047 (seed 4) between draws, against a reported SE of about 0.014 at that n (`sc_g.py`,
`sc_g2.py ... 0.01`). With a bound of 1e-6 its SE at n = 2,000 is 1.74 (`sc_g2.py ... 0.000001`).
About 110 to 160 of 2,000 units follow always-treat (`sc.py`).

The SE-ratio band [0.93, 1.07] and the coverage rule would then fail, or pass, for reasons that
have nothing to do with the transformer. The G arm's reading is also confounded.

Remediation: make treatment persistent, for example
`logit P(A_t = 1) = −1.5 + 3 A_{t−1} + 0.7 tanh(L_t) − 0.5 W_2 A_{t−1}`, so that the static regimens
keep their followers. Declare a positivity budget in the design test: the share of follower weight
mass below the declared bound is under 1%, and the effective sample size is stated per regimen and
per record. Add an oracle-nuisance arm cell on its own seeds that must be calibrated before any
J reading. State the W distribution and L_0, A_0 (see m2).

### M1 (major). The TD counterfactual pass must also set C_{t+1} to "observed" and seed V_{k+1} = 0 per horizon. Neither is stated or tested

Section 2.3 sets only "every treatment token" to the regimen. Q^r_{t+1} is
E[· | H_{t+1}, A_{t+1} = d, C_{t+1} = 1]. A follower that is uncensored at t and censored at t+1
has an observed `C_{t+1}` token of 0. Data convention: C_t = 1 means "still under observation
after t" (`data.py:15`), and `A_{t+1}` and `L_{t+1}` are observed for such a unit. Reading
Q̂_{t+1} at its observed token evaluates the head off its training support. The error vanishes on a
law without censoring, which is exactly where a check would be blind; S-c censors 2 to 3% per node
(`sc.py`). The survival seed is also missing: on a survival fit at horizon k the target at k is
Y_k (`fit_regimen` docstring, `sequential.py:4962-4967`), while the plan states V_{T+1} = Y only.

Remediation:
- Define the regimen pass as setting A_s to d_s and C_s to 1 for every s.
- Give each horizon its own seed V^{r,k}_{k+1} = 0.
- Add a witness: on a panel where some followers are censored at t+1, V̂_{t+1} equals Q̂_{t+1}
  read at C_{t+1} = 1.
- Add a mutation control: with the observed C token the loss changes.

On R2 otherwise: one pass gives the exact target on followers through t, for static arms and for
deterministic rules that read the history, including L_{t+1}, which is observed for those units.
The head placement (π at L_t, c at A_t, Q at C_t) is right for the order (W, L_t, A_t, C_t, Y_t).

### M2 (major). The refusal and scope list leaves well-posed compositions unaddressed

CLAUDE.md requires an explicit refusal or explicit support for each. Part (c):

- Repeated outcomes (`Repeated`, where Y_s is a covariate of H_{s+1}). The token layout in
  section 2.3 assumes a survival or end-of-study outcome.
- Declared known mechanisms (`treatment_probabilities=`, `censoring_probabilities=`,
  `mechanism_law="sample"`, `Mechanism.known_treatment_nodes`, `sequential.py:390-396`). The heads
  must not replace a declared factor.
- Nodes with no censored unit, where the shipped factor is exactly 1 and no learner is fitted
  (`Mechanism.no_censoring_nodes` / `no_censoring_folds`, `sequential.py:379-389`).
- Continuous or mixed treatment nodes. The refusal text names levels, and such a node has none.

Part (b):

- `HazardNetwork` in SurvivalDRTMLE (`drift.py:1986`) and SurvivalCTMLE (`collaborative.py:2021`).
  The branch accepts it in both, and the plan neither scopes nor refuses it.
- Separable regimens (`cause_order`, `estimator.py:8023`).
- `resolve_learner` calls `_validate_learner`, which requires `fit` and `predict` or
  `predict_proba` (`library.py:121-128`). A learner with only `fit_hazards` and `predict_hazards`
  raises `TypeError` before the branch is reached.

Remediation: add each item to the section 1 tables with its reason code and text, or mark it
supported with a test. Give `HazardNetwork` a `fit`/`predict_proba` that raises the section 1
refusal, or exempt the protocol in `_validate_learner`.

### M3 (major). The support labels do not match the section 0 claim or the S-b registration claim

Section 0 says "Every interval this row ships ... rests on cross-fitting". In-sample fits with these
learners get intervals through rows that name no learner: `T01.continuous` (point, in-sample) and
`G30.*`, `G31.*`, `G63.held.in_sample` (hazard, in-sample, T = 5) (`rows.py`, `rows3.py`). The
in-sample joint fit is labelled experimental for the reason X91 d1 gives, but an in-sample
`HazardNetwork` fit at T = 5 would read `wald`.

Separately, S-b at T = 6 two-cause cross-fitted matches no row; `G32.competing` is T = 4. H's gated
rows would therefore license nothing, and "S-b adds no support row" is wrong.

Remediation:
- Either give the torch learners a family marker that in-sample rows do not cover (with a pinned
  test), or drop the section 0 sentence and state in the docs that in-sample network fits inherit
  the in-sample rows.
- Run S-b at T = 4 to land on `G32.competing`'s key, or register a T = 6 row from S-b.

### M4 (major). The planned-fits preview is not in the plan

`refit_plan` and `_planned_fits` must equal the fits a refit makes for every kind in `KINDS`
(`tests/unit/test_planned_fits_refit.py:1-10`), counted on the classes in `_final_estimators`
(`:59-77`). The plan adds three kinds, but:

- `plan_hazards` counts one classification per node and cause (`hazard.py:1480`,
  `estimator.py:7792-7805`), not K network fits.
- The LTMLE preview (`_plan_outcomes`, `estimator.py:7682`) counts per-node outcome and pseudo fits.
- The torch classes are not final estimators.

Remediation: add the preview branches for `HazardNetwork` and `joint_learner` to sections 3.4 and
3.5, add the torch classes to `_final_estimators` when torch is present, and run
`test_planned_fits_refit` in the torch job.

### M5 (major). Adding the torch kinds to `KINDS` breaks the fast suite, and the coverage guard does not see the new options

`tests/unit/_capability_sweep_support.KINDS` is imported by 43 test modules (`grep -rln`), and many
of them build every kind. Without torch, which is the fast suite's default environment, those
modules fail, or need per-kind skips in each of them. Separately, `test_sweep_coverage` scans
`OPTION_AXES = ("outcome", "missing", "treatment", "weighting", "splitting", "dependence")`
(`:57`) and not `options`, so the two new option values never become required elements.

Remediation: keep a separate `TORCH_KINDS` mapping. Add torch-marked parametrisations of the
capability sweep, the plot result matrix (`test_plotting_result_matrix.py:1546`) and the
planned-fits test over it, and run them in the torch job. Correct the 6.2 sentence. If an
options-axis guard is wanted, that is a separate change.

### M6 (major). The seam contract misses fields that downstream inference reads

- **Part (c).** `StitchedInitial.regression_target` and `constant_folds` feed `_targeted_step`
  (`sequential.py:5958-5962`), then `constant_nodes` and `boundary_cells` (`:4560-4600`), then the
  boundary-node variance supplement. A network never predicts a constant fold exactly, so the plan
  must define both fields: Z^r_t composed from the fold's own Q̂_{t+1} on held-out rows, and
  `constant_folds` from the training targets, as the shipped recursion does. `diagnostics` is typed
  `SuperLearnerDiagnostics`.
- **Part (b).** The nuisance report indexes `InitialHazards.diagnostics` once per (node, cause)
  (`validation/longitudinal.py:1595-1606`), which is not one record per fold.
  `no_event_nodes` is the intersection over folds (`hazard_backward.py:1265-1267`) and is a
  full-sample property in `fit_hazards` (`hazard.py:1425-1428`). The plan's "from the per-fold
  empty cells" and its test ("a cause with no event at a node in a fold ... lists the cell")
  contradict that.

Remediation: specify each field. Change the test to "zero hazard for that fold's held-out rows;
listed only when no fold's training rows hold the event". Add a pinned test that a joint fit with
a constant-target node gets the same boundary reading as the shipped fit.

### m1 (minor). S-a truth and propensity numbers

Q_0(1, W) reaches 4.25 (`sa.py`), so truncating at [−4, 4] shifts the truth by −0.000494
(SE 5e-6, `sa2.py`). The propensity range is [0.113, 0.812]: 1% to 99% quantiles 0.173 to 0.724.
Remediation: truncate ε symmetrically at ±1.5, which preserves the mean, declare bounds
[−4.5, 6.0], and correct the range.

### m2 (minor). S-b and S-c laws are underspecified

S-b writes "logit λ_l" and then "normalized through the multinomial form". `sb.py` read these as
softmax logits, which gives per-node cause-1 hazard 0.064 to 0.109, cause-2 hazard about 0.053 and
censoring about 0.047. S-c gives no W distribution and no L_0, A_0. Remediation: state the
parametrisation and every initial value.

### m3 (minor). The truncation replay of a joint fit should re-target the retained initials

The cross-fitted initials are untargeted and do not depend on `g_bounds`. Retraining the networks
at every bound (6.2) costs (bounds + 1) × K fits. It also needs `_fitted_replay_matches`
(`estimator.py:12643`) to hold bitwise, and the random-state audit (`estimator.py:1662-1716`) to see
the joint learner. Remediation: retain the stitched initials and the mechanism on the draw, as the
hazard replay does (`estimator.py:12188-12210`).

### m4 (minor). `seeded()` mutates process-global state

`torch.set_num_threads(get_thread_limit())` fails when the limit is `None` (`_threads.py:188-196`).
Global RNG fork and seed, and the global thread count, race when fits run on threads
(`require="sharedmem"`, `_threads.py:56-62`). Remediation: use a local `torch.Generator` for
initialisation and shuffling, leave the thread count alone when the limit is `None`, and document
"reproducible on one machine and build".

### m5 (minor). Support-key details

`("nodes", T)` repeats the treatment axis, which already holds one level entry per node
(`_support.py:1472-1477`), and the options tuple is not sorted despite its docstring. For a joint
fit, `_longitudinal_nuisance_learners` (`_support.py:1553`) would resolve the unused
`outcome_learner=None` to the default library, so clustered joint fits could get
`adaptive_nuisance_measured`. Remediation: drop `nodes` or keep it with a note. Report the joint
learner as the outcome and pseudo learner of the joint key.

### m6 (minor). Docs page list

Add `docs/technical-reference/scope-and-refusals.md` (the new refusals),
`docs/user-guide/methods-learners.md`, `docs/user-guide/run-time-and-memory.md` (network refit
costs) and `docs/getting-started/installation.md` (the extras table). No `docs/` or `tests/` file
references X94 outside `docs/roadmap.md:76`, `:165` and `:1497`.

### m7 (minor). Test witnesses

- The early-stopping test is vacuous when `best_epoch_` is the last epoch. Assert
  `best_epoch_ < n_epochs_` on a fixture that overfits.
- The part (c) stub must also return the shipped `Mechanism`, or the fit must pass explicit
  mechanism learners, to reproduce the shipped fit to 1e-12.
- Add the same stub seam test for part (b): a `JointHazardLearner` stub that returns the shipped
  hazards reproduces the shipped fit.

### m8 (minor). Q2 needs an exclusion mechanism that does not exist

`SupportRow.matches` only accepts a learner on a match (`_support.py:1717-1734`). A learner-named
row beside the generic row makes `classify_key` raise. Remediation: see Q2.

### N1 (nit). Line references

`hazard.py:45-49` should read 50-55, `:1393` should read 1400, `:1408-1414` should read 1425-1428,
and `_support.py:666` should read 660.

### N2 (nit). Censoring convention

State that App I's C_t = 1 means "censored", the package's means "observed", and that ĉ_t is the
censoring probability whose complement enters `Mechanism.censoring`.

### N3 (nit). Table 1 variant

Name the Deep LTMLE⋆ variant behind 0.99 / 0.95 / 0.78.

## Open questions

- **Q1.** Followers only, with the M1 fix. It is exact with one pass per regimen, it uses the rows
  the shipped recursion regresses, and the targeting never reads non-follower Q̂. Agree.
- **Q2.** A learner-named shortfall row is workable only if a new `SupportRow` field (for example
  `excluded_learners`) stops the generic row from matching, with a test that no fit matches both.
  Specify it in PR A, before S-a is declared. Otherwise a red M cell changes no label and the gate
  has no consequence. Diagnosis and the owner row stay as the plan says.
- **Q3.** Agree with the defaults as the measured configuration. Also standardise the regression
  target inside `fit` (S-a's Y spans about [−4, 6]) and record the epochs used per fold in the
  diagnostics.
- **Q4.** No T = 20 record on this law. At T = 10, 75% of always-treat weight mass already sits
  below the bound (B2). Reconsider T = 20 only after the redesigned law's positivity budget is
  computed at 20 nodes.

## Remediation (plan rev 2)

| finding | outcome | plan section | note |
| --- | --- | --- | --- |
| B1 | adopted | 2.2, 5 (common rules), 5.1-5.3 | each law shares `f(W)` between `g` and the effect or hazard term. Checked with cleverly at large n: S-a G bias +4.5 SD; S-b +4.1 to +5.5 SD on four targets (−2.3, −2.4 on the two `a = 0` risks, reported not gated); S-c +4.2 to +4.5 SD on always and the difference (never −1.7, −2.0, reported). G gated only where ≥ 2.5 SD |
| B2 | adopted | 5.3 | persistent treatment; mass below 0.01 is 0 at T = 5 and 10, ESS stated; design test fails at 1%; oracle arm O with declared true mechanisms must be calibrated first |
| M1 | adopted | 2.3, 4 | regimen pass sets `A_s = d_s`, `C_s = 1`; seed per horizon; witness and two mutation controls |
| M2 | adopted | 1 (new "Supported compositions" table, refusal rows), 3.4 | DR/CTMLE and separable supported with tests; repeated outcomes, non-binary and non-numeric nodes, `fit_rows`/`current_levels` refused; known mechanisms and no-censoring nodes supported; `fit`/`predict_proba` raise; `_validate_learner` accepts the protocol |
| M3 | adopted | 0, 3.6, 5.2 | `in_sample_network` qualifier makes in-sample network fits experimental; S-b moved to T = 4 on `G32.competing` |
| M4 | adopted | 3.3, 3.4, 3.5 | `_final_estimators`, `plan_hazards` K fits, `_plan_outcomes` K joint fits; planned-fits test in torch job |
| M5 | adopted | 4 ("Torch sweep kinds"), 6.1, 6.2 | separate `TORCH_KINDS`; 6.2 sentence corrected; options-axis guard left alone |
| M6 | adopted | 2.3 (field table), 2.4, 3.4, 4 | `regression_target`, `constant_folds` with constant prediction, separate `network_diagnostics`; `no_event_nodes` full-sample, test changed |
| m1 | adopted | 5.1 | clip ±1.5, ψ0 = 0.5 exactly, `q_bounds` (−5, 6.5), propensity [0.128, 0.908] measured |
| m2 | adopted | 5.2, 5.3 | softmax parametrisation, W law, `L_0 = A_0 = 0`, rates stated |
| m3 | adopted | 3.5, 6.2 | truncation replay re-targets retained initials; recipe and random-state audit see the joint learner |
| m4 | adopted | 3.2 | local generator via `torch.nn.init(generator=)`, no global fork or seed, threads left alone when limit is `None`, claim "one machine and one build" |
| m5 | adopted | 3.5 | `("nodes", T)` dropped; options built sorted; joint learner reported as outcome and pseudo learner |
| m6 | adopted | 7 | four pages added |
| m7 | adopted | 4 | `best_epoch_ < n_epochs_`; stub returns the shipped `Mechanism`; part (b) stub seam test |
| m8 | adopted | 3.6, Q2 | `SupportRow.excluded_learners` in PR A with no-double-match test |
| N1 | adopted | 2.4, 3.3, 3.4 | lines corrected |
| N2 | adopted | 0, 2.3 | convention stated |
| N3 | adopted | 0 | Deep LTMLE⋆ named |
| Q1-Q4 | adopted | 9 | Q3 target standardisation and per-fold epochs recorded; Q4 no T = 20 |
