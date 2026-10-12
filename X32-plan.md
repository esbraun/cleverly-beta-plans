# X32 plan: repeated-outcome curves (non-absorbing outcome at every node)

**Revision 2 (2026-10-12).** Adopts all 24 findings of `X32-plan-review.md` (Opus high; 1 BLOCKER,
5 HIGH, 10 MEDIUM, 8 LOW) and its five decisions as recommended. **Section 6 is binding and
supersedes conflicting text in sections 1 to 5.** Section 7 is the review disposition. Revision 1
is saved as `_x32_plan_rev1.md`.

**Revision 1 (2026-10-12).** Planner: cloud session hk5ncx. Code read at `cleverly-tmle` main
287a1fb (#278, RM40a). X4 read at `claude/project-thread-mn6xf7` 8b9ba86 (not merged). X19 has
no pushed branch yet; its contract is `X19-plan.md` rev 2. Line numbers are at 287a1fb and will
move; search by symbol. Items marked **[A]** are facts the implementer confirms in step A before
writing code.

## 0. Sources read first-hand for this plan

| source | copy | what was read |
| --- | --- | --- |
| Kim, Kennedy and Naimi (2021), *J Causal Inference* 9(1):302-344, DOI 10.1515/jci-2020-0031 | arXiv:1907.04004v3 through the web reader (the cloud proxy refuses arxiv.org, degruyter.com and europepmc.org to curl). **The published version was not read.** | Section 2: full data $Z = (X_1, A_1, Y_1, \ldots, X_T, A_T, Y_T)$; observed data $(X_1, A_1, R_2, R_2(Y_1, X_2, A_2), \ldots, R_{T+1}, R_{T+1} Y_T)$; monotone dropout; "$Y_t$ ... measured together with or just prior to covariates $X_{t+1}$". Assumptions A1, A2-E, A2-M, A3 (dropout positivity only). Theorem 3.1 (identification at each $t$, Equation (3)); Theorem 4.1 (uncentered EIF at $(\delta, t)$, sum over $s \le t$); Theorem 5.1 conditions 1 to 4 (condition 4 is a product of errors) and the conclusion: a Gaussian process whose covariance is $E[\tilde\varphi(\delta_1, t_1)\tilde\varphi(\delta_2, t_2)]$ |
| R `ltmle` 1.3-0 (the pinned comparator, `tests/canonical/ltmle/Dockerfile`, tarball sha256 fb31d0dd...) | `cran/ltmle` tag 1.3-0, `R/ltmle.R` and `man/ltmle.Rd`, through the web reader | `CreateInputs`: `final.Ynodes <- max(all.nodes$Y)` when not given, so `ltmle()` targets the last Y node. `FixedTimeTMLE`: the backward loop over `nodes$LY`, seeded with `data[, max(nodes$Y)]`. `MainCalcs` and `SubsetNodes`: `ltmleMSM` runs one `FixedTimeTMLE` per `final.Ynodes` entry on the nodes truncated at it, then `FitPooledMSM`. The deterministic-after-event rule applies only under `survivalOutcome = TRUE`. `survivalOutcome` "Required to be TRUE or FALSE if outcomes are binary and there are multiple Ynodes". **[A]** read `CreateLYNodes` (the collapse of consecutive L/Y nodes with no A/C node between them) and confirm the block regression conditions on the same set as cleverly's node regression |
| code at 287a1fb | clone | `longitudinal/data.py` (module docstring, `LongitudinalData` fields, `from_frame` outcome parsing, `_build`, `covariate_history`, `history_names`, `history_frame`, `RegimenMasks.at_risk/following`, `_through`, `_event_free`); `longitudinal/sequential.py` (`seed_carried`, `preflight_terminal_outcomes`, `outcome_design`, `prepare_node`, `_pseudo_outcome`, `fit_regimen` and its three other `seed_carried` call sites); `longitudinal/estimator.py` (`HORIZON_INFIX`, `_index`, `_level_head`, `_fit_key`, `LTMLE.fit`, `_run_recursion`, `_estimates`, `_horizons`, `_bands`, `_scaler`, `_provenance`, `_folds`, `bootstrap_design_kind`, `LongitudinalResult.ratio/_ratio_name/_refuse_curve_functional/curve`); `longitudinal/msm.py` (`_check_support`, the lockstep `backward_pass`); `study.py` (`LongitudinalDesign._outcome_roles`, `_check_prepared`); `validation/longitudinal.py` (the `is_survival` horizon branches); `tests/studies/canonical_ltmle_survival.py` (pairing pattern); `docs/roadmap.md` (Eligibility, Definition of done, X19, F3); `docs/development/method-benchmarking.md` (registration, red cells, adding a row); `docs/architecture-invariants.md` (longitudinal section); `docs/technical-reference/evidence.md` (longitudinal table) |
| X4 code at 8b9ba86 | `git show` | `longitudinal/sdr.py` module docstring and `SDRCell`: SDR seeds every cell with `seed_carried(data, scaler)` and composes $Z_s$ with `_pseudo_outcome`, so it inherits whatever the seed says |
| plans | `X19-plan.md` 6.11 (the X32 row text and the F3 amendment), `ROADMAP-MERGE-map.md` (X32 kept separate from X19), `PLAN-SCREEN-LINEAR-REMAINDER.md` (method), `AGENT-BRIEF.md`, `HANDOFF.md`, `TRACKER.md` | |

Kim's research code (`_x19_kim_src/`) was not needed for this part (section 1.4).

## 1. Scope, contract, definition of done

### 1.1 The row

From `X19-plan.md` 6.11 (the row text that X19's roadmap edit will add):

> `LongitudinalData` reads `outcome=[...]` only as an absorbing event. X32 adds a declaration of a
> non-absorbing outcome $Y_t$ at each node and the curve $t \mapsto E[Y_t^Q]$ over a declared set
> of horizons. Base: Kim, Kennedy and Naimi (2021) Theorems 3.1, 4.1 and 5.1 for tilts. For static
> and dynamic plans each horizon is the shipped end-of-study estimand on the panel truncated after
> node $t$, and the curve is their fixed-dimension stack. Estimators: one backward pass per horizon
> seeded at $Y_t$, with earlier $Y_s$ in the history; `IPSI`, `LTMLE` and `SDR` each fit the
> declaration or refuse it by name. Inference: a joint band over plans x horizons from the stacked
> IC. Acceptance: exact-law witnesses with an outcome that returns to zero; a mutation control that
> treats $Y_t$ as absorbing; a truth-calibrated registered study.

### 1.2 Decision Q1: split the row (default taken; a card asks the user)

`IPSI` (X19) and `SDR` (X4) are not on main. X19 has not pushed a branch; X4 waits on its
registered study. X22, then X33, X21, X31 and X26 wait on X32. So this plan splits the row:

| part | content | starts | merges |
| --- | --- | --- | --- |
| **X32a** (this plan, sections 2 to 4) | the declaration in `LongitudinalData` and `CausalStudy`; `LTMLE` in sample and cross-fitted, every regimen kind, MSM, clusters, weights, known mechanisms, held treatment; the result API; the R `ltmle` paired study; the refusal hooks that X4 and X19 must honour (1.5) | now, from main | when green, independent of X4 and X19 |
| **X32b** (a new roadmap row that X32a adds) | `SDR` and `IPSI` fit the declaration; Kim Theorem 5.1's joint process over $(\delta, t)$; their witnesses and study cells | after X4 and X19 merge | its own PR |

Alternative (the row as one PR): X32 waits for both X4 and X19 to merge, then for one study run
that covers three estimators. That keeps one PR but holds X22 and every later row for both.

### 1.3 Contract (X32a)

| item | contract |
| --- | --- |
| declaration | `outcome=[Y1, ..., YT]` with `outcome_kind="repeated"` on `LongitudinalData.from_frame`, `LTMLE.fit` and `LongitudinalDesign`. The default `outcome_kind="absorbing"` keeps today's reading of a list. One column (end of study) and a cause mapping refuse `"repeated"` (2.9) |
| node order | $W, L_1, A_1, C_1, Y_1, L_2, A_2, C_2, Y_2, \ldots, L_T, A_T, C_T, Y_T$. $Y_t$ is observed exactly when the unit is uncensored through $t$ (Kim Section 2: $Y_t$ goes with $R_{t+1}$) |
| history | $H_t = (W, L_1, Y_1, L_2, \ldots, Y_{t-1}, L_t)$ plus the plan's earlier arms. $Y_{t-1}$ precedes $L_t$ in column order. It reaches every mechanism design, every outcome design and every dynamic rule (`history_frame`) |
| parameter | for each plan $d$ and horizon $h$ in `horizons=` (default every node), $\psi_{d,h} = E[Y_h^{d}]$ with censoring prevented through $h$ |
| identification | per horizon: the shipped end-of-study identification on the panel truncated after node $h$, with $Y_h$ as the outcome and $Y_{s<h}$ as covariates of node $s + 1$ (sequential randomization and positivity of the cumulative treatment and censoring mechanism through $h$). This is Kim Theorem 3.1 at $t = h$ with the tilt replaced by the plan, and Bang and Robins (2005) / van der Laan and Gruber (2012) on the truncated panel |
| estimator | one backward recursion per (plan, horizon), seeded at the scaled $Y_h$ on the rows uncensored through $h$ and carried back with the end-of-study pseudo-outcome (no event composition). One mechanism fit serves every horizon, because node $t$'s mechanism design is the same on every truncated panel with $h \ge t$ |
| reduction identity (pinned) | for every $h$, the fit's $\psi_{d,h}$, its influence curve and its node fits equal the shipped end-of-study `LTMLE` fit on the truncated frame, bit for bit up to `rtol=1e-12` (W1, 3.2). Under cross-fitting too, because the split reads only `n`, the seed and the clusters (`LTMLE._folds`) |
| inference | per $(d, h)$: the shipped end-of-study influence curve and status (in sample, cross-fitted, clustered, few-cluster). Contrasts at one horizon by linearity. The joint band over every reported mean and contrast uses the stacked influence curves (fixed-dimension stack); `LTMLE._bands` already builds it over all estimates |
| MSM | `msm=` over $(d, h)$ cells: the shipped pooled lockstep projection with each cell seeded at its own $Y_h$. This is R `ltmleMSM` with `final.Ynodes` and `survivalOutcome = FALSE` (Petersen et al. 2014). **[A]** read Petersen et al. (2014) and confirm their data structure admits a non-absorbing $Y(t)$; if not, `msm=` with `outcome_kind="repeated"` refuses (2.9) and the MSM cells leave the study |
| bootstrap | runs as a diagnostic. `bootstrap_design_kind` returns `None` for a repeated fit, so `inferential=False`. No registered bootstrap cell licenses it |
| what it is not | not a recurrent-event or counting-process estimand; not a terminal event plus a repeated measure ("truncation by death"). A death encoded as censoring gives the estimand with death prevented, which the docs state (2.10) |

### 1.4 Natural-extension record (for `natural-extension-verdicts.md`)

| step | standard step | argument |
| --- | --- | --- |
| a horizon is the end-of-study estimand on the truncated panel | none needed: identity of the data structure | the truncated panel is a valid input to the shipped estimator; W1 pins the identity |
| earlier $Y_s$ as covariates of node $s + 1$ | none needed | they are pre-treatment for $A_{s+1}$ in time order (Kim Section 2) |
| the curve over a fixed set of horizons and plans | a fixed-dimension stack | each $\psi_{d,h}$ is asymptotically linear on the same rows; the joint law follows by Cramér–Wold with the stacked curves |
| contrasts, ratios and the MSM projection | linearity, the delta method, a stacked estimating equation | as shipped for end-of-study and survival fits |
| remainder | inherited | per horizon, the shipped end-of-study remainder (sum over nodes of products of the outcome-regression error and the mechanism error) |

No step needs a new limit theorem. Kim et al. (2021) Theorem 5.1 already treats the joint law over
$t$ for tilts, which is X32b.

### 1.5 Hooks that X4 and X19 must honour

`seed_carried` gains a **required** keyword `horizon` (2.3). Every caller that is not updated
fails with `TypeError` at import-free call time, which is fail-closed. Until X32b:

- X4 (`sdr.py`) and X19 (`IPSI`) refuse `data.is_repeated` by name before any learner, with
  the text of 2.9 R7, and pass `horizon=` to `seed_carried`.
- Whichever of X32a, X4 and X19 merges last adds the refusal. X32a sends this note to the
  coordinator for both threads when its PR opens. If X4 or X19 merges first, X32a adds the
  refusal itself when it merges `origin/main`.

### 1.6 Definition of done (X32a)

- every item of 1.3 is implemented, with each refusal of 2.9 pinned by a pre-fit test;
- the witnesses and mutations of section 3 pass and fail as declared;
- the registered study `longitudinal-repeated-outcome` (3.5) runs once, last, and its verdicts are
  read by its declared rule;
- docs, evidence rows, the validation grid, the roadmap (X32 row out, X32b row in, F3 amended) and
  the prose ledger are updated;
- the fast suite, ruff, mypy, `python -m tests.prose` and `nox -s docs` pass; CI is green.

## 2. Design

### 2.1 Container (`longitudinal/data.py`)

New fields, both in the subset rules (`_ROW_FIELDS` for the array, `_SHARED_FIELDS` for the names):

| field | type | meaning |
| --- | --- | --- |
| `repeated` | `FloatArray \| None` | `(n, T)` outcome at each node, `nan` where the unit is censored at or before that node; `None` unless `outcome_kind="repeated"` |
| `repeated_names` | `tuple[str, ...]` | the outcome column of each node |

`outcome` stays `(n,)` and holds $Y_T$, so every end-of-study reader of `outcome` (the scaler, the
MSM support check, provenance) reads a valid array. Readers that must see every node change as in
the table below.

New members:

| member | returns |
| --- | --- |
| `is_repeated` (property) | `self.repeated is not None` |
| `reports_curve` (property) | `self.is_survival or self.is_repeated`: the parameter is indexed by a horizon |
| `outcome_at(time)` | `repeated[:, time - 1]`, or `outcome` at `time == T` on an end-of-study fit; refuses on a survival fit |
| `observed_outcomes()` | the observed values of every node's outcome (each node on its own uncensored rows), for the scaler and the MSM support check |

`covariate_history(time)` and `history_names(time)` insert the column $Y_{s}$ immediately before
block $L_{s+1}$ for every $s < $ `time`. Order: `[W, L_1, Y_1, L_2, Y_2, ..., Y_{t-1}, L_t]`. On a
fit without `repeated` both are unchanged bit for bit (`tests/unit/test_sequential_design.py` and
`test_longitudinal_data.py` keep pinning it). The column passes through `nan_to_num` like every
other history column. `history_frame` inherits it, so a dynamic rule can read `Y1` at node 2.

Validation in `_build` (new branch `repeated is not None`):

- shape `(n, T)`, one column per treatment node, in treatment order (count check as for survival);
- presence: `_check_presence(Y_t, uncensored through t, ...)` at every node. A value on a row
  censored at or before $t$ refuses as later-node data does today. A missing value on a row
  uncensored through $t$ refuses with the end-of-study text, adapted to "a final censoring node
  at that time";
- family: `resolve_family` over the pooled observed values of every node. One family per fit;
- `outcome = repeated[:, -1]`.

`from_time_to_event` builds survival only; it takes no `outcome_kind`.

Defect fixed in the same function family (found while planning): `LTMLE._provenance` fingerprints
`outcome`, `treatment`, `uncensored`, `baseline`, `weights`, the time-varying blocks and the levels,
but not `event`. Two survival panels that differ only in event times share a data fingerprint.
X32a adds `event` (as float, `nan` filled), `cause_event` and `repeated` when present. Witness:
two survival panels that differ in one event time get different fingerprints; the same for two
repeated panels that differ in one $Y_1$. **[A]** check whether any committed artifact records
`data_fingerprint`; if one does, the change is result-neutral for estimates, and the record goes in
`provenance-revisions.md` only if a gated hash moves.

### 2.2 Declaration surface

| surface | change |
| --- | --- |
| `LongitudinalData.from_frame(..., outcome_kind="absorbing")` | `Literal["absorbing", "repeated"]`. `"repeated"` needs a sequence of `T` names |
| `LTMLE.fit(..., outcome_kind=...)` | passed through; a container input refuses the keyword as it refuses the other column keywords |
| `LongitudinalDesign` (`study.py`) | a new field `outcome_kind`; `_outcome_roles` returns the repeated names separately; `_check_prepared` compares `outcome_kind` and `repeated_names` against the container |

Docstrings: numpydoc `name : type`, one entry each (CLAUDE.md).

### 2.3 Recursion (`longitudinal/sequential.py`, `msm.py`)

| site | change |
| --- | --- |
| `seed_carried(data, scaler, *, horizon)` | survival: zeros (unchanged). End-of-study: `horizon` must equal `T`; the scaled outcome (unchanged). Repeated: the scaled `outcome_at(horizon)` on `uncensored_through(horizon)`, `_FILLER` elsewhere, clipped to `[0, 1]` |
| callers | `fit_regimen` (2124), `_untargeted_recursion_in_fold` (2289), `_pooled_targeting` (2608) and the MSM `backward_pass` (659) pass the cell's horizon. The MSM builds one seed per cell, `seed_carried(data, scaler, horizon=cell.horizon)` |
| `_pseudo_outcome` | unchanged: a repeated fit is not survival, so the carried value passes through |
| `preflight_terminal_outcomes` | unchanged: `masks.following(h)` is uncensored and on plan through $h$ when there is no event |
| `RegimenMasks` | unchanged: `event` is `None`, so `event_free` is all true |
| `outcome_design` | unchanged; it reads `covariate_history` |

The horizon node's regression uses `outcome_learner` (classification for a binary $Y_h$), as at
$T$ today. **[A]** confirm the learner switch keys on `time == horizon`, not on `time == T`.

### 2.4 Estimator (`longitudinal/estimator.py`)

Replace every horizon-indexing read of `is_survival` with `reports_curve`, and keep `is_survival`
where the absorbing structure matters:

| site | reads |
| --- | --- |
| `_index`, `_fit_key`, `_run_recursion` keys, `_estimates` names, `_ratio_name`, label-infix refusal in `fit` | `reports_curve` |
| `_horizons` | `reports_curve`; the refusal text for an end-of-study fit names both list declarations |
| `_level_head` | a repeated fit reports `ey_regimen` (a mean), so names read `ey_regimen[always @ t=2]` and `ate_regimen[always vs never @ t=2]` |
| `_scaler` | `observed_outcomes()` |
| `msm._check_support` | `observed_outcomes()` on a repeated fit |
| `bootstrap_design_kind` | `None` when `is_repeated` |
| `LongitudinalConfig.outcome_names` | `repeated_names` on a repeated fit |
| `_refuse_curve_functional` (`rmst`, `rmtl`), `incidence_total`, `ratio(view="survival")` | refuse on a repeated fit (2.9) |
| `curve(scale=None)` | `None` means `"risk"` on a survival fit and `"mean"` on a repeated fit. A repeated fit accepts only `"mean"`: one row per plan per horizon, with the mean and the contrast against the reference. A survival fit refuses `"mean"`. An end-of-study fit still refuses `curve()` |
| `summary()` | prints the horizons line on a repeated fit as on survival, with "outcome means at t = ..." |

`validation/longitudinal.py`: the six `is_survival` horizon branches read `reports_curve`. **[A]**
grep `is_survival` across `src/` again after merging main; every hit is classified in the progress
file as "horizon" (`reports_curve`) or "absorbing" (keep).

### 2.5 Compositions

| composition | status in X32a | why |
| --- | --- | --- |
| static, dynamic (rule may read $Y_{t-1}$), known stochastic policy, MTP plans | fit | the plan machinery reads `covariate_history`; nothing is survival-specific |
| cross-fitting | fit | per-horizon reduction of the shipped training-fold-free pooled targeting |
| clusters, few-cluster rule, weights | fit | per-horizon reduction |
| known treatment and censoring mechanisms | fit | per-horizon reduction; zero remainder per horizon |
| held treatment (one baseline decision) | fit | a point treatment with a repeated measure; identity nodes as today |
| MSM over $(d, h)$ | fit, subject to the Petersen read [A] | pooled lockstep projection, `ltmleMSM` parity |
| full-refit bootstrap | diagnostic only | no licensing cell |
| `SDR`, `IPSI` | refuse (R7) until X32b | 1.5 |
| competing causes, `from_time_to_event` | not declarable | the keyword refuses with those inputs |
| truncation replay (`longitudinal_truncation_curve`) | fit | it replays `_run_recursion`; **[A]** confirm by a test |
| sensitivity | refused as for every longitudinal fit (F16) | unchanged |

### 2.6 Linear-remainder screen

Applied by the four questions of `PLAN-SCREEN-LINEAR-REMAINDER.md`:

| question | answer |
| --- | --- |
| does any regression or mechanism fit on an estimated index? | no. Node regressions fit on the history and the plan's arms; mechanisms on the history. $Y_s$ enters as an observed covariate, not as a fitted index |
| is the cited remainder a product? | yes. Per horizon it is the shipped end-of-study remainder, a sum over nodes of (outcome-regression error) x (cumulative mechanism error). The stack adds no remainder term |
| where is the interval published? | per $(d, h)$ under the shipped end-of-study statuses; the band where those statuses supply inference |
| does a cell see the term? | not needed: no exposure. The misspecified-mechanism control (3.5 C2) is a double-robustness check, not a linear-term detector |

Verdict: **not exposed.** X32b re-applies the screen to `SDR` and `IPSI` (the X4 and X19 screens
found no exposure).

### 2.7 Diagnostics

Every per-fit diagnostic (support, leverage, truncation, learner reports) is keyed by fit, so a
repeated fit reports one block per (plan, horizon) as a survival fit does. No new diagnostic.

### 2.8 Learners

No change. The witness and the study use GLM learners (`QuasiBinomialGLM` and the known-mechanism
learner of `tests/studies/canonical_ltmle.py` for pairing; a main-terms logistic GLM for truth
cells). One flexible-learner property cell (3.5 C5) states the composition.

### 2.9 Refusals (each with a pre-fit test that pins the message)

| id | input | message (essence) |
| --- | --- | --- |
| R1 | `outcome_kind="repeated"` with one column | "a repeated outcome is one column per time point; one column is an end-of-study outcome" |
| R2 | `outcome_kind="repeated"` with a cause mapping | "competing causes are absorbing; a repeated outcome is one sequence of columns" |
| R3 | an unknown `outcome_kind` | lists the two values |
| R4 | a value of $Y_t$ on a row censored at or before $t$ | the later-node data refusal, naming $Y_t$ |
| R5 | $Y_t$ missing on a row uncensored through $t$ | "encode it as a censoring column at that node" |
| R6 | `rmst`, `rmtl`, `incidence_total`, `ratio(view="survival")`, `curve(scale="risk"/"survival")` on a repeated fit | "this fit reports the mean of a repeated outcome at each horizon, not a cumulative risk" |
| R7 | `SDR` or `IPSI` on a repeated container (added by whichever PR merges last, 1.5) | "repeated outcomes are fitted by LTMLE; SDR and IPSI support follows roadmap row X32b" |
| R8 | `msm=` on a repeated fit, only if the Petersen read fails | names what is missing |
| R9 | `horizons=` on an end-of-study fit | the existing text, naming both list declarations |

### 2.10 Docs (STE, prose ledger)

| page | change |
| --- | --- |
| `technical-reference/longitudinal-tmle.md` | new section "Repeated outcomes": node order, the truncation identity, the seed, history placement, inference, band, MSM, compositions table, what it is not (recurrent events, truncation by death; death encoded as censoring is the death-prevented estimand) |
| `user-guide/longitudinal.md` | a worked example: a three-node repeated binary outcome, two static plans, `curve()` |
| `technical-reference/evidence.md` | a row "repeated outcome means" in the longitudinal table |
| `method-evidence/longitudinal-repeated-outcome.md` and `validation-grid.md` | the study page and its row |
| `technical-reference/index.md` | the X32a row or an extension of the longitudinal end-of-study row |
| `scope-and-refusals.md`, `user-guide/capabilities.md` | R1 to R9 |
| `natural-extension-verdicts.md` | the 1.4 record |
| `references.md` | Kim et al. (2021) if X19 has not added it; Petersen et al. (2014) is cited already **[A]** |
| `architecture-invariants.md` | one paragraph: a repeated outcome is not an event; each horizon seeds its own $Y_h$; $Y_{s}$ precedes $L_{s+1}$ in every history |
| `roadmap.md` | add the X32b row (1.5); amend F3 to cite Kim et al. (2021) with a pointer to X32b; if X19's edit added the X32 row first, remove it |

## 3. Evidence

### 3.1 Exact laws (`tests/discrete_law_repeated.py`)

A discrete law with $T = 3$: $W \in \{0, 1\}$; $L_t \in \{0, 1\}$; $A_t \in \{0, 1\}$; $C_t$; $Y_t
\in \{0, 1\}$, where

- $P(Y_t = 1 \mid \cdot)$ depends on $Y_{t-1}$, $A_t$, $L_t$ and $W$, and a unit with $Y_{t-1} = 1$
  returns to $0$ with probability at least 0.3 (non-absorbing);
- $P(A_t = 1 \mid \cdot)$ depends on $Y_{t-1}$ (the outcome confounds the next treatment);
- $L_{t+1}$ depends on $Y_t$ and $A_t$; censoring depends on $Y_t$ and $L_t$.

The module enumerates every cell and returns, for each plan and horizon, the exact $E[Y_h^d]$, the
exact per-horizon EIF (by the end-of-study EIF on the truncated law), and the absorbing reading
$E[\max_{s \le h} Y_s^d]$. Design requirement (checked in a test): at $h = 2$ and $h = 3$ the
absorbing reading differs from the truth by at least 0.05, and dropping $Y_{t-1}$ from the
history moves the oracle sequential regression's value by at least 0.02. A continuous variant
replaces $Y_t$ by a bounded Gaussian with the same dependence for the continuous witnesses.

### 3.2 Fast-tier tests

| id | test | file |
| --- | --- | --- |
| W1 | **reduction**: for $h = 1, 2, 3$, two static plans and one rule plan reading $Y_1$, the repeated fit equals the end-of-study fit on the truncated frame ($Y_s$ prepended to block $L_{s+1}$): estimate, IC and node predictions at `rtol=1e-12`; in sample and at 5 folds; binary, and continuous with an explicit `q_bounds` | `tests/unit/test_repeated_outcome.py` |
| W2 | **Gateaux**: under oracle nuisances on the exact law, the fitted IC at each $(d, h)$ equals the enumerated EIF; at a large simulated $n$ with saturated learners the estimate is within 4 SE of the truth | `tests/unit/test_influence_gateaux_repeated.py` |
| W3 | **joint covariance**: the off-diagonal covariance across horizons is nonzero (absolute correlation above 0.2 on the law) and the band's critical value uses it (it equals the multiplier band built from the stacked curves, and differs from a band built from independent curves) | same |
| W4 | **history placement**: `history_names(3)` is `[W..., L1..., Y1, L2..., Y2, L3...]`; a dynamic rule reading `Y1` gets the column | `tests/unit/test_longitudinal_data.py` |
| W5 | **container**: presence rules, family resolution over pooled nodes, subset round trip of the new fields, field-coverage test of `_ROW_FIELDS`/`_SHARED_FIELDS` | same |
| W6 | **refusals** R1 to R9, pre-fit | `tests/unit/test_repeated_outcome_refusals.py` |
| W7 | **MSM**: a horizon-saturated design reproduces the per-$(d, h)$ estimates exactly; a non-saturated design matches the longhand pooled projection | `tests/unit/test_longitudinal_msm_submodel.py` (extended) |
| W8 | **end-of-study unchanged**: a repeated fit at `horizons=[T]` equals the end-of-study fit with $Y_{s<T}$ declared as time-varying covariates | `tests/unit/test_repeated_outcome.py` |
| W9 | **provenance**: the event-time and $Y_1$ fingerprint witnesses of 2.1 | `tests/unit/test_longitudinal_provenance.py` (or the existing provenance test) |
| W10 | **CausalStudy**: a design declaring `outcome_kind="repeated"` prepares, fits and refuses a container built with the other kind | `tests/unit/test_causal_study.py` |
| W11 | **bootstrap**: a repeated fit's bootstrap is `inferential=False` | `tests/unit/test_ltmle_bootstrap.py` |
| W12 | **truncation replay** on a repeated fit equals the fit at the fitted bound | `tests/unit/test_longitudinal_truncation_refit.py` |

### 3.3 Mutation controls (monkeypatch; serial; hash-verified backup of `src/cleverly/longitudinal/` first)

| id | mutation | must fail |
| --- | --- | --- |
| M1 | the seed reads $\max_{s \le h} Y_s$ (absorbing reading) | W2 (estimate off the truth by more than 4 SE; the law guarantees a 0.05 gap) and W1 |
| M2 | every horizon is seeded at $Y_T$ | W1 at $h < T$ |
| M3 | `covariate_history` omits $Y_s$ | W1 and W2 (the law's 0.02 history gap) |
| M4 | $Y_{s}$ placed after $L_{s+1}$ | W4 and W1 (column order) |
| M5 | the terminal mask uses `uncensored_through(h - 1)` | W1 and a presence witness: censored-at-$h$ rows read filler |
| M6 | the MSM seeds every cell at the last horizon | W7 |
| M7 | the band treats horizons as independent | W3 |

Each mutation's failing test is recorded in the progress file with its output line.

### 3.4 Comparator pairing (R `ltmle` 1.3-0)

Per horizon $h$, R fits `ltmle(data_h, Anodes, Cnodes, Lnodes, Ynodes = c(Y_1, ..., Y_h),
survivalOutcome = FALSE, abar, gform, Qform)` on the prefix through $Y_h$, so `final.Ynodes` is
$Y_h$ and the earlier $Y_s$ are node blocks. Known treatment and censoring mechanisms through
`gform` as numeric matrices, and quasibinomial GLM Q regressions, exactly as
`tests/studies/canonical_ltmle_survival.py` pairs. **[A]** confirm that `CreateLYNodes` collapses
$Y_s$ and $L_{s+1}$ into one block (no A or C node between them), so R's block regression
conditions on the same history as cleverly's node regression; if it does not, add an explicit
`Qform` per block that makes the conditioning sets equal, and state it in the runner. The MSM
cells pair with `ltmleMSM(..., final.Ynodes = c(Y_1, Y_2, Y_3), survivalOutcome = FALSE,
working.msm, summary.measures)`.

Runner: `tests/canonical/ltmle_repeated/run_study.R` on the existing `ltmle` image (no new image;
the runner hash is gated). Pairing gates as in `canonical-ltmle-survival`: per-replicate paired
difference, equivalence margins declared in `Margins` before the run.

### 3.5 Registered study `longitudinal-repeated-outcome`

Policy: `gated` for the paired primary cells and the positive property cells; any red cell is read
by the brief's rules (diagnose; fix a defect and re-run under a fresh declaration; a finite-sample
red with no defect goes to `reporting` with an owner, declared before the repeat).

| family | cells | law, n | R |
| --- | --- | --- | --- |
| primary (paired with R `ltmle`) | `ey_regimen` and `ate_regimen` for `always`, `never` at $h = 1, 2, 3$, in sample, known mechanisms, binary $Y_t$ | the 3.1 law's sampler at $n = 2{,}000$, censoring at every node | sized by the design test for paired equivalence (start from 1,600 as in `canonical-ltmle-survival`; recompute, never copy) |
| primary MSM (paired with `ltmleMSM`) | a logistic working model $\text{logit}\, m(d, h) = \beta_0 + \beta_1 d + \beta_2 h$ | same | same as primary |
| C1 calibration, in sample | coverage and SE ratio at every $(d, h)$, estimated mechanisms (main-terms GLM, correctly specified on the law) | same law, $n = 2{,}000$ | sized so a perfectly calibrated cell passes the SE-ratio rule with probability at least 0.90 (about 2,400; compute in the design test) |
| C2 double robustness | outcome regression misspecified (drops $Y_{t-1}$ and $L_t$ interactions), mechanism correct: bias within the declared band, coverage | same | as C1 |
| C3 cross-fitted | as C1 at 5 folds | same | as C1 |
| C4 joint band | simultaneous coverage over the 6 means and 3 contrasts | reads C1's replicates | C1's |
| C5 flexible learner | as C1 with a shallow regularized booster for Q (brief rule: no bare HGB below 10k rows) | same | as C1 |
| C6 continuous $Y_t$ | as C1 on the continuous variant | same | as C1 |
| C7 dynamic rule reading $Y_{t-1}$ | as C1 for the rule plan | same | as C1 |
| N1 negative control (must fail) | the absorbing-reading estimator (M1 as a declared study estimator) under C1's data: coverage of the true curve | same | C1's replicates |
| N2 negative control (must fail) | the history-free estimator (M3) | same | C1's replicates |

Each positive cell is paired with a control on the same instrument (N1, N2 for coverage and bias;
the SE ratio control is the plug-in SE of N1). Truths come from `tests/discrete_law_repeated.py`
by enumeration, not simulation. The design test (fast tier) computes, before the declaration
commit: the exact truths; the EIF SDs; each cell's pass probability under exact calibration at the
declared R; and the power of N1 and N2 to fail (at least 0.99).

Budget (estimate; the design test's timing probe replaces it before declaration): a fit with 2
plans x 3 horizons and GLM learners at $n = 2{,}000$ takes about 1 s; about 7 cell families x
2,400 replicates in sample plus 2,400 x 5 for the cross-fitted family gives about 8 to 12 CPU-hours
for Python, and under 1 CPU-hour for R. It runs on the local thread through the Study queue.

## 4. Ordered checklist

### Phase A: start (X32a)

- [ ] A1 `git merge origin/main`; venv; read `architecture-invariants.md` and `testing-strategy.md`.
- [ ] A2 Source reads: Petersen et al. (2014) for a non-absorbing $Y(t)$ (MSM decision, 1.3);
      Kim et al. (2021) published version if any open route works (cite arXiv v3 locators only as
      read otherwise, and say so in the references entry); R `ltmle` `CreateLYNodes`.
- [ ] A3 Confirm every [A] fact; record each in `X32-progress.md`.

### Phase B: engine

- [ ] B1 Container fields, validation, history placement, `outcome_at`, `observed_outcomes`.
- [ ] B2 `seed_carried(horizon=)` and its four callers; the MSM per-cell seed.
- [ ] B3 `reports_curve` sweep in `estimator.py` and `validation/longitudinal.py`; names; `curve`.
- [ ] B4 `LTMLE.fit` and `from_frame` keyword; `LongitudinalDesign`.
- [ ] B5 Refusals R1 to R9; provenance fix; bootstrap kind.

### Phase C: tests

- [ ] C1 `tests/discrete_law_repeated.py` and its design checks.
- [ ] C2 W1 to W12.
- [ ] C3 M1 to M7 (backup and hash first; restore and verify).

### Phase D: comparator and study

- [ ] D1 R runner `tests/canonical/ltmle_repeated/run_study.R`; Python study module; registry record;
      descriptions; design test.
- [ ] D2 Queue an R smoke on the local thread (`--replicates 20 --skip-properties`) to read the
      paired SD and per-fit times. Cloud work continues meanwhile.

### Phase E: docs and roadmap

- [ ] E1 Section 2.10 pages; prose ledger (`python -m tests.prose`, `--update`, judge findings).
- [ ] E2 `nox -s docs`.

### Phase F: review and declaration

- [ ] F1 Checks: ruff format and check over the tree, mypy, the fast suite in the background.
- [ ] F2 Opus high implementation review; remediate.
- [ ] F3 Declaration commit (budgets, margins, R, red-cell reading); push; queue the study.

### Phase G: run, publish, merge

- [ ] G1 The local thread runs the study; read verdicts by the declared rule.
- [ ] G2 Publish (page, measured values, grid row); post-run review; PR from
      `claude/project-thread-hk5ncx` with the repository's PR conventions; CI green; merge.
- [ ] G3 Coordinator note for X4 and X19 (1.5) at PR open; X32b row in TRACKER.md.

## 5. Risks and open questions, with proposed decisions

| id | question | proposed decision |
| --- | --- | --- |
| Q1 | one PR or a split | split into X32a and X32b (1.2); the user may choose one PR |
| Q2 | keyword name and form | `outcome_kind: Literal["absorbing", "repeated"]`, default `"absorbing"` |
| Q3 | where $Y_s$ sits in the history | before $L_{s+1}$ (Kim Section 2; R `ltmle` column order). W4 pins it |
| Q4 | comparator | R `ltmle` 1.3-0 per horizon and `ltmleMSM`; Kim's code stays unpinned and unused |
| Q5 | bootstrap | diagnostic only (`bootstrap_design_kind` returns `None`) |
| Q6 | `curve()` scale | `scale=None` resolves by outcome kind; `"mean"` for repeated |
| Q7 | one family across nodes | yes: pooled resolution; a node-specific family is out of scope |
| Q8 | the MSM if Petersen does not cover a non-absorbing outcome | refuse (R8) and drop the MSM cells; the `ltmleMSM` behaviour alone is not a source |
| R-1 | the band at 9 parameters under-covers in finite samples, as in `canonical-ltmle-survival` (owner `band-finite-sample`) | size C4 from the design test; a finite-sample red goes to that owner under `reporting` if the diagnosis finds no defect, declared before any repeat |
| R-2 | X19 or X4 merges first and changes `seed_carried` callers | A1 merges main; add R7 and `horizon=` to their callers |
| R-3 | positivity at $h = 3$ under `always` with censoring | the design test reports the minimum cumulative probability; the law keeps it above 0.05 |

## Orchestrator note: linear-remainder check

Section 2.6 applies the screen: not exposed. The implementer records the check in the progress
file and stops and reports if any shipped interval turns out to fit a regression on an estimated
index.

## 6. Revision 2 (binding; supersedes conflicting text above)

### 6.1 Declaration: a `Repeated` type (finding 11, D1)

- `cleverly.longitudinal.Repeated(columns)`: a frozen declaration type holding one outcome column
  per node, exported from `cleverly.longitudinal` and `cleverly`. `outcome=Repeated(["Y1", "Y2",
  "Y3"])` declares a repeated outcome on `LongitudinalData.from_frame`, `LTMLE.fit` and
  `LongitudinalTreatment` (the `study.py` class; finding 17). No `outcome_kind` keyword exists.
- The shape rule stays: a string is an end-of-study outcome, a sequence is a survival outcome, a
  mapping is competing risks, and a `Repeated` is a repeated outcome. Rewrite the rationale at
  `data.py:296-305` and `:421-423` to list four shapes.
- R1, R2 and R3 are deleted: they are unrepresentable. New refusals: `Repeated` with a column count
  other than `T` (count message as for survival); an empty or duplicated `Repeated`;
  `Repeated` passed to `from_time_to_event` (not a parameter there; nothing to add).
- `Repeated` has numpydoc with `Parameters`, and an `Examples` section only if
  `EXAMPLE_TARGETS` lists it [A].

### 6.2 The container records $Y_s$ as a covariate of node $s + 1$ (findings 7, 13, 15)

Replace 2.1's history insertion with construction:

- For $s < T$, the container builds block $s + 1$ of `time_varying` from the columns
  `[Y_s, L_{s+1}...]` **before** `check_covariates` screens the block. `time_varying_names[s]`
  then starts with `Y_s` unless the screen drops it. `covariate_history`, `history_names`,
  `history_frame` and every design are unchanged code. The reduction W1 then holds with no
  condition on the screen.
- The presence rule of block $s + 1$ already requires values exactly on the rows uncensored through
  $s$, which is the rule for $Y_s$. The presence of $Y_T$ uses the end-of-study rule.
- `repeated` (`(n, T)`, `nan` where unobserved) keeps every node's outcome whole, screened or
  not, because each $Y_h$ is the outcome of horizon $h$. `repeated_names` keeps the declared order.
- `outcome = repeated[:, -1]` stays for `n` and the end-of-study readers, but the
  permutation witness W13 (6.6) proves that no fit reads it on a repeated container.
- `LongitudinalTreatment._check_prepared` compares the declared blocks with `Y_s` prepended
  against `time_varying_names`, after the same screen [A: confirm the screen is reproducible from
  names alone; otherwise compare `repeated_names` and the declared blocks separately].
- Provenance `n_covariates` counts the $Y_s$ copies, which is what the fit adjusted for.
- Docs state the dropout semantics (finding 18): $Y_t$ and $L_{t+1}$ are observed together. A unit
  lost after $Y_t$ and before $L_{t+1}$ is coded $C_t = 0$. The column order inside the block is a
  convention; W4 pins it, and M4 is deleted.

### 6.3 Contract and base (findings 3, 12)

- The base of X32a is the shipped end-of-study LTMLE: Bang and Robins (2005) and van der Laan and
  Gruber (2012), with the locators `references.md` already holds. Each step of 1.4 is an identity
  or a standard step. Kim et al. (2021) appears in X32a only as context, labelled as the arXiv v3
  preprint; X32b cites its DOI version after a read.
- MSM over $(d, h)$ cells: shipped as a fixed-dimension stack plus a stacked estimating equation
  over the per-cell reduction. The Petersen gate, R8 and Q8 are deleted.
- Contract 1.3 "reduction identity" reads: bit for bit (`rtol=1e-12`) for binary $Y$, and for
  continuous $Y$ with declared `q_bounds`. Without `q_bounds` the pooled scaler differs from the
  truncated fit's on purpose (one scale for the whole curve). Accepted asymmetry: a support,
  positivity or known-mechanism refusal at a node after $h$ refuses the whole fit, because one
  mechanism fit spans every node; `horizons=` selects reports, not nodes.

### 6.4 Sweep sites added (findings 5, 20)

| site | change |
| --- | --- |
| `LongitudinalConfig` | new field `outcome_kind: Literal["end_of_study", "survival", "competing", "repeated"]`; `describe()` branches on it, not on `len(outcome_names)` |
| `validation/longitudinal.py:542` and `LongitudinalDiagnostics.survival` (`:172`, `:181`) | pass `reports_curve`; rename the field `horizon_indexed` |
| `curve()` (`estimator.py:1890`) | compose the level head from the outcome kind; a test asserts the `estimand` column reads `ey_regimen[...]` |
| `ratio()` odds-ratio guard (`:1223`) | stays on `is_survival`; a refusal test for `kind="or"` on a continuous repeated fit |
| `estimator.py:1219` | survival-view wording: classified "absorbing", kept |
| `_inference_status.py:293-318`, `_warn_parameter_statuses` (`estimator.py:2546`), `msm.py:677-683` | outcome-neutral wording ("hold one value, 0 or 1") |
| `tests/unit/test_cross_fitted_longitudinal_msm.py:449` | passes `horizon=` |

The [A] grep of `is_survival` and `data.outcome` stays; every hit is classified in the progress file.

### 6.5 The X4, X19 and X14 hook (findings 8, 21)

- R7 lives in `LTMLE.fit`, keyed on the estimator kind:
  `getattr(self, "_estimator", "tmle") != "tmle"` and `prepared.is_repeated` refuses before any
  learner, naming roadmap row X32b.
- New fast test `tests/unit/test_repeated_outcome_subclasses.py`: enumerate `LTMLE` and every
  subclass recursively through `__subclasses__()` (after importing `cleverly.longitudinal` and
  every module that defines one); fit a small repeated container with each; each must match W1 at
  every horizon or raise R7 before any learner. It turns red if X4 or X19 merges a subclass that
  silently fits.
- X14's hazard and isotonic paths refuse a non-survival container already (`hazard.py:1302-1308`
  on `origin/x14`); the coordinator note asks X14 to keep that refusal outcome-neutral or to name
  the repeated case.
- Coordinator note at PR open, for X4, X14 and X19: `seed_carried` takes `horizon=`; R7 and the
  subclass test apply; X19's F8 roadmap edit points to X32b and adds no X32 row (its F2 and F4
  truncation sentences stay).

### 6.6 Evidence (findings 1, 2, 4, 9, 10, 13, 14, 15, 16)

**Laws (D2).**

| law | use | specification |
| --- | --- | --- |
| `REPEATED_T2` (exact sample) | W2, M1, M3, M8, the scaler and support witnesses | $T = 2$, no $L_1$: $W, A_1, C_1, Y_1, L_2, A_2, C_2, Y_2$ (8 random nodes, quarter-grid conditionals, an integer-count sample as in `tests/discrete_law_survival.py`). $P(Y_2 = 0 \mid Y_1 = 1, \cdot) \ge 0.3$; $A_2$ and $C_2$ depend on $Y_1$; $C_t$ depends on $(W, L_t, Y_{t-1}, A_t)$ only |
| `REPEATED_T3` (sampling only) | the study and its design test | $T = 3$ with $L_t$; treatment and censoring conditionals **built as main-terms logistics** on the declared parents (finding 4), asserted in the design test; $C_t$ a function of $(H_t, A_t)$ only (finding 1); truths by enumerating counterfactual cell probabilities, with no realising sample |
| continuous variant | C6 and the scaler witness | $Y_t$ on a finite support of three values per node, fitted as `gaussian`, so truths stay enumerated |

The design test asserts, for each law: each $C_t$ table is a function of $(H_t, A_t)$; the
support size and $N$; the absorbing gap $|E[Y_h^d] - E[\max_{s\le h} Y_s^d]| \ge 0.05$ at
$h \ge 2$; and the exact limit of every mutated estimator (M1, M3, M8) differs from the truth by
a declared gap of at least 0.02.

**W2 (finding 14).** The EIF of $E[Y_h^d]$ is the complex-step Gateaux derivative of the g-formula
written on the repeated law's cell probabilities. The truth is computed separately by enumerating
counterfactuals; a test asserts the two agree. Nothing the library supplies enters the oracle.

**Tests added or changed.**

| id | test |
| --- | --- |
| W1 | parametrized over every composition of 2.5: static, rule reading $Y_1$, known stochastic policy, MTP, clusters (in sample and 5 folds), weights, held treatment, known treatment and censoring, the saturated MSM; compared arrays sliced to the first $h$ nodes (`cumulative`, `cumulative_unbounded`, `node_ratio`, `assignment`) |
| W9 | provenance: a competing-cause swap (same node, same all-cause pattern) and a $Y_1$ change each change the fingerprint; both fail on `main` before the fix (finding 10). The defect is restated: the competing cause and the repeated outcome are not fingerprinted; event times are. Add `cause_event` and `repeated` to the digest. No `provenance-revisions.md` row is needed |
| W11 | bootstrap kind is `None` on a repeated fit; lands with the container (finding 22). The conservative choice stays; the docs say the reduction could license per-horizon bootstraps and that X32a does not claim it |
| W13 | stale-reader witness: replace `outcome` on a repeated container by a permutation of itself; every estimate and curve is bit-identical (finding 15) |
| W14 | pooled scaler: a continuous fit with `q_bounds=None` where $Y_1$'s range exceeds $Y_T$'s; the mutation "scaler reads $Y_T$ only" clips and moves $\psi_{d,1}$ |
| W15 | MSM support: a logit-link MSM on a continuous repeated outcome with $Y_1$ outside $[0, 1]$ and $Y_T$ inside refuses; the mutation reading $Y_T$ only accepts it |
| W16 | `curve()` `estimand` column and the odds-ratio refusal (6.4) |

**Mutations.** M4 and M5 are deleted (M5 is an equivalent mutant: the seed mask is cosmetic, as the
end-of-study seed mask is; verified by the reviewer). Added:

| id | mutation | must fail |
| --- | --- | --- |
| M5' | the node-$h$ fit mask reads `uncensored_through(h - 1)` | W1, W2 |
| M8 | block $t$ includes $Y_t$ (off-by-one leak into the node-$t$ regression and into $g_t$, $c_t$) | W2 (declared gap), W4 |
| M9 | the scaler reads $Y_T$ only | W14 |
| M10 | the MSM support check reads $Y_T$ only | W15 |

M3 fails W1 and the saturated-learner branch of W2; its gap is the exact limit of the mutated
estimator (g-formula ignoring $Y_{t-1}$ in both nuisances), not the oracle regression shift.

### 6.7 Study (findings 3, 4, 6, 16; D3, D4)

- MSM pairing (D3): R fits each $(d, h)$ cell with `ltmle()` on the prefix, and the runner applies
  the declared identity-link projection to the estimates and their joint influence curves, as
  `tests/canonical/ltmle_msm` does. No raw `ltmleMSM` pairing. A logit MSM, if wanted, is a
  property cell with an enumerated truth.
- C-cells state which nuisances are misspecified: the mechanisms are correct (main-terms logistic
  by construction); the node regressions before the horizon are iterated expectations and not
  main-terms logistic, so every GLM C-cell is a one-wrong DR cell for $\bar Q$ and its IC variance
  can be conservative. The design test computes each C-cell's expected SE ratio and coverage at the
  declared $n$ by a pilot on `REPEATED_T3`, and sizes R from the expected (not perfect)
  calibration, as `ltmle_survival_properties.py:74-78` did. A cell that needs exact calibration
  uses known mechanisms.
- Gating (D4): the declaration commit declares, before the first run, the brief's three-condition
  reading for every SE-ratio and coverage cell: a red row is finite-sample only when the SE-ratio
  99% interval contains 1, coverage is consistent with 0.95, and the diagnosis finds no defect;
  it then publishes under `reporting` with the owner `X32-finite-sample`, with no repeat. The
  design test reports the expected number of finite-sample reds and the family-wise pass
  probability. Gate the SE ratio on a declared primary subset per family (the $h = T$ means and
  contrasts) and report the rest; declared before the run.
- N1 is restricted to $h \ge 2$; N1's and N2's power comes from the mutated estimators' exact
  limits on `REPEATED_T3` and must be at least 0.99.
- C6 uses the three-value continuous variant.

### 6.8 Smaller items (findings 18, 19, 23, 24)

- Docs list adds: the `data.py` module docstring (four shapes), the `history_frame` docstring (the
  final outcome is not in the history; earlier $Y_s$ are), the `from_frame` and `LTMLE.fit`
  `outcome` text, the `LongitudinalTreatment` docstring, and `fit_regimen`'s horizon text.
- The user-guide example uses a new public generator `cleverly.datasets.make_longitudinal_repeated`
  with numpydoc, a truth function and its own test, unless an inline simulation reads shorter [A].
- 1.5: the `TypeError` happens at call time.
- 2.3 [A] on the learner switch is answered: it keys on `time == horizon` (`sequential.py:1623`).
- D1 adds the runner to `tests/unit/test_canonical_runner_parity.py` (it sources
  `study_harness.R` from the start) and its reference hash to the manifest gate
  (`test_method_evidence.py::test_the_manifest_hashes_every_published_result`).

### 6.9 Checklist deltas

- A2: no Petersen read; Kim DOI read moves to X32b.
- B1: `Repeated`; block construction (6.2); `LongitudinalConfig.outcome_kind`.
- B3: the 6.4 sites.
- B5: R7 in `LTMLE.fit`; the subclass test; the provenance digest (6.6 W9).
- C1: the two laws and the continuous variant; design assertions (6.6).
- C2: W1 parametrized; W9, W11, W13 to W16.
- C3: M1, M2, M3, M5', M6, M7, M8, M9, M10.
- D1: the MSM pairing of 6.7; runner parity and manifest gates; the design-test pilot and R sizing.
- F3: the declaration carries the 6.7 reading, the gated subset and the owner.
- G3: the coordinator note of 6.5.

## 7. Review disposition

| finding | severity | disposition | where |
| --- | --- | --- | --- |
| 1 censoring depends on $Y_t$ | BLOCKER | adopted | 6.6 laws |
| 2 $T = 3$ exact sample infeasible | HIGH | adopted (D2) | 6.6 |
| 3 raw `ltmleMSM` pairing | HIGH | adopted (D3); Petersen gate and R8 deleted | 6.3, 6.7 |
| 4 "correctly specified" GLM claim | HIGH | adopted | 6.6, 6.7 |
| 5 four missed sweep sites | HIGH | adopted | 6.4 |
| 6 multiplicity and red reading | HIGH | adopted (D4) | 6.7 |
| 7 W1 conditions | MEDIUM | adopted; the block construction removes the screen condition | 6.2, 6.3, 6.6 |
| 8 subclass hook | MEDIUM | adopted (D5) | 6.5 |
| 9 M5 equivalent mutant | MEDIUM | adopted: M5 replaced by M5' | 6.6 |
| 10 provenance claim | MEDIUM | adopted: defect restated, witness replaced | 6.6 W9 |
| 11 `outcome_kind` vs shape rule | MEDIUM | adopted (D1 option a) | 6.1 |
| 12 base not Kim | MEDIUM | adopted | 6.3 |
| 13 three missing mutations, M3 gap | MEDIUM | adopted | 6.6 |
| 14 Gateaux EIF | MEDIUM | adopted | 6.6 |
| 15 stale `outcome` reader | MEDIUM | adopted (W13) | 6.6 |
| 16 N1 at $h = 1$, continuous truth | MEDIUM | adopted | 6.6, 6.7 |
| 17 class name | LOW | adopted | 6.1 |
| 18 order is a convention | LOW | adopted; M4 deleted | 6.2 |
| 19 docs sources, generator | LOW | adopted | 6.8 |
| 20 event wording, test caller | LOW | adopted | 6.4 |
| 21 X19 roadmap collision | LOW | adopted | 6.5 |
| 22 bootstrap licensing | LOW | adopted: kept diagnostic, reason documented | 6.6 W11 |
| 23 accuracy fixes | LOW | adopted | 6.8 |
| 24 runner parity and manifest gate | LOW | adopted | 6.8 |

No finding was rejected. The linear-remainder screen (2.6) stands; the reviewer's independent
screen agrees: not exposed.
