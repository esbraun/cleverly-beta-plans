# X70 plan review (rev 2)

**Verdict: amend then implement.** Blocker 1, major 5, minor 5, nit 3.

Reviewer: adversarial statistics and code review, 2026-11-13. Plan rev 2. Code read at cleverly-tmle
`main` 9246a334 through `git show HEAD:<path>`. The checkout has uncommitted edits in `hazard.py`,
`msm.py`, `estimator.py`, `collaborative.py` and `drift.py`, which look like PR (d) work in progress,
so line numbers below are HEAD's. Part (b) was not reviewed. The accepted items were not re-raised.
No paper was read.

Every finding is local to a section and none touches the accepted theory. The blocker is a one-flag
fix to the no-movement gate. The majors are a refusal text that is false on some designs, a wrong
learner that brings back the degeneracy rev 1 flagged, a held-cell rule at a dose that stalls the
walk, and three compositions that become reachable without a build or a refusal.

## Rev 1 findings

| id | resolved | evidence |
| --- | --- | --- |
| 1 | yes | 2.4.1 builds paths from the regimen on every row and never from `Plan.values`. 2.4.2 adds a counterfactual-prefix evaluator with no zero overwrite, and 4.3 adds the witness ("stay") and the `Plan.values` mutation. `resolve_plans(..., _collapse_point_masses=False)` exists (`regimen.py:1134-1171`; `_resolve_plan` collapses only `if collapse`, 1227-1230). `policy_frame` (`data.py:3310-3340`) can be rebuilt with prefix labels, so the evaluator is feasible |
| 2 | yes | 2.3 and 3.2 splice `component_design(1, values=...)` (`data.py:2284-2316`, which takes `(n, d_t)` values) in place of the observed block that `history_design` appends at a mixed node (`data.py:3462-3466`). `Plan.carry_targets(1)` returns one `(n, d)` block per branch at a mixed node (`regimen.py:876-892`). 4.2 adds the witness, mutation and control, and 5 adds study law (iv). The pooled path has the same defect and is not covered (new finding 6) |
| 3 | partly | 3.0 adopts the replay and the two pins. The recipe passes `--same-source`, which turns off the guard against comparing a tree with itself (new finding 1). The study list leaves out `eliminated-competing-events`, which runs `LTMLE(survival_model="hazard")`, and its derivation rule would not find that study (new finding 2) |
| 4 | yes | `api_redirection` with an alternative and no roadmap id passes the contract. `Refusal.__post_init__` needs only an alternative (`_refusal.py:97-100`). `unnamed_gap_findings` and `test_every_module_level_gap_record_names_a_roadmap_id` read only `IMPLEMENTATION_GAP` (`test_refusal_codes.py:571-584`). `roadmap_code_findings` fails a roadmap id beside another code, and the plan gives none. Sending a caller to another estimator for the same estimand is the repo's usual `api_redirection` (`scope-and-refusals.md:119`, 123, 126; R1 to R3 at 240-242). H14 to H23 meet the code's definition: each named call answers the estimand on the designs that reach the refusal. H5 does not (new finding 3) |
| 5 | yes | H19 to H23 cover the five listed compositions. Other compositions also become reachable (new finding 6). H15 and H22 have reachability problems (new finding 7) |
| 6 | yes | 4.3 has an MSM witness and mutation, and `hazard-multinode` has an MSM cell |
| 7 | partly | Held cells per (node, prefix value, cause) apply to every copy (2.4.5), and `q[r, i, u] = 0` outside r's own slots (2.4.1). The categorical (c) mapping is right. The rule "a dose has no held cell" stalls the walk (new finding 5) |
| 8 | yes | Both tests now run with the saturated hazard on law-as-data |
| 9 | yes | Under the control law A_s copies A_{s-1}, so every dropped g_s is one along the always and never paths |
| 10 | partly | The witness now has a wrong hazard. The drop-ratio mutation does not depend on the ratio route, so it does not test the classifier route (new finding 9) |
| 11 | partly | Isotonic is dropped from `hazard-msm`, and the learners and measures are named. The (d) wrong learner still gives a plug-in β_aV of exactly zero (new finding 4). The "fits differ" floor is weak (new finding 11) |
| 12 | yes | ω follows `cumulative_numerator / cumulative`, as at `sequential.py:1439-1468` and 2080-2106. The mechanism is evaluated at the MTP plan only. Nit 14 notes the attachment order |
| 13 | yes | 2.2 puts w in D*_β. 3.1 has `converged` read `hazard`, and the stopping rules go through the combination |
| 14 | partly | The cap is now set from a measured peak, but the measurement covers the walk only (new finding 10) |
| 15 | yes | 2.3 cites Díaz Muñoz & vdL (2012) Result 1 (5) plus the chain rule (`references.md:49-56`). 2.2 cites (14) for the logit link and `msm-projections.md` for the others. "Section 4" is gone |
| 16 | yes | Section 6 lists every page and test that rev 1 named |
| 17-20 | yes | `hazard.py:927-940` and `msm.py:305-312` are right at HEAD. κ is renamed, 2.4.4 is reworded, H17 counts nTUJ, and law (ii) uses quadrature |

## New findings

### 1. Blocker: the no-movement gate passes `--same-source`, which lets an A/A run pass as BASE vs HEAD

Evidence. Section 3.0 runs `compare BASE HEAD --rtol 0 --same-source`. `compare` returns status 2
when both sides name one tree, commit and diff, unless `same_source` is set
(`tests/canonical/replay_committed.py:379-391`). The module docstring calls `--same-source` the flag
that "declares an A/A control" (lines 33-38). It also names the trap that this guard catches: the
base side must run with `PYTHONPATH=<worktree>/src:<worktree>`, or it imports the editable install of
the main checkout. Suppose a PR's base run forgets that PYTHONPATH. Both sides then replay HEAD's
code and record one source, and `compare ... --same-source` reports "equal" with exit 0. So the
gate passes while hazard code has moved. The flag came from the `test_hazard_block_pin.py:9-11`
docstring through rev 1's remediation.

Remediation. Drop `--same-source` from the BASE vs HEAD compare in 3.0. Require the gate to
record both `meta.json` heads (base = `main`, head = the PR) and exit status 0. If an A/A control
is wanted, run it separately and label it.

### 2. Major: the replay list leaves out a registered hazard study, and its derivation rule would miss more

Evidence. `eliminated-competing-events` (`tests/studies/eliminated_competing_events.py:19-20`, 90,
125) fits `LTMLE(survival_model="hazard")` in scenario `hazard_held_baseline`, but 3.0 does not
list it. 3.0 says the list "is re-derived in each PR by grepping `tests/studies/` for the hazard
module's importers". Only four study modules import `cleverly.longitudinal.hazard`:
`canonical_point_survival_hazard`, `_curve`, `_curve_crossfit` and `canonical_survival_node_bounds`.
The other hazard studies reach the module through `LTMLE(survival_model="hazard")`,
`SurvivalCTMLE`, `SurvivalDRTMLE` or separable regimens. The rule would therefore drop
`survival-ctmle`, `survival-dr-tmle`, `separable-effects` and `eliminated-competing-events`.

Remediation. Add `eliminated-competing-events` to the list. Change the derivation to grep for
`survival_model="hazard"`, `SurvivalCTMLE`, `SurvivalDRTMLE`, `Separable` and the hazard module's
importers, and record the grep in the PR. Pass the slugs space-separated (nit 13).

### 3. Major: H5's redirection names a call that refuses on several designs, and drops the one that works

Evidence. The narrowed H5 (1.2) is raised in `refuse_hazard_settings` (`hazard.py:2201-2212`)
before any data are read. Its only alternative is "Fit msm= with survival_model='hazard' and
targeting='one_step'". That call refuses in these cases:

- covariates after baseline (H2, until PR (b));
- a treatment at several nodes (H1, during PR (d) and PR (c));
- any modified treatment policy regimen (H19, for good);
- the H15, H21 to H23 designs and an H17 path count.

The shipped alternative, "survival_model='iterated_mean' and isotonic=False" (`hazard.py:2208-2211`),
answers every one of these, and rev 2 deletes it. On those designs the message is not
`api_redirection` under the code's definition, "the message points to a working call"
(`_refusal.py:45-47`, `scope-and-refusals.md:33`). The code check cannot see this, because it reads
only the code and the presence of an alternative.

Remediation. Make the alternative "Fit msm= with isotonic=False (survival_model='iterated_mean'),
or, where the design admits a hazard fit, with survival_model='hazard' and targeting='one_step',
whose curves are monotone." Pin the text. Add a test for msm= with isotonic=True and an MTP regimen
that follows the alternative and fits with `iterated_mean`.

### 4. Major: the (d) wrong hazard learner gives a plug-in β_aV of exactly zero in every sample

Evidence. Section 4.1 says the witness's wrong learner ("one logistic term in (k, a) with no W")
gives a plug-in β₃ that "is not zero by construction". Section 5 uses the same learner as the
`hazard-msm` wrong learner. The regimens are static, so q_r is one-hot and does not depend on W.
With no W in the hazard, Ψ_c(W) = F(t | a) does not depend on V. Under the default uniform h
(`cleverly.msm.MSM.weights=None`, `msm.py:763`), the β₃ score equation
Σ h·aV·(Ψ − m) equals E_n[V] times the β₁ equation whenever m is V-free. So β₃ = 0 solves the
projection, and it is the unique solution by strict concavity. This is the degeneracy that rev 1
finding 11 named, a plug-in that is constant in every sample, as with `InterceptOnly`
(`point_survival_hazard_properties.py:30-34`, "the untargeted control therefore cannot fail"). Here
it falls on the coefficient that the modifier test is about. The unit witness still discriminates,
because targeting must move β₃ to the projection. The claim in parentheses is false, and the study's
necessity and both-wrong cells for β_aV would read a zero-variance plug-in.

Remediation. Use a (d) wrong learner that keeps W but misspecifies it, for example additive
logistic in (k, a, W₁) with no a×W₁ and no W₂ term on a law whose true hazard has both. Have the
design test check that the plug-in β_aV is non-degenerate, with a positive variance over pilot
draws and a nonzero exact-law limit, and that its bias is at least 3 efficiency SDs. Correct the
sentence in 4.1.

### 5. Major: "a dose has no held cell" makes the walk stall on a node or arm with no event

Evidence. Section 2.3 says that at a continuous node or a mixed node's dose component "no cell is
held there; the fit clips at the floor as it does for a within-stratum zero". The only hold in the
engine is the `(T, L, J)` `empty` mask built from level followers (`hazard.py:1053-1061`, 621-622). A
node where no unit at risk has an event of cause j gives ρ = 0 (`fit_hazards`, `hazard.py:920-923`).
Its logit is clipped to the floor (`nan_to_num(..., neginf=low)`, `clip_logits`, 620). The node's
weighted score Σ ω κ R(0 − λ) then needs λ below the floor. The shipped contract says that in this
case "the one-step walk cannot solve them", and `test_m_a_clipped_cell_stalls_the_walk` is that
mutation (`longitudinal-tmle.md:1257-1259`). A within-stratum zero is different: other strata at the
node have events, so the score can be solved. A mixed node's categorical component can also have an
empty arm cell. Rule (c)'s "none at a dose" therefore stalls the MTP walk, with `converged=False`,
whenever a node or arm has no event of a cause. That is common for a rare competing cause or an
early node.

Remediation. At a continuous node, define the cell as (node, cause) over all followers at risk,
with no dose in the key, and hold every slot copy at that node. At a mixed node, define it per
(node, categorical component values, cause) and apply it to every slot whose categorical values
match. Full cells follow the same keys. Add a 4.2 test on the continuous law with a node that has no
event of one cause: the walk converges, the copies are held, and the estimate matches the truth.

### 6. Major: three more compositions become reachable and are neither built nor refused

Evidence.

- **`hazard_pooling="pooled"` with an MTP regimen, after PR (c).** `_fit_pooled_hazards` predicts
  from `stacked_design(data, nodes, plan)`, which calls `history_design(time, treatment=plan.values,
  ...)` (`pooled_hazards.py:142-167`; `hazard.py:950-1012`). Section 3.2 changes only the per-node
  path of `fit_hazards`. `refuse_pooled_designs` (`pooled_hazards.py:68-94`) refuses multi-node and
  time-varying designs, not an MTP or a dose. At a mixed node the pooled path would predict the
  shifted slots at the observed components, which is rev 1's blocker 2 again. At a continuous node
  it has no slot designs at all.
- **`truncation_curve()` and the replay of an MTP fit, after PR (c).** `_HazardReplay`
  (`estimator.py:1225-1237`) carries `levels` and one set of walk settings. A replay re-targets the
  retained initial hazards with new `g_bounds`. An MTP walk needs its own slot hazards and its own ω,
  rebuilt from the unbounded cumulative at each bound. Section 3.1 adds replay plumbing for (d) only,
  and 3.2 has none.
- **A known-mechanism odds tilt at a later node on a multi-node hazard fit, after PR (a).**
  `LTMLE._resolve_tilts` turns a tilt into a known policy from the declared `(n, K)` matrix at the
  observed history (`estimator.py:4527-4563`; `KnownNodeMechanisms.treatment_at`,
  `known_mechanism.py:427-442`). The path plug-in needs q_k at counterfactual prefixes, and the
  matrix does not have it. The 2.4.2 evaluator calls `regimen.policy_density`, which raises a
  `DataError` at a tilt node (`regimen.py:512-514`). If it read `plan.policy_at` instead, it would
  silently use the observed-history density.

Remediation. For each one, build it with a witness or add a refusal with id, text and a test
before any learner. The cheap route is three refusals: pooled with an MTP regimen
(`api_redirection` to `hazard_pooling='node'`); `truncation_curve()` on a hazard fit with an MTP
walk, unless 3.2 adds per-walk replay state and a replay-equals-refit test; and a tilt node after
the first on a multi-node hazard fit (`api_redirection` to `iterated_mean`).

### 7. Minor: H15 cannot fire in PR (c), and H22 is unreachable

Evidence. H15 ("a modified treatment policy at a node after the first") belongs to PR (c), and 4.2
tests it. In PR (c) a design with a decision after node 1 hits H1 first (`hazard.py:2263-2276`). A
held design's later nodes are identity nodes and never MTP nodes (`regimen.py:1190-1196`). So the
4.2 H15 test cannot reach H15. H22 covers a continuous or mixed node after the first.
`refuse_continuous_assignments` (`regimen.py:1178`) admits only a modified treatment policy at such a
node, so H15 (or H21 at node 1) always applies to the same design. H22's note ("H15 fires first
unless node 1 is categorical") does not match H15's trigger, which ignores node 1.

Remediation. Move H15 and its test to PR (a). State one check order (for example H22 before H15
and H21, so the kind message wins), or drop H22 and let H15 and H21 cover those designs.

### 8. Minor: two (a) mutations cannot show what 4.3 says they show

Evidence. "Copies updated apart" asserts that the always and policy estimates miss by more than
`1e-3` on the correct-mechanism law-as-data witness. Suppose each slot is updated by its own term
and its score reads its own copy's residual. Each path u is then a separate hazard parametrization,
and the exact Duhamel identity holds path by path when g is correct. So P_n Σ_u q κ_u (dN − λ*_u) = 0
gives the exact truth, and the estimates do not miss. Whether they miss depends on which copy the
mutated score reads, and the plan does not say. "Shared slot mass" ("a path shared by two regimens
carries both regimens' mass in one slot") reads as q[r1, u] and q[r2, u] on one slot. That is a
correct representation with no double counting, so it cannot miss either.

Remediation. For "apart", assert the divergence of the copies and assert that the reported estimate
differs from the plug-in recomputed from one copy per prefix. Do not assert a miss against the
truth. For "shared mass", define the mutation as regimen r carrying nonzero q on another regimen's
duplicate slot, so its mass counts twice, and require the miss.

### 9. Minor: the classifier route has no positive witness, and the per-route mutation does not depend on the route

Evidence. At a continuous node the ratio r is the whole route-specific factor (`sequential.py:1450-1468`).
"Drop the ratio" gives ω = w/G on both routes, so the two per-route mutations of 4.2 compute the
same thing. The 4-SE witness uses "a known density passed as a fixed density learner", which is the
density route only. The weight-agreement test names "categorical and continuous" but no route and
no mixed node.

Remediation. Run the weight-agreement test (ω against the iterated-mean weight) per route and at a
mixed node. That ties the classifier ratio to the validated iterated-mean route. Keep one drop-ratio
mutation, or add a route-specific one, such as the classifier fitted with the shift sign reversed.

### 10. Minor: the cap measures the walk only, but the peak can sit in the slot predictions

Evidence. Section 2.4.3 measures "bytes per nTUJ value ... peak resident memory over the walk, by
`tracemalloc`". Two other places hold memory that scales with the slot count:

- `fit_hazards` holds one prediction design per slot and node (`predict = {plan.label:
  history_design(...)}`, `hazard.py:908-911`), and 2.4.4 passes every slot to `fit_mechanism`. Both
  scale as n·U·p per node and do not scale with T·J.
- `iterate="best"` keeps another state (`BestIterate.offer(..., (state, ...))`, `hazard.py:1829`),
  and the replay keeps the initial hazards.

`tracemalloc` traces allocations, not resident memory. A constant measured at one setting will
under-predict on others.

Remediation. Measure the peak over the whole hazard fit at `iterate="best"`. Predict with a two-term
formula (a·nTUJ + b·nUp), or deduplicate the predictions per prefix class, since λ(k | ā_k, W)
depends on the prefix only. Say "traced peak", not "resident".

### 11. Minor: the "fits differ" check needs a committed pilot, and its floor is too weak

Evidence. Section 5 has the design test "compute both on 200 pilot draws". That is 400 LTMLE fits at
n = 2,000, which the fast tier cannot run. The repo pattern is a committed pilot artifact that the
design test reads (`tests/unit/test_eliminated_competing_events_design.py:200-212`). The floor
applies only to the paired-difference SD ratio, at ≥ 0.05. Two efficient estimators differ by
o_p(n^{-1/2}), so a ratio of 0.05 can come from noise. The measure that shows the hazard fit's
advantage, the share of non-monotone iterated-mean curves, has no floor.

Remediation. Name a pilot module whose output is committed and read by the design test. Declare a
floor on the non-monotone share for the cells without isotonic, such as at least 0.10, with its
binomial interval at 200 draws.

### 12. Nit: "a unit whose observed prefix matches no slot has a zero covariate there"

Section 2.4 says such a unit's "hazard never moves". The direction (the 2.4 display) is a function of
the slot prefix and W, nonzero for every unit at every slot. Only its own unobserved-path hazard
(not a slot) stays put. Say so, so that no one zeroes the covariate by observed match.

### 13. Nit: `--studies` takes space-separated slugs

`--studies` is `nargs="+"` (`replay_committed.py:427`). A comma-joined list is one unknown slug,
which fails loudly. Write the list space-separated in 3.0.

### 14. Nit: ω needs the plans after `attach_policy_numerators`

`cumulative_numerator` raises at an MTP node until the fitted numerators are attached
(`regimen.py:1113-1119`, 1802-1832). Section 2.3 should name the attached plans.

## Row checks

- **a.** No finding beyond 4 (study learner) and 3 (H5 text).
- **b.** The theory holds. The design gaps are 5 (dose holds), 6 (pooled, replay) and 9 (classifier
  witness).
- **c.** The prefix and slot-mass definitions are right. The gaps are 6 (tilt), 8 (mutations) and
  10 (cap measurement).
- **d.** The gate's design is right, but the flag (1) and the list (2) must change.
- **e.** The wrong learners are computable on law-as-data and quadrature. The (d) learner is
  degenerate (4), and the "fits differ" pilot needs an owner and a floor (11).
