# X11 (b2)(1) plan: the value of learned rules at more than two nodes

Rev 10, 2026-11-30 (declaration commit cleverly-tmle `13038353`)

Code anchors are `file:line` at cleverly-tmle `0950da67` (main). The row thread works on
cleverly-tmle `claude/project-thread-kw0z0u`. (b2)(2), the other compositions of roadmap part
(b2), is out of scope and stays blocked on a source audit.

## 0. Sources

No new source is read for this part. The K-node step is the package's own natural extension, as
the roadmap row (b2) (`docs/roadmap.md:861`) already states. The sources below were read
first-hand by this project for the two-node fit (X11 part (b), `docs/roadmap.md:861`, read
2026-11-04; `rows/X11/plan.md` section 0); this plan uses only what those readings recorded.

| source | locator | what this part uses |
| --- | --- | --- |
| van der Laan and Luedtke (2015), *J. Causal Inference* 3(1):61-95 | Sec 2 and Thm 1 (backward plug-in Q-learning of the blip); Sec 7, App B Eqs 21 to 24, Thm 6, Cor 3 | the fold-specific rule held fixed in its validation fold; the pooled logistic fluctuation per node; the stacked value $\sum_v (n_v/n)\Psi_{d_{nv}}$ is asymptotically linear with no Donsker condition when the fold rules settle to a fixed limit; the curve omits $D_g$ and is conservative when $g$ is correct |
| Luedtke and van der Laan (2016), *Ann. Statist.* 44(2), supplement | two time points; "the general case follows along the same lines" | no source states the K-node result, so the step is ours (Section 2 below) |
| Luedtke and van der Laan (2016), *Int. J. Biostat.*, Secs 2.2 and 3.2 | the rule nested inside each inner fold of a selector | the shipped selector refusal applies at every node below the last (Section 1) |

The fixed-regime parts (sequential g-formula and influence function of a known dynamic regime at
any node count) are the ones the shipped `LTMLE` already uses for `DynamicRegimen` at any K. The
evidence for a known dynamic regime at three or more decisions is the long-horizon studies
(`docs/technical-reference/method-evidence/long-horizon-categorical-longitudinal-tmle.md:65-84`:
covariate rules at three to five decisions, declared mechanism). The dynamic-rule oracle of
`tests/unit/test_influence_gateaux_longitudinal.py` is a two-time-point law and is cited only for
two nodes. At K = 3 the learned fit is tied to the known fit by W-K1 (bit for bit) and to a
longhand of the pooled fluctuations by W-K1c.

## 1. Scope

**Ships.** `LTMLE(regimens=LearnedRegimen())` at any number $K \ge 2$ of decision nodes, each one
binary treatment, an end-of-study outcome, censoring after each node, `n_folds >= 2`,
`repeats=1`, as today. The reported parameter, the record, the variance and the refit refusals
are those of the two-node fit, read at K nodes. At $K = 2$ every number is unchanged bit for bit
(the K-node recursion reduces to the shipped one; witness W-K2 below).

**Refused, unchanged text except the node count.** One decision node keeps its refusal, with the
point-treatment alternative: "a LearnedRegimen learns a rule at two or more decision nodes, and
this design has 1. One node is a point treatment (X11 (b2))." with alternative "For one node,
TMLE(learned_rule=LearnedRule()) learns a point-treatment rule." Every other refusal of
`refuse_learned_regimen_settings` (`src/cleverly/longitudinal/learned.py:362-449`) and
`refuse_learned_regimen_data` (`learned.py:452-535`) stays, and their tables drop row 3 of the data
table (node count) in favour of the one-node row. The F27 refit refusals
(`learned.py:538-597`) are unchanged.

**A sparse branch.** With $K$ nodes the Q-learning fits $2^K$ static-prefix strata at the last
node. A stratum with no training follower in some fold refuses through the shipped
`_require_regimen_followers` (`src/cleverly/longitudinal/sequential.py:3330`), and the follower
preflight runs on every static plan of the branch set before any learner
(`estimator.py:7260`, `branch_plans`). The message already names the regimen, the node and the
fold. `Plan.label` is `regimen.label`, so `branch_plans` alone relabels each static plan,
`replace(plan, regimen=replace(plan.regimen, label=f"{label} branch (1, 0, 1)"))`, so the
preflight's message names the empty stratum. The Q-learning's own plans keep the regimen's label,
so its messages and the K = 2 numbers are untouched; the two-node refusal-text tests that read the
preflight message change with it. No node cap: the theory has none, the follower check refuses
where the sample cannot support the strata, and the memory guard's shipped $2^K$-plan count
bounds the fit's memory (3.2). That bound over-predicts by a factor that grows with K (plan
review 4 read 4.5 to 14.8 times the traced peak at three and four nodes), so a large K refuses on
memory earlier than it needs to. The refusal says so for these fits instead of stating the
guard's usual factor, so the limit on K is stated, not hidden.

**Out of scope.** (b2)(2): a survival, competing or repeated outcome; a node that is not one
binary treatment; `msm=`; `SDR`, `IPSI` or a baseline; another regimen beside it; `repeats` above
1; `n_folds=1`; `weights=`; `id=`; a Markov order; the one-step targeting option; a selector as
a pseudo-outcome regression. The value of the optimal rule at more than two nodes (a margin and
no-tie condition at every node). `CausalStudy` declaring a learned regimen.

## 2. Theory

**Estimand.** Fold $v$ learns $d_v = (d_{v,1}, \dots, d_{v,K})$ on its training rows. The
reported target is $\tilde\psi_{0n} = \sum_v (n_v/n)\,\Psi_{d_v}(P_0)$, with
$\Psi_d(P) = E_P[\bar Q^d_1(L_1)]$ the sequential g-formula of the fixed dynamic regime $d$:
$\bar Q^d_{K+1} = Y$, $\bar Q^d_k(H_k) = E[\bar Q^d_{k+1} \mid H_k, A_k = d_k(H_k), C_k = 0]$
over the rows that followed $d$ through $k-1$.

**Identification and influence function.** Conditional on fold $v$'s training rows, $d_v$ is a
fixed function of the history, so $\Psi_{d_v}$ is identified under sequential randomization,
positivity of $\prod_{j \le k} g_j$ and coarsening at random, as for any known dynamic regime,
where $g_j = P(A_j = d_j \mid H_j, C_{j-1} = 0)\,P(C_j = 0 \mid H_j, A_j)$ includes the censoring
factor. Its efficient influence function is the standard
$D_d = \sum_{k=1}^K \frac{1\{A_{1:k} = d_{1:k}, C_{1:k} = 0\}}{\prod_{j\le k} g_j}
(\bar Q^d_{k+1} - \bar Q^d_k) + \bar Q^d_1 - \Psi_d$, which the shipped LTMLE targets at any K.
Nothing here uses $K = 2$.

**The stacked estimator.** As at two nodes: fold $v$'s untargeted recursion under $d_v$ on its
training rows, held-out predictions stitched, one pooled logistic fluctuation per node from $K$
down to 1 with the mechanism evaluated at each row's own rule (`fit_learned_regimen`,
`learned.py:877-990`; the targeting code is K-generic, `sequential.py:5171-5640`). The
estimator minus the target decomposes as
$\sum_v (n_v/n)\{P_{n,v} - P_0\} D_{d_v}(\bar Q^*_v, g_v) + \sum_v (n_v/n) R_2(d_v)$, where,
evaluated on the $d$-path,
$R_2(d) = \sum_{k=1}^K E_0\Big[\prod_{j<k}\tfrac{g_{0,j}}{g_j}\Big(\tfrac{g_{0,k}}{g_k} - 1\Big)
\big(\bar Q^d_{0,k} - \bar Q^{d}_k\big)\Big]$ up to the reindexing of the telescoping sum: node
$k$'s term multiplies a mechanism error at node $k$ with the outcome-regression error at the same
node $k$ (not $k + 1$), so the last node's term is nonzero and $K = 1$ gives the
point-treatment product. This is the remainder the shipped dynamic-regime LTMLE already rests on. The empirical-process term needs no Donsker
condition because $D_{d_v}$ is evaluated on rows that trained neither its rule nor its
nuisances (Thm 6). Asymptotic linearity with the stacked curve needs (i) $R_2(d_v) =
o_P(n^{-1/2})$ in each fold, which holds under the usual product rates at each of the $K$ nodes,
and (ii) the fold rules settle to a fixed limit $d_\infty$ in the sense $\|D_{d_v} -
D_{d_\infty}\|_{P_0,2} \to 0$, which is Thm 6's condition, read node by node. Both are the
two-node conditions summed over $K$ nodes; the count enters only as a finite sum. The variance
is the second moment of the stitched curve centred at the pooled estimate, as at two nodes.
With an estimated $g$ the curve omits $D_g$ and is conservative when $g$ is correct (Cor 3), as
at two nodes. The Q-learning is only how $d_v$ is chosen. Its quality moves $\tilde\psi_{0n}$
toward or away from the optimum and never enters validity, except through condition (ii).

**Linear-remainder check.** The remainder is the double-robust product sum above. No regression
is fitted on an estimated index and conditioned on as if it were the truth: each fold's rule is
an index estimated on training rows, but the target is defined at that rule (the value of the
rule actually learned), so the rule's error is not a nuisance error and adds no first-order term.
Not the linear-remainder form; intervals ship under the same conditions as two nodes.

**What the count does change.** The positivity product has $K$ factors, so the cumulative
mechanism bounds bind sooner; the shipped `g_bounds` and the reported positivity diagnostics
apply unchanged. The rule-limit condition (ii) must hold at every node; the record reports the
gap quantiles and the fold disagreement of each node, so the user can see weak margins at any
node.

## 3. Code

### 3.1 K-node backward plug-in Q-learning (`learned.py:710-801`, `_learn_in_fold`)

Write the arm prefix through node $k$ as $\mathbf a_{k} = (a_1,\dots,a_k)$. For each training
fold, from the last node down:

1. **Node $K$**, for each of the $2^{K-1}$ prefixes $\mathbf a_{K-1}$: `_single_arm_predictions`
   (`sequential.py:3782`) on the plan whose nodes $1..K-1$ hold each row's observed codes (NaN,
   on rows censored before the node, filled with 0; those rows are not at risk) and whose fit
   rows are `train & (A_{1:K-1} == prefix)`. It returns both arms' predictions on every row at
   risk at $K$ under the observed history. Blip, rule $d_K^{\mathbf a_{K-1}} = 1\{\text{blip} >
   0\}$ and carried value $V_K^{\mathbf a_{K-1}} = \bar Q_K(H_K, \mathbf a_{K-1},
   d_K^{\mathbf a_{K-1}})$ follow as at node 2 today. This is the shipped node-2 code with the
   observed plan widened from one column to $K - 1$.
2. **Node $k$, $1 \le k < K$**, for each of the $2^{k}$ prefixes $\mathbf a_{k}$:
   `_fit_node_regression` (`sequential.py:3538`) at node $k$ on the plan with observed codes at
   nodes $1..k-1$ and $a_k$ at node $k$, `carried` $= V_{k+1}^{\mathbf a_k}$, fit rows
   `train & (A_{1:k-1} == a_{1:k-1})`, masks of that plan, the node's declared bound. Its
   `initial` is $\bar Q_k(H_k, \mathbf a_k)$ on every row at risk at $k$ under the observed
   history. Then for each $\mathbf a_{k-1}$: blip $= \bar Q_k(\cdot,(\mathbf a_{k-1},1)) - \bar
   Q_k(\cdot,(\mathbf a_{k-1},0))$, rule $d_k^{\mathbf a_{k-1}}$, carried $V_k^{\mathbf a_{k-1}}$.
   At $k = 1$ the prefix is empty, which is today's node-1 code (`learned.py:770-793`).
3. **Assignment.** $d_1(L_1)$, then $d_k = d_k^{(d_1,\dots,d_{k-1})}(H_k)$ row by row, read
   forward. On a row censored before node $k$ the code is 0 and the blip `nan`, as today.

`_check_arm_node` (`sequential.py:3747`) stays: the per-arm call is still made only at the
horizon, and every node below gets its own per-prefix branch regression, which is what that
check's message asks for. Learners: `outcome_learner` at node $K$, `pseudo_learner` at every
node below, as the shipped recursion does. A row's history at node $k$ is the observed one; the
regressions are stratified by the prefix through fit rows, because the outcome design of a
deterministic node holds no arm block (the module docstring, `learned.py:22-26`).

Regressions per fold: $2^K + \sum_{k=1}^{K-1} 2^k = 2^{K+1} - 2$ (6 at $K = 2$, as today; 14 at
$K = 3$). Prefix index: node $k$'s `(n, 2^{k-1})` arrays are indexed by the $(k-1)$-prefix as
$\sum_{j=1}^{k-1} a_j 2^{k-1-j}$ (big-endian, so at $K = 2$ column $a_1$, as today).

The witness hook `second_rule` (`learned.py:720`) becomes `later_rules: Mapping[int, FloatArray]
| None`: for each node $j > 1$ an `(n,)` code array that replaces every prefix's learned rule at
$j$ in the carried value below $j$. `None` is the estimator.

### 3.2 Types and record

- `LEARNED_REGIMEN_NODES` (`learned.py:109`) is removed; the horizon is `data.n_times`
  everywhere it is read (`learned.py:735, 757, 785, 947`). A new `LEARNED_REGIMEN_MIN_NODES = 2`
  backs the one-node refusal.
- `LearnedRules` (`learned.py:650`): `assignments` and `blips` become `(n, K)`;
  `second_node_blips` becomes `branch_blips: tuple[tuple[FloatArray, ...], ...]`, per fold the
  arrays of nodes $2..K$, node $k$'s of shape `(n, 2^{k-1})` in prefix-index order. No alias
  (no backward compatibility). `learn_fold_rules` and `_learn_in_fold` gain
  `keep_branch_blips: bool = False`: the estimator never keeps them (the record reads only the
  `(n, K)` blips, `learned.py:1135-1202`), so `branch_blips` is empty on the estimator path and
  filled only for witnesses and the study truth. The rules are assigned forward from node 1,
  which is fitted last, so each fold job holds every prefix's rule and blip at nodes $2..K$ until
  the fold ends ($2(2^K - 2)$ arrays of $n$ floats), plus one node's per-prefix predictions and
  carried values at a time (up to $2^K + 2^{K-1}$ at the last node): about $2.5 \cdot 2^K$
  arrays of $n$ per running fold job. After the jobs, the $V$ folds' `(n, K)` blips and codes are
  held until the record is built.
- **Memory guard** (`estimator.py:7331`, `_memory_guard.py:236-263`). A learned regimen keeps
  the shipped count, `plans=len(branch_plans)`: $2^K$ plans, each counted as a full recursion.
  The guard only refuses; it never caps by itself, and an over-prediction only refuses earlier.
  The count is an upper bound, and a loose one. Plan review 4 traced the guard's full
  prediction against the fit's `tracemalloc` peak at one worker: 4.48 to 14.79 at $K = 3$ and 4,
  $n = 2{,}000$ and $20{,}000$, $V = 3$ and 10; at $K = 2$ the same ratio is 5.66 and 11.74 (plan
  review 2's 2.4 to 3.1 was `MARGIN * draw / peak`, without the band). At four workers the
  process-tree RSS rise reads 1.72 to 2.19, mostly the loky worker baselines that the guard counts
  for every family. The Q-learning's own arrays (about $2.25 \cdot 2^K$ arrays of $n$ per job, plus
  the held $(V, n, K)$ fold results) grow at $2^K$ but do not set the peak at $K = 3$ and 4: the
  traced peak grows 1.2 times from $K = 3$ to 4, the prediction 1.6 times. **No band.** A learned
  fit builds no simultaneous band (`longitudinal-tmle.md:2022`; plan review 5 traced the same peak
  with the band on and off), yet the guard counts one. `fit_counts` (`_memory_guard.py:1675`)
  counts no band for a learned regimen, so neither the prediction nor the "including the
  simultaneous band" clause of the preview and the refusal names a band the fit never builds.
  This moves the two-node prediction too (only downward, and the guard only refuses). **The
  refusal for every learned regimen.** `FitCounts` gains `learned_nodes: int = 0` (K on a learned
  regimen; the default keeps the six tests and `tests/diagnostics/x106_j2d_memory/generate.py:417`
  that build `FitCounts` directly), set in `fit_counts`. When `learned_nodes` is nonzero,
  `refusal` (`_memory_guard.py:1517-1519`) drops the sentence "At one worker it can exceed the
  true peak by up to {factor} times, more on fits under about 20 MiB ...", which the shipped count
  breaks, and states instead: "For a learned regimen at {K} nodes the prediction counts each of
  its {2^K} branch plans as a full recursion, an upper bound that over-predicts by more as the
  node count grows; no factor is stated." Its alternative drops "or fit fewer regimens", since a
  learned regimen is fitted alone. This holds at two nodes as well: plan review 5 read the
  two-node learned fit, in range and with the band off, at 3.54 to 3.86 times the traced peak
  for $n = 20{,}000$ to $100{,}000$ (5.78 with the band on), above `FACTOR`, while a static
  four-regimen fit at $n = 100{,}000$ reads 1.74, so the excess is the learned count's. The
  preview note states no factor, so it changes only in its band and `outside_range` clauses.
  A stated learned-regimen factor (review 4's option (a)) was not
  adopted: the factor grows with K, so any number would be true only up to the largest K
  measured, and an upper-side `tracemalloc` check would move with library versions. From three nodes the
  plan count (8 and up) is outside the calibrated 1-to-4 range (`_memory_guard.py:517`), so the
  guard's `outside_range` note names the extrapolation, as it does for any fit outside its range.
  A fitted learned-regimen term was considered and not adopted: plan review 3 showed that its
  four-job cells cannot be traced from the parent (the per-job set lives in the loky workers) and
  that a derived coefficient would need its own calibration cells, while the shipped count is
  already a measured upper bound. Two-node fits keep the shipped count and lose only the band
  term and the factor sentence. Tests (W-K11): at $K = 3$ and
  $K = 4$, one worker, $n = 2{,}000$ and $20{,}000$, the guard's prediction is at least 1.35 times
  the `tracemalloc` peak of the fit (a lower-side check: a measured bound, not a formula read
  back). The bound cannot see the plan count (with `plans` mutated to 1 it still reads 2.78 to
  6.93, and 5.84 at $K = 4$, $n = 20{,}000$, $V = 3$), so the test pins the counts the guard
  received directly: `plans == 2**K` and `learned_nodes == K`, which a one-plan mutation fails.
  `docs/technical-reference/longitudinal-tmle.md:3516` and a new sentence after `:3711` say "the
  $2^K$ branch plans of a learned regimen at $K$ nodes, an upper bound that over-predicts more as
  $K$ grows, extrapolated from three nodes, with no band", and that the refusal states no factor
  for a learned regimen. `:3697` describes a two-node checked cell and its opening is pinned by
  `tests/diagnostics/x106_j2d_memory/generate.py:653`, so it is left alone.
  `docs/technical-reference/scope-and-refusals.md:742`, which quotes the refusal template with
  the factor, adds the learned-regimen variant.
- **Callers of the changed internals** (none is result-moving; each is ported in this change):
  - `tests/studies/_learned_regimen_law.py:296-311`, the two-node study's `fold_locality` control
    `_validation_fold_rules`, unpacks `_learn_in_fold`'s three returns and builds
    `LearnedRules(second_node_blips=...)`. Port it to the new returns and `branch_blips`. This is a
    result-neutral edit of a registered study: declared in `tests/canonical/provenance-revisions.md`
    with the reason, and W-K2 checks that the ported control returns the same codes as at
    `0950da67` on the two-node panel.
  - `tests/studies/learned_regimen_ltmle.py:145` says "more than two nodes ... stays refused":
    reworded to "more than two nodes is keyed apart (`learned-regimen-ltmle-three-node`)", a docs
    edit in a study module, also declared result-neutral.
  - `tests/unit/test_learned_retention.py:75, 147, 180, 213` read `second_node_blips`.
  - `tests/unit/test_longitudinal_learned_regimen.py:605-606, 654-655, 701-703, 1072` pass
    `second_rule=` or read `second_node_blips` and the three-tuple.
- `branch_plans` (`learned.py:619`) returns the $2^K$ static plans, each labelled with its prefix.
- `learned_regimen_record` (`learned.py:1135`): node $k$'s at-risk rows in fold $v$ are its
  held-out rows uncensored through $k - 1$ whose observed codes at nodes $1..k-1$ equal the fold
  rule's; its disagreement reads every row uncensored through $k - 1$. Fields keep their names;
  `fold_rules` and `fold_blips` are `(V, n, K)`.
- Docstrings and `describe()` (`learned.py:1090`) say "rule sequence" for "rule pair", and the
  Q-learning sentence names the backward order from node K. `LearnedRegimenNode.rule_disagreement`
  says the code at node $k$ is the rule of the prefix the fold chose.
- The estimator's fit path (`estimator.py:8311-8330, 8460-8490`) needs no change beyond the
  removed constant; the memory guard keeps its count (above). The preview refusal (`estimator.py:7566`) and
  `study.py:5874-5880` drop "two-node".
- Messages: `_LONE_FIT` (`learned.py:124`) says "two or more binary treatment nodes"; the
  held-design refusal (`learned.py:494`) says "at each of its treatment nodes"; the selector
  refusal (`learned.py:436-449`, table row 7 at `:376`) says "a pseudo-outcome regression below
  the last node" and "the later-node rules learned on the fold's whole training set", since
  `pseudo_learner` fits every node below the last. `interventions/base.py:855-857` ("For two
  longitudinal nodes ... rule pairs") and the comments at `_support_rows.py:6415, 7383` follow.

### 3.3 Support rows

The node count is the length of the support key's treatment axis (`_support_rows.py:4472`), so a
three-node fit does not match `G47` and reads experimental until the study registers. The study
declares row `G66`, `long_row("G66", ["learned-regimen-ltmle-three-node"],
regimens=("learned",), splitting=("cross_fitted",), treatment=<three binary nodes>)` licensing
`point` and `wald`, added only if every declared verdict passes. $K \ge 4$ matches no row and
reads experimental, with the limit stated in G66's notes. `G47`'s "More than two nodes ... refuse"
note changes to "More than two nodes are keyed apart (G66 at three)".

## 4. Tests

New tests go in `tests/unit/test_longitudinal_learned_regimen_k.py` (a three-node panel and a
four-node smoke); the two-node file keeps its witnesses, and its `test_one_node_and_three_nodes`
(`tests/unit/test_longitudinal_learned_regimen.py:918`) becomes a one-node refusal test. The
three-node panel: $W_1 \sim N(0,1)$, $W_2$ binary, $L_2$ and $L_3$ continuous, a binary
treatment and censoring after each node, the outcome effect at node 3 of sign
$1.5 L_3 - 0.6 A_2 + 0.5 A_1$, at node 2 of sign $1.2 L_2 - 0.5 A_1$, at node 1 moving with $W_1$,
so every node's rule treats a share inside (0.15, 0.85), each earlier rule depends on the later
ones, and the node-3 rule depends on both bits of its prefix. n = 1,500, three folds,
`LogisticRegression` and `LinearRegression`, as the two-node file.

Placement: the generic K-node sklearn longhand of the Q-learning (`longhand_q_learning(frame,
train, columns, outcome_model, pseudo_model)`) lives in `tests/studies/_learned_regimen_k.py`,
shared by W-K-L4 and the study truth. Tiers (`tests/tiers.py`): the new unit file and the sweep
kind are library tests (every interpreter); the study's design and harness tests are artifact
tests (once on 3.13). The implementation measures each new module's time and states it against
`tests/ci-budget.json` in the PR; the unit file is sized (n = 1,500, three folds; the K = 4 case
at n = 1,200 on two folds) to stay under 60 s on CI.

- **W-K2 (two nodes unchanged).** On the two-node panel the new `learn_fold_rules` returns the
  same assignments and blips as the shipped one, array for array, and every `branch_blips[fold][0]`
  equals the shipped `second_node_blips[fold]`. Pinned against values recorded from `0950da67`
  (`np.array_equal`). The two-node test file passes with only the edits listed in 3.2 (the
  renamed field, `later_rules` for `second_rule`, the new return shape). The ported study control
  `_validation_fold_rules` returns the same codes as at `0950da67` on the two-node panel, and the
  memory guard's counts for the two-node test fit equal those at `0950da67` apart from the band
  term, which is now absent.
- **W-K-L4 (longhand Q-learning at K nodes).** A generic sklearn-only longhand
  (`_longhand_k(frame, train, K)`, recursive over prefixes) reproduces every fold's blip of every
  prefix at every node (`atol=1e-7`) and every rule code exactly, at $K = 3$ and $K = 4$.
  Nonzero premises, each per fold: every node's treated share in (0.15, 0.85); at node 3, the
  blips of at least two prefixes differ in sign on more than 5% of the rows; at node 2, the two
  $a_1$ branches differ in sign on more than 5%.
- **W-K1 (stubbed rules give the known fit bit for bit).** A stub `learn_fold_rules` returning a
  known triple $(1\{W_1>0.2\}, 1\{L_2>-0.1\}, 1\{L_3>0\})$ in every fold gives the
  `DynamicRegimen(..., rule_kind="known")` fit bit for bit: estimate, curve, assignment,
  cumulative mechanism, and every node step's `at_risk`, `trained_on`, `initial`, `targeted`,
  `clever` and `epsilon`. Premise: each column of the known assignment treats 0.2 to 0.8.
- **W-K1b (each fold under its own triple).** Each held-out row's stitched initial at each node is
  its own fold's untargeted recursion under its own triple. Premise: two folds' triples differ on
  more than 5% of rows.
- **W-K1c (pooled fluctuation, exact longhand).** With a different known triple in each fold, a
  longhand of the three pooled logistic fluctuations (Newton on the intercept, node 3 then 2
  then 1) gives the targeted values, the estimate and the curve to $10^{-8}$.
- **W-K3 (scores).** Each node's pooled score at each row's rule is below $10^{-8}$; a mutation
  evaluating the clever covariate at fold 0's triple leaves some node's score above $10^{-3}$.
- **W-K4 (each node's rule reads the later learned rules; the nonzero check of each node).** For
  $k = 1, 2$: `later_rules` setting every node above $k$ to treat-all changes node $k$'s learned
  rule on more than 10% of the rows in every fold. For node 3: reading the node-3 code at a
  prefix other than the assigned $(d_1, d_2)$ changes the stored node-3 code on more than 5% of
  the rows at risk there, and this holds separately for the prefix that flips only $a_1$ and the
  one that flips only $a_2$, so a wrong-prefix index in either bit fails W-K-L4 on rule codes, not
  only on blips. Each of these is a mutation control with a stated floor computed on the panel.
- **W-K5 (variance).** The variance is $\frac{1}{n(n-1)}\sum_i (Z_i-\hat\psi)^2$ with $Z$ rebuilt
  from the node steps; the fold-centred variance differs from it (control).
- **W-K6 (validation rows move no rule).** Perturbing fold 0's validation outcomes changes no
  code of fold 0's triple; a scratch mutation fitting node 3 on every row of its stratum moves
  more than 2% of them.
- **W-K7 (record).** `fold_rules` and `fold_blips` are `(V, n, 3)`; node $k$'s treated shares and
  gap quantiles are recomputed by hand on the at-risk rows of 3.2; disagreement of node 3 reads
  rows uncensored through node 2; `describe()` names three nodes; save/load and dumps/loads keep
  the record.
- **W-K8 (ties).** A stub learner whose predictions tie assigns the lower arm at all three nodes.
- **W-K9 (sparse branch).** A panel where no training row of one fold took the prefix
  $(1, 1)$ at nodes 1 and 2 refuses before any learner with the branch label in the message.
- **W-K10 (refusals).** One node refuses with the new text; three and four nodes fit; every other
  `TestDataRefusals` and `TestSettingRefusals` case runs on the three-node panel too
  (parametrized over K).
- **W-K11 (memory guard).** As in 3.2: the prediction bounds the traced peak at three and four
  nodes by at least 1.35; the guard received `plans == 2**K` and `learned_nodes == K`; a
  `max_memory_bytes` just below the prediction refuses, at $K = 2$, 3 and 4, with the
  learned-regimen sentence naming that K and $2^K$ and without "up to 3.5 times" or "fit fewer
  regimens", while a static-regimen fit's refusal keeps the factor sentence (so a threshold
  mutation on `learned_nodes` fails at the smallest K it skips); the prediction and the refusal
  text name no band for the learned fit, and the same fit's counts with the band forced on
  differ (a mutation that keeps the band fails); the
  `outside_range` note names "8 regimens" at $K = 3$ and "16 regimens" at $K = 4$ (the test panel's
  censoring is out of range on its own, so finding the note alone would pass for the wrong
  reason); `branch_blips` is empty on the estimator path.
- **Support.** A three-node fit reads experimental before registration and supported from `G66`
  after; a four-node fit reads experimental.
- **Mutation controls run once on scratch copies** (recorded in the impl notes): wrong prefix
  index at node 3; node 3 fitted unstratified (all training rows); node 2's carried value read at
  the observed node-3 arm instead of the rule; record at-risk rows that check only node 1; the
  horizon left at 2. Each must fail at least one test.

The capability sweep gains kind `learned_regimen_three_node` (`tests/unit/_capability_sweep_support.py:3661`
pattern, `_READ`), with every surface answering as `learned_regimen` does.

## 5. Study: `learned-regimen-ltmle-three-node`

A new gated study, modelled on `learned-regimen-ltmle` (`tests/studies/learned_regimen_ltmle.py`,
`tests/studies/_learned_regimen_law.py`, `tests/canonical/learned_regimen_ltmle/README.md`). That
study's results do not move; its control code is ported (3.2) under a declared result-neutral
revision.

**Law.** A mixed law whose value under any fixed triple is an integral in one variable:
$W_1 \sim U(-1,1)$, $W_2 \sim$ Bernoulli(0.5); $\text{logit } g_1 = 1.4W_1 - 0.3W_2$;
$\text{logit } P(C_1=0) = 2.5 + 0.3W_1$; $L_2 \sim$ Bernoulli(expit$(0.4W_1 + 0.3W_2 - 0.6A_1)$);
$\text{logit } g_2 = -0.2 + 0.5L_2 + 0.4A_1$; $\text{logit } P(C_2=0) = 2.5 - 0.3L_2$;
$L_3 \sim$ Bernoulli(expit$(-0.2 + 0.5W_1 + 0.6L_2 + 0.3A_1 - 0.5A_2)$);
$\text{logit } g_3 = -0.1 + 0.4L_3 + 0.4A_2$; $\text{logit } P(C_3=0) = 2.5 - 0.2L_3$;
$Y \sim$ Bernoulli(expit$(\eta)$) with $\eta$ linear in $(W_1, W_2, L_2, L_3)$ inside each arm
stratum $(a_1,a_2,a_3)$: $\eta = \beta_0 + \beta_1W_1 + \beta_2W_2 + \beta_3L_2 + \beta_4L_3 +
a_3(\gamma_0+\gamma_1L_3+\gamma_2W_1-\gamma_3a_2+\gamma_4a_1) + a_2(\delta_0+\delta_1L_2+\delta_2W_1-\delta_3a_1)
+ a_1(\epsilon_0+\epsilon_1W_1+\epsilon_2W_2)$, with $\gamma_4 \ne 0$ so the node-3 rule reads both bits of its
prefix. The declared coefficients are $(\beta_0,\dots,\beta_4) = (-0.3, -0.3, -0.2, 0.3, 0.3)$,
$(\gamma_0,\gamma_1,\gamma_2,-\gamma_3,\gamma_4) = (-0.6, 1.2, 1.9, -1.5, 1.5)$,
$(\delta_0,\delta_1,\delta_2,-\delta_3) = (0.3, 1.2, -2.5, -0.9)$ and
$(\epsilon_0,\epsilon_1,\epsilon_2) = (-1.4, 2.2, 1.7)$, chosen by the gates below, each read by the
design test (`declared` is the `three_node` cell's learner, `squared_w1` the misspecified one).
Three features of the law follow from those gates. The node-2 effect falls in $W_1$
while the node-1 and node-3 effects rise, so the effects of a rule sequence do not compound
into an outcome probability near 0 or 1, where every blip on the value scale is close to 0 and
the margin gate fails (coefficients whose effects all rose in $W_1$ read 10% to 15% near-tie
mass at node 2). The node-1 effect reads $W_2$ ($\epsilon_2$), so `squared_w1`, which cannot see the
sign of $W_1$, still learns a node-1 rule with a margin, through $W_2$; without $\epsilon_2$ its
node-1 blip is nearly constant, and its limit has either a near-tie mass near 50% or a treated
share near 0 or 1. The treatment mechanism at node 1 reads $W_1$ at 1.4, not 0.6, so the arm-1
rows of the node-1 regressions lean to high $W_1$; at 0.6 `squared_w1`'s plug-in bias reads 1.0
to 1.4 units, under the gate's 2 (at the declared outcome coefficients it also fails the node-2
near-tie gate, 0.089, and the agreement gate, 0.988). Positivity is read on the cumulative probability of following a
triple and staying observed, against LTMLE's default bound of 0.01 on that product: its minimum
is 0.016 over every path (0.030 at a coefficient of 0.6), 0.040 along the declared cell's limit
rules, and 0.020 along `squared_w1`'s (3.1% of that cell's followed mass below 0.03). The design
test pins the three minimums, and a 100-fit check at the declared n counts the fits whose
estimated product reaches the bound; the study design review reads that count.

**Sample size, computed.** The design test simulates the mechanism part (treatment, censoring,
$L_2$, $L_3$; it does not depend on the outcome coefficients) with a ten-fold split per replicate,
2,000 replicates, and reads the probability that some fold has a last-node stratum
$(a_1,a_2,a_3)$ with fewer than 150 training rows uncensored through node 3. The declared n is the
smallest multiple of 400 at or above 2,000 at which that probability is at most 0.01. At the declared law a 1,000-replicate run gives 0.846 at n = 2,400, 0.094 at 2,800 and 0.001 at
3,200, so the expected n is 3,200; the design test pins the value it computes. The two-node study's n (2,000) is not matched; the rows are compared by their own
limits, not side by side.

**Limit rules of each cell, computed.** The cells run at the limit rule of their declared
learners, not the optimal rule, and coverage rests on that rule's margin (condition (ii)). The design test computes each cell's limit triple by the Q-learning with the declared learners on an
exact-law sample of $n = 400{,}000$ (seeded, recorded in the design test). The limit is the
probability limit of the Q-learning with a Bernoulli outcome, which condition (ii) reads, computed
without the outcome's noise. In that sample the outcome is replaced by its exact mean $\bar Q_0(A, L, W)$, and node 3 is fitted by the same
main-terms logistic model on each row entered twice, as an event weighted by $\bar Q_0$ and as a
non-event weighted by $1 - \bar Q_0$. The model is correct in each stratum, so the law's
coefficients solve its score equations on any sample, and the limit's node-3 regression is the
law's own (below $10^{-6}$ in the coefficients at $n = 10^5$); the log-likelihood is strictly
concave, so they are its only root, and the Bernoulli fit converges to the same coefficients.
Nodes 1 and 2 never read $Y$: their targets are the clipped predictions of the node above at its
rule, so the outcome's noise reaches them only through the node-3 coefficients, and their
least-squares projections are the same functionals of the law of $(W, L, A, C)$ in both versions.
The sample still enters through its draws of $(W, L, A, C)$, which decide the rows of each
stratum's regression. With a Bernoulli outcome instead, the node-3 boundary of `squared_w1`'s
limit moved between two samples on 0.8% of the mass at $n = 400{,}000$ and 0.6% at $10^6$, so
its agreement read 99.2% and 99.4%, under the 99.5% gate. Only `squared_w1` shows it because its
rules lead more mass to the node-3 boundary (near-tie mass 0.025, against 0.000 for the declared
cell). The
limit is cross-checked by a
second sample of the same size whose limit codes must agree on at least 99.5% of a 100,000-row
evaluation sample at every node. For each cell and node it reports and gates: the treated share at
risk in [0.25, 0.75]; the mass within 0.1 logit (node 3) or 0.01 value (nodes 1 and 2) of a tie at
the limit rule, at most 6% (disclosed and gated, so a weak-margin limit cannot pass unseen); the
limit value; and for `squared_w1` the plug-in limit bias. The untargeted limit is the Q-learning
plug-in at the limit learners: the mean, over the 100,000-row evaluation sample, of the limit
node-1 regression at the limit node-1 rule (the same reading the two-node study pinned,
`tests/studies/_learned_regimen_law.py:571`). Its difference from the limit triple's value, in
units of $\sqrt{V_{\mathrm{eff}}/n}$ with $V_{\mathrm{eff}}$ the limit triple's efficiency bound
(computed by the integrator) and $n$ the declared n, must be at least 2, so that
`targeting_necessity` has a limit bias to remove. Both are fixed before the pilot. The design test also asserts that the
law makes each earlier limit rule read the later learned ones: replacing the node-3 limit rule by treat-all changes the node-2 limit rule on at least 10% of the mass at risk, and replacing nodes 2
and 3 by treat-all changes the node-1 limit rule on at least 10%. That gate reads the declared
cell, because it checks a property of the primary fit: that its earlier rules are learned at the
later learned ones (W-K4 is its unit witness). `squared_w1` serves `conservative_coverage` and
`targeting_necessity`, which rest on its margin and its plug-in bias, so the gate does not read
it. Its node-1 limit rule moves on 0.0% (it treats by $W_2$ alone, and the same level either way)
and its node-2 rule on 32%; both are reported.

At the declared law, the readings are as follows:

| reading | `three_node` (learner `declared`) | `squared_w1` |
| --- | --- | --- |
| treated share at nodes 1, 2, 3 | 0.48, 0.50, 0.49 | 0.50, 0.50, 0.50 |
| near-tie mass at nodes 1, 2, 3 | 0.014, 0.007, 0.000 | 0.000, 0.016, 0.025 |
| limit agreement at nodes 1, 2, 3 | 0.999, 1.000, 1.000 | 1.000, 1.000, 1.000 |
| limit value | 0.877 | 0.678 |
| plug-in limit bias, in units | $-0.19$ | 3.52 |
| node 2 (node 1) moves when later rules treat all | 0.156 (0.120) | 0.316 (0.000) |

The optimal value is 0.878, the best static regimen is 0.248 below it, and the optimal node-3
rule moves with $a_1$ on 12.8% of the mass and with $a_2$ on 12.6%. It further asserts that the
optimal node-3 rule differs between the prefixes that differ only in $a_1$ on at least 10% of the
mass, and the same for $a_2$; and that the best static regimen is at least 0.05 below the optimum.

**Truth integrator.** Under a fixed triple the discrete cells are $(W_2, L_2, L_3)$, 8 of them;
$Y$ enters in closed form through expit$(\eta)$. In each cell the integrand in $W_1$ is
piecewise smooth, with breakpoints at the sign changes of every node rule active in the cell
(the node-1 rule, the node-2 rule of the prefix it selects, and the node-3 rule of the prefix the
first two select, read along every path). The integrator locates the union of those breakpoints
(bisection on a 4,001-point grid, then `brentq` to $10^{-12}$) and integrates each piece by 24-point
Gauss-Legendre. The design test checks it three ways: against `scipy.integrate.quad` with the
breakpoints passed (`epsabs=1e-11`, `epsrel=1e-11`), at two $W_1$-reading triples, to $10^{-8}$; against exact enumeration at a
triple that does not read $W_1$; and against a Monte Carlo of the law at $n = 4\times10^6$ (within
4 Monte Carlo SEs; a check of the law's coding, not of the integrator's accuracy).

**Learners.** Node 3 (`outcome_learner`): `LogisticRegression(C=1e6)` on $(W_1,W_2,L_2,L_3)$, a
correct model of each stratum in the Q-learning. Nodes 1 and 2 (`pseudo_learner`, declared): a
cubic polynomial in every history column by least squares, stated as its de-duplicated basis
(binary columns enter once, since $x^2 = x$; the fit is `lstsq`, as at two nodes). Treatment and
censoring: main-terms logistic, correct at every node. The estimator's own regressions pool the
followers' strata with no treatment column, so they are approximations, as at two nodes; coverage
rests on the correct $g$ (Cor 3).

**Truth per replicate.** Each fold's Q-learning is refit with the longhand of
`tests/studies/_learned_regimen_k.py`; all three rule codes must equal the stored ones on every
row (rule L4; a harness failure otherwise); each fold's triple is integrated as above; the
replicate's truth is the fold-weighted sum (`truth_varies_by_replicate`). The exactness gate
rebuilds the stacked variance from the stored node steps and raises above $10^{-8}$ relative.

**Cells**, all at the declared n with ten folds. The study code names the misspecified label
`squared_w1_three_node`, because the evidence descriptions key cell labels across studies and
`learned-regimen-ltmle` already holds `squared_w1`:

| cell | what | target failure |
| --- | --- | --- |
| primary `three_node` | the declared fit | bias leg, coverage floor, SE sanity |
| `interval_calibration` on `three_node` | positive; SE x 0.80 control; one-bound-unit noise control | each control must fall below the SE-ratio band |
| `conservative_coverage` on `squared_w1` | `pseudo_learner` replaced by one that squares column 0 ($W_1$) and passes every other column through, then the same cubic basis: at node 1 on $(W_1^2, W_2)$, at node 2 on $(W_1^2, W_2, L_2)$; $g$ correct; coverage only, floor 0.92; control SE x 0.80 wholly below 0.92 | a misspecified pseudo-outcome regression at both nodes below the last |
| `targeting_necessity` | targeted against the untargeted plug-in (mean of the stitched node-1 initial), labels `three_node` and `squared_w1` | targeting removes the plug-in's bias: `squared_w1`'s limit bias (gated above at 2 SEs) and `three_node`'s finite-sample bias; the smaller displacement at least 0.5 positive-arm SDs |
| `fold_locality` | the declared fit against each fold's rules learned on its validation rows (`ValidationRowRule`), each read against its own triples' value | control bias clears the margin; displacement at least 0.5 |

**Pilot.** At the declared n, under throwaway labels: 2,000 draws of `three_node` (the declared fit,
which also gives the untargeted plug-in), 2,000 of `squared_w1`, and 400 of the `fold_locality`
control fit paired with the first 400 `three_node` draws. Each arm began at 400 draws and was
extended by 1,600 when its first 400 could not size its cell (guide/studies.md, Sizing). The pilot
gives each arm's SE-ratio dispersion, coverage on the reported interval, the necessity
displacements, the locality control's bias and the seconds per fit. It ran on cleverly-tmle
`aee21388`, before the one-class fallback of the node-3 learner; the 9 locality fits that met a
one-class stratum were refit on `a663c2e3`, and the `squared_w1` extension (label 20271966) ran on
`a663c2e3` with uncommitted edits to two test files only (`rows/X11/impl-notes-b2.md`).

**Sizing.** Each count is the smallest multiple of 400, at least 1,200, whose predictive pass
probability reaches 0.95 on the pilot (guide/studies.md, Sizing); the design test recomputes every
count from the pinned pilot readings, including the necessity and locality counts from their own
pilot displacements, and the product of the gated cells' passes. Controls lie wholly below the band
at their count with probability above 0.999. The declared counts:

| cell | draws | predictive pass |
| --- | --- | --- |
| primary `three_node` | 1,200 (the floor) | above 0.999 |
| `interval_calibration` | 7,200 | 0.950; each control falls below the band with probability above 0.999 |
| `conservative_coverage` | 4,800 | 0.958; the binding leg is the positive's floor (pilot coverage 0.941) |
| `targeting_necessity` | 1,200 per label (the floor) | above 0.999 for each label |
| `fold_locality` | 1,200 (the floor; 2,400 fits) | 0.997 |

All gated cells pass together with probability 0.907, so the designed chance of at least one red
cell is 0.093. By cell: primary below 0.001, `interval_calibration` 0.050 (0.048 of it on the high
side), `conservative_coverage` 0.042 (almost all on the positive's floor), `targeting_necessity`
below 0.001, `fold_locality` 0.003. Any red cell keeps G66 unregistered until its route ends. The record seeds are 20271989 and 20271990:
the nine pairs from 20271971 on, in steps of two, that the design test refuses would each draw at least one sample
seed of another X11 study at these counts.

**Red-cell reading** (declared before the run): a red calibration row is a finite-sample red only
under guide/studies.md's three conditions. A conservative reading is not declared: the pilot reads
an SE ratio of 1.015 on 2,000 draws, whose 99% interval (about 0.973 to 1.057) contains 1, so no
pilot diagnosis places a departure on the conservative side. At 7,200 draws the predictive law of
the ratio is about N(1.015, 0.019²): the row leaves the band below with probability 0.0006 and
above with probability 0.048. A high-side red excludes 1, so it is a defect suspect. Its diagnosis
reads the replicates' SEs against the oracle SE and the influence-curve term the curve omits
($D_g$; JCI Cor 3 predicts that direction under a correct $g$). If it finds a defect, the defect is
fixed and the cell rerun under a fresh declaration. If it finds none, the row publishes red under
`reporting` with an owner row in the Red-cell owners table, adds no green calibration row, and is
narrated as an SE that reads high by the measured ratio. A red `conservative_coverage` row (designed chance 0.042, almost all of
it on the positive's floor of 0.92) is a defect suspect. Its diagnosis reads the misspecified
fits' SEs against their empirical SD and the oracle SE, and the per-side misses. A defect is fixed
and the cell rerun under a fresh declaration. If none is found, the row publishes red under
`reporting` with an owner row, G66 carries no conservative-coverage claim for a misspecified
learner, and the limits say so. Every other red row is a defect suspect, diagnosed before any
route. While any red row's route is open, G66 is not registered.

**Intervals the cells read.** The primary and every positive read the reported interval, which is
range-logit on the scaler's [0, 1] range: $\operatorname{expit}(\operatorname{logit}\psi \pm z\,
\mathrm{se}/(\psi(1-\psi)))$. The pilot's coverage readings are read on that interval. The SE x
0.80 controls of `interval_calibration` and `conservative_coverage` read the symmetric Wald interval
at the shrunken SE, as in the two-node study. On the 2,000 draws of each arm the two agree (0.8845
either way for `three_node`; 0.8725 Wald against 0.873 range-logit for `squared_w1`), so the control shows that the gate detects a 20% SE shortfall, and the page
and G66's limits say that it reads the Wald interval.

**Comparator.** None: no maintained package fits a learned multi-node regimen by cross-validated
TMLE. The docs say "no comparator".

**Budget.** 18,000 fits: 1,200 + 7,200 + 4,800 + 2 x 1,200 + 2 x 1,200 (the locality cell fits
twice per draw). The pilot's extension ran 4.27 s per fit, harness included, with 4 processes on
4 cores, so about 21 CPU-hours. The brief uses that rate. One cloud runner on 4 cores takes about
5.5 hours wall; placement follows guide/studies.md, and the first-checkpoint rate check applies.

## 5b. Study: `learned-regimen-ltmle-three-node-adaptive`

**Why.** G66 keys no learner (guide/science.md, The nuisance standard), so it covers fits with
any treatment, censoring and outcome learner. Section 5's study fits correct parametric $g$ and
$c$, and its coverage rests on them (JCI Cor 3: the curve omits $D_g$, and with $g$ fitted by
maximum likelihood in a model that contains it, that omission is conservative). guide/studies.md
(Nuisances in estimator studies) asks for an adaptive arm with a learner that reaches the rate
on the study's law and a report of its nuisance error. Narrowing G66 to the parametric case
would key a learner, which the standard forbids, so the row either carries an adaptive arm or
loses `wald`.

**What the arm tests, and what it does not** (study design review, findings 1 and 2). The arm's
treatment and censoring learner is a sieve logistic whose class contains every $g_k$ and $c_k$ of
the law, with its basis read off the data. At the declared n its weight error is 1.6 to 1.9 times
the correct parametric fit's (table below): a near-parametric rate with a larger constant. The
projection argument behind Cor 3 still applies to a sieve MLE asymptotically, so the arm measures
data-adaptive sieve fits of $g$ and $c$ with more variance at finite n. It does not measure a
non-likelihood learner (a forest or a booster), whose error is slower and whose omitted term is
not a projection. The estimator's own outcome regressions are approximations in this arm, as in
section 5: their targets jump where the fold rules switch in $W_1$. The interval's validity rests
on the $g$ and $c$ fits. G66's limits and the evidence page say all of this as information, and
the page does not present the sieves as validated learners. A non-likelihood $g$ arm is a
follow-up, not part of this row.

**A study of its own.** The arm is a separate gated study, not a new cell of section 5's, so
section 5's committed run and verdicts stand and no passed cell is re-run. It joins G66's
evidence next to `learned-regimen-ltmle-three-node`. Same law, same n (3,200), same ten folds,
same estimand, the same truth harness (rule L4 refit with the same learners, the exact
integrator, the exactness gate).

**Learners** (`tests/studies/_learned_regimen_k3_law.py`, cell `adaptive`). Every nuisance is a
sieve whose basis is read off the data. Each continuous column ($W_1$) enters as a cubic
regression spline, truncated-power basis, with $\lfloor m^{1/5} \rfloor$ interior knots at the
quantiles of the $m$ fitting rows; columns are standardized.

- `SieveLogistic` (node-3 outcome, treatment, censoring): the spline, each binary column and each
  product of two binary columns; logistic with $C = 10^3$; a one-class fit predicts its share.
  An additive logistic sieve: its class contains each $g_k$, $c_k$ and node-3 stratum logit of
  the law, but it is not told so.
- `SieveRegression` (nodes 1 and 2): the spline crossed with every product of the binary columns
  (one spline per cell of the binary history), ridge $\alpha = 10^{-3}$. Those regressions are
  not additive, so the sieve is a tensor one.

Rates, per nuisance. A cubic spline sieve with $K \asymp m^{1/5}$ knots has $L_2$ error
$O_p(m^{-2/5})$ on a target with two bounded derivatives in $W_1$. That covers the treatment and
censoring models and the Q-learning node-3 strata, whose logits are linear in $W_1$ (their
classes contain them, so the error is near-parametric). The Q-learning node-1 and node-2 targets
are expectations of a maximum, kinked in $W_1$, and the sieve reaches about $m^{-3/10}$ there,
which changes the learned rules, not the target's validity (the target is the value of the rules
the fit learned). The estimator's own node-3 regression is `SieveLogistic` on
$(W_1, W_2, L_2, L_3)$ over the followers; its target jumps at the rule boundaries and its
$W_1$ slope differs by arm, so it is inconsistent, and the node-1 and node-2 targeting
regressions are consistent only slowly. As in section 5, coverage rests on $g$ and $c$. The
nuisance error is reported, not gated: each row carries `weight_log_rmse_k`, the root mean square
over the rows that followed their fold's rules and stayed observed through node $k$ of
$\log(\hat\pi_k / \pi_k)$, where $\pi_k = \prod_{j \le k} g_j(A_j \mid H_j)\,c_j(H_j)$ and
$\hat\pi_k$ is the inverse of the fit's own clever covariate there (the $g$ side of the product
remainder; the outcome side is not reported). Its parametric reference is the same reading on
section 5's learners, 200 fits under throwaway label 20271997 (`reference.py`,
`reference.jsonl`).

**Cells.**

| cell | what | target failure |
| --- | --- | --- |
| primary `adaptive_three_node` | the adaptive fit | bias leg, coverage floor, SE sanity |
| `interval_calibration` on `adaptive_three_node` | positive; SE x 0.80 control; one-bound-unit noise control (bound 1.015554, section 5's) | each control must fall below the SE-ratio band |

No `conservative_coverage`, `targeting_necessity` or `fold_locality` cell: those carry claims
about the misspecified pseudo-outcome learner, targeting and fold locality, which section 5's
cells settle and which do not depend on the treatment learner.

**Pilot** (`rows/X11/scripts/b2-adaptive-pilot/`, `pilot.jsonl`, `readings.py`). 4,000 draws of
the adaptive fit at the declared n under throwaway labels 20271991 (400), 20271993 (1,600) and
20271995 (2,000); draw $i$ of label $\ell$ has sample seed $(1000\ell + i) \bmod 2^{32}$ and fold
seed $(1000\ell + i + 500{,}000) \bmod 2^{32}$. The first 400 read an SE ratio of 0.918 and could
not size the cell, so the pilot was extended by 1,600 (pooled 2,000: 0.964, 99% bootstrap
interval 0.928 to 1.006, still no count at 0.95), then by 2,000 (guide/studies.md, Sizing:
extend the arm whose plug-in pass is below 0.90). It ran on cleverly-tmle `be59e030` with the
law module's sieve edits uncommitted; they were committed unchanged at `50803396`. Pooled readings:

| reading | value |
| --- | --- |
| SE ratio (mean SE / SD), 99% bootstrap interval | 0.975 (0.949 to 1.004) |
| bias, in SDs | 0.011 |
| coverage, reported range-logit interval | 0.944 (misses 3.2% below, 2.4% above) |
| coverage, symmetric Wald | 0.934 |
| oracle SE (efficient curve at the fold rules) / SD | 0.904 |
| SE x 0.80 control: ratio, Wald coverage | 0.780, 0.868 |
| noise control: ratio, Wald coverage | 0.719, 0.835 |
| median `weight_log_rmse` at nodes 1, 2, 3 (10th to 90th percentile) | 0.040 (0.029 to 0.053), 0.088 (0.069 to 0.111), 0.142 (0.114 to 0.176) |
| the same on section 5's parametric learners (200 fits) | 0.024, 0.052, 0.077: the sieve's is 1.64, 1.71 and 1.85 times it |
| seconds per fit, harness included (4 processes on 4 cores) | 5.29 |
| failed fits, solver warnings, rule L4 mismatches | 0, 0, 0 |

The empirical SD is 10% above the oracle SD: at n = 3,200 the adaptive nuisances add variance
that the efficient curve does not carry. The reported SE tracks most of it (ratio 0.975). Read
by label the ratios are 0.918 (400), 0.977 (1,600) and 0.987 (2,000), so the first block's low
reading was noise. By tertile of `weight_log_rmse_3` the SE ratio reads 0.993, 0.986 and 0.949
(Wald coverage 0.938, 0.938, 0.926): the shortfall sits where the nuisance error is largest.

**Sizing.** The predictive per-cell rule on the 4,000 pooled draws (guide/studies.md, Sizing),
as section 5's design test computes it: `interval_calibration` 8,400 draws (predictive pass
0.951; 0.998 with the readings as known); primary 1,200, the floor (above 0.998). Both controls
fall below the band with probability above 0.999. All gated cells pass together with probability
0.950 (0.9496). The designed chance of a red cell, about 0.05, is all on the low side: the
calibration ratio's lower end below 0.93. The design test recomputes every count from the pinned readings.

**Seeds.** The record seeds are 20272021 and 20272022, the first pair from 20272001 on, in steps
of two, whose declared sample seeds are no other X11 study's and no other study's pilot seed. The
design test refuses the nine earlier candidates that draw another X11 study's seed, with their
clash counts, and 20272007, which draws a seed of `learned-rule-optimal-value`'s pilot label
20269193; it checks this pilot's and the reference's seeds against every declared seed.

**Red-cell reading** (declared before the run). The pilot's 99% SE-ratio interval (0.949 to 1.004)
contains 1 and lies above the band's lower end, so no conservative reading is declared. A low-side
calibration red (the ratio interval's lower end below 0.93, or coverage below 0.92) is a defect suspect only if
the diagnosis finds an error in the curve or the harness; the expected cause is the omitted
nuisance-estimation term, which is a property of the method, not a defect. Its diagnosis reads the
replicates' SEs against the oracle SE and the empirical SD, by `weight_log_rmse` tertile. With no
defect, the row publishes red under `reporting` with an owner row, and G66 loses `wald`: a row
may not key a learner, so the interval would read experimental for every three-node learned fit,
and the limits would say that coverage held with correct parametric $g$ and $c$ and fell short
with adaptive ones by the measured ratio. G66 keeps `point`. The owner row's content is a
variance that carries the mechanism-estimation term for learned three-node regimens. A high-side red is a defect suspect, diagnosed before
any route. Every other red row is a defect suspect. While any red route is open, the adaptive
study is not added to G66 and PR #947 does not merge.

**Registration.** If every verdict passes, G66's evidence gains this study and its cells gain
`adaptive_three_node`. At the pilot's ratio the run's 99% interval is expected near 0.954 to
0.996: inside the band and below 1. So G66's limits and the evidence page
`learned-regimen-ltmle-three-node-adaptive.md` state, as information and with no learner in a key:
the measured SE ratio and its interval; the reported-interval coverage against the Wald
coverage; that the sieve classes contained the law's treatment and censoring mechanisms; that
the estimator's own outcome regressions were approximations; and the median weight errors
against the parametric reference. They do not call the interval calibrated for adaptive learners
in general, and they say a non-likelihood treatment learner was not measured. A validation-grid
row follows the parent's.

**Budget.** 9,600 fits (1,200 + 8,400) at 5.29 s: about 14.1 CPU-hours, one cloud runner on 4
cores for about 3.5 to 4 hours wall. The runner is Sonnet 5.5 at medium effort; a smoke and the
property harness check come first.

## 6. Plots and assessment

The K-node fit is the same result class (`LongitudinalResult`), the same estimand
(`ey_regimen[<label>]`), the same regimen kind (`learned`), the same engine and the same record
class. Every plot and operation answers as the two-node fit does, because none reads the node
count except through arrays sized by it:

- refit, truncation replay, truncation curve, refutations that refit: refused, `IMPLEMENTATION_GAP`,
  F27 (`learned_regimen_refusal`), unchanged.
- plots and reads the two-node kind answers (`_READ` in the sweep): answered the same; the sweep
  kind `learned_regimen_three_node` checks each one at K = 3.
- sensitivity operations: those the two-node kind declares, unchanged.

No new result class, fitted method, engine, target family or estimand. New support-key value: the
three-node treatment axis under regimen kind `learned` (row `G66`). The plot result matrix entry
follows the sweep kind (checked at implementation; if the matrix lists kinds by hand, it gains
the new one beside `learned_regimen`).

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md`: "Learned regimens" (K nodes, the per-prefix
  Q-learning, the regression count, the sparse-branch refusal) and its refusal table (`:2013`,
  the first row loses "more than two nodes"); also `:18`, `:2244`, and the memory-guard sentences
  at `:3516` and after `:3711` (the learned-regimen count, no band, no factor; 3.2).
- `docs/technical-reference/scope-and-refusals.md:1019`: "For two or more longitudinal nodes";
  `:742`, the memory refusal template, gains the learned-regimen variant (3.2).
- `docs/technical-reference/evidence.md:549` and the evidence anchor it reads
  (`src/cleverly/_support_rows.py:7782-7790`): the row covers K nodes; the oracle sentence is
  limited to two nodes, and the K = 3 evidence is W-K1, W-K1c and the long-horizon studies (section
  0); "More than two nodes ... are X11 (b2)" becomes the (b2)(2) list.
- `docs/api/interventions.md:29` ("a two-node longitudinal fit") and
  `src/cleverly/interventions/base.py:855-857`: two or more nodes.
- New method-evidence page `learned-regimen-ltmle-three-node.md`, validation grid rows, the
  technical-reference index row; `learned-regimen-ltmle.md` gains a line pointing at it.
- G66's limits and the method-evidence page state the regime the pass was measured in: every fit
  raises `SparseInfluenceWarning` (Kish size about 25 to 60 at n = 3,200; influence-curve
  kurtosis about 90, skewness about -8); the validated interval is the reported range-logit one,
  and an identity-scale or one-sided use of the SE is not covered; the per-side miss rates of the
  primary and the calibration positive, on the reported and the Wald interval, are published as
  readings (reported, not gated); and the SE x 0.80 controls read the symmetric Wald interval.
- User guide `longitudinal.md`, `longitudinal-plans.md`, `capabilities.md`: the node count.
- `docs/roadmap.md`: part (b2)'s row (`:861`) drops "at more than two nodes" and its
  natural-extension sentences; the summary table (`:111`) drops "and part (b2) beyond two nodes"
  from its readiness cell and keeps "source audit for the other compositions of part (b2)".
  `docs/roadmap-delivered.md` gains "X11 part (b2), the value of learned rules at more than two
  nodes". `docs/references.md:706` if its sentence names the node count.
- Waived with a reason: `docs/development/example-notebooks.md:154-155, 337` ("a learned two-node
  regimen"): they describe the two-node tutorial and `CausalStudy`, which stay true.
- Every page `tests.docs_impact` lists.

## 8. Order of work

1. This plan, its Opus review, remediation until clean.
2. Implementation (3.1, 3.2) with the witnesses of section 4, the sweep kind and the memory-guard
   bound;
   implementation review until clean.
3. Study declaration (law module, driver, design test with the n, limit-rule and integrator gates,
   declaration commit), pilot, study design review until clean, smoke, brief, runner thread
   through the coordinator.
4. Registration: G66, the method-evidence page, docs; docs review; the PR, opened once the
   study's results are committed to the branch.
5. The adaptive arm (5b): pilot, rev 10 with its Opus review, the declaration commit, smoke,
   brief, runner; then G66 gains the adaptive study, or loses `wald` on a red route; merge on
   green.

No dependency on another open row. The two-node files are shared only with X11 itself.

## 9. Open questions

1. **No cap on K.** Settled: no node cap in code. The follower check refuses sparse strata, the
   memory guard bounds the fit's memory with its shipped $2^K$-plan count, and the record shows
   weak margins. The guard's count over-predicts by more as K grows (review 4 extrapolates
   9.7 GiB at $K = 7$ and 21.2 GiB at $K = 8$, $n = 100{,}000$, for a working set well under
   2 GB), so in practice it limits K earlier than memory does. The refusal says this for a
   learned regimen from three nodes (3.2) rather than stating a factor the count breaks, and the
   user can raise `max_memory_bytes`. A cap would refuse a well-posed estimand on cost alone, and
   a tighter count is out of scope here.
2. **A node-dependence study cell.** Settled: none. Both arms of such a cell are valid estimators
   of their own targets, so it could not fail for a defect. The claim it was meant to carry, that
   the law makes each earlier rule read the later learned ones, is a deterministic design-test
   assertion on the limit rules (section 5), and W-K4 is the unit witness.
3. **n.** Settled by computation in the design test (section 5); expected 3,200.
