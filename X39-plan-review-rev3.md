# X39 plan review (rev 3 and rev 3.1)

**Verdict: amend then implement.** The rev-2 blocker and the six majors are resolved in design, and
every sampled number reproduces. But four families of declared controls and witnesses cannot reach
their own floors on the declared laws, because the declared GLM is almost efficient there. The
design test would stop the row at step 3. Under the Python-only scope (2026-10-14), one of those
gaps also leaves the roadmap claim "exercise a nonzero targeting update" without working evidence.
Amend sections 4.2, 5.2, 5.3, 5.4, 5.6 and 7 as below, then run a focused re-review of those
sections. No new architecture is needed.

Counts: **1 blocker, 4 major, 7 minor, 1 nit.**

Reviewer: adversarial statistical review, 2026-10-14, cleverly-tmle `bb7a0ce`, plan rev 3.1.
Scratch: `_x39/review3/` (scripts `bwsd.py`, `wit.py`, `untg.py`, `untg_w.py`, `untg_mix.py`,
`polnec.py`, `polinput.py`, `perq_check.py`; logs beside them). Every command ran with
`/home/claude/cleverly-tmle/.venv/bin/python` and `OMP_NUM_THREADS=1`, at most two processes at a
time, and every log ends with `exit 0` unless quoted otherwise. No file other than this review and
the scratch folder was written.

**Scope.** The coordinator relayed the user's scope change during the review: X39's R comparator
phases (R `ltmle`, R `lmtp`, G0, G-P, G1, the `9996b04` adapters and image) are deferred, and X39 is
accepted on its Python evidence. The R-side design and the R budget are therefore not reviewed. The
last section lists what the plan must change to stand without the comparators.

**What the exact law says about the declared GLM.** On $L_R$ the declared GLM's limit curve has
almost the efficient SD: $\sigma_\infty/\sigma_{\mathrm{eff}}$ is 1.007 to 1.009 for `low`, `respond`,
`mix`, `respond_vs_low` and `mix_vs_low` at K = 5, m = 3, and 1.007 to 1.034 at m = 2
(`review3/dinf_5_{2,3}_R.log` against `ec_5_{2,3}_pilot.log`). So its outcome error is small. Every
quantity that is a product of a mechanism error and that outcome error is small too: the fluctuation
$\varepsilon_t$, the untargeted plug-in bias, the ignored-censoring bias. Findings 1 to 3 follow from
this one fact.

## Rev-2 findings

| rev-2 finding | status | evidence in this review |
| --- | --- | --- |
| B1 G-P is an RMS that dilutes one replicate | **resolved in design; moot under the Python-only scope** | the gate is now per replicate (section 5.4). Deferred-row note A records one gap |
| M2 one law per arm count | **resolved** | `perq_check.py` recomputes the rule from `lawscan*.jsonl` (36 grid laws, $B \ge 0.25$) and reproduces all nine fallback laws, their $n_\kappa$ and the two band laws. `exactcrit.py` reproduces `high` K = 4 on (0.75, 0.1, 3.5) at 106,415, and `high_vs_low` 123,271 and `switch` 119,056 K = 5 on (0.5, 0.05, 3.5). $D_\infty$ is lighter-tailed than $D^*$ for all 14 quantities checked at K = 5, so the $D_\infty$ pass moves nothing now. Minors 3 and 4 |
| M3 both-wrong controls below 3 SD | **resolved for `double_robustness`; minor 1; S3 controls under-specified (major 4)** | picks reproduce. A sample check confirms the exact biases (C2: 0.0490 against 0.0483; C4: 0.0588 against 0.0591). But the true sampling SD exceeds the limit-curve SD the rule reads |
| M4 $c_t \equiv 1$ witnesses blind | **resolved for the censoring factor; not for the other mechanism-side witnesses (major 2)** | `mutg.py 3 3 0.1 3.5 1.0 4 GLM` rerun is byte-identical to `mutg_3_3_g4_glm.log`. The $\gamma_C$ ladder moves only censoring products |
| M5 per-arm sizing branch | **resolved** | `sizing4.f1_R`: R = 3,200 for k = 16 and 17 (family 0.960, 0.957), 3,600 for k = 32 (0.975), as stated. F2 operating characteristics read from `sizing4_3200.log` match the plan's table. Nit 1 |
| M6 one-frame sample archive | **resolved in design; moot under the Python-only scope** | `PhaseResult(samples=None)` is the contract for a study with no reference (`tests/studies/evidence/replication.py:91-107`), so a Python-only study writes no sample |
| M7 `OracleRegression` skips the regression path | **resolved in principle; one declared mutation is blind (major 3)** | `perplan.log` reproduces (difference 0.0) |
| minors 1, 2, 3, 6, 7, 10 | resolved | minor 6: section 7 and the remediation row still carry rev-3 resume counts (minor 5) |
| minors 4, 5, 8, 9 | R-side; moot under the Python-only scope | |
| nit (2.1 against 2.22) | resolved | |

## New findings

### 1. Blocker: the necessity controls cannot fail, so the plan's own 3 SD floor stops the row, and the targeting claim has no working evidence once G-P leaves

Section 5.3 requires "each control's exact-law displacement must be at least 3 SD of its own limit
curve at its n". The plan computed it only for the both-wrong controls. The other bias-family
controls, computed exactly on the weighted frame at the cell law and cell n of section 5.2 (the SD
is the targeted arm's limit curve over $\sqrt n$):

| family, control | m, K, law, n | exact bias | SD | displacement | log |
| --- | --- | ---: | ---: | ---: | --- |
| `targeting_necessity`, `respond__untargeted` | 2, 3, $L_R$, 4,000 | -0.0004 | 0.0187 | **0.02** | `untg_3_2.log` |
| same | 2, 4, $L_R$, 4,000 | +0.0019 | 0.0248 | **0.08** | `untg_4_2_4000.log` |
| same | 2, 5, $L_R$, 4,000 | +0.0029 | 0.0339 | **0.09** | `untg_5_2_4000.log` |
| same | 3, 3, $L_R$, 4,000 | -0.0010 | 0.0321 | **0.03** | `untg_3_3_4000.log` |
| same | 3, 4, $L_R$, 16,000 | +0.0005 | 0.0257 | **0.02** | `untg_4_3_16000.log` |
| `targeting_necessity`, `policy__untargeted` | 2, 3 / 2, 5 / 3, 3, $L_R$, 4,000 | -0.0010 / -0.0007 / -0.0035 | | **0.09 / 0.05 / 0.20** | `untgmix_*.log` |
| `censoring_necessity`, `policy__k5__ignored` | 2, 5, $L_R$, 4,000 | +3.1e-4 | 0.0143 | **0.02** | `wit_noc_5_2.log` |
| same | 3, 5, (1, 0.05, 3.5), 96,000 | +2.6e-4 | 0.0058 | **0.04** | `wit_noc_5_3.log` |
| `policy_necessity`, `uniform_control` | 2, 5, $L_R$, 4,000 | -0.0261 | 0.0142 | 1.83 | `polnec.log` |
| same | 3, 5, (1, 0.05, 3.5), 96,000 | -0.0012 | 0.0058 | **0.21** | `polnec.log` |

The untargeted plug-in is the sequential regression of the declared GLM on followers (and on the
at-risk rows with arm-indicator blocks for the policy, `sequential.py:1596-1626`). A saturated
learner in the same code returns the truth to 1e-16 in every run, which checks the recursion. The
ignored-censoring arm sets every retention column to 1 and keeps the regressions on uncensored rows,
as section 5.2 states.

Consequences:
- Every control above except the binary uniform policy has a true standardized bias below the 0.25
  band. It would *pass* its bias interval, which section 5.6 calls a design defect. The design test
  stops the row at step 3 under the 3 SD rule, and section 5.3 gives these families no candidate
  rule, so the stop is certain.
- `categorical_probability_necessity` and `rule_necessity` were not computed (finding 2 explains
  why the first cannot be built as declared). Their shifts are a product term and a law-free truth
  difference, so they need the same check.
- With R deferred, the roadmap's "exercise a nonzero targeting update" rests on `targeting_necessity`
  and the $\varepsilon_t$ witness. Both are inert on the declared laws (this finding and finding 2).
  G-P's targeting move was the only other reader. The claim is unsupported as planned.

Remediation. Give every bias-family control the both-wrong treatment, declared before any pilot:
an ordered candidate list scored exactly on the weighted frame, the first candidate at 3 SD wins,
and a stop when none does. The candidates can vary the outcome learner (declared GLM, W-blind GLM,
intercept only: with the known mechanism the targeted positive stays unbiased for any learner, the
H2 case of section 2.3), the witness law (the $\gamma_C$ ladder for censoring), and, when the
estimand allows, the cell n (displacement grows as $\sqrt n$; raising n moves a cell further into
its regime, as the power rule already does). For `policy_necessity` at m = 3, list control policies
whose mean differs from `mix` by at least 3 SD (uniform reads 0.21). The W-blind GLM alone is not
enough at 4,000 (`untgW_*.log`: 0.98, 0.39 and 0.31 SD for `respond`), so the list needs the n
step or the intercept learner. Never lower the 3 SD floor.

### 2. Major: three declared exact witnesses cannot meet their floors, and the $\gamma_C$ ladder cannot rescue them

(a) **Targeting witness.** Section 4.2 requires $\lvert\varepsilon_t\rvert > 10^{-3}$ at every node,
skipping node $t$'s update to move the estimate by more than $10^{-4}$, and each value at 5 times its
floor, on $L_R$ and on every fallback law. `wit.py ... eps` (declared GLM, known mechanism):

```
L_R K=5 m=3:  low t=1 eps=+8.72e-07  high t=1 eps=-4.34e-06  low t=2 +2.18e-05  high t=2 -2.49e-04
              13 of 20 (plan, node) pairs reach 1e-3; 5 of 20 reach 5e-3 (respond t=1, t=5; every plan at t=5)
L_R K=3 m=2:  low t=1 eps=+4.64e-05  high t=1 eps=-6.55e-05  mix t=1 eps=-1.80e-04
(0.25,0,3.5) K=3 m=3:  low t=1 eps=+3.84e-06  high t=1 eps=-9.02e-06  low t=2 +1.43e-05
```

At node 1 the GLM's W column absorbs almost all of the W-dependent clever covariate, so
$\varepsilon_1$ is near zero by construction. The skip-node-1 move is of the same order. The rule has
no ladder, so the design test stops.

(b) **Third arm.** `cleverly` refuses probability columns that do not sum to one:
`DataError: each row of treatment_probabilities at node 'A1' must sum to one` at every node
(`wit_third_5_3_LC.log`). The binary complement $P(A_t = 1) := 1 - P(A_t = 2)$ never sums to one.
The shipped route is a learner (`BinaryComplementMechanism` wraps `KnownCategoricalMechanism`,
`categorical_longitudinal_common.py:121-141`), which section 3.2 says does not extend past two
nodes. So the witness, and the `categorical_probability_necessity` control on samples, have no
implementable route as written.

(c) **Policy input.** Dropping $A_{t-1}$ from the `mix` frame estimates a different policy, so the
exact shift is a truth difference and does not depend on the law. `polinput.py 5`: per node
-1.60e-3, -2.63e-3, -4.65e-3, -3.91e-3, all below $5 \times 10^{-3}$; at every node at once
-1.34e-2. The $\gamma_C$ ladder scales only the censoring terms, so it cannot move (b) or (c), nor
the `respond` lagged-rule witness (a truth difference too, and undefined at node 2, where
$L_{t-1} = L_1$ does not exist).

Remediation. (a) Run the targeting witness with a declared candidate learner list whose node-1
$\varepsilon$ is large (a W-blind GLM, then intercept only), chosen by the exact values, or record
each exact value and floor it at a tenth of the record, never below 1e-8 (exact-frame noise is
1e-12). (b) Add a K-node known-mechanism learner to `long_horizon_common.py` that reads the
probability columns by node and returns the complement for the mutation, and use it for both the
witness and the property control. (c) State whether each treatment-side mutation is per node or at
every node, give each its own declared ladder (law-free shifts need a different plan or a
whole-path mutation, not a larger $\gamma_C$), and define the lagged rule at node 2.

### 3. Major: the `OracleOffsetGLM` pseudo-outcome mutation is blind by the plan's own statement

Section 4.2 (row "the regression path under a correct outcome") states that unmutated "every
coefficient and every $\varepsilon_t$ is 0 to `1e-8`". With $\varepsilon_{t+1} = 0$ the targeted
next-node value equals the untargeted one, so the mutation "the pseudo-outcome taken from the
untargeted instead of the targeted next node, with the constant mechanism" changes nothing on the
exact frame. Its required move of more than $10^{-3}$ cannot occur, and the design test stops.

Remediation. Run that mutation where $\varepsilon \ne 0$: the declared GLM (or the W-blind GLM of
finding 2) with the known mechanism, on the exact frame. Keep the other two `OracleOffsetGLM`
mutations (at-risk rows, follower mask), which change the fitted rows and are not blind.

### 4. Major: the S3 multiply robust patterns and their controls are not specified enough to compute

- Section 4.2 writes the pattern as "`OracleOffsetGLM` at even nodes and the section 5.3 control
  mechanism at odd nodes". Read literally, the odd nodes then carry a wrong mechanism and the GLM, so
  both nuisances are wrong there and the "estimate equals the truth to 1e-10" witness fails (Díaz et
  al., Lemma 4, needs one right nuisance at each node). Section 5.2 says "`OracleOffsetGLM` or the
  GLM, true mechanism or the section 5.3 control mechanism, per node", which does not say which node
  gets which.
- "The section 5.3 control mechanism" has no value for S3: S3 has no `double_robustness` family, and
  the picks C2 and C4 are for S1 and S2. The C3 to C5 candidates also change the outcome learner,
  which the pattern fixes to `OracleOffsetGLM` or the GLM.
- `node3_both_wrong_control` and `ltmle_P_odd_control` "take the same list and rule", but the list is
  defined for whole trajectories. A node-3-only misspecification and an LTMLE fit of a pattern are
  not candidates of that list.
- "The pattern's mechanism steps down the section 5.3 candidate list" gives no order for a pattern
  whose positive and control share the mechanism. Changing it for the control changes the positive.

Remediation. Declare, per pattern, the nuisance at every node (for example P_odd: odd nodes the true
mechanism with the GLM; even nodes `OracleOffsetGLM` with candidate mechanism M). Declare one
mechanism-candidate list for S3 (C1, C2 and the C4 mechanism with the pattern's own outcome
learners), the order in which the positive's mechanism is fixed before the controls are scored,
and a node-3 analogue of each candidate. Then each S3 control has one computation and one stop.

### Minor findings

1. **The both-wrong displacement reads the reported curve, not the sampling SD.** With both
   nuisances wrong, the estimator's variance includes the outcome-fit term that its reported curve
   omits. `bwsd.py` (draws at n, the declared candidate, one fit per draw):

   ```
   m=2 C2 n=10000 reps=400: bias +0.0490 empSD 0.0327 meanSE 0.0277 ratio 1.179  -> 3.45 / 1.179 = 2.93 SD at 40,000
   m=3 C4 n=12000 reps=300: bias +0.0588 empSD 0.0509 meanSE 0.0362 ratio 1.407  -> 3.20 / 1.407 = 2.27 SD at 48,000
   ```

   The mean SE equals the plan's limit-curve SD (0.0114 x sqrt(6) = 0.0279; 0.0185 x 2 = 0.037).
   Both controls still fail their bias band with probability near 1, so no verdict changes. State
   that the 3 SD rule reads the limit curve as a declared margin, or score candidates on the
   sampling SD (the design test can take it from the 1,000-replicate bias pilot).
2. **The root-n control rung is paraphrased wrong.** Section 5.3 says the 4,000 rung "must resolve
   (coverage interval clear of 0.95 on one side)" and calls a straddle a design defect. The shipped
   rule passes when the upper limit is below 0.95 *or* the lower limit is at least 0.90
   (`property_verdicts.py:310-319`). A rung near its regime reads coverage about 0.94 to 0.95, so a
   design test written from the paraphrase stops the row for a cell the shipped rule passes. Quote
   the shipped rule.
3. **"Only that law admits the `high` mean" is false.** Eleven grid laws admit the K = 5, m = 3
   `high` mean at 128,000 (`perq_check.log`). The band's law is still (0.25, 0, 3.5), because it is
   the most depleted of the eleven. Reword sections 5.1 and 5.2.
4. **The $D_\infty$ repeat reads as a discretionary step.** "The design test repeats every assignment
   with $D_\infty$ and may move a quantity" should read: $n_\kappa$ is computed from
   $\max(\kappa_{D^*}, \kappa_{D_\infty})$, and the rule of section 5.1 is applied to that. The
   criterion table already says both curves, so this is wording only.
5. **Stale cloud numbers.** Section 7 (RM39b2 row) says "about 73 hours, about 36 resumes", and the
   rev-3 remediation row Q11 says "about 36 times". Section 5.6 and Q11 say about 415 CPU-h, 104
   hours and 52 resumes.
6. **"A row is gated in exactly one scenario, the one on its law" does not pick one when two
   scenarios share the law.** For example, the `low` mean at K = 5, m = 3 is fitted on $L_R$ in
   `sdr_categorical_k5` (116,000) and `sdr_policy_k5` (48,000). Likewise `categorical_k5` and
   `categorical_k5_crossfit` share plans and law, and the second is a different estimator. Name the
   gating scenario per row in the design test.
7. **The criterion keeps contrasts the scenarios do not publish.** `perq_check.log` lists
   `switch_vs_high` among the $L_R$ failures. No scenario row reads it, so it is outside
   $\mathcal Q$. The design test should derive $\mathcal Q$ from the scenario rows, not from the scan's
   name list.

Nit 1. `sizing4.py` prints the 99th percentile of R as 6,004 and 5,604 (`np.quantile`
interpolation). R is on the 400 ladder, so quote 6,000 and 5,600.

## Notes for the deferred comparator row (not scored)

- A. $\tau_{GP}$ comes from "the scenario's 400-replicate pilot", but that pilot is Python and runs in
  the cloud, where R never runs. R's move (`ltmle` targeted minus `gcomp=TRUE`) is not available at
  step 3. The deferred row must compute it locally, or define the move from `cleverly`'s own
  targeted fit minus `untargeted_plugin`.
- B. G0's memory gate measures one replicate in a fresh process. A worker holds a chunk and grows
  its heap over many replicates, and the plan does not say what is measured (R process high-water
  mark or the container's cgroup peak). The deferred row should measure a full chunk in one worker,
  read the cgroup peak, and run with `--memory` set.
- C. The chunked hand-off assumes that R consumes each chunk as Python writes it. The shipped driver
  runs the Python phase to the end first, so all chunks exist at once (the plan's own 12, 85 and
  73 GB).

## Changes needed for Python-only acceptance

**What only the R phase carried.**

| claim or control | carried by | Python-only status |
| --- | --- | --- |
| per-replicate agreement with an independent implementation (G-P, S1 `binary_k*`) | R `ltmle` | lost. The exact witnesses (curve equals `eif()`, estimate equals `truth()`, against an oracle that imports nothing from `cleverly`) check the same algebra on the exact law. Sample-only paths (a Q clip at 1e-4, near-bound weights) have no independent check, only truth rows. The pages must say so |
| equality of all-policy plans with `lmtp` (G1: `coin`, `mix`, one and five folds) | R `lmtp` | lost. The saturated-learner witness covers every plan at every K exactly |
| margins rows (stratified against pooled; MSM projection pairing; per-fold `9996b04`) | R | lost with no gated consequence; each was a label, not a gate |
| the targeting move ($\ge 10^{-4}$ RMS, read by G-P) | R `ltmle` | lost. The only Python readers are `targeting_necessity` and the $\varepsilon_t$ witness, both inert on the declared laws (finding 1, finding 2a). **Fix them, or the roadmap's "exercise a nonzero targeting update" is unsupported** |
| the `9996b04` audit and pin | reading plus G0 | the reading (section 5.5, verdicts 1 and 2) needs no run. The pin decision and G0 move to the deferred row |

**Does every gated Python claim have something to measure?** Yes, once findings 1 to 4 are fixed:
calibration (`interval_calibration` and its three controls), the covariance and leakage controls the
roadmap names (`inflated_se_control`, `crossfit_overfitting`, the K = 5 leakage witness), double
robustness, sequential double robustness, the necessity families, root-n, size and power, the band,
and the primary truth rows. The truth rows are needed: they are the only gated bias and coverage
rows for the static and `switch` means and contrasts at K = 3 and 4, and for the cross-fitted plans
other than the two property cells.

**Edits to the plan.**

1. Section 1.1 and Q6: keep the three study records. The "one reference per record" rationale moves
   to the deferred row, and keeping the split lets that row attach references without
   re-registering. Each record declares `reference=None`, as `few_cluster_crossfit_ltmle.py:131`
   and the other reference-less registered studies do.
2. Section 3.4 and step 4a: drop the R runners, the two `9996b04` adapters and the Dockerfile. None
   enters a manifest, so no `reference_sha256` is recorded.
3. Section 5.4: drop G-P, G1, the margins readings, the comparator pins, the comparator column and
   the pairing column. `draw_and_fit` returns `PhaseResult(samples=None, truths=None)`, so the
   chunked hand-off of step 4a0 goes. Keep the per-scenario n of step 4a0. Declare the
   `*_k5_crossfit` scenario rows as gated rows of the cross-fitted estimator, not "margins only".
   `binary_policy_k5` (S2) now carries only the LTMLE `coin` and `coinlast` truth rows. Keep it, or
   move those plans into S1 `binary_k5`, and state which.
4. Section 5.3: drop margins sizing. Size primary R by the truth-row rule alone, on
   {1,200, 2,000, 3,000}. The "reach over rare paths" reason for 1,200 replicates was G-P's and
   goes with it.
5. Section 5.6: remove the G1, G-P and margins rows from the red-cell table. Replace the budget with
   the Python phases only. Say where the primary Python phase runs: in the cloud it needs a resume
   mechanism (RM39b2 checkpoints cover the property phase only, and `categorical_k5_crossfit` alone
   is several hours on four cores). Otherwise it runs in the local queue without Docker.
6. Section 7: step 6 becomes a Python smoke (timing, memory, determinism on eight replicates) and
   can run in the cloud. Step 9 runs the primary Python phase. The X32a condition compares the
   eight-replicate Python estimates byte for byte at the merged head, not the R smoke.
7. Section 6 and the pages: no claim is labelled comparator-backed. Each page states that no
   comparator ran, names the deferred row, and says what the exact witnesses establish in place of
   G-P and G1 (the first table above). `method-benchmarking.md` and `references.md` gain no
   `9996b04` pin. The validation-grid row shows no reference.
8. `docs/roadmap.md`: X39 leaves the file as planned, and a new open row carries the comparator
   paragraph of X39 (R `ltmle`, `lmtp` at `f04a2b4` or `9996b04`, the cross-fit label, the
   `9996b04` audit), plan sections 3.4, 5.4 (comparator parts), 5.5, G0, G-P, G1, the R budget, and
   notes A to C above. The three pages link it. X39's acceptance line ("a registered study for each
   estimator, with the controls above and a pre-queue design review") needs no change. Under
   `architecture-invariants.md` (Theory and comparators), a missing comparator blocks nothing.

## Commands and outputs cited

```
$ python review3/perq_check.py            -> nine fallback laws and n_kappa as in section 5.1; 11 laws admit K=5 m=3 high
$ python exactcrit.py 4 3 0.1 3.5 0.75 low high        -> high n_kappa=106415 pmin=0.0008255
$ python exactcrit.py 5 3 0.05 3.5 0.5 low high switch -> high_vs_low 123271, switch 119056
$ GLO=1e-12 python rev3/mutg.py 3 3 0.1 3.5 1.0 4 GLM   -> byte-identical to rev3/mutg_3_3_g4_glm.log
$ python -c "import sizing4 as s; s.f1_R(16), s.f1_R(17), s.f1_R(32)"  -> (3200, 0.9599), (3200, 0.9575), (3600, 0.9750)
$ python review2/dinf.py 5 3 0.1 3.5 1.0 ; 5 2 0.1 3.5 1.0   -> sigma_inf / sigma_eff 1.007-1.009 (m=3), 1.007-1.034 (m=2); kappa_inf below kappa
$ python review3/bwsd.py 2 C2 10000 400 1000 ; 3 C4 12000 300 5000   (minor 1)
$ python review3/wit.py 5 3 0.1 3.5 1.0 1 eps ; 3 2 0.1 3.5 1.0 1 eps ; 3 3 0.0 3.5 0.25 1 eps   (finding 2a)
$ python review3/wit.py 5 3 0.1 3.5 1.0 4 third    -> DataError at every node (finding 2b)
$ python review3/polinput.py 5                      (finding 2c)
$ python review3/untg.py K m 0.1 3.5 1.0 n respond ; untg_mix.py ; DROPW=1 untg_w.py   (finding 1)
$ python review3/wit.py 5 2 0.1 3.5 1.0 1 noc:4000 ; 5 3 0.05 3.5 1.0 1 noc:96000      (finding 1)
$ python review3/polnec.py                          (finding 1)
```
