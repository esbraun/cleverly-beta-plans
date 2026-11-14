# X70 plan review 4: part (b2), plan rev 3.5

Reviewer: independent plan review, 2026-11-14. Read: `plan.md` rev 3.5, only the (b2) material
(`git show f59dc6f`: the rev 3.5 note, 1.1 (b2), the 1.2 rows H2, H23, H26 and H27, 1.3, 2.5.7,
2.5.9, 3.4 "(b2) at `main` da494a02", 3.5, 4.4 "(b2) additions", the 5 row and declared design of
`hazard-time-varying-multinode`, the cost and comparator paragraphs, 6 (b2), 7 item 5, 8 Q7 and
Q13-Q15, and "For Eric (rev 3.5)"). Code: cleverly-tmle `main` da494a02 in `/home/user/x70-b2`:
`hazard.py` (`fit_hazards`, `_slot_predictions`, `mtp_slots`, `hazard_inputs`, `is_multinode`,
`path_slots`, `_enumerate_paths`, `hazard_declared_mechanism_refusal`, `refuse_multinode_design`,
`refuse_hazard_design`), `hazard_backward.py` (all of it from `later_covariates` to
`_regimen_fits`), `estimator.py` (`_resolve_tilts`, the refusal call at :5666, the preflight at
:5745, `_hazard_block`, the `levels` branch at :6275, `_hazard_replay_check`), `data.py`
(`window_arm_start`, `history_frame`, `policy_frame`, `history_design`), `sequential.py`
(`outcome_design`, `_window_outcome_design`), `regimen.py` (`is_mtp`, `is_tilt`, `policy_at`),
`validation/longitudinal.py` (`_hazard_nuisances`), `_support_rows.py` (G62, G63, the band
registry), the capability sweep, the plot matrix, `mtp_study_tools.py`, and (b1)'s study design test.

## What I checked, and how

Scripts are in `/tmp/claude-0/-home-user/b976697b-405d-51bb-8295-65273d3dc964/scratchpad/`. All
ran on one process with `OMP_NUM_THREADS=1`, with `/home/user/x70-b2/src` first on the path.

- `repro_a2.py`: the part (a) nuisance-report defect (check 3).
- `proto_b2.py`, `proto_b2_mech.py`: a monkeypatched prototype of the plan's (b2) combination. It
  bypasses H2 and the `path_slots` preflight for a design with covariates after baseline (so
  `levels = ()` at :6275), wraps `hazard_backward.fit_hazards` in a current-level mode built from
  the shipped `fit_hazards` (one internal plan per node and level, the observed matrix with column
  $k - 1$ set to $a$, plus the observed matrix for `observed`), and replaces `node_slots` with the
  multi-node branch of 3.4 (static or rule: one slot at `plan.values[:, k - 1]`; policy: every level
  of node $k$, `q = plan.policy_at(k)`, observed key the observed $A_k$). Data: 20,000 draws of a
  three-node design, binary $W_1, W_2$, binary $A_k$ from $(W, A_{k-1}, L_k)$, $L_k \in \{-1, +1\}$
  at $k = 2, 3$ from $(W_1, A_{k-1})$, retention from $(W_1, A_k, L_k)$, hazard from
  $(k, W, A_{k-1}, A_k, L_k)$; regimens always, never, a rule on $L_k$ (node 1 on $W_1$) and a known
  policy reading $L_k$ **and $A_{k-1}$**. `gform.py` brute-forces the empirical g-formula of the
  static arms and confirms the sample has no empty cell at $t = 3$ (a first draw with $W_2$ on three
  levels had six, and both routes then fell back to training means and disagreed by 1e-3; that was
  the data, not the code).

### Answers to the brief's checks

1. **Correctness of the estimator.** The combination is right, and the prototype agrees with it.
   With covariates after baseline the backward pass evaluates node $k$ at each unit's observed
   $H_k = (W, \bar L_k, \bar A_{k-1})$, so the slot hazards it needs are
   $\lambda(k \mid H_k, A_k = a)$ at the observed prefix, which is exactly the current-level mode.
   (a)'s level designs set every earlier node to $a$ (`hazard.py:1320-1323`), and the slot axis of
   (a)'s fits holds counterfactual paths, so neither can be reused; the plan says so correctly.
   The clever weight is the iterated-mean one (`clever_weights`, `hazard_backward.py:1181-1219`),
   which reads only `plan.masks`, `mechanism.cumulative(data, plan, ...)` and
   `plan.cumulative_numerator`, so the mechanism fitted on the plans alone (`levels = ()`) is all it
   needs. `policy_at(k)` is evaluated by `resolve_plans` at the observed history, whose policy frame
   carries the observed earlier treatments (`data.py:3337-3380`). The continuation designs come from
   the shipped `outcome_design` (earlier policy-node arm blocks included, `sequential.py:2839-2846`).
   The at-risk masks (`masks.at_risk(k)` for the panel, `at_risk(k + 1)` for the continuation) and
   the observed key are those of (b1), and they are right for a follower of a static arm or rule
   because its observed prefix is the regimen's. The EIF and variance are (b1)'s regrouped
   iterated-mean EIF, unchanged. Prototype results, every horizon and regimen:
   - saturated hazard and continuation against the iterated-mean fit with saturated regressions
     (the empirical g-formula): max difference **5.5e-12**;
   - wrong hazard (logistic without $L$) and wrong continuation (cell means without $L$) with a
     saturated mechanism, which makes the remainder zero at $P_n$: max difference from the empirical
     g-formula **1.5e-10** at `tol = 1e-10`, rule and policy included;
   - saturated hazard and continuation with a mechanism without $L$: equal to the g-formula within
     1e-6 (the policy's counterfactual cells hit `CellMeans`' fallback; static and rule 0.0);
   - mutation "level plan" (every node set to $a$): invisible with a correct mechanism (1.2e-10),
     visible with the wrong mechanism (rule -1.2e-3, policy -7.5e-3 at $t = 3$);
   - mutation "held slot" (the observed $A_1$ code at $k \ge 2$ in the static/rule branch), wrong
     mechanism: rule -9.8e-4 at $t = 3$, static arms 0.0.

   The plan's statement that a slot defect is invisible under a correct mechanism is therefore right,
   and it has a consequence for the study (finding 3).
2. **Refusals.** The routing is sound: skipping the preflight at `estimator.py:5745` and keeping
   `levels = ()` at :6275 leaves `_hazard_block` to route to `target_time_varying` (:6076) unchanged,
   and `_hazard_replay_check` (:10017) already returns H31 first. H28 to H30 sit before the
   multi-node block in `refuse_hazard_design` (:4489-4496 before :4503), so "H28 before H22" holds
   as built. Removing H2 sends an $L_1$-only multi-node design to (a)'s engine, where $L_1$ is in
   every design, rule frame and policy frame; the plan tests it. Not applying H26 on (b2) designs is
   correct: the backward pass reads declared factors only at the observed history, and the
   mechanism is evaluated at the plans only. H22 checks nodes 2 to $T$ only, and a continuous node 1
   can hold only a modified treatment policy (`regimen.py:1753`), so H27 catches it. I found no silent
   wrong-estimand path. Two problems remain: the plan is inconsistent about H27 for tilts (finding 1),
   and H27's text is wrong for a tilt of an estimated mechanism (finding 2).
3. **The part (a) nuisance-report defect: verified.** `_hazard_nuisances` reads
   `initial.hazards[i, :, A_1 code, :]` when `initial.observed` is `None`
   (`validation/longitudinal.py:1585-1591`). On (a)'s fits `observed` is always `None` (it is set
   only beside MTP slots, `hazard.py:1316`), and the slot axis holds the path plans of
   `path_slots(...).plans` (`estimator.py:6279`). `repro_a2.py` ran
   `tests.unit._capability_sweep_support.fit_hazard_multinode()` and
   `r.diagnostics.nuisance_models()`: the node-1 hazard row reports log loss **0.48372**; recomputed
   at the slot whose path starts with the unit's observed $A_1$ it is **0.46242**. Slot 0 is the
   path of `a1` (mean node-1 hazard among $A_1 = 1$ units: 0.152 at slot 0, 0.230 at slot 1), so the
   $A_1$ code picks the other arm's path. At node 2, 161 of the 398 rows at risk have a discordant
   observed path that no slot holds, so reading a slot cannot fix it: the plan's fix (predict at the
   fit design under `_OBSERVED_SLOT`) is the right one. The calibration plot reads the same report
   (`plotting/_diagnostics.py:234`), and the plot matrix records it as drawing for
   `hazard_multinode`, so the plot is wrong too. No estimate reads it.
4. **Tests.** The (b2) mutations are well chosen and each has a control. Gaps: no witness lets a
   hazard or a policy read $A_{k-1}$ except one variant (finding 3), unequal level counts across
   nodes are untested (finding 4), and the held-reduction case needs saturated hazard learners
   (finding 7). The sweep kind and plot family are complete: `_kind(..., *_READ, "refute")` matches
   `ltmle_hazard_time_varying` (truncation H31), and the `EXPECTED` entry covers forest, curve,
   influence, overlap, weights, balance, learners, calibration, repeats and bootstrap. The support
   key adds no new axis value (`later_covariates` exists, `_support.py:1012-1016`), so
   `test_sweep_coverage.py` should need no exemption.
5. **Study.**
   - Seeds: `grep -rn "20261902\|2026190201" tests src docs` finds nothing. The `PILOT_SEED` list in
     the plan is complete (20261112, 20261113, 20261114, 20261115 twice, 20261116, 20261131 twice,
     20263599, 20263931, 9158000058), but two of them are not under `tests/studies/` (finding 9).
   - Sizing: the plan uses the arm-pooled predictive rule (`replicates_from_pilot`,
     `smallest_replicates`), smallest multiple of 400, family-wise 0.95, cell 0.90, on 8,000-draw
     pilots. `smallest_replicates(1.0, 8000, 6)` returns **4,000** (cell 0.992, family 0.955), so the
     provisional count is right. Pooling the cross-fitted arms with the in-sample ones follows (b1)
     (`test_hazard_time_varying_study_design.py:745`) and is conservative, since the predictive
     $\tau$ is the larger of the agreeing-arm bound and the observed spread.
   - Cell status: gated and reporting cells are fixed in the declaration, as is the red-cell reading.
   - Gates: `EXACT` and the smoke gate are constants and functions read by code, and the design test
     reads the smoke timings. The exactness gate names every fit label, which cannot hold for
     `crossfit` (finding 6).
   - Records: one n per record; the primary 2,400 at n = 2,000; every gated primary cell at least
     1,000 draws. The ladder (800 per rung) is gated but secondary, as in (b1).
   - Cost: the arithmetic holds: 29,800 fit-seconds for the run, about 30,000 for the pilot, times
     (b1)'s measured 2.56 core-seconds per fit-second (10,161 s on 16 cores over 17.6 fit-hours) is
     about 42 core-hours, 60 with the margin, about 15 hours on 4 cores. The 1.3 s per fit is an
     estimate, and the design test's 2x timing rule forces a re-declaration if it is wrong.
   - Comparators: none run. R `ltmle` and `lmtp` reach the estimand by iterated means only and are
     recorded with their reason; acceptable under `guide/science.md`. The two "no comparator"
     paragraphs of section 5 give different reasons (nit 13).
6. **Scope and size.** The size estimate is low by about 2x on tests and study code. The method part
   should stay one PR, but the (a) report fix should land first on its own (finding 5).

## Findings

### 1. must-fix: the plan both keeps and lifts H27 for odds tilts

The rev 3.5 note (item 5, "Kept: H27 refuses a tilt and an MTP at any node"), 1.1 (b2) (static
arms, rules and known policies), the 1.2 H27 row ({kind} "an odds tilt of the declared treatment
mechanism"), 1.3, 2.5.9 ("(b2) builds neither"), Q7 ("A follow-up, not in (b2)") and the 4.4
refusal test ("H27 (an MTP and an odds tilt, each at node 1 and at node 2 of (M) ...)") all keep
the refusal. "For Eric (rev 3.5)" recommends lifting it in (b2), and its preamble says both "Each
needs an answer before the (b2) implementation starts" and "the plan proceeds on the
recommendation". An implementer cannot tell whether to build tilts, and the tests, study rows and
docs describe only the refusal.

Lifting is cheap and correct: `_resolve_tilts` (`estimator.py:5120-5130`) turns a tilt with a
declared factor at every tilt node into a known policy at the observed history, which the
multi-node policy branch handles like any policy node. **Resolution:** decide before implementation,
and write the plan one way. If lifted: H27 refuses MTPs only (one {kind}); 1.1, 1.3, 2.5.9 and Q7
say tilts fit; 4.4 adds a tilt at nodes 1 to 3 of (M) with the true $g_k$ declared to the
law-as-data witness and the weight-agreement test, plus a test that a tilt of an estimated
mechanism meets the shipped `LTMLE_TILT_REFUSAL`; the G63.multinode limits say a tilt fit matches no
row (a tilt has its own support key); section 6 and the H-table follow. If kept: delete the "For
Eric" bullet or mark it as a later row, and fix finding 2.

### 2. should-fix: H27's text is wrong for a tilt of an estimated mechanism

`refuse_hazard_design` runs at `estimator.py:5666`, before `_resolve_tilts` (:5723). A tilt whose
treatment mechanism is not declared therefore meets H27, which says "an odds tilt of the declared
treatment mechanism" and "Use survival_model='iterated_mean', which fits this regimen". Neither is
true: no mechanism is declared, and the iterated-mean LTMLE refuses the same regimen through
`_resolve_tilts` (`LTMLE_TILT_REFUSAL`, raised at :5127-5128). **Resolution:** if H27 keeps tilts,
raise it for a tilt only when `data.known_mechanisms.treatment_at(k)` is set at every tilt node, and
let the shipped refusal answer the rest; test both. If tilts are lifted (finding 1), the shipped
refusal answers automatically; keep the test.

### 3. should-fix: no gated cell, and only one unit variant, can see the treatment prefix

The prototype confirms the plan's own remark: a defect in the initial slot values (level-plan
predictions, the held slot, a policy read at a counterfactual prefix) is repaired by the walk under a
correct mechanism and shows only under a wrong mechanism with correct hazard and continuation, and
only where the prefix matters. In law (M) (4.4 and section 5) the hazard reads $(k, W, A_k, L_k)$,
the policy reads $L_k$, the correct hazard learner drops the earlier $A$ columns, and the DR family
has `outcome_correct` on the static contrast only, where held slot, current level and level plan
coincide for every follower. So no gated cell sees a slot defect, and in 4.4 only the
"current-level predictions" variant lets a hazard read $A_{k-1}$; no test has a policy that reads
$A_{k-1}$. A policy evaluated at a counterfactual prefix is the natural mistake when porting from
(a)'s `counterfactual_policy_density`. **Resolution:** add an $A_{k-1}$ term to law (M)'s hazard
(the correct hazard learner keeps $A_{k-1}$ and $A_k$, still not saturated) and let the policy at
$k \ge 2$ read $A_{k-1}$; add `outcome_correct` (and `both_correct`) on `multinode_rule` and
`multinode_policy`, which share the contrast's fits and cost nothing; add the current-level slot to
the study's witness list with its exact-law gap under `outcome_correct`. Keep the 4.4 variants as
they are.

### 4. should-fix: unequal level counts across nodes are untested

H22 admits any categorical node, with its own level count. The held branch takes its key count from
node 1 (`n_levels = len(data.treatment_levels[0])`, `hazard_backward.py:355`), and the new branch must
take node $k$'s; the plan says so, but (M), the sweep fit and G63.multinode are binary at every node,
so a wrong count goes unseen. `soft_held_cells` matches keys against `arange(n_cells)`
(`hazard_backward.py:457-459`), so a short count drops the higher levels' held cells without an error.
**Resolution:** one law-as-data witness with a three-level node 2 and a known policy there (the
truth from the law module), plus a held cell on its third level.

### 5. should-fix: the size estimate is low, and the (a) report fix should land on its own

(b1)'s estimate was 800 module lines and 800 lines of tests and law code; it shipped
`hazard_backward.py` at 1,475 lines, `test_hazard_time_varying.py` at 1,514 and the law module at 353,
and about 4,200 lines of study code. (b2)'s 650 lines must hold law (M) with a two-cause variant, a
Gaussian AR(1) variant with nested quadrature, at least seven variant laws (held reduction, hazard on
$A_{k-1}$, a held cell at node 3, order-0 window, node-2 copy, one-hot policy, no dropout) and about
twenty tests; 1,500 to 2,000 is more likely, and 2,500 to 3,500 lines of study code. That is the size
of (a) and (b1), each one PR, so the method need not split. The nuisance-report fix is different: it
corrects what every multi-node fit reports today (`nuisance_models()` and the calibration plot), it
needs no study, and it touches `fit_hazards` and `_hazard_nuisances` only. **Resolution:** re-estimate
3.4's size; land the report fix and its test (4.4 "Nuisance report", on (a)'s sweep fit) as a small
PR of this row now, with the (b2) PR adding the (b2)-fit case. Drop Q14 and its "For Eric" bullet:
`guide/science.md` ("Defects found along the way") already decides that the row fixes it, so "a
separate Fix row" is not an option.

### 6. nit: the exactness gate cannot hold for `crossfit`

"`EXACT = 1e-8`: the exact-sample fit of each fit label ... returns every truth". A five-fold fit of
the exact sample predicts each support point out of fold and does not return the truth. (b1)
parametrizes the same test over `study.SCENARIOS`, which excludes `crossfit`
(`test_hazard_time_varying_study_design.py:141`; `canonical_hazard_time_varying.py:88`). Say "each
in-sample fit label".

### 7. nit: the held-reduction case needs saturated hazard and continuation learners

On the multi-node fit the hazard design carries $A_1, A_2, A_3$ as identical columns; on the held fit
it carries $A$ once. A penalized or iteratively solved logistic fit does not give the same
predictions to 1e-10 on the two designs. 4.4 names cell-mean mechanism learners only; name
`CellMeans` for the hazard and the continuation too (the mutation that uses this case as its
control already runs saturated).

### 8. nit: the held-slot mutation and its bar

At a policy node the multi-node branch reads every level, so "reads the held branch's slot" means,
for the policy, the whole held branch (one slot, `q = 1`, the observed $A_1$). Say so. The 1e-3 bar is
law-dependent: in the prototype the rule's miss at $t = 3$ was 9.8e-4. Have the test compute the
mutated miss on (M) once and assert it, as (b1)'s detection cases were sized.

### 9. nit: seed scan scope

The plan lists 20263931 and 9158000058 as `PILOT_SEED`s "under `tests/studies/`"; they are in
`tests/long_horizon_design.py:81` and
`tests/unit/test_ctmle_oat_per_arm_parametric_crossfit_study_design.py:53`. The seed test should
scan `tests/` for module-level `PILOT_SEED`s, not `tests/studies/` only. 20261902 and 2026190201 are
free.

### 10. nit: 2.5.7, "a rule ... does not depend on the prefix"

A known policy that is one-hot on every reachable row is resolved as a rule node
(`point_mass_nodes`, `_is_rule_node`, `sequential.py:2894`) and may read the earlier treatments through its policy
frame. The slot is still right, because `Plan.values` is evaluated at the observed history; reword the
parenthetical to say that.

### 11. nit: smaller wording points

- Section 5 witness "(it returns the natural course for every regimen)": with the observed slot the
  continuation is still predicted at the regimen's slot, so the limit is not the natural course. The
  design test computes the limit; drop the parenthetical.
- Section 5 correct continuation, "the arm block where `outcome_design` has one": at a policy node
  `outcome_design` holds a block for every earlier policy node too (`sequential.py:2842-2845`). Say whether the cell mean keeps
  them (it is correct either way).
- Section 6: "a grep for 'X70' in `src/` then finds nothing" is false (`_support_rows.py`, `_support.py`,
  `hazard_backward.py:1` and `estimator.py` comments name X70's parts). Say "no refusal names X70".
- H27's alternative, "It fits static arms, known rules and known policies at each node", is not true at
  a continuous node 1, whose regimens can only be modified treatment policies. Add "at categorical
  nodes" or leave it; low stakes.

### 12. nit: the rev 3.5 note cites `:1589-1590` for the defect

The read is at `validation/longitudinal.py:1590-1591` (the `observed` and `hazards` lines), as 3.4's
`:1585-1590` range covers.

### 13. nit: two reasons for "no comparator"

One paragraph says R `ltmle` and `lmtp` reach the estimand by iterated means and add only transitive
evidence; the closing paragraph says "none fits these hazard targets". Both are true, but the (b2)
page should give one reason, the first.

## Verdict

**Ready after the listed fixes.** The estimator is right: the (b1) backward pass with the multi-node
slot rule and current-level predictions is the efficient, doubly robust TMLE of the stated estimands,
and a prototype of exactly that combination reproduces the empirical g-formula to 5.5e-12 with
saturated learners and to 1.5e-10 with wrong hazard and continuation and a correct mechanism, for
static, rule and policy regimens on a design whose hazard and policy read $A_{k-1}$. The part (a)
nuisance-report defect is real (0.4837 against 0.4624, reproduced). Finding 1 must be settled before
implementation starts; findings 2 to 5 should be fixed in the plan before the declaration; the nits
can be fixed as the code is written.
