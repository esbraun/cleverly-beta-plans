# X101 PR 3 design review (rev 1)

**Verdict: amend then implement.** Counts: 0 blocker, 2 major, 10 minor, 4 nit.

The design is sound in its main lines. The per-unit conditioning table, censoring conditioned at
$A$ and inverted at $A'$, the event-first tie rule, censoring at $\tau$, the full fold-plan freeze
and the per-cause calibration rows all hold up against the code. Two things must change before
code. M1: the "exact under correct models" claim and T14d fail wherever two causes share a
Breslow atom, which is common on real data with rounded times. M2: the survival-panel defect is
wider than the plot. The PR 3 surface would ship the same false summary sentence ("the outcome
flips for a share of units") unless the summary law text is branched too.

Reviewer: adversarial statistical and code review, 2026-11-15. I read `rows/X101/pr3-design.md`
rev 1, `rows/X101/plan.md` rev 2 (sections 2, 3.5, 4 T14, 6, 7, 8), `X91-C-design.md` rev 2.1,
`rows/X101/progress.md`, and CLAUDE.md "Scientific changes" with
`docs/architecture-invariants.md` "Theory and comparators". The code is cleverly-tmle
`origin/main` `b2cc2573`, extracted with `git archive` into
`/tmp/claude-0/-home-user/246f8841-7383-5160-b5d4-ee4f1dd47e9e/scratchpad/pr3rev/src`. The
working tree was not touched. Scripts are in `.../scratchpad/pr3rev/scripts/`.

## Verified design claims

| claim (note locator) | verdict |
| --- | --- |
| `_SIMULATED` at `_continuous_survival_family.py:37-45`, raised through `refuse_continuous_survival` at `simulated_confounding.py:1891`; refused rows at `assessment.py:5091-5111` (1) | true |
| The engine moves each event unit's censoring time back by half the smallest gap (`engine.py:765-766`), so an event at $t$ is not at risk of censoring at $t$ (2) | true. No observed time lies in $(T - \text{shift}, T)$, so $\hat\Lambda_c(T - \text{shift}) = \hat\Lambda_c(T^-)$, and the event unit's interval $(0, S_c(T^-))$ in 4.3 is the event-first posterior |
| Breslow jumps sit only at the observed times of the model's own indicator (`cox.py:231-235`, `270-272`); `CoxHazard` standardizes internally (`cox.py:178-181`) | true. The baseline is on the centred standardized scale (`linear_predictor`), so the seam must read $\eta$ through `linear_predictor`, not `coef_` |
| Conditioning intervals of 4.3 for an event unit's own cause, a censored unit's causes, and the latent censoring of both | true **for disjoint atoms**: each is the exact posterior of an inverse-transform latent under event-first ties. False for other causes at a shared atom (M1) |
| Floats: a level on the jump stays inside $[\Lambda_0(T^-), \Lambda_0(T))$ with one `nextafter` guard (4.3) | true for Breslow. A Breslow jump $d/s_0$ grows as the risk set shrinks, so no jump falls below one ulp of the cumulative before it. The overflow edge is in m8 |
| Outer and inner folds stratify on the event code (`engine.py:273-279`, `739`, `779`); learners read the seed through `seed_unset` (`767-768`) (4.7) | true. The inner draw also runs on an **in-sample** fit and feeds the default treatment selection (m4) |
| A plan without the generator state fails the bit-for-bit refit on `off_grid_share` (T14a mutation) | true and not vacuous. The sweep fit has `off_grid_share` 0.5177; with 8 other generator states it reads 0.435 to 0.508 (`scripts/offgrid.py`) |
| Replayed times are observed times, so the refit's grid is a subset of the fit's and its memory prediction is at most the fit's (4.6) | true (`engine.py:720`, `745-763`); the frozen plan keeps `largest_fold` |
| `inference_value` is `log_psi` on `rr_regimen` and `psi` elsewhere (6) | true (`inference/influence.py:1543-1551`, `survival/result.py:544-556`). `rr_regimen` exists only when both risks are positive, so a cell without it is a recorded failure |
| `outcome_family` values `"survival"` / `"competing_risks"` match PR 1 (6) | true (`validation/_interpretation.py:507`) |
| Malformed arguments raise `ValueError` in the longitudinal precedent (`_simulated_confounding_longitudinal.py:411-430`, `439-455`), and `simulated_confounding_refusal` returns `None` for them (`_simulated_confounding_request.py:1162-1165`) (1, Q6) | true |
| `_frozen_seeds` freezes only under the fit's own seed (`_simulated_confounding_longitudinal.py:675-688`) | true |
| The survival-panel surface reports `outcome_family="binomial"` and the plot labels its outcome axis as a flip share (7) | true, but cited at the wrong line and wider than the plot (M2) |
| Sweep grid `_GRID` = treatment `(0, 0.22)`, outcome `(0, 0.17)` (`tests/unit/_simulated_confounding_support.py:56`), 3 refits per kind | true |

## Theory checks

**Replay law.** I checked each cell of the 4.3 table against the posterior of independent
inverse-transform latents under event-first ties.

- Own cause on the jump at $T$: exact.
- Other causes after $T$ for an event unit: exact only when no other cause has an atom at $T$
  (M1).
- Causes after $C$ for a censored unit: exact. Under event-first ties an event at $C$ would have
  been observed.
- Censoring at or after $T$ for an event unit: exact, and the atom at $T$ is correctly included.
- Censoring on the jump at $C$: exact.

Data augmentation then recovers the joint prior of the latents given $(L, A)$, which is
independent across processes. Because the flip is a deterministic involution given $U$, $A$ is a
function of $(A', U)$, so $C' \perp (T^{e\prime}, D', U, A) \mid (L, A')$ follows exactly as the
note states.

**Zero cell.** The identity holds array for array whatever the models are, once two conditions
hold. The unit-level jump $e^{\eta}\Delta\Lambda_0$ must be finite and positive at every observed
time (m8), and the censoring formula must be read as m1 says. Ties between causes do not break
the identity: the note's conditioning forces the other causes past $T$.

**Theory and comparators.** No new estimator theory is needed. Every cell refits the shipped
engine, and the surface claims no bound. The missing misspecification theory blocks only a bound,
which is not claimed. The note applies the invariant correctly, but the error sentence it does
make overreaches (m2).

**Scales.** Risks, differences and restricted means move on `estimate_difference`, and
`rr_regimen` moves on `log_ratio`. Replaying to $\tau = \max T$ covers every target time and
restricted horizon (`engine.py:709-718`). On the sweep fit $\tau = 25.2$ against a last target
of 1.0, so the refit's hazard fits read the same span of follow-up as the fit's. That is right.

## Findings

### Majors

#### M1. At a Breslow atom shared by two causes, the 4.3 conditioning is not the posterior of the stated law, so "exact under correct models" and T14d fail there

Evidence: 4.4 resolves two $T'_k$ on one atom "from $R_X$ in proportion to the shifted jumps".
Under that law, a unit observed with cause $k$ at a shared atom $u$ can also have $T_i = u$, with
the tie broken toward $k$. Yet 4.3 conditions $V_i$ on $(0, S_i(T))$, which puts all the
posterior mass strictly after $u$. So the recovered latents are not the prior given $(L, A)$, and
the data-augmentation step of section 5 fails. One atom, unit-level jumps $(h_1, h_2)$, prior
$P(T_2 = u) = 1 - e^{-h_2}$ (`scripts/tie.py`):

| $(h_1, h_2)$ | prior $P(T_2 = u)$ | recovered | relative error |
| --- | --- | --- | --- |
| (0.01, 0.02) | 0.019801 | 0.019736 | 0.33% |
| (0.05, 0.05) | 0.048771 | 0.047581 | 2.4% |
| (1, 2) | 0.8647 | 0.6825 | 21% |

Failure scenario: a cell with $\gamma U < 0$ pushes a cause-1 unit's $T'_1$ off the shared atom.
Under the stated law that unit has cause 2 at $u$ with probability $P(T_2 = u \mid \text{obs})$.
The replay gives it no event there. T14d as written ("3 atoms per cause, 2 causes") either fails
at $10^{-12}$ or is quietly built on disjoint atoms and does not witness the case. The error is
second order in the jump sizes. It is large only at late atoms with small risk sets, and shared
atoms are routine when times are recorded in days. The same table shows that Q3's "both give the
same law for the default" is false at shared atoms. The cause-1 probability at $u$ is 0.2677
under per-cause latents with proportional ties, against 0.3167 under an all-cause draw with
shares, at $(1, 2)$.

Remediation (pick one, and state which law is meant in section 5 and in the docs):

- (a) Preferred: make the posterior exact. For a unit observed with cause $k$ at $u$, let
  $\mathcal C$ be the other causes with an atom at $u$. Draw the tied set
  $S \subseteq \mathcal C$ with weight
  $\prod_{i \in S} p_i \prod_{i \in \mathcal C \setminus S}(1 - p_i) \cdot h_k / (h_k + \sum_{i \in S} h_i)$,
  where $p_i = 1 - e^{-h_i}$. That is $2^{J-1}$ terms, few for the $J$ the engine fits. Put the
  levels of $i \in S$ on their jump at $u$ and the rest after $u$. Condition $R_X$ on the
  sub-interval that assigns $k$ among $S \cup \{k\}$. At $\gamma = 0$ the tie still resolves to
  $k$, so the identity holds. Under the default law the shares are unchanged, so the same $R_X$
  keeps $k$.
- (b) Restrict the exactness claim to disjoint atoms, and say in the ledger and docs that shared
  atoms add a second-order error.

Either way, add a shared atom to T14d, with the current conditioning as its mutation, which must
fail. Also add a fit with times rounded to 0.1 to T14a (m7).

#### M2. The survival-panel defect is mis-cited and wider than the plot, and the PR 3 surface would inherit the false summary sentence

Evidence:

- The note cites `simulated_confounding.py:2154`. That line is the point surface. The
  survival-panel result is built at `_simulated_confounding_longitudinal.py:825-826`
  (`outcome_family=data.family`, which is `"binomial"`).
- I ran a 3-node survival panel (`scripts/plot_panel.py`, the test file's `_panel(800, 4)` and
  `_hazard_ltmle()`). `plotting.confounding` labels the y axis "Share of units whose outcome is
  flipped (those highest on the simulated cause)", over ticks -0.5, 0, 0.5. The summary prints
  "The outcome flips for a share of units, those highest on the simulated cause, set by the
  outcome strength". That sentence comes from `sensitivity/_summaries.py:1345-1348`, whose else
  branch reads `TEXTS["law_outcome_binomial"]` (`_summary/vocabulary.py:4208-4211`). The real
  law is a signed log-odds shift of the per-node event hazard.
- The note's description is half right. The marks for W1 (-0.087) and W2 (-0.552) are placed by
  their log-odds coefficients against log-odds grid values (`plotting/_confounding.py:878-879`),
  so their positions are numerically correct. The axis words are wrong, and so are the
  `_calibration_marks` docstring and the unit word "share of predictions changed"
  (`_confounding.py:840`, `856`).

Failure scenario for PR 3: the continuous surface has `outcome_family="survival"` or
`"competing_risks"`. `_surface_laws` (`_summaries.py:1319`) falls into the same else branch, so the shipped summary says
the outcome flips in the latent tail. That is a false statement of what the surface does
(CLAUDE.md: keep every statistical claim accurate). Section 7's code list does not name
`_summaries.py` or the vocabulary.

Remediation:

- Fix the citation.
- Add outcome-law vocabulary entries for the survival panel (per-node event log-odds shift) and
  for continuous time (cause-specific log-hazard shift, which causes move), and branch
  `_surface_laws` on them.
- Branch the plot label and the `_calibration_marks` unit word for `REPLAY_HAZARD_METHOD` rows
  and `family="hazard"` rows.
- T14i asserts the axis label **and** the summary law sentence for both surfaces.

### Minors

**m1. The censoring inversion in 4.2 reads as the kept-censoring mutation** (`pr3-design.md:125`).
4.2 defines $E^0$ on the baseline scale ($E = e^{\eta}E^0$). Read literally,
"$C' = \Lambda_{0c}^{-1}(E^0_c)$ read at $A'$" does not depend on $A'$ at all: a flipped censored
unit gets $C' = C$, which is exactly the F13 objection. T14d's mutation would catch it, but the
formula is what an implementer copies. Write it as
$C' = \Lambda_{0c}^{-1}\big(E_c\, e^{-\eta_c(A', L)}\big)$, with
$E_c = e^{\eta_c(A, L)} E^0_c$ the unit-scale level conditioned at $A$.

**m2. The misspecification sentence overreaches** (`pr3-design.md:282-287`). It says "The
event-model error enters every unit in proportion to $\gamma$" and "none at zero strength".
Failure scenario: a cell with $s > 0$ and $\gamma = 0$. A flipped censored unit whose redrawn
$C'$ falls past $C$ reveals event latents drawn from the fitted event model's posterior beyond
$C$. So event-model error enters there at $\gamma = 0$, not scaled by $\gamma$. X91-C section 3
has the same structure: its extended nodes use the fitted $\hat h$. Write it as: no error at the
zero cell. Censoring-model error enters where $A' \ne A$ and where follow-up extends.
Event-model error enters every unit in proportion to $\gamma$, plus wherever follow-up extends.
"First order in strength times fit error" is asserted by analogy and not derived. Call it a
heuristic, or drop it, since no bound depends on it.

**m3. `extended_share` contradicts itself, and the share denominators are unstated**
(`pr3-design.md:297-301`). The first sentence excludes units whose record ended in an event. The
second counts "a unit censored at $\tau$ that had an event". It also misses an event unit pushed
to a later *event*. That unit equally reads its latent censoring past $T$, which is where the
censoring model's posterior enters. Define it as the share of units with $T' > T$: exactly the
units whose replayed record reads past their observed one. State each denominator (all units,
or replayed events for `new_event_share`), and say in the docstrings that X91-C's shares are over
person-nodes.

**m4. The fold plan matters for in-sample fits too, and its description understates the
reshuffle** (`pr3-design.md:232-250`). `_stratified_folds(D[train], learner_folds, rng)` runs on
every fit (`engine.py:779`), and the default treatment selection reads those inner folds
(`engine.py:803-805`, `_fit_propensity(..., inner, seed)`). On the sweep fit, which is in-sample with
one Cox per hazard but the default treatment library, changing one event code moved the
selection's CV losses from (166.947, 166.867) to (166.543, 166.537), a near tie between the
logistic model and lasso C=1 (`scripts/offgrid.py`). So a nonzero cell can flip the selection on
pure fold noise even in-sample. A changed code also shifts every later code's permutation and all
inner draws, not only "every fold of that code". Apply the plan on in-sample fits, report
`refit_folds="original"` for them, not `"none"`, and say in section 8 that the sweep fit does
select its treatment model.

**m5. T14b's identity fails as written, and the continuous seam is underspecified**
(`pr3-design.md:437`, `78-81`, `162-166`). For $\gamma U < 0$, $T e^{-\gamma U}$ can exceed
$\tau$. The replay then gives $T' = \tau$ and $D' = 0$, so "$T' = T e^{-\gamma U}$ and $D' = D$
for every unit" fails. Assert $T' = \min(T e^{-\gamma U}, \tau)$, with $D' = D$ exactly when
$T e^{-\gamma U} \le \tau$. The seam also needs a left limit $\Lambda_0(t^-)$, which the table
reads. On a continuous baseline the jump interval is empty, so the level is $\Lambda_0(T)$
exactly. The `nextafter` guard must apply only at atoms, or it moves the zero-cell time by one
ulp.

**m6. T14e's mutations are vacuous without flips, and its event regression is unspecified**
(`pr3-design.md:440`). Both mutations act only where $A' \ne A$. Fix a nonzero treatment strength,
for example 0.3. Fit the replayed cause hazards on $(A, L, U)$ with the **observed** $A$. A fit on
$A'$ is misspecified, because the event reads $A$, and it biases $\hat\beta_U$ through the flip
tail. Fit the censoring on $(A', L, U)$. Both are conditionally correct because the flip is a
deterministic involution given $U$.

**m7. The witnesses miss three components that can be wrong** (section 8).

- Tied times. The sweep law is continuous, so neither the event-first tie nor a cause-cause tie
  ever occurs. Add to T14a a fit with times rounded to 0.1. The mutation $S_c(T)$ in place of
  $S_c(T^-)$ for an event unit's censoring fails the identity there.
- The event unit's latent-censoring conditioning has no mutation. A plain $V_c$ censors some
  event units before $T$ at the zero cell. Add it to T14a.
- Treatment-only cells. At $(s > 0, \gamma = 0)$, every non-flipped unit's $(T, D)$ is
  bit-identical, and a flipped unit's event time is unchanged unless its redrawn censoring comes
  first. This nonzero witness catches a redraw applied to every unit.

**m8. The identity's "whatever the models are" needs a numerical form and a runtime check**
(`pr3-design.md:159-166`, `254-258`). `CoxHazard.fit` builds the baseline from an unshifted
`np.exp(Zs @ beta)` (`cox.py:231`). On a monotone-likelihood boundary (`207-227`), a large
$\eta$ can overflow to inf, which gives zero jumps. A level computed as $-\log V / e^{\eta}$ then
gives NaN or $\infty$, and the zero cell no longer reproduces the data.

- Compute levels additively in hazard units: $\Lambda_0(T^-) + \delta/e^{\eta}$, with
  $\delta = -\log(1 - R(1 - e^{-h}))$ and $h = e^{\eta}\Delta\Lambda_0$, and
  $\Lambda_0(C) + (\text{positive increment})$. A float sum never falls below its first term, so
  only the jump's upper end needs the guard.
- Mark a model failed when any observed unit's $h$ is non-finite or zero.
- Before the cells, check that the general path at $(0, 0)$ returns the data, as the truncation
  curve proves its own replay first (`longitudinal/estimator.py:9756-9786`). Make a mismatch a
  package-defect failure of every cell, not a silent shift.

**m9. The grouped-versus-product-limit gap is not confined to strength** (`pr3-design.md:99-100`,
Q2). Every treatment-only cell redraws flipped units' follow-up. At late atoms with few at risk,
the gap between $1 - e^{-h}$ and $h$ is not small: 0.39 against 0.5 at $h = 0.5$. That gap
lowers late risk relative to the engine's own product-limit reading of the same fit, and the
surface reports the difference as movement. Grouped is acceptable for a descriptive surface (Q2),
but say where it bites. An option that keeps every shift a probability and matches the engine at
$\gamma = 0$ on disjoint atoms is the complementary log-log of the product-limit unit jump: use
$-\log(1 - e^{\eta}\Delta\Lambda_0)$ as the unit's increment (Prentice and Gloeckler's own
parameterization). The cost is the one-dimensional inversion: it becomes per unit, with chunked
cumulative sums, still below the fit's $(2, J, n, M)$ peak.

**m10. Cells will fail on the survival-floor `DataError`** (`engine.py:819-826`). `progress.md`
(2026-11-15) records that 5% of subset refits died on "initial survival reaches zero". A cell
with $\gamma > 0$ adds events and lowers late survival, so failures grow with $\gamma$. They are
recorded `ReplicationFailure`s, which is correct. The docs should still name the cause and the X6
PR A dependency, and T14h should confirm the sweep grid stays clear of it.

### Nits

- **n1.** Q3 and 4.4 say a common shift "keeps the cause unchanged (T14b)". That holds only for
  proportional baselines, as T14b's constant hazards are. Breslow baselines of different shapes
  can reorder $T'_k$. The law statement (shares unchanged at each time) is the right claim.
- **n2.** "Nothing is ever off grid" (`pr3-design.md:207`) has no referent: the refit builds its
  grid from its own data. Drop it.
- **n3.** T14f's mutation changes the test, not the code. Make it the code reading the raw
  covariate, on a covariate whose SD is far from 1.
- **n4.** `ObservedConfounderCalibration.family` is `Literal["binomial", "gaussian"]`, with
  docstring `{"binomial", "gaussian"}` (`simulated_confounding.py:140`, `152`). Name both in
  section 7 when adding `"hazard"`.

## Open questions: answers

1. **Folds.** The full plan: outer labels, inner labels per outer fold, and the generator state.
   Agreed, with m4: apply it on in-sample fits too. `_Initial.rng_state` is already the state
   needed, because no nuisance fit draws from `rng`.
2. **Representation.** Grouped is acceptable. State the late-atom gap (m9) and consider the
   cloglog-of-product-limit variant. Do not cap the product limit.
3. **Competing-risk construction.** Per-cause latent times, yes, but only with the exact
   tied-atom posterior (M1 (a)), or with the claim restricted (M1 (b)). The "same law" sentence
   and the "cause unchanged" sentence need correcting (M1, n1).
4. **Calibration rows.** Yes: one row per cause, cause label in `component`, `family="hazard"`.
   Under `outcome_cause=` only cause $j$'s row. Every mark carries its cause in the plot.
5. **Shares.** Redefine them, with per-family docstrings, after fixing `extended_share` and
   stating the denominators (m3).
6. **`arm_pair` and the like.** `ValueError`, as the longitudinal surface does. Record the plan
   deviation in the PR body.
7. **Survival-panel defect.** Yes, fix it in PR 3, including the summary law text and the
   correct citation (M2).
8. **Roadmap.** Agreed: PR 3 marks (b) delivered, and whichever of PR 2 and PR 3 merges last
   removes X101 and its summary row.

## Commands

1. `scripts/plot_panel.py`: survival-panel surface, plot labels and summary law sentence (M2).
2. `scripts/offgrid.py`: `off_grid_share` under other generator states, and the effect of one
   code change on the in-sample treatment selection (T14a mutation, m4).
3. `scripts/tie.py`: posterior recovery at one shared atom (M1).

Each ran as `/home/user/cleverly-tmle/.venv/bin/python -I <script> <extracted tree>`.
