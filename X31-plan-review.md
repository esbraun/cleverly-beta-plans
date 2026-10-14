# X31 plan review (rev 1 plan, cleverly-tmle main 8e90718)

Reviewer: plan-review subagent. Scope: `X31-plan.md` against `CLAUDE.md`, `AGENT-BRIEF.md`,
`docs/roadmap.md` (X31, Eligibility, Definition of done) and the code at 8e90718. Every file:line
below was opened and checked at that commit.

Counts: **0 BLOCKER, 4 HIGH, 10 MEDIUM, 7 LOW.**

## Verified claims

| plan claim | verdict |
| --- | --- |
| `data.py:392-401` refusal; `data.py:502` reads `node_block[0]` | correct. Line 502 is unreachable today, because 392-401 refuses every vector node with a continuous component first. It is a latent shape, not a live bug |
| `policy.py:1102` `check_continuous_policy` | correct |
| `density_ratio.py:49-137` scalar `classifier_ratio`, `reshape(-1)` | correct (lines 98-100, 111). The `reshape(-1)` on `observed` silently flattens an `(n, d)` input to `n*d` today |
| `_nuisance.py:1216-1228` classifier branch | correct. Note that a second classifier branch at `_nuisance.py:1311-1319` serves categorical treatments |
| `sequential.py:768-949` `fit_mechanism`; `1512-1565` `outcome_design` | correct |
| `regimen.py:899-934` `_resolve_mtp_node` | correct |
| `lmtp_policy_adapter.R:112-113` one column per node | correct: `shifted[[trt[[node]]]] <- ...` is a recursive index for a length-2 `trt[[node]]` |
| `test_t4_a_saturated_classifier_returns_the_ratio...`, `test_t4_the_classifier_folds_split_units...` | exist, `tests/unit/test_policy_point_exact.py:590,605` |
| mutation template `test_longitudinal_mtp_targeting.py:206-300`; `tests/unit/_source_mutation.py`; `tests/longitudinal_mtp.py:_vector_map` | exist |
| `scope-and-refusals.md:59`, `:419`; evidence page `:291` | correct; also `longitudinal-tmle.md:361-362` and the roadmap row 1.18 table entry |
| `lmtp` 1.5.4 has no density route | correct: `lmtp` estimates every ratio by classification |
| "one fold, so these are exactness pairs" for the **point** scenarios | **wrong**, see H3 |

## Scientific assessment

**Identification and ratio existence.** Díaz, Williams, Hoffman and Schenck (2023), Section 2
(journal page 849) lets $A_t$ be a vector. Theorem 1 identifies the MTP mean for any $A_t$, and the
efficient curve uses $r_t = g^d_t / g_t$ as a Radon-Nikodym derivative. The classifier identity
of Section 5.4, odds of the stacked label $= dP^d/dP$, holds for any common dominating measure,
including counting x Lebesgue. So the classifier route is valid on a mixed node whenever
$g^d_t \ll g_t$ and the ratio is bounded.

The plan's frame rule is a **sufficient** condition for existence. For fixed $(c, h)$, each dose
map is piecewise smooth invertible in its own dose. The Jacobian is then diagonal and nonzero, and
the law of the mapped doses on each categorical slice has a density. A categorical map that reads
the natural dose only restricts that density to a measurable set, so existence still holds. The
rule is **not necessary**: a triangular map $(d_1, d_2) \mapsto (d_1, d_2 + f(d_1))$ has
Jacobian determinant 1. The refusal of cross-reading maps (Q4) is a scope choice, and the docs must
say so. Positivity is a separate condition. When the categorical map moves $c \to c'$, the
support of $D \mid C=c, H$ must sit inside the support of $D \mid C=c', H$. The plan states only
"exists and is bounded" and should name this condition in the contract and the support warning
(L5).

**Linear-remainder check.** "Not exposed" is correct. The stacked classifier regresses the label
on $(A_t, H_t)$ with observed columns only. The sequential regression uses $\bar Q_{t+1}$ as a
pseudo-outcome, not as a regressor. No reduced regression on an estimated index appears. The
locator is wrong (L1).

**Inference.** The intervals inherit the scalar classifier route's status and Theorem 3 (page
853) conditions: the product-rate condition, bounded ratios, and positivity. That is the right
scope. The plan ships no interval outside it.

**Is the saturated classifier exact on a coarse law?** Yes, under three conditions the plan
should state. (i) `Folds.single`, unit weights, and a frame that realises the law by integer
counts (`tests/discrete_law_longitudinal_mtp.py:70-86` pattern). (ii) Every stacked cell with label
1 also holds label-0 mass. Otherwise $\hat u = 1$ hits `_ODDS_GUARD` (`density_ratio.py:46`) and
the "ratio" is $10^{12}$. So every coarse-law policy must stay on the grid, for example by a
`cap` at the grid maximum. (iii) `CellMeans` partitions by distinct design row, so the encoding
of the categorical component (indicators or codes) cannot matter. Under these conditions the odds
are $N P(d(A,H)=a, H=h) / N P(A=a, H=h)$, the exact ratio.

## HIGH

### H1. The point-treatment kind dispatch fails open, and the guard covers fit entries only

Evidence. The package branches on `is_continuous_treatment` or `treatment_kind ==` 67 times in 23
modules. A new kind `"vector"` is not `"continuous"`, so every `else` branch reads it as a
discrete treatment. Concrete post-fit paths on the one route the plan supports:

| path | file:line | what happens on kind `"vector"` |
| --- | --- | --- |
| `res.diagnostics.support()` | `assessment.py:2454-2462` | `check_policy_support(..., data.treatment, propensity=... if is_continuous_treatment else ...)` takes the discrete branch |
| result-level readers | `assessment.py:555`, `:3740` | `continuous` reads `False` |
| sensitivity | `sensitivity/evalue.py:366`, `missingness.py:159`, `_derived.py:78`, `_parameters.py:155,241`, `_simulated_confounding_request.py:192,297,310,1012,1038`, `_simulated_confounding_fixed.py:138,249` | each reads the treatment as discrete |
| ratio evaluation | `policy.py:1684` (`a = treatment.reshape(-1)`), `density_ratio.py:98` | an `(n, d)` array flattens to `n*d` rows with no error |
| CausalStudy | `study.py:2167`, `:2575`, `:2772`, `:2793` | `design.treatment_kind == "continuous"` decides the supported axes |

The plan's guard `require_scalar_treatment` runs at "the shared estimator entry and every other
public consumer", and its test fits every estimator. No list of consumers exists, and the test
never calls a post-fit method on the supported result. An `(n, d)` array does not fail loud
either. Comparisons broadcast and `reshape(-1)` flattens.

Remediation. Make the predicate fail closed. On kind `"vector"`, `is_continuous_treatment`,
`is_binary_treatment`, `arm_codes`, `n_arms` and `treatment_levels` raise `CapabilityError`. Only
the code that first asks `treatment_kind == "vector"` reads the components. Then every unported
consumer refuses by construction. Add a test that builds the supported vector result and calls
every public method of the result, its `diagnostics`, `sensitivity` and `retarget`/
`truncation_curve`/bootstrap paths. Each call returns a value or raises `CapabilityError` with the
follow-up row's name. Enumerate the methods from the result class, not by hand. Add
`dumps`/`loads` round trips for the vector result.

### H2. The longitudinal scalar marker is read outside `data.py`, and the plan does not define `is_continuous_node` for a mixed node

Evidence. Readers of `treatment[:, t-1]` or `is_continuous_node` outside `data.py`:
`regimen.py:721,797,917-918,928,956-960`; `sequential.py:749,755,830,849,1016,1028,1248,1284,1450,
1552,1613`; `validation/longitudinal.py:702-719` (the treatment report reads the dose or casts
codes); `study.py:861-866` (the `continuous_treatment` declaration check); `known_mechanism.py:423,
542`. The marker `0.0` is a valid level code, so a reader that takes the categorical branch
indexes level 0 and continues. A reader that takes the continuous branch reads a constant zero
"dose". The plan's grep test covers "the module" only. The plan replaces `continuous_nodes` with
`node_kinds` but never says what `is_continuous_node(t)` returns at a mixed node. Every site above
depends on that answer.

Remediation. Make `is_continuous_node(t)` and a new `node_codes(t)` raise on a mixed node. Add
`node_kind(t)` and `node_values(t)` (`(n, d_t)` for every node, `d_t = 1` for a scalar node). Port
each site listed above explicitly, and record the list in the plan. Make the guard test
package-wide: an AST walk of `src/cleverly/` that fails on any `.treatment[` or
`is_continuous_node` read outside an allow-list of dispatching functions. `study.py:861-866` must
compare the declared `continuous_treatment` with component names, not node names.

### H3. The point paired cells are not exactness pairs

Evidence. `tests/studies/canonical_policy_point_mtp.py:22-31` states that point TMLE targets with
the covariate submodel over the observed and policy doses, and `lmtp` with the ratio-weighted
intercept fluctuation. "The paired rows are read under the default margins and are not an
exactness check." Only the longitudinal one-fold scenarios are exactness witnesses
(`canonical_longitudinal_mtp.py:37-44`, `SMOKE_GATE = 1e-6` at `:179`). The plan declares
`point_vector_mixed` and `point_vector_categorical` as exactness pairs under `SMOKE_GATE`. A
pre-declaration smoke run would fail, or worse, the gate would be loosened to pass.

Remediation. Declare the point scenarios as margin-read pairs, as `policy-point-mtp` does. Match
the outcome design on both sides (the point study uses `SL.glm.quadratic` for `[A, A^2, W]`; the
vector design needs the same columns, flag included). Record the initial estimates as the
nonzero targeting witness that `method-benchmarking.md:36-38` requires. Keep `SMOKE_GATE` for
`longitudinal_vector_mixed` only.

### H4. The witnesses cannot see three components the plan claims to cover

Evidence and remediation, one row each.

| gap | why it is blind | remediation |
| --- | --- | --- |
| M3 (dose map reads the shifted flag) against W4 | W4 shifts the dose "only when `flag == 1`" and does not move the flag. Then shifted flag = natural flag, and M3 changes nothing | give W4 a policy that moves the flag (for example sets it to 1) **and** gates the dose on the natural flag. Require the truth under M3 semantics to differ by at least `1e-2`. The two-node encoding of the same columns computes the M3 estimand, so the oracle can compute both |
| targeting-side vector terms: point `ratio_at[:, s, c]` at the joint shifted value, and the longitudinal fluctuation weights | with a saturated outcome regression on the exact law the fluctuation coefficient is 0 for any ratio, so these terms vanish at the truth. W1 and W3 see the ratio through the influence curve only | add a misspecified-outcome witness on a sample (the M9 template, `test_longitudinal_mtp_targeting.py:293-300`): `|mean(IC)| < 1e-10` after targeting, plus a mutation that evaluates `ratio_at` with one component at its natural value and is caught above `CAUGHT` |
| the censoring design after a mixed node, and the earlier-node block of `outcome_design` | W5 names `history_design` only. Censoring reads `history_design(include_current=True, treatment=plan.values)` (`sequential.py:906-909`); `outcome_design` reads `plan.values` for earlier policy nodes (`sequential.py:1548-1564`), which holds the marker at a mixed node | add a censored coarse law whose retention depends on both components, and a law where $A_1$ enters $\bar Q_2$ directly. Add mutations that drop a component from each design |

## MEDIUM

### M1. The eligibility record uses a step that is not on the standard list

Evidence. Plan section 2 calls the change of variables per component a standard step. The
Eligibility table (`roadmap.md:265-274`) does not list it. The roadmap readiness is "published
support; pending source read". Remediation. Frame the classifier route as published support:
Section 2, page 849 (vector $A_t$), Theorem 1, Section 5.4, and Theorem 3, page 853. State the
Assumption-4 analogue as a sufficient pre-fit guard. If the contract still claims a natural
extension, add a row to `docs/technical-reference/natural-extension-verdicts.md` with base,
steps, objection search and inherited conditions, as rows (a) to (o) do.

### M2. The point API for a mixed vector is not specified, and the CausalStudy spine is missing

Evidence. `CausalData.from_frame(treatment: str, treatment_kind: Literal["discrete",
"continuous"])` (`causal_data.py:234,245`) has no way to say which component is a dose. The plan
never names one. `PointTreatmentDesign.treatment: str` and `treatment_kind` (`study.py:463,473`)
cannot express a vector. `LongitudinalDesign` already takes `treatment: str | Sequence[str]`
(`study.py:738`), but its declaration check (`study.py:861-866`) compares node names.
Remediation. Specify the keyword (for example `continuous_treatment=["dose"]`, as on
`LongitudinalData`) and its interplay with `treatment_kind`. Port both CausalStudy designs, or
refuse a vector there with a pinned message. The existing `test_t11_a_study_identifies_and_estimates_a_contrast_of_policies`
(`test_longitudinal_mtp_compositions.py:365`) is the template for a spine witness.

### M3. Part (a1) widens to every categorical estimand without evidence

Evidence. Plan 3.2: "Every categorical estimand then works on joint levels." The roadmap asks for
"a joint policy, on the routes the longitudinal vector node uses". Tuple labels enter estimand
names (`ey[(0, 1)]`), contrast parsing, reports and serialization. Remediation. Either limit (a1)
to `policies=` and a static tuple, or add one equivalence witness. Every default estimand of a fit
with `treatment=["A1", "A2"]` must equal the same fit on a pre-combined single column, label map
aside. Add name-parsing and `dumps`/`loads` round trips for tuple labels.

### M4. The composition matrix is not enumerated

Evidence. The shipped scalar MTP composes with survival, competing risks, censoring, weights,
clusters and truncation replay (`test_longitudinal_mtp_compositions.py:101-333`), cross-fitting
and `msm=` (`longitudinal-tmle.md:362-366`), and bootstrap. The point route composes with `delta=`,
`strata=`, `n_folds`, `intermediate=`, `id=` and weights. Plan 4.3 says only "whatever the scalar
classifier route supports". The Definition of done needs a pinned pre-fit refusal for every
well-posed composition still refused. Remediation. Add a table to the plan: one row per
composition and node kind, with "witness" or "refusal test" and the test name.

### M5. Row subsets can misalign the new component storage

Evidence. `LongitudinalData.subset` (`data.py:1290-1343`) indexes each row field by hand.
`test_every_field_has_a_subset_rule` (`test_ltmle_bootstrap.py:81-84`) checks only that a new
field is listed. The identity-subset tests (`:86-106`) cannot see a field that is not indexed. A
bootstrap draw keeps `n`, so a missed field misaligns silently. Remediation. Add a non-identity
subset test on a mixed container (reversed rows plus duplicates) that compares `node_values(t)`
with the parent's rows. Do the same for `CausalData.subset` (`causal_data.py:1015`).

### M6. Bit-identity is claimed for `classifier_ratio` only

Evidence. The `node_kinds` refactor, `history_design`, `policy_frame`, `encode_assignment` and
`outcome_design` sit on every longitudinal path. W6 pins `classifier_ratio` only.
Remediation. Run `python -m tests.canonical.replay_committed replay` (it exists for this purpose,
`tests/canonical/replay_committed.py:1-35`) on `longitudinal-mtp`, `policy-point-mtp`,
`stochastic-categorical-ltmle`, `point-survival-policies` and the categorical LTMLE studies. Record
the result in the PR. File the run in the study queue if it exceeds the cloud limits.

### M7. The `Randomizer` refusal inside `JointPolicy` is not needed

Evidence. The stacked classifier already takes `(probability, target)` branches
(`density_ratio.py:57,103,107-110`). The longitudinal route passes them
(`sequential.py:1306-1322`). The point route gives each branch a column and a `mixing` row
(`policy.py:1688-1726`). A vector branch is the same code with an `(n, d)` target. Remediation.
Ship a known `Randomizer` at the `JointPolicy` level, with one exact-law witness. Keep
`RiskRatioTilt` refused: it reads $g(c \mid h)$, which the classifier route does not fit, and
page 850 limits the efficiency theory to regimes that do not depend on $P$.

### M8. The study's `component_necessity` control does not fit the oracle classifier

Evidence. `OracleLogOdds` computes $\log r$ from fixed design positions
(`longitudinal_mtp_common.py:667-690`, `policy_point_mtp_properties.py:122-154`). "The M1
classifier (blind to `flag`)" has no defined form in a study. A source mutation is not a study
input. Remediation. Either define a flag-blind oracle feature (the log ratio of the dose
marginal over the flag), compute its exact-law bias and power in the design test, and declare
the power floor, or drop the cell. The fast-tier M1 already shows that the component matters.

### M9. The density-route refusal needs a remedy, and the new row needs a contract

Evidence. `ratio="density"` is the default (`tmle.py:838`; `LTMLE` `ratio` check at
`estimator.py:2855`). So a user's first fit on a mixed node is refused. Remediation. The refusal
names `ratio="classifier"` first and the new row second. The new roadmap row carries a readiness
label, its eligibility reading and a details section, as every row does. See Q1.

### M10. State the natural-flag semantics, and tie it to the shipped path

Evidence. In the g-formula a later node reads the **intervened** earlier treatment. So two
consecutive nodes (flag, then dose) give the dose map the shifted flag. `JointPolicy` gives it the
natural flag. `lmtp`'s shift function for a vector node also reads the natural values. The two
estimands differ whenever the flag moves. Remediation. Document the difference in
`longitudinal-tmle.md`. Add an exact-law equivalence witness: with an identity flag map, a
`JointPolicy` fit equals the two-node fit of the same columns. That ties the new path to the
shipped scalar classifier path.

## LOW

| id | finding | evidence | remediation |
| --- | --- | --- | --- |
| L1 | wrong remainder locator | plan 4.4 cites "Theorem 2's remainder". `references.md:666-680` records Theorem 3, page 853, as the TMLE limit | cite Theorem 3, page 853 |
| L2 | confused section mapping | `references.md:663-667` records a first-hand read of the published PDF (Section 5.4, Theorem 1, Equation (3)). `references.md:731-733` says arXiv v4 has the same Sections 5.2 and 5.3. The brief's "published 5 is arXiv 4" describes another version | cite the published locators from `references.md`. Read Hoffman et al. (2024) in its published form before citing a locator from it |
| L3 | the new adapter cannot reuse `lmtp_policy_tmle` by sourcing | `lmtp_policy_adapter.R:112-113` assigns one column per node inside the function | redefine the function in `lmtp_vector_adapter.R`, or edit the shared adapter and add a `provenance-revisions.md` row for each of the four studies that hash it (`longitudinal_mtp`, `policy_point_mtp`, `stochastic_categorical_ltmle`, `point_survival_policies`). `as_label` applies to every `trt` column (`lmtp_mtp_adapter.R:54-56`), so keep the flag binary or make it per column |
| L4 | known mechanism at a longitudinal mixed node | `known_mechanism.py:542`, `sequential.py:1016` read level codes | refuse it pre-fit with a pinned message |
| L5 | support warning per categorical cell | `_warn_outside_support` (`policy.py:2010-2046`) compares one dose range | compare the shifted dose with the observed range inside the target flag cell, and name the positivity condition above |
| L6 | ordinal code as a classifier feature | the categorical classifier branch feeds the level code as one column (`policy.py:1684,1710-1720`); joint codes in (a1) are arbitrary | use component indicators in the classifier design for (a1) and (a2) |
| L7 | missing study numbers | no budget figure, no nonzero targeting witness, no `evidence.md` row named | put the budget, the targeting witness and the `evidence.md` row in the plan before declaration |

## Answers to Q1 to Q5

| question | recommendation |
| --- | --- |
| Q1 density-route deferral | Accept the deferral. The roadmap names the classifier route as the first route, the acceptance list does not require a density, and `lmtp` 1.5.4 has no density route, so parity holds. Conditions: the refusal names `ratio="classifier"` (M9); the new row carries a full contract; the plan states that a restricted density route (categorical map reads categorical values only, product of per-component Jacobians, existing `fit_conditional_density` on `(c, h)`) is the follow-up |
| Q2 point storage | Neither form fails loud alone. An `(n, d)` `treatment` broadcasts and flattens silently. Prefer components in their own field, a NaN `(n,)` placeholder in `treatment` (learners reject NaN), and the fail-closed predicates of H1. The supported route reads the components explicitly |
| Q3 longitudinal marker | Keep the scalar slot, because `support()` and the at-risk masks need presence (`regimen.py:721`). Make it fail closed as H2 says: `is_continuous_node` and `node_codes` raise at a mixed node, `node_values(t)` serves every node, and a package-wide AST test guards new readers. A ragged `treatment` is a larger diff with no gain |
| Q4 triangular maps | Refuse them in this row. The per-component rule is sufficient and checkable with the shipped checker; triangular maps are valid but need a joint invertibility check. State in the docs that the rule is a scope limit, and name the follow-up row in the refusal |
| Q5 new study | Agree. New scenarios would regenerate two long studies whose verdicts this row does not move. Add the replay check of M6 so the existing studies are shown unmoved. Give the new study its own `replicate_seed` record, as `method-benchmarking.md` step 2 requires |
