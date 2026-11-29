# X11 (b2)(1) plan: the value of learned rules at more than two nodes

Rev 1, 2026-11-29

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
any node count) are the ones the shipped `LTMLE` already uses for `DynamicRegimen` at any K
(`docs/technical-reference/longitudinal-tmle.md`, the dynamic-regime rows; the dynamic-rule
oracle of `tests/unit/test_influence_gateaux_longitudinal.py`).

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
fold; the plan adds the branch's arm prefix to it through the plan label (`"learned regimen
branch (1, 0, 1)"`) so the user can see which stratum is empty. No node cap: the theory has none,
and the follower check refuses where the sample cannot support the strata.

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
positivity of $\prod_{j \le k} g_j(d_j \mid H_j)$ and coarsening at random, as for any known
dynamic regime. Its efficient influence function is the standard
$D_d = \sum_{k=1}^K \frac{1\{A_{1:k} = d_{1:k}, C_{1:k} = 0\}}{\prod_{j\le k} g_j}
(\bar Q^d_{k+1} - \bar Q^d_k) + \bar Q^d_1 - \Psi_d$, which the shipped LTMLE targets at any K.
Nothing here uses $K = 2$.

**The stacked estimator.** As at two nodes: fold $v$'s untargeted recursion under $d_v$ on its
training rows, held-out predictions stitched, one pooled logistic fluctuation per node from $K$
down to 1 with the mechanism evaluated at each row's own rule (`fit_learned_regimen`,
`learned.py:877-990`; the targeting code is K-generic, `sequential.py:5171-5640`). The
estimator minus the target decomposes as
$\sum_v (n_v/n)\{P_{n,v} - P_0\} D_{d_v}(\bar Q^*_v, g_v) + \sum_v (n_v/n) R_2(d_v)$, where
$R_2(d) = \sum_{k=1}^K E_0[\prod_{j<k}\frac{g_{0,j}}{g_{j}}\,(\frac{g_{0,k}}{g_k} - 1)
\cdot (\bar Q^d_{0,k+1}-\bar Q^d_{k+1}\text{ terms})]$, the usual sum over nodes of products of a
mechanism error and an outcome-regression error. The empirical-process term needs no Donsker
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
$K = 3$). Prefix index: $\sum_j a_j 2^{k-1-j}$ (big-endian, so at $K = 2$ column $a_1$, as
today).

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
  (no backward compatibility).
- `branch_plans` (`learned.py:619`) returns the $2^K$ static plans, each labelled with its prefix.
- `learned_regimen_record` (`learned.py:1135`): node $k$'s at-risk rows in fold $v$ are its
  held-out rows uncensored through $k - 1$ whose observed codes at nodes $1..k-1$ equal the fold
  rule's; its disagreement reads every row uncensored through $k - 1$. Fields keep their names;
  `fold_rules` and `fold_blips` are `(V, n, K)`.
- Docstrings and `describe()` (`learned.py:1090`) say "rule sequence" for "rule pair", and the
  Q-learning sentence names the backward order from node K. `LearnedRegimenNode.rule_disagreement`
  says the code at node $k$ is the rule of the prefix the fold chose.
- The estimator (`estimator.py:8311-8330, 8460-8490`) needs no change beyond the removed
  constant. The preview refusal (`estimator.py:7566`) and `study.py:5874-5880` drop "two-node".
- `_LONE_FIT` (`learned.py:124`) says "two or more binary treatment nodes".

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
$1.5 L_3 - 0.6 A_2$, at node 2 of sign $1.2 L_2 - 0.5 A_1$, at node 1 moving with $W_1$, so every
node's rule treats a share inside (0.15, 0.85) and each earlier rule depends on the later ones.
n = 1,500, three folds, `LogisticRegression` and `LinearRegression`, as the two-node file.

- **W-K2 (two nodes unchanged).** On the two-node panel the new `learn_fold_rules` returns the
  same assignments and blips as the shipped one, array for array, and every `branch_blips[fold][0]`
  equals the shipped `second_node_blips[fold]`. Pinned against values recorded from `0950da67`
  (`np.array_equal`), and the whole two-node test file passes unchanged except for the renamed
  field.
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
  the rows at risk there, so a wrong-prefix index fails W-K-L4. Each of these is a mutation
  control with a stated floor computed on the panel.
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
`tests/studies/_learned_regimen_law.py`, `tests/canonical/learned_regimen_ltmle/README.md`),
which stays as it is.

**Law.** A mixed law whose value under any learned triple is computable to $10^{-9}$:
$W_1 \sim U(-1,1)$, $W_2 \sim$ Bernoulli(0.5); $\text{logit } g_1 = 0.6W_1 - 0.3W_2$;
$\text{logit } P(C_1=0) = 2.5 + 0.3W_1$; $L_2 \sim$ Bernoulli(expit$(0.4W_1 + 0.3W_2 - 0.6A_1)$);
$\text{logit } g_2 = -0.2 + 0.5L_2 + 0.4A_1$; $\text{logit } P(C_2=0) = 2.5 - 0.3L_2$;
$L_3 \sim$ Bernoulli(expit$(-0.2 + 0.5W_1 + 0.6L_2 + 0.3A_1 - 0.5A_2)$);
$\text{logit } g_3 = -0.1 + 0.4L_3 + 0.4A_2$; $\text{logit } P(C_3=0) = 2.5 - 0.2L_3$;
$Y \sim$ Bernoulli(expit$(\eta)$) with $\eta$ linear in $(W_1, W_2, L_2, L_3)$ inside each arm
stratum $(a_1,a_2,a_3)$: $\eta = \beta_0 + \beta_1W_1 + \beta_2W_2 + \beta_3L_2 + \beta_4L_3 +
a_3(\gamma_0+\gamma_1L_3+\gamma_2W_1-\gamma_3a_2) + a_2(\delta_0+\delta_1L_2+\delta_2W_1-\delta_3a_1)
+ a_1(\epsilon_0+\epsilon_1W_1)$. The declaration fixes the coefficients so that, by the design
test: each node's optimal rule treats 25% to 75% of the rows at risk; the optimal rule at each
node depends on the earlier arms (the optimal node-3 rule differs between at least two prefixes
on at least 20% of $(W_1,W_2,L_2,L_3)$ mass); at most 6% of the mass lies within 0.1 logit of a
node-3 tie and 5% within 0.01 of a node-1 or node-2 value tie (disclosed, not gated); and the
best static regimen is at least 0.05 below the optimum. Because $L_2$, $L_3$ and $W_2$ are
discrete, the value of any fixed triple is a sum over 16 discrete paths of an integral in $W_1$.
The truth integrator locates each rule's sign changes in $W_1$ within each discrete cell (bisection
on a 4,001-point grid, then `brentq` to $10^{-12}$) and integrates each piece by 24-point
Gauss-Legendre. The design test checks it against a direct Monte Carlo of the law at
$n = 4\times10^6$ under two fixed triples (within 4 Monte Carlo SEs) and against an exact
enumeration at a triple that does not read $W_1$.

**Learners.** Node 3 (`outcome_learner`): `LogisticRegression(C=1e6)` on
$(W_1,W_2,L_2,L_3)$, a correct model of each stratum in the Q-learning. Nodes 1 and 2
(`pseudo_learner`, declared): a cubic polynomial in every history column by least squares.
Treatment and censoring: main-terms logistic, correct at every node. The estimator's own
regressions pool the followers' strata with no treatment column, so they are approximations, as
at two nodes; coverage rests on the correct $g$ (Cor 3).

**Truth per replicate.** Each fold's Q-learning is refit with scikit-learn alone (the generic
longhand of W-K-L4); all three rule codes must equal the stored ones on every row (rule L4, a
harness failure otherwise); each fold's triple is integrated as above; the replicate's truth is the
fold-weighted sum (`truth_varies_by_replicate`). The exactness gate rebuilds the stacked
variance from the stored node steps and raises above $10^{-8}$ relative.

**Cells, all at n = 2,000 with ten folds** (the two-node study's n and folds, so the two rows
read side by side; three nodes with eight last-node strata leave about 200 training rows per
stratum per fold, which the logistic fits on four columns support):

| cell | what | target failure |
| --- | --- | --- |
| primary `three_node` | the declared fit | bias leg, coverage floor, SE sanity |
| `interval_calibration` on `three_node` | positive; SE x 0.80 control; one-bound-unit noise control | each control must fall below the SE-ratio band |
| `conservative_coverage` on `squared_w1` | `pseudo_learner` a cubic in $(W_1^2, W_2, L_2)$, $g$ correct; coverage only, floor 0.92; control SE x 0.80 wholly below 0.92 | a misspecified pseudo-outcome regression at two nodes below the last |
| `targeting_necessity` | targeted against the untargeted plug-in (mean of the stitched node-1 initial), labels `three_node` and `squared_w1` | targeting removes the plug-in's bias; the smaller displacement at least 0.5 positive-arm SDs |
| `fold_locality` | the declared fit against each fold's rules learned on its validation rows (`ValidationRowRule`), each read against its own triples' value | control bias clears the margin; displacement at least 0.5 |
| `node_dependence` (new) | the declared fit against a fit whose node-1 and node-2 rules are learned under treat-all at the later nodes (`later_rules`), each read against its own triples' truth | both arms are valid estimators of their own targets, so this is a truth-separation check, not a coverage control: the two targets must differ by at least 3 Monte Carlo SEs of their mean difference, which shows the study's law makes each earlier rule read the later learned rules |

**Sizing.** A pilot of 400 draws of `three_node` and 400 of `squared_w1` gives the SE-ratio
dispersion and seconds per fit. Each count is the smallest multiple of 400, at least 1,200, whose
predictive pass probability reaches 0.95 on the pilot (guide/studies.md, Sizing;
`test_..._design` recomputes every count from the pinned pilot readings). Calibration is expected
near the two-node study's 9,200; primary, necessity, locality and `node_dependence` at the 1,200
floor; coverage at 2,400. Controls lie wholly below the band at their count with probability above
0.999.

**Red-cell reading** (declared before the run): a red calibration row is a finite-sample red only
under guide/studies.md's three conditions; a conservative reading is not declared (no pilot places
a departure on the conservative side yet; if the pilot does, a revised declaration adds it before
the run). Every other red row is a defect suspect, diagnosed before any route.

**Comparator.** None: no maintained package fits a learned multi-node regimen by cross-validated
TMLE. The docs say "no comparator".

**Budget.** The two-node study ran about 17,600 fits in 54 minutes on 4 cores (0.74 s per fit).
A three-node fit runs 14 Q-learning regressions per fold instead of 6 and three targeting nodes,
and the truth refits the longhand; expect 2 to 2.5 s per fit with truth, so about 19,000 fits
cost 11 to 14 CPU-hours. Placement follows guide/studies.md from the cloud smoke and the local
queue's backlog; with one cloud runner on 4 cores it is about 3.5 hours wall.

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

- `docs/technical-reference/longitudinal-tmle.md`, "Learned regimens" and its refusal table
  (`:2013`): K nodes, the per-prefix Q-learning, the regression count, the sparse-branch refusal;
  the first refusal row loses "more than two nodes".
- `docs/technical-reference/scope-and-refusals.md:1019`: "For two or more longitudinal nodes".
- `docs/technical-reference/evidence.md:549`: the row covers K nodes; the oracle sentence and the
  new witnesses; "More than two nodes ... are X11 (b2)" becomes the (b2)(2) list.
- New method-evidence page `learned-regimen-ltmle-three-node.md`, validation grid rows, the
  technical-reference index row.
- User guide `longitudinal.md`, `longitudinal-plans.md`, `capabilities.md`: the node count.
- `docs/roadmap.md`: part (b2)'s row (`:861`) drops "at more than two nodes" and its
  natural-extension sentences; the summary table (`:111`) keeps "source audit for the other
  compositions of part (b2)". `docs/roadmap-delivered.md` gains "X11 part (b2), the value of
  learned rules at more than two nodes". `docs/references.md:706` if its sentence names the node
  count.
- `docs/development/example-notebooks.md:155` is unchanged (it is about `CausalStudy`).
- Every page `tests.docs_impact` lists.

## 8. Order of work

1. This plan, its Opus review, remediation until clean.
2. Implementation (3.1, 3.2) with the witnesses of section 4 and the sweep kind; implementation
   review until clean.
3. Study declaration (law module, driver, design test, declaration commit), pilot, study design
   review until clean, smoke, brief, runner thread through the coordinator.
4. Registration: G66, the method-evidence page, docs; docs review; the PR, opened once the
   study's results are committed to the branch; merge on green.

No dependency on another open row. The two-node files are shared only with X11 itself.

## 9. Open questions

1. **No cap on K.** Recommended: none; the follower check refuses sparse strata, and the record
   shows weak margins. A cap would refuse a well-posed estimand on cost alone.
2. **`node_dependence` cell.** Recommended: keep it, as a truth-separation check only, because
   it is the one cell that shows the law exercises the K-node recursion rather than three
   independent rules. The design review may drop it if the W-K4 unit witness is judged enough.
3. **n.** Recommended: 2,000, as at two nodes. If the pilot shows a last-node stratum below 150
   training rows in some fold with more than 1% probability, raise n to 3,000 before the
   declaration.
