**Verdict: merge-ready after fixes**

Implementation review of X11 (b2)(1), the value of learned rules at K >= 2 nodes, on cleverly-tmle `claude/project-thread-kw0z0u` at `d10f1c0b`, against `rows/X11/plan-b2.md` rev 6, sections 1 to 4, 6 and 7. Section 5 (the study) is out of scope.

Counts: 0 blockers, 0 major, 7 minor, 5 nits.

## Summary

The K-node recursion in `_learn_in_fold` is correct. I checked the prefix indexing, the strata, the at-risk masks, the carried values, the forward assignment, the tie rule and the node bounds against the plan and against an independent reading of the code. At K = 2 it reproduces the shipped recursion array for array: W-K2 holds it to a verbatim copy of the `0950da67` function, with and without node bounds. Every scratch mutation the plan and the docs name fails at least one test, and so do eight more that I added. The memory-guard change is right. Nothing else reads `simultaneous` on a learned fit's counts in a way the change makes inconsistent. The findings below are gaps in the witnesses, one refusal remedy that cannot be acted on, and docs or docstrings that claim more than the tests show.

What I verified as correct:

- **Strata and masks.** Node k's regression at prefix (a_1..a_{k-1}) and arm a_k is fitted on `train & took(prefix)` intersected with `masks.following(k)` of the plan that holds the observed codes before k and a_k at k (`learned.py:543-558`). That is exactly the training rows uncensored through k that took the prefix and then a_k. `_fit_node_regression` ANDs `fit_rows` with `following(time)` (`sequential.py:3594-3596`). Predictions reach every row at risk at k under the observed history. Rows censored earlier are filled with 0 in `observed`, and the masks never admit them, because `followed_through` compares against the NaN treatment.
- **Carried values.** `below[prefix]` at node k+1 is read at that prefix's own learned rule (or at `later_rules[k+1]`). Node k reads `carried[(*prefix, arm)]`, so the carried value is the next node's rule under the extended prefix.
- **Indexing and forward assignment.** `_prefixes` (itertools.product order) and `_prefix_index` (big-endian) agree with each other. The forward pass reads `rules[time][rows, _prefix_index(assignment[:, :time-1])]`. Ties go to arm 0 (`> 0.0`), and censored rows get blip `nan` and code 0.
- **Regression count.** Node K fits 2^(K-1) prefixes times 2 arms, and node k < K fits 2^k, for 2^(K+1) - 2 in total: 6 at K = 2 and 14 at K = 3. The docs and docstrings state this correctly.
- **Record.** At node k the at-risk rows are the held-out rows uncensored through k-1 whose observed codes at nodes 1..k-1 equal the fold rule's. Disagreement reads every row uncensored through k-1 (`learned.py:1255-1276`). This matches the plan and the docs paragraph. W-K7 recomputes it, and both record mutations fail W-K7.
- **Memory guard.** `fit_counts` drops the band only when `learned_nodes` is set (`_memory_guard.py:1800`). `refusal` swaps the factor sentence for the learned sentence and drops "regimens" from the alternative. `estimator.py:7339` passes `n_times`. The planned-fit preview refuses a learned regimen before any count, and no other caller builds counts for a learned fit. `outside_range` names "8 regimens" and "16 regimens".
- **Refusals and support at K = 1, 3 and 4.** K = 1 refuses with the new text and the point-treatment alternative. K = 3 and K = 4 fit and read experimental. The sparse-branch preflight names `learned regimen branch (1, 1, 1)`.
- **Ported callers.** The callers are ported, the study edits are declared in `provenance-revisions.md`, the tier and docs-map tests pass, and the sweep kind `learned_regimen_three_node` answers like the two-node kind.

## Findings

### Minor

**m1. The learned-regimen memory refusal tells the user to "fit fewer horizons per call", which no learned fit can do.** `src/cleverly/longitudinal/_memory_guard.py:1555`.

- Failure scenario: a three-node learned fit at 1,500 units with `max_memory_bytes=10_000` refuses with "LTMLE's fit (1,500 units, 3 nodes, 8 regimens, 1 horizon, 3 folds) ... or fit fewer horizons per call." A learned regimen has an end-of-study outcome and always has exactly one horizon, so that remedy cannot be followed. The plan only said to drop "or fit fewer regimens". Keeping "horizons" leaves a dead remedy, and `scope-and-refusals.md:742` documents it as the learned form.
- Remediation: for `learned_nodes`, end the alternative after the `max_memory_bytes=` clause, or name a real lever such as fewer nodes. Update the template row in `scope-and-refusals.md:742` and the assertion in W-K11 to match.

**m2. The W-K-L4 nonzero premise counts censored rows as sign differences, so it cannot fail at this panel's censoring.** `tests/unit/test_longitudinal_learned_regimen_k.py:260-264`.

- What goes wrong: `np.nanmean(np.sign(third[:, 0]) != np.sign(third[:, 2]))` compares `nan != nan`, which is True. Every row censored before the node therefore counts as a sign flip, and the mean of a boolean array has no NaN for `nanmean` to skip. On the module panel, 14.1% of rows are censored before node 3 and 7.6% before node 2. Both shares are above the 0.05 floor, so the premise would pass even if every branch blip agreed in sign.
- Measured on the uncensored rows, the real shares are 0.17 to 0.27 (a_1 flip at node 3), 0.17 to 0.23 (a_2 flip) and 0.36 to 0.50 (node 2). So the claim is true today, but the assertion does not check it. W-K4's node-3 test restricts to uncensored rows and is not affected.
- Remediation: restrict each comparison to `data.uncensored_through(k - 1)`, as W-K4 does.

**m3. The node bound at intermediate nodes is unwitnessed from three nodes.** `src/cleverly/longitudinal/learned.py:849`.

- Failure scenario: I mutated `bound=bounds.get(time)` to `bound=bounds.get(1)` in the below-last-node branch. All of `test_longitudinal_learned_regimen_k.py`, `test_longitudinal_learned_regimen.py` and `test_learned_retention.py` still pass. At K = 2 the only intermediate node is node 1, so W-K2's bounded case cannot tell `time` from `1`. No K >= 3 test declares `node_bounds`, so a node-2 bound applied at the wrong node, or dropped, is invisible. This is the exact-law blindness that CLAUDE.md asks a witness to close.
- Remediation: add a bounded K = 3 case to W-K-L4 or W-K2. Declare a binding bound at node 2 only and assert that node 2's branch blips differ from the unbounded ones. Also assert that a longhand which rescales node 2's target reproduces them, or at least that node 1's are unchanged when only node 2 is bounded.

**m4. W-K10 runs five of the refusals at three nodes, where the plan asks for every `TestDataRefusals` and `TestSettingRefusals` case.** `tests/unit/test_longitudinal_learned_regimen_k.py:822-859`.

- What is missing: the K-node file covers `repeats`, `n_folds=1`, `n_bootstrap`, `msm=` and one node. It does not cover another estimator, the hazard and one-step options, a regimen beside it, a survival, competing or repeated outcome, a node that is not one binary treatment, weights and clusters, a Markov order, or the selector refusal.
- The selector refusal matters most. Its text changed in this PR to "the regression below the last node", and from K = 3 `pseudo_learner` fits more than one node. A regression that re-checked the selector only at node 1 would show no symptom at two nodes.
- Remediation: parametrize the two-node classes over K as the plan says, or add at least the selector, beside-regimen and non-binary-node cases on the three-node panel. Update the module table's W-K10 line to match.

**m5. The docs credit four-node checks that run only at three nodes.**

- Where: `docs/technical-reference/evidence.md:549` says "at three and four nodes `tests/unit/test_longitudinal_learned_regimen_k.py` ties the fit to the known fit bit for bit and to a longhand of the pooled fluctuations". It also lists, "at three and four nodes", the node-3 prefix check and the replaced-later-rule check. `docs/technical-reference/longitudinal-tmle.md:2059-2066` says the same of "the construction at three and four nodes", and goes on to the stubbed known rules, the K pooled fluctuations, the scores and the prefix checks.
- What the tests run: W-K1, W-K1b, W-K1c, W-K3, W-K4, W-K5, W-K7 and W-K8 run only on the three-node panel. The four-node case is `test_wk_l4_four_nodes_fit_and_match_the_longhand` (the longhand Q-learning, a finite estimate and the experimental label) plus the W-K11 guard cases.
- Remediation: say "at three nodes" for the known-fit, pooled-fluctuation, score and prefix claims, and "at three and four nodes" only for the longhand Q-learning and the memory guard. The alternative is to extend W-K1 and W-K1c to the four-node panel.

**m6. The W-K11 docstring's figure for the one-plan mutation is false at n = 2,000.** `tests/unit/test_longitudinal_learned_regimen_k.py:894-895`.

- What goes wrong: the docstring says "a mutation counting one plan reads 0.70 to 1.20, under the 1.35 bound". With the test's own panel (`seed=3`), `predict(replace(counts, plans=1)).predicted / peak` reads 1.48 at K = 3 and 1.39 at K = 4, both at n = 2,000. Both are above 1.35. So the bound does not separate that mutation, as plan rev 6 already said ("it still reads 2.78 to 6.93").
- The test still fails the mutation, through the direct `counts.plans == 2**nodes` pin, and the scratch `guard_one_plan` mutation failed all four W-K11 count cases. Only the docstring is wrong.
- Remediation: delete the sentence, or say that the plan count is pinned directly because the bound cannot see it.

**m7. Nothing tests that `branch_blips` is empty on the estimator path (plan 3.2 and W-K11).** `src/cleverly/longitudinal/learned.py:885` and `src/cleverly/longitudinal/estimator.py:8315`.

- Failure scenario: I flipped the `learn_fold_rules` default to `keep_branch_blips=True`. The K-node, two-node and retention test files all still pass. `test_learned_retention.py:147` checks only the codes-only copy that reaches the recursion, never the rules the estimator learned. Every fold job would then hold and return 2^K - 2 extra `(n, 2^(k-1))` arrays, which is the memory the plan's count reasoning excludes.
- Remediation: in the retention spy (`spy.learned`) or in W-K11, assert `rules.branch_blips == ()` on the estimator's own `learn_fold_rules` call.

### Nits

**n1. The quoted top of the measured over-prediction range is slightly below a measurement.** `docs/technical-reference/longitudinal-tmle.md:3747` quotes "2.88 to 10.80 at three and four nodes". I measured 10.84 at K = 4 and n = 2,000 (and 6.12 at K = 3). `tracemalloc` peaks move with library versions, so "about 3 to 11" fits the floating-version policy better than four significant figures.

**n2. The roadmap has stale wording and a missing entry.**

- `docs/roadmap.md:861` still lists "a cross-validated selector as the first-node regression", but the refusal now reads "the regression below the last node".
- `docs/roadmap.md:887` still says "the learned rule pairs".
- The `docs/roadmap-delivered.md` entry from plan section 7 is absent. That is acceptable if it is deliberately deferred to registration (plan section 8, step 4), but then the progress log should say so.

**n3. One estimator comment still says "rule pair".** `src/cleverly/longitudinal/estimator.py:8309`: "A learned regimen learns each fold's rule pair before the mechanism is fitted". It should say "rules" or "rule sequence".

**n4. W-K6 refits only the longhand, never the library, on the perturbed frame.** `tests/unit/test_longitudinal_learned_regimen_k.py:727-733`. It therefore shows that the longhand ignores validation outcomes, and it reaches the library only through W-K-L4 transitively. It is not vacuous: the mutations fail it through the longhand-versus-record comparison. Still, refitting `_learn_in_fold` on the perturbed `LongitudinalData` would witness the library directly.

**n5. Two plan items are covered only indirectly.**

- The plan asks that the scratch mutation controls be recorded in the implementation notes. There is no `impl-notes-b2.md`, and the docs assert the results. The results are confirmed under "Checks run" below, which can serve as that record.
- W-K2's "memory guard's counts for the two-node test fit equal those at `0950da67` apart from the band term" is not pinned. At K = 2, W-K11 checks only the refusal text, and that sentence's `2^K` is computed from `learned_nodes`, not from `plans`.

## Checks run

All runs used `PYTHONPATH=src /home/user/cleverly-tmle/.venv/bin/python`. Mutations ran on a scratch copy under `/tmp/claude-0/-home-user/fa90fd02-10ae-540b-a09c-9e1520950fcf/scratchpad/impl-review/repo`. The author's tree was not modified.

**Targeted test runs:**

| tests | result |
| --- | --- |
| `test_longitudinal_learned_regimen_k.py`, `test_longitudinal_learned_regimen.py`, `test_learned_retention.py` | 87 passed |
| `test_longitudinal_learned_regimen_k.py` alone, one process | 31 passed in 28 s; slowest test 3.9 s |
| `test_capability_row_sweep.py`, `test_planned_fits_refit.py` with `-k learned_regimen` | 32 passed |
| `test_test_tiers.py`, `test_docs_map.py`, `test_study_provenance.py` | 208 passed |
| `test_longitudinal_memory_guard.py`, `test_support_rows*.py`, `test_learned_regimen_ltmle_harness.py`, `test_rule_and_intervention_declarations.py` | 928 passed |

**Probes on the module panel:**

- The W-K-L4 premise, on all rows and on uncensored rows only (m2).
- The guard's prediction over the traced peak at K = 3 and K = 4, n = 2,000: 6.12 and 10.84. With `plans=1` the same ratios are 1.48 and 1.39 (m6, n1).
- The text of a three-node memory refusal (m1).

**Scratch mutations,** each run against `test_longitudinal_learned_regimen_k.py`. Every one fails at least one test:

| mutation | failing tests |
| --- | --- |
| little-endian prefix index | W-K-L4 (K = 3 and K = 4), W-K4 prefix test, W-K6 |
| forward pass reads only the last prefix bit | W-K-L4 (K = 3 and K = 4), W-K4 prefix test, W-K6 |
| node K fitted unstratified | W-K2, W-K-L4, W-K4, W-K6 |
| node K stratified by the first bit only | W-K-L4, W-K4, W-K6 |
| intermediate node fitted unstratified | W-K-L4, W-K4, W-K6 |
| carried value at the observed arm instead of the rule | W-K2, W-K-L4, W-K4, W-K6 |
| carried value of the sibling child prefix | W-K-L4, W-K4, W-K6 |
| record at-risk rows that check only node 1 | W-K7 |
| record uncensored mask capped at node 1 | W-K7 |
| targeting horizon left at 2 | W-K1, W-K1c, the four-node fit, W-K11 |
| tie goes to arm 1 | W-K8, W-K-L4, W-K4, W-K6 |
| learned guard sentence only from K >= 3 | W-K11 at K = 2 |
| band kept for a learned fit | W-K11 |
| guard counts one plan for a learned fit | W-K11 count tests |

**Mutations that survive** the K-node, two-node and retention files:

- the intermediate node bound read at node 1 (m3);
- the `keep_branch_blips=True` default on `learn_fold_rules` (m7).

## Remediation

cleverly-tmle `fda2a7da` on `claude/project-thread-kw0z0u`. The review has no blocker or major finding, so the loop ends with these fixes (guide/process.md).

| finding | outcome | where | reason or note |
| --- | --- | --- | --- |
| m1 | adopted | `_memory_guard.py`, `scope-and-refusals.md` template, W-K11 | a learned regimen's alternative ends after the remedies; W-K11 asserts "fewer horizons" is absent |
| m2 | adopted | W-K-L4 premise | reads only rows at risk at the node, floor 0.1 |
| m3 | adopted | `test_declared_node_bounds_reach_every_q_learning_regression_at_three_nodes` | widths 0.1, 0.2, 0.3 by node; both `bounds.get(1)` mutations (learned.py:834, :849) now fail |
| m4 | adopted in part | W-K10 | adds the selector refusal and weights and clusters at three nodes; the other cases refuse in shared code before any node count is read |
| m5 | adopted | `evidence.md:549`, `longitudinal-tmle.md:2059` | "at three nodes" for the known-fit, fluctuation, score and prefix checks; three and four only for the longhand Q-learning |
| m6 | adopted | W-K11 docstring | 2.88 to 10.84; a one-plan mutation still reads up to 1.48, so the count is pinned directly |
| m7 | adopted | `test_the_estimator_path_keeps_no_branch_blips` | the `keep_branch_blips=True` mutation fails |
| n1 | adopted | `longitudinal-tmle.md:3747` | "about 3 to 11" |
| n2 | adopted in part | `roadmap.md:861`, `:887` | the roadmap-delivered entry waits for registration (plan section 8, step 4) |
| n3 | adopted | `estimator.py:8309` | "rule sequence" |
| n4 | rejected | | W-K-L4 equates the library to the longhand on the same frame and W-K6 shows the longhand ignores validation outcomes, so together they witness the library |
| n5 | adopted | this review | "Checks run" is the record of the mutation controls |
