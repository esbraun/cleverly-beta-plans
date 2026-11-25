# X110 (b)(c)(d) accuracy review, round 2

Reviewed: cleverly-tmle `ff32b0ca0` (branch `claude/project-thread-p970c8`), the round-1 fix commit
`git diff bbf705bb6..ff32b0ca0`, against the round-1 findings (`accuracy-1.md`), the response
(`response-1.md`) and the answer key (`key.md`, updated with a round-2 section). Runs used a scratch
worktree `/tmp/claude-0/acc2/wt` at `ff32b0ca0` (removed after the review) with
`PYTHONPATH=/tmp/claude-0/acc2/wt/src /home/user/cleverly-tmle/.venv/bin/python`. Scratch scripts and
their full output: `/tmp/claude-0/acc2/scripts/` (`qs.py`, `boot_bin.py`, `sens.py`, `ref.py`,
`dup.py`, each with a `.out`).

**Verdict: fix then merge.** Every round-1 finding is fixed except nit 18, whose non-fix is
justified. The new example outputs match real printed output to the digit, the renamed headings
have no dangling inbound link, and the one dropdown closes. One new sentence in the refutation intro
promises that the tests catch a standard error made too small by dependent rows, which they cannot
do. The other findings are small: a condition dropped from the TMLE gloss, a warning that only
fits over time raise, a printed summary shown without its note, and a few unsourced readings.

Counts: **0 blockers, 1 major, 9 minors, 4 nits.**

## Checks that passed, run at `ff32b0ca0`

- `pytest tests/unit/test_documentation_links.py tests/unit/test_documentation_prose.py
  tests/unit/test_documentation_capability_map.py tests/unit/test_assessment_contract.py -n 4`:
  5636 passed (618 s).
- `pytest tests/unit/test_documentation_runtime.py -k "results-assessment or assessment or
  sensitivity or refutation or twins or quickstart"`: 15 passed (13 s). The assessment page's
  longitudinal balance fence raises `SparseInfluenceWarning`, which bears on finding 3.
- `scripts/render_for_reader_review.py`: all four PASS. Main path: results-assessment 1,490,
  assessment 1,838, sensitivity 1,704, refutation 1,872 of 2,000.
- Dropdowns: a markdown-it parse with the colon-fence plugin finds one colon fence on the four pages,
  `sensitivity.md` lines 324 to 332, which closes on its own `:::` line. It sits under Go deeper and
  holds only the plug-in bias order, the correction, the smooth-mechanism condition and the
  standard-error source; the main path keeps the consequence (`:334-336`). No main-path explanation
  is in a dropdown.
- Renamed headings and inbound links. Removed anchors: `run-the-assessment-battery`, `diagnostics`
  (of `assessment.md`), `the-model-report`, `marginal-sensitivity-bounds`,
  `the-combined-report-s-sensitivity-rows`, `missing-outcomes-tilt-and-tipping-point`, `other-fits`,
  `check-for-hidden-bias-with-a-control`, `how-stable-is-the-estimate`, `check-your-own-configuration`,
  `contrasts-and-simultaneous-inference`, `persistence-and-replayability`. `grep -rnE` over `docs`,
  `README.md`, `src`, `tests`, `scripts` and the notebooks finds none of them (the two
  `longitudinal.md#diagnostics` hits are another page's heading). Inbound anchors to the four pages:
  `results-assessment.md#reading-a-summary` (17), `#read-the-support-label` (3),
  `#confidence-intervals-the-bootstrap-and-bands` (2), `#what-a-loaded-result-can-redo` (3),
  `#clusters` (1), `assessment.md#run-every-check-at-once` (1, quickstart). All are headings. All 17
  in-page anchors on the four pages resolve.
- Example outputs re-run against the page text:

  | page | fence | result |
  | --- | --- | --- |
  | results-assessment | quickstart summary | header and table match; the real output also prints a note (finding 4) |
  | assessment | quickstart `assess()` | every shown line matches; 8 run, 8 not run; the full report has 3 more `Results` rows and 4 more `Not run` rows, consistent with "shortened" |
  | assessment | `influence()` | `612.8  0.02  0.034  .000  -` matches |
  | assessment | `covariate_balance()` | all eight numbers match |
  | assessment | the `arguments` fence | runs on the runtime prelude (`CounterfactualMean`, two estimates); most rows defer on `estimand`, as the page's deferral paragraph says |
  | sensitivity | `run_all()`, `omitted_confounding()`, benchmark, `evalue()`, `marginal_bounds()`, `simulated_confounding()` | every number matches (1.463; 0.509/0.480; [1.359, 1.566]; [1.254, 1.671]; 0.995/0.016; [1.205, 1.721]; 3.41/3.17 and RR 1.998/1.884; 1.133-1.790, 0.907-2.013; cells 1/5/9, association -0.055, W1 0.261/1.097). `breakdown` is `None`, as "leaves the range above 0" implies. `marginal_bounds()` took 117 s on 1,000 rows |
  | sensitivity | plug-in | runs; `ci_lower` 1.2548, `robustness_value_ci` 0.4819; Settings names the `LogisticRegression` mechanism |
  | refutation | default `refute()` | every number matches; 0.46 s ("under a second") |
  | refutation | `simulated_outcome` | every number matches; `passed`; 7.3 s ("a few seconds") |
  | refutation | negative control | 0.1082, z 0.784, p 0.4330 match |
  | refutation | measurement error | draws mean 1.265, SD 0.112 ("1.29 to 1.27, SD 0.11") |
  | refutation | identity link | prints all three readings, all inside, `passed` |

- New readings and thresholds traced to code or an owner:
  - SE uncertainty above 0.125, "close to 64 effective rows": `SPARSE_INFLUENCE_THRESHOLD = 0.125`,
    `src/cleverly/inference/sparse.py:33-36,80`. Effective rows gloss matches the report's own note.
    (Who warns: finding 3.)
  - Balance threshold 0.1: the summary prints `Held against: 0.1` and counts differences above it
    (`qs.out`).
  - Coverage-study flag rule: `verdict()`, `src/cleverly/validation/simulation.py:600-607`
    (undercoverage beyond three Monte Carlo SEs, bias beyond three bias SEs).
  - Refutation bands 0.20, [0.85, 1.15], [0.88, 0.99] and the "95% interval inside the band" rule:
    the printed `Readings against their allowed bands` table.
  - E-value of 1 means no confounding needed; no fixed cutoff: definition, and
    `validation-methods.md#e-value`.
  - Robustness value near 0 or near 1: definition of the shares, owner
    `validation-methods.md:1337` and the report's note.
  - "An association near zero ... mislabelling rather than confounding": the surface's own note
    [2] (`sens.out`) and `validation-methods.md:1842-1847`.
  - Calibration-slope rule paragraphs: `validation-methods.md:571-601`.
- The four "what a clean result does and does not show" paragraphs (`assessment.md:16-19`,
  `sensitivity.md:7-9`, `refutation.md:10-13`, `results-assessment.md:84-85`) are true. The
  refutation intro just above them is not (finding 1).
- Glosses checked and true: `cf_d` "share of the average squared weight that only it would add"
  (the bound's own note, `1 - nu_short^2 / nu^2`); the missingness tilt "shifting their predicted
  log-odds by gamma" (`validation-methods.md:2901`); "unfitted copies of the outcome and treatment
  learners" (`result.method.models.outcome_learner` has no `coef_`); the `DRTMLE` gloss; the
  calibration slope "exactly 1 in sample" (`validation-methods.md:600`); the plug-in learner list
  (`validation-methods.md:1408-1411`); "Kish load ratio (the effective share of rows)".
- Roadmap (task 5): the fix commit does not touch `docs/roadmap.md` or `docs/roadmap-delivered.md`.
  At `ff32b0ca0` no file under `docs`, `README.md`, `src` or `tests` names X110 except the delivered
  row. That row's anchor `results-assessment.md#confidence-intervals-the-bootstrap-and-bands` still
  resolves, X111's dependency cell reads "none", and the delivered row links commit `eb46f080`, which
  holds the X110 section. Round-1 nit 18 (pull request number) stays open, and leaving it is
  justified.
- `tests/unit/test_assessment_contract.py:2250` now names `refutation.md`, and the sentence it pins
  ("keep their descriptive readings") is at `refutation.md:285-286`.

## Round-1 findings

| # | status | where |
| --- | --- | --- |
| 1 | fixed | `sensitivity.md:324-332` |
| 2 | fixed, reviewer's text | `sensitivity.md:122-127`, condition repeated at `:153-155` |
| 3 | fixed, reviewer's text | `refutation.md:279-287` |
| 4 | fixed | `assessment.md:69` (printed report), `:102` |
| 5 | fixed | `assessment.md:152-154` |
| 6 | fixed | `sensitivity.md:166-169` |
| 7 | fixed | `sensitivity.md:334` |
| 8 | fixed | `sensitivity.md:242-244` |
| 9 | fixed ("mislabelling" for misclassification) | `sensitivity.md:502` |
| 10 | fixed | `sensitivity.md:512` |
| 11 | fixed | `refutation.md:353-355` |
| 12 | fixed | twins notebook, closing cell |
| 13 | fixed | `results-assessment.md:69-78` |
| 14 | fixed | `assessment.md:204-205` |
| 15 | fixed | `refutation.md:104-105` |
| 16 | fixed | `refutation.md:343` |
| 17 | fixed | `refutation.md:62-63` |
| 18 | not changed; justified (no pull request number yet) | `roadmap-delivered.md:10` |
| 19 | fixed; the new reason is accurate (the link is at `assessment.md:142-143`, the sentence at `:333-334`) | `tests/prose-report.md` |
| 20 | fixed | `refutation.md:235`; `results-assessment.md:478-479` |

## Findings

### 1. Major: the refutation tests cannot catch a standard error made too small by dependent rows

Page: `refutation.md:5-8`.

Quoted text: "A test can expose a bug, a standard error that is too small because rows are not
independent (repeated visits of one person treated as separate people, say), or a setting that does
not suit the data, which shows up as bias or poor coverage on simulated data like yours."

What is wrong. The fix commit added this sentence (bbf705bb6 read "information leaking between rows").
Undeclared dependence is invisible to every test on the page. `subset` draws rows from the data you
have and compares their spread with `SE * sqrt((n/m - 1) n/(n - 1))`. That conditional spread is
what the row-level standard error predicts, whether or not the rows depend on each other. The
generated-outcome tests and `plasmode` draw independent noise for each row, so their coverage is
right for independent rows too. A reader with repeated visits would trust the default report and
not declare clusters, and so would report an interval that is too narrow.

Evidence. `/tmp/claude-0/acc2/scripts/dup.py` stacks three copies of the page's 200-row frame, so
each person appears three times. The fit's SE falls from 0.129 to 0.074, too small by a factor of
sqrt(3). A 60-draw `subset` run then reads:

```text
orig     random subsamples   spread ratio (refit SD / expected SD)   1.108    0.2248
tripled  random subsamples   spread ratio (refit SD / expected SD)   0.884    0.2225
```

The tripled fit's ratio is as unremarkable as the original's (p 0.22), so the test detects
nothing. The owner
describes `subset` only as "the reported standard error is the right size"
(`validation-methods.md`, refutation table), against a row-level reference.

Replacement:

```text
A test can expose a bug, or a setting that does not suit the data, which shows up as bias or poor
coverage on simulated data like yours. It cannot detect rows that depend on each other without the
design saying so, such as repeated visits of one person entered as separate people: declare those
as clusters ([data and study design](data-design.md)).
```

### 2. Minor: the TMLE gloss drops the condition under which the correction removes the bias

Pages: `results-assessment.md:37-39` and `assessment.md:5-7`.

Quoted text: "adds a correction step that uses the treatment model to remove the bias the outcome
model leaves" (both pages).

What is wrong. The correction removes the outcome model's first-order bias only when the treatment
model is close to right. Without the condition the gloss says that any outcome model is debiased,
which is not true. The quickstart, which the response names as the source of this wording, keeps the
condition: "When the treatment model is close to right, the adjustment removes most of the bias a
slightly wrong outcome model would leave" (`quickstart.md:151-153`). CLAUDE.md: "A condition a claim
needs stays, in plain words."

Replacement (both pages): "adds a correction step that uses the treatment model to remove most of
the bias the outcome model leaves, when the treatment model is close to right."

### 3. Minor: only fits over time raise `SparseInfluenceWarning`

Page: `assessment.md:202-204`.

Quoted text: "above 0.125, close to 64 effective rows, the fit warns that its standard error is
itself noisy (`SparseInfluenceWarning`)."

What is wrong. The page's example is a point-treatment fit, and no point-treatment estimator calls
`warn_sparse_influence`. The only calls are in `src/cleverly/longitudinal/estimator.py:6664`, with
related code in `survival/engine.py` and `inference/switched.py`. A reader of a one-treatment fit
with SE uncertainty 0.2 would wait for a warning that never comes. The `flag` column of
`influence()` marks the row on every fit (`InfluenceRow.sparse`, `inference/sparse.py:138-139`). The
runtime run confirms the split: only the page's longitudinal fence raised the warning.

Replacement: "above 0.125, close to 64 effective rows, the `flag` column marks the estimate: its
standard error is itself noisy. A fit of a treatment over time also warns when it is fitted
(`SparseInfluenceWarning`)."

### 4. Minor: the quickstart summary is shown without the note it prints

Page: `results-assessment.md:10-33`, with `:61-65`.

Quoted text: "The [quickstart] fit of the navigation program prints this:" followed by a summary that
ends at the table; later, "A summary with no notes has nothing to flag."

What is wrong. The real output (`qs.out`) continues:

```text
Notes:
[1] The interval of ate is widened on the side where a skewed outcome makes
    misses more likely, so it need not be centred on the estimate. Its t
    distribution has 250 or more degrees of freedom, so it is close to the
    normal one. The p-value is the level at which the interval would just
    reach the null value.
```

Main showed the same fence but did not claim it was the quickstart's output. A reader who compares
it with their own run sees a note the page left out, and the page's own rule then reads that this
fit has nothing to flag. The note is also the page's best example of a note.

Replacement: append the six `Notes:` lines above to the fence after its last `===` line, or say
"prints this, followed by one note on how its interval is built". Then, in the notes paragraph,
add "The quickstart's note says its interval is widened on the side a skewed outcome misses on."

### 5. Minor: "gets an interval, and a band" contradicts "a contrast has no band of its own"

Page: `results-assessment.md:429-431` against `:441-442`.

Quoted text: "A difference, a ratio or another smooth function of the estimates therefore gets an
interval, and a band, without refitting any model." Then: "A contrast has no band of its own."

What is wrong. A contrast gets an interval and no band. The old sentence ("smooth contrasts and
simultaneous bands do not refit nuisance models") meant the result's own band over its estimates.

Replacement: "A difference, a ratio or another smooth function of the estimates therefore gets an
interval without refitting any model, and so does the band over the fit's estimates."

### 6. Minor: "a skipped row ... waits for a flag or an argument" is false for rows that do not apply

Page: `assessment.md:82-83`.

Quoted text: "`Not run` lists what was skipped and why. A skipped row is not a failure: it waits for
a flag or an argument, and the notes under the report name the call that runs it."

What is wrong. On the quickstart fit, `Not run` also lists `DR-TMLE corrections` ("does not apply"),
`missing not at random` and `missing-data tipping point`. No flag or argument runs any of them, and
the notes name no call for them (`qs.out`). The shortened fence cut exactly these rows, so the
reader cannot see the exception. `:149-150` defines `not_applicable` later.

Replacement: "`Not run` lists what was skipped and why. A skipped row is not a failure. Most wait for
a flag or an argument, and the notes under the report name the call that runs them; the others do
not apply to this fit, such as the missing-outcome analyses on complete data."

### 7. Minor: the benchmark yardstick advice has no source

Page: `sensitivity.md:155-156`.

Quoted text: "Name your own covariates in `covariates=`; the covariate that predicts the outcome
best is the usual yardstick."

What is wrong. No owner page, docstring or source says this (`grep -rn -i "yardstick\|predicts the
outcome best"` finds only this page). The advice also points the wrong way. A covariate chosen for
its outcome side alone can be weak on the treatment side, as `W1` is here (0.995 against 0.016), and
then it understates a confounder that is strong on both. The quickstart says "Name a covariate you
recorded and understand well" (`quickstart.md:243`).

Replacement: "Name your own covariates in `covariates=`: ones you understand well and believe
matter for both the treatment and the outcome, so that you can judge whether a missing confounder
could be as strong."

### 8. Minor: the bootstrap-stability reading supplies a threshold the owner withholds

Page: `refutation.md:230-232`.

Quoted text: "A shift that is large next to the standard error says the estimate depends on which
people happen to be in the sample."

What is wrong. The owner gives `bootstrap_stability` "the spread, and the shift of the mean against
the original fit; no verdict" (`validation-methods.md`, refutation table). The page gives no source
for "large next to the standard error". The reading is also imprecise: every estimate depends on the
sample, and that dependence is the standard error. A large mean shift under resampling is a
bootstrap estimate of bias or instability, not of sampling dependence.

Replacement: "The report shows that shift and the spread of the refits for you to judge; no study
sets a threshold for either. A shift that is large next to the standard error says the estimate is
not stable under resampling."

### 9. Minor: the bootstrap label example reads `experimental` on the page's own fit

Page: `results-assessment.md:148-153`.

Quoted text: "A simulation study covers it for a few fits, such as the fit above of the average
effect on a yes/no outcome, which reads `supported`."

What is wrong. Page 1 now presents the quickstart fit as its example. That fit has a continuous
outcome, and on the quickstart `study` the fence prints `experimental`: "Row T01.continuous licenses
no bootstrap interval for this estimate" (`qs.out`). On a yes/no outcome it reads `supported`
("Row T01.binary covers this configuration", `boot_bin.out`), as the sentence says, so the sentence
is true only conditionally. A reader who runs the fence on the quickstart study gets the other label
with nothing on the page to explain it.

Replacement: "A simulation study covers it for a few fits. The fence above reads `supported` on a
yes/no outcome ([full-refit bootstrap study](...)), and `experimental` on a continuous outcome such
as the quickstart's."

### 10. Minor: a ledger claim lost in the rewrite of "Weight load per score equation"

Page: `assessment.md:484-486`.

Quoted text: "Regime, shift, and incremental fits return their own overlap reports instead, with
the matching fitted equation in each policy row's `score_load`."

What is wrong. At `bbf705bb6` the sentence ended "; read those rather than the generic positivity
function" (ledger, old:543-546, fate L + K). The fix commit deleted the clause without giving a
reason, and the owner (`validation-methods.md:119-123`) states the omission, not the instruction.
The same section also lost "not `(b, 1 - b)`" after "`b` there means the pair `(b, 1)`"
(`:504-505`). The positive statement survives, so that loss is a nit.

Replacement: "... with the matching fitted equation in each policy row's `score_load`. Read those
rows, not the generic overlap function."

### 11. Nit: "which no result shows to be valid for this fit"

Page: `results-assessment.md:415-416`. "Result" here is ambiguous between a fitted result and a
theorem. Replacement: "which no theory or study shows to be valid for this fit".

### 12. Nit: "The two `done` rows" counts the shortened report

Page: `sensitivity.md:81`. The real `run_all()` report has five `done` rows: robustness value,
confounding bound inputs and confounding grid besides the two shown. Replacement: "The
`unmeasured confounding` and `E-value` rows answer the main question".

### 13. Nit: "These tests keep your covariate rows" directly follows a table that includes `plasmode`

Page: `refutation.md:171`. `plasmode` resamples the covariate rows and redraws the treatment
(`:111-113`). Replacement: "`dummy_outcome` and `simulated_outcome` keep your covariate rows and
redraw only the outcome."

### 14. Nit: the balance reading, sign and cause

Page: `assessment.md:233-235`. "one above 0.1" should be "one larger than 0.1 in size", because
the table holds negative values. "says the treatment model missed something about it" names one
cause, but limited overlap leaves imbalance too. Replacement: "one larger than 0.1 in size, the
threshold the summary holds against, says the weights left that covariate imbalanced: the treatment
model may have missed something about it, or few rows overlap."

## Claim ledger result

The key's round-2 section records the moves. Every old claim still has a fate. The fix commit moved
many claims under Go deeper (the label surface, intervals by scale, bootstrap options, the plug-in,
TimeToEvent E-value, the over-time balance, cost classes by fit, the deferral table), and each was
found at its new place. Claims lost in the fix commit: "read those rather than the generic
positivity function" (finding 10); the clarifier "not `(b, 1 - b)`" (finding 10, nit); and, from
the sensitivity surface's list of what it is not, "p-value" and "robustness value" (now "no
corrected estimate, bound, interval or pass or fail", `sensitivity.md:285-286`; accept, since
neither is plausible for a movement table). Two sentences new at `bbf705bb6` were dropped from the
refutation page: "`summary(detail="full")` adds the studied fits each test was compared with" and
"The note under each test says what it checks". Both describe output and are not ledger claims.
Simplifications that change truth: findings 1, 2, 3 and 5.

## Quiz answers (for persona round 2)

Q1 to Q7 do not change in substance. The key's round-2 section gives the new supporting lines and
four answer changes: page 1 Q4 adds the causal condition now on the page; the assessment Q7
condition is met; the sensitivity Q7 accepts the robustness value fully, because the page now reads
its output; and the refutation Q6 adds "that passing the tests shows the standard error accounts
for dependent rows" once finding 1 is fixed. A persona that cites `refutation.md:5-6` as showing
the tests catch dependent rows is reading a false sentence, and should not be marked down for it.
