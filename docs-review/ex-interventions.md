# Docs review: `docs/examples/interventions.ipynb` ("Three offer policies")

Reviewed against `esbraun/cleverly-tmle` at `origin/main` d30703e6 (version 0.2.8), 2026-11-25. Read-only: no
docs or code were edited and no PR was opened.

## How this was checked

- Read `CLAUDE.md`, `docs/development/writing-for-readers.md`, `docs/development/example-notebooks.md`,
  `docs/technical-reference/index.md`, the notebook, and its callback
  `tests/unit/tutorial_semantics/interventions.py`.
- Installed `cleverly` 0.2.8 from the checkout and re-ran the 12 ordinary (non-refit) code cells exactly as
  written, comparing stdout with the stored outputs. Every cell reproduces byte for byte except the version
  line in `setup` (stored `0.2.6`, now `0.2.8`). So no printed number of the non-refit cells is stale.
- The four refit cells (`bound`, `refute-regimes`, `sensitivity`, `sensitivity-other`) were **not** re-run
  as written (instruction). I did call their APIs on the notebook's own fits in small probes
  (capability tables, `refute_refusal`, one 2x2 `simulated_confounding` grid, `omitted_confounding` at one
  strength, `truncation_curve`, plots). The `bound` numbers I re-derived (robustness value 0.394 / 0.364,
  largest shift 0.0621, limits [0.0439, 0.1880] at cf_y 0.3 / cf_d 0.2) agree with the stored output.
- Compared with the Fix-9 landing branch (`fix9/landing` at 5a740195), which already re-executes this notebook.
- Ran `python -m tests.prose --path docs/examples/interventions.ipynb`: no gated finding, 43 long-sentence
  advisories (style, skipped).

## Methods and tools the notebook uses

- TMLE of a point treatment (`TMLEMethod`, `ModelSpec`, `CrossFitting`, `Targeting(q_bounds)`, `Runtime`):
  CV-TMLE with 3 folds for the screen and the nudge, one in-sample fit with `density_bins=40` for the raise.
- Estimands: `RegimeContrast(Static, Static, Rule(rule_kind="known"))` (`ate_regime`), `IncrementalEffect`
  (`ate_ipsi`), `ModifiedTreatmentPolicyEffect(Shift)` (`ate_policy`); `result.contrast(...)`; simultaneous bands
  (printed only in the screen's summary).
- `StudyProtocol` through `navigation_protocol()` and `dataclasses.replace`; `study.identify`.
- Assessment: `assess().attention`, `report("support")` (screen, raise, nudge), `report("nuisance_models")` (nudge only).
- Sensitivity: `robustness_value`, `benchmark`, `omitted_confounding` (screen only), `simulated_confounding`
  (all three, treatment-only grid).
- Refutation: `refute(placebo, subset)` on the screen only.
- Data: `navigation_data`, `nonlinear_bounded_dgp`, `make_shift_dose`.

## What I checked and found correct

The seven static claims about refusals match the code: the omitted-variable bound refuses the nudge
(`omitted_variable.py:426`, by design) and the continuous-dose raise (`omitted_variable.py:678`, gap X82);
`evalue` refuses all three (`evalue.py:727`, `evalue.py:647`); `marginal_bounds` refuses all three;
`placebo`, `subset` and `random_common_cause` are accepted on all three fits (`refute_refusal` returns `None`);
`plasmode` refuses the raise (`refute.py:3147`, "no law of a continuous treatment");
`truncation_curve` refuses the nudge (`positivity.py:1284`). The study-protocol changed-field sets are asserted by
the callback (`interventions.py:182-199`). Guide checks that pass: seeds, `n_jobs=1`, explicit cheap learners,
`result.contrast` for the gaps, no refusal shown as a lesson, sensitivity rows for a regime, an incremental fit and a
continuous shift match `example-notebooks.md:273-275`.

## Findings

Ids are `IV-` plus the kind letter. Sizes: S under about 2 hours of editing and a callback touch, M a half day
including a re-execution, L more. "Cell" is the stable cell id.

### STALE

| id | cell | finding and evidence | proposed fix | size |
| --- | --- | --- | --- | --- |
| IV-S1 | `setup` | The stored output prints `cleverly 0.2.6`, and the stamp records 0.2.6 commit 5366deb with a dirty worktree. Main is 0.2.8. The fast tier cannot see this (`scripts/execute_notebook.py` docstring: digests do not see a library change). The 12 ordinary cells still reproduce, so only the version line and stamp moved. The Fix-9 landing branch does not touch `setup`, so it keeps 0.2.6 as well. | Re-execute with `scripts/execute_notebook.py` once, after the raise-section edits (IV-S5 and the other raise items) land, so there is one stamp. | S |
| IV-S2 | `bound` (dropdown) | "No simulation study covers these limits for a regime contrast" is too broad. `docs/technical-reference/method-evidence/ovb-limit-coverage.md` cell O3 covers `ate_regime[coin vs always]` (rows `coin_vs_always_lower/upper`, 0.9500 and 0.9537 coverage, gated pass; lines 16 to 26, 51 to 54). What is true is the runtime wording, "No validation study licenses the one-sided limits for this kind of fit" (stored `omitted_confounding` summary). | Say the registered study covers a stochastic regime with saturated models, and none covers a deterministic rule with boosted, cross-fitted models; link `ovb-limit-coverage.md`. | S |
| IV-S3 | `surface-intro` | "on a 0-to-1 score that strength would be a coefficient on the log-odds scale with no plain meaning" is stale. `SimulatedConfoundingCell.induced_outcome_association` (`simulated_confounding.py:204-207`, set at `:2046-2056`, printed in the "Associations" table) reads the outcome strength as a correlation, and `example-notebooks.md:273` tells the page to read it that way. I confirmed on the screen fit (grid outcome 0.3 gives outcome association -0.216, treatment association -0.002). | Replace the sentence and add the outcome axis (IV-U1). | S (M with IV-U1) |
| IV-S4 | `refute-regimes-reading` (dropdown) | The dropdown quotes a 400-refit result from `reviews/x86d/` and `reviews/x86d-bounded/` "in the project's plans repository". Neither path exists in `cleverly-beta-plans` HEAD (no file or note mentions it; the plans repo deletes finished rows) and is not in `cleverly-tmle`. The plans repo is private, so a reader cannot follow it. The callback has no assertion on these numbers (`grep x86d tests/unit/tutorial_semantics/interventions.py` is empty). Guess: the logs exist only in git history. | Either commit the summary log under `reviews/notebook-review/probes/` and assert it in `check` as `example-notebooks.md` (source rule for repeated-draw numbers) requires, or drop the numbers and keep the one-sentence gist. | S |
| IV-S5 | `title`, `dose-fit-heading`, `dose-fit`, `dose-fit-reading`, `failure-mode`, `shift-support`, `shift-support-reading`, `interpret`, `sensitivity-other` | Pending, not a current defect. The Fix-9 landing branch (`fix9/landing`) re-executes and re-narrates all of these: the raise estimate becomes 0.778 (0.759 to 0.797), effective sample sizes 78.2%, 79.2% and 43.0%, average weights 0.99 to 0.96 ("a little low"), nudge unchanged, raise movement -0.9 becomes -1.1. Its dropdown admits that the 120-draw `sweep_dose.py` probe was "not repeated with the smooth reading". It also edits the callback and `point-treatment-tmle.md`. | Do not edit these cells before the Fix-9 PR merges. After it merges, rerun `reviews/notebook-review/probes/interventions-final/sweep_dose.py` (120 draws, new density) and refresh the quoted 114 to 117 coverage and 1.03 to 1.05 weights, or drop the dropdown. Blocks IV-U3 (raise part), IV-U4 (raise part), IV-U5 and IV-U6. | M |
| IV-S6 | `protocol` (code comment) | The comment lists the ten fields "in the order the output prints them" but puts `horizon` right after `time_zero`; the printed order is population, eligibility, follow-up start, strategies, versions, outcome, horizon, and so on. | Reorder the comment to the printed order. | S |

### MISSING-USE

| id | cell | finding and evidence | proposed fix | size |
| --- | --- | --- | --- | --- |
| IV-U1 | `sensitivity`, `sensitivity-other`, `surface-intro` | The simulated-confounder surface uses only treatment cells (`outcome=(0.0,)`), which measure mislabeled offers, not confounding (the induced treatment association is about 0). `example-notebooks.md:273-274` asks regime and shift fits for outcome-axis cells read through `induced_outcome_association`. The screen's fit supports it: I ran a 2x2 grid with `outcome=(0.0, 0.3)` without failure. | Add outcome strengths to the grid for the screen and the nudge (a 3x3 grid refits about 9 times each at about 1 s), print both associations, and read them as a confounding stress surface, not a bound. The raise cell waits for Fix-9. | M |
| IV-U2 | `refute-regimes` and `refute-heading` | Only the screen is refuted, with only `placebo` and `subset`. `example-notebooks.md:282` expects `placebo`, `subset`, `random_common_cause` at the default R, and the checks rule says every fit's conclusion needs them. The page skips `random_common_cause` and the nudge and raise "because each adds 20 refits". All three fits accept the three tests (`refute_refusal` returns `None` for each). Of the 17 sibling tutorials that call `refute`, 15 name `random_common_cause` in a code cell (the other two, `point-treatment-tmle` and `randomized-pilot`, may rely on the default test set; not checked). Refits are cheap here (fits take about 1.1 s, 1.0 s and 3.3 s). Timing guess: the full set at R = 20 adds about 3 to 4 minutes, which strains the 5-minute refit budget (`example-notebooks.md:156-157`). The section also sits under "Go deeper", while the outline lists "Try to break the result" on the main path (judgement: the page's own lesson is the staffing limit, so deeper placement may be right). | Add `random_common_cause` for the screen, `placebo` and `subset` for the nudge, and `placebo` for the raise (R = 10 if the budget binds), each with a short reading; keep one sentence naming the checks the page skips. Update `REFIT_CELLS` and the callback. The raise part waits for Fix-9. | M |
| IV-U3 | `regime-fit`, `incremental-fit`, `dose-fit` | The readings never state the support label of the nudge or the raise. From `to_frame()`: the nudge is `experimental` ("No registered study covers this configuration. Nearest row: T02.continuous"), the raise reads `supported` with a `support_limits` note ("One paired calibration leg is red.; RM18-comparator-density ..."). Cell `regime-fit-reading` teaches the reader to report an `experimental` label, then the other two fits drop the column. The raise's `supported` label also sits oddly beside "no study checks these fits exactly as they run here". | Print `estimand` and `support` beside each estimate, and add one sentence each, linking `method-evidence/validation-grid.md`. The raise part waits for Fix-9 (its label may change). | S |
| IV-U4 | `regime-support`, `regime-support-reading` | `result.diagnostics.truncation_curve()` works on the screen fit and answers the page's open question directly. The fit's own Note [4] points to it ("cleverly limited the estimated treatment probabilities ... for 7 of 3,000 rows ... truncation_curve() shows the estimate under other limits"). Output: the estimate moves at most 0.0018 (0.29 standard errors) across limits from 0.001 to 0.2, with 0.2% of rows capped at the fitted limit. The nudge refuses it by design (`positivity.py:1284`), so say so in one sentence. Possible code defect (guess): on the raise fit the curve prints `nan%` capped and zero change for every limit, so do not use it there; ask the Fix-9 owner. | Add a three-line curve summary for the screen and rewrite the "cap changed no weight" sentence to cite it. Send the raise observation to the Fix-9 thread as a question. | S |
| IV-U5 | whole page | The page has no figure. Plots that run on these fits: `forest` (all three), `overlap` (screen, nudge; the raise gets a `DataError` pointing to `check_policy_support`), `curve` (nudge and raise; the screen needs `levels=`), `calibration` (screen, nudge), `influence` (all three), plus `confounding` and `sensitivity` for the sensitivity objects. Other tutorials with figures: `point-treatment-tmle` (2), `cross-fitting`, `collaborative-tmle`, `survey-nonresponse`, `weekly-outcomes`, `msm-projections` and `discharge-to-readmission` (1 each). Not required by the guide, so this is a judgement item. | Optional. Add two figures with their printed companions: the screen's overlap plot beside the weight table, and the raise's effect-by-size curve beside the ratio table. | M |
| IV-U6 | `dose-identify-reading` | "A limit computed from these data would make the policy depend on the sample, a different question." The library now fits exactly that question when it is declared: `Shift(1.0, cap=DoseQuantile(0.9), target="population")` or `SupportBoundary(LinearQuantileRegression(...))` on a point fit (`interventions/tuning.py`, `policy.py:288-296`, `docs/user-guide/estimands.md:493-504`, `scope-and-refusals.md:942`, label `experimental`). The sentence is accurate for an undeclared cap but gives the reader no route. | One sentence plus a link to the user guide section. Edit the cell after Fix-9 merges. | S |
| IV-U7 | `where-next` | Links only `sequential-pricing`, `msm-projections` and `point-treatment-tmle`. The screen's cut-off "fixed in advance" leads to "which cut-off?" (`treatment-rules.ipynb`: learned rules, random offers, the value of a learned rule); the nudge has siblings for categorical odds (`schedules-and-intensity.ipynb`) and over time (`weekly-outcomes.ipynb`); `plots.ipynb` draws the same checks. `example-notebooks.md:337-344` assigns those families to those pages. | Add the links by notebook file name (rule at `example-notebooks.md:253`). | S |
| IV-U8 | `regime-support` | Cell `regime-fit-reading` says the interval needs both models reasonably accurate, but only the nudge gets a treatment-model check. `assess().report("nuisance_models")` on the screen gives propensity calibration slope 0.935 (se 0.054) and outcome regression slope 0.954. | Print the same two numbers for the screen. | S |
| IV-U9 | `bound-reading`, `bound` (dropdown) | The page states borrowed refusal facts, "`cleverly` has no such bound for the nudge or the raise" and "none of the three proposals has an E-value", with no link to the owning page (`CLAUDE.md`, "Facts a reader page borrows"). The two refusals differ: nudge by design (the tilt is part of the estimand), raise a gap that X82 tracks (declare `dose_atoms`). | Link `technical-reference/validation-methods.md#sensitivity-to-untestable-assumptions` and the X82 roadmap entry, and say "by design" and "not yet" in plain words. | S |

### MISSING-PAGE

| id | cell | finding and evidence | proposed fix | size |
| --- | --- | --- | --- | --- |
| IV-P1 | `interpret` | `example-notebooks.md:239` says to state once, in the conclusion, that the page shows one simulated draw. The only such sentence ("This page shows one simulated sample...") sits in `nudge-model` under "Go deeper". | Move it to `interpret` and drop it from `nudge-model`. | S |
| IV-P2 | `data`, `data-reading` | The outline has a landmark "Why a simple comparison misleads" with cell id `association`. The naive difference (0.199 against the true 0.163) is inside the `data` cell and its reading, with no heading; `treatment-rules` has `association-heading`. | Split the naive comparison into its own heading, cell and reading; keep the existing ids that the callback reads. | S |
| IV-P3 | `incremental-identify-reading`, `dose-identify-reading` | `example-notebooks.md:199-202`: each protocol derived with `replace` needs a reading that names the changed fields. The callback asserts the sets (`interventions.py:182-199`), but only the screen's protocol reading comes close; the nudge and raise readings do not name them. | One sentence each: nudge changes strategies, versions and rationale; raise also changes outcome, time zero and intercurrent-event handling. | S |

## Counts

STALE 6 (S1 to S6), MISSING-USE 9 (U1 to U9), MISSING-PAGE 3 (P1 to P3). Total 18.

## Suggested roadmap grouping (for the coordinator)

1. **Sensitivity and refutation coverage for the interventions page**: IV-U1, IV-U2, IV-S2, IV-S3, IV-S4, IV-U9. Sizes M. Screen and nudge parts can start now; the raise cells wait for Fix-9.
2. **Raise section after Fix-9**: IV-S5, the raise parts of IV-U3, IV-U4, IV-U6 and IV-U5, then IV-S1 (one re-execution and stamp). Depends on the Fix-9 PR (touches the same notebook, callback and `point-treatment-tmle.md`).
3. **Guide compliance and links**: IV-P1, IV-P2, IV-P3, IV-U7, IV-S6, IV-U8, IV-U3 (screen and nudge parts), IV-U4 (screen part). All S; can ship in one small PR before Fix-9 if it avoids the raise cells.
4. **Optional figures**: IV-U5.

## Open questions and guesses

- IV-S4: that `reviews/x86d*` survives only in git history is a guess; the plans HEAD has no such path.
- IV-U2 timing is a guess from measured single-fit times, not a measured run.
- IV-U4: the `nan%` raise output may be intended (propensity limits do not apply to a density route); it needs the Fix-9 owner.
- The benchmark citation in `bound` (Chernozhukov et al., Appendix E.5, Remark 8) was not checked first-hand; paper reading belongs to the local research thread.
- Refit-cell outputs were not re-executed as written. The Fix-9 branch re-executed the notebook and only the raise movement in `sensitivity-other` changed, which is independent evidence that `bound`, `refute-regimes` and the screen row of `sensitivity` still reproduce.
