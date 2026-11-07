# X91 plan: survival targets across the estimators

Revision 1, 2026-11-07. Planning thread: cloud thread 9h4v0k ("Plan survival estimands row"),
plans branch `claude/project-thread-9h4v0k`. Base: cleverly-tmle main fd2bfb5e (after #562).
X91 is TRACKER row 40 and PRIORITIES.md rank 5 (tier 2, after X92 and X93). It takes in X56.

Status of the sources: paper hosts are blocked in the cloud. The first-hand reads run in a local
session against `X91-research-brief.md` and land as `X91-sources.md`. Section 9 lists what each
part waits on. Part A needs no new source: the roadmap and the hard-stop review already record
its published support (Young et al. 2020), and its estimator is the shipped censored TMLE.

## 1. The ask and the reading

Eric, 2026-11-05 03:06Z: survival estimands on as many current algorithms as possible.
2026-11-07 03:31Z (TMLE first): "the point of the library is to provide tmle estimators. users
will expect included methods are tmle related." 03:42Z: "lets do more work in parallel as
possible".

Reading: X91 adds survival targets that change what a trial or observational survival analysis
can answer, on the TMLE engines first. A non-TMLE engine gets a target only where it already
serves as a baseline and the extension costs nothing extra (part A on the sequential
g-computation, IPW and parametric g-formula baselines, which inherit it through the data
layer). The parts are ordered by value to the four audiences (trials first) and by readiness.

## 2. What ships today (code survey at fd2bfb5e)

| engine | survival | competing risks (total effect) | eliminated competing events | notes |
| --- | --- | --- | --- | --- |
| `LTMLE`, iterated mean | yes | yes | refused (`_REFUSED["eliminate"]`, `longitudinal/estimator.py:790`, `DIFFERENT_ESTIMAND`) | `_pseudo_outcome`, `longitudinal/sequential.py:3596` |
| `LTMLE`, `survival_model="hazard"` | yes, held baseline treatment | yes, cause-specific hazards | refused | `longitudinal/hazard.py`; clever term `_clever_observed` :1214 |
| `SDR`, `IPSI` | yes | yes | refused | reuse `_pseudo_outcome` and the masks |
| `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula` (baselines) | yes | yes | refused | `longitudinal/baselines.py:582-704`, `longitudinal/gformula.py:1237-1255` |
| `CTMLE` | no | no | no | point `CausalData` only; `methods.py:1655` "collaborative TMLE has no longitudinal derivation" (F5) |
| `DRTMLE` | no | no | no | `methods.py:1785` (F5) |
| `AdaptiveIPTW` | no | no | no | `methods.py:134` |
| `StructuralNestedMean` | refused, `structural.py:159` | refused | - | g-estimation |
| `simulated_confounding` | refused for survival, competing, repeated and censored fits (`sensitivity/_simulated_confounding_longitudinal.py:52-67`, F13) | | | |
| E-value | ships for the risk ratio of two static regimens of a `TimeToEvent` fit (`sensitivity/evalue.py:466-558`) | | | longitudinal bounds stay with F16 |

Results already give every engine the risk at each horizon, the cumulative incidence of each
cause, RMST (`LongitudinalResult.rmst`, estimator.py:2270) and the all-cause incidence.

## 3. Parts

| part | target | engine | readiness | PR |
| --- | --- | --- | --- | --- |
| A | risk under eliminated competing events (X56 a; roadmap part a) | every longitudinal engine, through the data layer | published support, no new source | PR-A |
| B | collaborative TMLE for a time-to-event outcome with a baseline treatment (roadmap part b) | `LTMLE(survival_model="hazard")` on a held design with a collaborative selector | published support; waits on source item 1 | PR-B |
| C | simulated common-cause replay on censored and survival fits (roadmap part d; F13 (b) and the censoring stop) | `simulated_confounding` | natural extension; design in section 6 | PR-C |
| D | separable effects with baseline covariates (X56 b; roadmap part e) | hazard `LTMLE` on a held design | published identification; waits on source items 3 and 5 | PR-D |
| E | separable effects with time-varying common causes (X56 c) | iterated-mean `LTMLE` | source audit (items 4 and 5); ships only if the audit finds a published efficient influence curve with a TMLE or a standard derivation of one | PR-E or a refusal |
| F | `DRTMLE` on a `TimeToEvent` design (roadmap part c) | `DRTMLE` | source audit (item 6) | refusal kept unless the audit finds a source |
| - | `AdaptiveIPTW` survival, structural nested failure-time model (roadmap parts c and f) | non-TMLE | recommended drop (decision card, 2026-11-07) | none; refusals kept |

The longitudinal sensitivity bounds (omitted-variable bound, longitudinal E-value, censoring
missingness tilt) stay with F16, which keeps the theory gap. The roadmap pointer of part (d) to
F16 is wrong for the replay: the code and docs cite F13. PR-A fixes the pointer.

## 4. Part A: risk under eliminated competing events

### 4.1 Estimand and identification

Young, Stensrud, Tchetgen Tchetgen and Hernán (2020), Sections 5, 6.1 (Eq. 23) and 8.1 (locators
as the roadmap and `hard-stop-review.md:136` record them; the local read re-checks them against
the *Stat Med* version). The target is the risk of cause $j$ by horizon $t$ under the regimen and
an intervention that prevents every eliminated cause. The eliminated cause becomes a censoring
event. Identification needs, beside the regimen's own conditions, sequential exchangeability and
positivity for the eliminated cause given the measured history:
$Y^{\bar a, \bar d = 0}$ independent of $D_k$ given $(\bar L_k, \bar A_k, \bar D_{k-1}=0, \bar C_k = 1, \bar Y_{k-1} = 0)$, and
$P(D_k = 0 \mid \cdot) > 0$. The contract and the summary state both in plain words ("prevented
deaths would have the same relapse risk as similar patients who did not die"), and say that no
data check can verify them.

**Within-node order.** The node layout puts the censoring indicator of node $t$ before the event
of node $t$ (`data.py` masks: censoring index `time`, event index `time - 1`; `TimeToEvent`
binning, `longitudinal-tmle.md:733-760`). Part A places the eliminated cause $D_t$ after $C_t$
and before $Y_t$, the order of Young et al. (their $C_{k+1}, D_{k+1}, Y_{k+1}$). On a binned
time-to-event design a unit has one event, so the order decides only which risk set node $t$'s
target hazard uses. The identified hazard of cause $j$ at node $k$ is
$\lambda_j(k)/(1 - \lambda_D(k))$ in terms of the observed cause-specific hazards, not
$\lambda_j(k)$. The docs state the convention and that it vanishes as the grid gets finer.

### 4.2 Design

- **Declaration.** A new `eliminate=` keyword on `TimeToEvent`, `LongitudinalTreatment` and
  `LongPanel`, taking the cause labels to prevent. It sits on the design because it changes the
  estimand, and every engine then reads it. The low-level `ltmle()`, `sdr()`, `ipsi()`, `gcomp()`,
  `ipw()` and `gformula()` functions accept the same keyword, replacing the `"eliminate"` refusal
  key at `estimator.py:790` (no compatibility alias; the key leaves `_REFUSED`).
- **Data layer.** `LongitudinalData` gains `eliminated: tuple[str, ...]` and a method that returns
  the transformed container: the eliminated causes leave `cause_event` and `cause_labels`, and a
  unit whose event is an eliminated cause at node $t$ becomes censored at node $t$ and event-free.
  The masks (`RegimenMasks`, data.py:3635; `following`, :2814; `at_risk`, :2789) then need no
  per-engine change. When one cause remains, the fit is a single-cause survival fit and `curve()`
  and `ratio()` work. When two or more remain, it stays a competing-risk fit over the remaining
  causes.
- **Mechanism: two factors per node, not one composite.** The node's retention becomes
  $P(C_t = 1 \mid H_t)\,P(D_t = 0 \mid H_t, C_t = 1)$, one model per factor. The censoring
  learner and options (`censoring_learner`, pooled censoring, node bounds, `ratio_trim=`) keep
  their meaning for $C_t$. The competing-event factor gets its own learner keyword
  (`competing_learner=`, default the censoring learner) and its own positivity diagnostics,
  because a failure of positivity for prevented deaths is a different warning from sparse
  follow-up. A single composite model is consistent too, but it hides which factor is extreme
  and mixes two scientific mechanisms in one regression; it is not the better choice. The
  factor product enters `_cumulative_with_unbounded` (sequential.py:457-470) and the hazard
  path's censoring retention $G_k$.
- **Engines.** Iterated-mean `LTMLE`, hazard `LTMLE`, `SDR`, `IPSI`, and the three baselines read
  the transformed container. Each gets one exact-law test (section 4.4). The hazard path refits
  only the remaining causes' hazards; the eliminated cause's hazard is now a censoring factor.
- **Known mechanisms.** A declared censoring mechanism (if any) covers $C_t$ only; the
  competing-event factor is always estimated. A declared value for it is refused before any fit.
- **Results.** Parameter names carry the elimination (`risk_regimen=..., cause=relapse,
  eliminated=death` or a `_eliminated` head; the exact form follows `_level_head`, estimator.py:891).
  The summary (X89 vocabulary) says "risk of relapse if deaths were prevented". Serialization
  stores `eliminated`. RMST and `incidence_total` follow from the remaining curves.
- **Inference.** The influence curve keeps its form with the extra factor in the denominator.
  The linear-remainder pattern (AGENT-BRIEF) does not arise: no reduced regression on an
  estimated index is fitted; the remainder is the product of the outcome and retention errors,
  as for censoring today.

### 4.3 Refusals (pre-fit, each with a test)

- `eliminate=` on a fit with no competing causes, an unknown label, or every cause eliminated.
- A declared mechanism for the competing-event factor.
- `eliminate=` with `StructuralNestedMean` (already refuses survival) and with the point engines.
- `simulated_confounding` on an eliminated fit until PR-C lands (it refuses censored fits anyway).

### 4.4 Exact-law checks and controls

- **Truth.** `survival_point.py` and `datasets/longitudinal.py` draw an all-cause hazard and a
  cause share, so $\lambda_j = h\,s_j$. New `point_survival_truth(..., eliminate=...)` and
  `survival_truth(..., eliminate=...)` compute the eliminated risk from
  $\lambda_j/(1-\sum_{d \in E}\lambda_d)$ by the existing quadrature. The cause share must depend
  on a covariate that also drives the target hazard, so that ignoring the competing-event factor
  biases the estimate (both laws already let the share depend on history; the test asserts the
  gap).
- **Nonzero witnesses.** At the declared law, three gaps above a named floor: eliminated risk
  minus total-effect cumulative incidence; eliminated risk minus $1 - \prod(1 - \lambda_j)$ (the
  wrong within-node order); and the estimate with the competing-event factor set to 1 minus the
  truth.
- **Mutation controls.** (i) Place $D_t$ after $Y_t$ (unit stays in node $t$'s risk set): must
  fail the exact-law check. (ii) Drop the competing-event factor from the retention product:
  must fail. (iii) Leave the eliminated cause in `cause_event`: must fail.
- **Reductions.** With no event of the eliminated cause in the sample, the eliminated fit equals
  the total-effect fit of the remaining cause bit for bit (up to rtol 1e-12). A user-built
  composite censoring column (the documented workaround) reproduces the eliminated point estimate
  on every engine when the composite single model is forced (a test-only switch).

### 4.5 Study `eliminated-competing-events` (Python gate; comparator pending)

Design follows the shipped survival studies; the pre-queue Opus design review fixes the numbers
before declaration.

- Laws: the point-treatment survival law (two causes, binary treatment, visit dropout) and the
  longitudinal survival law (time-varying $L_2$ caused by $A_1$, driving $A_2$, the hazard and
  the cause share).
- Estimators: iterated-mean and hazard `LTMLE`, `SDR`; the baselines as reporting rows only.
- Horizons: two per law, as in the registered survival studies (25a found horizon-3 SE
  conservativeness at small n; reuse its reading).
- Cells: bias and calibration per estimator and horizon at a primary $n \ge 1{,}000$ (2,000 as
  in `point-treatment-survival`), R sized for pass probability at least 0.90 under perfect
  calibration (about 2,400 per calibration cell by the AGENT-BRIEF rule; recomputed in the
  design test). A misspecified-mechanism control: competing-event factor fitted without the
  covariate that drives the share must show its bias.
- Comparator (pending, local, never blocking): R `lmtp` 1.5.4 TMLE with the composite censoring
  column, and R `ltmle` with `gcomp=TRUE` reference, on the same draws.
- Runtime: expected cloud-sized (under 24 hours on the runner); the declaration records the
  budget from a smoke.

### 4.6 Docs

`longitudinal-tmle.md` (new section "Eliminated competing events": estimand, conditions, order
convention, mechanism factors), `scope-and-refusals.md` (remove the `eliminate` refusal, add the
new refusals), `hard-stop-review.md` F3 (a) moves to shipped, `evidence.md` and the
implementation validation grid rows, a short user-guide passage on the survival page with a
worked call (data scientist reader, plain words), `docs/roadmap.md` (X56 (a) leaves; X91 section
rewritten to the parts here; part (d) pointer to F13). Prose ledger per CLAUDE.md.

## 5. Part B: collaborative TMLE for a time-to-event outcome

Source: Stitelman and van der Laan (2010), *Int J Biostat* 6(1), Art. 21 (pending read, item 1).
What the plan assumes from the roadmap and the published abstract, to confirm in the read: a
hazard-based TMLE of the treatment-specific survival at a horizon (Moore and van der Laan 2009),
with the treatment and censoring mechanisms chosen collaboratively from a sequence of nested
candidates by the cross-validated penalized log-likelihood of the targeted hazard.

- **Home.** `LTMLE(survival_model="hazard")` on a held baseline-treatment design (`TimeToEvent`),
  because that path already targets the hazards with the clever covariate of the source
  (`hazard.py:1214`). A new collaborative selector drives which treatment and censoring
  covariates (or learners) feed $g$ and $G$. It reuses the strategy vocabulary of the point
  `CTMLE` (`greedy`, `ordered`, `discrete`, `learners`) where the source supports it; a shared
  selector core is factored out of `ctmle.py:_Selector` (:3803) only if it removes duplication
  without changing point C-TMLE results (A/B replay of the point C-TMLE studies must be
  bit-identical).
- **Target of the selection.** One selection per horizon and contrast (`ctmle_estimand`
  analogue: the arm risks or the risk difference at the horizon), as the source targets one
  time point. A joint selection across horizons is new theory and is not offered.
- **Inference.** Points, with the `plugin_` spread names and no interval claim, the same as every
  shipped C-TMLE selector path (F18). The source's IC-based standard error ignores the
  data-adaptive selection; the library withholds that claim for the point C-TMLE and does the same
  here. If the read shows a stated condition that covers the selection, the plan is revised
  before implementation, not silently widened.
- **Competing risks.** Ships only if the read confirms the loss is a sum over hazard factors, so
  a cause-specific version is a finite sum of the same loss (a natural extension); otherwise
  refused pre-fit with the reason. Part A composes: the eliminated cause's factor is one more
  censoring factor the selector may choose covariates for.
- **Refusals.** Time-varying treatment or covariates (no source), known mechanisms (as point
  C-TMLE), `targeting="one_step"` across horizons, cross-fitting beyond what the point C-TMLE
  supports.
- **Checks.** Exact reduction: with the candidate sequence fixed at the full covariate set, the
  collaborative fit equals the hazard `LTMLE` fit. A selection witness: a law with an
  instrument-like covariate (affects treatment, not the hazard) where the collaborative fit
  leaves it out of $g$ and its variance falls below the full-$g$ fit; a mutation that scores
  candidates by the untargeted loss must change the selection.
- **Study `survival-ctmle`.** Bias and spread against hazard `LTMLE` on a near-positivity-violation
  law with an instrument (the source's simulation setting, if the read gives it), primary n at
  least 1,000; points only, so no calibration cells, and the plugin spread is reported, not gated.
  Comparator: the source's own code is not packaged; none is planned. A missing comparator does
  not block.

## 6. Part C: simulated common-cause replay on censored and survival fits

The two stops say why it is refused: an additive shift or flip of an absorbing process is not a
law on its support, and a flip of a treatment node breaks coarsening at random at a later
censoring node that reads it. The replay is a validation tool (auxiliary under TMLE first) that
analysts use on the TMLE fits.

- **Survival outcome.** The latent acts on each node's discrete hazard on the logit scale (a
  shift of the event-node log-odds among those at risk), not on the outcome. The replayed
  process stays absorbing, so it is a law on the support. For competing risks it acts on each
  cause's hazard logit with a declared per-cause strength (default: the all-cause hazard, shares
  unchanged).
- **Censoring.** After the treatment nodes are redrawn, each later censoring indicator is redrawn
  from the fitted censoring model given the redrawn history, so coarsening at random holds in the
  replayed law by construction. The latent does not enter censoring (the replay measures
  confounding, not informative censoring; informative censoring stays with F16 (d)).
- **Theory status.** Each step is standard (a declared law, a redraw from fitted conditionals,
  the same refit), so this is a natural extension for a replay that claims no bound. The
  implementation thread writes a short design note first and gets an Opus medium review before
  code, because the surface has seven ordered stops and its calibration rules must still read
  one fit.
- **Checks.** Zero strength reproduces the original estimate on every outcome kind; a law where
  the latent is a real omitted cause shows movement in the known direction; mutation: a replay
  that leaves censoring unredrawn must fail a CAR check on the replayed data.
- **Docs.** `validation-methods.md` stop table loses the `outcome_kind` (survival, competing) and
  `censoring` rows; repeated outcomes stay refused (F13 keeps them) unless the same design covers
  them, which the design note decides. F13 (b) in `hard-stop-review.md` updates.

## 7. Parts D and E: separable effects

Separable effects need a user-declared decomposition of the treatment into the component that
acts on the event of interest ($A_Y$) and the component that acts on the competing event
($A_D$), with the dismissible-component conditions, which no data check can verify.

- **Part D (baseline covariates, $Z_t := D_t$).** The identified functional (Stensrud et al.
  2022, Section 5.2, formula (5)) combines the cause-$j$ hazard under arm $a_Y$ with the competing
  hazard under arm $a_D$:
  $\sum_{k \le t} \lambda_j(k \mid a_Y, W)\prod_{s<k}(1-\lambda_j(s\mid a_Y,W))(1-\lambda_D(s\mid a_D,W))$
  times the competing-event survival in the same interval per the node order, averaged over $W$.
  This is a smooth functional of the cause-specific hazards that the hazard `LTMLE` already fits;
  its clever covariates follow by the chain rule on the hazards. The Wang et al. estimator
  (item 5) is read to confirm the efficient influence curve and whether it is a TMLE; if Wang et
  al. give a one-step, cleverly targets the same curve with its hazard fluctuation (TMLE first).
  API: a `separable=` declaration on the regimen pair, `(a_Y, a_D)`, on a `TimeToEvent` design
  with competing causes; the result reports the separable risks and the separable direct and
  indirect contrasts.
- **Part E (time-varying common causes).** Ships only if the audit (items 4, 5) finds a published
  efficient influence curve and the TMLE form needs only standard steps; else a pre-fit refusal
  names what is missing.
- **Checks.** At $a_Y = a_D$ the separable risk equals the total-effect cumulative incidence
  (exact reduction); nonzero witness of the cross-arm term at $a_Y \ne a_D$; mutation: swap the
  arms of the competing hazard.
- **Study `separable-effects`.** The point survival law with a declared decomposition whose truth
  is exact; bias and calibration of the separable risks and contrasts, sized as in 4.5.

## 8. Part F and the dropped parts

- `DRTMLE` on a `TimeToEvent` design: the shipped DR-TMLE needed a linear-remainder correction
  (RM40). Its survival form ships only if item 6 finds a published derivation; otherwise the
  existing refusal (`methods.py:1785`) gains the audit's reason and its pre-fit test, in PR-A.
- Recommended drop (decision card posted 2026-11-07): `AdaptiveIPTW` survival and the structural
  nested failure-time model, both non-TMLE. Their refusals stay and point to `LTMLE`; X91's
  roadmap section records the drop.

## 9. Order, parallel work and dependencies

| PR | waits on | parallel with | shared files |
| --- | --- | --- | --- |
| PR-A | nothing; can start now | X90, P1 PR-c, X92 | `longitudinal/data.py`, `sequential.py`, `hazard.py`, `baselines.py`, `gformula.py`, `estimator.py`, `study.py` (design classes only), docs |
| PR-C | design note review | PR-A after it merges (both touch the refusal tables) | `sensitivity/_simulated_confounding_longitudinal.py`, `validation-methods.md` |
| PR-B | source item 1; PR-A merged (hazard path) | PR-C | `hazard.py`, new `longitudinal/collaborative.py`, `methods.py` |
| PR-D | source items 3, 5; PR-A merged | PR-B if the hazard-path edits are in separate functions | `hazard.py`, `study.py` |
| PR-E / F | source items 4 to 6 | - | - |

Tier-1 conflict check: X90 (point estimators, `estimators/`, its own module) and P1 PR-c (EP
curve, `estimators/ep.py`, learned-rule value) do not touch the longitudinal engines. `study.py`
and `methods.py` are shared; PR-A edits only the longitudinal design classes and the longitudinal
method kwargs, in their own sections, so the merges do not collide. X92 (plotting) adds a
separate layer. So PR-A can start as soon as this plan merges, in parallel with tier 1.

Each PR: implementation (Sonnet medium for PR-A's mechanical parts; Opus medium for the mechanism
factor and the hazard path), Opus medium implementation review, pre-queue Opus design review of
its study, run-only Sonnet runner thread, registration, merge on green.

## 10. Definition of done

Every part that ships has exact-law checks with a nonzero witness of each new term, the mutation
controls above, a registered Python study that passes, docs per CLAUDE.md, and roadmap rows
removed. Every part that stays refused has a pre-fit refusal test whose text names what is
missing. R comparator runs follow in later PRs.
