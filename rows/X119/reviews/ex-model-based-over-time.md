# Docs review: `docs/examples/model-based-over-time.ipynb`

Reviewer thread: ex-model-based-over-time. Scope: this one notebook ("Three offers after discharge:
g-formula and blip models") in `esbraun/cleverly-tmle` at `origin/main` `d30703e` (0.2.8). Nothing
was edited and no PR was opened.

## How this was checked

- Read `CLAUDE.md`, `docs/development/writing-for-readers.md`, `docs/development/example-notebooks.md`,
  `docs/technical-reference/index.md`, the technical pages `parametric-gformula.md` and
  `structural-dynamic-effects.md`, the two method-evidence pages, `user-guide/longitudinal.md`,
  `examples/index.md`, `docs/README.md`, and the callback
  `tests/unit/tutorial_semantics/model_based_over_time.py`.
- Installed the package from `d30703e` in a scratch venv and re-ran every code cell **except the
  `refute` cell** (the only refit cell) in one namespace, comparing stdout with the stored output.
  Result: every stored output reproduces byte for byte after trailing-space stripping, except the
  version line (`cleverly 0.2.4` stored, `0.2.8` now). So no number on the page is stale against
  current code. The `refute` cell was only checked statically.
- Ran small probes with explicit GLM learners to test the missing-use candidates below. Probe
  results are quoted per finding. No refit cell (`refute`, `simulated_confounding`, `benchmark`,
  `stability`) was run.
- Marks: **verified** = checked against code or a run on `d30703e`. **guess** = inferred, the
  implementing thread should confirm.

## Methods and tools the notebook uses

`make_recovery_score`, `recovery_score_protocol`, `CausalStudy`, `LongitudinalTreatment`,
`RegimeMean`, `study.identify`, `ParametricGFormulaMethod` (`ModelSpec`, `GLM`, `Runtime`,
`covariate_learner`, `n_draws`), `result.contrast`, `result.simulation.monte_carlo_share`,
`result.assess()` (only the `support` report), `snmm()` (`blip_features`, `n_folds=5`,
`blips.contrast`, `blips.check_model(q_bounds=...)`), `validation.refute` on the blip fit
(`placebo`, `subset`, `random_common_cause`), and a drop-one-covariate refit for sensitivity.
Status: g-formula reads `supported` (row `G29.g2_g5`), blips `supported` (`G42.three_nodes`),
`check_model` and the refutation `experimental` and `descriptive`.

## Claims that held up (no finding)

Every narrated number matches a stored output, and the callback pins them. The generator claims in
the graph table (offer lowers day-10 symptoms only for patients who live alone; day-10 offer lowers
day-20 symptoms a little for everyone and more for them; `discharge_risk` enters offers and score
only) match `src/cleverly/datasets/recovery.py` lines 1-60 and `_LAW`. The blip conditions ("models
of who is offered right, blips linear in the named columns") match
`structural-dynamic-effects.md` ("consistent when every own-node treatment nuisance converges").
The `MonteCarloWarning` threshold of 10% matches `parametric-gformula.md`. The method-evidence
table matches both study pages (law G2/G5 rows, ten folds and 2,000 rows for the blip study).
`refute` with `descriptive` verdicts is correct: the calibrated cells B3 and SN1 cover two nodes
and, for SN1, intercept-only blips (`method-evidence/refuter-calibration-longitudinal.md`
Limitations), and this page has three nodes. The sweep probe files exist in the repository.

## Findings

| id | kind | size | where |
| --- | --- | --- | --- |
| MBT-01 | STALE | S | `gformula-heading`: wrong note number |
| MBT-02 | STALE | S | `setup` stamp: version 0.2.4 |
| MBT-03 | STALE | S | `identify-reading`, `where-next`: TMLE pointer and missing sibling |
| MBT-04 | STALE | S | `compare-reading`, `method-evidence`: evidence for the model check and refutation |
| MBT-05 | MISSING-USE | S | `identify`, `gformula-plans`: `RegimeContrast` |
| MBT-06 | MISSING-USE | M | `refutation-heading`, `refute`: refute the reported method |
| MBT-07 | MISSING-USE | M | no TMLE fit |
| MBT-08 | MISSING-USE | L | `interpret`: a targeted plan |
| MBT-09 | MISSING-USE | M | no figure |
| MBT-10 | MISSING-USE | S | `assessment`: blip-model positivity and offer-model report |
| MBT-11 | MISSING-USE | S | `gformula`: interval caveat, bootstrap, simulation report |
| MBT-12 | MISSING-USE | M | `snmm`: effect-by-group helper; study route for blips |
| MBT-13 | MISSING-USE | S | user guide cross-link |
| MBT-14 | MISSING-PAGE | S | `assessment-reading`: what the overlap model cannot see |
| MBT-15 | MISSING-PAGE | S | `docs/development/example-notebooks.md`: no sensitivity row for these fits |
| MBT-16 | MISSING-USE | S | optional generated-outcome checks |

Counts: STALE 4, MISSING-USE 10, MISSING-PAGE 2.

### MBT-01 (STALE, S) wrong note number in the g-formula introduction

- Cell `gformula-heading` (cell 16) says the simulation reads no offer model, "note [2]'s
  'natural-treatment model'". In the stored `gformula` output, note [2] is the simultaneous-bands
  note; the note that names the natural-treatment model is **[3]**. The asymmetric-interval note is now [1]
  (the last edit of this notebook was "the asymmetric interval screen (Fix-3)", guess that it moved
  the numbering). A re-run on `d30703e` prints the same three notes (verified).
- Fix: point at the note by its first words ("the note that begins 'The interval holds only if
  every covariate model…'") or drop the number, so a later note insertion cannot break it again.

### MBT-02 (STALE, S) stored version and stamp

- `setup` prints `cleverly 0.2.4`; the notebook stamp records `cleverly_version 0.2.4` and commit
  `d91a8c51` with `cleverly_worktree_clean: false`. Main is 0.2.8. Re-running all non-refit cells
  reproduces every other output (verified), so only the version line moved. The site shows the old
  version to readers.
- Fix: re-execute and re-stamp with `scripts/execute_notebook.py` after the other fixes land, then
  `--check`. The `refute` cell was not re-run here, so the check on it is still owed (guess that it
  is unchanged: the refit seeds are fixed).

### MBT-03 (STALE, S) the TMLE pointer goes to the wrong sibling

- `identify-reading` says TMLE "(in the weekly outcomes example)" needs only all offer models or
  all score models right. `weekly-outcomes.ipynb` is a repeated weekly outcome with `IPSI`/`SDR`.
  The end-of-study three-decision LTMLE page is `sequential-offers.ipynb`
  (`docs/development/example-notebooks.md` line 348, `docs/README.md` method table).
  `where-next` links weekly outcomes and discharge-to-readmission but not `sequential-offers`.
- Fix: link `sequential-offers.ipynb` in both places and say which sibling shows what.

### MBT-04 (STALE, S) evidence statements for the model check and the refutation

- `compare-reading` says the check reads `experimental` because "no simulation study covers it for
  this kind of fit". A registered study does measure this check: `structural-nested-mean.md`
  families `warning_rate` (size, laws S2, H, SP, n = 1,000 and 2,000, two and ten folds) and `power`
  (law LU). The printed reason is different: nearest row `G08.cross_fitted` differs on outcome and
  treatment, and `StructuralModelCheck.support` (`structural.py` around 2248) is `supported` only
  when both the structural and the LTMLE contrasts sit on one row. So the label is held down by the
  LTMLE half (bounded continuous outcome, GLM learners), not by a missing study of the check
  (verified print; reading of the cause is a guess).
- `method-evidence` lists two studies and says nothing of the refutation or the check. The refutation
  is `descriptive` because cells B3 and SN1 of `refuter-calibration-longitudinal.md` are two-node
  and (SN1) intercept-only. `example-notebooks.md` ("How we know the method works") asks for one
  sentence for each part of the page no study covers.
- Fix: reword both claims to what the studies cover and add the two gap sentences (check: two-node
  laws, ten or two folds, GLM LTMLE half; refutation: B3 and SN1 scope).

### MBT-05 (MISSING-USE, S) `RegimeContrast` instead of `RegimeMean` plus a hand contrast

- The page asks for the gain of `always` over `never` but identifies with
  `RegimeMean(plans, reference="never")`. On the g-formula the `reference=` is inert: the result has
  only the two `ey_regimen` rows (verified), so the page builds the gain with
  `result.contrast(lambda …)` twice (cells 19 and 22) and again in the sensitivity loop.
- `RegimeContrast(plans, reference="never")` with the same method returns
  `ate_regimen[always vs never]` 10.66 [9.49, 11.82], `supported` (`G29.g2_g5`), identical to the
  contrast cell (verified). It is what `sequential-offers`, `weekly-outcomes`,
  `discharge-to-readmission` and `longitudinal-survival` use.
- Fix: identify the gain with `RegimeContrast` and keep one `RegimeMean` fit only where the two
  levels are shown against the truth. This also unlocks MBT-06 for the g-formula. Callback keys
  `difference`, `wrong_difference`, `move_rows` need updating.

### MBT-06 (MISSING-USE, M) refutation is run on the secondary method

- `refutation-heading` says the checks use the blip model "because it reports the gain as one
  estimate", while the page reports the g-formula. After MBT-05 the g-formula reports the gain as one
  estimate too. `refute` handles g-formula fits: `validation/refute.py` around 1277 special-cases
  `parametric_gformula` (it refuses `noise_nodes=True`), and `refuter-calibration-longitudinal.md`
  has a g-formula cell B3. B3 is two nodes only, so a three-node fit prints numbers with
  `passed=None`, as the blip fit does (guess: not executed, refit cell).
- Fix: refute the g-formula gain with `placebo`, `subset`, `random_common_cause` and keep or trim the
  blip refutation. Needs `REFIT_CELLS` and `check_refits` updates in the callback. Cost guess: 60
  g-formula refits at about 0.6 s each, inside the 5 minute refit budget.
- Optional extension, unverified for the g-formula: `negative_control_outcome` needs a pre-treatment
  measure, which these data lack, so it stays out.

### MBT-07 (MISSING-USE, M) no TMLE fit on a page about three decisions and a continuous score

- `identify` lists `tmle`, `sdr`, `ipsi`, `gcomp`, `ipw` and `parametric_gformula` as methods that fit.
  The page fits two non-TMLE methods and meets LTMLE only inside `check_model()`. The page's own text
  says TMLE "needs only all its offer models or all its score models right, and no form for the
  effects", which is the contrast the page is about. The project rule is TMLE-first.
- Probe (verified, in sample, GLM learners, `q_bounds=RECOVERY_BOUNDS`): `TMLEMethod` gain 10.42
  [9.08, 11.73], truth 11.22 covered; label `experimental` (nearest row `G08.in_sample`, differing on
  outcome and treatment). `GComputationMethod` 10.52 [9.23, 11.79], `experimental`. `SDRMethod`
  returned the same 10.42 as TMLE (guess: the targeting step is inert with linear Gaussian GLMs).
- Fix: fit LTMLE (`TMLEMethod`) on the same `RegimeContrast` and add it as a column of the comparison
  table, explaining the `experimental` label in one sentence. This satisfies the comparison rule of
  `example-notebooks.md` (it teaches a real distinction: no covariate or effect model), so it is not
  "an estimator only as a reference value". Open design question for the row: whether to register a
  longitudinal-TMLE row for a bounded continuous outcome with GLM learners so the label can read
  `supported`.

### MBT-08 (MISSING-USE, L) a targeted plan, which the conclusion says was not estimated

- `interpret` ends the conclusion with "the page did not estimate a targeted plan", after finding
  that most of the gain is the discharge offer among patients who live alone. The scenario (limited
  navigators, offers that react to symptom flags) calls for it, and the g-formula accepts it.
- Probe (verified): a known rule `offer at discharge if lives_alone; at day 10 and day 20 if the flag
  is set` as `DynamicRegimen("targeted", (r1, r2, r3), rule_kind="known")` gives gain against never
  5.86 [5.26, 6.46]; a known stochastic policy (0.9 where the rule says offer, 0.1 otherwise) gives
  5.80 [5.23, 6.38]. Both read `supported` (`G29.g2_g5`).
- Needed for a proper page section: (a) a truth for a dynamic plan, since `recovery_score_truth`
  (`datasets/recovery.py` line 168) takes three fixed offers only; the flags are binary, so it is a
  finite sum, (b) the expected number of offers per patient, because the point of targeting is cost,
  (c) a second method for the rule: `snmm()` refuses rules, so LTMLE (MBT-07) is the cross-check.
- Side finding for a code or evidence owner (verified): `_support.py` line 1010 classes a known
  deterministic rule as `static`, and row `G29.g2_g5` (`_support_rows.py` line 5491) has cells
  contrast, `policy_b`, `treat_all`, `treat_none`, `odds_x2` but no rule cell. The `rule` cell sits
  only on the binary row `G29.g1`. So a known rule on the Gaussian fit reads `supported` with no
  study cell behind it, and `parametric-gformula.md` lists "static, known stochastic and odds-tilt"
  for that row. Either add a rule cell to the G2 law or classify the rule separately.

### MBT-09 (MISSING-USE, M) no figure on the page

- The notebook has no image output. Calls that ran on its fits in `d30703e` (Agg backend, verified):
  `plotting.forest(result)` and `plotting.forest(blips)` (accept `truth=`, which simulated data can
  pass), `result.plot()` on the g-formula, `plotting.overlap(blips)` (documented in
  `docs/api/plotting.md` "A structural nested mean fit draws, in `overlap`…"), `plotting.influence`
  on both, `plotting.calibration(result)`.
- Refused with a clear reason (verified): `overlap`, `weights`, `balance` and `covariate_balance` on
  the g-formula, `covariate_balance` on the blip fit, `curve` (one end-of-study number), `learners`
  (no Super Learner). The messages say the g-formula "estimates no treatment mechanism", while
  `assess()` on the same fit does print an overlap table from its offer models. That mismatch is a
  code or wording question for the plots owner, not a page error.
- Fix: one forest figure of the plan means and gain against the truth, one overlap figure for the
  blip model's offer models, each beside printed values (`example-notebooks.md`, "Pair every figure
  with printed values"). Update `REFIT_CELLS` only if a cell reads a refit name.

### MBT-10 (MISSING-USE, S) blip-model positivity and the offer-model report are not read

- `Check overlap` reads only the g-formula's offer models. The blip fit has its own positivity
  record, `blips.structural_diagnostics` (smallest standardized eigenvalue per time point 0.2758,
  0.4277, 1.0 and 0.0% of offer probabilities near 0 or 1 here, verified) and `blips.assess()`
  lists what ran and what did not. `result.assess()` on the g-formula also has a `nuisance_models`
  report (in-sample log loss and calibration slope of the three offer models) that the sibling
  longitudinal pages print.
- Fix: print the structural positivity table and read it in two sentences, naming the fit it comes
  from (rule in `example-notebooks.md` line 242).

### MBT-11 (MISSING-USE, S) the g-formula interval is the package's own derivation

- `parametric-gformula.md` ("Inference"): "No published analytic variance exists for the simulation
  form"; McGrath et al. (2020) use the nonparametric bootstrap. The page never says so, and it does
  not offer the bootstrap as a check, although the full-refit bootstrap runs on this fit.
- Probe (verified): `Inference(n_bootstrap=5)` on the g-formula gain takes 1.2 s in total, so B near
  100 stays inside the 60 s cell budget (guess, measured only at B = 5).
- Also not printed: `result.simulation.summary()`, which lists the three fitted models, their rows
  and learner, and which `user-guide/longitudinal.md` shows.
- Fix: one plain sentence on the interval's status and one bootstrap standard error beside the
  analytic one, plus the simulation summary.

### MBT-12 (MISSING-USE, M to L) blip effects by group, and the study route for blips

- Cell `snmm` hand-builds names such as `blip[offer_discharge:1.0:lives_alone]` and loops over a
  `FEATURES` dict to get each group's effect, with a comment that it "assumes one 0-or-1 feature".
  `StructuralNestedMeanResult.blip(node)` returns a raw coefficient matrix only
  (`structural.py` line 2541), and `contrast` is the sole route to an effect. A small helper (an
  effect for named feature values with its interval) would remove the loop (M, API).
- `snmm()` is a function outside the study route: `methods.py` has no structural method class and
  `snmm()` takes no protocol. The blip result's `provenance.protocol_fingerprint` is `None`, while
  the g-formula's is `5e57c2802512c56d` (verified). So the page's second method carries no study
  description and the `identify` conditions table does not list it (L, code; consider its own row).

### MBT-13 (MISSING-USE, S) the user guide does not link back

- `user-guide/longitudinal.md` sections "Estimate structural blips" and "Simulate the parametric
  g-formula" never link the tutorial that shows both, although the tutorial links to the guide and
  the guide links `sequential-offers` twice. Fix: one link in each section.

### MBT-14 (MISSING-PAGE, S) what the overlap reading cannot see

- `example-notebooks.md` line 242 requires an overlap reading to name its fitted model and say what
  that model cannot see. `assessment-reading` states the numbers (206.5 of 495, 42%) and
  `assessment-heading` names the offer models, but neither says that a clean result of a fitted model
  does not prove overlap (the `identify` note says it). "Worry when that share falls to a few
  percent" has no source (guess; `weekly-outcomes` uses a similar line).
- Fix: add the limit in one sentence and source or drop the threshold.

### MBT-15 (MISSING-PAGE, S) the dev guide's sensitivity table has no row for these fits

- `docs/development/example-notebooks.md` "Sensitivity analysis for each kind of fit" has no row for
  the parametric g-formula or the structural nested mean fit. This page follows the longitudinal TMLE
  row by analogy (drop one covariate, print the move in standard errors). `result.assess()` says why
  nothing else runs: no longitudinal bound (roadmap F16), `simulated_confounding` only with no
  time-varying covariate after node 1, and for the blip fit no omitted-variable bound or E-value
  (no representer derived), verified in the printed "Not run" tables.
- Fix: add two rows with the refit recipe and the refusals to state in one sentence each.

### MBT-16 (MISSING-USE, S, optional) generated-outcome checks

- `validation-methods.md` ("Longitudinal refutation") lists `dummy_outcome`, `simulated_outcome` and
  `plasmode` for longitudinal fits, and `example-notebooks.md` allows them only when the reading adds
  to the conclusion. For the g-formula a plasmode check is a natural reading of "does the method
  recover a frozen law", but whether they run on a parametric g-formula or blip fit is **unverified**
  (not executed). Treat as a low-priority probe, not a requirement.

## Suggested roadmap groups

1. **Fix this page now (S, one PR):** MBT-01, 02, 03, 04, 05, 10, 11, 13, 14. Re-stamp last.
2. **Checks on the reported method (M):** MBT-06, 16, 15. Depends on MBT-05.
3. **Second and third method (M):** MBT-07, 12 (helper only). A TMLE column and the `experimental`
   label question.
4. **Targeted plan section (L):** MBT-08, with the truth extension in `cleverly.datasets` and the
   `G29.g2_g5` rule-cell decision.
5. **Figures (M):** MBT-09, which also fits the plots priority.
6. **Code gap, own row:** MBT-12 study route for `snmm()` (L), and the plots-versus-assess overlap
   wording for the g-formula.
