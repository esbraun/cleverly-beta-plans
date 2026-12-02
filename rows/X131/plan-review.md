# X131 Part A plan review (rev 1)

**Verdict: amend then implement.**

Read: plans commit `3af35e8` (merge of #1253; `rows/X131/plan.md` identical to `409c584`), code at
cleverly-tmle `86ae852d`. Reviewer: adversarial statistician and code review, 2026-12-02.

Counts: **0 blocker, 5 major, 8 minor, 4 nit.**

None of the majors touches the storage, `_pit.py` or report design, so implementation can start
once the plan text is amended. M1, M2 and M5 change the study section, which must be settled before
P0 and the declaration. M3 and M4 change section 4's tests.

Scratch scripts cited below are in `/tmp/claude-0/x131-review/` (`power.py`, `power2.py`, `m1.py`,
`wilson.py`, `witness.py`), run with `/home/user/cleverly-tmle/.venv/bin/python`.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `ContinuousSurvivalRecord` at `engine.py:224-336`; `retention_at_time` docstring `:305-311` is `Ŝ_c(min(T̃,u_M)^-)` at the received arm, out of fold when cross-fitted | correct |
| block loop `engine.py:1546-1601`; `total = dlam.sum(axis=1)` `:1590`; retention `:1597-1599` | correct in substance; lines drifted (`own` 1546, `total` 1588, retention 1599-1601) (N1) |
| grid's last time `u_M` at `engine.py:1394` | grid built at `:1398` (`grid = np.unique(T[last >= T])`) (N1) |
| `censor_time = T − shift` for event rows, `engine.py:1489-1491` | correct (`:1490`); the censoring risk set at `u` drops event rows at `u`, so `Ŝ_c(u^-) → P(C ≥ u)` and `Ŝ_c(u) → P(C > u)` (ties go to events) |
| curves are read on the walk's jump-bounded initial hazards | correct: `hazards.bounded_jumps(lo, hi)` in the block loop; censoring jumps clipped to [0, 1] |
| `p1`, `retention_before` already stored out of fold | correct (`HazardSource.add` predicts each fold's rows from that fold's model, `_chunked.py:1093-1145`) |
| `_Initial` at `:1838`; `_target` copies record arrays | correct (`:1780` copies `retention_at_time`) |
| `ContinuousSurvivalNuisances` returned at `diagnostics.py:333`; `nuisance_report` `:308-338` | correct |
| `calibration()` at `plotting/_diagnostics.py:358`; in-sample precedent `:385-395` | correct. The refusal itself is in `_refuse_unread`, `:1052-1058`, which the plan does not name (m4) |
| matrix refusals at `test_plotting_result_matrix.py:1093`, `:1118` | correct. Also `:901` (`continuous_survival_settings_study`), `:1131`, `:1143`, and the test at `:1961-1965` (m4) |
| `_continuous_survival_item` `assessment.py:4841`, fallthrough `:4879-4881` | correct |
| `VERDICT_EVIDENCE` `_interpretation.py:2102`, `VerdictEvidence` `:910` | correct |
| `_support_rows.py:8225` `learner-assessment-point` | it is an `EXEMPT_STUDIES` entry whose reason says it "licenses no row". This study licenses `VERDICT_EVIDENCE` rows, so its reason must say that (N3) |
| `CoxHazard("interaction")` has only treatment products, `cox.py:227-229` | correct |
| sensitivity refusals `_continuous_survival_family.py:96-106` | correct (`_BY_OPERATION`, `:97-107`) |
| default fit is cross-fitted, `engine.py:537` | correct |
| no new kind in `KINDS` (`_capability_sweep_support.py:3739`) | correct: no new option, estimator or result class |
| nuisance-learners.md sections "Checks of one fit's learners", "What the checks do not establish" | exist (`:343`, `:385`) |
| continuous-time-survival.md Assessment row at `:445` | it is at `:451` (m6) |
| 2.1 interval-form exactness, survival run, ties counted as events | correct (re-derived; see check 2) |
| 2.1 censoring run: observed censoring `[G(T̃), G(T̃^-)]`, event row `[0, G(T̃^-)]` | correct, and it matches the engine's shift |
| 2.1 administrative cut, both runs | correct as stated (`min(T, u_M^+)` in the censoring run), but the implementation trap is untested (M4) |
| 2.2 the null is the fitted curves' calibration; `√n(b̄ − m̄_n) → N(0, Σ*)` | correct. "Can sit on either side" is incomplete for efficient fits (M5) |
| 2.3 null-centred Wald, pseudo-inverse well defined | correct: `d = mean z_i` lies in the range of `Σ z_i z_iᵀ`, and `W ≤ n` |
| 2.3 merge asymptotics: the partition converges to a fixed one | correct; the finite-sample selection is real (m1) |
| 2.4 IPCW identity, competing-cause form | correct; the engine's `retention_at_time` is `Ĝ(T̃^-)` for `T̃ ≤ u_M` |
| linear-remainder check does not apply | confirmed: no interval ships, and the time-t table is descriptive with no interval |
| Wilson pass probabilities | all recomputed and match (check 6) |
| family-wise 0.9994 / 0.959 | match (independence product; the two runs in one cell are positively dependent, so this is a lower bound) |
| γ, γ_c can be set by P0 for exact-law power near 0.9 | **false for INT** and for the `γ_c L1 L2` part of CW (M1) |
| sources locators (Haider, Andres, Mogensen, Gerds and Schumacher abstract) | match sources files, except the Austin censoring assumption (m5) |

## Findings

### M1 (major). The omitted-interaction laws cannot reach the power gate with a global PIT at n = 2000

Evidence. Approximate exact-law power: fit main-terms `CoxHazard` on 30,000 rows (the limit fit),
read the censored PIT on an independent 60,000 rows with the cut at the 80th percentile of observed
time, take the noncentrality `λ = 2000 · dᵀΣ̂⁻¹d` (B = 10, unmerged), and set
`power = P(χ²_9(λ) > χ²_{9,0.95})`. The laws follow plan section 5 (Weibull k = 1.5, about 45%
censored in the reading). `power.py`:

```
C    g=0.0  survival: nc=0.3  power=0.060   censoring: nc=0.9 power=0.080   (noise floor ~0.3)
INT  g=0.3  survival: nc=0.7  power=0.075
INT  g=0.5  survival: nc=1.8  power=0.119
INT  g=1.0  survival: nc=3.1  power=0.177
NPH         survival: nc=26.5 power=0.972
CW   g=0.5  censoring: nc=7.8 power=0.441
```

`power2.py`, three fresh test samples each:

```
INT 1.0  survival nc: 1.7, 1.8, 1.4
INT 2.0  survival nc: 1.9, 2.1, 2.5
CW  0.0  censoring nc: 6.8, 7.0, 6.4   (shape term only, no L1*L2)
CW  0.5  censoring nc: 5.9, 6.5, 6.8
CW  1.0  censoring nc: 4.9, 4.9, 5.6
NPH      survival nc: 22.5, 20.9, 22.6
```

The noncentrality saturates near 2 as γ grows (γ = 2 is four times the `L1` main effect), so
power stays below about 0.2. Power 0.9 at df 9 needs λ ≈ 16, so n would have to be about 15,000.
This is the blind spot that Haider's global form and Zhao et al. (Theorem 1, cited in scope) warn
about. A main-terms Cox fit under an omitted `L1·L2` term is close to the law given the reduction
`g(x) = 0.5 L1 + 0.3 L2 + …`, and that law is globally calibrated. Austin et al. saw the same
(sources-2, Section 5.4, p. 2728). In CW the `γ_c L1 L2` term adds nothing (λ falls as γ_c rises),
and all the detection comes from the non-proportional `L2` term. NPH is detectable.

So D2 and D5 cannot reach their gate (Wilson lower limit ≥ 0.75) at any reasonable γ. P0's
instruction to set γ "for an exact-law power near 0.9" has no solution, and escalating γ produces
extreme laws (the 30,000-row Cox fit already warned of non-convergence at γ = 1). Both cells would
be spent on a known outcome.

Remediation.
- Compute the INT and CW exact-law power in the design test now, not in P0.
- Turn D2 and D5 into declared readings that document the blind spot. Expected rejection is about
  0.1 to 0.2. Their result is evidence for the 2.5 caveat "a curve equal to the true law given a
  reduction of the covariates passes", and they motivate Part B.
- Gate detection on NPH (D1, D4) and on CW's non-proportional censoring term (D3, D6). Describe CW
  as a non-proportional censoring law. If the interaction stays in CW, say it adds nothing.
- Scope.md (Eric-approved) asks for "detection on the two wrong laws". Put this change to Eric as a
  decision card before the declaration.

### M2 (major). The verdict scope is vacuous on events and unbounded on censoring

Evidence. Plan section 1 item 6 and section 5 "Registration" license `n ≥ 2000` and "at least the
study's events per merged group". The merge rule closes a group only at ≥ m events, and a short
final group joins a neighbour. Every reading therefore meets that clause by construction, so it
bounds nothing. Nothing caps the censored share or the event share. Yet the plan's own pilot reads
0.070 at 89% censoring with true curves (2.3 table), and the 90% variant runs only in P0. F3's escape
threshold is 0.055 in the table and 0.06 in Q4. Only Q4 adds the scope exclusion.

Remediation.
- Use the existing `CalibrationScope` axes (`_interpretation.py:640-720`):
  - `event_share_range` set to the range the gated F cells cover, applied whatever F3 reads (not
    only on F3's escape);
  - `causes = {1, 2}`;
  - `cross_fitting` cross-fitted only;
  - `n_min = 2000`;
  - `coarsened = True`.
- Pin `bins = 10` and the module constant `m` in the rule. A `censored_pit(result, bins≠10)`
  reading prints `passed=None` with the reason "the verdict is calibrated at 10 bins".
- Settle one F3 threshold before the declaration (0.055 or 0.06, not both).

### M3 (major). The out-of-fold witness (section 4 item 2) cannot fail

Evidence. A Cox partial likelihood and its Breslow baseline depend on the order of the times only. A
perturbation of row i's own time that keeps the order leaves the **in-sample** `Ŝ(τ_i^-)` unchanged,
so the "changes it in an in-sample fit" half of the witness fails. A perturbation that crosses
another time moves `τ_i` across a training jump, so the cross-fitted value changes too. Either way
the witness does not separate held-out from leaked curves. `witness.py` (in-sample
`CoxHazard("main")`, n = 300, row i's event time moved by 0.3 of its smallest gap):

```
in-sample S(tau_i-) before / after an order-preserving perturbation of row i's time: 0.39629034655321826 0.39629034655321826
```

Remediation. Use a perturbation that leaves `τ_i` in place. With a frozen fold plan, change the
outcomes (event status, or times by an order-changing amount) of other rows in row i's own fold, or
flip row i's own event status. The cross-fitted `survival_before_time[i]` and
`retention_at_time[i]` must stay bit-identical, and the in-sample values must change by more than a
named floor. Test both the survival and the censoring arrays.

### M4 (major). The "before" and "through" readings, and the cut in the censoring run, have no witness that can fail

Evidence.

1. On continuous data, a held-out row's own time is not a jump of its out-of-fold curve, because the
   training folds have no event or censoring at that time. So `survival_before_time ==
   survival_through_time` and `retention_at_time == retention_through_time` for every row with
   `T̃ < u_M`. An implementation that swaps the `own` and `through` indices therefore passes a
   "direct recomputation" witness and `retention_through_time ≤ retention_at_time` on the small
   cross-fitted Cox fit of item 2.
2. For a row with `T̃ > u_M`, both runs must read the curve **at** `u_M` (`S(u_M)`, `G(u_M)`). The
   reused `retention_at_time` holds `Ŝ_c(u_M^-)` for those rows (`own = min(searchsorted(left), M−1)`
   at `engine.py:1546`, and the `:305-311` docstring), and `survival_before_time` would hold
   `S(u_M^-)`. Reading them is the natural bug. It moves a bin mean only when the curve jumps at
   `u_M`, and mutations (a)-(e) do not include it.

Remediation.
- Add mutations (f) "past-cut row read at `G(u_M^-)` in the censoring run" and (g) "past-cut row read
  at `S(u_M^-)` in the survival run". The finite law of item 1 must put an atom of `T` and of `C` at
  the cut, so that each one moves a bin mean by more than 1e-3.
- Run the record witness of item 2 on data with tied times across folds (times rounded to a coarse
  lattice), and assert `before > through` strictly on a named share of rows, so an index swap fails.
- Item 1's answer: mutations (a)-(e) can each move a bin mean on a purely discrete law, given these
  conditions:
  - (a) needs jumps that straddle a bin edge;
  - (b) and (d) need `P(T = C) > 0` at event times;
  - (e) needs mass past the cut.

  State those conditions in the test's law.

### M5 (major). The size cells cannot see the Wald and merge machinery's own size; 2.2's "either side" understates

Evidence. For a correctly specified model and an efficient fit, the projection argument gives an
asymptotically conservative rejection rate. Cox with the Breslow baseline under CAR is efficient,
and an MLE is too. The argument runs as follows:
- `E_θ c(O; θ) = 1/B` for every θ in the model.
- Hence `∇m = −Cov(c, score)`, and `b̄ − 1/B ≈ (P_n − P)(c − Π[c | score])`.
- That variance is at most `Var(c)`, which the Wald uses.

The plan's pilot (0.03 to 0.05 with cross-fitted exponential MLE) fits this. So F1-F3 measure a
rejection rate pushed below nominal by estimation, and that can mask the Wald and merge's own
over-rejection: the plan's true-curve pilot shows 0.102 unmerged and 0.070 merged at high censoring.
The registered scope covers every learner, which the nuisance standard requires, including
inefficient root-n fits where the masking is absent. Nothing in the study measures the test's size
under its own null.

Remediation.
- Add oracle-curve size cells: the true `S`, `G` evaluated on each draw's grid, through the shipped
  `_pit.censored_pit` code path, on laws C, Cc and Ch, R ≥ 3000, each with its own seed stream,
  gated like F1. They need no fits and cost seconds.
- In 2.2, replace "can sit on either side" with the projection statement: conservative for efficient
  correctly specified fits, either side otherwise.
- Docs print both rates.

### m1 (minor). Merge rule wording and its finite-sample selection effect

The rule says "a final short group joins the one above it", but the walk runs upward, so the final
group is the top one and has nothing above it. Write "below", and pin it in item 3.

The partition depends on the same event rows whose mass it tests. Closing a group at its m-th event
puts that group's upper edge at an event, which biases the group's mass up by about one event's
worth. In the lowest group, whose expected count is near m, that is not small against the group's
standard deviation. It vanishes as the counts grow, so 2.3's asymptotic argument stands. The F cells
see the effect only if their laws exercise the merge.

Remediation: name the effect in 2.3. P0 and the declared run record each fit's number of merged
groups and the event count in the lowest group, and the design test checks that the F laws merge in
most fits. This answers the row check: the effect is real at finite n, and the study can see it only
if the merge is exercised.

### m2 (minor). Ch and the censored share are ill-defined; D-cell size readings lack a reading rule

The horizon is t80, the 80th percentile of observed time, so 20% of rows are cut at `u_M`. "About
75% censored before `u_M`" would then leave at most 5% events, about 100 at n = 2000.

Remediation:
- Define the censored share as the report's own quantity, including administratively cut rows, and
  give each law's expected event count.
- For the ungated D-cell size readings (R = 1000), declare the reading before the run. Theory says
  each run's null holds whatever the other curve's model, because it needs only `C ⊥ T | x`. So a
  Wilson lower limit above 0.075 is a defect suspect, routed like a red cell.

### m3 (minor). Either run rejecting raises a `warning`; the combined false-warning rate is not stated

Two readings each at 5% give up to about 10% false warnings on a correct fit. Read P(either rejects)
in the F cells, print it in the docs, and state it beside the assessment rule (or decide on a
Bonferroni split before the declaration).

### m4 (minor). The code and test list misses files the change must touch

- `plotting/_diagnostics.py:1052-1058` (`_refuse_unread`): the refusal to remove.
- `tests/unit/test_plotting_x100_continuous.py:473-474` and
  `tests/unit/test_plotting_result_matrix.py:1961-1965`: both pin the refusal.
- The matrix entry at `:901`.
- The sweep fixtures are in-sample (`_capability_sweep_support.py:3319-3347`, `cross_fit=False`), so
  the matrix exercises only the withheld path. Add a cross-fitted plot test (p-value in the
  subtitle, merged groups shaded).
- `tests/tiers.py`: the new design test joins a tier list (CLAUDE.md), within
  `tests/ci-budget.json`.
- Section 6 answers:
  - `calibration(regimen=, horizon=, cause=)` on a continuous-time survival source: refuse, or draw
    the `RiskCalibration` table.
  - `censored_pit()` on any other result: an explicit refusal, with "not derived" for
    `longitudinal` and `continuous_longitudinal` (Part C).
  - `result.data is None`: a hand-built result needs a withheld reason.
- `u_M` is not on the record. Store it, or derive it from `τ`, rather than re-deriving the grid.

### m5 (minor). Austin's censoring assumption is a derivation, not the paper's statement

Plan section 0 and Q2 say Austin et al. "need censoring independent of the event given the
predicted risk alone". sources-2 says "The paper states no censoring assumption" and marks this as a
**[derivation]**. Label it as this row's reasoning in both places.

### m6 (minor). Docs list gaps

Add:
- `docs/user-guide/plots.md` (`:28`, `:42-47`, which say a continuous-time fit's calibration plot
  refuses);
- `docs/examples/exact-event-times.ipynb:698` ("`nuisance_models` … ran and have no pass or fail");
- the `calibration` docstring line "Bins are descriptive: no interval is drawn" (the PIT panel
  prints a p-value).

Correct the Assessment-row locator to `continuous-time-survival.md:451`. The `continuous-time-longitudinal.md:225` row is
unchanged (Part C), and the grep found no other stale references.

### m7 (minor). The time-t table has no guard on extreme weights or tied deciles

`1/Ĝ(T̃^-)` is unbounded, while the walk floors `π Ŝ_c`. Report the largest weight per bin and the
share of event rows with `Ĝ(T̃^-)` below the fit's `weight_floor`. Give a rule for tied decile edges:
a model with few distinct predicted risks collapses bins.

### m8 (minor). The pilot behind the merge and `m = 10` is not reproducible from the plans repo

The section 2.3 pilot ran from `/tmp` scripts. Commit them under `rows/X131/` beside the
`dcal_*.py` files, so P0 "reproduces" something that can be inspected.

### N1 (nit). Line drift

`engine.py` `:1394` is `:1398`, `:1590` is `:1588`, and `:1597-1599` is `:1599-1601`.

### N2 (nit). The cut is described as deterministic, but `u_M` is data-dependent

`u_M` is the largest observed time ≤ `last`. The reading equals a deterministic cut at `last`,
because no observed time lies in `(u_M, last]` and the grid curves are flat there. Say that, and
report `last`.

### N3 (nit). The `EXEMPT_STUDIES` reason must say what this study licenses

Following the `learner-assessment-point` pattern, the reason must say the study licenses
`VERDICT_EVIDENCE` rows `censored_pit/*` and no support row.

### N4 (nit). M1's gate is loosely specified; the clusters clause should be dropped explicitly

M1's gate "rejection ≥ 0.90" does not say whether it is a point estimate or a Wilson limit, and the
"0.97" is not computed. `m1.py` gives λ ≈ 1,210 (survival run) and ≈ 2,000 (censoring run) at
n = 2000, so the power is about 1 either way. Scope's "the fit's clusters" does not apply, because a
continuous-time fit has none (`engine.py:2417-2420`). Say so.

## Checks

1. **Code claims.** Every cited file:line was opened. See the table; the gaps are in m4, N1 and N3.
2. **Theory.**
   - 2.1 is exact for steps, ties and mixed laws, in both runs. The censoring run's `G(t^-) =
     P(C ≥ t)` matches the engine (event rows leave the censoring risk set at `T − shift`).
   - Rows check, cut in both runs: valid in both runs when the censoring run reads the past-cut rows
     at `G(u_M)` (equivalent to `min(T, u_M^+)`, so a censoring exactly at `u_M` with `T > u_M` stays
     an observed censoring) and the survival run at `S(u_M)`. The reused array gives `G(u_M^-)`
     (M4).
   - 2.2: correct; refine per M5.
   - 2.3: correct, with the finite-sample caveat in m1.
   - 2.4: correct, including the competing-cause form.
   - Linear-remainder check: confirmed not applicable.
3. **Sources.** The locators match the sources files, except m5.
4. **Scope.** Extensions are built from standard steps (an indicator reduction, a finite partition,
   a fixed-dimension Wald). The cause-specific PIT is correctly not offered. A refusal for other
   result types is missing (m4). No choice trades quality for study time.
5. **Tests.**
   - Mutations (a)-(e) can move bin means on a discrete law under the conditions in M4. Two are
     missing (M4).
   - The out-of-fold witness cannot detect leakage (M3).
6. **Studies.**
   - Wilson pass probabilities recomputed (`wilson.py`). The output matches the plan:

     ```
     size R 3000: 0.9999 / 0.9931 / 0.8965 at 0.05/0.055/0.06;  R 2000: 0.9957/0.9448/0.7326;  R 1000: 0.8894 at 0.05
     power R1000 Wilson lower>=0.75: 0.967 at 0.80, 1.0 at 0.85
     family 0.9994 (size 0.05), 0.9595 (size 0.055)
     ```

   - INT is undetectable (M1).
   - The censoring-wrong law is detected through its non-proportional term only (M1).
   - n = 2000 and one horizon at t80 are sensible for NPH and CW; the definitions need fixing (m2).
   - F3: fix the threshold and scope (M2).
   - D-cell size readings need a rule (m2).
   - An oracle size cell is missing (M5).
7. **Plots and assessment.** The KINDS claim is correct. The matrix entries and the missing option
   answers are in m4.
8. **Docs.** See m6.
9. **Open questions.**
   - Q1: agree. The in-sample histogram with no test is right on the merits. An in-sample efficient
     fit makes the test conservative, and an adaptive one makes the histogram optimistic, so neither
     reads the held-out null. The point-treatment precedent agrees.
   - Q2: agree. Correct the Austin attribution (m5).
   - Q3: agree, with `m` a module constant pinned by the design test, and `bins ≠ 10` unlicensed
     (M2).
   - Q4: one threshold, and the event-share scope cap in every case (M2).
10. **Nuisance standard.** The plan ships no learner (point 1). The study reads the shipped
    `CoxHazard("main")` for hazards and censoring, as correct and as deliberately wrong arms, and a
    main-terms logistic treatment model. Both are a study's declared learners, and the tool is
    validated like an estimator on laws where a model is known to be wrong (studies.md, last bullet
    of "Nuisances in estimator studies"). No scope axis reads a learner (point 2). No learner is
    certified (point 3), provided the docs present the measured size as the tool's on correctly
    specified fits and never as Cox "passing". The nuisance-learners.md text leads with the
    principle (point 4). No finding.

Rows checks:
- **Jump-bounded curves:** they do not matter for the test. The bound acts at the received arm while
  the row is at risk only under tied event times, and the bounded curve is the one the TMLE used,
  while the raw curve could go negative. No finding.
- **In-sample decision:** right (Q1).
- **Merge selection:** real at finite n and asymptotically negligible; it is visible to the study
  only if the laws exercise the merge (m1).

## Remediation (plan rev 2)

| finding | adopted / rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| M1 | adopted | 5 (laws, cells), 2.5, 9 Q5 | - (INT/INTc are readings; CW is a non-proportional censoring law; decision card to Eric, plan proceeds on the recommended option) |
| M2 | adopted | 1 items 3, 6; withheld list; 5 registration; 9 Q4 | - (single F3 threshold 0.055) |
| M3 | adopted | 4 item 2 | - |
| M4 | adopted | 1 item 1; 4 items 1, 2 | - (mutations (f), (g); atoms at the cut; lattice-tied record witness) |
| M5 | adopted | 2.2; 5 (oracle cells O1-O3) | - |
| m1 | adopted | 2.3; 4 item 3; 5 P0 | - |
| m2 | adopted | 1 item 2 (censored share); 5 (Ch by event share; D-size reading rule) | - |
| m3 | adopted | 1 item 5; 5 | - |
| m4 | adopted | 1 items 1, 3, 4; 3; 4 items 4, 5; 6 | - (`grid_end` stored on the record) |
| m5 | adopted | 0; 9 Q2 | - |
| m6 | adopted | 7 | - |
| m7 | adopted | 1 item 7; 4 item 7 | - |
| m8 | adopted | 2.3; scripts committed as rows/X131/wald_*.py | - |
| N1 | adopted | 1, 2.1, 3 | - |
| N2 | adopted | 2.1 | - |
| N3 | adopted | 3 | - |
| N4 | adopted | 5 | - |
