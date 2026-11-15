Verdict: fix then run.

# X54 PR E, S-h `few-cluster-adaptive-learners`: pre-run design review

Branch `claude/x54-part-e` at `6924dfea` (worktree `/home/user/x54-e`). Plan rev 3.3, sections 1,
3.5, 4.5, 5.4, 5.8 and 9 (B3, N3); `sources.md` section 4 (Wang, Park, Small and Li 2024,
Remark 3). Rules: `guide/studies.md` ("Sizing", "Red cells", "Design rules"), `guide/process.md`
step 2 and `guide/step-prompts.md` section 1 item 6 (plots and assessment). Accepted already and not
re-raised: the default library rather than a hand-picked one (Q9); R = 4,000 and the five-clause
caveat rule (B3, N3); failure bound 0.05, the harness maximum.

Severity counts: 1 blocker, 4 major, 3 minor, 0 nit.

Scratch scripts behind the numbers below, run from the worktree with
`PYTHONPATH=. .venv/bin/python`, all reading the committed pilot
`tests/canonical/few_cluster_adaptive_learners/pilot.csv.gz`:
`/tmp/claude-0/x54-review-e/pilot.py` (pilot readings, control identity),
`glmpred.py` (the declared predictor applied to the GLM arms), `target.py` (pass probability at
target), `truth.py` (truths).

## Verified, no finding

- **Truths.** L2 (`clustered_nonlinear_law.truth`): ATE 0.1001814; the declared and check
  resolutions differ by 7.3e-10, a coarse (60, 1001) rule by 1.0e-8; the inner trapezoid matches
  `scipy.integrate.quad` to 3e-14 at both latent scales (0.6 and 8.6); Monte Carlo of 4e7 rows
  gives 0.100082 ± 0.000072 (1.4 SE). L1 (`informative_truth`, k = 8): 0.1040492 against Monte
  Carlo 0.104020 ± 0.000075. L3: 0.3615697, identical for `("equal1", 2, 0)`,
  `("equal40", 20, 5)` and `("equal40", 10, 99)`, so the truth is law-level. The trapezoid
  deviation is sound.
- **Sizing at target.** At a variance ratio of 1 and R = 4,000 the variance-ratio clause passes
  with probability at least 0.999 in every positive cell (pilot log-ratio SE scaled to R: 0.017 to
  0.025), the L1 non-inferiority clause at a true difference of 0 with 0.923 to 1.000, and the
  shown-coverage clause with 1.000 at a true 0.95 (plan 5.4). R = 4,000 is adequate at target, so
  not applying the raise to 4,800 is right on the merits; the design test should still recompute
  it from the extended pilot (B1).
- **GLM baseline estimates the propensity.** T11's committed evidence uses the exact propensity
  (`clustered_few_cluster_tmle.py:251-295`, `canonical_clustered_tmle.py:217`). On L1 the
  main-terms logistic propensity is correctly specified (`informative_propensity`,
  `clustered_unequal_laws.py:87-89`), and an estimated correct propensity makes the IC variance
  conservative under a misspecified outcome, so the paired comparator is at least as strict as
  the exact-propensity one and isolates the learner library. State the difference on the evidence
  page.
- **Rules in the study's properties module; `dependence:t` out of the sweep exemptions.** Both
  are correct: the harness reads `properties_module`, and the new kind supplies `dependence:t`.
- **Qualifier code** (`_support.py:554-680, 981-984, 1103-1113, 1606-1636`). Set only on the t
  tier; a Super Learner counts as parametric only when every candidate is; `None` reads as the
  default library; a declared known mechanism drops the treatment learner; the soft-qualifier
  rule leaves every unlisted row covering the fit; the shortfall reads the fit's fewest
  positive-mass clusters against `below`. Each branch has a witness in
  `tests/unit/test_adaptive_nuisance_support.py`, including a never-fires mutation (line 233).

## Findings

### B1 (blocker). The 20 to 60 draw pilot cannot predict reds, and the declaration rests on its predictions

The plan's pilot is 400 draws per cell (5.4 budget table, 22 CPU-h). The committed pilot has 60
in-sample and 20 stacked draws per cell (1.33 CPU-h). Eric's sizing rule (`guide/studies.md`,
"Sizing", 2026-11-13) says to extend the pilot of any arm whose plug-in pass probability is below
0.90 and to diagnose a confirmed departure before the declaration. Every positive row reads 0.000
to 0.494, and five IID controls read 0.67 to 0.90 (`few_cluster_adaptive_learners.py`
`PREDICTED_PASS`). Neither step was taken.

The predictor cannot tell a failing configuration from a calibrated one at this pilot size.
Applying it (`few_cluster_adaptive_pilot.lower_end_pass`, `normal_pass`, `log_variance_ratio`) to
the GLM arms, the parametric baseline whose analogue is registered and passes, gives 0.000 to
0.458, with 4 of 12 below the 0.10 red line, including both GLM arms on L2 at 40 clusters at
0.000 (`glmpred.py`). Pilot coverage there is 0.867 (GLM in sample), 0.850 (GLM stacked) and 0.850
(default library in sample) on the same 60 draws. So the predicted red of
`tmle_in_sample__nonlinear10__j40` is a feature of those draws and not of the library. A pilot of
exactly 0.95 coverage at 60 draws still predicts only 0.84 for G1 and 0.68 for the shown-coverage
clause, so the ceiling on any predicted pass is set by pilot size. The IID-control product of
0.24 has the same cause. Three things depend on these numbers: `PREDICTED_REDS`, the in-sample
reading at 40 (M2) and the "primary predicted red" reading.

The pilot does show two possible departures that the rule says to diagnose first. Stacked L1 at
20 clusters reads coverage 0.85 with a variance ratio of 0.52, and stacked L2 at 10 reads 0.80
with 0.54, each on 20 draws. If either reflects a defect in stacked targeting with a Super Learner
at few clusters, the 137 CPU-h of stacked fits would be spent on a defect.

Remediation: extend the pilot to the plan's 400 draws per cell on its own seed stream. At the
measured CPU times (stacked 17.8 to 23.3 s, in sample 3.8 to 5.9 s, LTMLE 26 s) that is about 14
CPU-h stacked, 3 in sample and 3 to 7 for L3, inside the plan's 22 CPU-h pilot line. Recompute
`PREDICTED_PASS` and the at-target probabilities in the design test. Diagnose any departure the
extended pilot confirms (for example a variance-ratio interval excluding 1 on stacked fits) with
paired default-versus-GLM arms before declaring. Then re-derive `PREDICTED_REDS` and every
reading that names one. At 400 draws a coverage reading has SE about 0.011 and the log variance
ratio about 0.06, enough to separate 0.95 from 0.90 and 0.52 from 1.

### M1 (major). `stacked_control` duplicates `interpolating_control` and exercises no stacked code

Over 60 draws in each of 6 cells the two controls differ by at most 1.0e-3 in the estimate and
2.5e-4 in the SE (`pilot.py`). Coverage is 0.42 to 0.60 and SE over SD 0.29 to 0.44 for both.
The cause is the one the README states. The unpruned tree reproduces each observed binary Y, so
every residual is 0, the fluctuation step does nothing, the propensity drops out of the influence
curve (which becomes $\bar Q_1 - \bar Q_0 - \psi$), and every fold gets the same predictor
(`FullSampleTree`, `few_cluster_adaptive_learners.py:279-316`). The control therefore cannot fail
for any reason the in-sample control cannot. Out-of-fold assembly, stacked targeting and the
stacked variance code are all inert, so the "stacked control fails" conjunct of the caveat rule is
implied by the in-sample one. `ltmle_crossfit` borrows this control (`MUST_FAIL_OF`), so its caveat
reading rests on a point-TMLE control that is itself degenerate. The control is redundant, not
broken.

Remediation: replace the outcome learner of `stacked_control` with a strongly overfit learner
whose residuals shrink but do not vanish, still fitted on the full sample. One option is an
unpruned `RandomForestClassifier(min_samples_leaf=1)` behind the same full-sample wrapper. The
fluctuation step and the propensity then act, and the control plants the failure plan 5.4 names:
in-sample predictions passed as out-of-fold ones. Measure its power in the extended pilot (B1),
exact 99% upper end below 0.90 with probability at least 0.90 at every count. If it lacks power
at a count, apply plan 5.4's rule: the stacked caveat cannot be removed at that count. For L3,
state on the evidence page that no control plants an overfit LTMLE outcome, so the LTMLE reading
borrows a point-TMLE control.

### M2 (major). The in-sample reading at 40 clusters is tuned to the pilot, contradicted by it, and has no consequence

`regenerate.py` reads an in-sample red at 40 as "the in-sample default library's overfit" when
the stacked row at 40 passes, and otherwise as a defect suspect. Plan 5.8 called any positive red
at 40 a defect suspect. The new reading was written after the pilot predicted 0.023 and 0.000
there. The pilot contradicts it: on L2 at 40 the GLM arms on the same draws read the same low
coverage (above), so a red there would be attributed to overfitting with no evidence for it.

The reading also changes no label. A clustered in-sample `TMLE` at 40 clusters is experimental
for every learner, because no normal-tier row covers it (checked on an `equal10` draw at J = 40:
`glm_in_sample` and `tmle_in_sample` both read "No registered study covers this configuration.
Nearest row: T01.binary (canonical-tmle), differing on dependence"). At 20 clusters,
`T11.in_sample` covers the default-library fit as supported.

On the theory, a red at 40 is not an estimator defect. The Super Learner cross-validates only its
weights. Its predictions come from full-sample refits of each candidate
(`learners/super_learner.py:366-405`). A random forest with leaves of 10 and boosting with leaves
of 20 give in-sample residual shrinkage that does not vanish with n. An in-sample deficit is
therefore expected at every cluster count, and it is not a few-cluster effect.

Remediation (pick one, and declare it before the run):
- (a) Read the in-sample rows at every count through the paired default-versus-GLM coverage
  difference on the same draws, published for L2 as well as L1. A red with a paired deficit is
  overfitting. A red without one is a law or finite-sample reading shared with the parametric
  baseline.
- (b) Theory first: an in-sample fit with an adaptive nuisance has no Donsker argument, and its
  clustered configuration at 40 or more clusters is already experimental. Give it the
  `adaptive_nuisance` shortfall on the t tier by theory (CLAUDE.md, "Theory and comparators"),
  and keep the in-sample cells as reported measurements. This also makes the labels consistent:
  experimental at 20 and at 40, where today a pass would leave it supported at 20 and
  experimental at 40.

### M3 (major). No declared consequence for a stacked red at 40 clusters that is not a code defect

The qualifier is set on the t tier only (a deviation). At 40 or more clusters, `T10.unweighted`
covers a stacked default-library fit as supported (checked on an `equal10` draw at J = 40). The
declaration routes a stacked red at 40 to "defect suspect, diagnosed before any reading", but
gives no endpoint when the diagnosis finds no code defect, only a learner limit at 400 rows. The
red-cell rules say an unfixed defect never ends as an owner row, and a library limit is not a
defect. As declared, the study could measure the default library failing at 40 clusters while
every user at 40 or more sees "supported".

Remediation: declare the endpoint now. One option: a stacked red at 40 with no code defect gives
`T10.unweighted` an adaptive-nuisance limit for clustered fits up to the next measured count,
with the qualifier extended to the normal tier for that row. That needs a matching unit witness.
Alternatively, name the owner row and the exact text that the clustered stacked row prints.

### M4 (major). The plot and assessment answer covers the point in-sample path only

Plan X54 has no section-6 table for part (h): `grep -n -i "plot\|refut" rows/X54/plan.md` finds
nothing, because the plan predates the requirement (`guide/process.md` step 2). The code adds a
point kind, `clustered+adaptive_nuisance` (`tests/unit/_capability_sweep_support.py`), and a
plot-matrix family, `point_tmle_adaptive_nuisance`. It runs the sweep and five plots under a
monkeypatched `T11.in_sample` shortfall (`test_adaptive_nuisance_support.py:253-295`). Capabilities
do read the experimental label (`assessment.py:3950-3965`, `plotting/_diagnostics.py:1288`,
`plotting/_sensitivity.py:258-270`, `sensitivity/_summaries.py:904-966`,
`validation/simulation.py:931-934`). Three gaps remain:

1. The longitudinal qualifier (`_support.py:1103-1113`) has no sweep kind, no plot-matrix family
   and no labelled-fit test. Cross-fitted `LTMLE` with the default library is one of the three
   measured configurations, and its pilot cell is the least certain (0.494).
2. The labelled-fit plot test leaves out `curve` and the sensitivity plots, which read the label.
3. No `T11.stacked` shortfall is exercised.

Remediation: add the plan's section-6 table for (h). It should say that every plot, refutation,
validation and sensitivity operation is unchanged because the qualifier moves only the support
label, name the test for each, and list the support-key value `adaptive_nuisance` on point and
longitudinal keys. Add a t-tier cross-fitted `LTMLE` kind with an adaptive outcome learner to
`KINDS` and to the plot result matrix. Extend the labelled-fit tests to `curve`, the sensitivity
plots, a `T11.stacked` entry and the LTMLE row. The owner asked for the plot and refutation work
to land in in-flight rows, so this belongs in PR E.

### m1 (minor). The coverage-floor binding reason is false when intervals are withheld

`clause-binding-reasons.csv` says the coverage-floor clause is "implied by: shown coverage lower
end". The all-draw coverage is $(1 - w)$ times the shown coverage, with $w$ the withheld share. A
shown lower end of 0.92 implies an all-draw lower end of 0.90 only when $w \le$ about 0.02. The
pilot withheld nothing, but the claim is not a logical implication. Bind the clause to a
perturbation that withholds intervals, or state the condition and check $w$ in code.

### m2 (minor). Per-fit times in the pilot exceed the budget's

On the shared machine the pilot averaged 62 s per `ltmle_crossfit` fit against the budget's 26 s,
and 56 to 81 s per stacked fit at 10 clusters against 17.8 s. At 62 s, L3 alone is 69 CPU-h
rather than 29. The plan's rule applies: the smoke re-measures, and a time more than 1.5 times the
estimate returns to the row thread. Make the runner brief state that rule with the per-fit
figures.

### m3 (minor). A cheaper design with the same pass evidence is available

The extended pilot (B1) may show many cells clearly red. Two changes would save money without
weakening any pass. A declared interim at R = 1,000 could stop a cell whose readings cannot reach
the gates at 4,000 (designed so a cell at target stops with probability below 0.01). Option (b)
of M2 drops the in-sample cells from the gated set. Together these could save about 30 to 100 of
the 205 to 240 CPU-h. A stopped cell still receives the shortfall its red would have given, so
users still learn which configurations are safe. Weigh this after B1.

## Deviations

| deviation | reading |
| --- | --- |
| qualifier on the t tier only | right for in-sample fits (no normal-tier clustered in-sample row exists); leaves a stacked red at 40 without an endpoint (M3) |
| S-h rules in the study's properties module | no finding |
| failure bound 0.05 | no finding (harness maximum) |
| GLM baseline estimates the propensity | no finding; state it on the evidence page |
| L3 reads the L1 stacked control at 20 | weak: that control is degenerate (M1); state the limit |
| L2 truth by trapezoid in the latent | no finding (verified above) |
| raise to 4,800 not applied | right at target; recompute after B1 |
| coverage floor has no perturbation binding | m1 |
| the two must-fail controls give the same estimate | M1 |
| `dependence:t` removed from the sweep exemptions | no finding |

## Confirmation (post-pilot, 58084fdc)

Verdict: **fix then run.** The four design changes stand on the pilot, but the red readings they
rest on are not coded, the shared reading is worded as non-inferiority rather than sharing, the
change-3 wording is not implemented, and the predicted red set misses three rows. Every fix is
code or declaration text. No new pilot draws, no new seed and no change to any count follow.

Severity counts: 5 blocking, 6 minor.

Checks run: `tests/unit/test_few_cluster_adaptive_design.py` at 58084fdc, 47 passed. Independent
scratch recomputation from `pilot.csv.gz` (a beta-binomial pmf written from `gammaln`/`betaln`
rather than `scipy.stats.betabinom`, a 200,000-draw Monte Carlo of the Jeffreys predictive, and a
400,000-draw simulation of the primary's SE-ratio and bias legs).

### Verified, no finding

- **Pilot.** 25,600 rows, 64 cells of 400, no lost fit, no withheld interval. Thresholds against
  dd8ed2c7: `VARIANCE_RATIO_FLOOR` 0.93², `SHOWN_COVERAGE_FLOOR` 0.92, `NONINFERIORITY_MARGIN`
  -0.02, `MUST_FAIL_CEILING` 0.90 and `Margins()` are unchanged. The only threshold the commit
  touches is `FAILURE_BOUND`, and it moves from 0.05 to 0.01, which is stricter. No floor or
  threshold was lowered.
- **Failure bound.** `STUDY.failure_bound == {"cleverly": 0.01}` and `properties.FAILURE_BOUND
  == 0.01`. That is the bound of 172 registered studies. The design test asserts both. With 0 of
  15,200 fits lost, the chance of more than 40 losses in a 4,000-draw cell is negligible.
- **Beta-binomial predictive.** `_predictive` is the exact Jeffreys predictive
  BetaBinom(R, h + 0.5, n - h + 0.5). `lower_end_pass` sums it over the k whose exact 99% CP lower
  end clears the floor, and `upper_end_fails` sums it over the k whose upper end is under the
  ceiling. My independent pmf agrees, and so does the Monte Carlo (G1 of the primary at 1,200:
  exact 0.9595, MC 0.9591).
- **Primary 1,200.** It is a one-row family with three legs: coverage lower end at least 0.90,
  bias within 0.25 SD, and SE ratio inside (0.80, 1.20). I recomputed it from
  `tmle_stacked__equal10__j20` (coverage 0.9475, SE ratio 0.990, bias +0.009 SD). Family-wise
  pass is 0.9335 at 1,000 (G1 0.940), 0.9556 at 1,200 (G1 0.960, SE 0.999, bias 0.997) and 0.975
  at 1,600. So 1,200 is the smallest multiple of 400, at least 1,000, that reaches 0.95, as
  `primary_replicates` says. G1 binds, and the SE and bias legs are near 1.
- **Predicted reds follow from the pilot.** Predictive pass with the declared product: 0.171,
  0.123 and 0.239 for the three named rows, and 0.756 or more for every other positive. Plug-in:
  0.022, 0.005 and 0.313, and every other positive at or above 0.90. Both rules name the same
  three rows. With the dependence-correct joint (m1), the three read 0.234, 0.177 and 0.269, so
  the set does not change.
- **Paired readings.** Discordant draws against the stacked GLM arm are 3 to 11 of 400. The exact
  99% intervals for the paired difference are: L1 j10 (-0.018, +0.021), L2 j10 (-0.021, +0.013),
  L2 j40 (-0.011, +0.026). Each holds 0. At 4,000 draws the half-width is about 0.007, as the
  note states.
- **Budget.** At pilot CPU times the property cells take 269.3 CPU-h (stacked 185.8, in sample
  39.0, L3 40.2, rest 4.4) and the primary 8.9, so 278.2 in total. The note's 279 is that figure
  plus the bootstraps.
- **Gates read by code.** G1, G2, the variance-ratio, shown-coverage and L1 non-inferiority
  clauses, both IID clauses, must-fail and `caveat_removed` are read in `adaptive_verdicts` and
  `PROPERTY_RULES`, with fill candidates. The 4,800 raise, the primary count, the predicted reds,
  control power and `INTERIM_DRAWS is None` are asserted in the design test. The exception is
  the red reading itself (B2).

### Rulings on the four changes

1. **Budget 279 against 270 CPU-h: confirmed.** The recomputation gives 278.2. The 3% overrun is
   all in the stacked cells, and those are the study's purpose. The pilot ran on a shared 4-core
   machine, so the queue's smoke re-measures. See m2 for the runner cap.
2. **M3 endpoint, "shared, no shortfall" at 40: confirmed in principle, conditional on B1, B2
   and B5.** On merit, the library route (`T10.unweighted`, `below=None`) would make every
   adaptive clustered stacked fit experimental at every count of 40 or more. A red on one law at
   one count, which the parametric arm on the same draws also shows, does not warrant that, and
   L1 at 40 reads 0.948. The pilot also points to the draw set or the law: L2 j20 reads 0.958 and
   all three arms on L2 j40 read 0.917 to 0.930. This is also why the asymmetry with change 3 is
   acceptable. The j10 shortfall is scoped to 10 to 19 clusters, which matches what was
   measured, while the j40 route has no upper scope. Record that reason in `regenerate.py`. As
   coded and worded today, the rule fails in the ways B1, B2 and B5 describe.
3. **j10 shortfall worded as a deficit shared with the parametric baseline: confirmed, not
   implemented (B3).** Keeping the shortfall under either reading follows plan 5.8 row 1. The
   default library has no passing measurement at 10 to 19 clusters whatever the cause. The
   wording must not say the learners fail when the paired GLM arm covers the same. The comparator
   must be named exactly: a GLM fit with an estimated propensity on the same draws, not the
   committed exact-propensity baseline, which reads 0.935 at 4,000 draws and would pass the 0.92
   floor.
4. **No 800-draw extension of L2 j40: confirmed.** The guide's extension rule exists to confirm
   a departure and diagnose it before declaring. Here every outcome of the extension maps to a
   route already declared. The library-versus-GLM question is already resolved to within ±0.02
   at 400 draws (11 discordant draws). A confirmed absolute deficit shared with the GLM arm would
   be read by the declared shared route, and the 4,000-draw run supplies the 3,000 disjoint draws
   the guide asks for before an under-coverage is narrated. The j10 cells (plug-in 0.022 and
   0.005) are under the same rule for the same reason, and the declaration does not say so (m3).

### Blocking findings

**B1. The shared reading tests non-inferiority, not sharing.**
`tests/canonical/few_cluster_adaptive_learners/regenerate.py:137-151`,
`tests/studies/few_cluster_adaptive_learners.py:557-562`, `docs/roadmap.md:555`.

"Shared" is declared whenever the paired difference's exact 99% lower end is above -0.02. With
about 110 discordant draws at 4,000, that holds for any point difference above about -0.013.
Take a stacked row at shown coverage 0.928 (lower end about 0.917, red) whose GLM arm reads 0.938
(lower end about 0.928, passes). The paired difference is -0.010, the lower end about -0.017, and
the row reads "deficit shared with the parametric baseline" while the baseline passes the clause.
The rule also reads coverage alone. A row red only on the variance-ratio clause (L2 j40 has
predictive pass 0.58 on it) would read "shared" with no look at the GLM arm's variance ratio.

Fix: the shared reading requires both of the following, and every other no-defect red reads
`default-library limit`:
- the paired lower end is above -0.02;
- for each clause the default row fails, the GLM arm on the same draws also fails that clause
  under the same interval rule (shown-coverage lower end below 0.92, variance-ratio lower end
  below 0.865, G1 lower end below 0.90).

State the rule in `regenerate.py`, the `SHARED_READING` comment and the roadmap acceptance text.

**B2. The red reading is declared but not coded.** `few_cluster_adaptive_learners.py:561-562`,
`few_cluster_adaptive_properties.py:785-806`.

`SHARED_READING` and `LIBRARY_READING` are referenced nowhere (grep finds only their
definitions), and `caveat_outcomes` returns clause booleans but no reading. The reading changes
the route at 40 clusters (no shortfall against `T10.unweighted` at every count), so as it stands
it would be chosen by eye after the run. That breaks `guide/studies.md` ("Declared ... gates must
be read by code"), and the brief asks for readings that are coded before the run.

Fix: add `red_reading(summary, cell) -> str | None` to the properties module. It returns `None`
for a passing row and otherwise one of the two readings by B1's rule. Read it at the worst fill,
as the NI clause's `lost_counts` does (m4). Add it to `caveat_outcomes`. Unit-test it on
synthetic summaries with these witnesses:
- shared: both arms below the floor, NI lower end above -0.02;
- library: NI lower end at or below -0.02;
- B1's counterexample, which reads library;
- a variance-ratio-only red where the GLM arm passes, which reads library;
- a mutation that drops the clause-matched conjunct and fails the counterexample.

**B3. The change-3 wording is not in the code, and the shortfall sentence goes false.**
`src/cleverly/_support_rows.py:2545-2557`.

The sentence for a `below=20` entry reads "Row T11.stacked is measured with parametric nuisance
learners only below 40 clusters: the registered few-cluster evidence with the default learner
library fails at 10 clusters ...". Under the expected reading this says the learners fail, which
change 3 rejects. Once L1 or L2 passes at 20, "measured with parametric nuisance learners only
below 40" is also false, because this study measures the default library at 20 to 39. Nothing
records the reading on `AdaptiveNuisanceShortfall`.

Fix:
- Add a declared field, for example `shared: bool`. When it is true, the sentence reads: "the
  default learner library covers below the floor at {counts} clusters for {splitting}, as does a
  GLM fit with an estimated propensity on the same draws; it passes from {below} clusters
  (few-cluster-adaptive-learners)."
- Replace the fixed "below 40" with `self.below`.
- Pin both sentences in `tests/unit/test_adaptive_nuisance_support.py`.
- Have the evidence page state the committed exact-propensity GLM's 0.935 beside the paired arm.

**B4. The predicted red set misses three rows and is keyed for the wrong ledger.**
`few_cluster_adaptive_learners.py:547-556`, `few_cluster_adaptive_properties.py:404-410` and
`:609-616`, `tests/studies/evidence/red_cells.py:229` and `:1196-1209`, `docs/roadmap.md:555`.

The brief asks whether each predicted red has the owner `X54-adaptive-learners` in
`red_cells.py`. None does. That is correct before the run: `findings` reports "has an owner but
is not red" for any claimed key of an unregistered study, so the `CLAIMS` entry can only land at
registration. Two defects remain:
- The ledger reports a non-diagnostic row red when `property_passed` fails, and
  `PROPERTY_GROUPS` puts each positive in one group with its `iid_t_control`. A red positive
  therefore also turns `tmle_stacked__{equal10,nonlinear10}__j10__iid_t_control` and
  `tmle_stacked__nonlinear10__j40__iid_t_control` red ("the family's joint clause"). That makes
  six predicted red rows, and the owner text names only the positive rows.
- `PREDICTED_RED_OWNERS` is keyed by bare cell. The ledger key is
  `RedKey("few-cluster-adaptive-learners", "property", "adaptive_learners/<cell>")`.

Fix:
- Key `PREDICTED_RED_OWNERS` by that `RedKey`, and include the three IID rows.
- Extend the roadmap row to "the positive rows and the IID controls they take by the joint
  clause".
- Add a design-test assertion that is skipped until registration. Once
  `study.STUDY.slug in registered()`, it checks that `red_cells.OWNERS[key] == RED_OWNER` for
  every red row of the study. That is the forward link the `CLAIMS` entry cannot be yet.

**B5. A shared red that fails G1 or G2 contradicts the parametric row, and no route is declared
for it.** `regenerate.py:131-132` and `:134-151`, `docs/roadmap.md:555`.

At 10 clusters G1 passes with predictive probability only 0.76 (L1) and 0.70 (L2). If G1 fails
and the GLM arm on the same draws fails it too, the evidence says the clustered few-cluster
interval with estimated nuisances misses the 0.90 floor for any learner. The declared route
(`regenerate.py:131-132`, "the same shortfall") labels only adaptive fits experimental and leaves
the GLM fit `supported` on `T11.stacked`. That is a misattribution the study itself would show.
The same holds at 40 for `T10.unweighted`.

The G2 route also contradicts itself. `regenerate.py:131-132` gives a G2 red at 10 or 20 clusters
the shortfall. The roadmap acceptance text says "A red bias leg is a defect suspect, diagnosed
before any reading."

Fix: declare that a shared red failing G1 or G2 is a finding against the parametric row
(`T11.stacked` below 40, `T10.unweighted` at 40). It is a defect suspect for that row, under a
named owner, with the evidence page stating both arms. The adaptive shortfall still applies
below 20. Make the G2 text agree in both places. Code it inside B2's `red_reading`, for example
as a third value `shared, parametric row fails G1/G2`.

### Minor findings

**m1. The predictive product counts the coverage event twice.**
`tests/studies/few_cluster_adaptive_pilot.py:315,337`.

With nothing withheld, `p_g1` and `p_shown` read the same hit count. A shown lower end of at least
0.92 implies an all-draw lower end of at least 0.90, so the joint probability is `p_shown`, not
`p_g1 * p_shown`. The declared figures understate pass: 0.171, 0.123 and 0.239 against 0.234,
0.177 and 0.269, and 0.756 against 0.760. The red set does not change. Fix: compute the joint
probability on one predictive hit law (the `withheld` share is 0), or label `PREDICTED_PASS` a
lower bound.

**m2. The runner rule's anchor moved and it has no cap.** `regenerate.py:74-76`.

The 1.5-times rule is now anchored to the pilot's per-fit times, which are 1.35 to 1.48 times the
plan's figures. A queue that runs 1.49 times slower than the pilot would still pass the smoke at
about 415 CPU-h. Fix: also return to the row thread when the smoke's projected total exceeds 1.5
times the declared 270, that is 405 CPU-h.

**m3. The extension deviation covers only L2 j40.** `regenerate.py` (the "What the pilot reads"
and "Sizing" paragraphs).

The guide's rule to extend any arm with plug-in pass below 0.90 also covers the j10 rows (0.022 and
0.005). Fix: state the deviation for all three rows with change 4's reason: every outcome of the
extension maps to a declared route, and the paired difference is already resolved.

**m4. The reading's fill is unstated.** Fix: the B2 reading uses `lost_counts` (a lost default
fit is a miss, a lost GLM fit a cover), as `_ni_candidates` does.

**m5. On L2 the GLM arm is not a correct parametric baseline.** `regenerate.py:114-118`,
`tests/studies/clustered_nonlinear_law.py:1-15`.

On L2 the main-terms GLM is misspecified for both nuisances (the law's docstring). `regenerate.py`
says the arms "differ only in the learner library", which is shown for L1 only. Fix: state that
on L2 "shared with the parametric baseline" means shared with a misspecified main-terms GLM. In
the pilot the cluster latent dominates the variance there (SD 0.078 against 0.079, bias at most
0.08 SD), so the comparison still isolates the library's effect on the interval. Say so on the
evidence page.

**m6. The defect-suspect diagnosis at 40 cannot see a shared-code defect.** `regenerate.py:134-137`.

The diagnosis reads the default row against the paired GLM arm, but both arms run the same
stacked targeting and clustered-variance code. A defect in that code would read as "shared". Fix:
name one comparison the shared code cannot hide in. Read the GLM stacked arm at L2 j40 against L1
at 40 and against `T10.unweighted`'s committed evidence, and read the `wang_inflated` diagnostic
on the same draws.

## Re-confirmation (516cf0be)

Verdict: **confirm.** Every finding is met: B1 to B5 and m1 to m6. The fix map is in plans
83720ca. I reviewed `git diff 58084fdc..516cf0be` and ran the design test and
`test_adaptive_nuisance_support.py` at 516cf0be: 118 passed, 1 skipped (the registration-time
owner test). Two notes for registration remain (r1, r2). Neither blocks the run.

### Findings

- **B1 and B2.** `red_reading` (`few_cluster_adaptive_properties.py:856-872`) reads shared only
  when two conditions hold. First, the paired lower end, at the `lost_counts` worst fill, is above
  -0.02. Second, `mine - {"noninferiority"} <= theirs`, so the GLM arm must fail every clause the
  row fails. `caveat_outcomes` returns `reading`.
  - The GLM summary row carries every column `failed_clauses` reads. `adaptive_readings` fills
    `variance_ratio_ci_lower` and `shown_ci_lower` on every family row, and the shared summary
    fills `coverage_ci_lower` and `bias_equivalent`.
  - Witnesses cover B1's counterexample, a red on the variance ratio alone, and a mutation that
    drops the clause match. Met.
- **B3.** `AdaptiveNuisanceShortfall.shared` adds the shared sentence, which names the estimated
  propensity. The limit sentence reads `self.below`. `shared=True` with `below=None` is refused.
  Both sentences are pinned in the test. Met.
- **B4.** There are now six ledger `RedKey`s: the three positives and three IID controls taken
  from `PROPERTY_GROUPS`. The roadmap row names the controls, and a forward test runs at
  registration. Met. The forward test is loose; see r1.
- **B5.** The reading `shared, the parametric row fails G1 or G2` is coded, and its owner is
  `X54-parametric-few-cluster`. The G2 text now agrees across `regenerate.py` and the roadmap.
  Met.
- **m1 to m6.** Met.
  - m1: the joint coverage term `p_coverage` is read at the 0.92 floor on one hit law when
    nothing is withheld.
  - m2: the 405 CPU-h cap is added.
  - m3: the extension deviation is stated for all three rows.
  - m4: the fill is now stated.
  - m5: the L2 misspecification is stated.
  - m6: the three comparisons are named.

### Author's open notes

- **0.234 against 0.226: the author is right.** My 0.234 multiplied only the joint coverage term
  (0.261) by the variance-ratio term (0.898). L1 rows also carry the non-inferiority clause
  (predictive 0.965) and G2 (about 1): 0.234 × 0.965 = 0.226. On L2 there is no
  non-inferiority clause, and my 0.177 and 0.269 match the declared figures.
- **GLM variance-ratio and bias clauses read on kept fits: accepted.** The failure bound allows at
  most 40 lost fits in 4,000. No fill in favour of the GLM arm is defined for a variance ratio or
  a bias the way it is for a cover. A kept-fit (complete-case) reading of the comparator moves the
  variance-ratio lower end by a fraction of its about 0.02 log-scale spread. The positive row's
  own clauses keep their worst fills in `PROPERTY_RULES`.
  - Condition: the evidence page states the GLM arm's lost count beside any reading.
  - Related asymmetry: `red_reading` takes the default row's failed clauses at the plain reading,
    not at its worst fill. A larger `mine` only makes shared harder to reach, so the plain reading
    is the less conservative side. At 0 of 15,200 fits lost in the pilot this is immaterial.
    Record it in the `red_reading` docstring.

### Remaining notes (non-blocking, before registration)

- **r1.** `tests/unit/test_few_cluster_adaptive_design.py:771-772` accepts either owner in
  `READING_OWNERS` for every red row. So a row that `red_reading` reads as parametric would still
  pass the test if it were claimed by `X54-adaptive-learners`.
  - Fix: for each red positive, assert
    `red_cells.OWNERS[key] == READING_OWNERS[red_reading(summary, rows, cell)]`.
  - Assert that each red IID control takes its positive's owner.
  - Assert that every predicted red that is red has its key in `PREDICTED_RED_OWNERS`.
- **r2.** `nox -s docs` was not run on the roadmap rows. Run it before handoff, as CLAUDE.md asks.
