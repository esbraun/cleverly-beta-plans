# X91 plan: survival targets across the estimators

Revision 2.3, 2026-11-07. Rev 2.3 revises part G and section 8b against the second source read
(X91-sources.md section 8, plans #498). Rev 2.2 added part G (continuous-time survival and competing-risks
TMLE) and moves the PyTorch learners to a new row X94, after Eric asked to consider the dltmle and
pytmle packages (code review `X91-external-code-review.md`; papers sent to the local paper
thread); it also updates part B against the Stitelman and van der Laan (2010) read (plans #496)
and records PR-A progress. Revision 2.1: rev 2 re-review `X91-plan-review-2.md` (amend then implement: 0
blockers, 2 majors, 5 minors, 1 nit), all adopted (section 12). Rev 1 review `X91-plan-review.md` (Opus medium, amend then implement:
2 blockers, 6 majors, 8 minors, 2 nits); every finding adopted, section 12 maps them. Sources:
`X91-sources.md` (local read, plans #493) folded in. Planning thread: cloud thread 9h4v0k
("Plan survival estimands row"), plans branch `claude/project-thread-9h4v0k`. Base: cleverly-tmle
main fd2bfb5e (after #562). X91 is TRACKER row 40 and PRIORITIES.md rank 5 (tier 2). It takes in
X56.

## 1. The ask and the reading

Eric, 2026-11-05 03:06Z: survival estimands on as many current algorithms as possible.
2026-11-07 03:31Z (TMLE first): "the point of the library is to provide tmle estimators. users
will expect included methods are tmle related." 03:42Z: "lets do more work in parallel as
possible". 04:44Z: "make sure to consider https://github.com/shirakawatoru/dltmle and
https://github.com/SCAI-BIO/pytmle. deep learning methods should use pytorch and be a package
optional install". 04:45Z: "look up associated papers and review code. update survival and
competing risk plans based on findings."

Reading: X91 adds survival targets that change what a trial or observational survival analysis
can answer, on the TMLE engines first. Engines that are not TMLEs inherit a target only where
they already serve as a baseline or doubly robust alternative and the extension costs nothing
extra: part A reaches `SDR` (a sequentially doubly robust estimator, a gated study row), `IPSI`
(Kennedy's incremental estimator) and the three baselines through the data layer.

## 2. What ships today (code survey at fd2bfb5e)

| engine | survival | competing risks (total effect) | eliminated competing events | notes |
| --- | --- | --- | --- | --- |
| `LTMLE`, iterated mean | yes | yes | refused (`_REFUSED["eliminate"]`, `longitudinal/estimator.py:791`, `DIFFERENT_ESTIMAND`; applied in `LTMLE.__init__` :4231 and `fit` :4719) | `_pseudo_outcome`, `longitudinal/sequential.py:3596` |
| `LTMLE`, `survival_model="hazard"` | yes, held baseline treatment | yes, cause-specific hazards | refused | `longitudinal/hazard.py`; clever term `_clever_observed` :1214 |
| `SDR`, `IPSI` | yes | yes | refused | reuse `_pseudo_outcome` and the masks |
| `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula` (baselines) | yes | yes | refused | `longitudinal/baselines.py:438-704`, `longitudinal/gformula.py:1237-1255` |
| `CTMLE` | no | no | no | point `CausalData` only; `methods.py:1655` "collaborative TMLE has no longitudinal derivation" (F5) |
| `DRTMLE` | no | no | no | `methods.py:1785` (F5) |
| `AdaptiveIPTW` | no | no | no | `methods.py:134` (R12) |
| `StructuralNestedMean` | refused, `structural.py:159` | refused | - | g-estimation |
| `simulated_confounding` | refused for survival, competing, repeated and censored fits (`sensitivity/_simulated_confounding_longitudinal.py:52-67`, F13) | | | |
| E-value | ships for the risk ratio of two static regimens of a `TimeToEvent` fit (`sensitivity/evalue.py:466-543`) | | | longitudinal bounds stay with F16 |

Results already give every engine the risk at each horizon, the cumulative incidence of each
cause, RMST (`LongitudinalResult.rmst`, estimator.py:2270) and the all-cause incidence. The
tutorial `docs/examples/longitudinal-survival.ipynb` (cells 29 to 31) builds the eliminated
estimand by hand today, with both within-node orders.

## 3. Parts

| part | target | engine | readiness | PR |
| --- | --- | --- | --- | --- |
| A | risk under eliminated competing events (X56 a; roadmap part a) | every longitudinal engine | published identification (Young et al. 2020, read); estimator is the shipped censored TMLE with one more retention factor | PR-A |
| B | collaborative TMLE for a time-to-event outcome with a baseline treatment (roadmap part b) | hazard `LTMLE` on a held design, collaborative selector | source read (X91-sources.md section 1, plans #496); section 5 revised against it | PR-B |
| C | simulated common-cause replay on censored and survival fits (roadmap part d; F13 (b) and the censoring stop) | `simulated_confounding` | design pending (section 6) | PR-C |
| D | separable effects with baseline covariates (X56 b; roadmap part e) | hazard `LTMLE` on a held design | identification published (Stensrud et al. 2022, read); TMLE derived by the chain rule (natural extension) | PR-D |
| E | separable effects with time-varying common causes (X56 c) | - | refused: no source gives an efficient influence curve (Stensrud et al. 2021 names one as future work) | refusal in PR-D |
| F | doubly robust inference for a survival TMLE (roadmap part c, `DRTMLE` half) | hazard `LTMLE` on a held design, Díaz (2019) drift-corrected TMLE | source read; needs a linear-remainder audit first (section 8) | PR-F |
| G | cause-specific absolute risks in continuous time, every cause and many times targeted at once, with a simultaneous band (the estimand of pytmle and R `concrete`) | new continuous-time engine on a `TimeToEvent` design with a binary baseline treatment | sources read (X91-sources.md section 8, plans #498); section 8a revised against them | PR-G1 (engine, Cox library, both nuisance modes), PR-G2 (joint survival super learner) |
| - | PyTorch learners: an MLP, a discrete-time cause-specific hazard network for part G, and the Deep LTMLE joint sequential learner (Shirakawa et al. 2024) | optional extra `cleverly[torch]` | new row X94 (section 8b); source read (8.1); X94 plan next | X94 |
| - | `AdaptiveIPTW` survival, structural nested failure-time model (roadmap parts c, f) | non-TMLE | DROPPED (Eric, 2026-11-07 04:16Z); refusals kept and point to `LTMLE` | none |

The longitudinal sensitivity bounds (omitted-variable bound, longitudinal E-value, censoring
missingness tilt) stay with F16. The roadmap's part (d) row gains an F13 link for the replay.

**Source correction.** `docs/roadmap.md` X56 (b, c) and `hard-stop-review.md:137-138` cite
Wang et al. (arXiv:2304.04904) as the separable-effects estimator. The read shows it is a TMLE
for longitudinal natural direct and indirect effects under random mediator interventions
(J Causal Inference 13(1), 2025), with no separable effects. PR-A corrects both citations and
the `references.md` entry, and cites Stensrud et al. (2022) arXiv v3 numbering: estimand (5),
identification (8) in Section 5.2, censoring form (10) in Section 5.4 (journal numbers to be
checked against the JASA text before citing them).

## 4. Part A: risk under eliminated competing events

### 4.1 Estimand and identification

Young, Stensrud, Tchetgen Tchetgen and Hernán (2020), *Stat Med* 39(8), read from arXiv v3
(sources section 2): estimand (5), identification conditions (20) to (22), g-formula (23), IPW
form (24) to (25) with the competing event weighted exactly like loss to follow-up, node order
$C_{k+1}, D_{k+1}, Y_{k+1}, L_{k+1}$. The target is the risk of cause $j$ by horizon $t$ under the
regimen and an intervention that prevents every eliminated cause. Identification needs
exchangeability (20) for $(C_{k+1}, D_{k+1})$ jointly given the measured past, positivity (21), in the library's coding
$P(C_t=1, D_t=0 \mid \text{history}) > 0$ (Young et al. code $C=0$ as uncensored), and consistency (22), which needs a well-defined
intervention that prevents the competing event. The contract and summary state these in plain
words ("prevented deaths would have the same relapse risk as similar patients who did not die")
and say that no data check verifies them; Young et al. note exchangeability given baseline
covariates alone is often implausible.

**Within-node order.** Censoring of node $t$ precedes the event of node $t$ on every engine
(review: masks `data.py:2789-2814`; hazard path conditions on "uncensored through $k$",
`hazard.py:7-10, 31, 723-748`; `gformula.py:1240`; `TimeToEvent` binning `data.py:1584-1605`).
Part A places an eliminated cause $D_t$ after $C_t$ and before $Y_t$, Young et al.'s order. The
identified hazard of cause $j$ at node $k$ is then $\lambda_j(k)/(1-\sum_{d\in E}\lambda_d(k))$.
The gap to the other order is $O(\lambda_j\lambda_D)$ per node and vanishes as the grid is refined.
The docs state the convention; the tutorial keeps its dropdown that shows both orders.

### 4.2 Design

- **Declaration.** `eliminate=` on `TimeToEvent`, `LongitudinalTreatment` and `LongPanel`, the
  cause labels to prevent. It changes the estimand, so it sits on the design and every engine
  reads it. The low-level `ltmle()`, `sdr()`, `ipsi()`, `gcomp()`, `ipw()` and `gformula()`
  accept it too; the `"eliminate"` key leaves `_REFUSED` (no alias).
- **Container: two indicators, not a fold.** `LongitudinalData` keeps
  - `uncensored`, the composite retention indicator $1\{C_t=1, D_t=0\}$, read by every mask
    (`RegimenMasks` data.py:3635, `following` :2814, `at_risk` :2789) so the risk sets need no
    per-engine change;
  - a new `(n, T)` matrix `retained` holding $C_t$ alone (all true when the design has no
    censoring), and `eliminated: tuple[str, ...]`.
  The eliminated causes leave `cause_event` and `cause_labels`; a unit whose event is an
  eliminated cause at node $t$ (column `t-1`) has `uncensored[:, t-1] = False`,
  `retained[:, t-1] = True`, and is event-free. Rule: every `LongitudinalData` method that copies,
  slices, hashes or deduplicates rows (`subset`, the `with_*` copies, the long-panel export
  `panel.py:895-905`, the frequency-weighted bootstrap's row merge `frequency.py:150-160`, the
  provenance fingerprint `estimator.py:6045-6055`) carries `retained` and `eliminated`. A design with no censoring gets censoring names created as `with_events` does
  (`data.py:2658-2660`). With one remaining cause the fit is a single-cause survival fit
  (`curve()`, `ratio()` work); with two or more it stays a competing-risk fit.
- **Mechanism: two factors per node.** The node retention is
  $P(C_t=1\mid H_t)\,P(D_t=0\mid H_t, C_t=1)$.
  - $C$ factor: fit rows `at_risk`, target `retained[:, t-1]` (not the composite; fixes the double
    count).
  - $D$ factor: fit rows `at_risk & retained[:, t-1]`, target `uncensored[:, t-1]`, design
    `history_design(t, include_current=True)`.
  - `Mechanism` (sequential.py:349-358) gains `competing`, `competing_observed`,
    `competing_diagnostics`, `competing_models` and `no_competing_nodes`. The product enters
    `_cumulative_with_unbounded` (:457-470), the hazard path's `cumulative` input ($G_k$), and the
    truncation replay.
  - Learner: `competing_learner=` (default the censoring learner). A single composite model is
    consistent too, but hides which factor is extreme and mixes two mechanisms; not the better
    choice.
  - Options: under `hazard_pooling="pooled"` the $D$ factor is pooled across nodes like the
    censoring factor (its own pooled model); `g_bounds` bound the running cumulative product as
    today (no per-factor clip, so the no-eliminated-event reduction stays exact); `ratio_trim=`
    trims the composite ratio. Positivity diagnostics report each factor and the product.
  - Known mechanisms: a declared censoring mechanism covers $C_t$ only; a declared $D$ factor is
    refused before any fit.
- **Readers of `data.uncensored`** (review M1), each with its decision:

  | reader | decision |
  | --- | --- |
  | censoring learner, `sequential.py:1468` | reads `retained` |
  | `_retains_every_eligible_unit`, :1472 | per factor |
  | pooled censoring, `_pooled_censoring` :1349 | reads `retained`; new pooled $D$ factor |
  | stacked IPW factor, `baselines.py:462-466` | reads `retained`; third block (below) |
  | `ParametricGFormula` hazard rows, `gformula.py:1240` | reads the composite (correct risk set) |
  | plasmode refit, `validation/_longitudinal_plasmode.py:160,188` | refused on eliminated fits in PR-A (table 4.3) |
  | mechanism diagnostics, `validation/longitudinal.py:1291` | report both factors |
  | `refute` recode, `validation/refute.py:2584` | refused on eliminated fits in PR-A (table 4.3) |
  | frequency-weighted bootstrap row merge, `frequency.py:150-160` | keys on `retained` too; test: replicate equals the materialized refit when a C exit and a D exit share a covariate pattern |
  | provenance fingerprint, `estimator.py:6045-6055` | hashes `retained` and `eliminated`; test: C-exit and D-exit versions of a dataset differ |
  | `subset`, `with_*` copies, long-panel export `panel.py:895-905` | carry both fields; round-trip test |

- **Engines.** Iterated-mean `LTMLE`, hazard `LTMLE`, `SDR`, `IPSI`, and the baselines read the
  composite masks and the factor product. The hazard path refits only the remaining causes'
  hazards.
- **Inference.** Targeted engines: the influence curve keeps its form with the product in the
  denominator; the remainder is a product of the outcome error and the composite retention
  error, with no regression on an estimated index (LINEAR-REMAINDER-AUDIT pattern absent;
  review confirmed). `SequentialIPW` with GLM factors: its stacked curve (`baselines.py:438-495`)
  gains a third projected score block for the $D$ factor (rows `at_risk & retained`, label
  $1-D_t$), and the score-equation guard (:484-489) covers it.
- **Results.** Parameter names carry the elimination (form fixed in implementation from
  `_level_head`, estimator.py:891); the summary (X89 vocabulary) says "risk of relapse if deaths
  were prevented"; serialization stores `eliminated` and the factor fields.

### 4.3 Compositions and refusals (each row has a test)

| consumer | decision on an eliminated fit |
| --- | --- |
| `eliminate=` with no competing causes, an unknown label, or every cause | refused pre-fit |
| declared $D$-factor mechanism | refused pre-fit |
| `StructuralNestedMean`, point engines | refused pre-fit (already refuse survival) |
| E-value (`evalue.py:492-543`) | refused: its bound covers unmeasured $A$–$Y$ confounding, not an unmeasured common cause of $D$ and $Y$, which elimination needs absent (F16) |
| `simulated_confounding` | refused by a new eliminated-fit stop with its own text (the replay has no generation step for a prevented cause); the censoring stop's treatment-flip text does not apply |
| `refute` held-history generated outcomes (`refute.py:2507-2670`) | refused, names the missing $D$ generation step |
| longitudinal plasmode | refused, same reason |
| learned regimens (`learned.py:1118`) | composes (the learner reads the targeted engine); test |
| `truncation_curve()` | composes, replays the product; test |
| longitudinal MSM | composes (the MSM score reads the same clever covariate); test |
| variable importance | composes if it refits through the design; else refused; implementation decides and tests |
| targeted bootstrap | composes (resamples units, refits both factors); test covers the frequency-weighted path |
| `curve()`, `ratio()`, `rmst()`, `incidence_total` | compose from the remaining curves; test |

### 4.4 Exact-law checks and controls

The exact-law suite fits saturated learners on laws the sample realises exactly, so the outcome
fit is the oracle and the point estimate cannot see a mechanism factor (review B1). The factor is
checked through the influence curve.

- **Laws.** Add the eliminated functional to `tests/discrete_law_point_survival.py` and
  `tests/discrete_law_competing.py` as quotients of cell masses with $D$ before $Y$, and its
  efficient influence curve by complex-step derivatives (the files' existing method).
- **Every engine.** Estimate equals the g-formula (23); influence curve equals the Gateaux
  derivative.
- **Nonzero witnesses** (above a named floor, at the declared law): eliminated risk minus the
  total-effect cumulative incidence; eliminated risk minus $1-\prod(1-\lambda_j)$ (the other
  order); the Gateaux derivative minus the curve with the $D$ factor set to 1; for
  `SequentialIPW`, the point gap with the $D$ factor set to 1.
- **Mutation controls**, each must fail the Gateaux (or IPW point) check: (i) the eliminated unit
  stays in node $t$'s risk set with a zero event (the other order); (ii) the $D$ factor dropped
  from the product; (iii) the $D$ counted twice (composite target in the $C$ factor times the $D$
  factor); (iv) the IPW third score block dropped (stacked IPW curve against its Gateaux
  derivative with estimated GLM factors, as the shipped stacked test does).
- **Reductions.** With no event of the eliminated cause in the sample, the eliminated fit equals
  the total-effect fit of the remaining cause (rtol 1e-12). At the saturated exact law, a
  hand-built composite censoring column with the eliminated cause dropped reproduces the
  eliminated estimate (no test-only switch).

### 4.5 Study `eliminated-competing-events` (Python gate; comparator pending)

Numbers are fixed by the pre-queue Opus design review before declaration.

- Laws: `make_point_survival` (two causes; share `expit(0.1+0.8A-0.3W1)`, hazard reads `W1`;
  `survival_point.py:69-96`) with a new eliminated truth in `point_survival_truth`; and
  `make_longitudinal_competing` with `competing_truth` (`datasets/longitudinal.py:726-900`; share
  and hazard of cause 2 read `L2`; horizons 1 and 2) with an eliminated truth.
- Estimators: iterated-mean and hazard `LTMLE`, `SDR` gated; `SequentialIPW`,
  `SequentialGComputation`, `ParametricGFormula` reporting rows.
- Cells at primary $n \ge 1{,}000$: bias and calibration per gated estimator and horizon, R sized
  for pass probability at least 0.90 under perfect calibration (computed in the design test).
- Double-robustness cells (review M3), with the bias and the power to see it computed in the
  design test: (1) $D$ factor wrong and outcome model wrong must show bias; (2) $D$ factor wrong
  with a correct outcome model must show none; (3) the IPW row with a wrong $D$ factor shows the
  factor's bias alone.
- Red-cell reading declared before the run per AGENT-BRIEF.
- Comparator (pending, local, never blocking): R `lmtp` 1.5.4 TMLE with the composite censoring
  column; R `ltmle` with `gcomp=TRUE` as reference.
- Runtime from a smoke; expected cloud-sized.

### 4.6 Docs and tests that change

- `longitudinal-tmle.md`: new section "Eliminated competing events" (estimand, conditions, order
  convention, the two factors); refusal table :1653 and the sentence at :2487 updated.
- `scope-and-refusals.md` (:580 and the new refusals), `validation-methods.md` (the new
  eliminated-fit refusals of `refute`, plasmode and the replay), `hard-stop-review.md` F3 (a)
  moves to shipped and :137-138 citation fix, `evidence.md` and the implementation validation
  grid rows, `references.md:1832-1842` (Young entry links; Wang entry corrected; Stensrud 2022
  entry), `docs/examples/index.md:112`, API pages for `eliminate=` and `competing_learner=`.
- `docs/examples/longitudinal-survival.ipynb` cells 29 to 31: call `eliminate=` instead of the
  hand recode, keep the order dropdown; re-execute with `scripts/execute_notebook.py`; run
  `pytest -q tests/unit/test_documentation_runtime.py -k longitudinal_survival -m slow` and
  `tests/unit/tutorial_semantics/longitudinal_survival.py`.
- Tests that change: `tests/unit/test_refusals.py:121-123`, `tests/e2e/test_ltmle.py:1017-1019`.
- `docs/roadmap.md`: X56 (a) leaves. X56 (b) and (c) move into X91 parts D and E and the X56
  heading is removed; every link to the X56 anchors (`references.md`, `hard-stop-review.md`, the
  roadmap grid) is updated in the same PR. X91's section is rewritten to sections 3 to 8 here,
  with the dropped parts recorded.
- Prose ledger per CLAUDE.md.

## 5. Part B: collaborative TMLE for a time-to-event outcome

Source read (X91-sources.md section 1, plans #496). Stitelman and van der Laan (2010) target
$\psi_a(t_k) = P(T_a > t_k) = E_W S(t_k \mid a, W)$ (their eq. 4) and the risk difference, risk
ratio and log-log survival ratio (5)-(7), for a point treatment with baseline $W$ only and no
competing events. The TMLE is Moore and van der Laan's: a logistic fluctuation of the discrete
event hazard, $\operatorname{logit} Q_2 + \varepsilon h$ (16), with clever covariate (11), iterated to
convergence, $g$ not updated, one $t_k$ per fit. C-TMLE holds $\hat Q_2$ fixed and builds a greedy
sequence that adds one main term per move to either the treatment mechanism $g_1$ or the
censoring mechanism $g_2$, scored by the log-likelihood penalized by an influence-curve variance
term conditional on $A = a$ (24)-(25); V-fold cross-validation picks the number of moves. Within
an interval the event comes before censoring, the reverse of Young et al.'s order. The paper states
no theorem (it appeals to collaborative double robustness and offers the bootstrap).

- **Home.** Hazard `LTMLE` on a held baseline-treatment design (`TimeToEvent`), which already
  targets the hazards with the same clever covariate (`hazard.py:1214`). The selector adds main
  terms of the baseline covariates to $g_1$ and to $g_2$ (one shared candidate list, each move
  names its mechanism), as the source does. Strategy `greedy` only; `ordered`, `discrete` and
  `learners` (point `CTMLE` vocabulary) have no survival source and are refused with that reason.
  A shared selector core is factored out of `ctmle.py:_Selector` (:3803) only if the point
  C-TMLE A/B replay stays bit-identical.
- **Within-node order.** The wide container reads censoring before the event at a node, the
  source reads the event first. PR-B states which order each input path (wide, long panel,
  `TimeToEvent` coarsening) encodes before it starts, and tests the selector under both: the
  selector only changes which covariates enter $g_2$, so the order changes the clever covariate's
  censoring factor, not the selection procedure.
- **Selection target.** One selection per horizon $t_k$ and per arm-risk or contrast, as in the
  source. Joint selection across horizons is refused. `curve()` and `rmst()` on a collaborative
  fit report per-horizon points from separate selections and say so; no monotone curve is
  claimed.
- **Penalty.** The loss is the source's (24)-(25): the hazard log-likelihood plus the variance of
  the influence curve among units with $A = a$, computed on the validation fold.
- **Inference.** Points with the `plugin_` spread names, no interval claim (F18): the source gives
  no theorem for the selected fit, and its simulations show undercoverage when $Q$ is misspecified
  under strong positivity violation (Wald coverage 0.89 to 0.95 for C-TMLE at $n = 500$).
- **Competing risks and part A.** Refused pre-fit: the source has one event type, and an eliminated
  cause would add a third mechanism the source's loss does not cover.
- **Refusals.** Time-varying treatment or covariates, known mechanisms, `targeting="one_step"`,
  strategies other than `greedy`, cross-fitting beyond what point C-TMLE supports.
- **Checks.** With the candidate sequence fixed at the full set, the collaborative fit equals the
  hazard `LTMLE` fit. Selection witness on a law with an instrument-like covariate: on one exact
  sample, the plug-in influence-curve variance of the collaborative fit is below the full-$g$
  fit's, and the true selection is not the first candidate, so a mutation that scores candidates
  by the untargeted loss (all ties) visibly changes the selection. A mutation that drops the
  variance penalty changes the selected count on the same sample.
- **Study `survival-ctmle`.** Bias and spread against hazard `LTMLE` on the source's setting
  (a near-positivity law with odds ratios 1, 10 and 15 for the violation), primary
  $n \ge 1{,}000$; the plugin spread is reported, not gated. No packaged comparator exists.

## 6. Part C: simulated common-cause replay on censored and survival fits

Readiness: design pending. The implementation thread writes a design note, reviewed by Opus
medium before any code (review M5). The note must:

- keep the shipped per-unit latent $U_i$ (one standard normal per unit, shared by every node,
  `_simulated_confounding_longitudinal.py:3-5`) and name a separate coupling uniform $V_{ik}$
  per person-node, drawn conditional on the observed indicators;
- define a coupled replay: keep the observed data wherever the perturbation does not reach, and use fitted
  hazards and fitted censoring only beyond observed follow-up (a lowered hazard removes an
  observed event and puts the unit at risk at later nodes with no data; a redrawn censoring can
  retain a unit past its follow-up);
- choose one of two readings, because exact coarsening at random and an exact zero-strength
  identity cannot both hold (whether a row changed depends on $U$): (i) exact zero-strength
  identity with CAR only up to the censoring-model error, with a calibration caveat and a
  control whose censoring model is correct; or (ii) exact CAR from a full redraw under the
  fitted law, with the zero-strength replay cell as the anchor in place of the original
  estimate. The note states what the surface then means;
- state the replayed law as that mixture of observed and fitted conditionals, and show it is a law
  on the support (absorbing events preserved);
- act on each node's event log-odds among those at risk (per cause on competing risks, default the
  all-cause hazard with shares unchanged), not on the outcome;
- define the survival calibration scale (for example a pooled logistic of the event among at-risk
  person-nodes) so a benchmark reads one fit;
- say whether repeated outcomes (F13 keeps them) and eliminated fits are covered.

Checks: the chosen anchor (identity or zero-strength cell) on every outcome kind; a law where the latent is a real omitted
cause shows movement in the known direction; the CAR mutation is written for the chosen
reading. Docs: `validation-methods.md` stop
table (`outcome_kind` and `censoring` rows), F13 (b) in `hard-stop-review.md`.

## 7. Parts D and E: separable effects

The user declares the decomposition of the treatment into $A_Y$ (acts on the event of interest)
and $A_D$ (acts on the competing event). Identification needs exchangeability, consistency,
positivity (6) and (7), and the dismissible-component conditions $\Delta 1$, $\Delta 2$
(Stensrud et al. 2022, Section 5.1). An unmeasured common cause of $D$ and $Y$ violates both. No
data check verifies them, and the contract says so.

- **Part D (baseline covariates).** Stensrud et al. (2022), Section 5.2, eq. (8) (arXiv v3), with
  order $D_k$ before $Y_k$. With $h_Y(k\mid a,W)=\lambda_j(k\mid a,W)/(1-\lambda_D(k\mid a,W))$ the
  $Y$ hazard among those free of $D$ at node $k$, the target is
  $$\psi(a_Y,a_D)=E_W\sum_{k\le t}h_Y(k\mid a_Y,W)\,(1-\lambda_D(k\mid a_D,W))\prod_{s<k}(1-h_Y(s\mid a_Y,W))(1-\lambda_D(s\mid a_D,W)).$$
  At $a_Y=a_D$ it reduces to $\lambda_j(k)\prod_{s<k}(1-\lambda_j(s)-\lambda_D(s))$, the
  total-effect cumulative incidence. It is a smooth map of the cause-specific hazards that the
  hazard `LTMLE` fits at both arms, so its efficient influence curve follows by the chain rule
  through $h_Y$: clever covariates are nonzero at $A=a_Y$ for both causes and at $A=a_D$ for $D$.
  Each step is standard (a smooth functional of a finite set of conditional hazards), so the TMLE
  is a natural extension; no source gives a TMLE (the sources are g-formula and IPW with
  bootstrap). The plan writes the derivation into the PR-D design section and an exact-law test
  checks it (influence curve equals Gateaux derivative). Censoring: eq. (10) under censoring
  independent of the future given $W$. Binning order as part A states it.
  API: `separable=(a_Y, a_D)` on a regimen pair of a `TimeToEvent` design with competing causes;
  the result reports the separable risks and the separable direct ($a_Y$ varied at fixed $a_D$)
  and indirect ($a_D$ varied at fixed $a_Y$) contrasts, whose sum is the total effect.
- **Part E (time-varying common causes).** Stensrud et al. (2021), Section 6.2, eq. (19): needs a
  user partition $L_k=(L_{Y,k}, L_{D,k})$ whose densities take different arms. No source gives an
  efficient influence curve (the authors name it as future work), and the TMLE would update
  covariate density factors under two arms, as in the mediation TMLE of Wang et al. (2025); that
  is new work, not a standard step. Refused pre-fit with that text, in PR-D.
- **Checks.** Reduction at $a_Y=a_D$ (exact); nonzero witness of the cross-arm term at
  $a_Y\ne a_D$ in the Gateaux derivative; mutations: swap the arms of the $D$ hazard, and use
  $\lambda_j$ in place of $h_Y$ (the rev 1 error), both must fail.
- **Study `separable-effects`.** The point survival law with a declared decomposition whose truth
  is exact under $\Delta 1$, $\Delta 2$; bias and calibration of the separable risks and contrasts,
  sized by the design review.
- **Sensitivity.** Stensrud et al. 2021, Section 7.3 and Appendix F give a sensitivity analysis
  for violations of the dismissible condition. Not in X91; recorded under F16 in the roadmap.

## 8. Part F: doubly robust inference for a survival TMLE

Díaz (2019), *Stat Med* 38(15):2735-2748 (read from arXiv v3; sources 6a): a drift-corrected TMLE
of $P(T^1>\tau)$ in discrete time with right censoring and a binary point treatment, √n-normal
when either $(g_A, g_R)$ or $h$ is consistent at $o_P(n^{-1/4})$ (Theorems 1 to 3; cross-fitted
Theorem 3). This is the survival analogue of the shipped `DRTMLE` (Benkeser et al. 2017) and is a
TMLE, so it replaces the "DRTMLE on a `TimeToEvent` design" request.

- **Audit first.** Theorem 1's drift weights come from auxiliary univariate regressions on
  estimated indices (eqs. 7, 8), which is the linear-remainder pattern that RM40 found in the
  shipped DR-TMLE. Before PR-F, an Opus audit note (`X91-F-audit.md`) applies
  LINEAR-REMAINDER-AUDIT.md to Theorem 1 and states in which cases (H1, H2, both consistent, a
  known mechanism) the interval holds. The PR ships points everywhere and intervals only there,
  mirroring the shipped `DRTMLE` status; elsewhere a withholding status. A known treatment with
  an estimated censoring mechanism is not an H2 case (LINEAR-REMAINDER-AUDIT section 1,
  randomized missing-outcome row), so PR-F may ship as points with a withholding status almost
  everywhere. What it then adds over hazard `LTMLE` is point consistency when either nuisance
  set is consistent; the docs say so.
- **Home.** Hazard `LTMLE` on a held binary-treatment `TimeToEvent` design, exposed as
  `method="drtmle"` on that design (the `methods.py:1785` refusal narrows to the cases Díaz does
  not cover: competing risks, time-varying covariates, more than two arms).
- **Checks and study.** Reduction: with both nuisances correct at the exact law the drift
  correction is zero (witness that it is nonzero under a misspecified index on a declared law); a
  registered study with the RM40-style case table (one nuisance wrong, non-H1 law with an
  estimated index so the term can show).
- `AdaptiveIPTW` survival is dropped if Eric confirms (no source; non-TMLE).

## 8a. Part G: continuous-time survival and competing-risks TMLE

Sources read (X91-sources.md section 8, plans #498): Rytgaard and van der Laan, one-step TMLE
(Biometrika 111(1):129-145, 2024; "item 10"), Rytgaard, Eriksson and van der Laan (Biometrics
2023; "item 9"), `concrete` ("item 12"), Munch and Gerds, the joint survival super learner ("item
13"), PyTMLE (medRxiv 2025.07.02.25330730, not peer reviewed) and the pytmle code and
`simulation-study/` (code review `X91-external-code-review.md`).

**Estimand.** For a binary baseline treatment and baseline covariates $L$, the $J \times K$ vector
$\Psi_{j,k} = E\,F_j(t_k \mid a^*, L)$ of cause-specific absolute risks under a static or
stochastic intervention $\pi^*(a \mid L)$ (item 9 (8); item 10 (3)), in continuous time with right
censoring, plus differences and ratios; and the curve $t \mapsto E\,F_j(t \mid a^*, L)$ on
$[0, \tau]$ through a grid (item 10 Sec 4). Identification: consistency, $T \perp C \mid A, L$, no
unmeasured confounding, positivity $S_c(\tau \mid a, L)\,\pi(a \mid L) > \kappa$ (item 9
Assumptions 1-4; item 10 Assumption 1, which also needs $S(\tau \mid A, L) > \kappa$).

What it adds over the shipped hazard `LTMLE` on a binned `TimeToEvent` design: no coarsening grid,
hazard learners that fit the whole curve in one model, every cause and every target time updated
together, and a band over times.

- **Home.** A new engine on a `TimeToEvent` design with a binary baseline treatment that is not
  binned: today `grid=None` bins integer times, so PR-G1 names the switch (for example
  `method="continuous_tmle"`). Binned designs keep the hazard `LTMLE`. More than two arms is
  refused (every source has binary $A$).
- **EIF.** Item 10 Sec 3.1: $D^*_{j,t_k}$ has a term for every cause $l$, with clever weight
  $w_t = 1\{\tilde T \ge t\}\,\pi^*(A \mid L)/\pi(A \mid L)\cdot 1\{t \le t_k\}/S_c(t^- \mid A, L)$ and
  covariate $h_{j,l,k,t} = 1\{l = j\} - (F_j(t_k) - F_j(t))/S(t)$ (item 9 App A for two causes).
  Every cause's hazard moves in the update, reported or not (pytmle finding p2).
- **Targeting.** Item 10 Def 1, the one-step universal least favourable submodel, implemented by
  small recursive steps (Sec 3.4); norm option `"covariance"` (Remark 3, the $\Sigma_n$ norm, which
  converged fastest in item 10's runs) as the default, `"euclidean"` (`concrete`, Remark 1) and
  `"variance"` (Remark 2) as options. Step halving when the norm does not fall or a risk leaves
  $[0,1]$ (no 1.1 slack as in pytmle). Stop when
  $\max_{j,k} |P_n D^*_{j,k}|/\hat\sigma_{j,k} \le 1/(\sqrt n \log n)$ (`concrete` (12)), with a
  `max_updates` cap (500) and a non-converged status listing the targets and their ratio to the
  cutoff (`concrete` Sec 3.5). The all-cause survival is the product limit, so the cause
  incidences add to $1 - S$ (p1; item 10's PBC example sums to 1.0000). One clever covariate for
  the update and the curve (p3).
- **Nuisances, two modes.** The sources' setting is a Donsker initial fit: HAL (items 9, 10) or a
  super learner that *selects* among a finite library of Cox models and refits on the full sample
  (`concrete`). HAL is out of scope (Eric 11-05). So:
  - `nuisance_mode="selected"` (default): a discrete selector over a finite library of Cox models
    (scikit-survival, extra `survival`) for each cause and censoring, refit on all rows, and a
    logistic or GLM-library propensity. The Wald interval and band are the sources' (item 10
    conditions (i)-(iii), Theorem 1).
  - `nuisance_mode="cross_fitted"`: any hazard learner (random survival forest, the X94 hazard
    network) with out-of-fold predictions on seeded, shuffled folds (p4). No source proves the
    cross-fitted interval for this estimator (sources 8.9 **[derivation]**), so these intervals
    carry the experimental support status until the study's cross-fitted cells pass; the docs say
    which condition they rest on. A comparator never replaces that theory.
  - The selector across a library is the joint survival super learner (item 13, PR-G2), cited for
    its oracle inequality on the observed-state probabilities only, not as a hazard rate (sources
    8.6 **[derivation]**).
- **Positivity.** `g_bounds` bound $\pi(a \mid L)\,S_c(t^- \mid a, L)$ from below, default
  $5/(\sqrt n \log n)$ as `concrete`, and the share of bounded weights is reported. The docs do
  not present the bound as a coverage repair: in pytmle's stress study raising it lowered coverage
  under poor overlap (sources 8.8, STUDY_B 8-11).
- **Curve and band.** Pointwise Wald and the sup-t band from the EIC covariance (the multiplier band
  the longitudinal engines build; `concrete` simulates the same multivariate-normal quantile). For
  the curve the engine targets a grid of mesh $O_P(n^{-1/3-\eta})$ (item 10 Theorem 1) and runs
  item 10's off-grid check (solve the EIC equation at random off-grid times, Table 4), reported as
  a diagnostic.
- **Compositions.** `curve()`, `ratio()`, `rmst()`, the E-value for the risk ratio (as the shipped
  `TimeToEvent` path; never pytmle's RD-to-RR conversion, sources 8.8), and the full bootstrap. A
  second-stage-only bootstrap (PyTMLE) is not offered as an interval: it holds the nuisance fits
  fixed (sources 8.8 **[derivation]**). Part A's elimination in continuous time is refused in
  PR-G1: no source gives its EIF, and the X91 roadmap row tracks it.
- **Checks.** Reduction: with every event time on a declared grid and saturated hazard learners,
  the engine equals the shipped hazard `LTMLE` to 1e-10 on the two-cause exact law. Influence
  curve equals the Gateaux derivative there. Mutations: freezing a non-reported cause's hazard
  (p2), clipping $h$ in the update only (p3), and `exp(-Λ)` survival (p1) each break an identity.
  The three norms reach the same fixed point on the exact law.
- **Study `continuous-time-survival`.** Design rules from pytmle's study (sources 8.8): the
  misspecified-hazard cell is arm-specific (a treatment-by-term misspecification), and the
  misspecified-propensity cell omits a confounder. Truth-known DGP: Hage et al. (2025) scenarios 1
  and 3 (scenarios 2 and 4 only with the mixture truth). Cells: both correct, hazard wrong,
  propensity wrong, dependent censoring, a positivity-stress cell (reported, expected to
  undercover, not gated), each in both nuisance modes; primary $n \ge 1{,}000$; pointwise and
  simultaneous coverage. Comparators (never blocking): R `concrete` (local; CIF agreement to about
  1e-3 from the grid, sources 8.8), pytmle 0.7.0 in its own environment.

## 8b. X94: PyTorch learners (optional extra `cleverly[torch]`)

Eric 2026-11-07 04:44Z: deep learning methods use PyTorch and are an optional install. These are
not survival-specific, so they get their own row, X94, with its own plan. What X91 needs from it,
with the Shirakawa et al. (2024) read (X91-sources.md 8.1):

- `torch` only (no lightning, optuna, pycox, tensorboard): plain training loops, seeded, CPU by
  default, imported lazily inside `cleverly.learners.torch`; a missing `torch` raises an install
  hint. A CI job installs the extra; the fast suite skips those tests without it.
- An MLP classifier and regressor with the sklearn interface (any nuisance), and a discrete-time
  cause-specific hazard network for part G's cross-fitted mode (our own code, not pycox).
- The Deep LTMLE joint sequential learner: one transformer over typed tokens fits every node's
  sequential regression by the temporal-difference loss $\mathrm{BCE}(\hat Q_t, \hat V_{t+1})$ and the
  treatment and censoring heads (8.1 (11)-(17)). In cleverly it plugs into the iterated-mean
  `LTMLE` as a joint initial fit and cleverly's per-node backward targeting runs on it; that solves
  the EIF too (8.1 Lemma 4.4, sequential targeting from the transformer's $\hat Q_t$ with no
  re-regression), so finding d3 is settled and no common-epsilon option is needed. Cross-fitted by
  outer fold (the paper and code fit in sample, d1; the paper proves no rate for the transformer),
  bounded by `g_bounds` (d2). Its support status stays experimental until X94's own study; the
  paper's coverage evidence is 100 replications per cell with a real shortfall at $\tau = 30$, and
  its unmeasured-confounding claim is not repeated. Comparator: dltmle in its own environment
  (`numpy<2`, d5; binary $A$ and static rules only), its odds-ratio interval not read (d4).

## 9. Order, parallel work and dependencies

| PR | waits on | parallel with | shared files |
| --- | --- | --- | --- |
| PR-A | this plan merged | X90, P1 PR-c, X92 | `longitudinal/data.py`, `sequential.py`, `hazard.py`, `baselines.py`, `gformula.py`, `estimator.py`, `study.py` (longitudinal design classes only), `estimators/serialize.py`, `_summary/vocabulary.py`, validation adapters, docs listed in 4.6, `tests/prose-report.md` |
| PR-C | design note reviewed; PR-A merged | PR-D, PR-F | `sensitivity/_simulated_confounding_longitudinal.py`, `validation-methods.md` |
| PR-D | PR-A merged | PR-C | `hazard.py` (new functions), `study.py`, docs |
| PR-F | audit note; PR-A merged | PR-C, PR-D (separate functions in `hazard.py`) | `hazard.py`, `methods.py` |
| PR-B | PR-A merged (source read, plans #496) | the others | `hazard.py`, new `longitudinal/collaborative.py`, `methods.py` |
| PR-G1 | section 8a reviewed (Opus); PR-A merged | PR-B, PR-C, PR-D, PR-F | new `survival/` engine module, `study.py` (`TimeToEvent`), `methods.py`, `pyproject.toml` (extra `survival`) |
| PR-G2 | PR-G1 | X94 | the learners module |
| X94 | its own plan (`X94-plan.md`) | X91 parts | new `learners/torch/`, `pyproject.toml` (extra `torch`), CI |

Tier-1 conflict check: X90 and P1 PR-c touch no longitudinal engine code, so PR-A can start in
parallel. They share `docs/roadmap.md`, `scope-and-refusals.md`, `evidence.md`,
`validation-grid.md`, `references.md`, `tests/prose-report.md`, `estimators/serialize.py` and
`_summary/vocabulary.py`; PR-A adds to its own sections and, before its PR, merges main and
refreshes the prose ledger.

Models: PR-A's mechanism and container work (the two-factor `Mechanism`, the readers, the IPW
block) is Opus medium; the refusal table, docs and notebook can go to Sonnet medium. Each PR:
implementation review (Opus medium), pre-queue study design review (Opus), run-only Sonnet
runner thread, registration, merge on green.

## 10. Definition of done

Every part that ships has exact-law checks with an influence-curve-equals-Gateaux check, a
nonzero witness of each new term, the mutation controls above, a registered Python study that
passes, docs per CLAUDE.md, and its roadmap rows removed. Every part that stays refused has a
pre-fit refusal test whose text names what is missing. R comparator runs follow in later PRs.

## 11. Open questions (recommendations)

1. Resolved: `AdaptiveIPTW` survival and the structural nested failure-time model are dropped
   (Eric, 2026-11-07 04:16Z).
2. Resolved: Stitelman and van der Laan (2010) is read (plans #496); part B is revised.
3. Resolved: part G refuses elimination in continuous time (no source gives its EIF).
5. Part G's default nuisance mode: the sources' setting (a selected finite Cox library refit on all
   rows), so the interval claim is the sources'; the cross-fitted mode for flexible learners
   carries the experimental status until its study cells pass. Recommended.
4. X94 as its own row rather than a part of X91: recommended, since the MLP and the Deep LTMLE
   learner serve end-of-study outcomes too.

## 11a. PR-A progress (2026-11-07)

Pushed on cleverly-tmle `claude/project-thread-9h4v0k`: `eliminate=` on the data, `fit()` and
the three longitudinal designs; the two-factor retention on every engine; the stacked IPW block;
exact-law checks with influence curve equal to the Gateaux derivative on six engines and the
mutation controls; refusals (E-value, simulated confounding, structural nested means, generated
outcomes and plasmode); the setup and result summaries ("probability of relapse by time 1 if every
unit followed plan a0, had death been prevented"); `competing_learner=` on every engine; the
support key `missing=("censoring", "eliminated")`; compositions (RMST, ratios, curve, truncation
replay, saturated working model, bootstrap). Deviations from 4.2/4.3, for the implementation
review: parameter names stay `risk_regimen[...]` (the summary and the result's `eliminated` carry
the elimination, since the name parsers are shared); learned regimens refuse the fit through their
existing survival refusal (X11 b2); variable importance has no longitudinal path, so nothing to
compose; IPSI has no exact check, because IPSI refuses a held baseline treatment and the only
two-cause exact law has one; the frequency-weighted bootstrap never takes a survival fit. A
pre-existing crash fixed on the way: `ParametricGFormula` raised IndexError on every held design.
Left: docs, the notebook, the implementation review, the study.

## 11b. PR-A merged (2026-11-08)

cleverly-tmle #580 merged at 03:58Z. Deviations from this plan, beyond those of 11a:

- **Study.** The declared run used discrete laws with saturated learners at n = 16,000, 2,800
  primary and 4,800 calibration replications (shared `primary_replicates` rule; pooled rule on an
  8,000-draw pilot). 31/31 primary tests and 10/10 property cells passed. Support rows `G48.*`.
- **Comparator.** None at merge. The R `lmtp` run with a composite censoring column follows in
  a later PR (local queue), per section 10.
- **SDR** composes with an exact-law check but has no study cell, so it reads experimental.
- **Untested experimental compositions:** known censoring probabilities with `eliminate=`,
  `ParametricGFormula` with a time-varying covariate, and more than one remaining cause.
- **Part G** is roadmap X6 in the shipped docs.

Part D's design note is `X91-D-design.md` (rev 1, awaiting the Opus review).

## 12. Review record (rev 1 review, X91-plan-review.md)

| finding | resolution |
| --- | --- |
| B1 factor witness blind on TMLE engines | 4.4 rewritten: exact laws in `tests/discrete_law_*`, IC = Gateaux on every engine, curve-level witness, double-count mutation |
| B2 separable functional wrong | 7: restated with $h_Y=\lambda_j/(1-\lambda_D)$; reduction verified in text; mutation added |
| M1 fold contradicts two factors | 4.2: two indicators, new `Mechanism` fields, reader table; Opus sizing in 9 |
| M2 IPW curve block | 4.2 inference, 4.4 mutation (iv) |
| M3 DR control blind | 4.5: three cells |
| M4 refusal inventory | 4.3 table incl. E-value refusal |
| M5 replay not a law | 6: design pending, note requirements |
| M6 docs list | 4.6 expanded (notebook, tests, references, X56 fate) |
| m1 truth function | 4.5 names `make_longitudinal_competing` / `competing_truth` |
| m2 test-only switch | dropped; reduction at the exact law only |
| m3 part F text in PR-A | part F now its own PR after the audit |
| m4 conflict table | 9 |
| m5 pointer wording | 3: "gains an F13 link" |
| m6 factor options | 4.2 options bullet |
| m7 mutation (iii) | replaced by mutation (i) form; (iii) is now the double count |
| m8 part B checks | 5 checks and `curve()` note |
| n1 SDR, IPSI role | 1 |
| n2 line number | 2 (791) |

Rev 2 re-review (X91-plan-review-2.md):

| finding | resolution |
| --- | --- |
| N1 row copy, hash, dedup readers | 4.2 rule and reader rows with tests; 4.3 bootstrap test |
| N2 replay readings conflict | 6: per-unit $U_i$, coupling $V_{ik}$, choose reading (i) or (ii) |
| N3 per-factor clip | 4.2: bound the cumulative product only; `node_bounds` dropped |
| N4 name, index, coding | renamed `retained`; column `t-1`; library coding in 4.1 |
| N5 part F outcome | 8: may ship as points; states the added value |
| N6 replay refusal text | 4.3: own eliminated-fit stop |
| n1 wording | kept; 4.3 lists the non-engine consumers |
