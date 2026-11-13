# X70 plan review 3: part (b), plan rev 3.1

Reviewer: independent plan review, 2026-11-13. Read: `plan.md` rev 3.1 (Rev 3.1 table, 1.1(b), 1.2
H6/H23/H27-H31/H2, 1.3, 2.5.1-2.5.10, 3.4, 4.4, section 5 `hazard-time-varying`, 7 item 4, 8 Q6-12),
`sources.md`, and the cited code at `x70-part-c` (tip 7c81ba6, which adds only study commits to b68143d):
`hazard.py` (`HazardInputs`, `HazardState`, `_held_cells`, `_score_parts`, `direction`,
`walk_loss`, `walk_curve`, `refuse_hazard_settings`, `refuse_hazard_design`), `data.py` (node order,
masks, `history_design`), `sequential.py` (survival recursion, clever covariate), `_score.py`
(`relative_score`, `score_scale`), and the H-ids on `x70-part-a`.

## Verdict

**Amend then implement.** The theory holds. My own checks agree with the plan on the regrouping, the
weight index, the soft identity, the node-panel score and the remainder, and the shipped
`walk_curve` runs on a soft panel as claimed. The amendments are to the test plan (4.4), one refusal
whose reason is wrong (H27 for odds tilts), one source attribution, and several smaller points. None
needs new theory.

## What I checked, and how

Scripts are in `/tmp/claude-0/-home-user/b976697b-405d-51bb-8295-65273d3dc964/scratchpad/x70b-review/`.

- `remainder.py`: an exact enumeration of a multi-node law (binary $A_k$, binary $L_k$, censoring,
  two causes, a known policy $q_k(1 \mid L_k) = 0.3 + 0.4 L_k$), with arbitrary wrong $g$, $c$,
  $\lambda$ and an arbitrary $\hat M_k$ that regresses nothing. At $T = 1, 2, 3$:
  $\hat\psi - \psi_0 + P_0 D^*(\hat P)$ equals the 2.5.9 remainder within $10^{-16}$, and the
  regrouped EIF of 2.5.2 equals the iterated-mean EIF within $3 \cdot 10^{-16}$.
- `panel.py`: a random soft node panel ($n = 300$, four sub-nodes, two slots, two causes) built as the
  2.5.4 table says, in `HazardInputs`'s weighted form. The shipped `scores` gives the regrouped EIF
  bracket $w h_k[\text{hazard term} + \text{covariate term}]$ for every horizon and cause within
  $2 \cdot 10^{-16}$. The shipped `walk_curve` converges to a relative score of $10^{-10}$ in 738 steps.
  The shipped `_held_cells` marks 6 cells full that are not full, and with those holds the score is
  wrong by 0.34 and the walk loss turns NaN.
- `mask.py`: the two direction-masking mutations of 4.4 on that panel (finding 1).

### Answers to the brief's checks

1. **Weight index.** The weight is right. In `data.py` the survival order is
   $L_k, A_k, C_k, Y_k, L_{k+1}$. $Y_k$ is observed only when $C_k = 1$, and $L_{k+1}$ only after
   $Y_k = 0$. So both terms sit inside the shipped iterated-mean term $h_k R_k (Z_k - \bar Q_k)$,
   whose $h_k$ includes $g_k c_k$ (`sequential.py:24-33`). The regrouping only splits that bracket.
   The T = 2 and T = 3 enumerations would leave a first-order term if the covariate term took the
   weight only through $k - 1$; they do not.
2. **Soft continuation.** The soft identity is correct: both sides are linear in the law of
   (time, cause), and $\kappa$ does not depend on that law. The panel's sub-node score is exactly
   $h_k(Q^*_{k+1,jt} - M_{k,jt})$ when $p$ is read from the *targeted* node-$(k+1)$ panel and mixed by
   $q_{r,k+1}$. The population minimizer of the soft loss is the hazard of $E[p \mid H_k, a]$, whose
   incidence is $M_k$. The plug-in is a substitution estimator in the ICE sense: $P_n$ of a valid
   per-unit sub-distribution $\hat Q^*_1(H_1)$. It is not a g-computation from one joint law of
   $(L, A, C, Y)$, because the targeted node hazards at $k \ge 2$ enter only through pseudo-outcomes. As
   in ICE-TMLE, that does not matter for the EIF, the remainder or coherence (minor wording,
   finding 11).
3. **One backward pass.** Node $k$'s score reads only the node-$k$ hazards, $\nu_k$, the targeted
   node $k + 1$ (through $p$), and $h_k$. Nothing later reads node $k$. After node 1,
   $P_n D^* = \sum_k(\text{node score}_k)$, because the $Q_1 - \hat\psi$ term has mean zero by
   construction. **The relative-score claim holds.** The shipped scale is $\text{mean}_i \sum_k |h|$
   (`_score_parts`), which is additive over nodes. So the summed record has
   $|\sum_k s_k| / \sum_k \sigma_k \le \max_k |s_k|/\sigma_k$ (the mediant inequality), and the summed
   scale is the shipped scale of the whole target.
4. **Remainder.** The plan's display is exact at $T = 2$ and $T = 3$ (above). It is a product, and it
   is zero if every $g_k, c_k$ is right, or if every $\lambda_k$ is right and every
   $\hat M_k = \tilde M_k$ (the true regression of its own estimated pseudo-outcome). By Cauchy-Schwarz
   it is bounded by $\sum_k \lVert \hat h_k - h_{0,k} \rVert\,\lVert \tilde Q_k - \hat Q_k \rVert$.
   With $D^*$ centred at $\hat\psi = P_n \hat Q_1$, the identity has no empirical term, so drop the
   phrase "up to the empirical term $(P_n - P_0)\hat Q_1$" (minor).
5. **`walk_curve` on fractional events.** It runs unchanged: `walk_loss` uses `xlogy` on the
   fractions, `_score_parts` and `direction` are linear in them, and `at_risk` stays boolean with
   $\rho$ carried in `inverse` and `loss_weight`, as the 2.5.4 table puts it. Only `_held_cells` breaks.
   Its rule `happened = events > 0` marks a cell full when every follower carries *some* fraction, so
   $\lambda_0 = 0$ while $1 - \sum \text{events} > 0$, which gives a $-\infty$ loss term. Followers are
   also taken by the `(n,)` observation weight rather than by the loss weight. The plan's variant
   fixes both.

## Findings

### 1. should-fix: 4.4, "Mutation: no continuation walk" can pass undetected; the mutations need a precise definition

The mutation masks sub-nodes $\ge 1$ from the **direction** only, so the walk's score still holds the
covariate term. The walk then uses the node hazard to cancel as much of the covariate score as it
can. On law-as-data with a correct mechanism, every walk that solves the full node score returns the
truth exactly ($\hat\psi - \psi_0 = -P_n D^* + R_2$, with $R_2 = 0$). Masking the direction is
therefore not a defect at all, only a different submodel. Whether it misses by $10^{-3}$ depends on
how much of the score the hazard direction spans. In `mask.py` the walk fell from 0.145 to a
relative score of $3.3 \cdot 10^{-3}$ and stalled there at 40,000 steps, and on another law it could
converge. "No hazard walk" is detected for a structural reason the plan does not state: the $t = k$
target has no continuation component, so its score stalls (0.145 in `mask.py`).

**Fix.** Define each walk mutation as the defect a coding error would make: drop the masked
sub-nodes from **both** the score and the direction, so the panel omits that term. Then the walk
solves only the remaining term, and the estimate misses by the omitted score. Keep a direction-only
mask, if at all, as a property test: the walk still drives the full node score down. State the
learners for every mutation's detection case (finding 2).

### 2. should-fix: 4.4, several mutations do not name the learners that make the mutated term nonzero

On law-as-data with a correct mechanism, any score error is visible only if the walk moves. A
cell-saturated continuation has zero covariate score for every cell-constant $\kappa$ and weight.
"Weight without its own node's retention" (since $c_k$ is a function of $(H_k, A_k)$), "hard at-risk"
and "continuation $\kappa$ without its tail" give no learners. With a saturated continuation the first
of these is invisible.

**Fix.** Name "wrong hazard and wrong continuation (both without $L_k$), correct mechanism" as the
detection case of each mutation. For the retention mutation, require dropout to depend on the
variable the wrong continuation omits ($L_k$; law (M) has it).

### 3. should-fix: 1.2 H27, the reason given for refusing an odds tilt on the (b) route is wrong

H27 refuses a known-mechanism odds tilt at *any* node of a multi-node design with $L_k$, saying the
fit "does not build the hazard and continuation predictions at each unit's tilted density, or their
held cells". On a categorical node a tilt adds no slot. Its slots are the levels, as for a known
policy. Its density $q_k(a \mid H_k)$ is the declared mechanism tilted at the observed $H_k$, which is
exactly where the backward pass evaluates every node (2.5.7). The H26 obstacle (the density at
counterfactual histories) disappears on this route for the same reason the plan gives for H15 in
2.5.9. The same holds at node 1. Part (a) already fits a tilt at node 1 (`x70-part-a` `regimen.py`,
around line 1995), and the held-design scope of 2.5.1 does not say whether a tilt at node 1 with
$L_k$ is in scope.

**Fix.** Either take known-mechanism tilts as known policies on the (b) route (held and multi-node),
which costs the `with_tilts` density at observed histories and a weight-agreement case. Or keep the
refusal with a true reason: "is not built in this release", with no mechanism claimed. Say which
applies to a tilt at node 1 on a held design. The MTP half of H27 is a fair scope cut. Its "shifted
treatment" wording is accurate only at a continuous node, since a categorical shift lands on an
existing level slot.

### 4. should-fix: 2.5.9, "or cross-fitting" is attributed to Rytgaard et al. without support in `sources.md`

"Asymptotic linearity follows from Theorem 2 of that paper under ... its Donsker condition, or
cross-fitting." `sources.md` records Theorem 2 with Conditions 1-2 (Donsker) and nothing on
cross-fitting replacing the Donsker condition.

**Fix.** Attribute the cross-fitted route to Díaz et al. (2023), Theorem 3, which
`sequential.py:51-64` already cites for the shipped construction, or mark it **[derivation]**.

### 5. should-fix: 4.4, the continuous-$L_k$ test reuses regimens that are undefined for a continuous $L_k$, and its quadrature claim fails for a threshold rule

Law (M)'s regimens include the rule "treat when $L_k = 1$" and the policy
$q(1 \mid L_k) = 0.3 + 0.4 L_k$. With Gaussian $L_k$ the rule is empty and the policy is not a
probability. A threshold rule ($L_k > 0$) makes the integrand discontinuous, so nested Gauss-Hermite
will not reach $10^{-10}$.

**Fix.** On the continuous law, use static arms and a smooth policy (for example
$\operatorname{expit}(a + b L_k)$). A threshold rule needs a split quadrature, or should be dropped.
Name the continuation learner of that test as well, since a correct mechanism alone gives
consistency.

### 6. minor: 4.4, the influence-curve mutation has no control

The mutation (curve from sub-node 0 only) is detected by the SD. It has no case where the covariate
term vanishes.

**Fix.** Add a law where $L_{k+1}$ affects no later hazard and no later treatment, so
$Q_{k+1}(H_{k+1}) = M_k$ under saturated learners. There the mutated and full curves agree within
$10^{-10}$.

### 7. minor: 4.4, the control for "observed slot at a policy node" is vacuous as worded

For a static regimen, the observed level of a non-follower differs from the regimen slot. The
control agrees only if the mutation is confined to policy nodes, and then the static run never
enters the mutated code.

**Fix.** Use a policy that is one-hot on the observed history, or accept the control as a no-touch
check and say so.

### 8. minor: 2.5.4 and 3.4, the panel rows

Three details are not specified:

- `observed` must index a slot for every row, but for a non-follower of a static arm the observed
  level is not one of the regimen's slots. Its weights are zero, so any valid index works. The plan
  should say so, and make the held-cell variant read the loss weight, as it already plans.
- `walk_curve` sets its metric from `influence` over all `n` rows, so rows that never enter node $k$
  add their plug-in variance to $\sigma$. This is harmless, since any positive diagonal leaves the
  solution unchanged, but the panel's `weights` or rows should be restricted to `at_risk(k)`, so the
  metric matches the text ("that panel's initial curve terms").
- `walk_curve`'s `initial_levels` on a node $k > 1$ panel mean nothing. 3.4 already builds the record
  separately.

### 9. minor: 2.5.8 and 3.4, $L_1$ alone versus the companion refusals

The plan narrows H2 to blocks at $k \ge 2$ and runs $L_1$ alone on the shipped engine. The shipped
refusals of `hazard_pooling="pooled"` (`pooled_hazards.py:91`), `SurvivalCTMLE`
(`collaborative.py:385`), `SurvivalDRTMLE` (`drift.py:1296`) and `Separable` (`estimator.py:4736`)
test *any* block, $L_1$ included. A fit with $L_1$ alone is then accepted on the hazard engine but
refused by its companions as "time-varying covariates", while the same data with $L_1$ declared
baseline fits.

**Fix.** Narrow those triggers to $k \ge 2$ in PR (b), or state the asymmetry in the docs. Also run
the $L_1$-alone test on a multi-node design, where part (a)'s rules read `[W]` only.

### 10. minor: 1.2, the H29 and H30 messages state an implementation choice as a necessity

H29's "no one pass solves it" is not true in principle. At each node $k$ the panels of every regimen
depend only on later nodes, so one joint walk per node over the stacked regimen panels, with (d)'s
per-unit coefficients, would solve a coefficient score. H30 could likewise apply a declared rule per
node (open question 12 says so).

**Fix.** Word both as "is not built", followed by the reason the current pass cannot do it, as H28
does.

### 11. minor: 2.5.10, "the same coherence" as Stitelman

Stitelman's plug-in comes from one joint law. (b) gives per-unit coherence: a monotone curve, causes
that sum to at most one, and survival that is one minus that sum. That is what the table claims, but
"the backward pass ... gets the same coherence" reads as more. "Discretizing changes the estimand's
adjustment set" is also arguable as written: it changes what the Q factors adjust for, unless the
discretized $L$ suffices for identification.

**Fix.** Write "the same per-unit coherence of the reported curve", and qualify the discretization
point.

### 12. minor: the study, `hazard-time-varying`

- Truths and efficiency bounds by enumeration are feasible on all four laws: law (i) has
  $8 \cdot 2 \cdot 2^4$ covariate paths, and the EIF variance enumerates the censoring and event paths
  as well.
- On law (i) the "mechanism wrong" arm changes only $c$, since $A$ is baseline, and the dropout is at
  most 0.12. The both-wrong cell's TMLE bias, $\sum_k E[(\hat h_k - h_{0,k})(\tilde Q_k - \hat Q_k)]$,
  may then fall below the margin. The design test computes it and falls back to the study's own law,
  so this is covered. Expect the fallback, and give the law an informative censoring by $L_k$.
- The correct continuation (cell means over $(W, A_k, L_k, s)$) is the true conditional future on
  both Markov laws. It stays correct relative to the targeted pseudo-outcome, because the weighted
  form keeps $h$ out of the direction, so $Q^*_{k+1}$ remains a function of $(W, A, L_{k+1})$. Good.
- The 40 core-hours look low. Law (iii) costs about $5\times$ a fit, the $n = 8{,}000$ rung about
  $4\times$, and each replicate of the reporting cell adds two iterated-mean fits. Treat the number
  as a placeholder until the smoke times it.
- Open question 9: Rytgaard et al. pool their regressions over $t$ (`sources.md` §2, App. C.2 and
  the Discussion), which supports the pooled continuation. Enter $s$ as indicators, or let the
  learner choose, because a numeric grid-time column forces a parametric continuation monotone in
  $s$ on the logit scale.

### 13. minor: 3.4 and 2.5.8, the default `pseudo_learner`

When `pseudo_learner=` is not passed, the iterated-mean path reads `outcome_learner`'s library as a
regression (`estimator.py:6926-6929`, `:8176`). Say that the continuation uses the same default.
Note that with the default library this costs one Super Learner fit per node and cause per regimen.

## Refusal ids (check 7)

H27-H31 are the next free ids. The x70-part-c docs end at H25, part (a)'s branch uses up to H26, and
nothing on `main` uses H26-H31. Each new refusal is raised before any learner, and none silently
approximates. Only the H27 tilt reason (finding 3) and the H29/H30 wording (finding 10) need changes.
Moving H6 from construction to fit is consistent with the shipped check in `refuse_hazard_settings`.

## Open question 6: build (b)?

My view: build it, as option A, but split into (b1) held designs and (b2) multi-node designs
whatever the state of (a), and decide (b2) after (b1)'s study. The theory is sound: (b) is the shipped
iterated-mean EIF regrouped, the remainder is the ICE product, and the novel parts (the soft
continuation and the node panel) reuse the shipped walk unchanged, as the scratch checks show.

What (b) buys is real but narrow: a monotone curve whose influence curve belongs to the reported
estimate, competing-risk incidences that sum to at most one, hazards bounded where the data live,
and learner fits linear in $T$. The iterated-mean fit with `isotonic=True` gives none of these with a
valid influence curve where the true curve is flat. The finite-sample gain on fine grids is
plausible from Rytgaard's pooling argument but unmeasured; the `iterated_mean_difference` cell
measures it.

(b1) covers the common case, a baseline treatment with time-varying confounding of censoring, at
about half the code and refusal surface. If (b1)'s pilot shows a negligible non-monotone share and
paired difference at realistic $n$, closing X70 there with H2 narrowed to multi-node designs (option
B for the rest) is a defensible outcome. The decision remains the person's.
