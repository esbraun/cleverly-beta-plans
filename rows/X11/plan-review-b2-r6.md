**Verdict: implement** (fix the minor findings and nits in place; no further review is needed).

# X11 (b2)(1) plan review 6 (narrow repeat)

Plan: `rows/X11/plan-b2.md` rev 7, plans commit `7365409b`. Diff read:
`git diff 34219d6d 7365409b -- rows/X11/plan-b2.md`. Scope: section 5 only (the law's declared
outcome coefficients, $\epsilon_2$, the node-1 treatment coefficient 1.4, the exact-mean limit,
the reads-later gate restricted to the declared cell, the table of readings). Checked against
cleverly-tmle `claude/project-thread-kw0z0u` at `3fb7e279`
(`tests/studies/_learned_regimen_k3_law.py`, `tests/studies/_learned_regimen_k.py`). The working
tree carries one uncommitted line (`CRITICAL = base.CRITICAL`) that no reading here touches. Neither
tree was modified.

Counts: blocker 0, major 0, minor 3, nit 3.

## The changes, checked

- **Declared coefficients.** The plan's $\beta, \gamma, \delta, \epsilon$ equal `Y_MAIN`,
  `Y_BLIP3`, `Y_BLIP2` and `Y_BLIP1`, with the signs of $\gamma_3$ and $\delta_3$ as written
  ($-\gamma_3 = -1.5$, $-\delta_3 = -0.9$). The node-3 logit is linear in $(1, W_1, W_2, L_2, L_3)$
  in each stratum, so the node-3 learner is still a correct model. The claim about the shape holds:
  $\delta_2 = -2.5$ (falls in $W_1$), $\epsilon_1 = 2.2$, $\gamma_2 = 1.9$ (rise).
- **$\epsilon_2$.** It is needed and works as the text says. With $\epsilon_2 = 0$ and everything
  else declared, `squared_w1` reads treated shares 0.116, 0.884, 0.188 and node-1 near-tie mass
  0.067, which fails both gates. At the declared law its node-1 limit score is $-0.03$ to $-0.14$
  at $W_2 = 0$ and $+0.07$ to $+0.15$ at $W_2 = 1$, so the rule is "treat if $W_2 = 1$", with a
  margin.
- **$g_1$ at 1.4.** At 0.6 (everything else declared) `squared_w1` reads a plug-in bias of 1.44
  units, which matches "1.0 to 1.4" and fails the gate of 2. At 1.4 it reads 3.52. The range
  $g_1 \in [0.154, 0.802]$ is correct. The n rule still gives 3,200: a 1,000-replicate run here
  (seed 11) reads 0.822 at 2,400, 0.100 at 2,800 and 0.000 at 3,200, against the plan's 0.846,
  0.094 and 0.001, which is within Monte Carlo error. Cumulative positivity holds, but the text
  argues it from the wrong quantity (m2).
- **The exact-mean limit is the same limit as the Bernoulli Q-learning.** The limit is sound, but
  the text does not state the argument in full, and one sentence of it is false (m1). The
  argument:
  - *Node 3.* With soft labels, the score equation is $\sum_i x_i(\bar Q_0(x_i) - \text{expit}(x_i^\top b)) = 0$.
    It holds exactly at $b_0$ on any sample because the model is correct, and the log-likelihood
    is strictly concave, so $b_0$ is the only root. The Bernoulli MLE converges to the same $b_0$.
  - *Nodes 1 and 2.* In plug-in Q-learning (`_learned_regimen_k.q_learning`) these nodes never read
    $Y$. Their targets are the clipped predictions of the node above, taken at its rule. Bernoulli
    noise therefore enters them only through the estimated node-3 coefficients, and that error
    vanishes as n grows.
  - *The projections.* Least squares, the clip and the sign rule are continuous in those
    coefficients (away from ties, which have measure zero at the computed margins). So the
    population projections at nodes 1 and 2 are the same functionals of the law of
    $(W, L, A, C)$ in both versions. The noise from $L_2$ and $L_3$ inside the targets has
    conditional mean zero given each node's regressors, so it does not move the projection either.

  The device removes only the node-3 sampling error, and the cross-check still measures what
  remains (at nodes 1 and 2). That is what it is for.
- **Reads-later gate on the declared cell only.** This is justified. The claim the gate carries
  (section 9, item 2: the law makes each earlier rule read the later learned ones, so that the
  primary fit exercises the backward recursion) is a claim about the primary fit, and W-K4 is its
  unit witness. `squared_w1` serves `conservative_coverage` and `targeting_necessity`. Neither
  reads that property: coverage rests on the margin (0.000, 0.016, 0.025, all under 6%), and
  necessity rests on the plug-in bias (3.52). The text's reason for the restriction is a non
  sequitur, though (m3).
- **The table reproduces exactly** (see Checks).

## Findings

### Minor

**m1. "The sample enters only through its distribution of $(W, L)$" is false, and the paragraph
never states the conclusion it is building to.** Where: section 5, "Limit rules of each cell",
the sentence after the $10^{-7}$ parenthesis. The node-1 and node-2 regressions are fitted per
prefix and arm on the rows uncensored through the node. The sample's draws of $A$ and $C$ decide
which rows each regression reads, and so where the projection of a misspecified basis lands. The
same section's reason for $g_1 = 1.4$ depends on exactly that ("the arm-1 rows of the node-1
regressions lean to high $W_1$"). The paragraph also never says the computed limit *is* the
probability limit of the finite-sample Q-learning with a Bernoulli outcome. That is the statement
condition (ii) needs, and a reader has to reconstruct why the node-1 and node-2 projections do not
change. **Remediation:** replace the sentence with: "Nodes 1 and 2 regress the clipped predictions
of the node above, which never read $Y$, so the outcome's noise reaches them only through the
node-3 coefficients. The computed limit is therefore the probability limit of the Q-learning on
Bernoulli outcomes, and the sample enters only through its draws of $(W, L, A, C)$, which the
cross-check measures."

**m2. Positivity is argued from $g_1$ alone. The binding quantity at three nodes is the cumulative
product, which this change nearly halves.** Where: section 5, "Law", last sentence ("With
$g_1 \in [0.15, 0.80]$, positivity holds"). Section 2 says the product of $K$ factors binds
sooner, and LTMLE's default `g_bounds` (0.01) applies to the cumulative product.

| quantity | $g_1$ coefficient 1.4 (declared) | $g_1$ coefficient 0.6 |
| --- | --- | --- |
| minimum over all paths, treatment and censoring | 0.0161 | 0.0301 |
| minimum along the declared cell's limit rules | 0.040 | not computed |
| minimum along `squared_w1`'s limit rules | 0.020 (3.1% of the followed mass below 0.03) | not computed |

Positivity therefore holds, and no row the learned rules follow sits at the bound. The margin to
the default bound is a factor of about 1.6 over all paths and about 2 along `squared_w1`'s limit,
though. An estimated $g$ at n = 3,200 that dips below 0.01 would be truncated, which the truth
harness does not model. **Remediation:** state the cumulative reading in place of the $g_1$
range: "the cumulative probability of following any triple and staying observed is at least
0.016 (0.020 along either cell's limit rules), above the default bound 0.01". Have the design test
report the minimum along each cell's limit rules, and the pilot report the share of fits whose
estimated cumulative $g$ reaches the bound.

**m3. "`squared_w1`'s node-1 limit rule reads only $W_2$, so it cannot move with the later rules"
is a non sequitur, and the real reason for the restriction is not given.** Where: section 5, the
sentence after "That gate reads the declared cell". A rule that reads only $W_2$ can still flip
the level it treats when the later rules change, because its node-1 blips, which are $-0.03$ to
$-0.14$ and $+0.07$ to $+0.15$, are recomputed. The 0.000 is a reading, not a consequence of the
rule's form. **Remediation:** replace the sentence with: "The gate reads the declared cell, whose
rules the primary fit learns. `squared_w1` serves coverage and necessity, which rest on its margin
and its plug-in bias. Its node-1 limit rule reads only $W_2$ and does not move when the later
rules treat all (0.000), while its node-2 rule moves on 32%." Optionally, say "the declared limit
rules" in section 9, item 2.

### Nit

**n1. "To $10^{-7}$ in the coefficients at $n = 10^5$" is one seed's reading.** At $n = 10^5$
with seed 7, `MeanLogistic`'s worst coefficient error is $3.6 \times 10^{-7}$ (stratum
$(0, 1, 1)$; probabilities $1.3 \times 10^{-7}$). Other strata range from $1.4 \times 10^{-9}$ to
$1.0 \times 10^{-7}$. The error comes from the solver's stopping rule, not from the method. Write
"below $10^{-6}$", or name the seed.

**n2. "Under the agreement gate" is ambiguous.** It can be read as "within the gate". A disagreement
of 0.8% is an agreement of 99.2%, which is below the 99.5% floor, so the Bernoulli version fails
the gate. Say that directly. It would also help to say why only `squared_w1` shows the effect: the
node-3 models are the same in both cells, but `squared_w1`'s rules lead more mass to the node-3
boundary (node-3 near-tie mass 0.025, against 0.000 for the declared cell). Reproduced here:
Bernoulli against Bernoulli at $n = 400{,}000$ reads 0.0079 at node 3 for `squared_w1` and 0.0000
for the declared cell.

**n3. The coefficient history partly reads as a log, and is incomplete as a reason.** Phrases
such as "the first coefficients tried read 10% to 15%" and "at 0.6 ... reads 1.0 to 1.4 units"
are acceptable as reasons for a decision (guide/process.md, Revising a plan). At 0.6, though,
`squared_w1` also fails the node-2 near-tie gate (0.089) and the agreement gate (0.988), not only
the bias gate. Either name all three or state the reason without the trial history. Also, the
table's column `three_node` (declared) is the cell the code calls `declared`; one name would
match the code's `PSEUDO_LEARNERS` keys.

## Checks run

Scripts are in `/tmp/claude-0/-home-user/fa90fd02-10ae-540b-a09c-9e1520950fcf/scratchpad/review6/`,
run from `/home/user/cleverly-tmle` with `PYTHONPATH=src .venv/bin/python`.

**The table.** `design_readings('declared')`, `design_readings('squared_w1')` and
`optimal_readings()`, at the committed seeds:

| reading | declared | `squared_w1` |
| --- | --- | --- |
| treated | 0.4835, 0.4964, 0.4948 | 0.5, 0.5, 0.4986 |
| near-tie | 0.0138, 0.0065, 0.0 | 0.0, 0.0162, 0.0251 |
| agreement | 0.99904, 0.99985, 1.0 | 1.0, 1.0, 1.0 |
| value | 0.8773 | 0.6776 |
| bias units | $-0.188$ | 3.520 |
| reads-later | 0.156 (0.120) | 0.316 (0.000) |

The optimal readings are value 0.8780, static gap 0.2481, `prefix_a1` 0.128 and `prefix_a2`
0.126. Every entry of the plan's table and sentence matches after rounding. Each cell took about
16 s.

**Other checks:**

- `meanlogit.py`: `MeanLogistic` on an $n = 10^5$ draw (seed 7), per stratum, against the law's
  coefficients ($\eta$ at zero covariates and its unit differences); n1.
- `variants.py squared`: the limit node-1 and node-2 scores of `squared_w1`, and the declared and
  optimal node-1 scores, on a $W_1$ grid. `squared_w1`'s node 2 treats exactly when $a_1 = 0$,
  which is why its node-2 treated share is 0.5.
- `variants.py g06` and `variants.py eps0`: `design_readings('squared_w1')` with $g_1$'s $W_1$
  coefficient at 0.6, and with $\epsilon_2 = 0$ (see the checks of each change above).
- `sparse_stratum_probability(n, 1000, 11)` at n = 2,400, 2,800 and 3,200.
- `positivity.py`: the minimum of the cumulative treatment and censoring probability over all
  eight paths and cells on a 2,001-point $W_1$ grid, at 1.4 and 0.6, and along each cell's limit
  rules on 100,000 followed histories (m2).
- `bernoulli.py 400000`: both limit samples refit with the Bernoulli outcome and the declared
  `outcome_learner`, disagreement by node on the evaluation histories. Bernoulli against Bernoulli
  reads 0, 0, 0.0079 for `squared_w1` and 0.0031, 0.0011, 0 for the declared cell. Bernoulli
  against the exact-mean limit reads 0, 0, 0.0068 and 0.0014, 0.0011, 0. The $10^6$ reading was
  not rerun.
- Read: plan section 5 at rev 7, section 2 ("What the count does change"), W-K4, section 9 item 2;
  `_learned_regimen_k3_law.py` (`limit_learning`, `MeanLogistic`, `design_readings`,
  `optimal_readings`, `sparse_stratum_probability`, the law constants); `_learned_regimen_k.py`
  (`q_learning`); `DEFAULT_LTMLE_G_BOUNDS` use in `estimator.py`.

## Remediation

Plan rev 8. The review has no blocker or major finding, so the loop ends with these fixes (guide/process.md).

| finding | outcome | section | note |
| --- | --- | --- | --- |
| m1 | adopted | 5, limit rules | states that the limit is the Bernoulli Q-learning's probability limit, gives the node-3 and node-1/2 argument, and replaces the false sentence: the sample enters through its draws of (W, L, A, C) |
| m2 | adopted | 5, law | cumulative positivity readings (0.016 over all paths, 0.040 and 0.020 along the limits) replace the g1-range sentence; the design test pins them, and a 100-fit check at the declared n counts fits whose estimated product reaches the bound, for the design review |
| m3 | adopted | 5, limit rules | the restriction is justified by what the gate checks (a property of the primary fit, W-K4) and what `squared_w1` serves; its 0.0% is stated as a reading |
| n1 | adopted | 5, limit rules | "below 10^-6" |
| n2 | adopted | 5, limit rules | 99.2% and 99.4% against the 99.5% gate, and why only `squared_w1` shows it |
| n3 | adopted | 5, law and table | the trial-log phrasing is replaced, the other gates 0.6 fails are named, and the table names the learner key `declared` |
