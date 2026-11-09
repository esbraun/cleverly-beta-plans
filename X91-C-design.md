# X91 part C: simulated common-cause replay on censored and survival fits

Rev 1, 2026-11-09. Cloud thread 9h4v0k. Plan: `X91-plan.md` section 6 (the six points the note
must settle). Code read at cleverly-tmle `f3c97b8c` (main after #585).

## 1. What ships and what is refused

`sensitivity/_simulated_confounding_longitudinal.py` (X82 part F) draws one standard-normal
latent $U_i$ per unit (`_draw_latent`, level `"row"`), shared by every treatment node and the
outcome. A binary node flips on $U_i \ge \Phi^{-1}(1-s_t)$, a dose adds $s_t U_i$, a held design
repeats node 1, and the end-of-study outcome takes the point law (flip for binomial, shift for
Gaussian, the two bounded laws). Each cell refits the stored estimator on the replayed panel.
The zero cell is the original estimate, not a refit.

`LONGITUDINAL_RULES` refuses, in order: `eliminated`, `outcome_kind` (survival, competing,
repeated), `censoring`, `later_covariates`, `node_law`, `cluster`, `known_later_node`. F13 in
`docs/roadmap.md` names the missing arguments. Part C removes the `censoring` refusal for every
outcome kind it covers, and the `outcome_kind` refusal for survival and competing panels.

## 2. Scope

| case | part C | why |
| --- | --- | --- |
| end-of-study outcome, censored | covered | the censoring replay in section 4 is the same as for a survival panel |
| survival, held treatment (`treatment_held`) | covered | the main target |
| competing risks, held treatment | covered | section 5 |
| eliminated competing causes (part A) | covered | the replay acts on the observed competing panel, and the refit applies elimination to the replayed panel as to any panel. The fit-wide rule `eliminated` goes |
| survival or competing panel with treatment nodes after node 1 (not held) | refused, F13 kept | a unit kept at risk past its observed follow-up needs a treatment at later nodes, and that needs a fitted treatment mechanism given a history the unit never had. The refusal names the missing piece |
| repeated outcome | refused, F13 kept | F13 keeps it (plan section 6). A recurrent event is not absorbing, so the coupling of section 3 has no single exit time |
| time-varying covariate after node 1 | refused, unchanged | the existing argument. A unit kept at risk would also need the covariate generated beyond its follow-up |
| clustered panel, later declared mechanism, IPSI, mixed or multi-level node | refused, unchanged | outside X91 |

A survival panel built by `TimeToEvent` is held, so the held restriction covers the panels
users build through the study API. An end-of-study censored panel may have several treatment
nodes. There the replay changes only the censoring and the outcome, and every unit's follow-up
ends where it ended (section 4.3), so no treatment is needed beyond the observed one.

## 3. The latent and the coupling uniforms

The shipped $U_i$ stays: one standard normal per unit, from the same seed stream
(`_latent_child_seed`). The treatment law at each node is unchanged.

Part C adds coupling uniforms. For unit $i$ and node $k$ there is $V^{E}_{ik}$ (event) and
$V^{C}_{ik}$ (censoring), plus $V^{J}_{ik}$ (cause) on a competing panel. They come from a new
tagged child stream of the root seed, distinct from the latent stream and from every refutation
stream (tag 3, after the two used by `validation.refute`). They are independent of $U$ and of
each other.

**Conditional draw.** Let $p$ be a fitted probability of an indicator $B$ at a person-node, and
$b$ its observed value. Then
$V \mid (b, p) \sim \mathrm{Uniform}(0, p)$ when $b = 1$, and $\mathrm{Uniform}(p, 1)$ when
$b = 0$. Concretely $V = p\,R$ or $V = p + (1 - p)R$, with $R \sim \mathrm{Uniform}(0,1)$ from
the coupling stream. This gives $\mathbf 1\{V < p\} = b$ exactly. Where there is no observed
value (a person-node beyond observed follow-up), $V = R$, a plain uniform.

The replayed indicator is $B' = \mathbf 1\{V < p'\}$, where $p'$ is the perturbed probability.
At zero strength $p' = p$ and $B' = b$ wherever $b$ was observed. That is the identity of
section 6.

**Why the coupling is right in law when $p$ is right.** If $B \mid H \sim \mathrm{Bernoulli}(p(H))$
and $V$ is drawn as above, then $V \mid H$ is $\mathrm{Uniform}(0,1)$, independent of $U$. So
$B' \mid (H, U)$ is $\mathrm{Bernoulli}(p'(H, U))$ exactly. When $p$ is only a fitted value, the
marginal of $V$ is off by the fitting error, and $B'$ is off by the same amount at the rows where
$B' \neq b$ is possible. At zero strength there are no such rows.

## 4. The replay of one unit

### 4.1 Order within a node

The order follows the panel (`hazard.event_indicators`). Censoring at node $k$ comes first: a
unit is at risk at $k$ when it is uncensored through $k$ and event-free through $k-1$. The event
at $k$ comes second.

### 4.2 The fitted conditionals

The replay fits two pooled logistic regressions once, on the observed panel, before any cell:

- the event model $\hat h(k, W, A)$, the probability of an event (any cause) among at-risk
  person-nodes, with the standardized baseline block, the treatment (node 1 when held, else the
  node-$k$ treatment), and node indicators;
- the censoring model $\hat c(k, W, A)$, the probability of censoring at node $k$ among units
  uncensored through $k-1$ and event-free through $k-1$, on the same design.

A competing panel adds the fitted cause shares $\hat\pi_j(k, W, A)$, a multinomial logistic of
the cause among event person-nodes.

These are the replay's own models, not the estimator's nuisances. The replay must evaluate them
at histories the estimator never fitted (perturbed treatment, follow-up past the observed end).
Their misspecification enters only where section 3 says. The result records the model formulas,
and `SimulatedConfoundingResult` gains a field naming them.

Why not the estimator's fitted hazards: they are out-of-fold on cross-fitted fits, differ by
estimator (SDR, IPW and g-formula carry different nuisances), and are not stored at every
history the replay needs.

### 4.3 The steps

The node-1 treatment is perturbed first (the shipped law). Call the perturbed node $A'$. Then,
for $k = 1, \dots, K$, among units still in the replay (uncensored and event-free):

1. **Censoring.** $C'_{k} = \mathbf 1\{V^C_{ik} < \hat c(k, W, A')\}$. The uniform
   $V^C_{ik}$ is conditioned on the observed censoring indicator under $\hat c(k, W, A)$, the
   observed history, where that indicator was observed. Otherwise it is a plain uniform.
2. **Event.** For a unit uncensored at $k$:
   $E'_k = \mathbf 1\{V^E_{ik} < \operatorname{expit}(\operatorname{logit}\hat h(k, W, A) + \gamma U_i)\}$.
   The uniform $V^E_{ik}$ is conditioned on the observed event indicator under
   $\hat h(k, W, A)$ where observed, and otherwise is plain.

The event model is evaluated at the observed treatment $A$, not at $A'$. This is the shipped
semantics carried over: the point surface keeps the observed outcome of a flipped unit, so the
outcome reaches $U$ only through the outcome strength, and the flip makes $A'$ depend on $U$.
That is the simulated common cause.

The censoring model is evaluated at $A'$. Censoring is not part of the simulated confounding,
and it must stay coarsening at random given the replayed past (section 6). The observed
censoring was generated under $A$, which depends on $U$ given $A'$. Keeping it would add an
informative-censoring bias that the surface would misreport as confounding. This is the F13
argument, and the step above answers it.

3. **Exit.** A unit leaves the replay at its first $C'_k = 1$ (censored) or $E'_k = 1$ (event).
   The panel is rewritten: events and cumulative cause indicators from $E'$, censoring from $C'$.
   Held treatment columns repeat $A'$ at every node the unit is in the replay, and are empty
   after exit, as the panel builder writes them.

A unit with an observed event that the lowered hazard removes stays at risk at later nodes. Those
person-nodes have no observed indicators, so they use plain uniforms and the fitted models: this
is where the replay extends follow-up. A unit with a raised hazard can exit earlier than
observed, and its later observed rows are dropped. A unit observed censored at $k$ whose
censoring the perturbed $A'$ removes is retained past $k$ with plain uniforms.

**End-of-study outcome on a censored panel.** Steps 1 and 3 apply, and there is no event step.
The outcome takes the shipped point law on the units that reach the end in the replay. A unit
whose censoring is removed has no observed outcome, so its outcome is drawn from a fitted outcome
regression $\hat Q(W, \bar A)$ at the observed treatment, through the same conditional-uniform
construction. A binomial outcome uses $\hat Q$ as $p$. A Gaussian outcome uses a residual drawn
from the observed residuals of $\hat Q$. Then the outcome strength is applied with the shipped
law.

## 5. Competing risks

The default perturbs the all-cause event: step 2 uses the all-cause $\hat h$ and $\gamma U_i$.
Then:

- an event that was observed and is kept keeps its observed cause;
- a new event (no observed event at that node) draws its cause from $\hat\pi(k, W, A)$ with
  $V^J_{ik}$.

So the cause shares given an event are unchanged in law when $\hat\pi$ is right. Only the
all-cause hazard carries $U$.

`cause="name"` instead perturbs one cause. The panel already orders causes within a node: the
part D separable engine and `fit_hazards` read a first cause, then the second among those free
of the first. The per-cause option follows that sequential factorisation. Factor $j$ is
$\hat h_j$, the cause-$j$ hazard among those at risk and free of the earlier causes at that node.
It is coupled with its own uniform, and only the named factor gets $+\gamma U_i$. That keeps every
factor a binary hazard with the section-3 coupling, and the zero-strength identity holds for each
factor. The default and the per-cause option are different laws, and the result's `outcome_law`
text names which one ran.

## 6. The reading: exact identity, CAR up to the censoring model

The plan offers two readings, because exact CAR and an exact zero-strength identity cannot both
hold: whether a row changes depends on $U$.

This note takes **reading (i)**.

- **Identity.** At zero treatment and outcome strength, every replayed indicator equals the
  observed one, so the replayed panel is the observed panel bit for bit. The anchor stays the
  original estimate, as on every shipped surface.
- **Coarsening at random.**
  - For a person-node whose censoring indicator was observed, the replayed censoring is a
    deterministic function of $V^C$ and $\hat c$.
  - When $\hat c$ is the true censoring law, $V^C \mid H$ is uniform and independent of $U$, so
    $C'_k \perp U \mid (W, A', \text{replay at risk at } k)$ holds exactly.
  - When $\hat c$ is misspecified, CAR holds up to that error, and only at person-nodes where
    $A' \neq A$ or where the unit is past its observed follow-up.
  - The result reports the share of such person-nodes per cell as `extrapolated_share`.

What the surface means under (i): at each cell, the estimate on a panel that keeps every
observed indicator the perturbation does not reach. Indicators it reaches are replaced from the
fitted conditionals, perturbed by the latent. The calibration caveat is that movement includes
the fitted-model error on the extrapolated share. A control whose censoring and event models are
correctly specified (section 9, check 4) bounds that error on a known law.

Reading (ii), a full redraw under the fitted law, would make CAR exact under the fitted law. But
it would discard the observed data at every cell, move the zero cell away from the reported
estimate, and make every surface a statement about the replay models. It is rejected.

## 7. The replayed law is a law on the support

By construction, for every unit:

- the replayed censoring and event processes are monotone (exit is absorbing);
- at most one cause occurs per node;
- the event at $k$ is defined only for units uncensored through $k$;
- treatment columns are present exactly while the unit is in the replay.

The law of the replayed panel is a mixture. It is the observed conditional at person-nodes where
the indicator was observed and the perturbation leaves $p' = p$. Elsewhere it is the fitted
conditional, perturbed. Each conditional is a probability in $(0, 1)$: the logit shift is finite,
and the fitted probabilities are clipped to $[10^{-6}, 1 - 10^{-6}]$. So the mixture is a law on
the panel's support.

A property test checks the support claims over random panels and strengths (section 9, check 2).
It also checks that the rebuilt `LongitudinalData` passes the panel validators, which already
refuse a non-monotone event or censoring history.

## 8. Calibration scale

The outcome strength $\gamma$ is a shift of the event log-odds per unit of $U$, a standard normal.
A benchmark covariate is read on the same scale. Its strength is the coefficient of the
standardized covariate in the pooled logistic regression of the all-cause event, among at-risk
person-nodes, on the standardized baseline block and node indicators. With `cause="name"`, the
cause-$j$ factor regression is used instead. So "as strong as covariate $X$" reads as "shifts the
per-node event log-odds by as much as one standard deviation of $X$".

The calibration row records `family="binomial"`, `method="pooled_logistic_hazard"` and the
role `"outcome"`. The treatment rows are unchanged (node 1 on a held design).

The grid's outcome axis on a survival or competing panel is a signed log-odds shift. The
binomial $[0, 0.5]$ flip-probability check does not apply there, and validation names the scale
in its error.

For an end-of-study outcome on a censored panel, the outcome axis and its calibration stay the
shipped ones. Censoring adds no axis.

## 9. Checks

1. **Identity** on every covered kind: censored end-of-study (binomial and Gaussian), survival,
   competing (default and `cause=`), and eliminated. The zero-strength replayed panel equals the
   observed panel array for array. Its refit reproduces the original estimate with the frozen
   seeds, as the shipped identity test does.
2. **Support.** Hypothesis-style draws of small panels and strengths, including negative
   $\gamma$. The replayed panel is monotone and has one cause per node, and
   `LongitudinalData` accepts it.
3. **Coupling law.** On a discrete law with the true $h$ and $c$ supplied as the fitted models,
   enumerate the conditional uniform exactly. $P(E'_k = 1 \mid H, U)$ equals
   $\operatorname{expit}(\operatorname{logit} h + \gamma U)$ to $10^{-12}$, and
   $P(C'_k = 1 \mid H, A', U)$ equals $c(k, W, A')$. Deliberate-mutation control: keep the
   observed censoring indicator for flipped rows (the pre-part-C behaviour if the rule were
   lifted). Then $P(C'_k = 1 \mid H, A', U)$ depends on $U$ at a nonzero strength, and the test
   fails.
4. **Direction.** A known law where $U$ is a real omitted cause: it raises treatment and the
   hazard. The surface moves the risk difference in the known sign, and by more as $\gamma$
   grows. Also a control law with correctly specified pooled logistic $h$ and $c$, where the
   censoring CAR witness of check 3 holds empirically. The empirical check uses a regression of
   $C'$ on $U$ given the replay past, with a coefficient interval covering zero at $n$ large
   enough to detect the mutation.
5. **Calibration.** The benchmark coefficient equals a `statsmodels` pooled logistic fit on the
   same person-node table to $10^{-8}$.
6. **Refusals.** Each kept refusal still fires and names F13 (not held, repeated, later covariate).
   The `eliminated`, `outcome_kind` (survival, competing) and `censoring` rules are gone, and the
   tests that asserted them are rewritten to assert coverage.
7. **Determinism.** The same seed gives the same cells. The coupling stream is distinct from the
   latent stream and the refutation streams (the stream-tag test is extended).

There is no registered validation study. The surface is a sensitivity display with no coverage
claim, as on every shipped surface. The checks above are exact or are deliberate-mutation
controls. If the review asks for a repeated-sampling read of check 4, it goes in a study with a
distinct seed stream.

## 10. Docs that change

- `docs/technical-reference/validation-methods.md`: the stop table (`outcome_kind` and `censoring`
  rows), and a subsection on the survival replay covering sections 3 to 8.
- `docs/roadmap.md`: F13 rows narrowed to what stays refused, and X91 (c) marked shipped.
- `docs/development/hard-stop-review.md`: F13 (b).
- `docs/technical-reference/evidence.md`: the simulated-confounding row, if it names the
  refused kinds.
- The user-guide page on sensitivity, one paragraph in plain words.

## 11. Open points for review

1. Fitting the replay's own pooled logistic models, rather than reusing the estimator's
   nuisances (section 4.2).
2. Evaluating the event model at the observed $A$ and the censoring model at $A'$ (section 4.3).
3. The default all-cause perturbation with shares unchanged, and per-cause through the
   sequential factors (section 5).
4. Covering eliminated fits (section 2).
5. The fitted outcome regression for end-of-study units whose censoring is removed (section 4.3).
   The alternative is to refuse an end-of-study censored panel and cover only survival and
   competing panels.
