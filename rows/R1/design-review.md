# R1 design review: riesz-point, riesz-direct, riesz-weak-overlap (before the run)

Reviewed 2026-11-30 at r1-studies `dec58808` (engine `1ebf76f6` merged in), plan rev 8. The
drafts are read-only here. The probes live in
`/tmp/claude-0/-home-user/44130b25-8157-5682-98f0-be5f8d175359/scratchpad/dreview/` (`truths.py`, `point.py`, `direct.py`, `rate.py`,
`covleg.py`, `covc.py`, `wo.py`, `cond.py`, `cond2.py`, `emp.py`, `probe_union.py`,
`tails_probe.py`). They read the committed pilots and made about 2,600 small fits in total.
The design tests pass: 85 passed.

## Verdict: queue after fixes

The laws, truths, controls and sizing primitives are sound, and no study needs a redesign. Three
items block the queue:

- the failure accounting of the new families is not declared, and the shared rules that would
  apply instead read the wrong statistic;
- the weak-overlap response gate validates a study-only diagnostic whose thresholds were fitted
  on the same law, not the flag the library ships;
- the owner has not decided on the control-variate leg, and if he declines, neither calibrated
  study can be sized (the plan's "re-size" fallback does not exist).

The other items are should-fix: the false-red chance stated for `riesz-direct`, the coverage
leg's centre, the red-cell text, the plan's R and the budget of `riesz-weak-overlap`. None of
them moves a law or a control. The fixes cost about 3-4 CPU-h of pilot work.

Counts: **3 blockers, 5 should-fix, 5 nits.**

## Gated cells

Pass probabilities are at the declared R. "Predictive" carries the pilot's own uncertainty; "plug-in"
reads the pilot as the truth. "Smallest cell" is the smallest arm (observed rows) in one
outer training fold at the cell's n.

### riesz-point (R = 3,200)

| cells | gate | pass probability | control power | smallest cell |
| --- | --- | --- | --- | --- |
| A-both, D-both `ate`, `rr` at n = 2,000 (4) | calibration, control-variate leg | per row at least 0.9995; family 0.999 (CV ratios 1.004, 1.005, 0.985, 0.986; bootstrap SD 0.0025-0.0048; half-width at R 0.004-0.008). Coverage leg on the pilot's own coverage: 0.998, 0.998, 0.970, 0.998 | C-invalid: CV ratio 0.058; power 1 | control arm about 815 |
| `oracle_condition` (5 rows, gated) | `Var(phi)/var_eff` within 0.005 | false fail below 1e-13 (tolerance is 7.7-9.1 SEs at 6.4M rows) | the two mutations and `0.96 var_eff` read about 40 SEs off | n/a |
| `union_bias` positives: A-both, A-Qwrong, A-gwrong, D-both, D-alphawrong x 5 estimands x n = 1,000-4,000 (75) | standardized bias interval inside 0.25 | about 1 each. Probe at n = 1,000: A-gwrong and D-alphawrong `|b|` at most 0.016 SD (800 draws, SE 0.035); A-both and D-both at most 0.037 (300 draws). Pilot A-Qwrong at most 0.069 | n/a | control arm 407 (n = 1,000; 33-column dictionary) |
| `union_bias` controls C-bothwrong-A and -D x `ey1`, `ey0`, `ate` at n = 4,000 (6) | must lie wholly outside 0.25 | n/a | exact limit at least 0.92 SD, so the lower bound is at least 0.87: power about 1 | control arm about 1,630 |
| `coverage_floor` A-Qwrong (15) | exact 99% lower bound at least 0.90 | at least 0.9996 (lowest: `ey1` n = 2,000, pilot 0.941) | none (none declared) | as above |
| `paired_separation` D-Qwrong (9) | UB of `|raw bias|` below `tau_e` | joint 0.995 (0.968 at R = 2,000). Binding cell `ey1` n = 1,000: UB/tau 0.75; alone, ignoring the 0.97 pairing correlation, 0.983. Every other cell 0.53 or less | n/a | control arm 407 |
| C-additive detection (9) | LB above `L_e / 2` | n/a | 1.0 (C mean / `L_e` 0.94-1.05) | as above |

Family-wise, with the estimator correct: about 0.99, so the chance of at least one false red is
about 1%. The plan's 4.3% is now stale.

### riesz-direct (R = 4,000)

| cells | gate | pass probability | control power | smallest cell |
| --- | --- | --- | --- | --- |
| D-sieve calibration at n = 4,000: DL-point, DL-mar, DL-mtp P-smooth, DL-na (4) | calibration, control-variate leg | 0.996, **0.975**, 1.0, 0.998; family **0.969**. My independent normal approximation of the SE leg: 0.999, 0.976, 1.0, 1.0. **Coverage leg read from the pilot's coverage instead of the normal-theory centre: 0.53, 0.99, 0.82, 0.84** (finding S2) | C-invalid DL-point: CV ratio 0.075; power 1 | DL-mar control arm observed about 1,120 |
| `oracle_condition` (5) | as above | false fail below 1e-13 (7.6-14 SEs at 16M rows) | as above | n/a |
| `root_n_and_efficiency` bias, 3 laws x 3 rungs (9), and `ladder_bias` DL-mtp (3) | standardized bias inside 0.25 | plug-in about 1. Predictive from the 200-draw representer pilot at n = 1,000 and 2,000: 0.962-0.998, product **0.88** | n/a | **DL-mar n = 1,000 control arm observed about 281 (about 140 per `W3` cell; `FLEX` 16 columns per cell at k = 0)** |
| `root_n_rate`, spread and reported-SE slope per law (6) | 99% slope interval inside [-0.625, -0.375] | spread: DL-point 0.985, **DL-mar 0.861** (pilot slope -0.552, pilot SD 0.039), DL-na 0.970, predictive; plug-in at least 0.9999. Reported SE: about 1 | n/a | as above |
| `representer_level` D-sieve, DL-na arms (2) | UB of mean error below 0.20 | 1.0 (0.128 and 0.158; SD 0.018 and 0.029) | R-additive (2): certain, because the floors 0.263 and 0.309 exceed 0.20 on every draw | treated arm about 1,970 |

Family-wise: plug-in about 0.97, predictive about **0.70** (calibration 0.969 x bias 0.88 x
rate 0.82). The plan states 0.968, which counts only the calibration family.

### riesz-weak-overlap (R = 3,200)

| cells | gate | pass probability | control power | smallest cell |
| --- | --- | --- | --- | --- |
| `coverage_floor` moderate, analytic and direct (2) | LB at least 0.90 | 1.0 (1,200 draws: 0.958, 0.951) | none | n/a |
| `diagnostic_response` (4): severe at least 0.80, moderate at most 0.10 | firing rate's exact interval | 1.0 (severe 200 of 200 on both arms; moderate 0 of 1,200 and 6 of 1,200, and 4 of the 1,000 held-out draws) | see B2: separation by construction | severe control arm about 545 |
| `oracle_condition` moderate (2) | as above | about 1 (9.1 SEs) | as above | n/a |

Family about 1. Across the three studies, the chance of at least one designed false red is
about 4% plug-in and about 31% predictive.

## Checks

1. **Laws.** Every truth and efficient variance was recomputed independently. `truths.py`
   re-derives the laws from the plan's formulas with its own Gauss-Legendre quadrature, split at
   the kink, and the results match `_riesz_laws` to 6 digits:
   - NA: ATE 0.164005, V 1.052007;
   - DL-point: 0.153333 and 1.098924; DL-mar: V 1.533545;
   - WO moderate: V 1.080757; WO severe: V 3.222892;
   - DL-mtp P-smooth: 1.631391 and V 1.936061, supremum 2.000.

   On 8 x 2e6 fresh rows, `Var(phi_coded) / var_eff` is 0.9993 ± 0.0003 (NA), 0.9997 ± 0.0005
   (DL-point) and 0.9999 ± 0.0003 (DL-mar).

   Positivity, as the plan states: NA has g in [0.091, 0.937] (1/(1-g) at most 15.9), DL has g
   at least 0.107 and pi at least 0.525, and the DL-mtp ratio is at most 2.0 (P-cap 2.4).

   Rows per arm and fold are adequate at every gated rung. The smallest are DL-mar at n = 1,000
   with 281 observed control rows per training fold, and WO severe with 545.
2. **Controls.** Their power is in the tables. Every control fails by a wide margin (C-invalid
   at 0.06-0.08 against 0.93; the both-wrong controls at least 0.87 against 0.25; detection 1.0;
   R-additive certain). The coverage floors have no failing control, and none was planned.
3. **Ladder.** The smallest gated rung (n = 1,000) leaves at least 281 rows for a 32-column
   `FLEX` or representer block. The n = 500 rows of `riesz-point` are reporting only.
4. **Pass probabilities.** See the tables. Every calibration cell passes with probability at least
   0.90 on the control-variate leg, but see S1 and S2.
5. **Something to measure.** No check is saturated or reads a constant weight. Two near-vacuous
   gates exist: the response gate (B2) and the union-half-2 cells (N1).
6. **Comparator.** `riesz-point` carries `pending_reference` with a reason; the other two carry
   none. No property cell reads a reference, so nothing gates on it.
7. **Declaration.** Publication policy `gated` on all three. The red-cell text is present but
   paraphrased (S3). The failure accounting is missing (B1).
8. **Nuisances.** The study follows "Nuisances in estimator studies":
   - the correctly specified GLM arms gate;
   - `FLEX` is the declared adaptive arm, and its limit error is reported (`outcome_limit` rows);
   - the representer-level gate reads the library's own direct representer, which is an
     estimator part, not a user nuisance;
   - no row's support key, label or learner field reads a learner, and `CONFIGURATION` names the
     learners as information only.
9. **R = 3,200 for riesz-point.** See S4. It is legitimate.
10. **The CPU of riesz-weak-overlap.** See S5. The measured cost is twice the plan's.
11. **mypy.** The new modules add no errors. With `--follow-imports=silent`, the 16 Riesz study
    and design-test files are clean. The errors that appear with normal following are all in
    pre-existing modules reached through `tests.studies.evidence`:
    `canonical_mtp_pricing_censored.py`, `evidence/red_cells.py` and
    `continuous_survival_variance*.py`.

## Findings

### Blockers

**B1. The failure accounting for the new families is undeclared, and the shared rules that
would apply instead read the wrong statistic.** The fix changes the declaration (the rules are
part of it), not R.

Evidence:
- `riesz_point_properties.PROPERTY_RULES` covers only `union_bias`, the direct study's covers
  only `ladder_bias`, and the weak-overlap study's is `()`.
- `property_failures.apply_accounting` turns every row of a family with no rule red on any lost
  replicate. That covers `paired_separation` (9+9 cells), `coverage_floor` (15 + 2) and the
  diagnostic response.
- `interval_calibration` falls through to the shared `calibration_rule`, whose clauses judge the
  **empirical** SE ratio. The verdict is now written on the control-variate leg, so a single lost
  draw would re-judge a passing direct row on a leg that reads 0.95. Its family probability on
  that leg is 0.09 at R = 4,000 (`emp.py`), so the row goes red for the wrong reason.
- `root_n_and_efficiency` falls through to `_root_n_rule`. Its coverage-floor and SE-sanity
  clauses are ones the module's verdict (bias only) dropped.

Why it blocks: a loss cannot be ruled out. The pilots completed about 16,400 fit units with no
failure (95% bound 1.8e-4 per unit), and the runs draw 19,200 (point), 52,000 (direct) and 9,600
(weak overlap). One loss without these rules forces a new declaration and a rerun.

Smallest fix: before the declaration commit, add `PROPERTY_RULES` entries for these families:
- the control-variate calibration clause, with its candidate set over the estimate only (`L` is
  recomputable from the seed: plan 5.1, harness items 1-5);
- `paired_separation`, as a pair clause that reads both cells;
- `coverage_floor` (`floor_judge(0.90)`), and `diagnostic_response` as a proportion clause;
- an override of `root_n_and_efficiency` with the bias clause alone.

Add a test that drops one replicate per family and checks the verdict.

**B2. The weak-overlap response gate validates a study-only statistic whose thresholds were
fitted on the same law.** The fix changes the declaration (the gated statistic).

Evidence:
- The gate reads `tools.overlap_statistics` (max/median, share above 20, Kish share of
  `|alpha|`). Its thresholds are the midpoint between the pilot's moderate 0.995 quantile and its
  severe 0.005 quantile, on the same law and n. Separation is therefore built in, and the gate
  can fail only if the code drifts.
- The library ships a different flag, `riesz/diagnostics.py` `Tails.extreme` (Kish share of
  `w|omega|` below 0.1, or one row's leverage above 0.05). That flag is what a user reads in
  `nuisance_models().representer_frame()`. No repeated-sampling cell tests it; the fast-suite
  test `test_the_tail_diagnostic_moves_with_the_overlap` reads one draw per law.
- The published claim ("the extreme-representer diagnostic fires at severe overlap and stays
  quiet at moderate", plan 5.5) would therefore describe an instrument the library does not ship.

A probe (`tails_probe.py`, 16 draws per rung) shows the shipped flag would pass:
- severe: 16 of 16 on both arms (median leverage 0.21 and 0.32);
- moderate: 0 of 16 (largest leverage 0.029);
- weak: 0.81 and 0.56.

Smallest fix: write `any(stage.diagnostics.tails.extreme)` into each row and gate the response
on it with the same floor (0.80) and ceiling (0.10). Keep the three study statistics as reported
columns. Size it by refitting the committed pilot draws (200 severe and 1,200 moderate, about
0.6 CPU-h).

**B3. The queue waits on the owner's decision on the control-variate leg, and the plan's
fallback does not exist.** Text only; nothing changes if the owner approves.

Evidence: plan 5.1 says that if the owner declines, "the R of 5.7 is re-sized". On the empirical
leg the families reach (`emp.py`):

| study | R = 3,200 / 4,000 | R = 12,000 | R = 40,000 |
| --- | --- | --- | --- |
| point | 0.38 | 0.66 | 0.78 |
| direct | 0.09 | 0.31 | 0.51 |

The ceiling is 40,000, so no R sizes either study.

Smallest fix: state in the plan that a decline means a redesign of the calibration cells (or a
conservative reading under "Red cells"), not a re-size, and hold the declaration until the
decision.

### Should-fix

**S1. The stated false-red chance of riesz-direct counts only the calibration family.** The fix
changes the declaration's designed chance; R changes only if the re-size moves it.

Evidence: no design test computes the pass probability of the 12 bias cells or of the 6
`root_n_rate` rows, though all of them gate.
- With the pilot's uncertainty, the bias cells multiply to 0.88. The smallest is DL-na at
  n = 1,000 (0.962), read from 200-draw pilots.
- The DL-mar spread slope reads 0.86: the pilot's n = 1,000 spread is 1.12 efficient SDs.
  It fails only above about 1.19.
- The study's predictive chance of a false red is about 30%, against the stated 3.2%. Plug-in
  it is about 3%.

Smallest fix:
- extend the representer pilot (it fits the full D-sieve) to 1,200 draws at n = 1,000 and 2,000
  for the four laws, about 1.9 CPU-h at the measured 0.55-1.1 s per fit;
- add design tests that compute the bias-cell and rate-row probabilities;
- restate the family's chance, plan 5.7 included.

**S2. The coverage leg is sized from the normal-theory centre alone.** The fix restates the
designed chance; a fresh run may be wanted first.

Evidence:
- `family_probability` centres coverage at `Phi(1.96 r - b) + Phi(1.96 r + b) - 1`, about 0.943
  for DL-point.
- The pilot reads 0.932 (1,118 of 1,200), which passes the exact band at R = 4,000 with
  probability 0.53-0.58. The leg passes only when the observed coverage is at least about 0.930.
- The model is well supported: per-draw SE CV 0.012-0.043, error kurtosis 2.9-3.05, and the
  SE-dispersion-adjusted centre equals the plain one to 0.0007 (`covc.py`). Over the four laws,
  the pilot sits 0.004 below the centre (-1.25 SE).
- Even so, a coverage red on DL-point is the most likely single red. Under "Red cells" it would
  read as a defect suspect, since the upper end at 0.932 is 0.942, below 0.95.

Smallest fix: report both readings in the design test. Either confirm DL-point coverage on
2,000 fresh draws at n = 4,000 (about 1.2 CPU-h; guide "Coverage readings"), or declare the
risk.

**S3. The red-cell text is a paraphrase, and for the direct rows its finite-sample branch can
never be reached.** The fix changes the declaration's text.

Evidence:
- The drivers' "verbatim" text says "its coverage is consistent with 0.95". The guide now
  reads "the upper end of its coverage interval is at or above 0.95", and adds the optional
  conservative reading.
- The direct rows' control-variate interval is about [0.958, 0.982] at R = 4,000 (ratio 0.97,
  half-width 0.010-0.014), so it never contains 1. Any direct calibration red is therefore a
  defect suspect by rule, although rev 7 has already diagnosed the shortfall as second order.

Smallest fix: paste the guide's text verbatim. Have the declaration state, for the owner, that a
direct-row red is a defect suspect, and name the diagnosis that closes it (the paired analytic
twin and `shrink.py`).

**S4. Lowering riesz-point's R to 3,200 is legitimate, but the plan and the R floor are not
written down.** The fix updates the plan text; R stays 3,200.

Evidence:
- Rev 8 pre-declared the n = 1,000 extension and the re-size from 2,400 draws.
- I reproduce the paired gate at 0.968 (R = 2,000) and 0.995 (3,200), and calibration at 0.966
  (2,000) and 0.999 (3,200). The extension's own draws read +0.0020 against +0.0037 earlier, a
  difference of about 1 SE.
- Lowering R makes no positive easier to pass, and the controls keep power about 1.
- The floor of 3,200 is justified only in a driver comment and `R_FLOOR` in the design test.
  Its premise holds: the unpiloted union arms read at most 0.04 SD in my probe.
- Plan rev 8 still states 12,000 (Summary, 5.1, 5.2, 5.7 and the false-red paragraph), 63 CPU-h
  and "about 0.957".

Smallest fix: plan rev 9 records the re-size, the floor and its reason, the run at about 17 CPU-h
(19 s per replicate), and the false-red chance (about 0.99 pass).

**S5. riesz-weak-overlap costs twice the plan.** Budget only; the declaration does not change.

Evidence:
- The pilot measures 7.06 CPU-s per replicate (moderate 1.01, weak 1.31, severe 4.74), against
  3.7 in the smoke, so the run is about 6.3 CPU-h against the 4 budgeted.
- Severe direct fits have a heavy tail: median 2.9 s, p99 27.6 s, maximum 48.7 s.

Smallest fix: budget about 8 CPU-h out of the contingency, and shard so that the severe draws
spread across runners.

### Nits

- **N1.** The union-half-2 cells (A-gwrong, D-alphawrong) pass on the correct parametric `Q`
  alone. In the probe their bias equals A-both's to four decimals, so a broken representer or
  targeting would also pass. They show only that a wrong representer does not damage a correct
  `Q`; the record should say so.
- **N2.** `riesz-direct` also gates the reported-SE slope rows, which the plan does not list (pass
  probability about 1). `EFFICIENCY_BOUNDS` holds DL-point's value only, and no verdict reads it.
- **N3.** D-both and D-Qwrong (and the paired arms) refit the same representer. That costs CPU
  only; the docstring calls the representer shared.
- **N4.** DL-mtp P-smooth picks `c1` at the grid's lower edge in every fit. This is accepted (rev 7)
  and reported in `c1_edges`; the record should state it.
- **N5.** The `oracle_condition` rows gate with tolerance 7.6-14 SEs at the run's sizes. That is
  fine; the record should state that their false-fail chance is negligible and that the
  mutations miss by about 40 SEs.

## Rev 9 remediation

Plan rev 9 folds these into the body. Study fixes are r1-studies `0a160bf9` and `ea45bc9c`.

| item | decision | fix (study code) | plan section |
| --- | --- | --- | --- |
| B1 | adopted | Every computed family declares a lost-replicate rule in `PROPERTY_RULES`. riesz-point: `bias_role_rule(["union_bias"])`, `cv_calibration_rule` (a lost draw's `L` is regenerated from its seed), `coverage_floor_rule()`, `separation_rule()`. riesz-direct: `bias_role_rule(["ladder_bias"])`, `cv_calibration_rule`, `bias_only_rule("root_n_and_efficiency")`, `level_rule()`, with the shared rate rule for `root_n_rate`. riesz-weak-overlap: `coverage_floor_rule()`, `response_rule()`. A synthetic lost draw per family is tested | 5.1 "Failure accounting and harness work" |
| B2 | adopted | The response gate reads the shipped `Tails.extreme` flag. The study tail statistics move to a reported column (`study_firing_rate`). The flag fires on 200/200 severe draws on both arms, and on 0/1,200 (analytic) and 14/1,200 (direct) moderate draws. Both gates pass with probability 1.0 | 5.5 "Gates" |
| B3 | adopted (text). The owner's decision is pending | The design tests pin the empirical-leg probabilities | 5.1 "Calibration statistic": a decline is a redesign, not a re-size. Empirical families: riesz-point 0.405 at 3,200 (0.689 at 12,000, 0.804 at 40,000); riesz-direct 0.110 at 4,800 (0.292, 0.501). The declarations wait for the decision |
| S1 | adopted | The representer pilot is extended to 1,200 draws at n = 1,000 and 2,000. Bias and rate are sized jointly (0.979) and multiplied by calibration (0.985), giving 0.965 at R = 4,800. 4,800 is the first step to reach 0.95: 4,000 gives 0.937 and 4,400 falls short. The DL-mar spread slope binds | 5.3 "Representer pilot", "R = 4,800"; 5.7 |
| S2 | adopted (risk declared) | 1,200 fresh DL-point draws at n = 4,000 cover 0.941 (99% CI 0.921-0.957). They are a check only. Both readings are reported. On the pilot's coverage the family would read 0.413 (first 1,200 draws) or 0.603 (pooled) | 5.3 "The most likely single red"; 5.7 |
| S3 | adopted | The guide's red-cell text is pasted verbatim, with the owner note for direct rows | 5.1 red-cell bullet |
| S4 | adopted | riesz-point R = 3,200: sized at 2,000, held at the floor. Paired gate 0.995, calibration 0.999. About 17 CPU-h (19 s per replicate). Every R = 12,000 statement is removed | 5.1 "Pilots and sizing" (the floor and its reason); 5.2 "Pilot reading and R", "Designed chance", budget; 5.7 |
| S5 | adopted | Measured 6.86 CPU-s per replicate, so about 6.1 CPU-h, budget 8. Severe draws are sharded | 5.5 "Budget"; 5.7 |
| N1 | adopted | none | 5.2 "What the study will claim" (union-half-2 cells show only that a wrong representer leaves a correct `Q` intact) |
| N2 | adopted | none (the gate already exists; pass about 1) | 5.3 cells table and "R = 4,800" (reported-SE slope rows are gated). `EFFICIENCY_BOUNDS` is read by no verdict, so no plan text |
| N3 | adopted | docstring | 5.2 (the representer is refit, a CPU cost only) |
| N4 | adopted | `c1_edges` reported | 5.1 "Pilot diagnosis" (DL-mtp P-smooth at the lower edge in every fit) |
| N5 | adopted | none | 5.1 "Its condition, checked directly" (false fail below 1e-13; the mutations miss by about 40 SEs) |

Budget:

| item | estimated (CPU-h) | budgeted (CPU-h) |
| --- | --- | --- |
| The three drafted studies | about 78 | 98 |
| All Python still to run | 143 | 182 |
| Contingency | | 21 (24, less about 3.3 the fix pilots used) |
| Total | | 203 at most |

The family-wise designed false-red chance is about 4.5% across the three studies, and about 9%
with riesz-regimen at the 0.95 floor.

## Repeat review

Reviewed 2026-11-30 at r1-studies `ea45bc9c` (`git diff dec58808..ea45bc9c`), plan rev 9
(uncommitted). The review is narrow: each remediation row, and the code and text its fix touched.
The probes are in `/tmp/claude-0/-home-user/44130b25-8157-5682-98f0-be5f8d175359/scratchpad/rereview/`:
- `direct_joint.py` rebuilds the riesz-direct inputs from the raw pilot JSONL;
- `direct_joint2.py` reads the joint value over 8 seeds;
- `acct.py` lists the synthetic lost-draw accounting of each study.

The design tests pass: 101 passed (`pytest -q tests/unit/test_riesz_*_design.py`).

### Verdict: queue

Every blocker and should-fix is closed. The new findings are nits only, so by
[process](../../guide/process.md#repeating-a-review) the loop ends once they are folded in,
with no further review. Two conditions are unchanged from B3:
- the declarations still wait on the owner's decision on the control-variate leg;
- a decline sends the calibration rows back to design.

### Remediation rows

| item | status | evidence |
| --- | --- | --- |
| B1 | confirmed | `PROPERTY_RULES` covers every gated family that reads replicate rows. riesz-point has `union_bias`, `interval_calibration`, `coverage_floor` and `paired_separation`. riesz-direct has `ladder_bias`, `interval_calibration`, `root_n_and_efficiency` (bias clause only) and `representer_level`, with `root_n_rate` on the shared rate rule. riesz-weak-overlap has `coverage_floor` and `diagnostic_response`. On the three synthetic runs, every family that lost a draw gets accounting rows: 30/19/36/150 legs (point), 11/3/12/9/14 (direct) and 6/12 (weak overlap). No leg is `not accountable` or red, and no row turns red. The cv clause regenerates `L` through the same `stream_seed("property_sample", group, n, r)` and law draw the drivers use, and it bootstraps with the verdict's own seed (`stream_seed(STUDY, "cv_calibration", cell)`). The one remaining gap, `oracle_condition`, is N-b |
| B2 | confirmed | `response_rows` gates `tails_extreme`, which is `any(stage.diagnostics.tails.extreme)` from `library_tails`. The study statistics move to `study_firing_rate`, with no verdict. In the committed pilot CSV the flag fires on 200/200 severe draws on both arms, 0/1,200 moderate analytic and 14/1,200 moderate direct (largest moderate p99 leverage 0.053, direct). Both gates pass with probability about 1 at R = 3,200 |
| B3 | confirmed | Plan 5.1 "Calibration statistic" says a decline is a redesign, not a re-size, and the declarations wait. The empirical-leg probabilities are pinned in the design tests (riesz-direct 0.110 / 0.292 / 0.501 at 4,800 / 12,000 / 40,000) |
| S1 | confirmed, number restated in N-a | The representer pilot now has 1,200 draws per law and rung; the raw JSONL matches the committed CSV to 5e-10. `ladder_family_probability` reads the 12 bias cells and 6 rate rows jointly. Every bias cell is now about 1.0, and the DL-mar spread slope binds (pilot -0.553, half-width 0.027; 0.975). I recomputed from the raw JSONL with the sizing code. At the declared seed the test reproduces ladder 0.979, calibration 0.985 and study 0.965. Over 8 seeds (ladder bootstrap 4,000) the study reads 0.946 at 4,400, **0.957 at 4,800** (seed SD 0.003) and 0.965 at 5,200. **R = 4,800 is the right step**, but 0.965 is a favourable seed (N-a). Budget: 41 s x 4,800 = 55 CPU-h, budget 69 |
| S2 | confirmed (risk declared) | 1,129/1,200 fresh draws give 0.941, with exact 99% interval 0.921-0.957 (recomputed). With the pilot's own coverage the family reads 0.413 (reproduced). Plan 5.3 names DL-point's coverage leg as the most likely single red and names its diagnosis |
| S3 | confirmed | The point and direct driver text matches guide/studies.md "Red cells" word for word. The owner note on direct rows (interval about [0.959, 0.981] at 4,800; the twin and shrinkage diagnosis) is in `riesz_direct.py` and plan 5.1. Small gaps are in N-d |
| S4 | confirmed | Plan 5.2 holds R = 3,200: sized at 2,000 and held at the floor, with the floor's reason in 5.1, about 17 CPU-h at 19 s per replicate and a designed chance of about 0.99. No R = 12,000 statement remains. The design tests pin 0.995 and 0.999 |
| S5 | confirmed | From the pilot CSV: 0.978 + 1.278 + 4.599 = 6.86 CPU-s per replicate, so 6.09 CPU-h at 3,200, against a budget of 8. Sharding is stated |
| N1-N5 | confirmed | N1 is in `riesz_point.py` and plan 5.2, N2 in plan 5.3's cells table, N3 in the `riesz_point.py` docstring, N4 in `riesz_direct.py` and plan 5.1, and N5 in the `sizing.oracle_condition` docstring and plan 5.1 |

### New findings

Blockers: none. Should-fix: none.

Nits:

- **N-a. The stated joint chance of riesz-direct is one favourable seed.** The test's single seed
  (ladder bootstrap 1,000) reads 0.979 x 0.985 = 0.965, against a seed-averaged 0.973 x 0.984 =
  **0.957**. The step choice holds: 4,400 averages 0.946 and 4,800 averages 0.957. But one
  reordering of the same pilot rows read 0.952 at 4,400, so the pinned "4,400 falls short" rests
  on Monte Carlo noise of the same size as the margin. Fix: raise the ladder bootstrap (4,000 or
  more) or average a few seeds in `_study_reading`, then restate the number as about 0.957:
  - in `riesz_direct.PROPERTY_REPLICATES`'s comment and `DESIGNED`;
  - in plan 5.3 "R = 4,800";
  - in plan 5.7, where the three-study chance becomes about 5%, not 4.5%.
- **N-b. `oracle_condition` has no lost-replicate rule.** Its rows are gated positives. Their
  sources (`oracle_condition`, cell) hold no replicate rows, so the accounting skips them, and
  they read the survivors only. This is harmless: they test a law property, with 7.6-14 SEs of
  tolerance, and `L` is regenerable. But plan 5.1 says "every family these studies compute
  declares its lost-replicate rule". Fix: say that `oracle_condition` reads survivors by design,
  or point its sources at the calibration cells under a trivial rule.
- **N-c. `cv_candidates` covers only k + 1 vertices, in replicate order.** For k >= 2 lost draws
  with different `L`, the maximiser of `Var(d) + 2 Cov(d, L)` for a given j puts the minimum
  residuals on the smallest `L_lost`. Sorting `lost_oracle` (with its draws) ascending before
  `vertex` makes the enumeration exact for every k; today it is exact only for k = 1. The effect
  is of order k/R and immaterial at `FAILURE_BOUND` 0.01, but the docstring claims the vertex
  maximum.
- **N-d. Small gaps in the red-cell text.**
  - `riesz_weak_overlap.py` carries no red-cell reading at all, while plan 5.1 says the text is
    pasted into each declaration (its coverage-floor reds fall under "Any other red row").
  - Plan 5.1 says the paste includes "the optional conservative reading", but both drivers
    declare none. The plan should say that no conservative reading is declared.
  - `riesz_weak_overlap.py` still says "R provisional at 3,200".
- **N-e. Stale 200-draw text in plan 5.1.**
  - The direct trend list (`DL-point 0.917 / 0.957 / 0.971` … "noisy at 200 draws") should
    read the 1,200-draw values the design test pins: 0.916 / 0.967 (DL-point), 0.934 / 0.950
    (DL-mar), 0.978 / 0.984 (DL-mtp) and 0.963 / 0.966 (DL-na).
  - The outcome-limit item 2 still says "a representer-only pilot of 200 draws".

### Repeat-review remediation

Folded into plan rev 9 (no new revision). Study commit: r1-studies `836d883f`.

| item | decision | plan section |
| --- | --- | --- |
| N-a | adopted. riesz-direct reads the 8-seed average: 0.971 x 0.984 = 0.955 at R = 4,800 (4,400 gives 0.945, short by more than two seed SEs; 5,200 gives 0.963). The three-study false-red chance becomes about 5%, and about 10% with riesz-regimen at the 0.95 floor | 5.3 "R = 4,800"; 5.7 |
| N-b | adopted. `oracle_condition` has a failure-accounting rule: it pools the survivors' rows with the lost draws' regenerated moments | 5.1 "Failure accounting and harness work" |
| N-c | adopted in the study code (vertex enumeration exact for every k) | none |
| N-d | adopted. No study declares the optional conservative reading, so every other red is a defect suspect; riesz-weak-overlap carries the verbatim red-cell text | 5.1 red-cell bullet |
| N-e | adopted. The 1,200-draw trend replaces the 200-draw text (n = 1,000: 0.916, 0.934, 0.978, 0.963; n = 2,000: 0.967, 0.950, 0.984, 0.966), and the outcome-limit item reads the 1,200-draw representer pilot | 5.1 "Pilot diagnosis" and "Outcome-limit check"; 5.3 calibration family |
