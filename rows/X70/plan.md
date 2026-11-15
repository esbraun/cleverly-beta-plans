# X70 plan: hazard targeting beyond a held baseline treatment

Rev 3.8 ((b2) pilot findings: the calibration screen and the large fit read against each arm's exact kurtosis, calibration sized per arm, the untargeted `outcome_correct` arms at n = 8,000 with a pilot label of their own); rev 3.7 ((b2) study law after the implementation review: the policy at nodes 2 and 3 reads the earlier treatment more strongly, two untargeted positive arms, one declared shortfall, a smoke gate read by code, X70 kept on the roadmap until registration); rev 3.6 (part (b2) after plan review 4 and the row thread's decisions of 2026-11-14, and the new PR (a-report); rev 3.5: part (b2) planned against the merged code of (a) and (b1); rev 3.4: part (a) study: four-node law, iterative targeting; rev 3.3: 4.4 detection cases after the (b1) implementation review; rev 3.2: part (b) amended after plan review 3 and split into (b1) and (b2); study note rev 2.7 below), 2026-11-14. Every (b2) and (a-report) passage, and sections 1.1, 1.2, 2.5.7, 2.5.8, 3.3a, 3.4 ("(b2) at `main` da494a02"), 3.5, 4.4 ("(b2) additions"), 5 (the (b2) study), 6, 7 and 8, cites cleverly-tmle `main` da494a02 (after #638, #646, #652, #659, #661 and #669). Other passages keep their rev 3.4 citations (`main` 9246a334; sections 2.5, 3.4 and 4.4 branch `x70-part-c` b68143d), whose line numbers have since moved. Planner: thread "Add hazard
targeting beyond held baseline". Roadmap: `docs/roadmap.md` section "X70. Hazard targeting beyond
a held baseline treatment" (lines 820-866 at da494a02); the hazard refusals in
`docs/technical-reference/scope-and-refusals.md` lines 609-639 at da494a02.

## Rev 3.8 note ((b2) pilot findings)

Recorded 2026-11-14, after the eight pilot labels of `hazard-time-varying-multinode` were committed
(cleverly-tmle `x70/hazard-time-varying-multinode-pilot` c4203c79: 423,656 rows, no held draw, no
refusal, every fit converged, no unexpected warning) and before any count was set. Three readings
failed the rules the design test took from (b1). The row thread diagnosed each on scratch seed
streams (`stream_seed(STUDY, "diagnosis", ...)`, about 1.4 core-hours). No reading moved the law, the
estimator or a declared threshold.

| finding | diagnosis | change |
| --- | --- | --- |
| Calibration: mean SE over the estimates' SD reads 0.980, 0.987, **0.964**, 0.984 on `multinode` contrast, rule, policy and risk, and 0.997 and 0.970 on `crossfit` contrast and policy (8,000 draws each). `multinode_policy` lies outside the screen (half-width 0.0318 about 1), and the pooled mean of the other five, 0.983, is 0.0165 from 1, above `OFF_MEAN` 0.015: a defect suspect under the pooled rule | Heavy-tailed influence curves, not a biased variance estimator. Law (M)'s exact kurtosis $\kappa = E\phi^4/(E\phi^2)^2$ is 195, 142, 599 and 242 on contrast, rule, policy and risk ((b1)'s arms: 7 to 17; part (a)'s: 4 to 27). The first-order $E\hat\sigma/\sigma \approx 1 - (\kappa - 1)/(8n)$ gives 0.988, 0.991, 0.963 and 0.985 at n = 2,000, but it overstates the deficit at $\kappa \approx 600$; the addendum below gives the exact values and the decomposition. The root-mean-square SE over the SD reads 0.985 to 1.011 on every arm, and the estimates are near-normal (kurtosis 3.0 to 3.3) | The screen and the off-mean test are centred on each arm's expected ratio (superseded by the addendum: an exact simulation, not the first-order formula). `CALIBRATION_REPLICATES` comes from the per-arm rule at the pilot's own ratios (`mtp_study_tools.per_arm_replicates`): 15,600 (smallest cell 0.961, family-wise 0.951), not the pooled rule toward one |
| One fit's influence-curve SD over the bound at n = 40,000 reads 0.9405 on `multinode_risk` and 0.9319 on `crossfit_policy`, outside (b1)'s 0.05 | One fit's $\hat\sigma/\sigma$ has SD about $\sqrt{(\kappa - 1)/(4n)}$: 0.039 and 0.061 there, so the readings sit 1.5 and 1.1 SDs low; every other arm reads within 0.94 SD. At 0.05 all eight arms pass together with probability about 0.13 | Each arm's tolerance is three of those SDs, from the exact $\kappa$ (`large_fit_tolerance`): 0.18 for the policy arms, 0.09 to 0.12 for the rest. (b1)'s 0.05 was never declared for (b2) |
| The untargeted `outcome_correct` rule and policy contrasts read bias/SD 0.267 and 0.254 at n = 2,000; with one SE, 0.302 and 0.289, above the 0.25 margin, so no count passes them | A finite-sample bias that vanishes with n. On 1,600 fresh draws per n the rule contrast reads +0.205, +0.150, +0.023 efficiency SEs at n = 500, 2,000, 8,000 (+0.009 at 32,000, 400 draws), and never's risk at t = 3 reads -0.296, -0.270, -0.041. The true hazard in place of the fitted one leaves it (never's risk -0.273), so the continuation carries it: the study's `CellMeans` reads the pooled mean for a history cell it has not seen, and never's and the policy's fits predict at cells their followers rarely reach (W1 = 1 untreated). Forcing that fallback to 0 and then 1 moves never's estimate in 19 of 20 draws at n = 2,000 and in 6 of 20 at 8,000, and the always and rule risks in none. Targeting reduces it, to about 0.1 SD on the `outcome_correct` pilot (rule 0.116, policy 0.098, contrast 0.070, each ±0.035), which is why `outcome_correct` needs 2,800 | The two untargeted arms run on `outcome_correct` draws of their own at n = 8,000 (`UNTARGETED_N`), sized by the rev 2.7 rule from a new pilot label, `untargeted_outcome_correct_n8000` (800 draws at n = 8,000; about 0.4 core-seconds a draw). `CellMeans` is unchanged, since (b1)'s registered study uses it. The targeted arms, the necessity control and the declared shortfall stay at n = 2,000. The untargeted witnesses double in SEs at n = 8,000 (level plan -8.37, held slot 3.90 and 2.99, the policy's prefix 2.29, the level plan on the policy 1.03), so every component's floor and discrimination claim still holds, with one fewer witness under 1 SE. The evidence page reports the n = 2,000 reading and its cause |

None of the changes lowers a declared threshold. The calibration verdict keeps its SE-ratio and
coverage bands and its 0.90 per-cell and 0.95 family-wise targets; the per-arm count is larger
than the pooled rule's would have been. The screen stays a defect screen, now against the ratio the
law implies, as narrow as before. The large-fit check had no declared tolerance for (b2); the new
one is three sampling SDs. The untargeted arms keep the 0.25 margin, the 0.99 pass and the +1 SE
reading; only their n changes, to where the plug-in's finite-sample bias is gone. The joint band
reads 0.9454 +/- 0.0025 (pointwise 0.562) and passes at 0.95, the section 5 figure.

Counts the committed pilot fixes: `PRIMARY_REPLICATES` 2,400 (unchanged), `CALIBRATION_REPLICATES`
15,600, `outcome_correct` 2,800 (its targeted rule arm reads 0.151), `mechanism_correct` and
`continuation_wrong` 1,200, `both_wrong` 1,200 (the control reads 4.95 SDs, discriminated). The
untargeted arms stay at a provisional 1,200 until their label is committed (runner brief
`pilot-runner-brief-b2-large.md`). With the calibration count, the run's cost rises to about 17
core-hours from the pilot's timings (calibration 1.15 and 1.53 core-seconds a draw), about 1.1 hours
on 16 cores.

## Rev 3.8 addendum (review of rev 3.8: M1, D1, S1)

Recorded 2026-11-14 after the review of rev 3.8 (`review-rev-3.8.md`), before the declared run and
before the `untargeted_outcome_correct_n8000` label was read.

**M1: the screen's centre.** The first-order formula overstates the heavy-tail deficit on the
policy arms. An exact simulation of law (M) (`expected_se_ratio`: 40,000 multinomial samples of
n = 2,000 from the support, the exact efficient influence function, no fit, seed
`EXPECTED_RATIO_SEED = stream_seed(STUDY, "expected_se_ratio")`, Monte Carlo SE about 0.0014) gives
$E\hat\sigma/\sigma$ = 0.990, 0.994, **0.978** and 0.987 on contrast, rule, policy and risk,
against the first-order 0.988, 0.991, 0.963 and 0.985. The screen statistic is mean SE over the
estimates' SD, whose expectation is $E\hat\sigma/\sigma \times (\sigma/\sqrt n)/SD(\hat\psi)$.
The second factor is the estimator's second-order variance excess, which the law alone does not
give; the pilot reads $SD(\hat\psi)$ at 1.003 to 1.026 bounds (1.012 on `multinode_policy`), and
the root-mean-square SE over the bound is 0.997 there, so $E\hat\sigma^2 = \sigma^2$ holds. Of the
policy arm's 0.036 deficit, about 0.022 is the heavy-tail term and 0.012 the SD excess. The screen
is centred on $E\hat\sigma/\sigma$ and counts the excess as departure; dividing by the pilot's own
SD would centre the screen on the reading it tests. Departures from the exact centre: -0.0105,
-0.0068, -0.0141, -0.0028, +0.0063 and -0.0082 (half-width 0.0318), mean -0.0060 (`OFF_MEAN`
0.015). Every arm passes, and the per-arm count, read at the observed ratios, stays 15,600. The
first-order formula stays in the code as a cross-check, labelled as first order.

**D1: a red calibration row, declared before the run.** A red calibration row is a finite-sample
red only when the 99% interval of its SE ratio contains that arm's expected ratio from the exact
simulation (`finite_sample_red`), not 1; its coverage must be consistent with 0.95 and the
diagnosis must find no defect, as the plans guide states. Any other red row is a defect suspect.
At 15,600 replicates the policy arms' interval (half-width about 0.016 about 0.97) excludes 1 by
design, so the guide's "contains 1" would send every red policy row to the defect route although
rev 3.8 shows a low ratio there is expected. The reading is in `regenerate.py`, and a design test
pins it. It is fixed now, before any declared draw.

**S1: a check that needs no approximation.** The rule, stated before the reading: each
calibration arm's root-mean-square SE over the estimates' SD lies within the screen's half-width of
1, $2.576\,\sigma_P + 0.01 = 0.0318$, where $\sigma_P = 0.0085$ is the model's SE of an 8,000-draw
ratio. A bootstrap of the committed pilot gives this ratio's Monte Carlo SE as 0.0078 to 0.0083 on
the six arms, under $\sigma_P$; the 0.01 allows the second-order SD excess. The reading: 0.990,
0.993, 0.985, 0.998, 1.008 and 0.994, largest departure 0.015. It passes.

**Smaller changes.** The smoke cell of the untargeted `outcome_correct` fit runs at n = 8,000, a
design test ties every smoke cell to a declared fit set and size, and the smoke was re-run (0.38
and 0.47 s at 8,000 against a 0.8 s limit). The held slot's floor is the primary 3 SEs (met at
3.90). The band-rule edge check reads 0.925. The permanently skipped provisional calibration test
is deleted. Section 5's calibration and witness figures are superseded by rev 3.8 and this addendum.

## Rev 3.6 note (plan review 4 and the row thread's decisions)

Recorded 2026-11-14. Plan review 4 (`plan-review-4.md`) found the (b2) estimator right: a prototype
of the rev 3.5 combination reproduced the empirical g-formula to 5.5e-12 with saturated learners and
to 1.5e-10 with wrong hazard and continuation under a correct mechanism, for static, rule and policy
regimens whose hazard and policy read $A_{k-1}$. It returned one must-fix, four should-fixes and
eight nits. The row thread decided the rev 3.5 open questions the same day. This revision applies
both:

- **H27 keeps refusing MTPs and odds tilts on (b2) designs** (decision 1; finding 1). Lifting it stays
  the follow-up of open question 7. The rev 3.5 recommendation to lift tilts is withdrawn.
- **H27 fires for a tilt only when every tilt node of the regimen has a declared treatment factor**
  (finding 2). `refuse_hazard_design` runs at `estimator.py:5666`, before `_resolve_tilts` (:5723), so a
  tilt of an estimated mechanism would otherwise meet H27, whose text names a declared mechanism and
  recommends `iterated_mean`, which refuses the same regimen (`LTMLE_TILT_REFUSAL`, :5127-5128). Such
  a regimen is left to `_resolve_tilts`. H27's alternative is true for every regimen it now meets
  (1.2), and a test pins both paths (4.4).
- **Declared treatment and retention factors fit on (b2) designs** (decision 2; open question 13
  closed). The witness test stays.
- **The part (a) nuisance-report defect is fixed by its own small PR, (a-report), which lands before
  (b2)** (decision 3; finding 5). Section 3.3a specifies it; open question 14 is removed.
- **No two-cause study cell** (decision 4; open question 15 closed). The unit tests cover two causes.
- **Law (M) reads the treatment prefix** (finding 3). Its hazard reads $A_{k-1}$ and its policy at
  $k \ge 2$ reads $A_{k-1}$, the correct hazard learner keeps $A_{k-1}$ and $A_k$, and the study adds
  `both_correct` and `outcome_correct` arms on the rule and the policy, where a defect in the slot
  values shows. They share the contrast's fits. The current-level slot and the policy's prefix join the
  witness list with their exact-law gaps under `outcome_correct`.
- **Unequal level counts across nodes** get a law-as-data witness with a three-level node 2 (finding 4).
- **Size re-estimated** from (b1)'s shipped sizes (finding 5): about 450 module lines, 1,500 to 2,000
  lines of unit tests and law code, and 2,500 to 3,500 lines of study code. One PR.
- **Cost and sizing re-checked** after the law change. Six calibration arms still give 4,000
  (`smallest_replicates(1.0, 8000, 6)`: cell 0.992, family 0.955, review 4). The new arms add no fits,
  and an extra hazard column costs nothing measurable, so the cost stays about 42 core-hours, 60 with
  the margin. It grows only if the pilot rule sizes the `outcome_correct` configuration above 1,200.
- **Nits:** the exactness gate covers in-sample fit labels only (6); the held reduction names
  `CellMeans` for every learner (7); the held-slot mutation names the whole held branch at a policy
  node and its bar is computed (8); the seed test scans `tests/` (9); the 2.5.7 parenthetical on rules
  (10); the section 5 witness wording, the continuation's policy blocks, section 6's X70 grep and
  H27's "categorical nodes" (11); the cite of the defect, `:1590-1591` (12); one reason for no
  comparator on the (b2) page (13).
- The "For Eric" list is empty.

## Rev 3.5 note (part (b2) against `main` da494a02)

Recorded 2026-11-14. Parts (d) #638, (c) #646, (b1) #659 and (a) #669 have merged, with #652 and
#661. This revision rewrites part (b2) so that it can be built from `main` da494a02 alone. Where
the rev 3.4 (b2) text and the code disagree, the code wins, and each change is listed here.

**How the (b1) backward pass and the (a) path engine combine: they do not share slots.** Part (a)'s
engine (`path_slots`, `hazard.py:2002`; `_enumerate_paths`, :2036) enumerates every treatment path a
regimen follows from $W$, evaluates each rule and policy at every counterfactual treatment prefix,
and predicts each node hazard along each path (`_path_inputs`, :1536). That works because on its
designs the history after $W$ is the treatment alone. With a covariate $L_k$ at $k \ge 2$ the
covariate path under a counterfactual prefix is not observed, so no path can be built. The (b1)
backward pass (`backward_pass`, `hazard_backward.py:876`) evaluates node $k$ at each unit's observed
history $H_k$ and needs, per node, only the hazards at the regimen's values of $A_k$ given the
observed $\bar A_{k-1}$. So (b2) is the (b1) pass with a multi-node slot rule (2.5.7), and it uses none
of (a)'s `PathSlots`, the H17 cap or the prefix-sum direction. From (a) it takes `is_multinode`
(`hazard.py:1798`), the node-kind check of `refuse_multinode_design` (:4339) and the routing sites in
`estimator.py`, two of which must step aside.

Changes from rev 3.4's (b2):

1. **Slot hazards.** Rev 3.4 said the slots come from "part (a)'s per-slot prediction designs (slot =
   observed $\bar A_{k-1}$ and level $a$)". No such design exists. (a)'s designs are full
   counterfactual paths, and `fit_hazards` (`hazard.py:1241`) predicts each level plan at
   `history_design(time, treatment=plan.values, include_current=True)` (:1320-1323), which on a
   multi-node design sets every earlier node to that level too. (b2) adds a current-level prediction
   mode: node $k$ predicted at the observed $\bar A_{k-1}$ with $A_k = a$, for each level $a$ of node
   $k$, from the same fitted learners (3.4).
2. **`node_slots` is held-only.** At $k \ge 2$ its one slot is the observed $A_1$ code
   (`hazard_backward.py:358-361`). (b2) adds the multi-node branch.
3. **Routing.** `estimator.py:5745-5749` runs `path_slots` as a preflight on every multi-node hazard
   fit, and `estimator.py:6275-6279` sets `levels` to the path plans. Both must skip a design with
   covariates after baseline (`later_covariates`, `hazard_backward.py:154`). Otherwise the path
   enumeration would evaluate every rule and policy on a design it cannot fit, and could raise H17.
4. **H26 means something else in code.** At da494a02 H26 refuses a declared treatment factor after
   node 1 and a declared retention factor at any node (`hazard_declared_mechanism_refusal`,
   `hazard.py:4300`, raised at :4369-4384), not rev 3.4's "odds tilt at a later node". The
   implementation review of (a) changed it: the path walk weights each path by the mechanism along
   that path's own history, and a declared value exists at the observed history only. The backward
   pass reads every factor at the observed history (`clever_weights`, `hazard_backward.py:1181`, the
   iterated-mean cumulative), so H26's reason is false on (b2) designs. Rev 3.4 already said that H27
   replaces H26 there. Read against the code, that means declared factors fit on (b2) designs, and
   4.4 adds their witness. This follows from a recorded decision, but it opens a fit the old H26 text
   did not foresee, so it is open question 13 (closed 2026-11-14: they fit).
5. **Tilts.** On a multi-node design a tilt at node $k$ needs a declared treatment factor at $k$
   (`_resolve_tilts`, `estimator.py:5095`). Kept: H27 refuses a tilt and an MTP at any node (the
   rev 3.2 decision). With item 4 a tilt is a known policy at the observed history, so lifting it
   costs two tests; rev 3.5 recommended doing that in (b2), and the row thread decided against it
   (rev 3.6).
6. **`markov_order=`.** (b1)'s Fix-12 added `window_arm_start` (`data.py:3201`), which on a
   multi-node design starts every window at $\max(1, \text{window\_start} - 1)$, so each window keeps
   $A_k$ and the arm before its first covariate. H23 narrows as planned, and 4.4 adds a witness and a
   mutation for the arm window.
7. **A defect in (a), fixed by PR (a-report) before (b2)** (rev 3.6). `nuisance_models()` on a multi-node hazard fit scores the node
   hazards at the wrong slot: `_hazard_nuisances` (`validation/longitudinal.py:1567`) reads
   `initial.hazards[..., A_1 code, :]` (:1590-1591) unless `initial.observed` is set, and on (a)'s
   fits the slot axis holds the path plans. On the capability-sweep multi-node fit the reported
   node-1 log loss is 0.4837 against 0.4624 at the observed path (measured at da494a02). No estimate
   reads it. PR (a-report) sets `InitialHazards.observed` on every multi-node fit and tests the
   report (3.3a).
8. **Coverage obligations** (Eric, 2026-11-14). Every new fit kind needs every plot, refute,
   validate and sensitivity operation to run or to refuse with its stated reason, with entries in the
   capability sweep's `KINDS` and the plot matrix before merge. (b2) adds one kind and one family
   (3.4).
9. **Study redesigned** against the current study rules (section 5): seeds 20261902 and
   2026190201, sizes from the arm-pooled predictive rule on committed pilots, gated and reporting
   cells fixed now, smoke and exactness gates as constants read by the design test, and a named
   witness for each component that could vanish. Cost about 40 core-hours, 60 with a 1.5× margin
   (rev 3.4: 27, or 45).
10. **Size.** About 250 module lines, 650 lines of unit tests and law code, and about 2,000 lines of
    study code (rev 3.4: 100, 100 and 400, with the study not counted). Rev 3.6 re-estimates it.

Decisions kept: H27 for MTPs and tilts at any node; H28 to H31 unchanged; `targeting="one_step"`
only; continuations pooled over the later nodes (open question 9); no comparator run; (b2) not
conditional on (b1)'s fits-differ reading. A multi-node design whose only block is $L_1$ runs (a)'s
path engine, as rev 3.4 said.

## Rev 3.4 note (part (a) study design review)

Recorded 2026-11-13. The design review of `hazard-multinode` (`design-review-a.md`, with
re-review: run pilots) changed the part (a) study row of section 5 in four ways:
- **Four-node law.** The five-node variant becomes four nodes with the same coefficients. With
  five nodes, prefix cells with no events were expected in about 16 fits of one calibration
  pilot, and every regimen that reads such a cell reports no interval. At four nodes the expected
  count is 2.2e-9 per draw at n = 2,000. A draw that does hold a cell is a recorded lost
  replicate, and a study-wide design test keeps the expected losses inside each cell's allowance.
- **Targeting.** The regimen fits use `targeting="iterative"`. A reported, ungated
  `one_step_walk` family (200 draws) covers the one-step walk. That walk is correct but takes 30
  to 160 s per fit when an enumerated policy shares paths with other regimens, against 0.6 s with
  static arms alone. The roadmap records this, and the gated claim names `iterative` only.
- **Witness.** The gated robustness witness on the four-node contrast is a node-only hazard
  learner, at +2.20 SE.
- **Ladder.** The smallest ladder rung is n = 1,600.

The pilot is about 12 CPU-hours and the study about 20.

## Rev 3.3 note ((b1) implementation review)

Recorded 2026-11-13. The (b1) implementation review (`impl-review-b1.md`) returned "fix, then
proceed". It changes 4.4 in one place. For every mutation of the covariate term, the detection
case is now "hazard that reads $L_k$ but is misspecified, continuation without $L_k$, correct
treatment mechanism". The rev 3.2 case (both learners without $L_k$) makes the covariate term
exactly zero before targeting (measured 8e-17), so it cannot detect those mutations. The unmutated
version of the new case is an exact test. The $\kappa$-tail mutation is detected with
`horizons=[t_max]`, because targeting every horizon together hides it. With these cases the 1e-3
detection bar holds. The review also found that `markov_order=` drops the held treatment from the
node hazard design (blocking for (b1)), and that node-bound records were never filled in on the new path. It
confirmed that the pooled-censoring narrowing moves no shipped result: the only designs it changes
are those with a block at node 1 alone, which base refused.

## Rev 3.2 (plan review 3 of rev 3.1)

Recorded 2026-11-13. Plan review 3 (`plan-review-3.md`) read rev 3.1 and returned "amend then
implement". **Eric chose option A: build part (b)**, so open question 6 is closed. By the row
thread's decision PR (b) is split into **(b1)**, held designs with covariates after baseline, and
**(b2)**, designs with a treatment at several nodes and covariates after baseline. (b2) starts after
(b1) merges and does not wait on (b1)'s fits-differ reading. Nothing below claims more of either
paper than `sources.md`.

| review finding | change |
| --- | --- |
| 1 (should-fix): the direction-only mutation masks can pass undetected | 4.4: each walk mutation drops its term from both the score and the direction (the panel omits it), so the walk solves only what is left and the estimate misses by the omitted score. The direction-only masks are dropped, since they give a different submodel and not a defect |
| 2 (should-fix): the mutations name no learners that make their term nonzero | 4.4: one detection case for every mutation, "wrong hazard and wrong continuation (both without $L_k$), correct mechanism", on laws whose dropout depends on $L_k$. Each mutation keeps a control where its term vanishes |
| 3 (should-fix): H27's reason for refusing a tilt is wrong | H27 now says "is not built on this route yet". It claims no mechanism and drops "shifted treatment", since H22 makes every node categorical and a shift lands on an existing level. No tilt support is added. A node-1 tilt on a held design is in scope in (b1) and needs no tilt code, because the shipped `_resolve_tilts` turns a declared-mechanism tilt into a known policy before the hazard route runs (2.5.1). Tilts and MTPs on (b2) designs are a follow-up, recorded with the reviewer's argument (1.3, 2.5.9, open question 7) |
| 4 (should-fix): "or cross-fitting" is attributed to Rytgaard et al. | 2.5.9 attributes the cross-fitted route to Díaz et al. (2023), Theorem 3 (p. 853), which covers the shipped construction. Its transfer to the node walk is marked **[derivation]**. Section 0's Díaz row gains Theorem 3 |
| 5 (should-fix): the continuous-$L_k$ test reuses regimens that are undefined for a continuous $L_k$ | 4.4: the Gaussian laws use static arms and the smooth policy $\operatorname{expit}(-0.5 + L_k)$, with no threshold rule. The continuation and hazard learners are named |
| 6: the IC mutation has no control | 4.4 adds a control law in which $L_{k+1}$ moves no later hazard, with static arms and saturated learners. There the mutated and full curves agree within `1e-10` |
| 7: the observed-slot control is vacuous | 4.4: the control is a known policy one-hot at $d(H_k)$, on a law where $A_k = d(H_k)$ at that node. The test asserts that the policy branch runs, and if the resolver collapses the policy the control is renamed a no-touch check |
| 8: the panel rows | 2.5.4 and 3.4: `observed` is slot 0 on rows with zero loss weight. Each panel holds the rows `at_risk(k)` only, so the metric is that panel's. Node scores and scales are multiplied by $n_k/n$ before the record sums them. `walk_curve`'s `initial_levels` are unused at $k > 1$ |
| 9: $L_1$ alone against the companion refusals | 2.5.8: the `hazard_pooling="pooled"` trigger narrows to $k \ge 2$, since its stacked design already reads $L_1$. `SurvivalCTMLE`, `SurvivalDRTMLE` and `Separable` keep their trigger, and the docs state the asymmetry with its remedy (declare $L_1$ as baseline). (b2) adds the $L_1$-alone test on a multi-node design |
| 10: H29 and H30 state an implementation choice as a necessity | both now say "is not built" and give the reason this pass cannot do it. Open question 12 names the joint per-node walk |
| 11: "the same coherence" overstates | 2.5.10 now says "the same per-unit coherence of the reported curve" and qualifies the discretization point |
| 12: the study | law (i) gets dropout informative in $L_k$, and the fallback law is expected. The continuation is pooled over $s$ with $s$ as indicators, supported by Rytgaard et al.'s pooling over $t$. Two studies, one per PR, with the cost re-estimated from timings (section 5) |
| 13: the default `pseudo_learner` | 2.5.8 and 3.4: the continuation uses the iterated-mean default (`outcome_learner`'s library read as a regression), and its cost is stated |
| check 4: the remainder | 2.5.9: "up to the empirical term" is dropped, since $D^*$ is centred at $P_n \hat Q_1$ |
| check 5: held cells on fractional events | kept. The shipped `_held_cells` marks fractional cells full (the review's panel: score off by 0.34, NaN loss). The panel's variant stays, and that panel becomes its unit test (4.4) |

## Rev 3.1 (part (b) in full)

Recorded 2026-11-13. Section 2.5 is written in full and opens its review, with 3.4, 4.4, the
`hazard-time-varying` entry of section 5, the refusal rows H27 to H31 in 1.2, and open questions 6
to 12. Built on the Rev 3.0 reading; nothing below claims more of either paper than `sources.md`.

| decision | where |
| --- | --- |
| (b) follows Rytgaard et al. (2022): no model of $p(L_k \mid \text{past})$; at each node the event hazards and a regression that integrates the next covariates out are fluctuated with the clever weight of the regimen | 2.5 |
| the EIF is the shipped iterated-mean EIF regrouped by an identity into a hazard term and a covariate term; its continuous-time published form is Rytgaard et al., Theorem 1, display (19). No new theory | 2.5.2 |
| **[derivation]** the regression of the future is held as one hazard curve over the later nodes, fitted by a soft-label hazard loss, so the plug-in curve is monotone and the causes and survival sum to one; one scalar regression per horizon (Rytgaard's single end point read literally) is rejected, because it loses the curve | 2.5.3, 2.5.10 |
| at each node the hazard and its continuation form one *node panel*, a `HazardInputs` in part (c)'s weighted form; the shipped `walk_curve` targets it unchanged | 2.5.4 |
| one backward pass, one walk per node, each node after the later nodes are final: no outer iteration, each walk with the shipped loss, `tol` and scale; per-horizon targeting (H28) and declared stopping rules (H30) refused | 2.5.6 |
| one pass per regimen; node hazards fitted once and shared as initial fits; `msm=` refused (H29) | 2.5.6 |
| part (a)'s full-path slots are replaced on these designs by per-node slots at the observed histories; no path cap | 2.5.7 |
| continuous $L_k$ is supported (no density); $L_1$ alone runs the shipped engine | 2.5.8 |
| remainder: the iterated-mean product, split into hazard and continuation errors; linear-remainder verdict no | 2.5.9 |
| in scope: held designs (static, rule, known policy, MTP at node 1) and multi-node categorical designs (static, rule, known policy); MTP or odds tilt on a multi-node design refused (H27), though its H15 reason does not hold on this route | 2.5.1, 2.5.9, 1.2 |
| **for the person to decide**: build (b) (option A, recommended) or keep H2 and close X70 after (a) (option B). (b) adds no efficiency and no estimand; it adds a coherent curve with its own influence curve, the hazard structure, and learner fits linear in $T$ | 2.5.10, 8 |
| study `hazard-time-varying`, support row G63; R `ltmle` and `lmtp` compute the same estimand by the iterated-mean algorithm and are usable but not run (the in-package iterated-mean cell carries the comparison) | 5 |

## Rev 3.0 (the source reading, for parts (a) and (b))

Recorded 2026-11-13 after the first-hand reading in `sources.md` (plans PR #588). Section 2.5 is
still provisional; rev 3.1 writes it in full and opens its review.

| finding | consequence |
| --- | --- |
| Stitelman et al. (2012) derive and simulate one binary baseline treatment only; the multi-node generalization sits in a technical report that was not read (`sources.md` §1(b)) | Stitelman is not the published source for part (a). Section 2.4's derivation stands on the factorization and the chain rule, and its published source becomes Rytgaard et al. (2022) |
| Rytgaard et al. (2022) treat a decision at every treatment time with dynamic regimes; the canonical gradient (Theorem 1, display (19)) is $Z_0 - \Psi + \sum_x \int h^G_t h^x_t (dN^x - d\Lambda^x)$ plus the $L$ term, with $h^G_t = \prod_{s<t} dG^*_s/dG_s$; $g$ is never fluctuated (§5.2) | on a discrete grid with no $L_k$ and a treatment at every node, only the death intensities carry a term, and $h^G_k h^d_k$ is section 2.4's inner sum (weight $q_r/\overline{gc}$ times $\kappa$). Part (a)'s EIF is the discrete-time special case. Its remainder (display (13), Remark 1) is the double-robust product section 2.4 states, and Theorem 2 gives asymptotic linearity under $R_2 = o_P(n^{-1/2})$ and a Donsker condition. Rytgaard iterates targeting until $\lvert P_n D^* \rvert \le s_n$ (§7.3), as the shipped one-step walk does |
| the roadmap's (a) wording, "a fluctuation of the treatment mechanism at each decision node", contradicts both sources: neither fluctuates $g$ | PR (a) rewrites that roadmap row: the hazards are fluctuated with the clever weight of the regimen along each path; the treatment and censoring factors enter the weight only |
| Rytgaard's regimes are deterministic or known densities; an MTP or a density-ratio weight is not treated (`sources.md` §2, "Treatment at several times") | H15 (an MTP after the first node) stays refused, with no source to lift it |
| (b): Stitelman fluctuates every discretized binary level of $L$ in one backward pass under a Markov restriction, with no theorem and coverage 0.898 in its high-informative-censoring case; Rytgaard avoids the covariate density, targeting $Z_{t,L(t)} = E[Z_t \mid \text{past without } L(t)]$ by a logistic submodel with the clever weight, beside the intensities, with Theorem 2 | rev 3.1 builds (b) on Rytgaard's form: per node, a logistic fluctuation of the regression of the next iterated outcome on the past with $L_k$ integrated out, beside the hazard fluctuation, iterated to $\lvert P_n D^* \rvert \le s_n$. That needs no model of $p(L_k \mid \text{past})$, so a continuous $L_k$ is not refused for want of a density. Stitelman's factor-by-factor form stays as the comparison in rev 3.1 |

## Rev 2.7 (wrong-learner sizing of part (c), `hazard-mtp`)

Recorded 2026-11-13 after the 200-draw pilot, before any declared cell ran. Design re-review 2
in `design-review-c.md` agreed to it with four conditions, all taken here.

| finding | consequence |
| --- | --- |
| The 200-draw wrong-learner pilot reads targeted bias/SD 0.104 on `levels` and 0.099 on `gaussian_density` (the classifier routes -0.005 and -0.021, `vector` 0.022). Read at bias + 1/sqrt(200), neither arm passes at 1,200 replicates (pass 0.51 and 0.58 against 0.99) | the wrong-learner pilot goes to 800 draws per fit (`WRONG_LEARNER_DRAWS`), cleverly-tmle `claude/x70-part-c` 5e8e33f. The margin (0.25 SD), the 0.99 pass and the +1 SE stay |
| On the `fits_differ_mechanism_correct` draws, the same levels wrong-learner fit on its own seeds, the t = 5 contrast reads bias/SD -0.027 for the hazard fit and -0.026 for the iterated-mean fit; the exact-sample limit equals the truth to 1e-7. Pooled, levels reads about 0.04 ± 0.05 | the levels reading pools those 200 draws with the 800 (1,000 in all). Undeclared scratch runs, including an oracle-mechanism run, are not pooled. The bias is read as a finite-sample effect of the wrong outcome regression, shared by both fits |
| The density route's 0.099 has no exact-sample or iterated-mean check, and a binning bias falls only like $n^{-1/6}$ | a new pilot label, `wrong_learner_gaussian_density_n8000`, runs 400 draws at n = 8,000. Rule fixed before reading: the route is a defect suspect, and the declaration stops, when its bias/SD at n = 8,000 is at least the n = 2,000 reading and more than 2 SE from zero |
| Sizing rule, fixed before the 800-draw reading | each wrong-learner positive arm (the route `mechanism_correct` arms and `levels_contrast__targeted`) takes max(1,200, the smallest multiple of 400 passing at 0.99 at the pilot's \|bias/SD\| + 1 SE), with no cap; a need above 4,000 stops the declaration for a diagnosis. `test_the_wrong_learner_arms_are_sized_by_the_pilot_rule` enforces it |
| A rerun of a label replaces its rows | draws 0 to 199 are refit on the same seeds and reproduce to within 1e-9 (checked on two draws) |

The calibration and primary counts are set from the committed calibration pilot as the design
test asks: `CALIBRATION_REPLICATES = 4_400`, `PRIMARY_REPLICATES = 2_400`. Cost of the pilot
extension: about 3 CPU-hours.

## Rev 2.6 (study of part (c), `hazard-mtp`)

Recorded 2026-11-13 after the `hazard-mtp` declaration (local branch `x70-part-c`, ea1b5d9),
its design review and re-review (`design-review-c.md`: fix then run, then run the pilots).

| change from section 5 | why |
| --- | --- |
| law (i) is the study's own `levels` law (dose 0..5, scale 2.0, logistic hazard and dropout), not the shared `dose` scenario | the shared scenario's dropout is linear on the probability scale and its no-$W$ learner's plug-in bias is about 1 efficiency SE, below the 3 SE rule |
| the density ratio route is gated on `truncated` (Gaussian dose truncated to [0, 5.5], `Shift(1, cap=5.5)`); the untruncated Gaussian law keeps a reported, ungated density row | the shipped density route bins the upper tail wider than the shift: its influence curve misses the exact EIF by 0.22 to 0.31 efficiency SDs at n = 2,000 and 0.26 at n = 20,000 (no root-n decay), against 0.02 to 0.05 at n = 20,000 on every gated route. Reported to the project for a separate fix of the shipped route |
| law (iii) cross-fits on the classifier route only | shifted-dose cross-fitting does not depend on the ratio route |
| law (iv), the arm × dose `JointPolicy`, runs at T = 1 and on the classifier route | the data container cannot hold a vector treatment over several visits; the density route's tail is the issue above |
| `ic_gap` pilot label and design test: the gap SD(IC − EIF)/bound must at least halve from n = 2,000 to n = 20,000 on every gated route (0.30 and 0.10 are loose sanity bounds set after the scratch pilot) | an exact-law witness at the study's own laws that the reported curve is the EIF |
| `mechanism_correct` cells for the cross-fitted and vector fits | the loss weights move the estimate only when the hazard is wrong |
| fits-differ reading reported, no floor; floors kept as named constants | as part (d): the two fits differ by 0.1 to 4% of an efficiency SE on every law tried, and no iterated-mean curve decreases; owner decision pending |
| convergence: each row records the final relative score; a non-converged fit with score above 1e-6 is a lost replicate under the 0.01 failure bound; a cell with more than 1% non-converged fits is a defect suspect | the shipped step search has a convergence-report floor near 1e-8 (rev 2.5), so the flag alone cannot tell a 1e-9 miss from a stall |

Cost: about 15 core-hours for the calibration pilot and about 18 for the study.

## Rev 2.5 (implementation note, part (c))

Recorded 2026-11-13 after the part (c) implementation (local branch `x70-part-c`, HEAD f83d20c)
and its review (`impl-review-c.md`: fix then merge; 4 majors, 4 minors, 3 nits, all fixed; the
reviewer matched the influence curve to the iterated-mean fit row by row to 2.7e-15). No-movement
gate at f83d20c: 11 studies, 458 rows equal at rtol 0, exit 0.

| deviation | why |
| --- | --- |
| a categorical node keeps the level state, with the policy's per-unit mixture in place of $q$, rather than slots | the same estimand and the same score; the shipped held cells apply unchanged; exact and influence-curve checks agree |
| H20 is checked before the separable-companion check | otherwise the X91 companion check catches the design first and H20 is unreachable |
| mixed nodes on one node only | a vector held over several nodes cannot be declared in the data container |
| the exact grid law replaces the statistical continuous-dose witness | stronger; the density code still runs through `exact_bins` |
| the empty- and full-cell mutation walks are capped at 1,500 steps | unheld, the walk does not converge; held, under 200 steps |
| no support row | fits read `experimental`; a row comes with the study |
| `hazard-msm` left out of the gate | unregistered at base and head, so not replayable |
| the `step_bound=` case of the settings test uses `tol=1e-7` | the shipped step search resolves only to about 1.5e-8, so the relative score drifts between 1e-9 and 1e-8 above the default `tol=1e-10` while the estimate is right; the same on every static arm of the shared walk. Not changed here (outside part (c)); a candidate fix row |
| the survival user guide gets a paragraph inside its hazard dropdown, not a new section | smallest true change |

## Rev 2.4 (study laws of part (d))

Recorded 2026-11-13. Rev 2.3's mechanism put $P(A = 1 \mid W)$ at 0.969 in the stratum
$W_1 = 0, W_2 = 3$ (untreated 0.031; $W_2$ takes four values, which rev 2.3's scan missed), and the
rework pilot read intercept coverage 0.870 with SE ratio 0.851. Scratch runs of 800 draws at
n = 2,000, fitting both the hazard fit and the iterated-mean fit of the same working model on each
draw:

| law (treatment coefficients) | $P(A=1)$ range | hazard SE ratio | iterated-mean SE ratio | hazard coverage | per-draw hazard SE / iterated SE |
| --- | --- | --- | --- | --- | --- |
| declared before rev 2.3, (-1.7, 1.5, 0.95, -0.95) | 0.154 to 0.76 | 1.005 to 1.027 | 1.004 to 1.026 | 0.948 to 0.964 | 0.997 to 1.005 |
| rev 2.3, (-2.85, 1.5, 2.1, -2.1) | 0.055 to 0.969 | 0.91 to 1.01 | 0.95 to 1.03 | 0.900 to 0.948 | 0.57 to 1.04 |
| (-2.85, 1.5, 1.6, -1.6) | 0.055 to 0.876 | 0.94 to 1.03 | 0.95 to 1.03 | 0.930 to 0.956 | 0.89 to 1.05 |

On the well-overlapped law the two fits report the same SE on every draw within 0.5%, and both
calibrate, so there is no sign of an influence-curve defect. Where the two fits differ (paired ratio
up to 0.07 on the last law, 400 draws), both fits' Wald SEs fall a few percent short for the arm
coefficient, which a calibration gate at 4,000 replicates would read as a defect suspect, though
the shortfall is shared with the iterated-mean fit.

| change | sections |
| --- | --- |
| the gated families (calibration with its controls, double robustness, targeting necessity, root-n, power, simultaneous coverage) run on the law declared before rev 2.3, `treatment = (-1.7, 1.5, 0.95, -0.95)`, with its derived quantities from the first build | 5 |
| a second law, `overlap`, the same hazards with `treatment = (-2.85, 1.5, 1.6, -1.6)`, carries the `iterated_mean_difference` reporting family at n = 2,000: the paired-difference ratio per coefficient (floor 0.05 on the largest, as rev 2.3), and for both fits the coverage and SE ratio side by side, and the unfloored decreasing share. Its pilot replaces `fits_differ` | 5 |
| the declaration states that the gated law is one where the two fits agree, why (both efficient, $o_P(n^{-1/2})$ apart), and that the roadmap's "fits differ" requirement is met by the second law | 5 |

## Rev 2.3 (study law of part (d))

Recorded 2026-11-13 after the `hazard-msm` fits-differ pilot (200 draws, n = 2,000) failed both
section 5 floors on the declared law (minimum $P(A = 1 \mid W)$ 0.15): the paired-difference ratio
was 0.010 to 0.014 and no iterated-mean curve decreased (0 of 200, 99% interval [0, 0.026]).

Why: with correctly specified parametric learners both fits are efficient, so their difference is
$o_P(n^{-1/2})$; they separate in finite samples only where overlap is limited. Scratch pilots
(200 draws each, n = 2,000, this law's hazard) by the minimum treatment probability:

| min $P(A=1 \mid W)$ | paired-difference ratio by coefficient | coverage | SE / empirical SD |
| --- | --- | --- | --- |
| 0.154 (declared) | 0.012 to 0.017 | 0.925 to 0.94 | 0.93 to 0.97 |
| 0.083 | 0.033 to 0.057 | 0.935 to 0.955 | 0.97 to 1.06 |
| 0.066 | 0.039 to 0.082 | 0.945 to 0.955 | 0.99 to 1.03 |
| 0.055 | 0.053 to 0.126 | 0.93 to 0.965 | 0.98 to 1.06 |
| 0.047 (other strata 0.18) | 0.06 to 0.52 | 0.80 to 0.93 | 0.84 to 0.98 |

The iterated-mean curve never decreased on any of these laws, nor at n = 150 or 400, nor with
rare events (hazard about 1% per visit): with parametric learners it is monotone in practice.

| change | sections |
| --- | --- |
| the mechanism of both study laws becomes `treatment = (-2.85, 1.5, 2.1, -2.1)` (minimum 0.055, in the stratum $W_1 = 0, W_2 = 0$); every derived quantity (wrong-learner and both-wrong biases, sizes, controls, power) is recomputed by the design test | 5 |
| the paired-difference floor (0.05) is read on the largest coefficient ratio, each ratio reported: a coefficient whose information comes from well-overlapped strata ($\beta_{aV}$ reads the $W_1 = 1$ arm) need not separate the fits | 5 |
| for `hazard-msm` the non-monotone share is reported with its interval and carries no floor; the floor stays for the studies of (a) to (c), whose design tests revisit it with their own pilots | 5 |

## Rev 2.2 (implementation note, part (d))

Recorded 2026-11-13 after the part (d) implementation and its review (`impl-review-d.md`: fix then
merge; 1 blocker, 3 majors, 4 minors, 2 nits, all fixed in cleverly-tmle f233082).

| deviation | why | where |
| --- | --- | --- |
| metric for coefficient targets is the full empirical covariance of the cell-centred curves, floored at $10^{-12}$ on its diagonal plus a $10^{-12}$ ridge, fixed at the initial fit; the cell walk keeps the diagonal | the coefficient scores of an intercept, a dose and a trend share most cells; the diagonal walk took 10,600 steps on the two-cause law against 21 with the full metric. A fixed metric changes only the direction: the walk stops on the relative score, which does not read the metric, and a positive definite norm is zero only at a zero score. `test_the_full_metric_changes_the_path_and_not_the_solution` reaches the same coefficients both ways | 2 (Metric), 3.1 |
| exact witnesses replace the post-hoc mutations of $w$ and $M^{-1}$ | a post-hoc mutation of the returned curve exercises no code path; the review asked for witnesses that fail when the code mishandles $w$ or $h$ | 4.1 |

## Rev 2.1

Resolves `plan-review-2.md` (rev 2: amend then implement; 1 blocker, 5 majors, 5 minors, 3 nits).
Every finding is adopted.

| finding | resolution | sections |
| --- | --- | --- |
| 1 blocker: `--same-source` in the gate | dropped; the gate records both `meta.json` heads and needs exit status 0; any A/A control runs apart and is labelled | 3.0 |
| 2 major: replay list and its rule | `eliminated-competing-events` added; the list is derived by grepping for `survival_model="hazard"`, `SurvivalCTMLE`, `SurvivalDRTMLE`, `Separable` and the hazard module's importers, and the grep is recorded in the PR; slugs space-separated | 3.0 |
| 3 major: H5 alternative | the alternative names `iterated_mean` with `isotonic=False` first and the hazard walk where the design admits one; a test follows the alternative on an MTP regimen | 1.2, 4.1 |
| 4 major: (d) wrong learner degenerate on $\beta_{aV}$ | the wrong learner keeps $W$ but misspecifies it (additive in $(k, a, W)$, no $a \times W$ term, on a law whose hazard has one); the design test requires a nonzero exact-law plug-in bias of $\beta_{aV}$ and positive pilot variance; the 4.1 sentence corrected | 4.1, 5 |
| 5 major: no hold at a dose | held and full cells keyed (node, cause) at a continuous node and (node, categorical values, cause) at a mixed node, applied to every matching slot copy; test with a node that has no event of one cause | 2.3, 3.2, 4.2 |
| 6 major: three reachable compositions | three refusals: H24 pooled hazards with an MTP regimen, H25 truncation replay of a fit with an MTP walk, H26 a tilt node after the first on a multi-node hazard fit | 1.2, 3.2, 3.3, 4.2, 4.3 |
| 7 minor: H15 and H22 reachability | H15 and its test move to PR (a); check order H22, then H21, then H15, so the kind message wins | 1.2, 3.2, 3.3, 4.3 |
| 8 minor: two (a) mutations | "copies updated apart" asserts divergence and a gap to the one-copy-per-prefix plug-in, not a miss; "shared mass" redefined as a regimen carrying mass on another regimen's duplicate slot, which must miss | 4.3 |
| 9 minor: classifier route | weight agreement per ratio route and at a mixed node; one drop-ratio mutation plus a classifier fitted with the shift sign reversed | 4.2 |
| 10 minor: cap measurement | traced peak over the whole hazard fit at `iterate="best"`; two-term prediction $a \cdot nTUJ + b \cdot nUp$; predictions deduplicated per prefix class | 2.4.3 |
| 11 minor: "fits differ" check | committed pilot module read by the design test; floor of 0.10 on the non-monotone share for the cells without isotonic | 5 |
| 12-14 nits | 2.4 wording on unmatched units; space-separated slugs; ω from the attached plans | 2.3, 2.4, 3.0 |

## Rev 2

Resolves `plan-review.md` (rev 1: amend then implement; 2 blockers, 5 majors, 9 minors, 4 nits).
Every finding is adopted.

| finding | resolution | sections |
| --- | --- | --- |
| 1 blocker: slot paths from `Plan.values` | slot paths are built from the regimen on every row, never from `Plan.values`; no point-mass collapse on this path; witness with early events, censoring and a one-hot policy reading the previous arm; mutation that builds slots from `Plan.values` | 2.4.1, 2.4.2, 4.3 |
| 2 blocker: mixed node predicted at observed components | built: the shifted design of a mixed node uses `component_design(1, values=...)`; witness, mutation and a study cell added | 2.3, 3.2, 4.2, 5 |
| 3 major: bit-identity gate too narrow | every PR runs `tests.canonical.replay_committed` at `--rtol 0 --same-source` over every registered study that runs hazard code, and extends `test_hazard_block_pin.py` with a `SurvivalCTMLE` and a `SurvivalDRTMLE` pin | 3.0 |
| 4 major: `implementation_gap` with no roadmap id | every new or narrowed refusal whose estimand the package answers through another call is `api_redirection` (it names that call); none is `implementation_gap` | 1.2 |
| 5 major: reachable compositions neither built nor refused | five new refusals (H19-H23) | 1.2 |
| 6 major: multi-node MSM without witness or study | PR (a) adds an MSM law-as-data witness and its mutation, and an MSM cell in `hazard-multinode` | 4.3, 5 |
| 7 major: held cells and slot mass | held cells per (node, prefix value); `q[r, i, u] = 0` outside regimen r's own slots; (c) maps level cells onto slot values at a categorical node and has none at a dose | 2.3, 2.4.5, 4.3 |
| 8 minor: two (d) tests unpassable | both run with the saturated hazard on law-as-data | 4.1 |
| 9 minor: control law of the node-1 mutation | control law: later treatment copies the previous arm | 4.3 |
| 10 minor: continuous witness | wrong hazard; drop-ratio mutation per ratio route, required to miss by 6 SE | 4.2 |
| 11 minor: "fits differ" not quantified | each design test declares and computes it; wrong hazard learners named with exact-law plug-in bias; isotonic leg dropped from `hazard-msm` | 5 |
| 12 minor: MTP weight | $\omega_k = w \cdot$ `plan.cumulative_numerator(data)[:, k]` / `mechanism.cumulative(data, plan, g_bounds)[:, k]`; mechanism at the MTP plan only | 2.3, 3.2 |
| 13 minor: (d) plumbing | `converged` reads the hazard record; $D^*_\beta$ carries $w$; `_rule_state` goes through the combination | 2.2, 3.1 |
| 14 minor: cap by peak memory | the cap is set from the peak memory measured in the smoke, target 2 GB | 2.4.3 |
| 15 minor: source uses | EIF of (c) cited to Díaz Muñoz and van der Laan (2012) Result 1 plus the chain rule; "Section 4" of Díaz et al. dropped; (14) for the logit link and `msm-projections.md` for the others | 0, 2.2, 2.3 |
| 16 minor: docs list | added | 6 |
| 17-20 nits | line cites fixed; the hazard factor is renamed $\kappa$; 2.4.4 wording; H17 counts $nTUJ$; law (ii) truth by quadrature | throughout |

Status of the parts in this revision:

| part | roadmap text | this revision |
| --- | --- | --- |
| (d) working model over the hazard curve | MSM coefficients over regimen and horizon cells from the targeted hazards | full design, for review |
| (c) continuous baseline treatment or modified treatment policy | hazards at the shifted dose, ratio in the clever covariate | full design, for review |
| (a) treatment at several nodes | hazard model and fluctuation at each decision node | full design, for review; the Stitelman et al. (2012) reading is a confirmation, not an input |
| (b) covariates after baseline | model and fluctuation of each later covariate | provisional outline only. Waits on the first-hand reading of Stitelman, De Gruttola and van der Laan (2012) and Rytgaard, Gerds and van der Laan (2022), requested from the local research thread on 2026-11-13. Not for review in revs 1 and 2 |

## 0. Sources

This session did not read any paper first-hand. Every source below except the two pending ones was
read first-hand by an earlier row and recorded with locators in cleverly-tmle `docs/references.md`;
this plan uses those locators and says so. The two pending sources are not cited for any claim.

| source | locator (as recorded) | what this plan takes from it |
| --- | --- | --- |
| Moore & van der Laan (2009), *J Biopharm Stat* 19(6), PMC2895464 (`references.md` 1682-1691) | Section 4, (9)-(10); Section 4.1, (11)-(16); 4.1.2 | the hazard log-likelihood, the logistic hazard fluctuation, the clever covariates and EIF of a treatment-specific survival probability under a baseline treatment, double robustness. The shipped engine follows it |
| Cai & van der Laan (2020), *Biometrics* 76(3), arXiv:1802.09479v3 (`references.md` 1692-1701) | Section 2.1 (2)-(3); Section 5 (12), Algorithm 2 | the EIF of a survival probability; the universal least favorable submodel and the one-step walk of the whole curve |
| Rytgaard & van der Laan (2024), *Biometrika* 111(1), arXiv:2107.01537v2 (`references.md` 1702-1710) | Section 3.1; 3.3 Definition 1; 3.4; Remark 2 | clever covariates of several causes; the multi-target walk; the fixed metric |
| Rosenblum & van der Laan (2010), *IJB* 6(2), DOI 10.2202/1557-4679.1238 (`references.md` 1863-1872) | (14) p. 10; (17) p. 11; pp. 12-13 | the MSM parameter as the maximiser of a weighted expected log-likelihood (a projection); its EIF; the clever covariate h·phi/g and the TMLE of the MSM coefficient |
| Díaz Muñoz & van der Laan (2012), *Biometrics* 68(2), PMC4117410 (`references.md` 49-56) | Section 3, Result 1, (5); Section 4.3 | the EIF of the shifted mean at one decision; the TMLE variance is consistent only when the mechanism and outcome fits both are |
| Díaz, Williams, Hoffman & Schenck (2023), *JASA* 118(542) (`references.md` 713-790) | Definition 1; Theorem 1; (3); Section 5.2; Section 5.4; Theorem 3, p. 853 | the modified treatment policy, its identification (Theorem 1), the policy density of a piecewise map, the classifier density ratio; the cross-fitted construction (Section 5.2) and its TMLE limit (Theorem 3), which `references.md` records as certifying the shipped cross-fitted longitudinal TMLE, cited for the cross-fitted route of (b) (2.5.9). Not cited for the EIF |
| Stitelman, De Gruttola & van der Laan (2012), *IJB* 8(1), DOI 10.1515/1557-4679.1334 | read first-hand (`sources.md` §1): display (1), Appendix A displays (6)-(9), §3.1-3.3 | one binary baseline treatment only; every discretized level factor of $L$ fluctuated once, backward; the weight moved into the loss (§3.3); no theorem |
| Rytgaard, Gerds & van der Laan (2022), *Ann Statist* 50(5), DOI 10.1214/21-AOS2114 | read first-hand (`sources.md` §2): Theorem 1, displays (12)-(13), (15)-(20), Theorem 2, §7.3; arXiv v1 App. C.2 | (a): treatment decisions at every node, clever weight $\prod dG^*/dG$ times the death clever covariate, double-robust remainder; (b): targets the iterated expectations $Z$, not the covariate density |

Every new EIF below is built from these by standard steps (the chain rule, an indicator reduction,
a fixed-dimension stack, the delta method), so no part needs a new limit theorem
(`guide/science.md`, "Natural extensions").

## 1. Scope

### 1.1 What ships

The row ships as six cleverly-tmle PRs: (d), (c), (b1) and (a), merged by 2026-11-14, then
(a-report), a small fix to the nuisance report of (a)'s fits (3.3a), and (b2) (section 7). Each PR
but (a-report) carries its registered study and closes or narrows the refusal it delivers. The row
closes after PR (b2).

**(d) `msm=` with `survival_model="hazard"`, `targeting="one_step"`.** Every design the hazard
engine fits (after PR (a), multi-node designs too). Every link of `cleverly.msm.Link`; cells are
`(regimen, horizon)`; effect modifiers `V` among the baseline covariates; competing causes each get
their own projection, as on the iterated-mean MSM (`src/cleverly/longitudinal/msm.py:24-33`). In
sample and cross-fitted. The walk targets the score of the coefficient vector directly.

**(c) A modified treatment policy at the baseline decision with `survival_model="hazard"`.** On a
held design: a categorical baseline treatment (closes H7), a continuous baseline dose (closes H11,
"is continuous") and a vector with a dose under a `JointPolicy` (closes H11, "is a vector with a
dose", with the mixed-node design built from the assigned components, 2.3). Both density-ratio
routes the iterated-mean fit offers (density and classifier). Each such regimen is targeted by its
own weighted walk (section 2.3). Static arms, rules and known policies on a categorical treatment
keep the shipped shared walk.

**(a) A treatment at several nodes** (closes H1). Designs with a treatment decision at every node
and baseline covariates only. Regimens: static plans, known rules (which read `[W]` only on such a
design, `src/cleverly/longitudinal/regimen.py:22-27`), and known stochastic policies at any node
(path enumeration, section 2.4). Categorical treatment at every node. Competing causes, `node_bounds=`,
observation weights, clusters, cross-fitting, the stopping rules and `iterate=` carry over (section
2.4.5).

**(b) Covariates after baseline** (closes H2; option A, chosen 2026-11-13), in two PRs. Survival
and competing-risk designs with covariates measured after baseline, discrete or continuous, with
`targeting="one_step"`. No covariate density is fitted: each node's hazards and a regression of the
future with the covariates integrated out are targeted in one backward pass (section 2.5). In sample
and cross-fitted, with competing causes, weights, clusters, `g_bounds`, `node_bounds=`, `markov_order=`
and `iterate=`.

- **(b1) Held designs.** A baseline treatment held over the nodes, under a static arm, a rule, a known
  policy or a modified treatment policy at node 1. A tilt of a declared mechanism at node 1 arrives as
  a known policy (2.5.1). A held design whose only block is $L_1$ runs the shipped engine. (b1) narrows
  H2 to designs with a treatment at several nodes.
- **(b2) Designs with a categorical treatment at every node** and a block at some node $k \ge 2$. Static
  arms, rules and known policies at any node, by the (b1) backward pass with a multi-node slot rule
  (2.5.7). Declared treatment and retention factors at any node fit, because the pass reads them at
  the observed history (H26 does not apply on these designs; rev 3.5 note, item 4). Competing causes,
  weights, clusters, `g_bounds`, `node_bounds=`, `markov_order=`, cross-fitting and `iterate=` carry
  over as in (b1). A multi-node design whose only block is $L_1$ runs part (a)'s path engine, with
  (a)'s refusals (H17, H21 to H23, H26). (b2) removes H2 and closes X70.
- **(a-report) The nuisance report of a multi-node hazard fit** (rev 3.6). `nuisance_models()` and the
  calibration plot of (a)'s fits read each node hazard at the observed path, not at a slot picked by
  the $A_1$ code. No estimate moves; no study.

### 1.2 What is refused, with the text

Each refusal is raised before any learner, has a test pinning type and message with learners that
raise if fitted (`tests/unit/test_hazard_refusals.py` pattern), and gets a row in the hazard
refusal table of `scope-and-refusals.md`. Ids continue the H-series. A refusal that X70 replaces
keeps its id with the new trigger, so links stay valid.

Every refusal below is `api_redirection`: the package answers the estimand through the call it
names (`survival_model='iterated_mean'`, or the other setting it names), so none marks a missing
capability and none carries a roadmap id (`src/cleverly/_refusal.py:38-46`; the
`implementation_gap` contract of `_refusal.py:76-78` and `tests/unit/test_refusal_codes.py:569-600`
does not apply). The shipped H1, H2, H7 and H11 keep `implementation_gap` with `roadmap="X70"` until
the PR that delivers each.

| id | trigger | type | message |
| --- | --- | --- | --- |
| H5 (narrowed, PR (d)) | `msm=` with `isotonic=True` | `CapabilityError`, `api_redirection` | "msm= with isotonic=True is not built. The isotonic projection moves the levels of one curve and leaves their influence curves as they were, and a working model fitted to projected levels has no influence curve this package derives." Alternative: "Fit msm= with isotonic=False (survival_model='iterated_mean'), or, where the design admits a hazard fit, with survival_model='hazard' and targeting='one_step', whose curves are monotone." |
| H14 (new, (d)) | `msm=` with `survival_model="hazard"` and `targeting="iterative"` | `MethodConfigurationError`, `api_redirection` | "msm= with survival_model='hazard' needs targeting='one_step'. A working model's cells span the horizons, and the per-horizon algorithm restarts from the initial hazards at each horizon, so no one set of hazards solves the coefficient scores." Alternative: "Set targeting='one_step'." |
| H15 (new, (a); rev 2.1 moved it from (c), where H1 fires first) | a modified treatment policy at a node after the first, with `survival_model="hazard"` | `CapabilityError`, `api_redirection` | "regimen {label!r} holds a modified treatment policy at node {k}, after the first decision. The policy reads the treatment each unit would have received at that node under the earlier intervention, so the hazard plug-in would need the law of that natural treatment as a targeted factor." Alternative: "Use survival_model='iterated_mean', which supports a modified treatment policy at every node." |
| H16 (new, (c)) | a tuned cap (`DoseQuantile`, `SupportBoundary`) with `survival_model="hazard"` | `CapabilityError`, `api_redirection` | "regimen {label!r} tunes its cap from the treatment law, and survival_model='hazard' does not build the tuner's term in the influence curve." Alternative: "Use survival_model='iterated_mean', which builds it." |
| H17 (new, (a)) | enumerated paths over the cap (2.4.3) | `CapabilityError`, `api_redirection` | "regimen {label!r} draws its treatment from a known policy at {m} nodes, which gives {u} treatment paths with positive probability. The hazard fit holds the hazards of every path for every unit and cause, and {n} units, {T} nodes, {u} paths and {J} causes exceed the limit of {limit} values." Alternative: "Use survival_model='iterated_mean', which needs no path enumeration." |
| H18 (extended, (a)) | separable regimens, `SurvivalCTMLE` or `hazard_pooling="pooled"` on a multi-node design | as the shipped refusal of each feature | each names the feature, that it is built for one baseline treatment, and the supported route. `refuse_pooled_designs` already refuses the pooled case (`src/cleverly/longitudinal/pooled_hazards.py:68-94`); the test adds the multi-node hazard trigger |
| H19 (new, (c)) | `msm=` with a modified treatment policy regimen and `survival_model="hazard"` | `CapabilityError`, `api_redirection` | "msm= with survival_model='hazard' cannot take the modified treatment policy {label!r}. Each such policy is targeted by its own weighted walk, and a coefficient score sums cells of every regimen, so no one walk solves it." Alternative: "Fit msm= with survival_model='iterated_mean', which takes a modified treatment policy cell." |
| H20 (new, (c)) | a separable regimen beside a modified treatment policy regimen | `CapabilityError`, `api_redirection` | "a Separable regimen and the modified treatment policy {label!r} cannot share one fit. A separable fit targets every regimen of the fit on the two hazard factors, and a modified treatment policy needs its own weighted walk." Alternative: "Fit the separable regimens and the modified treatment policy in two LTMLE calls." |
| H21 (new, (a)) | a modified treatment policy at node 1 on a design with a treatment at several nodes | `CapabilityError`, `api_redirection` | "regimen {label!r} holds a modified treatment policy at the first of {T} decisions. survival_model='hazard' targets a modified treatment policy on one baseline treatment held over every node, and this design has a treatment at each node." Alternative: "Use survival_model='iterated_mean'." |
| H22 (new, (a)) | a continuous or mixed treatment node after the first on a multi-node hazard fit | `CapabilityError`, `api_redirection` | "survival_model='hazard' on a design with a treatment at several nodes needs a categorical treatment at every node, and node {k} ({name!r}) {what}." Alternative: "Use survival_model='iterated_mean'." Check order on a multi-node hazard fit: H22, then H21, then H15, so a continuous or mixed later node gets the kind message even though it can only hold a modified treatment policy. The test covers a continuous later node with a categorical node 1 and with an MTP at node 1. |
| H24 (new, (c)) | `hazard_pooling="pooled"` with a modified treatment policy regimen and `survival_model="hazard"` | `CapabilityError`, `api_redirection` | "hazard_pooling='pooled' cannot take the modified treatment policy {label!r}. The pooled hazard fit predicts every regimen at its plan's treatment values and builds no design at a shifted dose." Alternative: "Set hazard_pooling='node', which predicts each shifted dose from its own design." Raised in `refuse_pooled_designs` with the regimens, before any learner |
| H25 (new, (c)) | `truncation_curve()` (and every hazard replay) on a fit with a modified treatment policy walk | `CapabilityError`, `api_redirection` | "the truncation replay re-targets the retained initial hazards of one shared walk, and regimen {label!r} was targeted by its own weighted walk, whose slot hazards and loss weights the replay does not rebuild." Alternative: "Refit with each g_bounds= value, or replay a fit without a modified treatment policy." |
| H26 (new, (a); as built at da494a02) | on a multi-node hazard fit, `treatment_probabilities=` declaring a factor after node 1, or `censoring_probabilities=` declaring a factor at any node (`hazard_declared_mechanism_refusal`, `hazard.py:4300`; a tilt after node 1 needs such a factor, so it meets H26 first). Not applied on a multi-node design with covariates after baseline ((b2)), whose backward pass reads every factor at the observed history | `CapabilityError`, `api_redirection` | the message of `hazard.py:4325-4337` ("... weights the hazards of every treatment path a regimen follows by the mechanism along that path's own treatment history, which a declared value does not give ..."). Rev 3.4's text (an odds tilt at a later node) was replaced in (a)'s implementation review |
| H23 (new, (a)) | `markov_order=` on a multi-node hazard fit | `CapabilityError`, `api_redirection` | "markov_order= restricts each node's hazard to the last nodes of the history, and survival_model='hazard' on a design with a treatment at several nodes builds its paths and their hazards on the whole treatment history. Its influence curve under that restriction is not derived here." Alternative: "Use survival_model='iterated_mean' with markov_order=, or drop markov_order=." |
| H27 (new, (b2)) | on a hazard fit with covariates after baseline and a treatment at several nodes, a regimen with a modified treatment policy at any node, or with an odds tilt at any node when every tilt node of that regimen has a declared treatment factor (`data.known_mechanisms.treatment_at(k)` set). A regimen with a tilt node whose factor is not declared is not checked: `_resolve_tilts` refuses it on every LTMLE route with the shipped `LTMLE_TILT_REFUSAL` (`estimator.py:5127-5128`), so H27 never recommends a route that refuses the same regimen | `CapabilityError`, `api_redirection` | "regimen {label!r} holds {kind} at node {k}. survival_model='hazard' on a design with a treatment at several nodes and covariates measured after baseline is not built for this regimen yet. It fits static arms, known rules and known policies at categorical nodes." Alternative: "Use survival_model='iterated_mean', which fits this regimen." It does: the iterated-mean LTMLE fits a modified treatment policy at every node (H15's alternative) and reads a tilt of a declared mechanism as a known policy (`_resolve_tilts`). `{kind}` is "a modified treatment policy" or "an odds tilt of the declared treatment mechanism", now true by the trigger. The check reads the declared regimen (`Regimen.is_mtp` and `Regimen.is_tilt`, `regimen.py:347`, :380), because `_resolve_tilts` (`estimator.py:5095`) later turns a tilt into a known policy; `refuse_hazard_design` is called with the declared regimens (`estimator.py:5666`). The message claims no mechanism: the backward pass removes the H15 and H26 obstacles (2.5.9), and lifting H27 is a follow-up (open question 7). On a multi-node design with covariates after baseline H27 replaces H21 and H15, whose messages describe the path enumeration of (a), and neither H23 nor H26 is checked. Check order there, as built from da494a02: H3, then H28, H29, H30 (the settings, `hazard.py:4489-4496`), then H22, then H27 per regimen and node (MTP before tilt at each node) |
| H28 (new, (b1)) | `targeting="iterative"` with `survival_model="hazard"` on a design with covariates after baseline | `MethodConfigurationError`, `api_redirection` | "survival_model='hazard' with covariates measured after baseline ({names}) needs targeting='one_step'. The fit targets each node's hazards and the regression of its future once, after the later nodes are final, over every horizon and cause together. The per-horizon algorithm restarts from the initial fits at each horizon, and each restart would refit every regression of the future, whose outcome is built from the targeted later hazards." Alternative: "Set targeting='one_step', or use survival_model='iterated_mean'." |
| H29 (new, (b1)) | `msm=` with `survival_model="hazard"` on a design with covariates after baseline | `CapabilityError`, `api_redirection` | "msm= with survival_model='hazard' on a design with covariates measured after baseline is not built. Each regimen is targeted by its own backward pass, and a coefficient score sums cells of every regimen, so it needs one joint walk per node over every regimen's panel, which this fit does not run." Alternative: "Fit msm= with survival_model='iterated_mean'." |
| H30 (new, (b1)) | a declared `stopping=` rule with `survival_model="hazard"` on a design with covariates after baseline | `MethodConfigurationError`, `api_redirection` | "stopping={rule!r} with survival_model='hazard' on a design with covariates measured after baseline is not built. The rule sets each target's threshold from the spread of its whole influence curve, which this fit has only after its backward pass, and each node walk stops on its own relative score. No split of the threshold over the node walks is implemented." Alternative: "Use stopping='relative' (the default)." |
| H31 (new, (b1)) | `truncation_curve()`, or any other hazard replay, on a fit with covariates after baseline | `CapabilityError`, `api_redirection` | "the replay re-targets retained initial hazards, and this fit's regressions of the future were fitted on outcomes built from targeted later hazards, which change with g_bounds, so a replay would refit learners." Alternative: "Refit with each g_bounds= value." Raised in the replay entry before any targeting |
| H6 (narrowed, (b1)) | `pseudo_learner=` with `survival_model="hazard"` on a design without covariates after baseline | `ValueError` (its shipped type) | "pseudo_learner= is not used with survival_model='hazard' on a design with baseline covariates only. Such a fit regresses the event indicator at each node and fits no pseudo-outcome. Pass the hazard learner as outcome_learner=". With covariates after baseline, `pseudo_learner` fits the regressions of the future. The check moves from construction to fit, because it reads the design |
| H23 (narrowed, (b2)) | `markov_order=` on a multi-node hazard fit without covariates after baseline | as the H23 row above | unchanged |
| H2 (narrowed in (b1), removed in (b2)) | from (b1) until (b2): a design with a treatment at several nodes and any `time_varying=` block, $L_1$ included (`hazard.py:4471-4488` at da494a02) | unchanged (`implementation_gap`, `roadmap="X70"`, `HAZARD_ROADMAP`, `hazard.py:181`, read only at :4482) | the shipped message, with its condition narrowed to a design with a treatment at several nodes. Option B of 2.5.10 was not chosen. (b2) deletes the block and the constant; a multi-node design with $L_1$ alone then reaches `refuse_multinode_design` and (a)'s engine |
| the shipped `hazard_pooling="pooled"` time-varying trigger (narrowed, (b1)) | a block at some node $k \ge 2$ (shipped: any block, `pooled_hazards.py:90-91`) | unchanged | unchanged. A design whose only block is $L_1$ fits pooled, equal to the fit with $L_1$ declared baseline (2.5.8, 4.4). The time-varying refusals of `SurvivalCTMLE`, `SurvivalDRTMLE` and `Separable` keep their trigger, $L_1$ included, and the table note states the asymmetry and its remedy |

The H4 message (`hazard.py:2192-2200`) says "on a survival design with one baseline treatment"; PR
(a) changes it to "on a survival design".

H1, H7 and H11 leave the table in the PRs that deliver them (H1 in (a), H7 and H11 in (c)), and
their tests in `tests/unit/test_hazard_refusals.py` become acceptance tests that the same designs
now fit. H5's `msm=` with hazard leg leaves in (d).

### 1.3 Out of scope

- A modified treatment policy after the first node on a design without covariates after baseline
  (H15): its path plug-in needs the natural treatment density as a Q factor, outside every part's
  source. `iterated_mean` covers it.
- Odds tilts of an estimated mechanism: only `IPSI` fits them; unchanged (`LTMLE_TILT_REFUSAL`,
  `methods.py:153`). A tilt of a declared mechanism is read as a known policy by the shipped
  `_resolve_tilts` on every LTMLE fit, and (b1) takes it at node 1 of a held design as such (2.5.1).
- Continuous time: X91 part G and X6.
- The isotonic projection with `msm=` (H5): the hazard walk is the monotone route.
- On a multi-node design with covariates after baseline, a modified treatment policy or an odds tilt
  of a declared mechanism at any node (H27). It is not built on this route yet, and no theory refuses
  it: the backward pass removes the H15 and H26 obstacles (2.5.9). Building it is a follow-up (open
  question 7, confirmed 2026-11-14). A tilt of an estimated mechanism is refused on every LTMLE route
  (`LTMLE_TILT_REFUSAL`); only `IPSI` fits it.

## 2. Theory

Notation as in `src/cleverly/longitudinal/hazard.py:1-60`: nodes $k = 1..T$, causes $l, j$, horizon
$t$, at-risk indicator $R_k$, events $dN_l(k)$, retention $G_k = \prod_{s \le k} c_s$, softmax
logits $\eta_l = \log(\lambda_l / \lambda_0)$, survival $S$, incidence $F_j$. Observation weights $w$
(mean one) tilt the law as everywhere in the package.

### 2.1 The shipped engine, restated as slots

The shipped state holds hazards on an `(n, T, L, J)` array, one *slot* per treatment level
(`HazardState`, `hazard.py:534-663`). Regimen $r$ is a mixture $q_r(a \mid W)$ over the slots
(`regimen_weights`, `hazard.py:788-814`). The clever covariate of target $(r, j, t)$ at slot $a$ is
$q_r(a \mid W) / (g(a \mid W) G_k(a, W))$ times the factor
$\kappa_{j,t}(k, a) = 1\{l = j\} - (F_j(t \mid a) - F_j(k \mid a)) / S(k \mid a)$ (`hazard.py:21-27`,
`direction` at 1224-1275). The score reads the residual at each unit's observed slot
(`_observed`, 1115-1124; `_score_terms`, 1127-1166).

All three new designs keep this algebra and change one of three ingredients: the per-unit
combination of primitive targets that the walk solves ((d)), the weighting of the loss ((c)), or the
slot set and the map from an observed history to its slot ((a)). Section 3 builds each as an
option of the one engine, so the shipped path stays bit-identical.

### 2.2 Part (d): a working model over the hazard curve

**Estimand.** Cells $c = (r, t)$ over the declared regimens and horizons, cause $j$. With
$\Psi_{c,j}(W) = \sum_a q_r(a \mid W) F_j(t \mid a, W)$ (after PR (a), the path-slot plug-in of
2.4), the coefficient $\beta_j$ solves

$$U(\beta) = E\Big[\sum_c h(c, V)\,\varphi(c, V)\,\{\Psi_{c,j}(W) - m(c, V; \beta)\}\Big] = 0,$$

the projection of `src/cleverly/longitudinal/msm.py:9-21` and `cleverly.msm.solve_projection`
(`src/cleverly/msm.py:1258-1300`), with $h$ and $\varphi$ known functions of the cell and $V \subset W$.
Under the logit link it is the Rosenblum and van der Laan (2010) parameter, (14); for every other
registered link it is the projection that `docs/technical-reference/msm-projections.md` defines. It
is well defined whether or not $m$ is right.

**Identification.** That of each cell's $\psi_{c,j} = E\Psi_{c,j}(W)$, which is the shipped one on a
held design (Moore and van der Laan 2009, Section 2) and that of 2.3 and 2.4 elsewhere.

**EIF.** $\beta$ is a fixed-dimension smooth function of the cell functionals and the law of $W$
(through $V$). By the chain rule (Rosenblum and van der Laan 2010, (17)),

$$D^*_\beta = M^{-1} \sum_c h(c, V)\varphi(c, V)\, w\Big[D^{(1)}_{c,j}(O) + \Psi_{c,j}(W) - m(c, V; \beta)\Big],
\qquad M = E\Big[\sum_c h\,\tfrac{dm}{d\eta}\,\varphi\varphi^\top\Big],$$

where $D^{(1)}_{c,j} = \sum_{k \le t}\sum_l h^{r,j,t}_l(k, A, W) R_k (dN_l(k) - \lambda_l(k))$ is the
hazard part of the cell's shipped EIF (`hazard.py:21-27`), $w$ the observation weight, and
$M$ = `projection.jacobian` from `solve_projection`. This is the shipped iterated-mean MSM curve
(`msm.py:997-1048`: `data.weights[:, None] * bracket`, raw scale) with the cell residual replaced by
$D^{(1)}_{c,j}$. A hazard fit has no outcome scaler, so $\Psi^*$ enters raw.

**TMLE.** A substitution estimator solves $P_n D^*_\beta = 0$ when the targeted hazards solve the
$p$ equations $P_n \sum_c h\varphi D^{(1)}_{c,j} = 0$ and $\hat\beta$ solves the empirical projection of
the targeted $\Psi^*_{c,j}(W_i)$. The second is `solve_projection(design, h, Psi*, w, link)` as on the
iterated-mean MSM (`msm.py:951-969`). For the first, the walk's targets are the $p \cdot J$
coefficient scores, not the $C \cdot J$ cell scores. Each is a per-unit linear combination of the
primitive score terms,

$$s_{j,m} = P_n\, w \sum_c C_{i,c,m}\, \mathrm{term}_{c,j}(O_i), \qquad C_{i,c,m} = h(c, V_i)\varphi_m(c, V_i),$$

so the universal-submodel direction is $\sum_{j,m} \gamma_{j,m} \sum_c C_{i,c,m} h^{c,j}$: the shipped
`direction` with per-unit coefficients $\gamma^\top C_i$ in place of global ones. Targeting the cells
instead would solve the coefficient scores only when $\varphi$ and $h$ do not vary with $V$; with a
modifier they collapse to one equation per cell (`msm.py:36-47` states the same fact for the
recursion). So the coefficient-score targets are necessary, and the mutation control in 4.1 shows it.

**Metric.** $\Sigma = \mathrm{diag}(\max(P_n \tilde D_m^2, 10^{-12}))$ at the initial fit, with
$\tilde D_m = \sum_c C_{i,c,m}(D^{(1)}_{c,j} + \Psi_{c,j} - \bar\Psi_{c,j})$ (the walked target's
cell-centred curve). Any fixed positive diagonal leaves the solution set unchanged; fixing it at the
initial fit follows Rytgaard and van der Laan (2024), Remark 2. The centring is this plan's choice.

**Per-horizon algorithm.** Refused (H14): it restarts at each horizon, and the coefficient score sums
cells of every horizon.

**Remainder.** The hazard TMLE remainder of each cell is a sum over nodes of products of the hazard
error and the error of $q/(gG)$ (Moore and van der Laan 2009, 4.1.2), and $\beta$ adds the
second-order delta-method term. **Linear-remainder verdict: no.** No reduced regression or mechanism
is fitted on an estimated index; the hazards, $g$ and $G$ are fitted on observed covariates.

**Inference.** The influence-curve variance of $D^*_\beta$, with clusters and weights as on every
hazard fit. The band over coefficients is the shipped MSM band.

### 2.3 Part (c): a modified treatment policy at the baseline decision

**Estimand.** At one decision with policy $d$ (deterministic, or a randomizer over branches $b$
with probabilities $p_b$, `Plan.policy_targets`/`mtp_assignments`, `regimen.py:720-760`),

$$\psi_{d,j}(t) = E\Big[\sum_b p_b\, F_j\big(t \mid d_b(A, W), W\big)\Big].$$

**Identification.** Díaz et al. (2023), Theorem 1 at one decision: no unmeasured confounding of
$A$ given $W$, censoring at random given $(A, W)$, and positivity of the policy:
$g^d(a \mid W) > 0 \Rightarrow g(a \mid W) > 0$, with $G_k(A, W) > 0$. The shipped MTP support checks
of the iterated-mean path apply unchanged (they run in `resolve_plans`, before the survival model is
read).

**EIF.** Two standard steps. First, at one decision the EIF of $E[Q(d(A, W), W)]$ for a smooth
functional $Q(a, W)$ of the conditional law of the later data given $(A = a, W)$ is
$r(A, W)\,\mathrm{IF}_{Q(\cdot, W)}(O)\big|_{a = A} + Q(d(A, W), W) - \psi$ with
$r = g^d(A \mid W)/g(A \mid W)$. Díaz Muñoz and van der Laan (2012), Result 1, (5), give it for
the shifted mean of an outcome; replacing that outcome regression by a smooth functional $Q(a, W)$ of
the later law is the chain rule, and the point-survival studies' exact bound already uses this form
for a modified treatment policy (`tests/studies/point_survival_common.py:9-19`). Second, $Q = F_j(t \mid a, W)$ is a smooth functional of
the hazards, whose conditional IF given $(A = a, W)$ is the shipped hazard term without the treatment
factor (Moore and van der Laan 2009, (15)-(16)). So

$$D_{d,j,t} = \sum_{k \le t}\sum_l \frac{r(A, W)}{G_k(A, W)}\,\kappa^{l}_{j,t}(k, A, W)\,R_k\,(dN_l(k) - \lambda_l(k \mid A, W))
+ \sum_b p_b F_j(t \mid d_b(A, W), W) - \psi_{d,j}(t).$$

With a randomizer, $g^d$ is the mixture density over branches (as `node_ratios` already reads it,
`src/cleverly/longitudinal/sequential.py:4040-4065`).

**Weighted submodel.** The hazards are needed at each unit's observed dose (for the residual) and at
its shifted doses (for the plug-in). The shipped engine puts $q/(gG)$ inside the covariate, which at a
shifted dose $a^* = d(A, W)$ needs $r(a^*, W)$ and $G_k(a^*, W)$. The classifier ratio
(`ratio="classifier"`, Díaz et al. 2023, Section 5.4) gives $r$ only at the observed dose, and the
density route would need the policy's inverse map at $a^*$. So part (c) moves the weight into the loss:
the covariate is $\kappa_{j,t}(k, a, W)$, computable at every dose from the state, and the loss of node
$k$ for unit $i$ is weighted by $\omega_{ik} = w_i\, r(A_i, W_i) / G_k(A_i, W_i)$ at the observed dose.
The derivative of the weighted log-likelihood along $\eta + \epsilon\kappa$ is the weighted score
$P_n \sum_k \omega_k \kappa_{j,t}(k, A) R_k (dN - \lambda)$, which is the hazard part of $P_n D_{d,j,t}$. So a
walk that solves the weighted scores solves the EIF, and the result is a substitution estimator
$P_n \sum_b p_b F^*_j(t \mid d_b(A, W), W)$. This is the weighted fluctuation Díaz et al. (2023)
use for the iterated-mean MTP and that `ltmle::UpdateQ` uses for its loss weights
(`msm.py:305-312` names the same split).

The weights differ between two policies, so one weighted loss cannot carry two of them. **Each MTP
regimen is targeted by its own walk** on its own state: slots = {observed dose} ∪ {shifted dose of
each branch}, all of one unit's own values. Every horizon and cause of that regimen share the walk, so
its curve stays monotone (the shipped argument, `hazard.py:62-68`, holds slot by slot). Static arms,
rules and known policies of the same fit keep the shared unweighted walk. A contrast between regimens
of different walks takes the difference of two substitution estimators and of their influence
curves, which is valid for each parameter separately; the band and contrasts read the stacked curves
as they do now.

`targeting="iterative"` runs the per-horizon Newton solve on the weighted scores; the same weighted
loss replaces the shipped one in its fallback (`solve_per_horizon`, `hazard.py:1372-1527`).

**The weight.** $\omega_k = w \cdot$ `plan.cumulative_numerator(data)[:, k]` /
`mechanism.cumulative(data, plan, g_bounds)[:, k]`, read from the plans after
`attach_policy_numerators` (the numerator raises at an MTP node before), the iterated-mean
convention for an MTP plan:
at a categorical node the numerator is $g^d(A \mid W)$ and the bounded cumulative holds
$g(A \mid W) G_k$; at a continuous node the numerator is the ratio $r$ and the treatment factor of
the cumulative is one, so the bound acts on the retention (`sequential.py:1450-1468`, 2080-2106). The
mechanism is evaluated at the MTP plan only, never at a shifted slot: the weighted loss needs no
mechanism at a shifted dose, and `_continuous_node_ratios` assumes every plan it sees holds a policy
at the node (`sequential.py:2127-2130`). A unit test checks $\omega$ against the clever-covariate
weight of the iterated-mean fit of the same plan.

**Held cells.** At a categorical node each slot value is a level, so the shipped `(T, L, J)` empty and
full cells (`hazard.py:1053-1061`) map onto every unit's slot values: a slot whose value is level $a$
at node $k$ takes the hold of cell $(k, a)$, and every copy of one $(k, a, W)$ shares it. At a
continuous node the cell is (node, cause) over every follower at risk, with no dose in the key: when
no follower has an event of cause $j$ at node $k$, every slot copy at that node is held at zero (and
full cells likewise). At a mixed node the cell is (node, categorical component values, cause), applied
to every slot whose categorical values match. Without these holds the clipped logit would leave a
score the walk cannot solve (`longitudinal-tmle.md:1257-1259`, `test_m_a_clipped_cell_stalls_the_walk`).

**Remainder.** A sum over nodes of products of the hazard error and the error of $r/G$, plus the
product of the hazard error and the error of the law of $(A, W)$ under the plug-in at the shifted
dose, which is exactly zero because the plug-in averages over the empirical $(A, W)$. Second order.
Díaz Muñoz and van der Laan (2012), Section 4.3: the variance estimate is consistent only when both
the mechanism and the hazards are; the study's double-robustness cells read point estimates and
report coverage only in the both-correct cells. **Linear-remainder verdict: no.** The classifier
ratio is fitted on the observed $(A, W)$ and the stacked shifted copies, not on an estimated index.

**Continuous dose, vector with a dose, and the design.** At a categorical or continuous node,
`history_design(1, treatment=..., include_current=True)` builds the design at the assigned value
(`src/cleverly/longitudinal/data.py:3387-3420`, the `dose_block`). At a mixed node it ignores the
assignment and appends the observed components (`data.py:3462-3466`), so the shifted slots of a
`JointPolicy` are built with `component_design(1, values=...)` (`data.py:2284-2307`) from each branch's
`(n, d)` block in `Plan.carry_targets(1)`, spliced into the node-1 design in place of the observed
block. A mutation that predicts the shifted slots at the observed components must miss (4.2). Predictions at the shifted doses are cross-fitted
with `cross_fit_predictions(..., predict_designs=...)` as the level predictions are now
(`hazard.py:927-940`).

### 2.4 Part (a): a treatment at several nodes

**Data and estimand.** $O = (W, A_1, C_1, Y_1, \ldots, A_T, C_T, Y_T)$ with no $L_k$
(`data.py:9-29`), categorical $A_k$. A regimen fixes a known density $q_{r,k}(a_k \mid \bar a_{k-1}, W)$
at each node: one-hot for a static arm and a rule (rules read `[W]` only here, `regimen.py:22-27`),
a known policy density otherwise. With $\lambda_l(k \mid \bar a_k, W)$ the cause-specific hazard given
the treatment history through node $k$ (the node order puts $A_k$ before $Y_k$, `data.py:21-24`), and
a treatment path $u = (u_1, \ldots, u_T)$,

$$\psi_{r,j}(t) = E \sum_u q_r(u \mid W)\, F_j(t \mid u, W), \qquad q_r(u \mid W) = \prod_{k} q_{r,k}(u_k \mid \bar u_{k-1}, W),$$

with $F_j(t \mid u, W)$ built from $\lambda(\cdot \mid \bar u_k, W)$ as in the held case.

**Identification.** Sequential randomization of $A_k$ given $(W, \bar A_{k-1})$ among those at risk,
censoring at random given $(W, \bar A_k)$, and positivity of the regimen along every path it puts mass
on. This is the g-formula of a longitudinal design without time-varying covariates, the composite
reduction that `scope-and-refusals.md:612-616` already names.

**EIF.** The likelihood factorizes into $p(W)$, the hazards $\lambda(k \mid \bar a_k, W)$ (Q factors) and
the treatment and censoring factors (g factors). The plug-in depends on the Q factors only. The
gradient along the hazard factor at node $k$ is the IPW-weighted hazard score times the derivative of
$\psi$ in that factor:

$$D_{r,j,t} = \sum_{k \le t} \sum_l \Big[\sum_{u:\, \bar u_k = \bar A_k} \frac{q_r(u \mid W)}{\prod_{s \le k} g_s(u_s \mid \bar u_{s-1}, W)\, c_s(\bar u_s, W)}\, \kappa^{l}_{j,t}(k, u, W)\Big] R_k (dN_l(k) - \lambda_l(k \mid \bar A_k, W))
+ \sum_u q_r(u \mid W) F_j(t \mid u, W) - \psi_{r,j}(t).$$

The inner sum runs over the paths that agree with the observed treatment history through node $k$.
For a deterministic regimen it has one term, with the indicator of following the regimen through $k$;
for a policy it is $q_r(\bar A_k \mid W)/(\bar g \bar c)$ times the policy-weighted mean of $\kappa$ over the
continuations, which is the clever covariate of a known stochastic intervention. On a held design
(every path constant) it is the shipped covariate. This derivation uses only the factorization and the
chain rule. Section 0: Stitelman et al. (2012) is the published source for it and the reading is
requested; rev 3 records its locators and any difference.

**Slots, prefixes and the fluctuation.** The state holds hazards on `(n, T, U, J)` over slots $u$
(paths). One hazard *function* $\lambda(k \mid \bar a_k, W)$ appears in every slot whose prefix through
$k$ equals $\bar a_k$. A fluctuation of that function must move every such copy by the same amount, or
the state is no longer one law and the plug-in is not a substitution estimator. So the direction at
slot $s$, node $k$, unit $i$ is

$$\Delta\eta(i, k, s) = \sum_{u:\ \bar u_k = \bar s_k} \sum_r \gamma_r\, \frac{q_r(u \mid W_i)}{\overline{gc}_k(u, W_i)}\, \kappa_{r}(k, u, W_i),$$

where $\kappa_r(k, u)$ is evaluated on slot $u$'s own curve (its future differs from $s$'s). Copies of one
prefix receive identical updates because the sum is the same set; a test asserts bit-equality of the
copies after a walk. The score of target $r$ reads, at each node, the observed residual times the inner
sum of the EIF. The direction is a function of the slot prefix and $W$, nonzero for every unit at every
slot; what a unit whose observed prefix matches no slot lacks is a residual in the score, and its own
unobserved-path hazard (not a slot) is never moved. Nothing zeroes the covariate by observed match.

**2.4.1 Slot set and slot mass.** Every slot is a full treatment path for every unit, built from
the regimen itself on every row, including rows that already had the event or were censored: the
plug-in $\sum_u q_r(u \mid W) F_j(t \mid u, W)$ reads every unit's counterfactual path. `Plan.values` is
never used for this: it holds code 0 off the risk set even for a static plan (`data.py:3510-3516`),
and a rule is not evaluated there (`regimen.py:428-436`). A static regimen broadcasts its labels. A
rule is evaluated on `[W]` for every row (possible because the design has no $L$). A policy regimen
contributes every path with positive probability for some unit, enumerated node by node with
pruning of prefixes of zero mass for every unit. Each regimen owns its slots: $q[r, i, u] = 0$ for every
slot $u$ that regimen $r$ did not contribute, so a path that two regimens share is two slots, each
carrying only its own regimen's mass, and nothing is counted twice. Their copies of each hazard agree
by the prefix argument above.

**2.4.2 Policy densities on counterfactual prefixes.** A policy density reads `policy_frame`
(`data.py:3310-3340`), which holds the observed earlier treatments and overwrites the density with
zero on rows off the risk set (`data.py:3326-3329`); `_resolve_plan` collapses a policy that is
one-hot on the reachable rows into a rule at the observed earlier arms (`regimen.py:1225-1229`). The
hazard multi-node path does neither. A private evaluator in `regimen.py` calls the declared density
once per enumerated prefix, on every row, with the earlier treatment columns set to the prefix's
labels and no zero overwrite, before any learner. Point-mass collapse is off on this path (the
existing `_collapse_point_masses=False` switch of `resolve_plans`); a policy that is one-hot simply
enumerates one path per unit. The covariate history passed is `[W]`.

**2.4.3 Cap.** A walk step holds the state (logits, hazards, survival, incidence), a candidate
state, the direction and the per-regimen temporaries (`hazard.py:1259-1271`, 1812), each of
$n \cdot T \cdot U \cdot J$ floats: about ten such arrays, one more state under `iterate="best"`, and the
retained initial hazards. The slot prediction designs scale as $n \cdot U \cdot p$ per node; they are
deduplicated per prefix class, since $\lambda(k \mid \bar a_k, W)$ depends on the prefix only. The
fit refuses (H17), before any learner, when the predicted peak $a \cdot nTUJ + b \cdot nUp$ exceeds 2 GB.
The constants $a$ and $b$ are fitted in the PR (a) smoke from the traced peak (`tracemalloc`, so
"traced", not resident) over the whole hazard fit at `iterate="best"`, at two fixtures that vary
$TJ$ and $p$ apart, and the constants and their measurement are recorded in the code comment and in a
test that recomputes the prediction.
Static and rule regimens do not reach it at practical $R$.

**2.4.4 Mechanism along a slot.** `Mechanism.cumulative_with_unbounded` (`sequential.py:444-489`)
reads the treatment and censoring factors that `fit_mechanism` filed under a plan's label. So each
slot is passed to `fit_mechanism` as an internal static plan whose values are the slot's codes (the
held engine does the same with `level_plans`, `hazard.py:757-786`), and the cumulative product is
then read by label. `g_bounds` apply to the cumulative product as now.

**2.4.5 Held cells and carry-over.** A held cell is (node $k$, prefix value $\bar a_k$, cause), and
its followers are the rows at risk at $k$, of positive weight, whose observed prefix equals
$\bar a_k$. When followers exist and none has an event of that cause, every copy of
$\lambda_l(k \mid \bar a_k, \cdot)$, in every slot whose prefix through $k$ equals $\bar a_k$, is held
at zero; a full cell holds every copy at all-cause one. So two copies of one hazard are held alike,
which the one-law argument needs. A prefix value with no follower holds nothing. The
`constant_node_plugin` status follows per regimen when any of its slots reads a held cell up to the
horizon. `node_bounds=`, competing causes, weights, clusters, stopping rules, `iterate=`,
cross-fitting and `truncation_curve()` act on the walk unchanged. `hazard_pooling="pooled"`,
separable regimens and `SurvivalCTMLE` stay held-only (H18).

**Remainder.** A sum over nodes of products of the hazard error and the error of the cumulative path
weight $q/\overline{gc}$. Second order; consistent if either all hazards or all treatment and censoring
factors are consistent. **Linear-remainder verdict: no.**

### 2.5 Part (b): covariates after baseline

Rev 3.1 builds (b) on the form of Rytgaard et al. (2022): no model of $p(L_k \mid \text{past})$; at each
node the event hazards and a regression that integrates the next covariates out are fluctuated with
the clever weight of the regimen. Two choices are this plan's own and are marked
**[derivation]**: the regression of the future is held as a hazard curve over the later nodes
(2.5.3), and each node is targeted once, backward, after the later nodes are final (2.5.6). The EIF
is the shipped iterated-mean EIF regrouped by an identity (2.5.2), so no part of (b) needs new
theory. Section 2.5.10 states what (b) adds over `survival_model="iterated_mean"` and the option of
not building it, which was declined: Eric chose to build (b), as (b1) and (b2) (rev 3.2).

**2.5.1 Data, regimens and estimand.** The node order is that of `LongitudinalData`
(`data.py:9-24`, survival form):

$$W,\ L_1, A_1, C_1, Y_1,\ L_2, A_2, C_2, Y_2,\ \ldots,\ L_T, A_T, C_T, Y_T,$$

with $Y_k \in \{0, 1, \ldots, J\}$ absorbing ($dN_l(k) = 1\{Y_k = l\}$). $H_k = (W, \bar L_k, \bar A_{k-1})$
is the history just before $A_k$ on the rows uncensored through $k - 1$ and event-free through
$k - 1$. $R_k$ keeps the meaning of section 2 (uncensored through $k$, event-free before $k$).
"Covariates after baseline" means a nonempty `time_varying=` block at some node $k \ge 2$. $L_1$ is
measured before $A_1$, so it is a baseline confounder on every design; a design whose only block
is $L_1$ runs the shipped engine (2.5.8).

The factors are the treatment mechanism $g_k(a \mid H_k)$, the retention $c_k(H_k, a)$, the
cause-specific hazards

$$\lambda_l(k \mid H_k, a) = P(Y_k = l \mid H_k, A_k = a, C_k = 1), \qquad R_k = 1,$$

and the covariate laws $p(L_{k+1} \mid H_k, A_k, C_k = 1, Y_k = 0)$, which (b) never models.

A regimen $r$ fixes at each node a density $q_{r,k}(a \mid H_k)$: one-hot for a static arm and for a
rule $d_k(H_k)$ (a rule now reads $W$, $\bar L_k$ and $\bar A_{k-1}$, as on the iterated-mean path),
or a known policy. On a held design every node after the first is an identity node
($q_{r,k}(a \mid H_k) = 1\{a = A_1\}$, `longitudinal-tmle.md`, "One baseline treatment held over the
nodes"), and node 1 may also hold a modified treatment policy with branches $b$, probabilities $p_b$
and maps $d_b(A_1, H_1)$, as in 2.3. A tilt of a declared treatment mechanism at node 1 reaches the
hazard route as a known policy. Every LTMLE fit runs `_resolve_tilts` (`estimator.py:4631-4666` at
`x70-part-c`, called at :5241 before `_refuse_design`), which attaches the tilted density
$q_1(a \mid H_1)$ at the observed history (`Plan.with_tilts`, `regimen.py:820`) and clears the tilt
factors. The shipped held hazard fit already takes such a plan: a scratch fit of `Incremental(2.0)`
with declared probabilities on a held design runs on `x70-part-c`, and no hazard test found pins it.
So (b1) needs no tilt code. 4.4 adds the tilt to the weight-agreement test and the law-as-data
witness. Write $\bar q_{r,k} = \prod_{s \le k} q_{r,s}(A_s \mid H_s)$ (the
density ratio $r(A_1, H_1)$ in place of $q_{r,1}/g_1$ at an MTP node, as the iterated-mean
cumulative numerator does) and $\overline{gc}_k = \prod_{s \le k} g_s(A_s \mid H_s)\,c_s(H_s, A_s)$.

For a cause $j$ and horizon $t$, the parameter is $\psi_{r,j}(t) = E\,Q^r_{1,jt}(H_1)$ with the
backward recursion, for $k \le t$,

$$Q^r_{k,jt}(H_k) = \sum_a q_{r,k}(a \mid H_k)\Big[\lambda_j(k \mid H_k, a) + \Big(1 - \sum_l \lambda_l(k \mid H_k, a)\Big) M^r_{k,jt}(H_k, a)\Big],$$

$$M^r_{k,jt}(H_k, a) = E\big[Q^r_{k+1,jt}(H_{k+1}) \bigm| H_k, A_k = a, C_k = 1, Y_k = 0\big]\ (k < t), \qquad M^r_{t,jt} = 0.$$

At an MTP node 1 the sum over $a$ is $\sum_b p_b$ at $a = d_b(A_1, H_1)$. This is the shipped
iterated-mean recursion (`sequential.py:72-90`) with its node regression split by the value of
$Y_k$: $E[Z_k \mid H_k, A_k = a, C_k = 1] = \lambda_j + (1 - \sum_l \lambda_l) M_k$ for
$Z_k = 1\{Y_k = j\} + 1\{Y_k = 0\} Q_{k+1}$, an identity of conditional expectations.

**Identification.** That of the shipped iterated-mean survival fit on the same design: sequential
randomization of $A_k$ given $H_k$, censoring at random given $(H_k, A_k)$, and positivity of the
regimen ($q_{r,k}(a \mid H_k) > 0 \Rightarrow g_k(a \mid H_k)\,c_k(H_k, a) > 0$ along the regimen). On a
held design it is Díaz et al. (2023), Theorem 1, with the identity policy at $k \ge 2$, as
`longitudinal-tmle.md` already states; at an MTP node 1 add the policy positivity of 2.3. Splitting
the regression adds no condition.

**Composition with part (a).** On a design with a treatment at several nodes, the same recursion
runs with a categorical $A_k$ at every node (H22 stays). Static arms, rules and known policies at any
node are in scope ((b2)). A modified treatment policy or an odds tilt at any node of such a design is
refused as not built yet (H27, 1.2); 2.5.9 says why it is a scope limit and not a theoretical one.

**2.5.2 The EIF.** Let $h^r_k = \bar q_{r,k} / \overline{gc}_k$, the shipped iterated-mean clever
covariate of the plan at node $k$ (`sequential.py:24-33`; with a policy node it is
`plan.cumulative_numerator(data)[:, k - 1] / mechanism.cumulative(data, plan, g_bounds)[:, k - 1]`,
`sequential.py:843`, and otherwise the following indicator over the cumulative). The shipped EIF is
$D_{r,j,t} = \sum_{k \le t} h^r_k R_k (Z_k - \bar Q_k(H_k, A_k)) + Q^r_{1,jt}(H_1) - \psi_{r,j}(t)$
(`sequential.py:35-40`, survival form :72-90). With $\bar Q_k = \lambda_j + (1 - \sum_l \lambda_l) M_k$,

$$Z_k - \bar Q_k = \sum_l \big(dN_l(k) - \lambda_l(k)\big)\big(1\{l = j\} - M_k\big) + \Big(1 - \sum_l dN_l(k)\Big)\big(Q_{k+1}(H_{k+1}) - M_k\big),$$

which is checked by expanding both sides. So

$$D_{r,j,t} = \sum_{k \le t} h^r_k R_k \Big[\sum_l \kappa^l_{r,j,t}(k)\,\big(dN_l(k) - \lambda_l(k \mid H_k, A_k)\big) + \Big(1 - \sum_l dN_l(k)\Big)\big(Q^r_{k+1,jt}(H_{k+1}) - M^r_{k,jt}(H_k, A_k)\big)\Big] + Q^r_{1,jt}(H_1) - \psi_{r,j}(t),$$

with $\kappa^l_{r,j,t}(k) = 1\{l = j\} - M^r_{k,jt}(H_k, A_k)$ and $Q_{t+1} := 0$. The first bracket is the
hazard term; with no $L_k$, $M_k = (F_j(t) - F_j(k))/S(k)$ and it is the shipped hazard EIF
(`hazard.py:21-35`). The second is the covariate term: the innovation of the next stage's iterated
outcome given the past before $L_{k+1}$. Both carry the weight through node $k$, including
$g_k$ and $c_k$, because $L_{k+1}$ follows $A_k$, $C_k$ and $Y_k$.

The identity holds for any $(\lambda, M, g)$, so a fit that solves the regrouped scores solves the
shipped EIF at the implied $\bar Q_k$, and its efficiency is the iterated-mean fit's.
**[derivation]** On the grid, where the covariates and the treatment are measured at every node,
$N^\ell$ and $N^a$ of Rytgaard et al. (2022) jump at every node with probability one, their
intensity terms vanish, and the canonical gradient of their Theorem 1 in the targeting form of
display (19) keeps $Z_0 - \Psi$, the term $h^G_t (Z_t - Z_{t,L(t)})$ at each covariate time and the death
term $h^G_t h^d_t (dN^d - d\Lambda^d)$ with $h^d_t = 1 - E[Y \mid N^d(t) = 0, \mathcal F_{t-}]$. That is the
display above at one cause, with $h^G_t = \prod_{s < t} dG^*_s / dG_s$ equal to $h^r_k$ at the covariate
time $t = k + 1$. Several causes take the clever covariates of Rytgaard and van der Laan (2024),
Section 3.1. The derivation above does not rest on this reading; the source confirms the form.

**2.5.3 The continuation as a hazard curve [derivation].** Rytgaard et al. target one end point
$\tau$. Fitting one scalar regression $M_{k,jt}$ per horizon and cause, as their form read literally
would, gives each horizon its own nuisance, so the curve can decrease and the causes need not sum
below one: exactly what the hazard path exists to avoid (`hazard.py:1-5`). Rev 3.1 rejects that
form (2.5.10, option C) and holds the regression of the whole future as one hazard curve.

Given $(H_k, A_k = a)$ among the survivors of node $k$, let $\mu^r_k(s, l \mid H_k, a)$, $s > k$, be the
probability under the regimen from node $k + 1$ on, with no censoring, of an event of cause $l$ at
node $s$. Then $M^r_{k,jt} = \sum_{k < s \le t} \mu^r_k(s, j)$ for every $(j, t)$ at once. Hold $\mu$ by its
discrete hazards $\nu^r_k(s, l \mid H_k, a)$ over $s = k + 1, \ldots, t_{\max}$ ($t_{\max}$ the largest
reported horizon), so $M^r_{k,jt}$ is the incidence $F^\nu_j(t)$ of that curve started at $k$ with
$S^\nu(k) = 1$, computed by the `HazardState` algebra (`hazard.py:782-806`).

The pseudo-outcome of unit $i$ is the sub-distribution of the event time that $Q^r_{k+1}(H^i_{k+1})$
implies,

$$p_i(s, l) = \sum_a q_{r,k+1}(a \mid H^i_{k+1})\, S_a(s - 1)\, \lambda_{a,l}(s), \qquad s = k + 1, \ldots, t_{\max},$$

read from the targeted curve of node $k + 1$ at each slot $a$ (2.5.4). Each term is a product of
non-negative numbers, and $Q^r_{k+1,jt} = \sum_{s \le t} p(s, j)$. With the soft at-risk
$\rho_i(s) = 1 - \sum_{u < s, l} p_i(u, l)$, the soft-label hazard loss

$$-\sum_i w_i \sum_s \Big[\sum_l p_i(s, l) \log \nu_l(s) + \Big(\rho_i(s) - \sum_l p_i(s, l)\Big) \log\Big(1 - \sum_l \nu_l(s)\Big)\Big]$$

is linear in $p$, so its population minimizer at each $(H_k, a)$ is the hazard of the mean
sub-distribution $E[p \mid H_k, a]$, which is $\nu^r_k$. With a point mass in place of $p$ it is the
shipped hazard log-likelihood.

The algebra that makes this a hazard fit: for a counting process with one event (or none) and any
hazards $\nu$,

$$\sum_s R_s \sum_l \kappa^{l,\nu}_{jt}(s)\,\big(dN_l(s) - \nu_l(s)\big) = 1\{T \le t, \text{cause } j\} - F^\nu_j(t), \quad \kappa^{l,\nu}_{jt}(s) = 1\{s \le t\}\Big[1\{l = j\} - \frac{F^\nu_j(t) - F^\nu_j(s)}{S^\nu(s)}\Big].$$

It is the identity behind the shipped hazard clever covariate; expanding it at $t = 1$ and $t = 2$
checks it, and a unit test checks it for random hazards. Both sides are linear in the law of
$(T, \text{cause})$ and $\kappa$ does not depend on it, so with $R_s \to \rho(s)$ and
$dN_l(s) \to p(s, l)$ it holds for any sub-distribution $p$. Hence the covariate term of 2.5.2 is the
shipped hazard score of the $\nu$ curve on a *soft panel*.

**2.5.4 The node panel.** At node $k$ put the node hazard and the continuation in one curve over
the sub-nodes $\sigma = 0, 1, \ldots, t_{\max} - k$: sub-node 0 is $\lambda(k \mid H_k, a)$ and sub-node
$\sigma \ge 1$ is $\nu^r_k(k + \sigma \mid H_k, a)$. At each slot this curve is the conditional
sub-distribution of the event time from node $k$ on, and its incidence at horizon $t$ is
$\bar Q^r_{k,jt}(H_k, a)$. The shipped $\kappa$ read on this curve gives both clever covariates: at
sub-node 0, $1\{l = j\} - (F_j(t) - F_j(k))/S(k) = 1\{l = j\} - M^r_{k,jt}$; at sub-node $\sigma \ge 1$,
the ratio of the combined curve reduces to the continuation's own $(F^\nu_j(t) - F^\nu_j(s))/S^\nu(s)$.
By 2.5.3 the shipped score of the panel is the node-$k$ bracket of 2.5.2 times $h^r_k$, for every
horizon and cause together.

So the node panel is a `HazardInputs` in the weighted form of part (c) (`hazard.py:550-556`):

| field | sub-node 0 (node $k$) | sub-node $\sigma \ge 1$ (node $s = k + \sigma$) |
| --- | --- | --- |
| `at_risk` | $R_k$ | $R_k (1 - \sum_l dN_l(k))\,\rho(s) > 0$ |
| `events` | $dN_l(k)$ | $p(s, l) / \rho(s)$ |
| `inverse` (observed slot read) | $h^r_k$ | $h^r_k\,\rho(s)$ |
| `loss_weight` | $w\, h^r_k$ | $w\, h^r_k\, \rho(s)$ |
| `q` | the slot mixture $q_{r,k}(\cdot \mid H_k)$ (branch probabilities at an MTP node), read by the plug-in only | same |
| `observed` | the slot of a follower's observed $A_k$; slot 0 on a row whose loss weight is zero (a non-follower of a static arm or a rule, whose observed level is not a slot of the regimen), which no score or loss reads | same |

The covariate at every slot is $\kappa$ alone, computable from the state, so no mechanism is needed
at a counterfactual slot. One loss weight serves both sub-node kinds because both terms carry the
weight through node $k$.

**Rows.** A panel holds the $n_k$ rows of `at_risk(k)` only. `walk_curve` sets its metric from
`influence` over every row it is given (`hazard.py:2557-2568`), so a panel over all $n$ rows would add
the plug-in variance of units that never reach node $k$ to $\sigma$. Any positive diagonal leaves the
solution unchanged, but the restriction makes the metric the one 2.5.6 names. The shipped scale is a
mean over the panel's rows (`_score_parts`, `hazard.py:1705`), so the pass multiplies each node's score
and scale by $n_k / n$ before the record sums them (2.5.6). The summed scale is then the shipped scale
of the whole target. `walk_curve`'s `initial_levels` on a panel at $k > 1$ are an incidence from node
$k$ and mean nothing for the regimen; the record builds its own (3.4).

**2.5.5 The plug-in without a density: the backward pass.** For one regimen:

1. At node $T' = t_{\max}$: the panel has sub-node 0 only.
2. At node $k$, the continuation $\nu^r_k$ has been fitted (step 4 of node $k + 1$). Build the node
   panel from the initial node hazards at the regimen's slots and $\nu^r_k$, and target it (2.5.6).
3. For every unit at risk entering node $k$ in the regimen's prediction set (the iterated-mean rows,
   `plan.masks(data).at_risk(k)`), compute $p(s, l)$ of the targeted panel mixed over the slots by
   $q_{r,k}(\cdot \mid H^i_k)$, as in 2.5.3. Units censored at $C_k$ are included: their $H_k$ is observed.
4. If $k \ge 2$, fit $\nu^r_{k-1}$ on the rows `following(k - 1)` that are event-free at $k - 1$
   (`at_risk(k)`), with the soft loss of 2.5.3 and the pseudo-outcome of step 3, predicted at the
   regimen's slots of node $k - 1$. Go to step 2 with $k - 1$.
5. At node 1: $\hat\psi_{r,j}(t) = \sum_i w_i \sum_{s \le t} p_i(s, j) / \sum_i w_i$, one weighted mean per
   column in one fixed order.

No covariate law, no Monte Carlo draw and no enumeration of covariate paths enters: the empirical
distribution of each $H_k$ integrates $L_k$ out, as on the iterated-mean path and in the backward
recursion of Rytgaard et al. (arXiv v1, App. C.2, `sources.md` §2).

**Coherent curve.** Every hazard sits in $[0, 1)$ with $\sum_l < 1$ (clipped softmax logits; the
continuation learner's predictions clipped into $[0, 1]$ and combined by the sequential pseudo-hazards
of `fit_hazards`). So each $p_i$ is a sub-distribution, each unit's $F_j(t)$ is a running sum of
non-negative products, and the mean is reduced in one value-independent order. The shipped
floating-point argument (`hazard.py:70-76`) then makes every $\hat\psi_{r,j}$ non-decreasing in $t$
with no tolerance. Each unit's incidences sum to at most one, and the all-cause survival read from the
same hazards is one minus that sum.

**2.5.6 Targeting: one backward pass, one walk per node.** The scores of node $k$'s panel depend on
the node-$k$ hazards, the later nodes and $g$ only: $\kappa$ reads the continuation, the pseudo-outcome
reads node $k + 1$, and $h^r_k$ reads $g$ and $c$. No later score reads an earlier node. So targeting
node $k$ after the later nodes are final, and never again, leaves every later score as it was, and
after node 1 every term of $P_n D^*$ is solved. Step 2 of 2.5.5 runs the shipped universal walk
(`walk_curve`, `hazard.py:2495`) on the node panel, over every horizon $t \ge k$ and every cause of
the regimen, with the fixed diagonal metric of that panel's initial curve terms. Its loss is the
weighted log-likelihood of the panel with the soft events fixed, so each step has the shipped loss
and the shipped acceptance rule. That answers what a walk is when regressions are refit backward:
nothing is refit after it is walked; each continuation is fitted once, on the targeted later nodes,
then walked once.

**Iteration.** Rytgaard et al. iterate update steps until $\lvert P_n D^* \rvert \le s_n$ (§7.3). The
node-local pass needs no outer loop because each node's fluctuation is its own. `sources.md` does
not record whether their fluctuation parameter is pooled over $t$, which would explain the iteration
(open question 8). Stitelman et al. (2012) also use one backward pass with no outer loop
(`sources.md` §1(e)).

**Stopping and scale.** Each node walk stops on the shipped relative score
(`relative_score`, `_score.py`), its score over the shipped scale computed on the panel, at the fit's
`tol`, `step_size` and step cap. The regimen's record sums the node scores and node scales per
target, each multiplied by $n_k/n$ (2.5.4), so its relative score is at most the largest node's (the
mediant inequality, plan review 3, check 3) and at most `tol` when every node converged. `converged` is that conjunction; a node that stops short warns as the shipped walk does.
`iterate=` applies to each node walk. A declared `stopping=` rule needs the standard deviation of the
whole curve, which exists only after the pass, so it is not built (H30); a split of each threshold over
the node walks could apply it (open question 12). The per-horizon algorithm would
restart from the initial fits at each horizon and refit every continuation, so `targeting="iterative"`
is refused (H28).

**Regimens.** Each regimen runs its own pass, as each MTP regimen does in part (c): the loss weight
$h^r_k$ differs by regimen, and so does every continuation. The node hazards are fitted once, on every
row at risk with the current treatment in the design, and each regimen walks its own copy. A contrast
takes two substitution estimators and their curves, as in 2.3. `msm=` is not built (H29): a coefficient
score sums cells of every regimen, so it needs one joint walk per node over the stacked regimen panels
with (d)'s per-unit coefficients (every regimen's node-$k$ panel depends only on later nodes), and this
pass walks each regimen alone.

**Cross-fitting.** As the shipped iterated-mean construction (`sequential.py:51-64`; Díaz et al.
2023, Section 5.2, Steps 1-4): fold $f$ runs an untargeted backward pass on its training complement
(node hazards out of fold, each continuation regressing fold $f$'s own untargeted pseudo-outcome), the
held-out predictions are stitched, and one pooled pass then walks every node with the stitched
initial fits as offsets and the pooled targeted pseudo-outcome as the soft events.

**2.5.7 Slots and held cells.** Part (a)'s slots over full treatment paths do not apply on a design
with covariates after baseline: the backward pass evaluates each node at the observed histories, so
the slots of node $k$ for unit $i$ are the regimen's values of $A_k$ at $H^i_k$ (one slot for a static
arm or a rule, every level with positive density at a policy node, the observed treatment at an
identity node, the observed dose and the branch doses at an MTP node 1). No path is enumerated, so H17
is never reached. The slot direction is a function of $(H_k, a)$ through the panel's own curve at that
slot, so two units with the same $(H_k, a)$ move alike and the copies stay one law, as the prefix
argument of 2.4 requires. A slot with $q_{r,k} = 0$ is neither read by the plug-in nor scored, so the
panel carries the regimen's slots only.

A held cell of a panel is (sub-node, slot key, cause): the slot key is the level of $A_k$ (the held
$A_1$ at an identity node), and at an MTP node 1 the keys of 2.3. Its followers are the panel's rows at
risk with positive loss weight at that key. When they carry no (soft) event of a cause, every slot
copy of that cell is held at zero; when every follower's event fraction is one, the all-cause hazard is
held at one. This is the iterated-mean rule for a node regression with a constant target on its fitted
rows (`constant_target`, `sequential.py:2934`) in hazard form. A continuation cell is empty, for
example, when a node hazard of that cause is held at zero for every unit. `constant_node_plugin`
follows per regimen as in 2.4.5.

*On a multi-node design ((b2), rev 3.5, against da494a02).* The slots of node $k$ for unit $i$ are
the regimen's values of $A_k$ at the observed $H^i_k$, which includes the observed $\bar A^i_{k-1}$:
- a static arm or a rule: one slot, the code `plan.values[i, k-1]`. `Plan.values` is evaluated at
  the observed history, so the slot is right whatever the node reads: a rule reads
  $[W, L_1, \ldots, L_k]$ (`regimen.py:22-27`), and a known policy that is one-hot on every reachable
  row is resolved as a rule node (`sequential.py:2894`) and may read the observed earlier treatments
  through its policy frame;
- a known policy at node $k$ (`plan.is_policy_node(k)`): every level of node $k$, with
  $q = $ `plan.policy_at(k)` evaluated at the observed history (the policy frame carries the observed
  earlier treatments), and the observed slot the unit's observed $A_k$ code (code 0 where it is
  missing, on rows with zero loss weight);
- no MTP or tilt slot arises (H27).

Each slot's initial hazards are node $k$'s hazards at the observed $\bar A_{k-1}$ with $A_k = a$
("current-level" predictions, 3.4). For a follower of a static arm or a rule through node $k - 1$ the
observed prefix is the regimen's own, so the slot is the regimen's path at that unit; a non-follower
has zero loss weight and is neither scored nor read by the plug-in. The slot direction is the panel's
own curve at the slot, a function of $(H_k, a)$, so the one-law argument above holds unchanged. A held
cell's slot key is the level of $A_k$, with `n_keys` node $k$'s level count. The held design is the
special case in which every node's arm is $A_1$: there `node_slots` keeps its shipped branch
(`hazard_backward.py:358-375`), and a test checks that the multi-node branch reduces to it (4.4).

**2.5.8 Continuous $L_k$, $L_1$ alone, and carried-over settings.**

- *Continuous $L_k$* is not refused: no density is fitted. What it needs is a continuation learner and
  a hazard learner that read a continuous column (any regression learner with sample weights for
  `pseudo_learner`; any classifier for `outcome_learner`), and positivity of $g$ and $c$ given the
  continuous history, which the shipped iterated-mean weight report (`RegimenFit.max_weight`, effective
  sample size) measures from the same $h^r_k$. Exact-law witnesses need a finite $L$, so the continuous
  case gets a statistical witness against a quadrature truth (4.4).
- *$L_1$ alone*: a design whose only nonempty block is $L_1$ fits the shipped engine, whose designs
  already read $[W, L_1, \ldots]$ (`history_design`, `data.py:3387-3394`), and equals the fit with $L_1$
  declared as baseline (4.4).
- *Learners*: `outcome_learner` fits the node hazards by the shipped sequential pseudo-hazards
  (`fit_hazards`), with the node-$k$ design `history_design(k, treatment=..., include_current=True)`
  predicted at each slot (on a held design at the levels of $A_1$; part (c)'s `slot_design` at an MTP
  node 1; on a multi-node design at the observed $\bar A_{k-1}$ with $A_k = a$, the current-level
  mode of 3.4, which rev 3.5 adds because part (a) has no such design). `pseudo_learner` fits each continuation on
  the iterated-mean node-$k$ design (`outcome_design(data, plan, k, ...)`, with the arm block at a
  policy node and the dose at an MTP node), stacked over the later nodes with one indicator column per
  later node $s$, cause by cause as `fit_hazards` builds $\lambda_j = \rho_j(1 - \sum_{i<j}\lambda_i)$, by a
  weighted regression of the fraction $p(s, j)/(\rho(s) - \sum_{l<j} p(s, l))$ with weight
  $w(\rho(s) - \sum_{l<j} p(s, l))$, clipped into $[0, 1]$. One fit per node and cause, pooled over the
  later nodes (open question 9). Rytgaard et al. (2022) pool their regressions over $t$ (arXiv v1, App.
  C.2, and the Discussion, p. 2488; `sources.md` §2), which supports the pooled fit. The later node
  enters as indicators, not as a numeric grid-time column, which would force a parametric learner to be
  monotone in $s$ on its link scale; a flexible learner may use the indicators as it likes. H6 narrows:
  `pseudo_learner=` is refused on a hazard fit only without covariates after baseline.
- *Default `pseudo_learner`*: when it is not passed, the continuation uses the iterated-mean default,
  `outcome_learner`'s library read as a regression (`estimator.py:6926-6929`, :8176). With the default
  library that is one Super Learner fit per node, cause and regimen, $R J (T - 1)$ in all, where the
  iterated-mean path fits $R J T (T + 1)/2$.
- *Carried over*: competing causes, observation weights, clusters, `g_bounds` (on the cumulative, as
  the iterated-mean path), `alpha`, `node_bounds=` (on sub-node 0 only: they bound the data's
  hazards, and a continuation hazard is not one), `markov_order=` (the node designs above apply the
  iterated-mean windows; no path is built, so H23 narrows to designs without covariates after
  baseline), cross-fitting, `iterate=`. Refused: H27-H31 (1.2).
- *Companion refusals and $L_1$ alone*: the shipped time-varying refusals of the companions test any
  block, $L_1$ included (`pooled_hazards.py:90-91`, `collaborative.py:385-386`, `drift.py:1296-1297`,
  `estimator.py:4736-4745`), so a design with $L_1$ alone, which the hazard engine fits, would be
  refused by them although the same data with $L_1$ declared baseline fits. (b1) narrows the pooled
  trigger to a block at $k \ge 2$: the pooled stacked design is `history_design`
  (`pooled_hazards.py:193`), which already reads $L_1$, and a test checks the $L_1$-alone pooled fit
  against the fit with $L_1$ declared baseline. `SurvivalCTMLE`, `SurvivalDRTMLE` and `Separable` keep
  their trigger. Each refusal states its own method's source scope (`SurvivalCTMLE` builds its
  designs from `data.baseline`, `collaborative.py:732`, :779; `SurvivalDRTMLE` names Díaz (2019) with
  baseline covariates only, `drift.py:1112-1113`; `Separable` is an `INFERENCE_GAP` on Stensrud et al.
  (2021)). Whether each would read $L_1$ is not checked here, so narrowing them could drop a confounder
  without a word. The asymmetry is stated in the hazard refusal table's note and in
  `docs/user-guide/survival.md`, with its remedy: declare $L_1$ as a baseline covariate, which gives the
  same estimand because $L_1$ precedes $A_1$. Each keeps a trigger test with the hazard route open. On
  a multi-node design an $L_1$ block alone runs part (a)'s engine, whose rules read `history_frame`,
  $[W, L_1]$ there (`regimen.py:22-27`); (b2) tests it (4.4).

**2.5.9 Remainder and conditions.** The remainder is the iterated-mean one at the implied
$\bar Q_k$. With $\tilde M_{k,jt} = E_0[\hat Q_{k+1,jt}(H_{k+1}) \mid H_k, A_k, C_k = 1, Y_k = 0]$, the true
regression of the estimated next stage, a telescoping of the recursion gives

$$\hat\psi - \psi_0 + P_0 D^*(\hat P) = \sum_{k \le t} E_0\Big[(\hat h^r_k - h^r_{0,k})\,R_k\Big\{\sum_l (\lambda_{0,l} - \hat\lambda_l)(k)\,\hat\kappa^l(k) + \Big(1 - \sum_l \lambda_{0,l}(k)\Big)(\tilde M_k - \hat M_k)\Big\}\Big],$$

with no empirical term, because $D^*$ is centred at $\hat\psi = P_n \hat Q_1$. Plan review 3 verified the
display exactly at $T = 1, 2, 3$ on an enumerated law. It is a product of the cumulative weight error
with the hazard error and with the continuation error. It is zero when every treatment and censoring factor is
right, or when every hazard and every continuation is right (each continuation relative to the
regression of its own estimated pseudo-outcome). Rytgaard et al. (2022), display (13) and Remark 1, is
its continuous-time form with the same double robustness. In sample, asymptotic linearity follows
from Theorem 2 of that paper under $P_n D^* = o_P(n^{-1/2})$, $R_2 = o_P(n^{-1/2})$ and its Donsker
condition (Conditions 1-2); the paper states that its framework covers discrete time (`sources.md` §2,
"Discrete-time remarks"). `sources.md` records nothing in that paper on cross-fitting. The
cross-fitted fit follows the construction of the shipped cross-fitted iterated-mean TMLE
(`sequential.py:51-64`), which Díaz et al. (2023), Theorem 3 (p. 853), certifies with each fold's
initial fit fixed given its training rows in place of a Donsker condition (`docs/references.md`,
Díaz et al. 2023). **[derivation]** That theorem treats the per-node fluctuation of the iterated mean;
that its argument carries to the node-panel walk is this plan's reading, not the paper's. The variance estimate is consistent when both families are. Positivity:
$\overline{gc}_k$ bounded away from zero along the regimen, `g_bounds` and `alpha` as now.
**Linear-remainder verdict: no.** Each continuation regresses an estimated outcome on observed
covariates, as every iterated-mean node does; no nuisance is fitted on an estimated index.

The H15 reason does not hold here. On the backward pass the natural treatment at node $k$ is observed
at each observed history, as on the iterated-mean path, so an MTP at a later node would need only the
hazards and continuation at each unit's shifted level (an existing level slot on the categorical nodes
H22 requires), the held cells of those slots and the iterated-mean ratio in $h^r_k$, and its EIF would
be the shipped iterated-mean MTP EIF regrouped. The H26 reason does not hold here either (plan review
3, finding 3): at a categorical node a tilt adds no slot, since its slots are the levels as for a known
policy, and its density $q_k(a \mid H_k)$ is the declared mechanism tilted at the observed $H_k$, which
is where the backward pass evaluates every node. (b2) builds neither, and H27 says "not built on this
route yet". The follow-up costs the density or ratio at the observed histories (for a tilt,
`_resolve_tilts` already attaches it), the held cells of those slots, a weight-agreement case and a
law-as-data witness per kind (open question 7).

**2.5.10 What (b) adds over `survival_model="iterated_mean"`, and the option not to build it.**

| property | iterated mean with $L_k$ (shipped) | hazard fit with $L_k$ (part (b)) |
| --- | --- | --- |
| estimand, identification, EIF, efficiency | the same | the same: the EIF is regrouped by an identity |
| remainder | product of weight and node-regression errors | the same product, the node error split into hazard and continuation errors |
| curve over horizons | no claim; `isotonic=True` projects each regimen's and cause's curve on its own and leaves every influence curve as it was, a convention valid only where the true curve is strictly increasing (`longitudinal-tmle.md`, "The isotonic projection") | non-decreasing in floating point for every regimen and cause, with the influence curve of the reported estimate |
| causes | each cause its own recursion; nothing ties $\sum_j F_j$ to all-cause survival | one sub-distribution per unit: $\sum_j F_j \le 1$, and the all-cause survival from the same hazards is one minus it |
| what is fitted, per regimen and cause, all horizons reported | $T(T+1)/2$ regressions of composite pseudo-outcomes | $T$ node hazard fits on observed events (shared by the regimens) and $T - 1$ continuation fits pooled over the later nodes, on about as many stacked rows as the iterated-mean regressions use |
| node bounds | bounds on the regression of the node (`NodeBound`) | bounds on the cause-specific hazards (Benkeser et al. 2018), as on the held hazard fit |
| finite-sample behaviour | no theory says which is better; the study's reporting cell measures the paired difference and the non-monotone share, as in (c) and (d) | |
| cost to the package | shipped | a second targeting route (one module), a soft-label continuation fit, five refusals, one study |

So (b) adds no efficiency and no estimand. It adds a coherent curve with an influence curve that
belongs to it, the hazard structure (node hazards on real events, bounds on hazards), and linear rather
than quadratic growth in learner fits with $T$. Whether that is worth a second route is the person's
decision:

- **A. Build (b) as above** (recommended; **chosen by Eric, 2026-11-13**, and built as (b1) and (b2)): it is the only way the package can report a monotone,
  coherent competing-risk curve under time-varying confounding with its own influence curve, and it
  closes X70. Its theory is the shipped EIF; its novelty is engineering (the soft continuation, the node
  panel), which 4.4 tests term by term.
- **B. Do not build (b)**: H2 stays, with its alternative (`survival_model="iterated_mean"`, with
  `isotonic=True` for a monotone curve), as an `api_redirection`; X70 closes after (a) with a delivered
  note saying why. No estimand is lost.
- **C. Rytgaard's form read literally (one scalar regression per horizon and cause)**: rejected. It
  splits each iterated-mean regression in two and loses the curve, so it adds nothing over the shipped
  path.

**Stitelman's form, the comparison.** Stitelman et al. (2012) model every level factor of a
discretized $L$ and fluctuate each one in one backward pass, under a Markov restriction that makes the
sums small (`sources.md` §1(c)-(f)). Their plug-in is a full g-computation from one law, so it is
coherent too. Rev 3.1 does not take it: it needs a density for each $L_k$ (a continuous $L_k$ must be
discretized, which changes what the Q factors adjust for, and with it the identified estimand, unless
the discretized $L$ suffices for identification), its exact sums grow exponentially without the Markov
restriction, it has no theorem, and its high-informative-censoring coverage was 0.898 (`sources.md`
§1(g)-(h)). The backward pass above gets the same per-unit coherence of the reported curve (each
unit's curve non-decreasing, its causes summing to at most one, its survival one minus that sum)
without a density, by holding each regression of the future as a hazard curve. It is not a
g-computation from one joint law of $(L, A, C, Y)$: the targeted node hazards at $k \ge 2$ enter only
through pseudo-outcomes, as in the iterated-mean TMLE, and that changes neither the EIF, the remainder
nor the coherence (plan review 3, check 2).

## 3. Code

All changes are in `src/cleverly/longitudinal/hazard.py` and `estimator.py` unless named. The
shipped held path keeps its code and its floats: each new behaviour is a branch taken only by a
design or setting that is refused today.

### 3.0 The no-movement gate

`SurvivalCTMLE` (`collaborative.py:82-93`), `SurvivalDRTMLE` (`drift.py:76`, 200-201, 1828) and the
separable fits (`separable.py:84`) import the hazard internals this row changes. So each PR runs, on
its head against `main`,
`python -m tests.canonical.replay_committed replay --studies <slug> <slug> ... compare BASE HEAD --rtol 0`
(the recipe of `tests/unit/test_hazard_block_pin.py:1-15`, without `--same-source`, which would let
an A/A run pass; the base side runs with `PYTHONPATH=<worktree>/src:<worktree>`) over every
registered study that runs hazard code: `canonical-ltmle-survival`, `canonical-ltmle-competing`,
`survival-node-bounds`, `separable-effects`, `canonical-ctmle-selector`, `survival-ctmle`,
`survival-dr-tmle`, `eliminated-competing-events`, `point-survival-hazard`, `point-survival-curve` and
`point-survival-curve-crossfit`. Each PR re-derives the list by grepping `tests/studies/` for
`survival_model="hazard"`, `SurvivalCTMLE`, `SurvivalDRTMLE`, `Separable` and importers of
`cleverly.longitudinal.hazard`, and records the grep. The gate records both `meta.json` heads (base
`main`, head the PR) and needs exit status 0. Any movement blocks the PR. An A/A control, if run, is
run apart and labelled. PR (d) also extends `test_hazard_block_pin.py` with one pinned `SurvivalCTMLE` value and
one pinned `SurvivalDRTMLE` value.

### 3.1 PR (d)

- `direction` (`hazard.py:1224-1275`): accept `coefficients` of shape `(R, J, H)` (shipped) or
  `(n, R, J, H)` (per unit). The per-unit branch builds `by_node` as `(n, R, J, T)`; the shipped branch
  is untouched.
- New `MSMTargets` (frozen dataclass in `hazard.py`): the `(n, C, p)` weighted design
  $C = h\varphi$ from `RegimenMSM.weighted_design` (`msm.py:295-303`), the cell → `(regimen index, horizon
  index)` map, and the causes. Methods: `scores(terms)` → `(J, p)`, `curves(terms, plug)` → `(J, p, n)`,
  `coefficients(gamma)` → `(n, R, J, H)`.
- `walk_curve` (`hazard.py:1730-1873`): optional `combination: MSMTargets | None`. With it, score,
  scale, metric and direction go through the combination; the record's `targets` are
  `(cause, term)` pairs. Without it, the shipped body.
- `target_regimens` gains `msm=`; a new `project_hazard_msm(data, model, state, inputs)` reads the
  targeted plug-ins $\Psi^*_{c,j}(W_i)$ and terms, calls `solve_projection` and builds $D^*_\beta$ as 2.2
  writes it. It returns `MSMRegimenFit` (`msm.py:513-563`) with `nodes=()` and a new optional
  `hazard: HazardFit | None` field, so the result, summary, band and `diagnostics()` code read it as
  they read an iterated-mean MSM. Each cell's `RegimenFit` is filed as now for the positivity
  diagnostics.
- `refuse_hazard_settings` (`hazard.py:2135-2222`): H5 narrows to `isotonic=True`; H14 added.
  `estimator.py` routes `msm=` + hazard to the hazard block (today it is refused before the block,
  `estimator.py:4504-4512`).
- `MSMRegimenFit.converged` (`msm.py:537-538`) reads `hazard.converged` when the hazard record is
  set, beside the projection's. The declared stopping rules (`_rule_state`) and `iterate="best"` read
  the walked targets through the combination.
- Replays: `_HazardReplay` (`estimator.py:1227-1260`) carries the evaluated `RegimenMSM`;
  `truncation_curve()` re-targets the MSM walk from the stored initial hazards.
- Support rows: two `G` rows (in sample, cross-fitted) with `msm` set, ids reserved in 3.5.

### 3.2 PR (c)

- `HazardInputs` (`hazard.py:357-455`) gains `loss_weight: FloatArray | None` (`(n, T)` $\omega$) and a
  `weighted` flag. When set, `_score_terms`, `scores`, `influence`, `direction`, `walk_loss` and
  `solve_per_horizon` use $\kappa$ (no `q/(gG)` factor) as the covariate and $\omega$ as the per-node
  weight on the residual and the loss; `q` (`(1, n, U)`) carries the branch probabilities over the
  shifted slots for the plug-in only; `observed` points at slot 0.
- New `mtp_slots(data, plan)` → the slot plans: slot 0 the observed dose, slot $b$ the branch doses
  (`Plan.carry_targets(1)` at a continuous or mixed node, the level map of `mtp_assignments` at a
  categorical one).
- `fit_hazards` (`hazard.py:845-948`) takes per-slot prediction designs instead of plans for MTP
  slots: at a categorical or continuous node, `history_design(1, treatment=slot values, ...)`; at a
  mixed node, the node-1 design with the observed component block replaced by
  `component_design(1, values=branch block)`. The observed slot reuses the observed design.
- Held cells: at a categorical node the level cells are mapped onto each unit's slot values; at a
  continuous node (node, cause) cells and at a mixed node (node, categorical values, cause) cells hold
  every matching slot copy (2.3).
- `target_regimens` splits the plans: MTP plans each run their own walk (or per-horizon solve) on
  their own inputs and state; the rest run the shipped shared walk. The returned dict is unchanged in
  shape.
- `refuse_hazard_design` (`hazard.py:2225-2318`): H7 and H11 removed; H16 added. H24 in
  `refuse_pooled_designs`; H25 in the replay entry (`_refit_bound`) before any targeting.
- `_run_hazard` and `_hazard_block` (`estimator.py:3497-3611`, 5368-5481): the mechanism is evaluated
  at the MTP plan only; $\omega$ is built as 2.3 states. H19 and H20 are checked in
  `refuse_hazard_design` with the regimens, before any learner (today H7 keeps MTP plans away from
  `target_separable`, `estimator.py:3576-3592`).
- Support rows: `G` rows for the categorical MTP, the continuous MTP (density and classifier routes)
  and the cross-fitted continuous MTP.

### 3.3 PR (a)

- `HazardInputs` gains `prefix: IntArray | None` (`(n, T, U)` prefix-class id per unit, node and slot)
  and `observed_match: BoolArray | None` (`(n, T, U)`), and `inverse` becomes `(n, T, U)` along each
  slot. `q` is `(R, n, U)` path probabilities. On a held design `prefix` is `None` and every array
  is the shipped one.
- `direction` sums the per-slot contributions within each prefix class at each node
  (`np.add.at` over the class ids, then a gather), as 2.4 writes it. `_score_terms` sums the
  observed-matching slots' terms. Both keep the shipped branch when `prefix is None`.
- New `path_slots(data, regimens)` → slot plans built from the regimens on every row (2.4.1), `q`
  with each regimen's mass on its own slots only, `prefix`, `observed_match`, with the cap check
  (H17) and the counterfactual policy evaluator of 2.4.2 (`regimen.py`). It never reads
  `Plan.values`.
- `hazard_inputs` builds held cells per (node, prefix value, cause) over the observed-prefix
  followers and applies each hold to every slot copy with that prefix (2.4.5).
- `refuse_hazard_design`: H1 removed; H15, H18, H21, H22, H23 and H26 added (order H22, H21, H15);
  `refuse_pooled_designs` unchanged; the H4 message edited.
- `estimator.py:5593` (`levels = level_plans(prepared) if hazard else ()`) becomes the slot builder.
- Support rows: `G` rows for static, rule and policy regimens on a three-node design, in sample and
  cross-fitted.

### 3.3a PR (a-report): the nuisance report of a multi-node hazard fit

Rev 3.6 (decision 3 of 2026-11-14; plan review 4, check 3 and finding 5). A small PR of this row,
from `main` da494a02, landing before (b2). It needs no study. `guide/science.md` ("Defects found
along the way") puts the fix in this row.

- **Defect.** `_hazard_nuisances` (`validation/longitudinal.py:1567`) reads
  `initial.hazards[i, :, A_1 code, :]` when `initial.observed` is `None` (:1590-1591). On (a)'s fits
  `observed` is always `None` (`fit_hazards` sets it only beside MTP slots, `hazard.py:1316`), and the
  slot axis holds the path plans of `path_slots(...).plans` (`estimator.py:6279`), so the $A_1$ code
  picks a path, often the other arm's. On `fit_hazard_multinode()` of the capability sweep the node-1
  hazard row reports log loss 0.48372; at the observed path it is 0.46242 (reproduced in review 4). At
  node 2, 161 of the 398 rows at risk have an observed path that no slot holds, so no slot index can
  fix the read: the hazard must be predicted at the observed treatment.
- **Fix in `hazard.py`.** `_slot_predictions` (:1388) adds the fit design under `_OBSERVED_SLOT`
  (:1385) when `slots` is nonempty or `is_multinode(data)` (:1798). `fit_hazards` (:1241) allocates
  `observed` `(n, T, J)` in both cases and, when there are no MTP slots, fills it from
  `predictions[_OBSERVED_SLOT]` with its own taken-so-far accumulator, in the cause order, exactly as
  :1366-1373 builds the slot hazards (a node with no event of a cause gives zero, as there). The MTP
  case keeps :1374-1376. Cross-fitted fits get the out-of-fold prediction at the observed treatment,
  the same semantics as an MTP fit's slot 0. The pooled route (`_fit_pooled_hazards`, :1413) is
  untouched: a multi-node design is refused there (H18).
- **`validation/longitudinal.py:1585-1591`**: no logic change, since the reader already prefers
  `observed`. The comment at :1586-1587 (a continuous or mixed node 1) is rewritten to name both cases,
  and the $A_1$-code fallback is documented as the held design's.
- **Nothing else moves.** At da494a02 `InitialHazards.observed` is read only by
  `hazard_backward.py:363` and :1163 (MTP slots on held designs) and the report; (a)'s walk, plug-in,
  curves and truncation replay read `PathSlots` and `hazards`. So no estimate, interval, curve or
  replay changes. A saved result carries one more `(n, T, J)` array (no compatibility code, per
  `CLAUDE.md`).
- **Tests** (`tests/unit/test_hazard_multinode.py`):
  - on `fit_hazard_multinode()`, each node hazard's log loss and calibration bins in
    `nuisance_models()` equal a hand computation from the fitted learner's prediction at the fit
    design, sequential in cause, within `1e-12`. At da494a02 this fails (node 1: 0.48372 against
    0.46242);
  - the same on a five-fold cross-fitted multi-node fit, against the out-of-fold predictions;
  - `initial.observed` equals, on every row that follows a regimen path through node $k$, that path's
    slot hazards at node $k$ within `1e-12` (the control that the observed design is the path design
    where they coincide);
  - every estimate and influence curve of both fits is bit-equal to the same fit with the
    `_OBSERVED_SLOT` prediction monkeypatched away, the unit-level no-movement check.
- **Plots and calibration.** `calibration()` draws from this report (`plotting/_diagnostics.py:234`),
  so the `hazard_multinode` calibration plot changes values. Its plot-matrix outcome stays "draws"
  (`test_plotting_result_matrix.py:522-533`), so `EXPECTED` is unchanged; the test above pins the
  values.
- **Registered studies and artifacts.** None reads a hazard fit's nuisance report: at da494a02 a grep
  of `tests/studies/` and `tests/canonical/` for `nuisance_models` finds only the DRTMLE studies. No
  artifact regenerates and no provenance revision is needed; the no-movement gate (3.0) over the
  registered hazard studies confirms it.
- **Docs.** If `longitudinal-tmle.md`, "A treatment at several nodes on the hazard path" (line 1503),
  describes the nuisance report, it says that each hazard is scored at the observed treatment path;
  otherwise no doc changes. A doc change runs the prose procedure.
- **Size.** About 25 module lines and 120 lines of tests. Review: the implementation review of the
  project instructions; no design review, since there is no study.

### 3.4 PR (b): (b1) and (b2)

PR (b) ships as two PRs. **(b1)** carries everything below that a held design needs: the module, the
panel, the backward pass, the held-cell variant, the routing of a held design with a block at some
node $k \ge 2$ (H2 narrowed to multi-node designs), H28 to H31, H6 narrowed, the pooled trigger
narrowed (2.5.8), G63's held rows and study `hazard-time-varying`. It builds on (c) (`slot_design`, the
weighted `HazardInputs`) and needs nothing from (a). **(b2)** starts from `main` da494a02, where (b1) and (a) have
merged. It adds the multi-node slots from a current-level prediction mode of `fit_hazards` (not from
part (a)'s path slots, which cannot run with covariates after baseline; rev 3.5 note), the multi-node
routing (H2 removed), H27 with the order H22, H27, H23 narrowed, H26 not applied on these designs,
the $L_1$-alone multi-node test, a capability-sweep kind and a
plot-matrix family, G63's multi-node rows and study `hazard-time-varying-multinode`. Its file-by-file
changes are in "(b2) at `main` da494a02" at the end of this section; the bullets below describe (b1)
as built. It does not wait on (b1)'s fits-differ reading.

- New module `src/cleverly/longitudinal/hazard_backward.py` (the hazard module is 3,372 lines):
  - `NodePanel` (frozen dataclass): `node` (int, from one), `inputs` (`HazardInputs` in the weighted
    form, sub-node axis of length $t_{\max} - k + 1$, slot axis $U_k$), `initial` (`HazardState`),
    `horizons` (the reported $t \ge k$ as sub-node indices), `slot_q` (`(n, U_k)` the regimen's slot
    mixture).
  - `pseudo_distribution(state, slot_q, rows) -> FloatArray` `(n, S, J)`: $p(s, l)$ of 2.5.3 as
    products $q\,S_a(s-1)\,\lambda_{a,l}(s)$ summed in slot order, zero off `rows`.
  - `soft_panel(pseudo, alive) -> (rho, fractions)`: $\rho$ `(n, S)` and $p/\rho$ `(n, S, J)`, zero where
    $\rho = 0$.
  - `fit_continuation(data, plan, k, pseudo, *, learner, folds, cause_order, n_jobs, slots) -> FloatArray`
    `(n, S, U_k, J)`: the stacked soft-label fit of 2.5.8 on `plan.masks(data).at_risk(k + 1)`,
    designs from `outcome_design(data, plan, k, arm=..., dose=...)` with one indicator column per later
    node appended, cause by cause; `learner` is `pseudo_learner`, or the iterated-mean default when it
    is not passed (2.5.8); a cell whose weighted fraction sum is zero or full fits no learner, as
    `constant_target` does. Out of fold under cross-fitting, per 2.5.6.
  - `node_panel(data, plan, k, node_hazards, continuation, pseudo, weight, *, alpha, node_bounds) ->
    NodePanel`: the table of 2.5.4 on the rows `at_risk(k)` only, `observed` set to slot 0 on rows
    with zero loss weight; held cells keyed (sub-node, slot key, cause) over rows with
    positive loss weight (2.5.7), via `HazardInputs.cells`; a `HazardBounds` bounding sub-node 0 only.
  - `backward_pass(data, plan, initial, weight, *, horizons, pseudo_learner, folds, tol, step_size,
    max_steps, iterate, warn) -> BackwardFit`: 2.5.5 for one regimen; each node calls `walk_curve`
    unchanged on its panel, multiplies that node's score and scale by $n_k/n$ before summing them into
    the record (2.5.4), and ignores `walk_curve`'s `initial_levels` at $k > 1$.
  - `BackwardFit` (frozen dataclass): `levels` `(J, H)`, `curves` `(J, H, n)` (the sum over nodes of
    `_score_terms` on each final panel, scattered from its $n_k$ rows back to the $n$ rows, plus $\sum_{s \le t} p_1(s, j) - \hat\psi$, times $w$), `record`
    (`HazardFit`), `nodes` (`tuple[HazardFit, ...]`, one per node walk).
  - `target_time_varying(data, plans, initial, mechanism, *, ...) -> dict[(label, cause, horizon),
    RegimenFit]`: one pass per regimen; the weight $w\,h^r_k$ from the plan's iterated-mean clever
    covariate (`plan.cumulative_numerator(data)` and `mechanism.cumulative(data, plan, g_bounds)`,
    or the following indicator on a plan without a policy node); positivity fields of `RegimenFit`
    filled as on the iterated-mean path.
  - The refusal constants and builders of H27 to H31.
- `hazard.py`:
  - `HazardFit` gains `nodes: tuple[HazardFit, ...] = ()`; the regimen record of a backward pass has
    `score` and `score_scale` summed over nodes, `n_iter` the total accepted steps and `trace` the
    relative score after each node walk.
  - `HazardInputs.events` documented as fractions in $[0, 1]$. `walk_loss` (`xlogy` on the events,
    `hazard.py:1866-1868`) and `_score_parts` are linear in them and read them unchanged. `_held_cells`
    (`hazard.py:1574-1611`) is not: it marks a row "with event" when `events > 0` and a cell full when
    no follower is event-free, and it takes followers by the `(n,)` observation weight. The panel uses
    a variant: followers by the `(n, T)` loss weight, a cell empty when its followers' weighted event
    fractions sum to zero, full when every follower's all-cause fraction is one. On binary events and
    the observation weight it returns the shipped cells (a unit test checks both, and the shipped call
    sites keep the shipped function). A unit test checks a fractional panel's score and loss against a
    hand computation, on plan review 3's panel, where the shipped function fails (4.4).
  - `fit_hazards`: on a design with covariates after baseline, predicts each node at the regimen
    slots: on a held design ((b1)) at the levels of $A_1$ as the shipped slots do, and from
    `slot_design` at an MTP node 1; on a multi-node design ((b2)) in the current-level mode below.
  - `refuse_hazard_design`: (b1) narrows H2 to multi-node designs, narrows H6, and checks H28, H29 and
    H30 here with the settings, before any learner, because they read the design; (b2) removes H2,
    adds H27 (with the order H22, H27 on these designs), narrows H23 and leaves H26 to (a)'s designs.
  - `pooled_hazards.py` ((b1)): the time-varying trigger of `refuse_pooled_designs` reads blocks at
    $k \ge 2$ only (2.5.8).
- `estimator.py`: `_run_hazard` and `_hazard_block` route a hazard fit with a nonempty
  `time_varying_names[k]`, $k \ge 2$, to `target_time_varying`, held designs in (b1) and multi-node
  designs in (b2) (the line
  `levels = level_plans(prepared) if hazard ...`, `estimator.py:5720`, is not used there); the mechanism
  is the iterated-mean `fit_mechanism` on the regimens' plans; `pseudo_learner` is passed; H31 in the
  replay entry (`_refit_bound`). An internal flag runs the untargeted backward pass (walks skipped,
  continuations on untargeted pseudo-outcomes) for the study's targeting-necessity family and one unit
  test; `initial_levels` of the record holds it when the flag is set and the node-1 panel's initial
  plug-in otherwise, and the docstring says which.
- Memory: each panel is `(n, t_max - k + 1, U_k, J)`, and each stacked continuation design has
  $n_k (t_{\max} - k)$ rows. No path is enumerated, so no cap; the PR smoke records the traced peak at
  $T = 10$.
- Support row G63, in two groups of sub-rows (the `G50.in_sample` pattern of `_support_rows.py`):
  `G63.held.*` in (b1), in sample and cross-fitted, `experimental` until `hazard-time-varying` passes;
  `G63.multinode.*` in (b2), `experimental` until `hazard-time-varying-multinode` passes.
- No-movement gate (3.0) over the list re-derived by the grep, adding `hazard-msm`, `hazard-mtp` and
  `hazard-multinode` once registered. The held path without covariates after baseline and the
  iterated-mean path keep their code; `test_hazard_block_pin.py` stays green.
- Size estimate: (b1) about 800 lines for the module, 150 changed in `hazard.py`, `pooled_hazards.py`
  and `estimator.py`, 800 lines of tests and law code (as built, `hazard_backward.py` is 1,475 lines);
  (b2) per "(b2) at `main` da494a02" below.

#### (b2) at `main` da494a02

Every line number cites da494a02. Nothing here changes a held design, a design without covariates
after baseline, or the iterated-mean path, so the no-movement gate (3.0) must find every registered
hazard study unmoved, `hazard-multinode` included. It starts after PR (a-report) (3.3a) has merged,
so `observed` is already filled on (a)'s fits.

- **`hazard.py`**
  - `fit_hazards` (:1241) gains `current_levels: bool = False`. When it is set, `levels` is empty and
    node $k$'s prediction designs are, for each code $a$ of node $k$'s levels
    (`data.treatment_levels[k - 1]`), `history_design(k, treatment=T_a, include_current=True)`, with
    `T_a` the observed treatment matrix whose column $k - 1$ is set to $a$ (earlier missing entries
    are filled with code 0, as `history_design` already does, `data.py:3426`), plus the fit's own
    design under `_OBSERVED_SLOT` (:1385). `hazards` keeps its shape `(n, T, L, J)`, with `L` the
    largest level count over the nodes (entries past a node's own count stay zero), and `observed`
    `(n, T, J)` is filled at every node. The fit design and the fit rows are unchanged
    (:1319-1358), so the learners fitted are the ones a (b1) fit fits; only the prediction points
    move. Keys are internal labels starting with a NUL character, as `level_label` (:1179) does.
  - `refuse_hazard_design` (:4397): the `blocks` list and the H2 block (:4471-4488) and
    `HAZARD_ROADMAP` (:181) are removed. H28 to H30 (:4489-4496) stay where they are. The call at
    :4503-4504 becomes: with `later` nonempty, a new `refuse_multinode_time_varying(data, regimens)`;
    otherwise `refuse_multinode_design(data, regimens)` (:4339) as now. The new function checks H22
    (the loop of :4362-4368, factored into a helper both call) and then H27 per regimen over nodes
    $1..T$, `is_mtp(time)` before `is_tilt(time)` on the declared regimen (`regimen.py:347`, :380; a
    regimen object without the method holds neither, as :4387-4388 already read `is_mtp`). A regimen
    with any tilt node whose treatment factor is not declared (`data.known_mechanisms` is `None`, or
    its `treatment_at(k)` is `None`, the test `_resolve_tilts` applies at `estimator.py:5126-5127`) is
    skipped whole, so `_resolve_tilts` (:5723) refuses it with `LTMLE_TILT_REFUSAL`. The
    docstring of `refuse_multinode_design` says that H23 and H26 apply to the path engine only; the
    H23 constant (:4214) keeps its message, which names paths. The docstring of
    `refuse_hazard_design` (:4407-4446) drops "on a held design" from its H28 to H30 sentence.
- **`hazard_backward.py`**
  - The H27 builder `hazard_time_varying_regimen_refusal(label, kind, time)` beside the H28 to H31
    builders (:176-268), with the 1.2 text.
  - `node_slots` (:320): a multi-node branch first, taken when `is_multinode(data)` (2.5.7). A static
    arm or a rule at node $k$: one slot with code `plan.values[:, k - 1]` (`nan` filled with 0),
    hazards `initial.hazards[rows, k - 1, code]`, `q` ones, keys the code, `n_keys` node $k$'s level
    count, observed slot 0, design `outcome_design(data, plan, k)`. A policy node
    (`plan.is_policy_node(k)`): every level, `q = plan.policy_at(k)`, hazards
    `initial.hazards[:, k - 1, :L_k]`, keys the level codes, observed slot the observed $A_k$ code (0
    where missing), designs `outcome_design(data, plan, k, arm=code)` per level, as node 1 does now
    (:391-400). The docstring names both designs.
  - `target_time_varying` (:1222) passes `current_levels=is_multinode(data)` to `fit_hazards`
    (:1298) and through `fold_hazards` (:1102, its call at :1144). Its docstring and that of
    `backward_pass` (:876) say "a held or multi-node design". Nothing else changes: `node_panel`
    (:513), `pseudo_distribution` (:635), `fit_continuation` (:682), `soft_held_cells` (:417) and
    `clever_weights` (:1181) read `NodeSlots` and the plan only.
- **`estimator.py`**
  - :5745: the `path_slots` preflight gains `and not later_covariates(prepared)`.
  - :6275: the branch becomes `if hazard and is_multinode(prepared) and not later_covariates(prepared)`
    and the `elif` (:6280) gains `and not is_multinode(prepared)`, so a multi-node design with
    covariates after baseline keeps `levels = ()`. The mechanism is then fitted on the plans alone,
    which is all `clever_weights` reads; the weight-agreement test (4.4) confirms it. `_hazard_block`
    (:5995) routes the fit to `target_time_varying` (:6076-6085) unchanged.
  - `_hazard_replay_check` (:10017) already returns H31 for any fit with covariates after baseline,
    before H25, so `truncation_curve()` refuses with H31; no change.
- **`validation/longitudinal.py`**: nothing beyond PR (a-report); the current-level mode fills
  `observed`, so the report of a (b2) fit reads the observed treatment too.
- **`_support_rows.py`**: `G63.multinode.in_sample` and `G63.multinode.cross_fitted`, appended to
  `_hazard_time_varying_rows` (:6145) after the held rows: not held, `later_covariates=True`, treatment
  `("2",) * 3`, regimens `("static", "stochastic")` (a rule has a static key, as `G62` reads it,
  :6060-6143), targeting `one_step`, `_LONG_BAND` on the in-sample row; the band registry
  (:6768-6773) adds `G63.multinode.in_sample`. Both `experimental` until the study passes. The key
  option `later_covariates` exists (`_support.py:1012-1016`).
- **Capability sweep** (`tests/unit/_capability_sweep_support.py`): `fit_hazard_time_varying_multinode()`
  beside `fit_hazard_multinode` (:1305): `make_longitudinal_survival(n=600, seed=12)` with `L2` kept
  (`time_varying=[[], ["L2"]]`, treatment `["A1", "A2"]`), regimens `a1`, `a0` and a known policy at
  both nodes, `pseudo_learner=LinearRegression()`, `targeting="one_step"`. `KINDS` (:1939-1942) gains
  `"ltmle_hazard_time_varying_multinode": _kind(fit_hazard_time_varying_multinode, *_READ, "refute")`,
  with the comment of :1937-1938 (truncation unavailable, H31). The bound and tilt rows refuse it as
  they refuse `ltmle_hazard_time_varying`, with their stated reasons, and
  `test_capability_row_sweep.py` checks that every row that runs is in the snapshot.
- **Plot matrix** (`tests/unit/test_plotting_result_matrix.py`): `FAMILIES` (:299-320) gains
  `"hazard_time_varying_multinode": sweep.fit_hazard_time_varying_multinode`, and `EXPECTED` an entry
  equal to `hazard_time_varying`'s (:510-521): forest, curve, influence, overlap, weights and
  calibration draw; balance "X103"; learners "ValueError: no nuisance model here was"; repeats
  "ValueError: this fit has one cross-fitting"; bootstrap "ValueError: this fit holds no bootstrap".
  `test_no_plot_crashes_on_a_capability_sweep_kind` (:664) then covers the kind.
- **`test_sweep_coverage.py`**: no new result class, method, engine or key-axis value, so no
  `UNSWEPT` entry. If the test reports one, that is a finding to fix, not an exemption to add.
- **`tests/unit/test_hazard_refusals.py:78`** (H2's `roadmap == "X70"` assertion) becomes a fit test.
- **Size** (rev 3.6, from (b1)'s shipped sizes). (b1) was estimated at 800 module lines and 800 lines
  of tests and law code; it shipped `hazard_backward.py` at 1,475 lines, `test_hazard_time_varying.py`
  at 1,514, the law module at 353 and about 4,200 lines of study code, ratios of about 1.8 and 2.3.
  The rev 3.5 count for (b2) (about 250 module lines: `hazard.py` 90, `hazard_backward.py` 90,
  `estimator.py` 10, support rows 50, the sweep and plot entries) becomes about 450. Tests and law code
  become 1,500 to 2,000 lines: law (M) with its two-cause and Gaussian AR(1) variants (nested
  quadrature), at least eight variant laws (held reduction, hazard without $A_{k-1}$, a held cell at
  node 3, a three-level node 2, the order-0 window, node-2 copy, one-hot policy, no dropout) and about
  twenty-five tests. Study code becomes 2,500 to 3,500 lines (runner, properties, pilot, law, design
  test, built on (b1)'s files). That is the size of (a) and of (b1), each one PR, so the method stays
  one PR. The docs of section 6 come on top.

### 3.5 Support-row ids and shared files

Fix-8 reserved T52-T54, C12 and G55-G57; X91 part G picks its own above G51. X70 takes **G60 to G63**
(G60 (d), G61 (c), G62 (a), G63 (b)), told to the X91 thread when PR (d) opens. Shared files
(`_support_rows.py`, `docs/references.md`, `scope-and-refusals.md`, `longitudinal-tmle.md`,
`docs/user-guide/survival.md`, `docs/roadmap.md`, the prose ledger) get X70's text in its own
section or table rows, never at a spot another open PR appends to.

(b2) adds no new id: its rows are `G63.multinode.in_sample` and `G63.multinode.cross_fitted`, after
`G63.held.*` in `_hazard_time_varying_rows` (`_support_rows.py:6145` at da494a02), and its band entry
goes beside the held ones (:6768-6773).

## 4. Tests

Unit tests in new files `tests/unit/test_hazard_msm.py`, `test_hazard_mtp.py`,
`test_hazard_multinode.py` (and `test_hazard_time_varying.py` in (b)). Exact-law witnesses fit a
finite-support law passed as weighted data (every support point once, weight = its probability), so
an estimate that is right equals the truth to floating tolerance.

### 4.1 (d)

The shipped wrong-hazard witnesses use `abs=1e-8` at `tol=1e-10`
(`tests/unit/test_hazard_survival_law.py:206`, 336); the witnesses below use the same pairing.

- **Law-as-data witness.** Held binary $A$, binary $V = W_1$, $T = 4$, one cause; logit MSM
  $m = \operatorname{expit}(\beta_0 + \beta_1 a + \beta_2 t + \beta_3 aV)$, deliberately misspecified
  (the true curve is not in the model). Correct mechanism, a wrong hazard learner (additive logistic in
  $(k, a, W)$ with no $a \times W$ term, on a law whose hazard has one; a learner with no $W$ would give
  a plug-in $\beta_3$ of exactly zero under static regimens and uniform $h$): the targeted
  $\hat\beta$ equals the exact projection, computed by enumerating the law, within `1e-8`.
- **Mutation: cell targets with a modifier.** The walk targets the cells instead of the coefficient
  scores. On the same law the coefficient score stays above `1e-4` and $\hat\beta_3$ misses the
  projection by more than `1e-3`. On a $V$-free model (drop $aV$) the two agree within `1e-8`, the
  control that shows the mutation fails for the modifier and not for another reason.
- **Influence curve, saturated.** With the saturated hazard on law-as-data the initial score is zero
  and the walk does not move (the setting of `test_hazard_survival_law.py:1-9`). There the curve's SD
  equals the exact EIF SD of $\beta$ within `1e-10`, and the mutation without $M^{-1}$ differs by more
  than 10%.
- **Saturated equivalence.** Same saturated setting, a design saturated in regimen × horizon: the
  coefficients reproduce the per-cell estimates within `1e-10`.
- **Weights.** A weighted law-as-data fit with non-uniform observation weights gives the exact
  projection of the tilted law; the mutation that drops $w$ from the bracket of $D^*_\beta$ moves the
  SE by more than 1%.
- **Convergence plumbing.** A walk forced to stop short (`max_steps=1` through the private walk
  argument) makes `MSMRegimenFit.converged` false.
- **Refusals.** H5 narrowed, H14. The H5 test also follows its alternative: `msm=` with an MTP regimen
  and `isotonic=False`, `survival_model='iterated_mean'`, fits.

### 4.2 (c)

- **Law-as-data witness, categorical.** Three-level ordinal $A$, policy "one level up, top stays",
  dose-dependent dropout, correct mechanism, wrong hazard: the estimate equals the exact
  $E F(t \mid d(A, W), W)$ within `1e-8`, for a deterministic policy and for a randomizer with two
  branches.
- **Mutation: drop the ratio** ($\omega = w/\overline{gc}$ without the numerator) gives a bias above
  `1e-3`; **drop $1/G$** gives a bias above `1e-3`. Each control is zero-bias (within `1e-8`) on a law
  where the dropped factor is one (a policy that is the identity on the support for the ratio; no
  dropout for $1/G$).
- **Witness, vector with a dose.** A two-component treatment (a binary arm and a dose) under a
  `JointPolicy` that shifts the dose, wrong hazard. If the container accepts the dose on a finite
  support as weighted law-as-data, the estimate equals the exact truth within `1e-8`; otherwise the
  witness is statistical, on $n = 20{,}000$ draws within 4 SE of the quadrature truth. **Mutation:**
  shifted slots predicted at the observed components (the shipped `history_design` path) miss by more
  than `1e-3` (exact form) or 6 SE (statistical form). Control: the identity joint policy, where the
  two agree.
- **Continuous witness.** A Gaussian-location dose with a known density passed as a fixed density
  learner, additive shift $\delta$, a wrong hazard learner (no $W$ term): on $n = 20{,}000$ draws the
  targeted estimate lies within 4 SE of the quadrature truth and the weighted score is solved to
  `tol`. The drop-ratio mutation misses the truth by more than 6 SE on the same draws; a classifier
  fitted with the shift sign reversed misses by more than 6 SE as well (the route-specific mutation).
- **Weight agreement.** $\omega$ equals the iterated-mean fit's clever-covariate weight for the same
  plan, at a categorical node, at a continuous node on each ratio route (density and classifier), and
  at a mixed node. This ties the classifier ratio to the validated iterated-mean route.
- **Held cells at a dose.** On the continuous law with a node that has no event of one cause, every
  slot copy at that node is held, the walk converges, and the estimate is within 4 SE of the truth.
- **Held cells.** A categorical MTP law with an empty level cell at one node: every slot copy of that
  level is held at zero; the copies stay bit-equal after the walk.
- **Monotone curve.** Each MTP walk's curve is non-decreasing in floating point
  (`tests/unit/test_survival_monotone.py` pattern).
- **Refusals.** H16, H19, H20, H24, H25; the H7 and H11 tests turn into fit tests, and
  `tests/unit/test_longitudinal_mixed_node.py:466` changes with H11.

### 4.3 (a)

The base law: binary $A$ at three nodes depending on $(W, A_{k-1})$, dropout on $(W, \bar A_k)$, events
from node 1, hazard on $(W, A_k, A_{k-1})$. Regimens: always, never, a rule $d(W)$, a known policy with
$q(1 \mid a_{k-1}, W)$ depending on the previous arm, and a one-hot policy "stay on the previous arm"
(which `_resolve_plan` would collapse at the observed arms).

- **Law-as-data witness.** Correct mechanism, wrong hazard (no $A_{k-1}$ term): every estimate equals
  the enumerated truth within `1e-8`.
- **Mutation: slots from `Plan.values`.** Building the slots from `Plan.values` (zero-filled off the
  risk set, collapsed policy) misses the truth by more than `1e-3` for always and for "stay".
- **Mutation: copies updated apart.** Each slot updated by its own term only (no prefix sum): copies
  of one prefix diverge (asserted), and the reported estimate differs by more than `1e-6` from the
  plug-in recomputed from one copy per prefix. No miss against the truth is asserted: path by path
  the copies can each solve their own score.
- **Mutation: double-counted slot mass.** Regimen $r$ carries nonzero $q$ on another regimen's
  duplicate of a path it also owns, so that path's mass counts twice: $r$'s estimate misses by more
  than `1e-3`.
- **Mutation: node-1 weight only.** $\overline{gc}_k$ replaced by $g_1 c_1 \cdots c_k$: bias above
  `1e-3`. Control: a law whose later treatment copies the previous arm, so every dropped factor is one
  along the always and never paths; there the mutation agrees within `1e-8`.
- **Mutation: observed residual at a non-matching slot.** A unit that deviated contributes its
  residual: bias above `1e-3`.
- **Held cells by prefix.** A law with an empty prefix cell shared by a rule slot and a static slot:
  both copies are held, stay bit-equal, and the estimates equal the truth.
- **Held reduction.** A multi-node design whose treatment never changes after node 1, declared
  multi-node, gives the held fit's estimates within `1e-10`.
- **MSM on multi-node regimens.** `msm=` over the four static paths of two nodes with a cumulative-dose
  term and a modifier: exact projection within `1e-8`; the cell-target mutation of 4.1 misses.
- **Cap.** H17 fires before any learner at the predicted peak; the prediction test recomputes it.
- **Refusals.** H15, H18, H21, H22 (both orders), H23, H26; H1's test turns into a fit test.

### 4.4 (b1) and (b2)

New `tests/unit/test_hazard_time_varying.py` and a law module
`tests/discrete_law_hazard_time_varying.py`, whose truths and exact EIFs are sums over the support
(paths of $W$, $\bar L$, $\bar A$, $\bar C$, $\bar Y$) and share nothing with the estimator. Two base laws: (H)
held binary $A$, $T = 4$, $W = (W_1, W_2)$ finite, binary $L_k$ ($k \ge 2$) from $(W_1, A, L_{k-1})$,
dropout from $(A, W, L_k)$, hazard from $(k, A, W, L_k)$, one cause and a two-cause variant (the
structure of `make_point_survival`, `survival_point.py:14-16`); (M) binary $A_k$ at three nodes from
$(W, L_k, A_{k-1})$ (node 1 from $W$), binary $L_k \in \{-1, +1\}$ at $k \ge 2$ from
$(W, A_{k-1}, L_{k-1})$, dropout from $(W, A_k, L_k)$, hazard from $(k, W, A_{k-1}, A_k, L_k)$ (rev 3.6:
the treatment prefix enters, plan review 4, finding 3), with regimens always, never, the rule "treat
when $L_k = +1$" (node 1: when $W_1 = 1$) and a known policy
$q_k(1 \mid L_k, A_{k-1}) = 0.2 + 0.4\,[L_k = +1] + 0.2\,A_{k-1}$ at $k \ge 2$ (node 1:
$0.3 + 0.4\,[W_1 = 1]$), and a two-cause variant. (b1) adds the law module with (H) and the tests on (H); (b2) adds (M)
and repeats on it every test marked "both". Witnesses use `abs=1e-8` at `tol=1e-10`, as 4.1.

**The detection case.** On law-as-data with a correct mechanism, a score error is visible only if the
walk moves, and a cell-saturated learner has a zero score for every clever covariate and weight that
is constant on its cells. So every mutation below is detected under **wrong hazard and wrong
continuation, both without $L_k$** (logistic in $(k, A_k, W)$ and cell means over $(W, A_k, s)$),
**with the correct mechanism**, on a law whose dropout depends on $L_k$ ((H) and (M) both do). It must
miss the enumerated truth by more than `1e-3` at the largest horizon unless stated. Each mutation is
the defect a coding error would make, applied to **both the score and the direction**. For a term of
the panel, the panel omits it, so the walk solves only what is left and the estimate misses by the
omitted score. For a weight, an at-risk value, a soft event or a clever covariate, the panel's
`HazardInputs` carries the wrong value, which `walk_curve` reads into both. A mask of the direction
alone is not a defect: any walk that solves the full node score is exact on law-as-data with a correct
mechanism (plan review 3, finding 1). It is not tested. Each mutation keeps a control where its term
vanishes.

- **Regrouping identity** ((b1)). On a 200-row panel with random hazards, continuations and mechanism,
  the regrouped $D$ of 2.5.2 equals the iterated-mean $D$ at $\bar Q_k = \lambda_j + (1 - \sum\lambda) M_k$
  row by row within `1e-12`.
- **Soft-hazard identity** ((b1)). For random sub-distributions and hazards, the panel score of 2.5.3
  equals $\sum_{s \le t} p(s, j) - F^\nu_j(t)$ within `1e-10` (the tail divides by $S^\nu$; a scratch check
  of 200 random cases at two causes and five nodes agreed to about `2e-12`), at one and two causes.
- **Held-cell variant** ((b1)). Plan review 3's soft panel ($n = 300$, four sub-nodes, two slots, two
  causes, built as the 2.5.4 table says; `x70b-review/panel.py`): the shipped `_held_cells` marks 6
  cells full that are not full, and the variant marks none. With the variant's cells the shipped
  `scores` equal the hand EIF bracket within `1e-12` and the walk loss stays finite. On binary events
  and the observation weight the variant returns the shipped cells.
- **Panel rows** ((b1)). A node-2 panel holds the rows `at_risk(2)` only. The record's scale equals
  the shipped scale formula over all $n$ rows within `1e-12` after the $n_k/n$ rescaling, and
  `observed` on a zero-weight row changes no score.
- **Law-as-data witnesses** (both). Correct mechanism, wrong hazard and wrong continuation (both
  without $L_k$): every estimate equals the enumerated truth, every horizon, cause and regimen. (b1)
  runs (H) at one and two causes, a three-arm variant with a "one level up" MTP at node 1, and an odds
  tilt of a declared mechanism at node 1 (read as a known policy by `_resolve_tilts`). (b2) runs (M).
- **Influence curve** (both). Saturated hazard and continuation learners on law-as-data: the walks do
  not move, the curve equals the iterated-mean fit's curve row by row within `1e-10`, and its SD equals
  the exact EIF SD within `1e-10`. Mutation: `BackwardFit` assembles the curve from sub-node 0 of each
  panel only (no covariate term); its SD misses the exact EIF SD by more than 1%. Control: a variant in
  which $L_{k+1}$ moves no later hazard, directly or through a later $L$, and no later treatment
  (dropout may still read it), under static arms. Then $Q_{k+1}(H_{k+1}) = M_k$ under saturated
  learners, the covariate term is zero row by row, and the mutated and full curves agree within
  `1e-10`.
- **Mutation: no continuation term** (both). Sub-nodes $\ge 1$ are dropped from the panel, so neither
  the score nor the direction carries the covariate term; $\kappa$ and the plug-in still read the
  continuation. Detection case as above. Control: a continuation learner saturated in the node design,
  with the hazard still wrong. The loss weight $h^r_k$ is a function of $(H_k, A_k)$ and constant on each
  cell, so the covariate score is exactly zero and the mutation agrees within `1e-8`.
- **Mutation: no hazard term** (both). Sub-node 0 is dropped from the panel. Detection case as above;
  the $t = k$ target has no continuation sub-node, so it is left with no term at all. Control: a
  saturated hazard learner, with the continuation still wrong; agrees within `1e-8`.
- **Mutation: weight without its own node's retention** (both). The loss weight and inverse of
  sub-nodes $\ge 1$ at node $k$ use $h^r_k c_k$, as if $L_{k+1}$ preceded $C_k$. The detection case needs
  dropout that depends on $L_k$, the variable the wrong continuation omits, so that $c_k$ is not
  constant on that learner's cells. Control: the same law without dropout, where every $c_k$ is one;
  agrees within `1e-8`.
- **Mutation: stale pseudo-outcome** (both). The soft events of node $k$ are built from node $k + 1$'s
  initial curve, not its targeted one. Detection case as above. Control: saturated hazard and
  continuation learners, where no walk moves and the initial curve is the targeted one; agrees within
  `1e-8`.
- **Mutation: hard at-risk** (both). $\rho(s)$ is replaced by one in `at_risk`, `inverse` and
  `loss_weight` at every later sub-node, with the events left as $p(s, l)$. Detection case as above.
  Control: a variant whose events happen at the last node only, where $\rho \equiv 1$ at every sub-node
  read; agrees within `1e-8`.
- **Mutation: continuation $\kappa$ without its tail** (both). $1\{l = j\}$ alone at sub-nodes $\ge 1$.
  Detection case as above, at $t = 4$ on (H) and $t = 3$ on (M). Control: a fit reporting $t = 2$ only,
  where node 1's one continuation sub-node is $s = t$ and its tail $(F^\nu_j(t) - F^\nu_j(s))/S^\nu(s)$ is
  zero; agrees within `1e-8`.
- **Mutation: observed slot at a policy node** (both). The pseudo-outcome and the node-1 plug-in read
  the observed level, not the policy mixture. Detection case as above, for a known policy: at node 1 of
  (H) with $q(1 \mid W)$ in (b1), at every node of (M) in (b2). Control: a known policy one-hot at
  $d(H_k)$, declared as a policy, on a variant where $A_k = d(H_k)$ at that node (positivity holds along
  that regimen and every unit follows). The observed level is then the policy's slot for every unit,
  and the mutation agrees within `1e-8`. The test asserts that the node is a policy node of the
  resolved plan, so the mutated code runs. If the resolver collapses a one-hot policy into a rule, the
  control is renamed a no-touch check and says so.
- **Coherent curve** ((b1)). On a statistical draw of (H) with two causes and a flat stretch (one
  node's hazard scaled near zero, as the shipped W1 witness, `longitudinal-tmle.md`, "Monotonicity"),
  each one-step curve is non-decreasing in floating point and each unit's incidences plus the all-cause
  survival from the same hazards sum to one within `1e-12`. On the same draw the iterated-mean curve
  without isotonic decreases by more than `1e-6`, so the property is not vacuous
  (`test_survival_monotone.py` pattern; the draw is fixed in the test).
- **Weight agreement** (both). $w\,h^r_k$ equals the iterated-mean fit's clever-covariate weight of the
  same plan at every node: static, rule, policy, an odds tilt of a declared mechanism at node 1, and an
  MTP at node 1 on each ratio route ((b1)); static, rule and policy at every node ((b2)).
- **Held cells** ((b1)). A law where cause 2 cannot occur after node 2: the continuation cells of cause
  2 are held at zero, the walks converge, and the estimates equal the truth.
- **$L_1$ alone.** (b1): a held design whose only block is $L_1$ gives the fit with $L_1$ declared
  baseline within `1e-12` (bit equality expected; the column order is the same), on the hazard engine
  and with `hazard_pooling="pooled"`. `SurvivalCTMLE`, `SurvivalDRTMLE` and `Separable` still refuse it
  (the stated asymmetry). (b2): the same comparison on a multi-node design of (M)'s shape with $L_1$
  only, which runs part (a)'s path engine (`targeting="iterative"`, as (a)'s gated claim), with static
  arms, a rule reading $L_1$ and a policy reading $L_1$, within `1e-12`. It also asserts that H23 and
  H26 still refuse such a design (they belong to the path engine), and that a block at node 2 added to
  it routes to the backward pass.
- **Continuous $L_k$.** (b1): law (H) with $L_k$ Gaussian AR(1) given $(W_1, A, L_{k-1})$, $T = 3$, static
  arms always and never. (b2): law (M) with $L_k$ Gaussian AR(1) given $(W, A_{k-1}, L_{k-1})$, $T = 3$,
  always, never and the smooth known policy $q(1 \mid L_k) = \operatorname{expit}(-0.5 + L_k)$. No
  threshold rule: it makes the integrand discontinuous, and nested Gauss-Hermite would not reach
  `1e-10`. Truth by nested Gauss-Hermite quadrature, converged to `1e-10` (the test checks that going
  from 40 to 60 nodes per dimension moves it by less). The mechanism is logistic in its parents and
  fitted by logistic regression, so it is correct. The hazard learner is logistic in $(k, A_k, W)$
  without $L_k$, and the continuation learner is `LinearRegression` on the node design with the
  later-node indicators, clipped into $[0, 1]$. Both are wrong, which is the point: with the correct
  mechanism the remainder of 2.5.9 is zero, so the test exercises the mechanism side of double
  robustness with a continuous $L$. On $n = 20{,}000$ draws each estimate lies within 4 SE of the
  truth and every node score is at `tol`.
- **Markov order** (both). On a variant whose nuisances read the order-0 window, `markov_order=0` with
  the correct mechanism returns the truth within `1e-8`.
- **Node bounds** ((b1)). Bounds containing the true node hazards on law-as-data: the truth within
  `1e-8`; the continuation sub-nodes stay unbounded (asserted on the panel).
- **Cross-fitting** (both). Five folds on $n = 20{,}000$ draws: within 4 SE of the truth, and the
  pooled pass solves every node score to `tol`.
- **Convergence plumbing** ((b1)). A node walk forced to one step makes `converged` false and warns.
- **Refusals.** (b1): H28, H29, H30, H31 and H6 narrowed; the pooled trigger narrowed; the time-varying
  refusals of `Separable`, `SurvivalCTMLE` and `SurvivalDRTMLE` still fire with the hazard route open,
  with $L_1$ alone included; H2 fires on a multi-node design with any block, and its held-design test
  turns into a fit test. (b2): H27 (an MTP and an odds tilt, each at node 1 and at node 2 of (M), the tilt
  with a declared treatment factor at every node, the learners raising if fitted); a tilt of an
  estimated mechanism at node 2, alone and in a regimen that also holds an MTP at node 3, meets
  `LTMLE_TILT_REFUSAL` and not H27 (type and message pinned); the order H28
  before H22 (an iterative fit with a continuous node 2) and H22 before H27 (a continuous node 2 with
  an MTP at node 1); H23 narrowed (`markov_order=` still refused on a multi-node design without
  covariates after baseline); H26 still raised on (a)'s designs and not on (M); H2's remaining test
  (`test_hazard_refusals.py:78`) turns into a fit test.

**(b2) additions at da494a02.** Rev 3.5 and rev 3.6 add these to the "both" tests on (M). Each "both" test
reuses the detection cases (b1) implemented (rev 3.3: a hazard that reads $L_k$ but is misspecified,
a continuation without $L_k$ and the correct mechanism; the $\kappa$ tail at `horizons=[t_max]`). The
law-as-data witnesses also run the two-cause variant of (M), since the study has one cause. A defect
in the initial slot values, unlike a defect of the panel, is invisible under a correct mechanism,
because the walk repairs any initial fit that is a function of $(H_k, a)$. So the mutations of the
slot values below are detected on the other side of double robustness: correct (saturated) hazard
and continuation learners with a mechanism that omits $L_k$.

- **Held reduction.** Data of (M)'s shape in which every unit's treatment after node 1 copies
  $A_1$, fitted as a multi-node design and as the held design of the same data under always and
  never, with `CellMeans` for the hazard, the continuation and the mechanism (so every later
  treatment factor is exactly one, and the repeated treatment columns of the multi-node hazard design
  cannot change a prediction): every estimate and curve agrees within `1e-10`. This is the control of the next mutation.
- **Mutation: held slot at $k \ge 2$.** At $k \ge 2$ the whole held branch runs in place of the
  multi-node one: for a static arm or a rule its one slot is the observed $A_1$ code, and at a policy
  node it gives one slot with $q = 1$ at the observed $A_1$ code, not every level. Under the rule and
  the policy, where a follower's $A_k$ differs from $A_1$, on saturated hazard and continuation with
  the mechanism omitting $L_k$, the estimate misses the truth. The test computes the mutated miss on
  (M) once and asserts it above the named floor `MISSED = 1e-3` (in review 4's prototype, whose hazard
  read $A_{k-1}$ weakly, the rule missed by 9.8e-4 at $t = 3$, so the (M) coefficients are checked
  against the floor when the test is written, as (b1)'s detection cases were sized). Control: the held
  reduction above, where the mutation agrees within `1e-8`.
- **Current-level predictions.** `initial.hazards[:, k - 1, a]` equals the learner's prediction at a
  hand-built design (the observed $\bar A_{k-1}$, $A_k = a$) within `1e-12`, and `initial.observed`
  equals the prediction at the fit design. Mutation: predictions at the level plan (every node set to
  $a$, the shipped `history_design(time, treatment=plan.values)`), on (M), whose hazard reads
  $A_{k-1}$, under the rule and the policy, with correct hazard and continuation and the mechanism omitting $L_k$:
  misses by more than `1e-3`. Control: the same mutation on a variant of (M) whose hazard does not
  read $A_{k-1}$, with a learner that drops it, agrees within `1e-8`.
- **Mutation: policy at a counterfactual prefix.** At $k \ge 2$ the policy is evaluated with the
  earlier treatments set to the regimen's level path (the natural slip when porting from (a)'s
  `counterfactual_policy_density`), not at the observed history. On (M), whose policy reads
  $A_{k-1}$, with correct hazard and continuation and the mechanism omitting $L_k$: misses by more
  than `1e-3`. Control: a variant whose policy reads $L_k$ alone agrees within `1e-8`.
- **Weight agreement** at every node for static, rule and policy (listed above) also covers the
  mechanism fitted without `levels`.
- **Unequal level counts.** A law-as-data variant of (M) with a three-level node 2 (nodes 1 and 3
  binary) and a known policy over its three levels: every estimate equals the truth from the law
  module, under the detection-case learners. The panel at node 2 has `n_keys == 3` and a held cell on
  the third level (a law where the event cannot occur at node 2 under level 2) is marked held.
  Mutation: `n_keys` from node 1 (the held branch's `len(data.treatment_levels[0])`,
  `hazard_backward.py:355`); `soft_held_cells` matches keys against `arange(n_cells)` (:457-459), so the
  third level's held cell is dropped and the panel assertion fails.
- **Held cell keyed by $A_k$.** A variant in which the event cannot occur at node 3 when $A_3 = 1$:
  the node-3 cell of level 1 is held at zero on the panel, the walks converge and every estimate equals
  the truth. Mutation: keys taken from the observed $A_1$ code; the panel assertion that the cell is
  held fails.
- **Markov window.** (M)'s nuisances read the order-0 window (hazard in $(k, W, A_{k-1}, A_k, L_k)$,
  treatment in $(W, A_{k-1}, L_k)$, policy in $(L_k, A_{k-1})$). `markov_order=0` with saturated
  windowed hazard and continuation learners and a mechanism omitting $L_k$ returns the truth within
  `1e-8`, and with the correct mechanism and the detection-case learners too. Mutation: the windows
  start their arms at `window_start` (dropping $A_{k-1}$), on the first configuration: misses by more
  than `1e-3`. Control: the variant whose hazard does not read $A_{k-1}$ (and whose policy reads $L_k$
  alone) agrees within `1e-8`.
- **Declared factors** (H26 not applied, rev 3.5 note, item 4). (M) with
  `treatment_probabilities=` the true $g_k$ at every node and `censoring_probabilities=` the true
  retention, detection-case learners: the truth within `1e-8`. Mutation: the declared node-2 treatment
  factor read as one in the cumulative: misses by more than `1e-3`. Control: a variant whose node-2
  treatment copies $A_1$ under static arms, where that factor is one on every follower; agrees within
  `1e-8`.
- **Nuisance report, (b2) case.** PR (a-report)'s test (3.3a) gains a (b2) fit: `nuisance_models()`
  reports each node's hazard log loss equal to a hand computation at the observed history within
  `1e-12`, read from the current-level mode's `observed`.
- **Coverage.** The sweep kind and the plot family of 3.4 ("(b2) at `main` da494a02"); the existing
  sweep and plot tests run them.

## 5. Studies

One registered study per part, gated (not `reporting`), declared before its first run, with the
families of `point-survival-hazard` (`tests/studies/point_survival_hazard_properties.py:1-36`):
interval calibration with the shrunken-SE and noise controls, double robustness (four nuisance
configurations), targeting necessity, root-n and efficiency ladder, power, and simultaneous coverage.
Truths and efficiency bounds are exact sums on finite laws, or quadrature to `1e-10` on the Gaussian
dose law of (c), computed by code that shares nothing with the estimator
(`point_survival_common.py:1-20` pattern). Correct learners are parametric and correctly specified;
the correct hazard learner is additive-logistic and not saturated, so targeting moves the fit.

**Wrong hazard learners**, one per part, each with its exact-law plug-in bias computed in the design
test and required to be at least 3 efficiency SDs at the primary n, so targeting necessity and the
both-wrong DR cell have something to show: (d) an additive logistic hazard in $(k, a, W_1)$ with no
$a \times W_1$ and no $W_2$ term, on a law whose true hazard has both (the design test computes the
bias of its plug-in $\beta$ coefficient by coefficient, and requires the plug-in $\beta_{aV}$ to have a
nonzero exact-law limit and a positive variance over the pilot draws; a learner with no $W$ gives
$\beta_{aV} = 0$ in every sample); (c) a logistic hazard in $(k, a)$
with no $W$; (a) a logistic hazard in $(k, A_k)$ with no $A_{k-1}$ and no $W$. The intercept-only
learner of `point_survival_hazard_properties.py:30-34`, whose plug-in contrast is zero in every
sample, is not used.

**Where the per-horizon and the hazard fits differ** (the roadmap's acceptance). Each study adds a
`reporting` cell that fits the same draws with `survival_model="iterated_mean"` (without isotonic in
`hazard-msm`, where msm= with isotonic stays refused; with and without `isotonic=True` elsewhere) and
records, at the primary n: the share of replicates whose iterated-mean curve decreases somewhere, and
the SD of the paired difference between the two fits over the efficiency SD. A pilot module
(`tests/studies/<study>_pilot.py`) computes both on 200 draws and commits its output; the design test
reads that artifact (`tests/unit/test_eliminated_competing_events_design.py:200-212` pattern). It
requires the non-monotone share of the cells without isotonic to be at least 0.10, with its binomial
interval at 200 draws stated, and the paired-difference ratio to be at least 0.05; the declaration
states the pilot values.

Replication counts below are provisional. Each design test computes the calibration pass
probability from the SE-ratio rule (at least 0.90 per cell, arm-pooled family-wise 0.95, smallest
multiple of 400), the exact-law power of each power cell and of each control, and the declaration
fixes them. Nothing is copied from a sibling. CPU budgets are rough (to be timed in the smoke).

| study | law | primary cells | provisional R and n | rough budget |
| --- | --- | --- | --- | --- |
| `hazard-msm` (d) | held binary $A$, $W = (W_1, W_2)$ finite, $V = W_1$, $T = 5$, one cause; and a competing-risk variant at $T = 4$ | the coefficients of a logit MSM with an $a \times V$ term and a linear horizon trend; an identity-link cell | calibration 4,000 at n = 2,000; DR 1,200 per configuration; ladder 800 at 1,000/2,000/8,000 | about 15 core-hours |
| `hazard-mtp` (c) | (i) the `dose` scenario of `point_survival_common` (dose on 0..5) with "one level up"; (ii) a finite-$W$ Gaussian-dose law, additive shift, both ratio routes; (iii) cross-fitted (ii); (iv) a binary arm × dose vector under a `JointPolicy` shifting the dose | the survival difference at the last node and the curve | calibration 4,000 per law at n = 2,000; DR 1,200; ladder 800 | about 35 core-hours |
| `hazard-multinode` (a) | the base law of 4.3 at three nodes, and a five-node variant for the enumerated policy | always vs never, the rule, the policy and "stay", at each horizon; an MSM cell over the static paths with a cumulative-dose term and a modifier | calibration 4,000 at n = 2,000; DR 1,200; ladder 800 | about 30 core-hours |
| `hazard-time-varying` (b1) | (i) held binary $A$ with binary Markov $L_k$ and dropout informative in $L_k$, $T = 5$, one cause, and a two-cause variant at $T = 4$; (iv) a three-arm (i) with a "one level up" MTP at node 1 | always vs never at the last node and the curve; on (iv) the MTP | calibration 4,000 per law at n = 2,000; DR 1,200 per configuration and ladder 800 at 1,000/2,000/8,000 on the one-cause (i) | about 30 core-hours (derived below) |
| `hazard-time-varying-multinode` (b2; rev 3.6) | law (M) of 4.4 at three nodes, one cause, hazard and policy reading $A_{k-1}$: fit labels `multinode` (in sample) and `crossfit` (five folds) | always, the rule and the policy against never at the last node; always's risk; the band over 21 estimates | primary 2,400 at n = 2,000; calibration 4,000 over six arms; DR 1,200 per configuration (eleven arms); ladder 800 at 1,000/2,000/8,000 (provisional, each from its pilot rule) | about 42 core-hours, 60 with a 1.5× margin (derived below) |

**`hazard-time-varying` (b1) and `hazard-time-varying-multinode` (b2).** Two studies, not one study
with gated cells: each PR declares, runs, registers and gates its own study, so (b1) merges on its own
evidence and (b2)'s declaration is not a re-declaration of a registered study. They share the law
module, the learners and the reporting cell's code. Law (i) takes the structure of
`make_point_survival` (`survival_point.py:9-20`: logistic hazard in $(k, A, W, L_k)$, binary $L_k$ from
$(W_1, A, L_{k-1})$). Its dropout is linear on the probability scale, which rev 2.6 found unusable for
(c); the design test checks each declared correct learner is correctly specified and each wrong learner
meets the 3-SD rule, and if either fails the study uses its own law of the same structure. **Expect
the fallback** (plan review 3, finding 12). On law (i) the "mechanism wrong" arm changes only $c$, since
the treatment is baseline, and the shipped dropout is at most 0.12, so the both-wrong cell's TMLE bias
$\sum_k E[(\hat h_k - h_{0,k})(\tilde Q_k - \hat Q_k)]$ may fall below its margin. The study's own law
therefore draws dropout logistic in $(A, W, L_k)$, with an $L_k$ coefficient that the design test sets
so the both-wrong bias meets the declared margin at the computed power. Correct learners: the hazard is
logistic in $(k, A_k, W, L_k)$, not saturated; the continuation is the cell mean over
$(W, A_k, L_k, s)$, with $s$ entering as indicators (2.5.8), which is the true conditional future on these Markov laws under regimens reading the
current $L_k$ only. The weight $h^r_k$ varies within those cells through the earlier factors, so
targeting moves the fit; the pilot reports the mean walk move. Wrong learners: hazard and continuation
without $L_k$ (logistic in $(k, A_k, W)$ and cell means over $(W, A_k, s)$), with the exact-law plug-in
bias computed by the design test, at least 3 efficiency SDs at the primary n. The DR family's "outcome
wrong" arm makes both wrong, its "mechanism wrong" arm drops $L_k$ from $g$ and $c$. The targeting-necessity
family reads the untargeted backward plug-in (3.4). Families as above; the `iterated_mean_difference`
reporting cell fits the same draws with `survival_model="iterated_mean"` (isotonic off and on) and
reports the paired-difference ratio and the non-monotone share with no floor (as rev 2.6); on the
two-cause law it also reports, per fit, the largest $\sum_j F_j(t)$ minus one over the horizons. Law
(iv)'s MTP cell is a calibration cell only. (b2)'s declared design follows; its reporting cell is
read as (b1)'s is, and (b2) does not wait on (b1)'s reading.

**`hazard-time-varying-multinode` (b2), declared design (rev 3.5).** This replaces rev 3.4's one
sentence ("the same families on (ii), with (iii) as calibration cells"). The study is gated, decided
now, before any run. Its files follow `hazard-time-varying` at da494a02:
`tests/studies/canonical_hazard_time_varying_multinode.py` (runner and record),
`hazard_time_varying_multinode_properties.py`, `hazard_time_varying_multinode_pilot.py`,
`hazard_time_varying_multinode_law.py`, `tests/canonical/hazard_time_varying_multinode/regenerate.py`
(the red-cell readings), the design test `tests/unit/test_hazard_time_varying_multinode_study_design.py`
and the page `docs/technical-reference/method-evidence/hazard-time-varying-multinode.md`. Every gated
cell reads the one-step hazard TMLE. The `iterated_mean_difference` cells fit the in-package
iterated-mean TMLE and only report; no non-TMLE method enters (`guide/decisions.md`, 2026-11-14).

- *Law (M).* $W = (W_1, W_2)$ on the strata of `hazard_time_varying_law.STRATA`; $T = 3$; binary
  $A_k$, logistic in $(W_1, W_2)$ at node 1 and in $(W_1, A_{k-1}, L_k)$ after; $L_k \in \{-1, +1\}$ at
  $k = 2, 3$, logistic in $(W_1, A_{k-1}, L_{k-1})$ (the `Covariate` form of the (b1) law module);
  retention logistic in $(W_1, W_2, A_k, L_k)$; one cause, its hazard logistic in
  $(k, W_1, W_2, A_{k-1}, A_k, L_k)$ (rev 3.6: the prefix term lets a slot defect show, plan review 4,
  finding 3). The design test fixes the coefficients before the pilots so that every
  $g_k$ lies in $[0.15, 0.85]$, `g_bounds` never binds on the exact sample, each regimen keeps
  follower mass at least 0.05 at node 3, and each witness below meets its floor. Truths and efficiency
  bounds are exact sums over the support, by a backward recursion in the law module and an
  independent forward sum in the design test (`abs=1e-14`, as (b1)'s
  `test_the_backward_truth_is_the_forward_sum`).
- *Regimens and estimates.* Always, never, the rule (treat when $W_1 = 1$ at node 1 and when
  $L_k = +1$ after) and the known policy $q_1(1 \mid W_1) = 0.3 + 0.4\,[W_1 = 1]$ at node 1 and
  $q_k(1 \mid L_k, A_{k-1}) = 0.05 + 0.3\,[L_k = +1] + 0.6\,A_{k-1}$ after (rev 3.6: it reads the
  earlier treatment; rev 3.7: from $0.2 + 0.4\,[L_k = +1] + 0.2\,A_{k-1}$, so the policy's prefix
  and held slot reach 1 SE, implementation review b2, task 3). The static arms and the rule are
  unchanged; the policy truth at $t = 3$ is -0.3370 and its bound 0.597. 21 estimates: each regimen's risk at each horizon (12) and each of always, the
  rule and the policy against never at each horizon (9).
- *Fit labels.* `multinode` (in sample, the primary scenario) and `crossfit` (five folds, calibration
  only, as (b1)'s `crossfit`). One cause; the two-cause variant is a unit test (4.4; decided
  2026-11-14).
- *Learners.* Correct: the hazard logistic in $(W_1, W_2, L_k, A_{k-1}, A_k)$ at each node (a
  learner that drops the earlier $L$ columns and every arm before $A_{k-1}$, extending (b1)'s `LastL`;
  still not saturated); the continuation the weighted cell mean over every column `outcome_design`
  holds at node $k$ ($W_1, W_2, L_k$, and at a policy node the arm blocks of the current and every
  earlier policy node, `sequential.py:2842-2845`) and the later-node indicators. Given
  $(W, L_k, A_k)$ the future on this Markov law does not depend on the earlier arms, and $A_k$ is fixed
  or a function of $L_k$ under a static arm or the rule, so the cell mean is the true conditional
  future whether or not it keeps the earlier blocks; it keeps them, as the design gives them.
  Treatment and retention logistic in their parents. Wrong: the
  same without $L_k$ (`NoL`). `targeting="one_step"`, `tol=1e-10`.
- *Gated cells.*
  - `interval_calibration` on six arms: `multinode_contrast` (always against never at $t = 3$),
    `multinode_rule`, `multinode_policy` (each against never at $t = 3$), `multinode_risk` (always at
    $t = 3$), `crossfit_contrast` and `crossfit_policy`, each with the shrunken-SE (× 0.70) and noise
    controls, which must fail.
  - `double_robustness` on `multinode_contrast` under `both_correct`, `outcome_correct`,
    `mechanism_correct`, `continuation_wrong` and `both_wrong` (the control, which must show bias above
    the declared margin at its computed power); on `multinode_rule` under `both_correct` and
    `outcome_correct`; and on `multinode_policy` under `both_correct`, `outcome_correct`,
    `mechanism_correct` and `continuation_wrong`; and (rev 3.7) the untargeted backward plug-in of
    `multinode_rule` and `multinode_policy` on the `outcome_correct` draws, positive arms whose exact
    limit is the truth. Thirteen arms on the five configurations' fits. At a static or rule node the
    walk fits the slot hazard to the followers' events, so it repairs a slot defect under any
    mechanism, and on the static contrast the held slot, the current level and the level plan
    coincide for every follower. The rule's slot defects therefore show only on its untargeted arm
    (rev 3.7 corrects rev 3.6, which said a correct mechanism was what repaired them). A defect of a
    policy slot changes the mixture the target averages, so it shows on the targeted and the
    untargeted policy arms.
  - `targeting_necessity` on the `mechanism_correct` draws: the untargeted backward plug-in (through
    `untargeted()`, `hazard_backward.py:136`) must miss by its computed plug-in bias, and the targeted
    fit must not.
  - `root_n_and_efficiency` and `root_n_rate` on `multinode_contrast` and `multinode_policy` at
    n = 1,000, 2,000 and 8,000.
  - `power` on the calibration fits of `multinode_contrast`.
  - `simultaneous_coverage` over the 21 estimates of `multinode`.
- *Reporting cells.* `iterated_mean_difference` (800 draws: the share of non-monotone iterated-mean
  curves with and without isotonic and the paired-difference ratio, no floor, open question 11); the
  node-walk step counts; the influence-curve gap (`ic_gap` pilot label, at n = 2,000 and 20,000, as
  (b1)).
- *Sizes.* Every record has one n: the primary at n = 2,000, and each ladder rung is its own record.
  Primary replicates come from the shared rule (`repeated_sizing.primary_replicates`) on the
  `multinode` calibration pilot, provisionally 2,400 (rev 3.8 and its addendum supersede the calibration
  rule and the witness figures below). Calibration replicates come from the arm-pooled
  predictive rule (`mtp_study_tools.replicates_from_pilot` and `smallest_replicates`): each arm's
  pass probability at least 0.90, the six arms' family-wise pass probability at least 0.95, the
  smallest multiple of 400, read from 8,000-draw pilots per fit label (`CALIBRATION_PILOT_DRAWS`). At
  an SE ratio of one six arms give 4,000, the provisional count, and the design test replaces it from
  the committed pilot. DR arms whose exact limit is the truth get 1,200 each. Each wrong-learner arm is
  sized by the rev 2.7 rule from an 800-draw pilot, at least 1,200; arms on one configuration share its
  fits, so a configuration runs the largest count among its arms. The band reaches pass probability
  0.95 under (b1)'s joint-band pilot rule (`test_the_joint_band_pilot_meets_the_band`). Ladder rungs
  get 800 each, the first rising to 1,600 if the held-count test needs it (a rule fixed before the
  pilots). Every gated primary cell has at least 1,000 draws; the ladder and reporting cells are
  secondary.
- *Witnesses and controls,* one for each component that could vanish at the truth:
  - the current-level slot (the hazard read at $A_k = a$ given the observed prefix): the exact
    always-against-never contrast at $t = 3$ is at least 5 efficiency SEs from zero; the design test
    computes the exact limit of a fit whose slot reads the observed $A_k$ and requires it at least 3 SEs
    from each regimen's truth; and, under `outcome_correct`, the exact limits of the rule and the policy
    fitted with level-plan slots (every node set to $a$) and with the held slot at $k \ge 2$ must sit at
    least 3 SEs from the truth at the arm's size, the $A_{k-1}$ coefficient of the hazard being tuned for
    it before the pilots (rev 3.6). If no coefficient inside the positivity and hazard limits above
    reaches 3 SEs, the design test records the largest gap reached, which must be at least 1 SE, and the
    declaration states it before any run;
  - the policy's prefix (the policy evaluated at the observed earlier treatment): under
    `outcome_correct`, the exact limit of the policy evaluated at the regimen's level path is at least
    3 SEs from the truth, with the same fallback;
  - the policy mixture at nodes 2 and 3: the exact policy risk differs from the limit with the
    observed slot at those nodes by at least 3 SEs;
  - the covariate term of the panel: `continuation_wrong` (hazard and mechanism correct) has an
    untargeted exact-law gap of at least 1 SE ((b1)'s +1.369 SE witness), and its targeted limit is the
    truth;
  - the hazard term and the walk: the untargeted gap of `mechanism_correct` is at least 3 SEs (the
    targeting-necessity control);
  - retention in the weight and $L_k$ in $g_k$: `both_wrong` (mechanism without $L_k$) has exact bias
    above the declared margin at its computed power; the coefficients of $L_k$ in retention and
    treatment are tuned for it;
  - $L_k$ as a confounder of later treatment: the exact limit of the baseline-only hazard fit (the
    same law with $L$ dropped, which (a)'s engine fits) is at least 3 SEs from the truth (design test,
    no run);
  - what the law cannot show (declared factors, the Markov window, competing causes, the held slot)
    is carried by the 4.4 mutations.
  - *Declared at rev 3.7,* in efficiency SEs at n = 2,000, discrimination probability at 1,200
    replicates and spreads 1 and 1.5: level plan -4.19 (untargeted rule; the targeted policy 0.86,
    the targeted rule 0.11); held slot 1.95 (untargeted policy; untargeted rule 1.49, targeted
    policy 1.33, targeted rule -0.19); policy prefix 1.14; observed slot 3.50 on the policy contrast
    and 4.36 on the policy risk; each component's largest witness discriminated with probability
    1.00, the targeted rule's two at 0. The held slot and the prefix sit at their 1 SE fallback.
    The one declared shortfall is the covariate term, the untargeted `continuation_wrong` contrast
    at 0.80 SE against its floor of 1, discriminated with probability 1.00 at spreads up to 1.5 and
    backed by its 4.4 mutation. The current-level slot's observed-$A_k$ witness is not computed
    for static arms, whose mixture is their level; the contrast's -31.3 SE from zero stands in.
- *Gates read by code.* `EXACT = 1e-8`: the exact-sample fit of each in-sample fit label (`multinode`;
  a five-fold fit predicts each support point out of fold and is not exact) returns every truth, every
  support point once, weighted by its mass (as (b1)'s
  `test_the_exact_sample_fit_returns_every_truth`). `SMOKE_REPLICATES = 2` per smoke cell, on
  the pilot stream; the smoke gate (`SMOKE_GATE`, run by
  `python -m tests.studies.canonical_hazard_time_varying_multinode`) requires every smoke fit to
  converge with every node score at most `tol`, no held fit and no failure, and writes `smoke.json`
  with each cell's wall time and node-walk step counts. Rev 3.7: the smoke cells are the five
  configurations at n = 2,000, `crossfit`, the n = 1,000 and 8,000 rungs, the untargeted
  `mechanism_correct` and `outcome_correct` fits and the iterated-mean fits without and with
  isotonic; the per-fit cost table is 1.3 s per configuration but `mechanism_correct` 2.5 s and
  `both_wrong` 1.5 s, 1.8 s for `crossfit`, 1.0 and 4.5 s for the rungs, 0.4 s untargeted and
  0.5 s iterated-mean, with `COST_FACTOR = 2`. `smoke.json` is committed with the study code, and
  the design test fails unless it cleared and every measured time is at most twice its entry.
- *Held cells and convergence.* As (b1): `refuse_held_cells` makes a held fit a recorded lost
  replicate on every path; the design test bounds the expected held fits of the study and its pilot
  inside each cell's allowance (`TestTheHeldCells`); `failure_bound` 0.01; `STALLED_SCORE` 1e-6 and
  `NONCONVERGED_SUSPECT_SHARE` 0.01 as (b1)'s properties module.
- *Seeds.* `SEED = 20261902`, `RESAMPLING_SEED = 2026190201` (at da494a02 a grep of `tests/`, `src/`
  and `docs/` finds only 20261901 and 2026190101 in that range); pilots on
  `stream_seed(STUDY, "pilot", label, r)`. The seed test asserts both differ from every registered
  record, from `hazard-time-varying` and `hazard-multinode`, and from every module-level `PILOT_SEED`
  found by scanning `tests/` (at da494a02: 20261112 to 20261116, 20261131 and 20263599 under
  `tests/studies/`, 20263931 in `tests/long_horizon_design.py:81` and 9158000058 in
  `tests/unit/test_ctmle_oat_per_arm_parametric_crossfit_study_design.py:53`;
  `canonical_hazard_multinode.SEED` 20261115 is also two pilots' `PILOT_SEED`), and that no
  replicate, property or pilot seed meets another record's first 50, as (b1)'s
  `test_the_seeds_are_distinct`.
- *Red cells.* As (b1)'s `regenerate.py`: a red calibration row is a finite-sample red only when the
  99% interval of its SE ratio contains 1, its coverage is consistent with 0.95 and the diagnosis finds
  no defect; a red DR positive arm or targeting-necessity pair is read against its exact limit; a red
  power cell is a defect suspect; any other red row blocks the PR.
- *Limitations stated on the page.* One cause (two causes on unit tests; decided 2026-11-14); a
  binary Markov $L$; binary treatment at every node (unequal level counts on a unit test); no weights,
  clusters or node bounds; declared factors and `markov_order=` covered by unit tests only.
- *Comparator.* None run. The page gives one reason: R `ltmle` and `lmtp` reach this estimand by the
  iterated-mean algorithm only, which `canonical-ltmle-survival` already ties to the in-package fit, so
  they would add transitive evidence only.
- *Rows licensed.* `G63.multinode.in_sample` by `multinode_contrast`, `multinode_risk`,
  `multinode_policy` and the band; `G63.multinode.cross_fitted` by `crossfit_contrast` and
  `crossfit_policy`.

**Cost of (b1) and (b2), from timings.** Rev 3.1's 40 core-hours was a guess, and plan review 3 thought
it low. The inputs below were measured on `x70-part-c` with one thread, on `make_point_survival` with
logistic learners (scratch scripts in `x70b/timing/`). The shipped held hazard fit takes 0.73 s at
$T = 5$ and n = 2,000 (one shared walk of 134 steps, 0.61 s), 1.85 s with two causes at $T = 4$ (186
steps), 3.05 s at n = 8,000 (158 steps), and about 1.2× with five folds. An iterated-mean fit with
$L_k$ takes 0.2 s at n = 2,000, 0.3 s at 8,000 and 0.57 s with five folds. One `walk_curve` step on a
soft node panel at n = 2,000 costs 1.5 ms (three sub-nodes, one slot), 2.9 ms (five sub-nodes, two
slots) and 6.2 ms (four sub-nodes, two slots, two causes), and 9.4 ms at n = 8,000.

A (b) fit runs, per regimen, $T$ node walks over panels of $T, T - 1, \ldots, 1$ sub-nodes and
$J(T - 1)$ continuation fits, beside one shared node-hazard fit. With each node walk at the shipped
walk's 130 to 190 steps, a static regimen at $T = 5$ costs about 1.1 s. That gives about 2.5 s per fit
on law (i), 4 s on its two-cause variant, 9 s at n = 8,000 and 1.5 s at n = 1,000. Law (ii) (four
regimens, $T = 3$, two slots at a policy node) takes about 3 s per fit and (iii) about 4.5 s (five folds
of untargeted passes, then one pooled pass, taken as twice the in-sample learner time). Law (iv) takes
about 4 s (an MTP walk and two static regimens, plus the ratio). Each calibration replicate adds the
untargeted plug-in (no walks, about 0.3 s) and two iterated-mean fits (about 0.4 s, or 1.1 s
cross-fitted).

| study | cells | core-hours |
| --- | --- | --- |
| (b1) | calibration 4,000 on (i) (3.2 s), its two-cause variant (5 s) and (iv) (4.5 s); DR 4 × 1,200 (2.5 s) and the ladder 800 at each of three n (13 s per triple) on (i) | about 20; about 30 with a 1.5× margin for the code not timed (pseudo-distributions, stacked designs, the held-cell variant) |
| (b2), rev 3.6 | run: primary 2,400 (1.3 s), calibration 4,000 on `multinode` and `crossfit` (1.3 s and 1.8 s), DR 5 configurations × 1,200 (1.3 s; the rule and policy arms share the fits, rev 3.6 adds none), untargeted 1,200 (0.4 s), ladder 800 (6.5 s per triple), `iterated_mean_difference` 800 (1.0 s): about 29,800 fit-seconds. Pilot: calibration 8,000 on both labels, wrong learners 4 × 800, fits-differ 200, the IC gap: about 30,000 fit-seconds | about 21 for the run and 21 for the pilot, from (b1)'s measured ratio of 2.5 core-seconds per fit-second; about 42 in all, 60 with a 1.5× margin; unchanged by rev 3.6's law, since one more hazard column and the added arms cost no fits. Rev 3.7 adds about 1,600 fit-seconds (1,200 untargeted `outcome_correct` fits at 0.14 s, and `mechanism_correct` at 2.5 s), under one core-hour |

Both figures are placeholders until each smoke times one replicate of every cell. The smoke also
records the node-walk step counts, the one input assumed here.

*(b2) cost inputs (rev 3.5).* A (b2) fit cannot run at da494a02 (H2), so its time is estimated from
(b1)'s fits on the same machine: 1.06 s for `one_cause` at $T = 5$, 2.39 s for `competing`, 1.44 s
cross-fitted and 3.4 s at n = 8,000, all at n = 2,000 unless stated. Law (M) has $T = 3$, four
regimens and two slots at each policy node, which gives about 1.3 s in sample, 1.8 s cross-fitted,
0.7 s at n = 1,000 and 4.5 s at n = 8,000. (b1)'s declared run summed about 17.6 hours of fit time and
used about 45 core-hours (10,161 s on 16 cores), a ratio of 2.5 that covers records, influence
measures and parallel overhead. The 1.5× margin covers the unmeasured fit time. On 4 cores the run and
pilot together take about 16 hours with the margin, inside a cloud runner's day.

**Comparators for (b1) and (b2).** R `ltmle` (`survivalOutcome=TRUE` with `Lnodes`, static and dynamic regimes, as
`tests/canonical/ltmle_survival/run_study.R` runs it) and `lmtp` (survival outcomes; static, dynamic and
shift regimes) estimate the same estimand on the same data structure, by the iterated-mean algorithm.
They are usable for the one-cause static and rule cells. They are not run: the in-package iterated-mean
fit is the same algorithm and `canonical-ltmle-survival` already ties it to `ltmle`, so they would add
transitive evidence only. No software for the hazard algorithm with covariates after baseline is known
to this plan; whether Stitelman et al.'s technical report ships any is open question 8. The evidence is
Python property evidence, which a missing comparator never blocks.

Controls and the failure each targets: the shrunken-SE control (SE × 0.70 in `hazard-msm`) must fail calibration; the
noise control must fail; in the DR family the both-wrong configuration must show bias above the
declared margin (its power is computed); in targeting necessity the plug-in of a wrong hazard must
miss by the computed plug-in bias above.

Red-cell reading, declared now: a red calibration row is a finite-sample red only when the 99% interval
of its SE ratio contains 1, its coverage is consistent with 0.95 and the diagnosis finds no defect
(`guide/studies.md`, Red cells). Any other red row is a defect suspect and blocks the PR.

No comparator. R `ltmle` fits iterated means, `survtmle` a baseline treatment only, `lmtp` iterated
means; none fits these hazard targets, so the evidence is labelled Python property evidence with no
comparator, which never blocks (`guide/science.md`, Theory and comparators). For (b), see the
paragraph above: R `ltmle` and `lmtp` compute its estimand by the iterated-mean algorithm, and that is
the one reason the (b1) and (b2) pages give.

Runs: cloud runner threads (each study is under 24 hours on 4 cores), unless the local queue is idle
and faster. Fix-row studies keep priority.

## 6. Docs

Per PR, in the same PR:

- `docs/technical-reference/longitudinal-tmle.md`, "Hazard-based survival targeting": the design
  and regimen rows of the contract table, a subsection per part (the EIF, the submodel, the walk, the
  cap), the outputs table.
- `docs/technical-reference/scope-and-refusals.md`: the H-table rows of 1.2; the paragraph on H1 and
  H2 (lines 612-618) rewritten; the X70 tracking sentence (line 620) removed after PR (b2).
- `docs/user-guide/survival.md`: one section per part (the survival guide's X91 sections are added
  by that thread; X70 adds its own sections below them).
- `docs/technical-reference/evidence.md` and `docs/technical-reference/index.md`: the new study
  rows.
- `docs/references.md`: Stitelman et al. (2012) and Rytgaard et al. (2022) locators once read.
- `docs/roadmap.md`: each PR edits the X70 table to drop its part; PR (b2) keeps X70 with "(b2)
  shipped, its study declared", and the registration commit of (b2)'s study removes X70 and adds it
  to the delivered page in the words of the passed run (rev 3.7). The tier table row (line 85) and the tier sentence (line 71) are updated.
- Refusal messages that name X70 (`HAZARD_ROADMAP`, `hazard.py:181` at da494a02) leave with the
  refusal each PR delivers; H2 is the last, in PR (b2). The new refusals are `api_redirection` and carry none.
- `docs/architecture-invariants.md:765-771` ("requires a held baseline decision ... (H1 to H3, H7 and
  H11)"), in each PR that drops one of those ids.
- `scope-and-refusals.md:109` (the summary row) and line 597 (H4's message, PR (a)).
- `longitudinal-tmle.md:1344` ("each refusal H1 to H11") and :1376 ("refused ... `msm=` (H5)").
- The per-study `docs/technical-reference/method-evidence/<study>.md` pages and the
  `validation-grid.md` rows of each new study.
- `tests/unit/test_hazard_refusals.py`'s module docstring, and
  `tests/unit/test_longitudinal_mixed_node.py:466` (H11's vector test) in PR (c).
- PR (b1): the roadmap's (b) row is narrowed to multi-node designs and rewritten ("a fluctuation of the
  hazards and of a regression that integrates each later covariate out", source Rytgaard et al.
  (2022)); the `scope-and-refusals.md` paragraph on H2 (lines 628-630, at x70-part-c) is rewritten for
  the narrowing; `longitudinal-tmle.md` gains "Covariates after baseline on the hazard path" (the EIF,
  the node panel, the backward pass, the remainder, the comparison table of 2.5.10) for held designs,
  and its contract-table design row drops "no covariate is measured after baseline" for them; H6's row
  and message change; `docs/user-guide/survival.md` gets one section in plain words (what the fit adds
  over the iterated-mean fit, and when it is the same). The H-table note and that section state the
  $L_1$-alone asymmetry of the companions with its remedy (2.5.8).
- PR (b2), at da494a02 line numbers:
  - `docs/roadmap.md`: X70 (lines 820-866) removed and added to the delivered page, with its tier
    row (line 85) and tier sentence (line 71) updated; the paragraph on the slow one-step walk of (a)
    moves with it.
  - `docs/technical-reference/scope-and-refusals.md`: the summary row (line 109); in the hazard table
    (lines 609-639) H2's row (612) removed, H23's (632) narrowed, H26's (635) noting that it applies to
    the path engine only, and H27's row added; the check-order paragraph (641-650), the paragraph on
    $L_1$ and `markov_order=` (652-665), the delivered paragraphs (667-673) and the H2 paragraphs
    (675-686) rewritten; the X70 tracking sentence removed.
  - `docs/architecture-invariants.md:826-846`: the passage that the multi-node path engine and the
    backward pass would need "both constructions at once. Reconsider when part (b2)" is rewritten: (b2)
    runs the backward pass alone on multi-node designs, at the observed histories.
  - `docs/technical-reference/longitudinal-tmle.md`: "Covariates after baseline on the hazard path"
    (line 1443) and "A treatment at several nodes on the hazard path" (line 1503) gain the multi-node
    slot rule, the current-level predictions, the refusal order and the declared factors; the
    contract table of "Hazard-based survival targeting" (line 1084) drops its multi-node exclusion.
  - `docs/user-guide/survival.md`: the (b1) section gains a short paragraph on a treatment at several
    nodes, in plain words, with its refusals linked rather than copied.
  - `docs/technical-reference/evidence.md`, `docs/technical-reference/index.md`, `validation-grid.md`
    and the new method-evidence page `hazard-time-varying-multinode.md`; the limitation rows that call
    (b2) pending, `method-evidence/hazard-time-varying.md:425` and `hazard-multinode.md:417`, point to
    the new page (their provenance sentences naming plan X70 stay).
  - `HAZARD_ROADMAP` (`hazard.py:181`) and `tests/unit/test_hazard_refusals.py:78` go with H2 (3.4);
    no refusal names X70 any more (comments and support rows in `src/` still name its parts, which is
    history, and `docs/` keeps provenance and the delivered page).
  - The capability sweep and plot matrix entries of 3.4 land in the same PR, before merge.
- Prose procedure: `python -m tests.prose`, judge, `--update`, `accepted:` reasons;
  `nox -s docs` before each handoff.

## 7. Order and dependencies

1. PR (d): needs nothing new; smallest. Study `hazard-msm`.
2. PR (c): builds on (d)'s branch only where `hazard.py` overlaps (the `HazardInputs` fields); study
   `hazard-mtp`.
3. PR (a): builds on (c); the generalized slot arrays. Study `hazard-multinode`, with its own MSM
   cell over multi-node regimens.
4. PR (b1), held designs with covariates after baseline. It needs (c), for `slot_design` and the
   weighted `HazardInputs` form, and nothing from (a), so it may run before or after (a). It narrows
   H2 to designs with a treatment at several nodes. Study `hazard-time-varying`.
5. PR (a-report) (rev 3.6, 3.3a): `nuisance_models()` and the calibration plot of a multi-node
   hazard fit read each hazard at the observed treatment. From `main` da494a02; no study; it lands
   before (b2).
6. PR (b2), designs with a treatment at several nodes and covariates after baseline. It starts from
   `main` after PR (a-report), with (b1) and (a) merged at da494a02. It builds on (b1)'s backward pass and on (a)'s
   `is_multinode`, node-kind check (H22) and multi-node routing in `estimator.py`, two sites of which
   it bypasses; it uses none of (a)'s path slots, and it adds the current-level prediction mode of
   `fit_hazards` itself (rev 3.5 note). It removes H2 and closes X70. Study
   `hazard-time-varying-multinode`. By the row thread's decision (b2) is not conditional on (b1)'s
   fits-differ reading.

Each PR: implementation, implementation review (on the review model of the project instructions), remediation, study declaration and design
review, smoke, runner brief, run, register, PR, green CI, admin merge. X91 part G touches different
modules; docs edits stay in separate sections.

## 8. Open questions

The rev 1 review answered each (`plan-review.md`, "Open questions"); the answers are adopted.

1. *Per-horizon algorithm with `msm=`.* Refused (H14).
2. *One walk per MTP regimen.* Adopted; `msm=` beside an MTP regimen is refused (H19).
3. *Policies at later nodes.* Enumerated with the cap (H17), paths built from the regimen on every row
   (2.4.1, 2.4.2).
4. *Cap value.* Fixed in code from the measured peak, target 2 GB (2.4.3); not a keyword.
5. *PR split.* One PR per part (accepted).

Rev 3.1 adds these, for the person and the plan review. Rev 3.2 closes 6, 9 and 10 and rewords 7 and 12:

6. *Build (b)?* **Closed 2026-11-13: option A**, chosen by Eric. Built as (b1) and (b2) (section 7).
7. *A modified treatment policy or an odds tilt on a multi-node design with covariates after baseline
   (H27).* A follow-up, not in (b2); confirmed by the row thread on 2026-11-14 for MTPs and tilts
   alike. Plan review 3 (finding 3) gives the argument: on the backward pass
   a tilt at a categorical node adds no slot and its density is evaluated at the observed $H_k$, so the
   H26 obstacle is gone; an MTP's shift on a categorical node lands on an existing level, and the H15
   obstacle is gone too (2.5.9). Each EIF would be the shipped iterated-mean one regrouped. Lifting H27
   costs the density or ratio at the observed histories, the held cells of those slots, a
   weight-agreement case and a law-as-data witness per kind. A node-1 tilt on a held design is not part
   of it: (b1) takes it through the shipped `_resolve_tilts` (2.5.1).
8. *Locators for a first-hand reading* (none blocks; 2.5 rests on the shipped EIF): (i) Rytgaard et al.
   (2022) §5.1, §7.3 and Supplement S3.2 (or arXiv v1 App. C.2): whether the fluctuation of
   $Z_{t,L(t)}$ has one parameter pooled over $t$, and whether the §7.3 iteration is needed only for that
   reason; (ii) Theorem 1 and display (19): the index of $h^G$ in the covariate term when a covariate
   jump and a treatment decision share a time, to confirm the weight through node $k$ on the term of
   $L_{k+1}$; (iii) the Stitelman, De Gruttola and van der Laan (2011) technical report: whether software
   for the time-dependent TMLE exists, as a comparator of the coherent plug-in.
9. *Continuation fits pooled over the later nodes.* **Adopted** (plan review 3, finding 12): one fit
   per node and cause, with the later node as indicator columns, not a numeric grid time. Rytgaard et
   al. pool their regressions over $t$ (`sources.md` §2, App. C.2 and the Discussion).
10. *Split PR (b).* **Closed**: (b1) held designs and (b2) multi-node designs, (b2) after (b1) merges
    and not conditional on its reading (section 7).
11. *The fits-differ reading* of `hazard-time-varying`: reported with no floor, as rev 2.6; the owner
    decision pending for (c) and (d) applies here too.
12. *Declared stopping rules and `msm=` on (b)* (H30, H29): not built. A later row could split each
    threshold over the node walks of a target, and one joint walk per node over the stacked regimen
    panels, with (d)'s per-unit coefficients, could solve an MSM coefficient score. Neither is needed
    for an acceptance item.

Rev 3.5 added 13 to 15; rev 3.6 records the row thread's answers of 2026-11-14:

13. *Declared factors on (b2) designs.* **Closed: they fit.** At da494a02 H26 refuses a declared
    treatment factor after node 1 and a declared retention factor at any node, because (a)'s path walk
    needs the mechanism along counterfactual paths. The backward pass reads both at the observed
    history, so they are exact on (b2) designs. H26 applies to (a)'s designs only, with a witness (4.4).
14. *Removed* (rev 3.6): the nuisance-report defect of (a) is fixed in this row by PR (a-report)
    (3.3a), as `guide/science.md` requires.
15. *A competing-cause cell in the (b2) study.* **Closed: no.** Two causes stay on unit tests
    (law-as-data witnesses on the two-cause (M)); the cause recursion is (b1)'s, and
    `hazard-time-varying` gates it.

**For Eric (rev 3.6).** None open.
