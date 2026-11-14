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
