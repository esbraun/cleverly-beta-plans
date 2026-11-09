# X91 part C: simulated common-cause replay on survival and competing-risk fits

- Rev 2.1, 2026-11-09. Cloud thread 9h4v0k. Section 13 records where the implementation departs
  from rev 2.
- Rev 1 was reviewed by Opus medium: "ready after fixes", 4 HIGH, 7 MEDIUM, 8 LOW. Section 12
  maps each finding.
- Plan: `X91-plan.md` section 6.
- Code read at cleverly-tmle `f3c97b8c` (main after #585).

## 1. What ships and what is refused

`sensitivity/_simulated_confounding_longitudinal.py` (X82 part F) works as follows.

- **Latent.** It draws one standard-normal latent $U_i$ per unit (`_draw_latent`, level `"row"`,
  seed tag `_LATENT_SEED_TAG = 3`), shared by every treatment node and the outcome.
- **Treatment law.**
  - A binary node flips on $U_i \ge \Phi^{-1}(1-s_t)$.
  - A dose adds $s_t U_i$.
  - A held design repeats node 1.
- **Outcome law.** The end-of-study outcome takes the point law.
- **Refit.** Each cell refits the stored estimator on the replayed panel. The zero cell is the
  original estimate.

`LONGITUDINAL_RULES` refuses, in order: `eliminated`, `outcome_kind` (survival, competing,
repeated), `censoring`, `later_covariates`, `node_law`, `cluster`, `known_later_node`. F13 in
`docs/roadmap.md` names the missing arguments.

## 2. Scope

Part C covers **survival and competing-risk panels with a held treatment** (`treatment_held`),
censored or not. Everything else keeps or gains an explicit refusal.

| case | part C | rule and argument |
| --- | --- | --- |
| survival, held, censored or not | covered | the main target |
| competing risks, held, censored or not | covered | section 5 |
| survival or competing, not held | refused, F13 | `outcome_kind`: a unit kept at risk past its observed follow-up needs a treatment at later nodes, generated given a history the unit never had |
| end-of-study outcome, censored | refused, F13 (unchanged) | `censoring`: a unit whose censoring the replay removes has no outcome. Covering it needs a fitted outcome law and a draw on a bounded scale. That is a separate design and stays in F13 |
| eliminated competing causes | refused, F13 (unchanged) | `eliminated`: an eliminated cause is a coarsening factor (`data.py:2814-2816`), and `eliminating()` folds the dropped causes into `uncensored` and `retained` (`data.py:2866-2895`). A replay would have to rebuild that process at $A'$ with no latent, as censoring is rebuilt here, and the folded data has lost which dropped cause fired. F13 gains this row |
| `Separable` regimens | refused, new rule | the all-cause latent is a common cause of both events, which breaks the dismissible-component conditions the estimand rests on. The refusal names X91 |
| declared censoring mechanism (`KnownNodeMechanisms.censoring`) | refused, new rule | the replayed censoring follows the fitted $\hat c$ at $A'$, so a declared censoring factor is false on the replayed panel. The refusal names F13 |
| repeated outcome | refused, F13 (unchanged) | a repeated outcome is a per-node measurement that enters the next node as a covariate (`data.py:1809`). The later-covariate argument applies |
| time-varying covariate after node 1, cluster, later declared treatment node, IPSI, mixed or multi-level node | refused, unchanged | outside X91 |

A survival panel built by `TimeToEvent` is held, so the scope covers the panels users build
through the study API.

The rule order becomes:

1. `result_type`
2. `estimator`
3. `eliminated`
4. `outcome_kind` (repeated; or survival or competing and not held)
5. `censoring` (end-of-study only)
6. `separable`
7. `known_censoring`
8. `later_covariates`
9. `node_law`
10. `cluster`
11. `known_later_node`

## 3. The latent and the coupling uniforms

The shipped $U_i$ and the treatment law are unchanged.

**Coupling stream.** Part C adds one coupling stream, seeded by
`SeedSequence([root_seed, _COUPLING_SEED_TAG])`.

- The tag is a new hex constant, `0x43504C31` ("CPL1").
- It is distinct from the latent tag 3, from refutation tags 1 to 4 (`refute.py:849-854`), from
  `_COLLISION_TAG` and from `_SIMULATION_SEED_TAG`.
- The stale docstring at `simulated_confounding.py:1016` ("tags one and two") is corrected.

**Arrays.** From that stream, once per surface, the replay draws three full arrays,
$R^C$, $R^E$ and $R^J$, each $(n, K)$ and Uniform(0, 1). They are independent of $U$ and of each
other. Every cell reuses them (common random numbers), so differences between cells come from the
strengths and not from fresh noise.

**Conditional draw.** Let $p$ be a fitted probability of an indicator $B$ at a person-node, and
$b$ its observed value. Set $V = pR$ if $b = 1$, and $V = p + (1-p)R$ if $b = 0$. Where no value
was observed, $V = R$. The replayed indicator is $B' = \mathbf 1\{V < p'\}$.

**Exact identity in code.** Wherever $b$ was observed and the inputs of the conditional are
unchanged (outcome strength zero, and $A' = A$ for the censoring step), the code sets $B' = b$
directly. It does not compare floats. `expit(logit p)` need not equal $p$, and $pR$ can round
to $p$.

**Law.** Suppose $B \mid H \sim \mathrm{Bernoulli}(q(H))$ with true $q$ and fitted $p$. Then the
replayed indicator has

$$
P(B' = 1 \mid H, U) =
\begin{cases}
q\,p'/p & p' \le p,\\[2pt]
q + (1-q)(p'-p)/(1-p) & p' > p .
\end{cases}
$$

When $p = q$ this is $p'$ exactly, and $V \mid H$ is Uniform(0, 1) and independent of $U$. When
$p \ne q$ the error is first order in the product of the shift and the fit error. For the event
step that is about $\gamma U\,q\,(p - q)$, and it is zero at $\gamma = 0$. So:

- **Event model.** Its error enters every observed at-risk person-node at a nonzero outcome
  strength, scaled by $\gamma$.
- **Censoring model.** Its error enters where $A' \ne A$ and where follow-up is extended.
- **Shares.** The error of $\hat\pi$ enters only for new events.

## 4. The replay of one unit

### 4.1 Order within a node

The panel's order is $A_t$, then $C_t$, then the event at $t$ (`data.py:3846-3850`,
`hazard.event_indicators`). A unit is at risk at $k$ when it is uncensored through $k$ and
event-free through $k-1$. The treatment is held: one baseline node, repeated.

### 4.2 The replay models

The replay fits three models once per surface, on the observed panel, with observation weights:

- $\hat h(k, W, A)$, a pooled logistic regression of the all-cause event among at-risk
  person-nodes;
- $\hat c(k, W, A)$, a pooled logistic regression of censoring at $k$ among person-nodes
  uncensored through $k-1$ and event-free through $k-1$. It is skipped when `has_censoring` is
  false;
- on a competing panel, $\hat\pi(k, W, A)$, a multinomial logistic regression of the cause among
  event person-nodes.

**Design.** Each design is the weighted-standardized baseline block (standardized at the unit
level, as in `_calibrate`), the node-1 treatment, and node indicators.

**Settings.** The fits use L2 penalty `C=1e4`, which in effect leaves the fit unpenalized but
gives a finite fit under separation (an event-free node, for example). They use the lbfgs solver
with `max_iter=1000`, and clip fitted probabilities to $[10^{-6}, 1-10^{-6}]$. A model whose fit
raises, or whose node has no person-nodes, makes every nonzero cell a recorded failure with that
message. The surface itself is not refused.

**What is recorded.** The result gains `replay_models`: the formulas, the settings, and whether
each fit converged.

These are the replay's own models. The estimator's nuisances are out-of-fold on cross-fitted
fits, they differ by estimator, and they are not stored at the histories the replay needs.

### 4.3 The steps

First, the node-1 treatment is perturbed (the shipped law), giving $A'$. Then, for
$k = 1, \dots, K$, among units still in the replay:

1. **Censoring** (only when `has_censoring`).
   $C'_k = \mathbf 1\{V^C_{ik} < \hat c(k, W, A')\}$, where $V^C_{ik}$ is conditioned on the
   observed censoring indicator under $\hat c(k, W, A)$ where that indicator was observed. Where
   $A' = A$ and the indicator was observed, $C'_k = C_k$.
2. **Event.** For a unit uncensored at $k$,
   $E'_k = \mathbf 1\{V^E_{ik} < \operatorname{expit}(\operatorname{logit}\hat h(k, W, A) + \gamma U_i)\}$.
   Here $V^E_{ik}$ is conditioned on the observed event under $\hat h(k, W, A)$ where observed.
3. **Exit.** A unit leaves at its first $C'_k = 1$ or $E'_k = 1$.

The event model reads the observed $A$ and the censoring model reads $A'$. This is the shipped
point semantics: a flipped unit keeps the outcome process it had, so the outcome reaches $U$
only through $\gamma$. The flip is what makes $A'$ depend on $U$.

Censoring is not part of the simulated confounding, so it is regenerated given the replayed past.
The observed censoring was generated under $A$, which depends on $U$ given $A'$. Keeping it would
add informative-censoring bias that the surface would report as confounding. That is F13's
objection. On a held design $A'$ is the whole treatment history, so $\hat c(k, W, A')$ conditions
on everything the replayed past holds.

**Plan deviation.** The plan said fitted censoring is used "only beyond observed follow-up". Rev 2
also uses $\hat c$ inside observed follow-up wherever $A' \ne A$. That is forced: at those rows
the observed indicator depends on $U$ given $A'$, and only a redraw at $A'$ removes the
dependence.

### 4.4 Rebuilding the panel

`with_events` cannot extend follow-up (`data.py:2681`). On an uncensored survival panel it also
rewrites `uncensored` and adds `recoded_exit_k` names (`data.py:2697-2704`). So the replay adds a
dedicated method, `LongitudinalData.with_replayed_followup(treatment, uncensored, event,
cause_event)`. It:

- writes $A'$ at nodes 1 through the exit node, inclusive (the treatment precedes censoring);
- writes NaN after exit;
- writes `uncensored` in the observed panel's own encoding and column names, adding no recoded
  columns;
- writes the cumulative `event` and `cause_event` arrays from $E'$ and the causes;
- writes the outcome as the last event column, as the observed panel encodes it (rev 2.1; rev 2 said NaN for replay-censored units);
- runs the same validators the panel builder runs (`_read_followup`). `LongitudinalData` has no
  `__post_init__`, so the method calls them explicitly. A replayed panel that fails them is a
  package defect, and the cell records it as a failure.

## 5. Competing risks

The causes at one node are mutually exclusive. The panel has no within-node cause order:
`fit_hazards` chains the factors $\rho_j$ in code order, or in a separable fit's declared order
(`hazard.py:771-777, 840-846`), as a parameterisation.

**Default.** The all-cause event takes $+\gamma U_i$ (step 2 with the all-cause $\hat h$).

- A kept observed event keeps its cause.
- A new event draws its cause from $\hat\pi(k, W, A)$ with $R^J$, by inverse CDF in the panel's
  cause order.

When $\hat\pi$ is right, the cause shares given an event are unchanged in law.

**`cause="j"`.** The named cause's hazard is shifted, and every other cause-specific hazard is
held fixed.

- Factorise the node as the event of any cause other than $j$, with hazard
  $\lambda_{-j} = \sum_{i \ne j} \lambda_i$, then cause $j$ among those free of the others, with
  $\rho_j = \lambda_j / (1 - \lambda_{-j})$.
- Shift only $\operatorname{logit}\rho_j$ by $\gamma U_i$. Then $\lambda_i$ for $i \ne j$ is
  unchanged, and $\lambda_j' = \rho_j'(1-\lambda_{-j})$. With $j$ placed first instead,
  $\lambda_i = \rho_i(1-\lambda_j')$ would move. That is the mutation check 4 uses.
- The step for $\lambda_{-j}$ uses an unshifted coupling. Among other-cause events, the cause
  draw is the default's, restricted to $i \ne j$.

The result's `outcome_law` text names which law ran.

## 6. The reading: exact identity, CAR up to the censoring model

This note takes reading (i) of the plan.

**Identity.** At zero strength every replayed indicator equals the observed one, by the rule in
section 3, so the replayed panel is the observed panel array for array. The anchor stays the
original estimate.

**Coarsening at random.** When $\hat c$ is the true censoring law, the following holds exactly,
including for units with extended follow-up:

$$
C'_k \perp (U, A) \mid W, A', \text{replay at risk at } k .
$$

The reason is that $V^C \mid (W, A)$ is Uniform(0, 1), independent of $U$, of $R^E$ and of
earlier $V$s, so selection into the replay risk set does not move it. When $\hat c$ is
misspecified, CAR holds up to that error, at the rows section 3 names.

**What the result reports.** It reports these weighted shares per cell:

- `censoring_redrawn_share`: person-nodes with $A' \ne A$ at an observed censoring indicator;
- `extended_share`: person-nodes beyond observed follow-up;
- `new_event_share`: replayed events at nodes with no observed event.

**What the surface means.** At each cell, it is the estimate on a panel that keeps every observed
indicator the perturbation does not reach. The other indicators come from the fitted conditionals,
perturbed by the latent. Movement includes the fitted-model error at the reported rows. Check 5
shows that error is zero when the models are right. It does not bound the error when they are
wrong, and the docs say so.

**Reading (ii) rejected.** Reading (ii), a full redraw, would discard the observed data at every
cell, move the zero cell off the reported estimate, and make every surface a statement about the
replay models. It is rejected.

## 7. The replayed law is a law on the support

For every unit:

- censoring and events are monotone, and exit is absorbing;
- at most one cause occurs per node;
- an event at $k$ requires being uncensored through $k$;
- treatment is present from node 1 through exit.

The replayed law is a mixture: observed conditionals where the indicator was observed and its
inputs are unchanged, and fitted, perturbed conditionals elsewhere. Every conditional is a
probability in $[10^{-6}, 1-10^{-6}]$, so the mixture is a law on the panel's support.
`with_replayed_followup` runs the panel validators on every replayed panel.

## 8. Calibration scale

$\gamma$ is a shift of the event log-odds per unit of $U$, a standard normal, inside
$\hat h(k, W, A)$. A benchmark covariate is read on the same scale: its strength is the
coefficient of the weighted-standardized covariate in the replay's own fitted $\hat h$, which has
the same design and the same fit. So "as strong as $X$" reads as "shifts the per-node event
log-odds by as much as one standard deviation of $X$, given the other baseline covariates, the
treatment and the node". With `cause="j"`, the $\rho_j$ fit is used.

On separation or non-convergence, the strength is NaN with `SEPARATION_METHOD` or
`NONCONVERGENCE_METHOD`, as `_binary_calibration` does. The row records `family="binomial"`,
`method="replay_hazard_logistic"` and role `"outcome"`. Treatment rows are unchanged (node 1).

Survival panels resolve `family="binomial"` (`data.py:1938`), so validation branches on
`is_survival` before the shipped $[0, 0.5]$ check. There, the outcome axis is a signed log-odds
shift, and the error message names that scale.

## 9. Checks

1. **Identity**, on survival and competing panels (default and `cause=`), censored and uncensored,
   with and without observation weights. The zero-strength replayed panel equals the observed
   panel array for array. Its refit with frozen seeds equals the original estimate.
   - **Regression pin:** an uncensored end-of-study fit's surface is bit-identical to `main`.
2. **Support property test.** Random small panels and strengths, including negative $\gamma$, are
   pushed through `with_replayed_followup` and its validators. Every replayed panel is monotone,
   has one cause per node, and is accepted.
3. **Sequential exact law.** Enumerate a three-node discrete law with $W$, a binary held $A$, a
   censoring law depending on $A$, two causes, flips and nonzero $\gamma$, with the true
   $h, c, \pi$ supplied as the replay models. Integrate over $U$ by quadrature and over the $V$s
   exactly. Assert, to $10^{-10}$:
   - $P(C'_k = 1 \mid W, A', U, \text{replay at risk at } k) = c(k, W, A')$;
   - $P(E'_k = 1 \mid W, A, U, \text{at risk}) = \operatorname{expit}(\operatorname{logit} h + \gamma U)$;
   - the cause law given an event is $\pi$.
4. **Mutation controls** on the law of check 3. Each one must make an assertion of check 3 fail at
   a nonzero strength:
   - $\hat h$ evaluated at $A'$;
   - $V^C$ conditioned under $\hat c(A')$, equivalent to keeping the observed censoring;
   - plain uniforms at observed rows, where check 1 fails;
   - the cause of a new event drawn at $A'$, or from a wrong share;
   - `cause="j"` with $j$ placed first in the chain, where $\lambda_i$ for $i \ne j$ moves.
5. **Correct-model control.** Simulate from a law whose $h$ and $c$ are pooled logistic in the
   replay design. The fitted replay models are then correctly specified. The weighted regression
   of $C'_k$ on $U$ given $(W, A', k)$ among the replay risk set has a coefficient interval
   covering zero. Under the second mutation of check 4, the same regression excludes zero at the
   chosen $n$. The control's size is chosen by a one-off power run, recorded in the test.
6. **Direction.** On a law where $U$ is a real omitted cause raising treatment and hazard, the
   surface moves the risk difference in the known sign, and monotonically in $\gamma$ over the
   grid.
7. **Calibration.** The benchmark strength equals the coefficient from an in-test IRLS fit of the
   same person-node table, to $10^{-6}$ (statsmodels is not in the `dev` extra).
8. **Refusals.** Each rule in section 2 fires with its text and roadmap item:
   - not held;
   - end-of-study censored;
   - eliminated;
   - separable;
   - declared censoring;
   - repeated.

   The existing `outcome_kind` tests are rewritten for the new split.
9. **Seeds.** `test_latent_seed_is_tagged_and_aliases_no_other_child_stream` is extended. The
   coupling seed differs from the latent seed and from every child of the four refute tags. The
   same root seed gives the same cells.

There is no registered validation study. No shipped simulated-confounding surface has one, and the
surface makes no coverage claim. The checks are exact or are mutation controls.

## 10. Docs that change

- `docs/technical-reference/validation-methods.md`:
  - the stop table (`outcome_kind`, `censoring`, and the new `separable` and `known_censoring`
    rows);
  - a subsection on the survival replay: the coupling, the law formula of section 3, reading (i),
    and the calibration scale.
- `docs/roadmap.md`:
  - F13 narrowed to what stays refused, with a new row for eliminated fits;
  - X91 (c) marked shipped.
- `docs/development/hard-stop-review.md`: F13 (b).
- `docs/technical-reference/evidence.md`: the simulated-confounding row, if it names the refused
  kinds.
- The user-guide sensitivity page: one paragraph in plain words.

## 11. Open points

None blocking. The implementation review checks:

- the replay-model settings of section 4.2;
- the power run of check 5.

## 12. Rev 1 review map

| finding | resolution |
| --- | --- |
| H1 tag 3 collides with the latent | section 3: new tag `0x43504C31`, docstring fix, seed test (check 9) |
| H2 non-held censored panels inconsistent | section 2: survival and competing covered held only; end-of-study censored refused |
| H3 eliminated fits unsound | section 2: `eliminated` refusal kept, F13 row added |
| H4 declared censoring carried | section 2: new `known_censoring` rule, check 8 |
| M1 no within-node cause order | section 5: the named cause is last in its chain; mutation in check 4 |
| M2 separable fits | section 2: new `separable` rule |
| M3 rebuild unspecified | section 4.4: `with_replayed_followup`; $\hat c$ skipped without censoring; regression pin |
| M4 event-model error not confined | section 3: law formula; section 6: three shares |
| M5 calibration scale | section 8: coefficient from the replay's own $\hat h$; NaN methods; IRLS |
| M6 single-node check | checks 3 and 4: a three-node exact law and five mutations |
| M7 outcome draw underspecified | end-of-study censored refused (section 2) |
| L1 repeated rationale | section 2 |
| L2 float identity | section 3 |
| L3 weights | sections 4.2, 6 and 8, check 1 |
| L4 common random numbers | section 3 |
| L5 "bounds" overstated | section 6 |
| L6 grid validation | section 8 |
| L7 plan deviation | section 4.3 |
| L8 fit settings | section 4.2 |

## 13. Rev 2.1: implementation deviations

| item | rev 2 | as built | why |
| --- | --- | --- | --- |
| degenerate node (section 4.2) | a model with an empty node makes every nonzero cell a failure | a node whose observed rows show one class is held at that class (clipped to $[10^{-6}, 1-10^{-6}]$ on a binary model); a node with no observed rows reads the pooled fit with a zero node coefficient; the cell runs | an event-free first node is common on short follow-up, and the clip is the fitted value a separated logistic fit tends to |
| fit tolerance (section 4.2) | lbfgs, `max_iter=1000` | adds `tol=1e-8` | the default tolerance left the benchmark coefficient $6 \times 10^{-5}$ from the IRLS reference of check 7 |
| check 3 | quadrature over $U$, exact over the $V$s | an exact chain over joint states at fixed $U$, to $10^{-12}$ (`_chain`), plus the coded coupling checked against the closed-form transition on stratified uniforms | at fixed $U$ the law is a finite chain, so integrating over $U$ adds nothing the per-$U$ identity does not already pin |
| check 4 | five mutations on the exact law | the exact chain carries the kept-censoring mutation; the Monte Carlo checks carry the event-model-at-$A'$ mutation; cause-share and named-cause checks carry the cause mutations | each mutation sits where its witness has power |
| check 5 | regression of $C'_k$ on $U$, sized by a power run | true-model replay (`_True` models) with arm-split $\lvert t \rvert$ witnesses: the correct construction stays below 4, each mutation exceeds 8 | splitting by arm stops opposite flip directions from cancelling; the margins replace the power run |
| check 6 (direction) | monotone sign on a confounded law | dropped | the surface moves treatment labels in the latent tail as the shipped point and end-of-study surfaces do, so a treatment-only cell already attenuates the contrast. A probe at $n = 800$ over three seeds was not monotone in the outcome strength. No sign claim is made, and the docs make none |
| regression pin (check 1) | bit-identical end-of-study surface | the existing end-of-study hand-value tests at $10^{-10}$ to $10^{-12}$ | the end-of-study path is untouched |
| implementation review | | M1: `outcome_cause` on a one-cause competing fit is a malformed argument (ValueError). M2: named-cause witness and mutation on flipped units. M3: real-fit refusals for separable, declared censoring and repeated. L1: a model with no fitted node reads the nearest held node, not one half. L2: a failed replay fit has its own calibration method text. L3, L4: docs witness and held-node wording | review of commit `39bb6e71` |
| hard-stop source | F13 (b) | F13 (b) cites this note; new (d) row for the X91 (c) boundary | traceability |
