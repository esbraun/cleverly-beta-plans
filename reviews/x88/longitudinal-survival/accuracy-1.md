# Accuracy review, round 1: longitudinal-survival.ipynb

Reviewed cleverly-tmle branch claude/project-thread-rhauxq @ 13a75ce. Fresh Opus 5.5 medium reviewer; its report follows verbatim.

## Accuracy review: docs/examples/longitudinal-survival.ipynb (rewrite on claude/project-thread-rhauxq)

I approve the key with amendments. Two findings are major and eleven are minor. No estimate moved. I modified no repo file; scratch files are in /tmp/claude-0/-home-user/f4d1f946-65b5-5472-9c49-4c55a9a958db/scratchpad/acc1/.

### Verdict on the key
**Approve, with amendments.** The Q1–Q4 and Q6 answers are correct and the cited cells support them.
- **Q5:** add the `refute-generated` cell. Its comment tells the reader to set the declared intercepts, effects and adjustment scale for their own data.
- **Q7 is fair and page-specific.** It mirrors the "Why treating death as dropout…" heading, so it is easy, but the baseline set it. For the order of events within a period and the "defined intervention" condition, the answer relies on the failure-reading Details dropdown. Cite that dropdown explicitly.
- **Three ledger rows misstate fates:**
  - interpret, "separating paths needs another estimand": marked kept, but it is gone from the rewrite (finding 12).
  - refute-checks-reading, "bootstrap_stability/random_common_cause have no study": marked covered, but the rewrite now attributes the missing verdict to event types (finding 4).
  - refute-generated-reading, "original event becomes censoring": the drop makes "keeps … enrollment" inexact (finding 6).

### Findings

**Major**

1. **sensitivity-reading**, "The death difference moves at most 0.0175 against its size of -0.1376, so the drop in deaths holds."
   - **Wrong:** this draws an unconditional conclusion from a leave-one-out comparison. The heading itself says the comparison is not a bound (R7: the condition belongs in the sentence). The old text stated only the numbers.
   - **Fix:** "…so the drop in deaths would survive a missing factor as strong as any recorded one."

2. **interpret**, "A readmission difference near zero does not mean navigation leaves each patient's risk unchanged, because preventing deaths keeps more patients at risk."
   - **Wrong:** the old claim was about the readmission *hazard*: the rate among patients still alive and not readmitted. "Each patient's risk" reads as individual-level heterogeneity, which the stated reason does not explain.
   - **Fix:** "…does not mean navigation leaves the readmission rate among surviving patients unchanged, because preventing deaths keeps more patients at risk."

**Minor**

3. **refute-generated Details**, "At 400 refits `plasmode` prints `passed`. The other two have no simulation study behind a verdict." Also **refute-checks-reading**, "`cleverly` gives a pass or fail only when a simulation study backs the check".
   - **Wrong:** the generated-outcome and plasmode verdict rows are exact-theory rows (`exact=True`), not simulation studies (`src/cleverly/validation/_interpretation.py:1318-1395`).
     - `dummy_outcome` and `simulated_outcome` stay descriptive because their rows are scoped to `nodes={None}`, which means point-treatment fits only. The probe confirms it: at 400 refits, `dummy_outcome` falls inside all three bands and is still "descriptive".
     - The plasmode pass is backed by theory, so the page contradicts itself.
   - **Fix (Details):** "`cleverly`'s pass rule for the other two covers only one-decision fits, so they stay `descriptive`."
   - **Fix (main text):** "only when a simulation study, or exact theory, backs the check for this kind of fit."

4. **refute-checks-reading**, "None covers two event types, so you judge the numbers."
   - **Wrong:** the old stored scope sentence lists three differences from the L1 study cell: outcome family `competing`, cross-fitting off, and learner `LogisticRegression(max_iter=1000)` against GLM C=inf (`_longitudinal_rows`, `_interpretation.py:815`). `random_common_cause` and `bootstrap_stability` have no study for any fit. The Details dropdown mentions folds but not learners.
   - **Fix:** "The study behind the placebo and subset verdicts covers one event type with out-of-fold predictions; the other two checks have none." Add "different learners" to the Details.

5. **estimate-reading Details**, "With simple parametric models fitted on all rows it is valid in large samples under overlap and independent patients."
   - **Wrong:** the condition that the offer and enrollment models are right (or that both model sets are reasonably accurate) is missing. The next sentence covers only the case of wrong outcome models. See `docs/technical-reference/cv-tmle.md`, "What this solves", conditions 3–4.
   - **Fix:** "…valid in large samples under overlap, independent patients, and correct offer and enrollment models."

6. **generated-heading**, "`dummy_outcome` keeps each patient's characteristics, offers and enrollment…"
   - **Wrong:** each original event is recoded as the patient leaving at that period (`_recoded_uncensored`, `refute.py:2515`; `_SurvivalGenerated` docstring). Enrollment is not kept as-is.
   - **Fix:** add a clause: "…and treats a patient's real readmission or death as leaving follow-up at that period."

7. **data code comment**, the layout lines.
   - **Mostly right:** checked against `make_longitudinal_competing(seed=53)` patterns and the `LongitudinalData` sweep (`longitudinal/data.py:3705-3860`).
   - **Gaps:**
     - It omits the baseline and `identified_needs` columns.
     - It does not say how to code a patient who has an event and then leaves in the same period. Such a patient must be enrolled = 1 with the event 1, because a value after enrolled = 0 is refused.
     - Repeating the event after it happens is optional; missing is also accepted.
   - **Fix:** add "a patient with an event in a period counts as enrolled in that period; one who leaves first has that period's readmission and death missing", and add "plus the baseline characteristics and, before the day-31 offer, the needs."

8. **sensitivity code comment**, "Every refit repeats the first fit's warning about the day-30 death share, so it is silenced."
   - **Wrong:** the old stored output shows different warnings (Kish 48 and Kish 52). One refit also warns on `cif_regimen[always, death @ t=2]` (Kish 44). The refit standard errors are unused (moves are divided by the full-fit SE), so nothing printed is affected.
   - **Fix:** "Each refit warns that the always-plan death shares rest on few patients; the refits' standard errors are not used, so the warnings are silenced."

9. **refute-generated code comment**, "The intercepts here put them near the observed ones."
   - **Wrong:** the base per-period probabilities are 0.114 for readmission and 0.042 for death. Observed values are 0.129 and 0.154 for readmission and 0.071 and 0.070 for death (computed from the frame).
   - **Fix:** "near the observed readmission risk and below the observed death risk."

10. **plan graph**, "each box also affects readmission, death, and leaving the plan in every later period".
    - **Wrong:** this is false for the simulation. `baseline_readiness` and the day-31 offer never affect leaving; period-2 leaving depends only on needs (`datasets/longitudinal.py:828-843`). The chain also leaves out age → needs and discharge offer → day-31 offer. Extra arrows are conservative, so identification is unaffected.
    - **Fix:** "each box can also affect…".

11. **title (At a glance)**, "capture everything that drove the offers, leaving the plan, and the events".
    - **Wrong:** this states a stronger condition than needed. The page elsewhere (interpret) says "every common cause".
    - **Fix:** "capture every common cause of the offers, leaving the plan, and the events".

12. **interpret** (lost claim): "This analysis does not separate the paths through death; that needs a different quantity with assumptions this page does not defend."
    - **Wrong:** the ledger says kept, but the claim is absent.
    - **Fix:** restore one sentence, or fix the ledger fate with a reason.

13. **data-reading**, "standardized characteristics (0 is average)".
    - **Wrong:** `age` and `baseline_readiness` are standard normal, but `identified_needs` is not standardized (0.6·age + 0.9·offer + noise).
    - **Fix:** "standardized age and readiness (0 is average)".

### Claims verified correct
- **Plasmode description:** matches the module docstring (resamples baseline rows; needs, offers and enrollment come from models fitted once; the hazard reads needs via `history_effect`).
- **Double-robustness sentence** in estimate-heading: correct. The offer and enrollment generators are logistic-linear in history.
- **"Suits simple models"** with its code comment: acceptable, given finding 5.
- **"The readmission answer does not use" the day-30 death share:** true. The readmission contrast uses only the readmission shares, and the day-60 event-free share uses the day-60 death share.
- **Overlap check:**
  - `share_truncated` is exactly 0 on every row.
  - Weights are identical across causes (reran the fit).
  - 529/671 = 78.8% is the minimum ratio.
- **"Every interval contains the true value":** true for all 10 contrast intervals and all 8 per-plan risk intervals.
- **Probe numbers** in both Details dropdowns match `probe.log` (ranges, 38–44 s, `simulated_outcome` bias 0.0400, plasmode `passed`).
- **Death-as-censoring numbers and its assumptions:** correct. The callback recomputes the functional constants.
- **refute-limits reasons:** match the code (`_simulated_confounding_longitudinal.py:131`; refusal of the negative-control outcome).
- **Method-evidence descriptions:** match both study pages.
- **No main-path explanation is hidden in a dropdown.** The four dropdowns hold conditions, probe numbers, and the shortcut's own weaknesses.

### Stored outputs
**No estimate, SE, CI, weight, or refutation number changed.** I diffed every code-cell output against `origin/main`. Besides relabelled prints and the new per-100 block, these changed:
- **assessment:** a slimmer print (drops `surface`, `share_assigned_1` and `epsilon`; rounds to 1 decimal; adds a converged line).
- **refute-checks:** drops `statistic_pvalue`/`rung` and the scope-sentence lines, and adds a `verdict` column.
- **refute-generated:** reformatted lines without the `L1` token.
- **sensitivity:** the SparseInfluenceWarnings are now silenced.
- **Run metadata:** timestamp and ipykernel paths.
- **Cell order:** `sensitivity` now runs before `refute-generated`. It is result-neutral: no shared variables, and the stored numbers are identical.

Ruff check and format pass on both changed files.
