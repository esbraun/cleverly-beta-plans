# X120 (b) plan: `discharge-to-readmission`

Thread "Review discharge-to-readmission notebook". cleverly-tmle branch `claude/project-thread-894zmm`
from main `f430d8f1`. Docs-only part: no code, no study.

## Where the page stands on current main

The review (`reviews/ex-discharge-to-readmission.md`) ran at `d30703e`. Since then X108 and the
budget trim changed the page: the main path is now 1,975 of 2,000 words; the weights figure, the
truncation curve, the first fit's Kish count and the balance table landed in "Weights and balance
check by check" under "Go deeper"; refutation and sensitivity already open "Go deeper", which the
guide now allows when `interpret` reports them (`docs/development/example-notebooks.md`, word-budget
paragraph, after `e4fc29e8`). Re-check of each finding on `f430d8f1`:

| finding | state on main | action |
| --- | --- | --- |
| D2R-S1 few clusters | partly fixed: "with very few teams `cleverly` labels it experimental" | probe on the page's team data: 2 teams no interval, 3 experimental, 4 to 39 supported (G07, t reference), 40 supported (G05.cross_fitted). Reword to "labels it experimental or reports none", keep the link; pin in `check` by refits on the first 2 and 3 teams and `FEW_CLUSTER_THRESHOLD == 40` |
| D2R-S2 assessment comment | still says the others "run later ... or do not apply" | reword the code comment: deferred rows are calls with arguments (the truncation curve runs under Go deeper), unavailable rows are not built for this kind of fit yet |
| D2R-S3 negative control | still wrong | one sentence: a time-to-event fit takes no negative-control outcome, because the event indicators define who is still at risk; the team fit could take one, and these data hold none |
| D2R-S4 verdict scope | still wrong | per-program differences from `test.evidence`: first program, no out-of-fold predictions, 4 time points, another learner; team program, a binary end-of-study outcome, another learner, 100 clusters. Pin both in `check_refits` |
| D2R-S5 stamp | prints 0.2.8 already | re-execution refreshes the stamp |
| D2R-P1 refutation on main path | main path has 25 words left; the guide lets "Try to break the result" open Go deeper and `interpret` reports the refits | keep it under Go deeper; record the reason in progress.md |
| D2R-P2 three full summaries | still three | keep the first fit's full `summary()` (the one full summary, R12) and say which lines matter in its reading; `identify` prints the adjustment line and the four conditions with "data can check" from `risks.summary().tables`; `team-estimate` prints the estimate, interval, label, cluster count and each plan's followed count and largest weight in plain lines |
| D2R-P3 refusal paragraph | three reasons | one sentence naming the reason the refusal gives (no outcome for a patient whose dropout the replay removes), with the stress-surface link |
| D2R-U1 / EC-20 plots | weights figure done; no overlap, calibration or balance figure | see lessons 1 and 2 below |
| D2R-U2 team influence | missing | lesson 2 |
| D2R-U3 / EC-30 RMST and ratio | missing | lesson 3 |
| D2R-U4 truncation curve | done (cell `caps`) | none |
| D2R-U8 dropout checks | missing | one sentence in `evalue-reading`: no dropout tilt exists for a time-to-event fit yet (`missingness`, `tipping_gamma` unavailable; F16), so the drop-one refits and the replay are the readings of the dropout assumption |
| EC-31 curve that cannot dip | missing | lesson 3 |

## Lessons added under "Go deeper" (no main-path words)

1. **Extend "Weights and balance check by check"** (cells `balance`, `balance-reading`): add
   `plotting.overlap(result, censoring=True)` beside the weights figure, and print what it draws
   (per plan and check, the share of followers whose cumulative chance sits below 0.05 and the
   smallest cumulative chance; figures pair with printed values). Draw `plotting.balance(result)` next
   to the balance table the cell already prints. Reading adds two sentences.
2. **New lesson "Model checks on the team fit"** (new ids `team-models`, `team-models-reading`). The
   team fit is cross-fitted, so its nuisance report gives out-of-fold calibration, which is
   evidence; the first fit's in-sample logistic slopes are 1 by construction (the `plotting.notes`
   text says so), so the first fit gets one sentence, not a table. Print from
   `team_assessment.report("nuisance_models")`: role, decision, AUC, calibration slope and its SE.
   Probe values: treatment slopes 1.00 and 1.00 (SE 0.05, 0.04), censoring 0.88 and 1.12 (SE 0.17,
   0.14), end-of-study outcome 1.30 and 1.28 (SE 0.11, 0.08). Draw `plotting.calibration(team_result)`.
   Reading: the treatment and censoring models, on which the correction step leans, calibrate out of
   fold; the outcome model's slope above 1 means its predictions are too compressed, which fits the
   simulation (team quality moves readmission and no model sees the team), and the estimate stays
   on target in large samples when the treatment and censoring models are right (the page's own
   condition). Then `plotting.influence(team_result)` and its note: Kish effective count 27 of 100
   teams, so a few teams carry much of the uncertainty, which is why the few-cluster rule matters.
   Print the count from the figure's notes (the value the note carries).
3. **New lesson "Readmission-free days, the risk ratio, and a curve that cannot dip"** (new ids
   `restricted`, `restricted-reading`).
   - `study.identify(RegimeContrast(plans, reference="not offered", horizons=(90.0,),
     restricted_horizons=(90.0,))).estimate(method=method)` and `.rmst("offered", 90.0,
     versus="not offered")`: +7.75 readmission-free days of the first 90 (95% CI 5.19 to 10.31).
     Say that an event counts at the next check, so the grid value can exceed the exact-time one by
     less than the longest gap (30 days) (user guide `survival.md`, RMST section).
   - `result.ratio(risk("offered", 90.0), risk("not offered", 90.0))`: 0.714 (0.650 to 0.784), the
     ratio the E-value reads.
   - Both read `experimental`; say why in one sentence from the label owner page (no study checked
     these derived quantities on this fit), link `results-assessment.md`.
   - The hazard fit: `replace(method, models=replace(method.models, survival_model="hazard",
     pseudo_learner=None), targeting=Targeting(algorithm="one_step"))` on `risks`. Mechanism: the
     default fits each day's risk separately, so with few events between checks a later risk can come
     out below an earlier one; the hazard fit builds the curve from the chance of a readmission
     between checks, so it cannot fall. Probe: the six risks agree with the default within 0.0004,
     because the default curve already rises at every check (print the default's increments).
     Label `experimental` (no study covers the hazard fit on this grid); `isotonic=True` is the other
     route and moves nothing here (`isotonic_moves` empty). One sentence: switch when the default
     curve dips.

## Items considered and not added (recorded in progress.md)

- **EC-47 end-of-study SDR.** Probe at `f430d8f1` with the page's learners: team fit SDR
  -0.1334 (SE 0.0253, supported G26.clusters_200) against LTMLE -0.1319 (SE 0.0253), 0.06 SE apart;
  first program's day-90 difference identical to four decimals (and `experimental`). SDR's
  distinction is consistency when, node by node, either the mechanism or the regression is right in
  any mix (Lemma 4, `test_sdr_double_robustness.py` pattern P_D). Showing it needs a different learner
  per node, which the public `ModelSpec` does not take, or a law built so one learner class is wrong
  at node 1's mechanism and node 2's regression only. Neither the readmission law nor the team law is
  such a law, so SDR reads the same as LTMLE here, and no page fits it without a new generator. The
  technical reference (`longitudinal-tmle.md`, "The sequentially doubly robust estimator") shows the
  distinction with the test's law. No page change.
- **EC-34 survival DR-TMLE.** Probe with `survival_model="hazard"`, in sample: day-90 difference
  -0.1740 (SE 0.0237) against TMLE -0.1753 (SE 0.0239); with an intercept-only outcome model -0.1742
  (SE 0.0242) against -0.1745 (SE 0.0240). Its distinction is a repeated-sample property of the
  interval, invisible on one draw, and every survival DR-TMLE fit here reads `experimental`. Add one
  sentence to the estimate-reading Details dropdown (outside the budget) pointing to the survival
  user guide's "Keep the interval when one set of models is wrong"; no cell.
- **EC-33 survival C-TMLE.** Two covariates, nothing to select (review, "Considered").
- **D2R-U5 exact-time fit, D2R-U7 targeted rule, EC-42 learned rule.** Not in part (b)'s required
  scope; optional items that add a second method or design. U5 compares different nuisance models
  and binning, and its continuous-time fit needs the default Cox library (4.7 s, two
  `ConvergenceWarning`s). Not added.

## Tests and checks

- Callback `tests/unit/tutorial_semantics/discharge_to_readmission.py`: new assertions for the
  few-cluster sentence, P2 prints (estimate, label, max weight 58.2, cluster count), lesson 1
  (overlap figure title, printed shares), lesson 2 (slopes, Kish 27 of 100), lesson 3 (RMST 7.75,
  interval, ratio 0.714, labels, hazard within 0.0004, curve rising). S4 pins in `check_refits`.
  `NARRATION_SOURCES` entries for decimals read across sections.
- Re-execute with `scripts/execute_notebook.py`; `ruff format`/`ruff check` the notebook first.
- Run: `pytest -q tests/unit/test_documentation_runtime.py -k discharge` (fast), then
  `-m slow -k discharge_to_readmission`; `tests/unit/test_documentation_links.py`;
  `python -m tests.prose` and `--update`; `nox -s docs`; `python -m tests.docs_impact`.
- Main path stays under 2,000 words (S1 adds about 5 words).

## Remediation of the plan review (`b-plan-review.md`)

1. RMST: the lesson prints each plan's grid restricted mean and the difference, and fits the same
   question on exact readmission days (`grid="continuous"`, default libraries, about 5 s,
   `restricted_horizons=(90.0,)`). Reading: the risks by day 30, 60 and 90 are the same quantity on
   both fits, but the grid counts each readmission on the check that recorded it, which adds days to
   each plan in proportion to its readmissions, so the grid overstates each plan's mean and here
   understates the gain (7.75 against 9.94). The exact fit's Cox library can stop short of its
   strict convergence target on these tied dropout days; the cell silences `ConvergenceWarning` with
   that comment. Both read `experimental`, with the reasons the labels give.
2. Calibration: the cause given is the logistic penalty (C=1) shrinking the early-readmission
   coefficient, which is near-separated (every `readmitted_30 = 1` row is readmitted by day 90). The
   lesson adds an unpenalized refit (`LogisticRegression(C=1e6)` as the outcome learner) as the
   witness: slopes near 1, estimate moves by 0.0002, because the correction step leans on the
   treatment and dropout models, which calibrate.
3. Kish: printed from `team_result.diagnostics.influence()`, read against the about 33 of 100 that
   normally distributed team totals would give; no tie to the few-cluster rule.
4. U8: no check on the page tilts dropout; the E-value and the replay both keep dropout random given
   the recorded past.
5. Order under "Go deeper": "Try to break the result" first (refute, refute-generated; the
   `contrast_fit` refit moves into `refute`), then the missing-confounder lessons, then method
   evidence, weights and balance, caps, and the new lessons.
6. "Which lines matter" goes in the estimate-reading Details dropdown.
7. `evalue` prints only the risk ratio with its interval (`result.ratio`, which also covers EC-30's
   ratio), the two E-values and the warning; the restricted lesson drops its ratio.
8. Hazard wording: the one-step hazard fit cannot fall; an iterative hazard fit can. The default can
   dip because it corrects each horizon on its own. Both fits estimate the same risks, so they should
   agree up to estimation noise. Run `isotonic=True` and print its moves.
9. New cells use names no refit cell binds; `pytest -k refit` pin checks the rule.
10. Fix the malformed dropdown in `assessment-reading`.
11. Few-cluster pins with `n_folds=min(5, J)`, `CLUSTER_INTERVAL_FLOORS["ltmle_cross_fitted"] == 4`,
    `MINIMUM_T_REFERENCE_CLUSTERS == 3`.
12. "Close to 1" for the first fit's in-sample slopes.
13. The balance cell prints the per-covariate, per-check values the figure draws.
14. EC-47 reason corrected in progress.md: `ModelSpec` separates earlier-node and last-node
    learners, but learners get unnamed arrays, and the one covariate the nodes read differently is
    weak; no law on this page shows the distinction.
15. Overlap figure paired with the treatment model's AUC and mean predicted chance from the
    nuisance report, and the share below the limit.
