# X11 (b2)(1) plan review: learned rules at more than two nodes

**Verdict: amend then implement.**

Plan read: `rows/X11/plan-b2.md` rev 1 at plans commit `c519c3ea`. Code read at cleverly-tmle
`0950da67`.

Counts: blocker 0, major 5, minor 9, nit 4.

The K-node recursion of plan 3.1 is correct, and at K = 2 it reduces to the shipped code exactly.
The estimand, identification, influence function and linear-remainder verdict hold. The defects
sit elsewhere. The study's stratum sizes and its limit-rule margins are asserted, not computed.
The `node_dependence` cell cannot fail for an estimator defect. The plan misses one estimator
dependency on K (the memory guard and the retained per-prefix blips). It also says the registered
two-node study stays as it is, which is false.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `refuse_learned_regimen_settings` at `learned.py:362-449`, `refuse_learned_regimen_data` at `:452-535`, F27 refusals at `:538-597` | verified |
| `LEARNED_REGIMEN_NODES` at `learned.py:109`, read at `:735, 757, 785, 947` (and the node-count refusal at `:500`) | verified; `:500` compares `data.n_decisions`, which equals `n_times` once `treatment_held` is refused just above it |
| `_LONE_FIT` at `learned.py:124` | verified |
| `branch_plans` at `learned.py:619` builds the four static plans; `LearnedRules` at `:650`; `_learn_in_fold` at `:710-801` with `second_rule` at `:720`; node-1 code at `:770-793` | verified |
| `_fit_node_regression` `sequential.py:3538`, `_check_arm_node` `:3747`, `_single_arm_predictions` `:3782`, `_require_regimen_followers` `:3330` | verified |
| design holds no arm block at a deterministic node, so stratification is by fit rows (`learned.py:22-26`; `outcome_design`, `sequential.py:3368-3420`: no policy means `covariate_history(time)` alone) | verified |
| per-prefix recursion is correct with the shipped masks: at node k under a plan holding observed codes at 1..k-1, `at_risk(k)` is "uncensored through k-1" (`data.py:3081-3104`, a NaN code compares false), `following(k)` adds `A_k == a_k, C_k = 0`, `fitted_on = following & fit_rows` (`sequential.py:3594-3596`), and `initial` is predicted on `at_risk(k)`, which is exactly where `V_{k+1}^{a_k}` is needed by node k's fit rows | verified |
| a NaN code filled with 0 is harmless: every fit set and record set is intersected with an uncensored mask | verified |
| reduces to the shipped code at K = 2: node 1's branch plan carries the node-2 rule in column 2, but `at_risk(1)`, `following(1)`, `outcome_design` and the follower check read no column after 1 | verified |
| learner choice: `outcome_learner` only at `time == horizon` (`sequential.py:3628`) | verified |
| `_check_arm_node` admits the per-arm call at the horizon only, so the plan calls it only at K | verified |
| regression count `2^{K+1} - 2` (6 at K = 2, 14 at K = 3) | verified (`2^{K-1}` prefixes x 2 arms at K, plus `sum_{k<K} 2^k`) |
| prefix index `sum_j a_j 2^{k-1-j}`, big-endian | correct for the (k-1)-prefix that indexes node k's arrays (nit N1) |
| the follower preflight runs on every branch plan before any learner (`estimator.py:7260` builds `checked`, `:7319` calls `preflight_terminal_outcomes` per training fold, `sequential.py:3209-3237`) | verified. Full-path followers through K are a subset of every Q-learning fit set, so an empty static stratum is the only empty fit set |
| the follower message names regimen, node and fold | verified (`sequential.py:3346-3355`); the label is `plan.regimen.label` (`regimen.py:787`), so a branch label needs a relabelled regimen (nit N2) |
| untargeted fold recursion and pooled targeting are K-generic (`sequential.py:5171-5640`, `_check_cell` `:5560-5605`) | verified |
| `learned_regimen_record` generalizes (`learned.py:1135-1202`, `uncensored[:, 1]` becomes `[:, k-1]`) | verified |
| estimator needs no change beyond the constant (`estimator.py:8311-8330, 8460-8490`) | **not verified**: the memory guard at `estimator.py:7331` counts `len(checked)` = 2^K plans (M3) |
| support key's treatment axis distinguishes three nodes from two | verified: the axis is one level count per node (`_support.py:1518-1523`, `:1545`), `_TWO = ("2", "2")` (`_support_rows.py:4360`), and every non-family axis must be equal (`_support.py:442-463`). G46's three-node rows carry family `static` and known-factor qualifiers, so they do not cover a learned fit. `G66` is unused |
| plot matrix "checked at implementation" | settled: `test_no_plot_crashes_on_a_capability_sweep_kind` iterates `sweep.KINDS` (`tests/unit/test_plotting_result_matrix.py:1587`), so the new sweep kind is covered automatically and no matrix entry is needed |
| sweep pattern at `tests/unit/_capability_sweep_support.py:3661` (`learned_regimen` with `_READ`) | verified |
| `test_one_node_and_three_nodes` at `tests/unit/test_longitudinal_learned_regimen.py:918` | verified |
| sources: roadmap `:861` states the two-time-point limit of the Ann. Statist. supplement and the natural-extension sentences; `docs/references.md:698-706` records the 2026-11-04 reading | verified |
| "the dynamic-rule oracle of `test_influence_gateaux_longitudinal.py`" covers the fixed regime "at any node count" | **not verified**: that oracle is a two-time-point law (module docstring, lines 1-4) (m6) |
| theory: estimand, identification, EIF, Thm 6 / Cor 3 reading, linear-remainder verdict | verified. The remainder display has an index error (m1). The linear-remainder test passes: each sequential regression regresses a generated outcome on `H_k`, and the rule is part of the target, not a nuisance conditioned on |

## Findings

### Major

**M1. The stratum sizes are asserted, not computed, and open question 3's trigger already fires
at n = 2,000.** Section 5 says "about 200 training rows per stratum per fold". The mechanism
part of the declared law (treatment, censoring, L2, L3) fixes the stratum sizes without the
undeclared outcome coefficients. Simulating exactly that part, with a ten-fold split per
replicate:

```text
$ .venv/bin/python /tmp/claude-0/-home-user/fa90fd02-10ae-540b-a09c-9e1520950fcf/scratchpad/review1/strata.py 2000
stratum probs [0.095  0.1053 0.0826 0.1303 0.0674 0.0773 0.0822 0.1323]  expected per 1800-row fold: [171. 190. 149. 235. 121. 139. 148. 238.]
per-replicate min over folds&strata: mean 114.9, 1% q 93, min 86
P(replicate has a fold-stratum <150) = 1.000; <100 = 0.051
$ .venv/bin/python .../strata.py 3000
per-replicate min over folds&strata: mean 175.3, 1% q 151, min 133
P(replicate has a fold-stratum <150) = 0.009; <100 = 0.000
```

(Strata indexed `4 a1 + 2 a2 + a3` among rows uncensored through node 3. The run used 2,000
replicates at n = 2,000 and 1,000 at n = 3,000. The "expected per fold" column is for 1,800
training rows, so it applies only to the n = 2,000 run.) The (1, 0, 0) stratum averages 121
training rows. Every replicate has a fold-stratum below 150. The plan's own rule ("raise n to
3,000 if ... below 150 with more than 1% probability") therefore fires before any pilot, and
3,000 only just clears it (0.009). This also moves the budget: fits cost about 1.5x.
**Remediation:** decide n now, from a computed criterion, in the design test. Either declare
n = 3,000, recompute the budget, and change the "read side by side" sentence, or tune the law's
treatment intercepts so the smallest stratum clears the threshold at n = 2,000. Pin the stratum
computation in `test_..._design`.

**M2. Margins and the rule-limit condition are checked at the optimal rule, but the cells run at
the limit rule of misspecified learners.** At nodes 1 and 2 the declared `pseudo_learner` (a
cubic) is misspecified for the pseudo-outcome. That pseudo-outcome is a smooth function of `W1`
in each discrete cell, with a kink at the later rule's threshold. The limit rule of the primary
is therefore not the optimal rule. The design test's margin disclosures ("6% within 0.1 logit of
a node-3 tie, 5% within 0.01 at nodes 1 and 2") speak to the optimal rule only. Condition (ii)
of section 2 is what the primary's coverage rests on, and so is the claim "the declaration ...
each node's rule treats 25% to 75%". The two-node study computed the misspecified learner's limit
rule (`node1_limit`, `tests/studies/_learned_regimen_law.py:571`; README: "Its limit rule treats
50% ... with a margin") and its plug-in limit bias (2.17 SEs). The three-node plan requires
neither, so the `targeting_necessity` displacement for `squared_w1` and the regularity of the
primary are both unsized. **Remediation:** in the design test, compute each cell's limit rules at
every node: the Q-learning with the declared learners on a large exact-law sample, or by
projection on the quadrature grid. Report and gate each node's treated share, the margin masses
at the limit rule, the limit value, and the `squared_w1` plug-in limit bias in SEs. Size
`targeting_necessity` from that bias.

**M3. `estimator.py` assumes the branch count in the memory guard, and the retained per-prefix
blips grow as 2^K.** `estimator.py:7331` passes
`plans=len(checked) + len(separable)` to `_memory_guard.check_fit`. `checked` is
`branch_plans(...)`, which is 2^K plans at K nodes. The guard counts each one as a full recursion
plan (`_memory_guard.py:236-263`: terms `R*T`, `F*R*T`, `R*p`). Its calibrated range is
`plans` 1 to 4 (`_memory_guard.py:115, 437-629`), so a three-node fit is already an
extrapolation. Yet the fit runs one recursion plus Q-learning. The docs state this count
(`longitudinal-tmle.md:3516` "the four branch plans of a learned regimen", `:3697`). Separately,
`branch_blips` holds `n (2^K - 1)` floats per fold until the record is built. That is uncounted,
and with no node cap it is the real memory limit. So section 3.2's "needs no change beyond the
removed constant" and open question 1's "no cap" both miss the one place where K costs memory.
**Remediation:** state how the guard counts a learned regimen at K nodes. One option is
`plans=1` plus a Q-learning term of `F * n * (2^K - 1)` for the blips. Alternatively, keep
`branch_blips` only on a witness path, since `codes_only()` drops the blips after the record
anyway (`learned.py:679-692`; the record reads only the `(n, K)` blips). Add a guard test at
K = 3, and update `longitudinal-tmle.md:3516, 3697`.

**M4. The registered two-node study and several test files do not "stay as they are".**
`tests/studies/_learned_regimen_law.py:296-311` (the `fold_locality` control
`_validation_fold_rules`) unpacks `_learn_in_fold`'s three returns and builds
`LearnedRules(second_node_blips=...)`. `tests/unit/test_learned_retention.py:75, 147, 180, 213`
read `second_node_blips`. `tests/unit/test_longitudinal_learned_regimen.py:605-606, 654-655, 701-703,
1072` pass `second_rule=` or read `second_node_blips` and the 3-tuple. So W-K2's "the whole two-node
test file passes unchanged except for the renamed field" is false, and so is section 5's "which
stays as it is". `tests/studies/learned_regimen_ltmle.py:145` also states "more than two nodes ...
stays refused". Editing a registered study's control code is a result-neutral study edit. CLAUDE.md
asks for it to be declared in `tests/canonical/provenance-revisions.md`, not left for a module-hash
drift. **Remediation:** list these files in section 3.2. Port `_validation_fold_rules` to the new
signature and record the result-neutral revision. Add to W-K2 a check that the ported
`_validation_fold_rules` returns the same codes as at `0950da67` on the two-node panel.

**M5. `node_dependence` cannot fail for an estimator defect, and its pass is nearly certain on
any law.** Both arms are valid estimators of their own targets. The gate asks only that the two
fold-weighted truths differ by 3 Monte Carlo SEs of their mean paired difference. Treat-all at
the later nodes changes the node-1 and node-2 targets for almost any outcome law with a node-3
blip that is not identically zero. And 1,200 paired truths make the SE of the mean difference
tiny. So the cell passes whether or not the law "exercises the K-node recursion rather than three
independent rules", which is what section 5 says it shows. It also costs about 2,400 fits and is
not in the pilot, so its count cannot be "recomputed from the pinned pilot readings". **Remediation**
(open question 2): drop the cell. Move the claim to the design test as a deterministic assertion
on the limit rules of M2, with a stated floor. For example: replacing the learned node-3 limit
rule by treat-all changes the node-2 limit rule on at least 10% of the at-risk mass, and the
node-1 limit rule on at least 10%. Keep W-K4 as the unit witness.

### Minor

**m1. The remainder display drops the last node's term.** Section 2 writes the node-k product as
`(g_{0,k}/g_k - 1)` times `(Qbar_{0,k+1} - Qbar_{k+1})`. Under the plan's convention
`Qbar_{K+1} = Y`, so the k = K term is `Y - Y = 0`, and at K = 1 the whole remainder vanishes,
which is false. The node-k mechanism error multiplies the node-k regression error:
`R_2(d) = sum_k E_0[(prod_{j<=k} g_{0,j}/g_j - prod_{j<k} g_{0,j}/g_j)(Qbar^d_{0,k} - Qbar^d_k)]`
(evaluated on the d-path; `g_j` includes the censoring factor), or the equivalent
`(prod_{j<=k} g_0/g - 1)` form against the projection error. The positivity and EIF lines also
omit the censoring factors from `prod g_j`. **Remediation:** fix the index and write
`g_j = P(A_j = d_j | H_j) P(C_j = 0 | H_j, A_j)`.

**m2. The node-3 rule's dependence on `a1` vanishes at the truth in both the unit panel and the
law.** In the unit panel the node-3 effect sign is `1.5 L3 - 0.6 A2`, and in the study law the node-3
blip is `gamma_0 + gamma_1 L3 + gamma_2 W1 - gamma_3 a2`. Neither has an `a1` term. So the a1 bit of the
node-3 prefix moves no node-3 code at the truth. A prefix bug confined to that bit is caught only
by W-K-L4's blip comparison at `atol=1e-7`, never by the rule-code premises of W-K4.
**Remediation:** add an `a1` term to the node-3 blip of the unit panel, and of the law, with a
W-K4 premise that prefixes differing only in `a1` disagree on more than 5% of rows.

**m3. `squared_w1`'s learner is ill-defined at node 1.** "A cubic in `(W1^2, W2, L2)`" is one
`pseudo_learner` used at nodes 1 and 2, but node 1's design has no `L2`
(`covariate_history(1)` is `(W1, W2)`). A fixed column selector fails at node 1 or reads the
wrong column. **Remediation:** declare a learner that squares column 0 and passes every other
column through, whatever the width, and state its features per node.

**m4. The pilot does not cover the control arms that need their own fits.** Only `three_node` and
`squared_w1` are piloted. `fold_locality`'s control (validation-row rules) is a separate fit, and
its displacement floor of at least 0.5 cannot be sized without it. **Remediation:** add pilot draws
of the `fold_locality` control, and of the untargeted readings, which come from the same fits.
Then compute every count from them.

**m5. The integrator's validation does not reach its stated accuracy.** A Monte Carlo check at
n = 4e6 resolves about 1e-3 (4 SEs of a binary mean). The enumeration check reads no `W1`
breakpoint. Neither tests the 1e-9 claim or the root-finding at the union of every node's
breakpoints in a cell, including those of `d3` under each `(d1, d2)` prefix. **Remediation:** add
an independent integrator at a `W1`-reading triple to 1e-8, for example `scipy.integrate.quad`
with the breakpoints passed. State that the breakpoints are the union over all the node rules
active in the cell.

**m6. The K-node evidence citation is two-node.** `test_influence_gateaux_longitudinal.py` is a
two-time-point law. `evidence.md:549` would then say that the dynamic-rule oracle covers the
K-node learned fit, which is not so at K = 3. W-K1 makes the K = 3 fit equal the known
`DynamicRegimen` fit, whose K >= 3 evidence is the long-horizon studies
(`docs/technical-reference/method-evidence/long-horizon-categorical-longitudinal-tmle.md:65-84`,
covariate rules at three to five decisions, declared mechanism) plus W-K1c's longhand.
**Remediation:** cite those, or add a three-node exact law to the Gateaux module.

**m7. The page and text list is incomplete.** The plan does not list:
- `docs/api/interventions.md:29` ("a two-node longitudinal fit");
- `src/cleverly/interventions/base.py:855-857` ("For two longitudinal nodes ... rule pairs");
- `_support_rows.py:7782-7790`, the evidence anchor that `evidence.md` reads, and the comments
  at `:6415` and `:7383`;
- `longitudinal-tmle.md:18, 2244, 3516, 3697`;
- the held-design refusal text ("at each of two treatment nodes", `learned.py:494`);
- the selector refusal text ("the first node's regression", "the second-node rule", table row 7),
  which at K nodes covers every node below the last;
- `docs/roadmap.md:111`, whose readiness cell keeps "part (b2) beyond two nodes";
- `docs/development/example-notebooks.md:154, 337` ("a learned two-node regimen"). These stay
  true for the two-node tutorial, so they should be waived, not left unlisted.

**Remediation:** add each one, or waive it with a reason.

**m8. CI placement is unstated.** The new `test_longitudinal_learned_regimen_k.py` (n = 1,500,
14 regressions per fold, a K = 4 smoke, parametrized refusals), the new sweep kind (one more fit
per sweep and plot test), and the design test (which imports study code) need tiers in
`tests/tiers.py` and room in `tests/ci-budget.json`. The location of the shared K-node longhand,
used by both W-K-L4 and the study truth, is not named. **Remediation:** name the module that holds
the longhand (under `tests/studies/`), the tier of each new module, and the measured time against
the budget.

**m9. The fit count is undercounted.** The draws are 1,200 + 9,200 + 2,400 + 2 x 1,200 + 1,200
(locality) + 1,200 (`node_dependence`), which is 17,600. The fits are 17,600 + 1,200 + 1,200,
which is 20,000, not "about 19,000". With M1's n = 3,000 the CPU-hours rise by about 1.5x.
**Remediation:** recompute the budget after M1 and M5.

### Nits

- N1. Prefix index: say that `sum_{j=1}^{k-1} a_j 2^{k-1-j}` indexes node k's `(n, 2^{k-1})`
  arrays by the (k-1)-prefix.
- N2. The branch label: `Plan.label` is `regimen.label`, so name the mechanism. One way is
  `replace(plan, regimen=replace(plan.regimen, label=...))` in `branch_plans` only, so the
  Q-learning's own messages and K = 2 numbers are untouched. The two-node refusal-text tests then
  change.
- N3. "A sum over 16 discrete paths": under a fixed triple the discrete cells are
  `(W2, L2, L3)`, which is 8. `Y` is integrated in closed form.
- N4. Both `PolynomialFeatures(3)` cubics on binary columns are rank-deficient (`x^2 = x`). This
  is harmless with `lstsq`, and the two-node study does the same, but the declaration could state
  the de-duplicated basis.

## Open questions

1. **No cap on K.** Agree, with M3. The follower preflight refuses empty strata, but the memory
   guard and the retained blips must count K honestly. Otherwise the guard becomes an unstated
   cap with a misleading message.
2. **`node_dependence`.** Drop the cell. Move the claim to a deterministic design-test assertion
   on the limit rules (M5). W-K4 is the unit witness.
3. **n.** Settled by computation, not by the pilot. At n = 2,000 every replicate has a
   fold-stratum below 150 training rows (P = 1.000). At n = 3,000, P = 0.009 (M1). Declare n from
   a criterion that the design test computes.

## Check 5 (nonzero check at every node)

The plan delivers it, subject to m2:
- At nodes 1 and 2, W-K4 is a mutation control with a 10% floor.
- At node 3, W-K-L4 compares blips at every prefix to the longhand at `1e-7` and codes exactly.
  Its premises are that the treated share lies in (0.15, 0.85) and that two prefixes disagree in
  sign on more than 5% of rows. W-K6 adds the unstratified node-3 mutation, and the mutation list
  adds the wrong prefix index and the horizon left at 2.

## Remediation (plan rev 2)

| finding | adopted | section changed | note |
| --- | --- | --- | --- |
| M1 | adopted | 5 (Sample size, computed; Budget) | n declared by a design-test criterion (P(fold-stratum < 150) at most 0.01, smallest multiple of 400 from 2,000); expected 3,200. Budget redone |
| M2 | adopted | 5 (Limit rules of each cell, computed) | limit triples by the declared learners on a 400,000-row exact-law sample, cross-checked; shares, tie masses, limit value and the `squared_w1` limit bias (at least 2 SEs) gated |
| M3 | adopted | 1 (sparse branch), 3.2 (LearnedRules, Memory guard), 4 (W-K11), 7, 9.1 | `branch_blips` kept only on witness paths; guard counts plans=1 plus a Q-learning term; tests and docs lines |
| M4 | adopted | 3.2 (Callers), 4 (W-K2), 5 intro | ported control declared result-neutral in provenance-revisions; W-K2 checks its codes |
| M5 | adopted | 5 (cell removed; design-test assertion), 9.2 | |
| m1 | adopted | 2 | node-k mechanism error times node-k regression error; censoring factor in g_j |
| m2 | adopted | 4 (panel, W-K4), 5 (law, gamma_4) | a1 term at node 3; per-bit premises |
| m3 | adopted | 5 (cells table) | learner squares column 0, passes the rest; features per node stated |
| m4 | adopted | 5 (Pilot, Sizing) | locality control piloted; counts from their own pilot readings |
| m5 | adopted | 5 (Truth integrator) | quad with breakpoints at 1e-8; union of active breakpoints stated; MC check relabelled |
| m6 | adopted | 0, 7 | Gateaux oracle cited for two nodes only; long-horizon studies and W-K1/W-K1c for K = 3 |
| m7 | adopted | 3.2 (Messages), 7 | each listed file added; example-notebooks lines waived with reason |
| m8 | adopted | 4 (Placement) | longhand in tests/studies/_learned_regimen_k.py; tiers named; time stated in the PR |
| m9 | adopted | 5 (Budget) | recounted |
| N1 | adopted | 3.1 | |
| N2 | adopted | 1 | relabel in branch_plans only |
| N3 | adopted | 5 (Truth integrator) | 8 cells |
| N4 | adopted | 5 (Learners) | de-duplicated basis stated |
