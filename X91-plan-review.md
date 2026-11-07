# X91 plan review (rev 1)

**Verdict: amend then implement.** PR-A can start once B1, M1, M2, M3, M4 and M6 are written into
the plan. B2 and M5 gate PR-D and PR-C only; neither blocks PR-A.

Counts: blocker 2, major 6, minor 8, nit 2.

Reviewer: Opus, adversarial statistical and code review, 2026-11-07. Code read at cleverly-tmle
`fd2bfb5e`. No paper was fetched. Source locators were checked against `docs/references.md:1832-1842`,
`docs/roadmap.md:1335-1347,1984-2002` and `docs/technical-reference/hard-stop-review.md:136-138,175`.

## Verified plan claims

| plan claim | verdict |
| --- | --- |
| `_REFUSED["eliminate"]`, `DIFFERENT_ESTIMAND`, `estimator.py:790` | true (791-803). `refuse_unsupported` (:1026) applies it in `LTMLE.__init__` (:4231) and `LTMLE.fit` (:4719). `ltmle()` etc. forward `**kwargs` to the constructor (:8847-8876) |
| iterated-mean `_pseudo_outcome`, `sequential.py:3596` | true |
| hazard clever term `_clever_observed`, `hazard.py:1214` | true |
| baselines `baselines.py:582-704`, g-formula `gformula.py:1237-1255` | true |
| CTMLE `methods.py:1655`, DRTMLE `:1785`, AdaptiveIPTW `:134` refusals | true (F5, F5, R12) |
| `StructuralNestedMean` survival refusal `structural.py:159` | true |
| `simulated_confounding` stops `_simulated_confounding_longitudinal.py:52-67`, all name F13 | true |
| E-value ships for a `TimeToEvent` risk ratio `evalue.py:466-558` | true (`_select_time_to_event` :492-543) |
| `rmst` `estimator.py:2270`, `_level_head` :891, `ctmle.py:_Selector` :3803 | true |
| one censoring name per node, `data.py:431`; `_cumulative_with_unbounded` `sequential.py:457-470`; censoring fit `:1349-1510` | true. The censoring factor enters only when `data.censoring_names` is non-empty (:466). Censoring is fitted on `at_risk` rows with target `data.uncensored[:, t-1]` and `history_design(t, include_current=True)` (:1468-1494) |
| masks `RegimenMasks` :3635, `following` :2814, `at_risk` :2789 | true. `following(t)` reads censoring at `t` and the event at `t-1`, so $C_t$ precedes $Y_t$ |
| within-node order: censoring of node $t$ before the event of node $t$ | true on every engine. Masks as above. Hazard path: $\lambda_l(k)$ is conditional on "uncensored through $k$" (`hazard.py:7-10`, `event_indicators` :723-748) and $G_k=\prod_{s\le k}c_s$ (:31). `ParametricGFormula` fits the node-$t$ hazard on `uncensored_through(t) & event_free_through(t-1)` (`gformula.py:1240`). `TimeToEvent` censoring at $g_j$ means observed through node $j$ (`data.py:1584-1605`; `longitudinal-tmle.md:733-746`) |
| turning an eliminated cause at node $t$ into censoring at node $t$ identifies $\lambda_j/(1-\lambda_D)$ | true on all seven engines, because every one of them reads the composite through the masks, `event_indicators` or `uncensored_through(t)`. In a binned design $\{Y_t=1\}\subset\{D_t=0\}$, so $P(Y_t=1\mid D_t=0,\cdot)=\lambda_j/(1-\lambda_D)$. The convention gap is $O(\lambda_j\lambda_D)$ per node, so it vanishes as the grid is refined. The tutorial already reports both orders (`longitudinal-survival.ipynb` cell 31: -0.0403 death first, -0.0093 readmission first) |
| two-factor retention fits the existing `Mechanism` | **understated**. The plan needs new `Mechanism` fields and a separate $D$ indicator in the container, and at least eight readers of `data.uncensored` change (M1, M2) |
| influence curve keeps its form; no linear-remainder pattern | true for the iterated-mean, hazard, SDR and IPSI paths: a product of the outcome error and the composite retention error, with no regression on an estimated index (LINEAR-REMAINDER-AUDIT pattern absent). The stacked IPW curve needs a third score block (M2) |
| identification conditions (exchangeability and positivity for $D_k$ given $\bar C_k=1$) | consistent with Young et al. as the repo records it (Section 6.1, Eqs. 20 to 23, `references.md:1838-1841`). The plan cites arXiv v3 locators. The local read must re-check equation numbers against *Stat Med* 39(8) |
| laws can deliver witnesses: cause share depends on a covariate that drives the target hazard | true for the study laws. Point law: share `expit(0.1+0.8A-0.3W1)`, hazard `+0.35 W1` (`survival_point.py:69-96`). Longitudinal competing law: share 2 reads `L2`, hazard 2 reads `L2` (`longitudinal.py:497-534,698-723`). The exact-law laws are different modules (B1) |
| `survival_truth(..., eliminate=)` in `datasets/longitudinal.py` | wrong function: it is single-cause. The two-cause law is `make_longitudinal_competing`/`competing_truth` (:726-900) (m1) |
| Part D formula as written | **wrong** (B2) |
| roadmap part (d) points the replay to F16 | not wrong. `roadmap.md:1997` says F16 keeps the bounds and links the replay surface (m5) |
| PR-A can run in parallel with X90 (if3miw) and P1 PR-c | true for code. The engines are disjoint. Doc, ledger and two shared modules collide textually (m4) |

## Findings

### B1. blocker: the part A witness and mutation for the competing-event factor cannot fail on the TMLE engines

Evidence: the exact-law suite fits saturated learners on a law that the sample realises exactly. In
that setting the outcome fit is the oracle and the fluctuation is zero (`tests/unit/test_point_survival_law.py:1-6`,
`_learners` :36-41). The point estimate of `LTMLE`, hazard `LTMLE`, `SDR` and `IPSI` then equals the
g-formula whatever retention enters the clever covariate. So plan 4.4 witness 3 ("the estimate with
the competing-event factor set to 1 minus the truth") is identically zero on those engines.
Mutation (ii) ("drop the competing-event factor: must fail the exact-law check") passes on the point
check for the wrong reason. The plan names no influence-curve check. The repo detects a mechanism
factor through *the influence curve equals the Gateaux derivative* (`test_point_survival_law.py:89`;
`tests/discrete_law_point_survival.py:1-7` builds the EIF by complex-step derivatives "with no
clever covariate and no mechanism product"; `tests/discrete_law_competing.py`). Plan 4.4 also takes
its truth from the *study* laws (`datasets/survival_point.py`, `datasets/longitudinal.py`, by
quadrature). Those laws are sampled, not realised exactly, so they cannot serve as exact-law laws.

Remediation:
- Put the eliminated functional into `tests/discrete_law_point_survival.py` and
  `tests/discrete_law_competing.py` as quotients of cell masses, with $D$ placed before $Y$.
  Derive its EIF by complex step.
- For every engine, assert estimate = g-formula and influence curve = Gateaux derivative.
- Restate witness 3 at the curve level: the Gateaux derivative minus the curve that has the
  $D$ factor set to 1 must exceed a named floor.
- Make mutation (ii), and a new mutation (iv) that counts $D$ twice (composite target in the $C$
  factor times the $D$ factor), fail the Gateaux check.
- Keep the point-level gap for `SequentialIPW`, whose point does read the factor.
- Use the study laws only for the study truth.

### B2. blocker (gates PR-D): the separable-effects functional is mis-stated and fails its own reduction

Evidence: plan section 7 writes
$\sum_k\lambda_j(k\mid a_Y)\prod_{s<k}(1-\lambda_j(s\mid a_Y))(1-\lambda_D(s\mid a_D))$ with the
hazard `LTMLE`'s cause-specific hazards. Those hazards condition only on being at risk at the start
of the node (`hazard.py:7-10`). Stensrud et al. (2022) compose the arms through the $Y$ hazard
conditional on $D_k=0$, which is $h_Y(k\mid a_Y)=\lambda_j(k\mid a_Y)/(1-\lambda_D(k\mid a_Y))$
with the node order $D_k$ before $Y_k$ (`roadmap.md:1340`, $Z_t:=D_t$). The functional is then
$\sum_k h_Y(k\mid a_Y)(1-\lambda_D(k\mid a_D))\prod_{s<k}(1-h_Y(s\mid a_Y))(1-\lambda_D(s\mid a_D))$.
At $a_Y=a_D$ this gives $\lambda_j(k)\prod_{s<k}(1-\lambda_j-\lambda_D)$, the total-effect CIF.
The plan's form gives $\prod(1-\lambda_j)(1-\lambda_D)\ne\prod(1-\lambda_j-\lambda_D)$, so the
exact-reduction check of section 7 would fail, or would be "fixed" towards a different estimand.

Remediation: before PR-D, restate the functional in $h_Y$ and $\lambda_D$, or equivalently as a
smooth map of the fitted $(\lambda_j,\lambda_D)$ at both arms. Derive the clever covariates by the
chain rule through $h_Y$. They are nonzero at $A=a_Y$ for both causes and at $A=a_D$ for $D$. State
the binning order convention for part D as part A states it. Confirm the formula in the source read
(items 3 and 5). The natural-extension verdict stands once the functional is correct: it is a
smooth functional of a finite set of conditional hazards.

### M1. major: the data-layer transform and the two-factor mechanism contradict each other, and the structural change is underestimated

Evidence: plan 4.2 folds an eliminated event into `uncensored` and says "the masks then need no
per-engine change". Plan 4.2 also fits $P(C_t=1\mid H)$ and $P(D_t=0\mid H,C_t=1)$ separately.
After the fold, every reader of `data.uncensored` trains on the composite:
- the censoring learner (`sequential.py:1468`, `stayed = data.uncensored[:, t-1]`)
- the stacked IPW factor (`baselines.py:462-466`)
- pooled censoring (`_pooled_censoring`, :1349)
- `_retains_every_eligible_unit` (:1472)
- the plasmode refit (`validation/_longitudinal_plasmode.py:160,188`)
- mechanism diagnostics (`validation/longitudinal.py:1291`)
- `refute`'s recode (`validation/refute.py:2584`)

A $C$ factor fitted on the composite target, multiplied by the $D$ factor, counts $D$ twice.
`Mechanism` (`sequential.py:349-358`) holds one censoring tuple, one observed tuple, one diagnostics
tuple and one model list per node. A fit with no censoring has `censoring_names == ()` and no
retention factor at all (:466, :1449). Part A on such a fit needs names created, as `with_events`
does (`data.py:2658-2660`).

Remediation: specify the container as two fields:
- `uncensored`, the composite, read by every mask;
- a new `(n, T)` `competing_free` matrix, or a kept `observed` $C$-only matrix.

Fit rows: the $C$ factor fits on `at_risk` with target $C_t$; the $D$ factor fits on
`at_risk & C_t=1` with target $1-D_t$, using `history_design(t, include_current=True)`. Add
`Mechanism.competing`, `competing_observed`, `competing_diagnostics`, `competing_models` and
`no_competing_nodes`. Product: `_cumulative_with_unbounded`, the hazard `cumulative` input and the
truncation replay. List each reader above with its decision. Size PR-A's mechanism work as Opus
work and say so in section 9.

### M2. major: the stacked IPW influence curve misses the competing factor's score

Evidence: with GLM mechanisms, `SequentialIPW`'s curve stacks one projected score block per
estimated factor: treatment and censoring (`baselines.py:438-467`, `_factor` :470-495). Plan 4.2
"Inference" covers the targeted engines only. Without a third block the IPW standard error is wrong.
The point and the Gateaux check of the TMLE engines do not see this.

Remediation: add the $D$-factor GLM block (rows `at_risk & C_t=1`, label $1-D_t$). Extend the
score-equation guard (:484-489) to it. Add an exact-law check that the stacked IPW curve equals the
Gateaux derivative of the IPW functional with estimated GLM factors, as the shipped stacked test
does. Add a mutation that drops the block and must fail it.

### M3. major: the study's misspecified-mechanism control cannot show bias on the TMLE rows

Evidence: plan 4.5 says the "competing-event factor fitted without the covariate that drives the
share must show its bias". `LTMLE` and `SDR` are doubly robust in the composite retention. With the
flexible outcome learners of the study, a wrong $D$ factor moves the variance, not the bias. The
control as stated fails on the gated rows, or it is read as a pass for the wrong reason.

Remediation: declare three cells.
- $D$ factor wrong and outcome model wrong (both misspecified by design) must show bias.
- $D$ factor wrong with a correct outcome model must show no bias (the double-robustness witness).
- The IPW reporting row with a wrong $D$ factor shows the bias of the factor alone.

Compute each cell's bias, and the power to see it, in the design test.

### M4. major: the inventory of refusals and compositions is incomplete; the E-value would silently accept an eliminated fit

Evidence: `_select_time_to_event` (`evalue.py:492-543`) admits any risk ratio of two static
regimens of a `TimeToEvent` fit, on the reading that the risk "is a point-treatment risk of the
binary outcome $1(T\le t)$" (:466-473). An eliminated fit with one remaining cause reports
`risk_regimen[...]` names, so it passes. Its bias bound covers unmeasured A-Y confounding only, not
an unmeasured common cause of $D$ and $Y$. Elimination needs no such cause (plan 4.1). That is a
well-posed composition that returns an answer to a narrower question. Plan 4.3 also omits:
- `refute`'s held-history generated outcomes (`refute.py:2507-2670`)
- the plasmode validation (`_longitudinal_plasmode.py`)
- learned regimens (`learned.py:1118`)
- `truncation_curve()`
- the longitudinal MSM
- variable importance
- the targeted bootstrap

Remediation: refuse the E-value on an eliminated fit, naming the missing $D$-$Y$ term (F16), and
add a pre-fit test. Then add a table in 4.3 with one row per consumer: compose (with a test) or
refuse (with a test).

### M5. major (gates PR-C): the replay is not yet a law on the support, and its zero-strength check contradicts the censoring redraw

Evidence: the shipped replay perturbs the observed table, and at zero strength it reproduces the
estimate exactly (`validation-methods.md:1527-1529`). A hazard-logit shift that lowers a hazard
removes an observed event. The unit is then at risk at later nodes, where the data hold no events,
and no covariates on the wide layout (`with_events` sets them to `nan`, `data.py:2637-2650`).
Redrawing censoring for a unit that was censored can retain it past its observed follow-up. Both
cases need *fitted* hazards as the generating law, which plan section 6 does not state. Redrawing
every later censoring indicator from the fitted model changes the data at zero strength, so the
plan's own check "zero strength reproduces the original estimate" fails. Calibration reads each
baseline covariate "against each moved node and the outcome" (:1531-1532). On a survival outcome
the strength is on the hazard-logit scale, and no matching association measure is named.

Remediation: the design note must:
- define a coupled replay. Draw $U$ for each person-node conditional on the observed indicator,
  keep the observed data wherever the perturbation does not reach, and use fitted hazards and
  censoring only beyond observed follow-up. Redraw censoring only on rows whose history changed.
- state the replayed law as that mixture.
- define the survival calibration scale (for example, a pooled logistic of the event among at-risk
  person-nodes).
- keep the zero-strength identity.

Until the note passes review, mark part C's readiness as "design pending", not "natural extension".

### M6. major: the docs list misses a page whose statement becomes false, and its test

Evidence: `docs/examples/longitudinal-survival.ipynb`, cell 29: "`cleverly` refuses that change
because it alters the question, so the code recodes the columns by hand" (cells 30 and 31 build
the composite by hand). `tests/unit/tutorial_semantics/longitudinal_survival.py:194-381` pins that
cell. Plan 4.6 also omits:
- `longitudinal-tmle.md:1653` (refusal table) and :2487 ("Neither row covers ... an eliminated competing event")
- `docs/references.md:1832-1842` (the Young entry links X56 part (a), and X56 links appear at :2645-2661)
- `docs/examples/index.md:112`
- `validation-methods.md` (the new eliminated-fit replay refusal)
- the API pages for `eliminate=` and `competing_learner=`
- the two refusal tests that must change: `tests/unit/test_refusals.py:121-123` and `tests/e2e/test_ltmle.py:1017-1019`

The plan does not say whether the X56 heading survives once (a) leaves. Its anchors are linked from
`references.md` and `hard-stop-review.md`.

Remediation: add these items to 4.6. Rewrite notebook cells 29 to 31 to call `eliminate=`, keeping
the order-convention dropdown, and re-execute with `scripts/execute_notebook.py`. Run the
tutorial-semantics test with `-m slow`. Decide the fate of X56: keep (b) and (c) under X56, or move
them to X91 and update all eight links.

### m1. minor: wrong truth function and law name

Plan 4.4 and 4.5 name `survival_truth` and "the longitudinal survival law". The two-cause law is
`make_longitudinal_competing` with `competing_truth` (`datasets/longitudinal.py:726-900`). It has
two nodes, so its horizons are 1 and 2. Name the correct function and law.

### m2. minor: the test-only composite switch is unnecessary library surface

At the saturated exact law, the product of the $C$ and $D$ cell-mean fits equals the cell-mean fit
of the composite. The workaround reduction therefore holds without a switch. With non-saturated
learners the two are different estimators, and a switch would not make them equal. Drop the
switch and state the reduction at the exact law only.

### m3. minor: the part F refusal text cannot land in PR-A

Plan section 8 puts "the audit's reason" into the DR-TMLE refusal in PR-A, but item 6 is pending.
Keep the current text in PR-A, and change it in the PR that follows the read.

### m4. minor: the conflict table omits shared docs, the ledger and two modules

PR-A, X90 and P1 PR-c all edit `docs/roadmap.md`, `scope-and-refusals.md`, `evidence.md`,
`validation-grid.md`, `references.md` and `tests/prose-report.md`. P1 also lists
`estimators/serialize.py` and `_summary/vocabulary.py` (P1-plan.md file list). PR-A touches the
same two modules for serialization and the X89 summary wording. The code paths are disjoint, so
PR-A is safe to start in parallel. Add these files to section 9 and a "merge main and refresh the
prose ledger before the PR" step.

### m5. minor: the "wrong pointer" claim is overstated

`roadmap.md:1997` links the replay surface and says F16 keeps the bounds. Add an F13 link; do not
describe it as a correction.

### m6. minor: the competing factor's option semantics are unspecified

Say how the $D$ factor behaves under `hazard_pooling="pooled"` (pooled across nodes, or node-wise),
`ratio_trim=` and `node_bounds`, and whether positivity diagnostics report the factors separately
and as a product.

### m7. minor: mutation (iii) fails by exception

"Leave the eliminated cause in `cause_event`" while censoring the unit violates the container check
that per-cause events add up to the event (`data.py:2652-2655`). The mutation then raises instead of
missing the truth. Specify it as a transform mutation that keeps the $D$ unit in the node-$t$ risk
set with a zero event, so that it differs from mutation (i), or drop it.

### m8. minor: part B checks

- "Variance falls below the full-$g$ fit" needs a deterministic criterion: the plug-in IC variance
  on one exact sample, or a declared Monte Carlo cell.
- Scoring candidates by the untargeted loss gives every candidate the same score, because the
  untargeted $Q$ does not depend on $g$. Choose a law whose true selection is not the first
  candidate, so that the tie-break visibly changes the selection.
- Say how `curve()` and `rmst()` read points that come from different per-horizon selections.

### n1. nit

`IPSI` (Kennedy) and `SDR` are not TMLEs. Under the TMLE-first rule, state their role: they inherit
through the data layer at no extra cost, and `SDR` is a gated study row.

### n2. nit

`estimator.py:790` is 791.

## Checks with no finding

- **Theory, part A:** estimand, identification, order convention, influence curve and remainder
  are correct (beyond M2).
- **Linear-remainder audit:** no exposure in parts A, B and D.
- **Part B:** inference stays points under the `plugin_` names (F18). The joint selection across
  horizons is refused.
- **Scope:** no choice trades statistical quality for study time.
- **Study sizing:** $R\approx2{,}400$ per calibration cell and primary $n\ge1{,}000$ are flagged
  for the pre-queue design review. Runtime comes from a smoke.
- **Sources:** each locator the plan uses agrees with what the repo records. The plan correctly
  waits on items 1 and 3 to 6.
