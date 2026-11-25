# X108 plan review 3: section 10 (PR 5 and PR 6)

**Verdict: implement after fixes.** Two findings are blocking (R3-1, R3-2). Each one has the plan
prescribe wording or a number that would mislead. The rest are should-fix or optional.

Measured on `/tmp/claude-0/wt/pr6` (main `8394abfb`, which descends from the plan's `86db1420`). Each
notebook's non-refit cells were run in one process, and the checks were then called on the fitted
results. The probe scripts are `probe.py`, `probe2.py` and `probe3.py` in this review's scratchpad.

Confirmed as written:

- None of the five pages calls the four checks. The only hits are in warning text in the stored
  outputs: sequential-offers `ltmle` and longitudinal-survival `estimate`.
- Each page prints `assess().report("support")`.
- On weekly-outcomes, longitudinal-survival and discharge-to-readmission (`result` and
  `team_result`), all four calls run.
- On sequential-offers, `plotting.weights` raises `DataError` "the result holds 5 regimens and one
  panel draws at most 3".
- On weekly-outcomes, the truncation curve and `influence()` reproduce the WO-U4 and WO-U9 numbers:
  - a move of 0.0076 on 245 cells and of 0.0095 on 93 cells at 0.05;
  - Kish 312.6 and 204.5.
- None of the four calls is in `REFIT_CALLS` (`tests/unit/tutorial_semantics/__init__.py:221`).
- WO-S2's correct reason is `_REPEATED_REFUSAL` (`sensitivity/_simulated_confounding_longitudinal.py:62-69`).
  It is the first refusal raised: `_refuse_outcome_kind` runs before the censoring and later-covariate
  checks, and weekly-outcomes' `assess()` prints that text. F16 row (d) is the longitudinal
  missingness tilt.
- The summary-scope count is exact: discharge-to-readmission `interpret` 2.15 and 4.1, and
  separable-effects `title` -16.5. These are the only summary decimals that no main-path code cell
  prints.
- The TR-EV-04 sentence is true under both readings. The gate study runs no R process (its
  `PENDING_REASON`, `tests/studies/canonical_adaptive_iptw.py:66-73`, says so). The registered
  `adaptive-iptw-pairing` study pairs `AdaptiveIPTW` with `drtmle`, including cross-fitted targeted
  keys with the oracle mechanism (`method-evidence/adaptive-iptw-pairing.md:44-49`). Clearing
  `pending_reference` changes neither fact.

## Findings

### R3-1 (blocking) The balance summary's statistic misleads, and the reading lacks two caveats

**Evidence.** Step 1 prints "the largest absolute standardized difference before and after
weighting" for each check. Taken over the rows of `covariate_balance(result).to_frame()`, which are
per stratum, those maxima are:

| page | check | before weighting | after weighting |
| --- | --- | --- | --- |
| weekly-outcomes | confounding | 0.758 | 0.096 |
| weekly-outcomes | censoring | 0.475 | **0.741** |
| weekly-outcomes | feedback | 0.203 | 0.344 |
| sequential-offers | confounding | 0.548 | 0.152 |
| sequential-offers | feedback | 0.809 | 0.898 |

So the printed censoring row would show balance getting *worse* after weighting on weekly-outcomes.
Averaged over the earlier-treatment strata with `average(over="history")` (Jackson 2016 Table 2, the
statistic WO-U2 quotes), the numbers read correctly:

| page | check | before weighting | after weighting |
| --- | --- | --- | --- |
| weekly-outcomes | confounding | 0.708 | 0.013 |
| weekly-outcomes | censoring | 0.243 | 0.068 |
| sequential-offers | confounding | 0.469 | 0.033 |
| sequential-offers | censoring | 0.434 | 0.031 |

Feedback rises under weighting on both pages (0.203 to 0.344, and 0.802 to 0.898), as it should: the
earlier offer causes the later covariate, and weights are not meant to remove that.

The template's reading names none of this. It also omits WO-U2's caveat that the check reads the
fitted offer and tracking models on the listed covariates only. A data scientist would read "near
zero after weighting" as "no confounding". On sequential-offers the weights are the logged
probabilities, so the check describes the logging, not a fitted model.

**Fix.**

- Print the averaged statistic from `average(over="history", diagnostic=...)` and say so in the
  code comment. Keep the per-stratum table out unless the reading reads a row.
- Require three sentences in every reading:
  - balance after weighting describes the weights on the recorded covariates and says nothing about
    unrecorded ones;
  - the feedback rows are expected to stay or grow, because the earlier treatment causes them;
  - each check is named in plain words (confounding: the covariates before each decision; censoring:
    leaving tracking).
- Copy the first caveat into the dev-guide row's "how to read it" column.

### R3-2 (blocking) MBT-15: "every `cleverly.sensitivity` entry point ... not available" is false for the g-formula as a kind of fit

**Evidence.** The sensitivity table is per kind of fit (`example-notebooks.md:288-312`). The
parametric g-formula is a supported estimator of `simulated_confounding`: the IPSI refusal text lists
"ParametricGFormula fits" (`_simulated_confounding_longitudinal.py:45-52`), and
`tests/unit/test_simulated_confounding_longitudinal.py:368-370` runs it. On model-based-over-time the
replay is refused for a property of the *panel*: `assess()` gives "holds the time-fixed latent for a
panel with no time-varying covariate after the first treatment node" (`_LATER_COVARIATE_REFUSAL`).
That is the same condition the longitudinal TMLE row already states (`:301`).

The blanket sentence does hold for the blip fit. Its `assess()` gives `unavailable` or
`not_applicable` for every sensitivity row, and `not_applicable` for the truncation curve. For the
g-formula, the following do refuse:

- the truncation curve ("divides by no treatment mechanism");
- `covariate_balance` ("a g-computation or parametric g-formula fit estimates none",
  `sensitivity/balance.py:647-655`);
- the F16 bounds;
- `missingness` and `tipping_gamma` (F16);
- `marginal_bounds`.

**Fix.** Write the g-formula row like the longitudinal TMLE row:

- refit without one covariate at a time;
- run `simulated_confounding()` only on a panel with no time-varying covariate after the first node;
- state the F16 and truncation-curve limits, quoting the `AssessmentItem` text.

Keep the blanket sentence for the blip row only. Also call the drop-one refits "a benchmark, not a
bound" without the backticks: `benchmark()` itself is `unavailable` on both fits (F16).

### R3-3 (should-fix) sequential-offers: the truncation-curve refusal is misdescribed, and the low grid needs its own reading

**Evidence.** The message is about the cumulative probability of one plan, not the logged
probabilities: "the declared mechanism's cumulative probability under regimen 'discount' leaves the
truncation bounds g_bounds=[0.02, 1] first at node 3 on 148 following row(s) (smallest 0.01562).
Truncating a known design mechanism moves the estimate with no variance reason." 0.015625 is 0.25³,
the three-week product.

The reason for the refusal is the second sentence: capping a probability the design declares changes
the estimate and buys no variance. The number is only what triggers it.

A grid below 0.0156 does move the estimates, through the estimated consent model. At `[0.005, 0.01,
0.015]`, discount moves by -0.0002 on 147 cells and shipping by -0.0023 on 29 cells, and the fit's own
0.01 bound already caps one shipping cell. So the curve is not flat, and its reading must say what is
being capped.

**Fix.**

- Restate the table cell. The probability of following `discount` for three weeks is 0.0156 under the
  logged probabilities. The fit refuses a cap above it, because capping a probability the design
  declares moves the estimate for no variance gain. A grid below 0.0156 caps only the estimated
  consent part.
- Require the reading to say that.

### R3-4 (should-fix) sequential-pricing is now measured; fill the row

**Evidence.**
- `covariate_balance(result)` raises `DataError`: "price_1 is a continuous treatment, so there are no
  treatment groups to compare at that node and the balance has no rows to fill. Check the density
  ratio of the policy with diagnostics.support()."
- `plotting.weights` runs (0.34 s).
- `truncation_curve([0.01, 0.02, 0.05])` runs (6 rows).
- `influence()` runs (2 estimates, fewest effective rows 103.7, none flagged).

**Fix.**
- Replace the "still running" row with these results.
- State the balance refusal once, in one sentence (`example-notebooks.md:331-333`). The page already
  has a "Checks this page does not run" lesson: put the sentence there or in the new lesson, not in
  both.

### R3-5 (should-fix) The figure-companion reasoning is wrong, and the plotted values are not printed

**Evidence.** `test_every_published_figure_has_a_non_image_companion`
(`tests/unit/test_documentation_runtime.py:673-701`) looks for text output *in the same cell* as the
image. The support report is printed in a different cell (`assessment`), so it cannot be the
companion. The test will pass only because the new cell also prints the balance, the curve and the
influence rows. Its purpose is "publish the plotted values as text so --check can compare them", and
that purpose is not met either: weekly-outcomes' support print keeps only the week-3 rows
(`horizon == 3 & time == 3`), while the figure draws every week.

**Fix.** Print the figure's values in the same cell: the largest weight and the capped share per
regimen and week, which is the `diagnostics.support()` frame cut to the drawn regimens. Correct the
plan's sentence to say so.

### R3-6 (should-fix) The overlap figure is dropped without a reason

**Evidence.** Scope (f) names "the weight and overlap figures", and WO-U3 proposes
`plotting.overlap(result, regimen="always", censoring=True)` (the call `user-guide/longitudinal.md`
shows). Section 10.1 draws only `plotting.weights`.

**Fix.** Do one of two things. Add the overlap figure for the one regimen with the heaviest weights,
with one sentence and a printed companion. Or record in the plan why it adds nothing beyond the
weights figure on these pages, and link `plots.ipynb`.

### R3-7 (should-fix) Plain-language terms: two different "effective" sizes, influence, and what the cap curve shows

**Evidence.**
- weekly-outcomes' main path prints "effective sample size" 693 for `always` followers (`assessment`).
  `influence()` reports Kish 312.6 for the `always vs never` week-3 contrast. The plan's example
  reading says "about 300 effective rows", which a reader will set against the 693 they already saw.
- `writing-for-readers.md:109` says to avoid "influence curve", or to gloss it as "how much each row
  moves the estimate".
- On discharge-to-readmission, `team_result`'s report is in clusters ("effective clusters=26.9").
- The longitudinal truncation curve is "descriptive only ... no standard errors or confidence
  intervals" (`assessment.py:4009-4013`). So the "0.3 and 0.5 standard errors" in the example reading
  must be computed in the cell from the full fit's `std_error`, and printed at the precision the
  prose writes. The narration check reads those decimals (`example-notebooks.md:239`).
- The example reading quotes "45-fold weights" from the support report although the template says it
  "does not repeat the support report".

**Fix.** Add to the template:

- Define "standardized difference" (the gap in means, in standard deviations). Name influence's Kish
  size differently from the support report's effective sample size, such as "the information behind
  the interval, worth about 313 equally weighted customers", and say why the two differ.
- Say that a capped estimate targets a slightly different quantity. The curve shows how much the
  estimate leans on its largest weights. A flat curve does not show that overlap holds, and the curve
  is not a way to choose a cap.
- Print each move in standard errors in the cell.
- Drop "45-fold" or cite its section.

### R3-8 (should-fix) The summary-scope rule is right, but the plan rewords only one of its statements

**Evidence.** "The printed numbers of the main path" fits what summaries do. interventions' At a
glance quotes three estimate cells, and the caveat the outline asks for often comes from the
`assessment` cell. "The estimate cell" is too narrow, and requiring declarations for Go-deeper quotes
is cheap and traceable. But the plan rewords only the outline row (`example-notebooks.md:105`). The
rule is also stated at:

- `example-notebooks.md:86-87`: "The `title` and `interpret` cells summarize the page and may quote
  any cell";
- the `SUMMARY_CELLS` comment (`tutorial_semantics/__init__.py:709-712`);
- the `narration_scopes` docstring (`:745`, "reads every code cell").

**Fix.**
- Change all four statements in the same PR.
- Find the main-path boundary with the same "Go deeper" heading match that the gated reader measure
  uses (`scripts/render_for_reader_review.py:135`), so the two cannot disagree.
- Keep the planned mutation control.

### R3-9 (should-fix) PR 5 and PR 6 are not independent, and section 10 contradicts section 8 and scope (g)

**Evidence.**
- Under PR 6's rule, PR 5's added `interpret` sentence needs a `NARRATION_SOURCES` entry for any
  decimal it quotes from the new lesson.
- Both PRs edit `weekly-outcomes.ipynb`, PR 5 with a new lesson and a re-execution, PR 6 with the
  `sensitivity-reading` dropdown. That invites notebook-JSON merge conflicts and a second
  re-execution.
- Section 8 says "PR 6 after X124's record fixes merge", and scope (g) says "once X124 settles the
  records". Section 10 drops that dependency without saying why.
- The TR-EV-04 wording does remove the need to wait for X124 (f). But X124 (c), (d) and (e) change
  messages that a refusal sentence could copy, such as the separable identify summary or the dose
  truncation curve. separable-effects has 3 refusal sentences and dose-response has 1.

**Fix.**
- Order the two PRs, or name which one carries the `NARRATION_SOURCES` entries for the new
  `interpret` sentences.
- Keep the weekly-outcomes edits in one PR.
- Either keep PR 6's refusal sweep after X124, or list the X124 messages and show that none of the
  sites quotes them.

### R3-10 (should-fix) Make the refusal sweep reproducible and tie its checks to the code

**Evidence.**
- "22 sites (list in the thread)" is not in the plan. A sentence-level grep for `refus` over the 22
  notebooks finds 21 (per page: weekly-outcomes 3, sequential-pricing 4, separable-effects 3,
  sequential-offers 2, collaborative-tmle 2, discharge-to-readmission 2, and one each on six others).
- Reasons stated without that verb are missed. The WO review suggested "time-indexed" and "no
  derivation", and others include "does not apply" and "not defined".
- The plan's "phrase check in its callback" matches only the prose, so it pins the wording, not
  agreement with the message. WO-S2 shows the failure: the old callback matched "repeated outcome"
  and passed over a wrong reason.

**Fix.**
- Commit the grep terms and the site list to the plan or the PR body.
- For each rewritten reason, have `check` assert two things: the refusal the fit gives (the
  `AssessmentItem` detail, or the raised `CapabilityError`) contains the source phrase, such as
  "enters the next node as a covariate"; and the markdown contains its paraphrase.

### R3-11 (should-fix) The EPI controlled-direct-effect row needs its "how to read it" content, which can be measured now

**Evidence.** `direct_fit.assess()` on main gives:

| status | rows |
| --- | --- |
| completed | `omitted_confounding`, `robustness_value` (0.1178 and 0.07541), `contour`, `evalue` (1.399; the limit "is descriptive: no coverage evidence covers this configuration") |
| deferred | `benchmark` (needs covariates), `simulated_confounding` (needs a grid), `missingness` and `tipping_gamma` (retarget), truncation curve |
| unavailable | `marginal_bounds` ("also needs a bound on confounding of the intermediate and the outcome", X87) |

`validation-methods.md:2272` refuses a cell that moves the treatment (F15), and `:1640` describes the
intermediate axis. EPI-U2 notes that the registry's `ovb_limit` cell O2 licenses limits only for
in-sample TMLE with saturated logistic nuisances at n of at least 2,000.

The plan's row gives only "what runs" and "each refusal", but every table row has a "how to read it"
column.

**Fix.** State the reading:
- the omitted-variable bound and its robustness value are a bound only in the O2 configuration, and
  print numbers without a verdict elsewhere;
- the E-value is the per-arm product, with a descriptive confidence limit;
- the simulated confounder runs on the intermediate and outcome axes only (F15);
- `marginal_bounds` is refused (X87).

### R3-12 (should-fix) The word budget leaves 24 to 28 words; plan for that

**Evidence.** `render_for_reader_review.py` on main reports:

| page | main-path words | budget | left |
| --- | --- | --- | --- |
| weekly-outcomes | 1,975 | 2,000 | 25 |
| sequential-offers | 2,576 | 2,600 | 24 |
| sequential-pricing | 2,572 | 2,600 | 28 |
| longitudinal-survival | 1,974 | 2,000 | 26 |
| discharge-to-readmission | 1,975 | 2,000 | 25 |

`interpret` is on the main path on all five, and dropdowns do not count.

**Fix.**
- Say that the added `interpret` sentence is at most about 20 words, or is paid for by a trim
  elsewhere on the main path.
- Say that no main-path link to the lesson is added unless it fits.
- Run the script per page before handoff. The gate fails at the first word over.

### R3-13 (optional) Keep the new cell out of the refit rule

**Evidence.** `refit_cells` marks any cell that reads a name an earlier refit cell bound. The
`refit_bound` sets include common names: `columns`, `test` and `refutation` on every page, `warnings`
and `estimand` on sequential-pricing, and `name`, `label` and `report` on discharge-to-readmission.
Weekly-outcomes' lessons put `refute` before the sensitivity lesson.

**Fix.** Say where the lesson goes (before the refit lessons, or anywhere if it binds every name it
reads), and that `REFIT_CELLS` does not change.

### R3-14 (optional) Tolerances for counts and callback assertions

**Evidence.** The fast tier fails on "a count that changes" (`example-notebooks.md:72-76`). The
capped-cell counts at 0.05 (245 and 93) depend on cumulative probabilities that sit at the bound.

**Fix.**
- Print capped shares rounded to the prose precision rather than raw counts, or accept the risk
  knowingly.
- In `check`, assert relations and ranges: no move at 0.02, a move between 0.2 and 0.8 standard
  errors at 0.05, and confounding balance after weighting below 0.1 and below the before value. Do
  not assert exact values.

### R3-15 (optional) TR-EV-04: plain words and the record's owner

**Evidence.**
- "gate study" and "R comparator" are `cleverly` vocabulary on a data-scientist page.
- `docs/roadmap.md` X124 (f) owns the record ("still declares a pending `drtmle` comparator"), not
  only X117 (b).
- The roadmap's X108 entry lists parts (a) to (f) only, so part (g) has no roadmap line.

**Fix.**
- Write the cell as something like: "Its own study checks it against known true values; a separate
  [study](...) compares it with the R package `drtmle` on the same simulated samples."
- Name X124 (f) as the owner of the record.
- Add (g) to the roadmap entry, or fold it into (f) in the closing PR.

### R3-16 (optional) The template does not need to be one cell, and the heading nearly repeats one

**Evidence.**
- `narration_scopes` gives a lesson every code cell directly in it, so the stated reason for one
  cell does not hold.
- The markdown rule is "after each output, start with the finding" in two to four sentences
  (`example-notebooks.md:263-265`). One two-paragraph reading of four outputs strains it.
- weekly-outcomes already has "## Check the weights and the models" on the main path.

**Fix.**
- Allow two cells, each with its reading: balance and weights, then the curve and influence.
- Pick a heading that does not echo the main-path one, such as "Balance, weight caps and
  information over time".

### R3-17 (optional) Timing

**Evidence.** The truncation curve took 0.64 to 1.22 s, and `plotting.weights` up to 1.22 s, under
five-way parallel load.

**Fix.** "About a second" is accurate. This is immaterial to the 60-second rule.
