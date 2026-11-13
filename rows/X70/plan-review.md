# X70 plan review (rev 1)

**Verdict: amend then implement.** Blockers 2, major 5, minor 9, nit 4.

Reviewer: adversarial statistics and code review, 2026-11-13. Code read at cleverly-tmle `main`
9246a334. Part (b) not reviewed (provisional, as accepted). No paper was read; sources were checked
against the records in `docs/references.md`.

The theory of (d), (c) and (a) is sound. Both blockers are in how the plan builds the slots that
the plug-in reads, not in the estimand or the EIF. (a) builds deterministic slots from
`Plan.values`, which is zero-filled off the risk set. (c) builds a vector-with-dose design with
`history_design`, which ignores the assignment at a mixed node. Each one gives a silently wrong
plug-in. The planned witnesses would not catch the second, and would catch only part of the first.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| Shipped engine: slots = levels, `HazardState` `hazard.py:534-663`, `regimen_weights` 788-814, `direction` 1224-1275, `_observed` 1115-1124, `_score_terms` 1127-1166, `solve_per_horizon` 1372-1527, `walk_curve` 1730-1873, refusals 2135-2222 / 2225-2318, `HazardInputs` 357-455, `fit_hazards` 845-948, `level_plans` 757-786 (2.1, 3) | verified |
| Clever covariate `q/(g G_k)·phi`, score read at the observed slot (2.1) | verified (`hazard.py:21-28`, 1137-1151) |
| (d) estimand is the `solve_projection` projection, `U = P_n Σ h φ (Q − m)`, `M = P_n Σ h dm/dη φφᵀ`, every registered link (2.2) | verified (`msm.py:1258-1300`, `Link` 219-256: canonical cumulant loss, so `hφ(Ψ − m)` is the score under every link) |
| (d) D*_β = shipped iterated-mean curve with the cell residual replaced by D⁽¹⁾; same M, same bracket; obs weights multiply the bracket after m; raw scale (2.2, check a) | verified against `msm.py:997-1048` (`_influence`: `data.weights[:,None]*bracket`, `projection.jacobian`, `_raw_first`). Hazard fits have no scaler, so Ψ* enters raw. The plan's formula omits w; see finding 13 |
| (d) per-unit coefficients C = hφ give the universal-submodel direction of the coefficient scores; cell targets fail with a modifier V (2.2, check a) | verified. C depends on (c, V), so Σ_c C h^c is a function of (a, W). Solving the cell scores solves Σ_c C̄ s_c and not P_n Σ_c C_i term_c when C varies with V (`msm.py:36-47` states the same collapse) |
| (d) metric diag(P_n D̃²) at the initial fit; any fixed positive diagonal leaves the solution set unchanged (2.2) | verified as a valid choice; the centring remark is the plan's own, not Remark 2 (nit) |
| (d) H14: the per-horizon algorithm cannot solve scores that span horizons (2.2, Q1) | verified (`target_regimens` restarts from `start` per horizon, `hazard.py:2081-2096`) |
| (d) `estimator.py:4504-4512` refuses msm= + hazard before the block | verified (`refuse_hazard_settings` call; message at `hazard.py:2201-2212`) |
| (c) weighted-loss submodel: covariate φ(k,a,W) at every slot, loss weight ω = w r(A,W)/G_k(A,W) at the observed slot, so the score is the hazard part of D_{d,j,t}; the plug-in P_n Σ_b p_b F*(t | d_b(A,W),W) is a substitution TMLE (2.3, check b) | verified. ω depends on (A,W) only, so the weighted log-likelihood is still minimised by the true hazard. φ at a shifted slot is a function of (a*, W), so copies of one (a, W) move together. The shifted-dose remainder term is exactly zero because the plug-in averages the empirical (A, W) |
| (c) one walk per MTP regimen is necessary: the classifier gives r only at the observed dose, and a covariate must be a function of (a, W); contrasts across walks are differences of two asymptotically linear estimators (2.3, Q2) | verified |
| (c) MTP numerator conventions: categorical g^d(A\|H) (`sequential.py:2080-2106`); continuous r, with the denominator's treatment factor 1 so the bound acts on censoring only (`sequential.py:1450-1468`); `node_ratios` returns the raw ratio over the unbounded g (`sequential.py:4041-4065`) | verified; the plan's wording of the bound is ambiguous, see finding 12 |
| (c) `history_design(1, treatment=..., include_current=True)` builds the design at any assigned dose (`data.py:3387-3420`) | **false at a mixed node** (finding 2); true at categorical and continuous nodes (`dose_block`) |
| (a) EIF: inner sum over paths agreeing with the observed prefix; one term for a deterministic regimen; q(Ā_k)/(ḡc̄) × policy mean of φ over continuations for a policy; reduces to the shipped covariate when held (2.4, check c) | verified by the factorization: P(R_k=1, Ā_k=ā_k \| W) = Π g_s c_s · S(k−1 \| ā), and S(k−1) cancels the derivative of F in λ(k \| ā_k) |
| (a) prefix-class summed update is necessary and sufficient for one law (2.4, check c) | verified. Initial predictions depend on the prefix only (`history_design` holds A_1..A_k). The summed direction is identical across copies, and the clip is elementwise. Sufficiency also needs prefix-consistent held cells (finding 7) and each regimen's mass on its own slot copies only (finding 7) |
| (a) policy densities read `policy_frame`, which holds the observed earlier arms; counterfactual-prefix evaluation is feasible (2.4.2, check c) | feasible; but the policy path zeroes rows off the risk set and collapses one-hot policies at the observed history (finding 1) |
| (a) `cumulative_with_unbounded` evaluates Π g_s c_s "along any plan" (2.4.4) | partly: it reads factors filed by plan label by `fit_mechanism` (`sequential.py:444-489`), so every slot must be passed to `fit_mechanism`, which 3.3 does via `estimator.py:5593` (nit 19) |
| Remainders are sums of products; linear-remainder verdict "no" for (d), (c), (a) (check 2) | verified. No regression or mechanism is fitted on an estimated index. The classifier ratio is fitted on (A, W) and the stacked shifted copies. Passes the audit test |
| Interval ship conditions: (c) coverage read only in both-correct cells (Díaz Muñoz & vdL 2012, 4.3) | verified (`references.md:49-56`) |
| Sources: Moore & vdL 2009 Sections 2, 4, 4.1, 4.1.2; Cai & vdL 2020 Section 2.1, 5, Alg. 2; Rytgaard & vdL 2024 3.1, 3.3 Def. 1, 3.4, Remark 2; Rosenblum & vdL 2010 (14), (17), pp. 12-13; Díaz Muñoz & vdL 2012 Result 1 (5), 4.3; Díaz et al. 2023 Def. 1, Th. 1, (3), 5.4 | verified as recorded, except the uses in finding 15 |
| Docs line cites: roadmap 811-830, line 71, line 85; scope-and-refusals 591-620 (H1/H2 paragraph 612-618, X70 sentence 620); `longitudinal-tmle.md:1230-1268` (held cells) | verified |
| `refuse_pooled_designs` `pooled_hazards.py:68-94`; `_HazardReplay` `estimator.py:1227-1260`; `_run_hazard` 3497-3611; `_hazard_block` 5368; `level_plans` call 5593 | verified |
| `point_survival_hazard_properties.py:30-34`: intercept-only wrong hazard has a zero plug-in contrast | verified |
| Rules read `[W]` only on a design without L (`regimen.py:22-27`) | verified |
| Bit-identity of the held path is protected by a point-survival-hazard fixture test (3, check d) | insufficient (finding 3) |

## Findings

### 1. Blocker: (a) slot paths built from `Plan.values` are wrong off the risk set and for collapsed policies

Evidence. Section 2.4.1 takes deterministic slot values from "the plan's `(n, T)` codes
(`Plan.values`; a rule's codes per unit)". `encode_assignment` starts from zeros and fills only the
rows still in the study at each node (`data.py:3510-3516` and the per-level loop after it). A rule
is not evaluated there either: "replaced by a sentinel" (`regimen.py:428-436`). So even a static
plan holds code 0 after a unit's event or censoring. The plug-in Σ_u q(u|W) F(t | u, W) needs every
unit's full counterfactual path, so these units would read the hazards of the wrong path. Policies
have the same defect: `policy_frame` says the density on a row off the risk set "is overwritten
with zero" (`data.py:3326-3329`), which would give such units zero path mass. Worse, `_resolve_plan`
collapses a policy that is one-hot on the reachable rows into a rule whose values are the argmax at
the **observed** earlier arms, and code 0 off the risk set (`regimen.py:1225-1229`). Take a one-hot
policy that reads the previous arm, such as "stay on the arm you had". A unit that deviated at node
1 then gets the path (d_1, A_1^obs, ...) instead of (d_1, d_1, ...). The iterated-mean recursion
never reads these values off the followers. The hazard plug-in reads them for every unit.

Check (scratch script, since deleted):

```text
$ .venv/bin/python slots.py      # 16 rows, T=2, LongitudinalData.from_frame(..., treatment=["A1","A2"], censoring=["C1","C2"])
                                 # plans = resolve_plans(resolve_regimens({"always": (1,1)}, data.n_times), data)
always values:
 [[1. 1.]
 [1. 0.]      <- row censored at node 1
 [1. 0.]      <- row with an event at node 1
 [1. 1.]
 ...
```

The law-as-data witness of 4.3 has dropout and events, so it would catch the zero fill. It would
not catch the collapse unless it includes a one-hot policy that reads the earlier arm.

Remediation. In 2.4.1 and 2.4.2, build each slot's path from the regimen itself on every row.
Broadcast static labels. Evaluate a rule on `[W]` for every row, which is possible because the
design has no L. Evaluate a policy along each enumerated prefix for every row, without the
zero overwrite. Turn off point-mass collapse on the hazard multi-node path
(`_collapse_point_masses=False`), or re-evaluate each collapsed node along the prefix. Add a witness
on a law with early events and censoring and a one-hot policy that reads the previous arm. Add a
mutation that builds the slots from `Plan.values` and must miss the truth.

### 2. Blocker: (c) a vector with a dose would be predicted at the observed components

Evidence. Section 2.3 relies on `history_design(1, treatment=..., include_current=True)` to build
the design "at any assigned dose", and 3.2 feeds slot plans to `fit_hazards`, which calls exactly
that (`hazard.py:908-911`). At a mixed node, `history_design` ignores `treatment` and appends
`self.component_design(t)` of the observed components (`data.py:3462-3466`: "Every plan holds a
joint policy at a mixed node, whose plan column is the observed treatment"). `encode_assignment`
also writes the observed treatment at a mixed node (`data.py:3518-3523`). So every "shifted" slot
of a `JointPolicy` would get the observed-slot hazards. The estimate would be the natural-course
risk, reported as the policy's. `component_design(time, values=...)` (`data.py:2284-2307`) can
build the shifted block, but nothing in the plan calls it. Neither section 4.2 nor the
`hazard-mtp` study has a mixed-node witness or cell, so nothing would gate this.

Remediation. Either build the mixed-node slot designs with `component_design(1, values=branch
values)` from `Plan.carry_targets(1)`'s `(n, d)` blocks, and add a law-as-data witness with a
categorical × dose vector, a mutation that predicts at the observed components (it must miss), and
a study cell. Or keep H11's "is a vector with a dose" leg in (c), with its roadmap id, and remove it
from 1.1.

### 3. Major: the bit-identity gate does not cover the consumers of the changed hazard internals

Evidence. Section 3 promises "a test that a held fit is bit-identical to `main` on the
`point-survival-hazard` fixtures". PRs (c) and (a) change `_score_terms`, `scores`, `influence`,
`direction`, `walk_loss`, `solve_per_horizon`, `hazard_inputs` and `fit_hazards`. Other code
imports these: `SurvivalCTMLE` (`collaborative.py:82-93`: `HazardInputs`, `HazardState`,
`fit_hazards`, `hazard_inputs`, `influence`, `solve_per_horizon`, `walk_loss`), `SurvivalDRTMLE`
(`drift.py:76`, 200-201, 1828) and separable effects (`separable.py:84`). Their registered studies
(`survival_ctmle`, `survival_dr_tmle`, `separable_effects`, `survival_node_bounds`, the LTMLE
survival and competing canonicals) could move while the point-survival-hazard fixture stays put.
The repository already has the right instrument. `tests/unit/test_hazard_block_pin.py:1-15` records
`python -m tests.canonical.replay_committed replay --studies
canonical-ltmle-survival,canonical-ltmle-competing,survival-node-bounds,separable-effects,canonical-ctmle-selector
... compare BASE HEAD --rtol 0 --same-source`.

Remediation. In each PR, run that replay at relative tolerance 0 over every registered study that
runs hazard code (add `survival-ctmle`, `survival-dr-tmle`, `point-survival-hazard` and
`point-survival-curve(-crossfit)` if they touch `hazard.py`). Extend `test_hazard_block_pin.py` with
one pinned `SurvivalCTMLE` and one `SurvivalDRTMLE` value.

### 4. Major: the new refusal codes break the refusal contract and its fast-tier test

Evidence. H5 (narrowed), H15, H16 and H17 are declared "`implementation_gap`, no roadmap". Section 6
also drops `HAZARD_ROADMAP` from the remaining messages in PR (b). `Refusal` documents that "an
IMPLEMENTATION_GAP refusal always names one" (`_refusal.py:76-78`).
`tests/unit/test_refusal_codes.py:569-600` (`test_every_literal_gap_names_a_roadmap_id`,
`test_every_module_level_gap_record_names_a_roadmap_id`, with the failing example
`CapabilityError('x.', reason=RefusalReason.IMPLEMENTATION_GAP, alternative='y.')`) fails any such
raise.

Remediation. For each of H5, H15, H16 and H17, decide in rev 2 between a roadmap id (a new row, or
an existing one that covers it) and a code whose contract fits. H16 and H15 name a working
alternative but are still gaps. Record the choice in the H-table text of 1.2.

### 5. Major: compositions that become reachable are neither built nor refused

Evidence. Removing H1, H7 and H11 opens these compositions, and the plan addresses none of them:

- **msm= with an MTP regimen** on hazard. Each MTP regimen has its own walk (2.3), but a
  coefficient score sums cells across regimens, so no walk solves it. Iterated-mean msm= accepts MTP
  plans (`fit_regimens_msm` reads `plan.cumulative_numerator`, `msm.py:640`).
- **Separable regimens beside an MTP regimen.** With any separable plan, `_run_hazard` sends every
  plan to `target_separable` (`estimator.py:3576-3592`). Only H7 keeps MTPs out of it today.
- **An MTP at node 1 on a multi-node design** (after PR (a)). (c) is held-only and H15 covers only
  later nodes.
- **A continuous or mixed node after node 1** on a multi-node design. H11 reads `node_kind(1)` only
  (`hazard.py:2293`), and (a) declares "categorical treatment at every node" without a refusal.
- **`markov_order=` on a multi-node hazard fit.** It is accepted on non-held designs
  (`longitudinal-tmle.md:1757`), and `history_design` then windows the earlier arms
  (`data.py:3445-3452`). The hazard is then restricted to the window, and the prefix classes of 2.4
  no longer match the model. The EIF under a Markov restriction is a projection, which the plan
  does not derive.

Remediation. Give each one an explicit refusal with id, text and test before any learner, or build
it with its witness. These are well-posed compositions, so CLAUDE.md requires an explicit refusal.

### 6. Major: msm= over multi-node regimens ships without a witness or a study

Evidence. Section 1.1(d) covers "every design the hazard engine fits (after PR (a), multi-node
designs too)". Section 7.3 says the multi-node MSM cells "enter `hazard-msm`'s next regeneration,
not a rerun now". Section 4.3 has no MSM test. That composition joins new code from two PRs: the
per-unit coefficient direction and the prefix-class sum. It would ship with no exact-law check and
no registered cell, which defers its evidence out of the row.

Remediation. In PR (a), add a law-as-data witness for msm= on the 4.3 law, with exact projection
equality and the cell-target mutation. Add an MSM cell to `hazard-multinode`, or refuse msm= on a
multi-node hazard fit until a study in this row covers it.

### 7. Major: held cells and slot mass are not defined per prefix, so copies of one hazard can diverge

Evidence. Section 2.4.5 defines empty and full cells "per (node, slot) over the units whose observed
prefix matches the slot". Rule slots carry per-unit paths (2.4.1). Suppose a rule slot and a static
slot share a prefix for some units. Their follower sets differ, so one copy can be held at zero
(logit −∞, `hazard.py:621-622`) while the other copy of the same λ(k | ā_k, W) is not. That breaks
the "one law" property the plan's bit-equality test asserts. Slots that coincide across regimens
"stay separate rows" (2.4.1). The direction and score sum over slots with q_r(u), so each regimen's
q must be zero on the other regimens' copies, or that mass is counted twice. The plan writes `q` as
"`(R, n, U)` path probabilities" and does not say this. (c) also says nothing about held cells: the
shipped `(T, L, J)` masks broadcast over levels (`hazard.py:1053-1061`, 621-622) and do not fit
per-unit slots.

Remediation. Define held cells per (node, prefix value ā_k), so that every copy of a prefix shares
the hold. In (c), map the `(T, L, J)` level cells onto each unit's slot values at a categorical node,
and state that a continuous dose has no held cell. Define `q[r, i, u]` as zero outside regimen r's
own slots. Add a test that copies stay bit-equal on a law with an empty prefix cell and with two
regimens sharing a path.

### 8. Minor: two (d) tests cannot pass with a correct implementation

Evidence. "Saturated equivalence ... per-cell one-step estimates within `1e-12`" (4.1). With a
saturated V-free design the two solution sets agree, but the walks use different metrics (Σ over
coefficients against Σ over cells) and different directions (`walk_curve`,
`hazard.py:1789-1812`). Each stops once its relative score is below `tol`, at different hazards, so
the plug-ins differ by far more than 1e-12. "Drop M⁻¹ ... the right curve matches the exact SD
within `1e-9`" is on "the same law", whose hazard learner is wrong. D*(P*) at a wrong hazard is not
the EIF at P₀.

Remediation. Run both tests with the saturated hazard on law-as-data. The initial score is then
zero and the walk does not move, as in `test_hazard_survival_law.py:1-9`. Otherwise compare at a
tolerance derived from `tol`.

### 9. Minor: the (a) "node-1 weight only" control law cannot be zero-bias

Evidence. The control's later treatment is "randomized at 1/2 for every unit". Dropping g_s = 1/2
for s ≥ 2 multiplies node k's covariate by 2^{k−1}. The solved equation becomes
Σ_k 2^{k−1} P₀[H_k res_k] = 0, so the bias is −P₀ Σ_k (1 − 2^{k−1}) H_k res_k(P*) ≠ 0 in general.

Remediation. Use a control law whose dropped factors equal one along the regimen's paths, for
example later treatment that copies the previous arm for the always and never regimens (the
held-reduction law of 4.3).

### 10. Minor: (c) continuous witness has no wrong hazard and no ratio mutation

Evidence. 4.2's continuous witness names no hazard learner, and the drop-ratio mutation runs on the
categorical law only. The continuous weight takes a different code path: the treatment factor is 1
and the ratio sits in the numerator (`sequential.py:1450-1468`). The density and classifier routes
differ again.

Remediation. Pass a wrong hazard with the known density, so the 4-SE check rests on the ratio. Add
a drop-ratio mutation on the continuous law for each route, required to miss by more than 6 SE.

### 11. Minor: hazard-msm and the "fits differ" acceptance are not quantified

Evidence. The roadmap wants each study "on a law where the per-horizon and the hazard fits differ".
Section 5 only asserts this, and with a correct g both fits are consistent for the same target.
`hazard-msm`'s reporting cell "with and without `isotonic=True`" cannot run with isotonic: msm= with
isotonic stays refused (narrowed H5). Section 5 also names no wrong hazard learner for any part,
and 2.2's (d) witness learner (intercept per node) gives a plug-in β_aV of exactly zero. That is
fine for the unit witness but is the trivial case for a study.

Remediation. In each design test, declare and compute the measure of difference. Examples: the
share of replicates with a non-monotone iterated-mean curve, and the paired-difference SD over the
efficiency SD at the declared n. Name each part's wrong hazard learner and compute its exact-law
plug-in bias. Drop the isotonic leg from `hazard-msm`.

### 12. Minor: (c) MTP weight and mechanism evaluation are under-specified

Evidence. 2.3 says "r is the iterated-mean fit's ratio (`node_ratios`) and 1/G_k its retention ...
`g_bounds` bounds the cumulative product g G_k". `node_ratios` is g^d / g over the **unbounded** g
(`sequential.py:4060-4064`). Combining it with a bounded gG_k divides by g twice at a categorical
node, or leaves g unbounded. 3.2 also has the mechanism "fitted at the slot plans as well". A
continuous slot plan reaching `_continuous_node_ratios` breaks its stated assumption that "every
plan holds a modified treatment policy at a continuous node" (`sequential.py:2127-2130`). The
weighted loss needs no mechanism at a shifted dose anyway.

Remediation. State ω_k = w · `plan.cumulative_numerator(data)[:, k]` /
`mechanism.cumulative(data, plan, g_bounds)[:, k]`, the iterated-mean convention. Evaluate the
mechanism at the MTP plan only, not at its slot plans.

### 13. Minor: (d) result plumbing

Evidence. `MSMRegimenFit.converged` is `all(node.converged for node in self.nodes) and
self.projection.converged` (`msm.py:537-538`). With `nodes=()` it ignores the hazard walk. The D*_β
of 2.2 omits the observation weight, which `_influence` applies to the bracket after subtracting m.
The walk's declared stopping rules (`_rule_state`) and `iterate="best"` read target curves, which
must also go through the combination.

Remediation. Make `converged` read `hazard.converged` when set. Write D*_β as
M⁻¹ Σ_c hφ · w(term_c + Ψ*_c − m), with M = `projection.jacobian`. List `_rule_state` among the
combined quantities.

### 14. Minor: the cap is sized per array, not by peak memory

Evidence. 2.4.3 sets 5×10⁷ floats, "about 400 MB per array". A walk step holds the state (logits,
hazards, incidence, survival), a candidate state, the direction, and the per-regimen `inner`
temporaries (`hazard.py:1259-1271`, 1812). That is about eight to ten such arrays, or 3 to 4 GB at
the cap.

Remediation. Measure peak memory in the smoke at a cap-sized fixture, and set the limit from that
measured peak and a stated target, such as 2 GB.

### 15. Minor: source uses beyond the records

Evidence. `references.md:713-720` records Díaz et al. (2023) Theorem 1 as identification only. 2.3
cites "Díaz et al. 2023, Theorem 1" for the EIF, and Section 0 cites "Section 4" for the
non-pathwise-differentiability of a static dose, which is not recorded. Section 2.2 calls β "the
Rosenblum and van der Laan (2010) parameter, (14), for every link", but the record limits (14) to
the logit MSM (`references.md:1863-1872`). The record routes other links to `msm-projections.md`.

Remediation. Cite the EIF as Díaz Muñoz & vdL (2012), Result 1 (5), extended by the chain rule
(the plan's own derivation), or record the EIF locator first-hand. Drop "Section 4" or record it.
Cite (14) for the logit link and `msm-projections.md` for the others.

### 16. Minor: the docs list is incomplete

Evidence. Grep of `docs/` and `tests/` for X70 and H1, H2, H5, H7, H11 finds pages and tests the
plan omits:

- `docs/architecture-invariants.md:765-771` states that hazard targeting "requires a held baseline
  decision ... (H1 to H3, H7 and H11)".
- `scope-and-refusals.md:109`, the summary row.
- `longitudinal-tmle.md:1344` ("each refusal H1 to H11") and :1376 ("refused ... `msm=` (H5)").
- The per-study `docs/technical-reference/method-evidence/<study>.md` pages and the
  `validation-grid.md` rows.
- The H4 message (`hazard.py:2192-2200`, scope table line 597), which says "on a survival design
  with one baseline treatment" and is false after (a).
- `tests/unit/test_longitudinal_mixed_node.py:466`, the H11 vector test.
- The `test_hazard_refusals.py` module docstring.

Remediation. Add these to section 6 in the PRs that change them.

### 17. Nit: line cites

`hazard.py:900-918` should be 927-940 (`cross_fit_predictions(..., predict_designs=...)`).
`msm.py:285-296` should be 305-312 (`fluctuation_design`). The shipped wrong-hazard double-robustness
witnesses use `abs=1e-8` at `tol=1e-10` (`test_hazard_survival_law.py:206`, 336). The plan's
`1e-9` may need the same.

### 18. Nit: notation

φ names both the MSM design vector (2.2) and the hazard factor φ_{j,t}. Rename one.

### 19. Nit: wording

`cumulative_with_unbounded` reads factors that `fit_mechanism` filed by label, so slots must be
passed to `fit_mechanism`. 3.3 does this. 2.4.4 should say so instead of "along any plan".

### 20. Nit: H17 text and truths

H17's text counts n·T·U but the cap counts n·T·U·J. Law (ii) of `hazard-mtp` has a continuous dose,
so its truth comes from quadrature, not from "exact truths on finite laws".

## Row checks

- **a.** The direction is right, and the claim that cell targets fail with a modifier V is right.
  The metric is valid. Projection via `solve_projection` plus D*_β matches `_influence`
  (raw scale, weights on the bracket, M from the projection) once the weight is written in
  (finding 13).
- **b.** The weighted-loss submodel is a valid TMLE, including at the shifted slots, and one walk per
  MTP regimen is necessary. Contrasts across walks are valid. `g_bounds` handling is right if the
  weight is the iterated-mean one (finding 12). The design fails at a mixed node (finding 2).
- **c.** The EIF is correct for deterministic regimens and for known policies at later nodes. The
  prefix-class sum is necessary and sufficient, given prefix-consistent holds and own-slot mass
  (finding 7). The cap and policy evaluation are feasible, but the slot paths must not come from
  `Plan.values` or the collapsed policy (finding 1).
- **d.** The branching is sound in design, but the gate is too narrow (finding 3).
- **e.** The plan states the intent, but neither the "fits differ" measure nor the wrong learners are
  fixed (finding 11). Targeting necessity is set up correctly against the intercept-only trap. The
  both-wrong cell's power is to be computed in the design test, which is acceptable.

## Open questions

1. **Per-horizon algorithm with `msm=`.** Refuse (H14), as recommended.
2. **One walk per MTP regimen.** Agree. It is necessary for the classifier route, and contrasts are
   valid. Refuse msm= beside an MTP regimen (finding 5).
3. **Policies at later nodes.** Enumerate with the cap, as recommended. Build the paths from the
   regimen on every row (finding 1).
4. **Cap value.** Fix it in code, not as a keyword. Set it from the measured peak (finding 14).
5. **PR split.** Accepted already. No comment.
