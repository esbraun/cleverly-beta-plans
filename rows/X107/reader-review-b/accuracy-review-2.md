# Accuracy review, round 2: X107 part (b), quickstart

Scope: `git diff d30703e..x107-b -- docs/getting-started/` at x107-b `452edce75`, with the focus on
the reader-review rewrite of `docs/getting-started/quickstart.md`. Line numbers are those of
`quickstart.md` at that commit. Round 1: `accuracy-review.md` in this folder.

**Verdict: fix then merge.** One phrase on the main path misdescribes how TMLE weights patients.
Every round-1 major and minor is fixed.

Counts: blocker 0, major 1, minor 3, nit 6.

Key: approved, with one nit (stale section names, finding 10).

## What I ran

- Every quickstart fence, verbatim and in order, at full size (`n=2_000`, the million-row
  population), in one namespace. Extra probes on the same objects: `result.diagnostics.support()`
  and its summary, `result.diagnostics.score_equations()`, `assessment.to_frame()`, the three
  alternative methods on the quickstart data (linear learners, in sample) with `.ci`,
  `effect.available_methods()`, and `binary_effect.planned_fits(...)` with the fence's two
  explicit learners. Output saved at `/tmp/claude-0/x107-acc-b2/run/out.txt`.
- `python scripts/render_for_reader_review.py docs/getting-started/quickstart.md --output
  /tmp/claude-0/x107-acc-b2`: PASS, 1,786 main-path words of 2,000, 4 dropdowns, no table under
  three rows.
- `pytest -q tests/unit/test_documentation_runtime.py::test_every_nonsemantic_example_runs -k
  quickstart`: 1 passed.
- `pytest -q tests/unit/test_documentation_links.py -k quickstart`: 3 passed.
- Read against: `src/cleverly/datasets/synthetic.py` (`linear_dgp`),
  `docs/technical-reference/validation-methods.md` (omitted-variable bounds, benchmark table, status
  contract, E-value), `docs/technical-reference/inference.md#inference-status`,
  `docs/technical-reference/dr-tmle/index.md`, `src/cleverly/estimators/tmle.py`
  (`_refuse_unbounded_cross_fitted_scale`), and the before page `git show d30703e:...`.

## Round-1 findings

| round 1 | status | evidence |
| --- | --- | --- |
| 1 (major) DR-TMLE one-wrong interval | fixed in substance; residual wording in finding 4 | line 336-338 no longer says the interval is kept; it limits the claim to known treatment probabilities |
| 2 (major) `planned_fits` on the wrong effect | fixed | line 285-286 binds `binary_effect` and prints `PlannedFits(fits=20, candidate fits=360, exact)`; prose says "360 candidate fits" (line 302); the fast tier now runs it |
| 3 (major) in-sample condition lost | fixed | line 310-312: "fit it on every row ... and use simple models such as linear and logistic regressions, because the interval of an in-sample fit is valid only for such models" |
| 4 (major) collaborative TMLE interval | fixed | line 333-336; run: `collaborative_tmle` `.ci` raises `CapabilityError` ("The greedy, ordered, discrete, lasso and learners collaborative paths report no confidence interval"), `inference = working_mechanism_plugin`; the linked `inference.md#inference-status` table names the settings that keep an interval (`strategy="derivative"`, a `discrete` fit with one full-set candidate, an admitted per-arm fit) |
| 5 (minor) deferred-check note | fixed | line 209-210: "for each check deferred because it is slow or needs an argument, the first note gives the call"; note [1] gives a call for each of the five deferred rows (wording nit in finding 5) |
| 6 (minor) approximate E-value | fixed | line 235-237 "on an approximate risk-ratio scale ... about 3.5"; dropdown line 253-254 gives 3.52 and 3.34 and the conversion; to_frame row: "source scale=mean difference; approximate conversion" |
| 7 (nit) "the fit below" | fixed | sentence gone |
| 8 (nit) benchmark range is for the point estimate | open, optional | finding 7 |
| 9 (nit) binary output unread | fixed | line 295-298 |
| 10 (nit) output-guide link placement | open, optional | link at line 171, after the second printed table; wording accurate |
| 11 (nit) `#learner-choices` | unchanged; nothing lost | |
| 12 (nit) "360 model fits" | fixed | "360 candidate fits" |

## Findings

### 1. (major) TMLE's weighting is described as favouring patients whose offer was hard to predict

Line 145-147: "fits the outcome model, then adjusts its predictions using the treatment model,
giving more weight to patients whose offer was hard to predict."

What is wrong: TMLE's update weights each patient by one over the fitted chance of the option the
patient actually received ($A/g(W) - (1-A)/(1-g(W))$). The weight is large for a patient who got the
option that was unlikely for patients like them, which happens when the offer chance is near 0 or
1, that is, when the offer was *easy* to predict. The plain reading of "hard to predict" (an offer
chance near one half) gets a weight near 2. The page then contradicts itself at line 167-169: the
probability limits exist so that a patient "whose offer was almost certain or almost impossible"
gets no extreme weight. That sentence is right, and it describes the patients the earlier phrase
says get less weight.

Evidence: the clever covariate of point-treatment TMLE
(`docs/technical-reference/point-treatment-tmle.md`); the overlap report on this fit ("Weights by
arm", top 1% of weights hold 1.7% of the total because no offer chance is near 0 or 1; offer
chances run 0.266 to 0.767).

Fix: "giving more weight to patients who got the option that was unlikely for patients like them."
Same length; it also sets up the probability-limits sentence.

### 2. (minor) "The adjustment removes the bias" drops the condition on the treatment model

Line 147: "The adjustment removes the bias a slightly wrong outcome model would leave."

What is wrong: the update removes the first-order bias of the outcome model only when the treatment
model is close to right; with both models wrong a bias remains. The three conditions moved to "Go
deeper", so the main path now states the benefit without its condition (R7: the condition stays in
the sentence). The before page did not make this claim.

Fix: "When the treatment model is close to right, the adjustment removes most of the bias a
slightly wrong outcome model would leave."

### 3. (minor) The plain definition of the treatment-side strength does not match `cf_d`

Line 214-216: "A missing confounder's strength here is the share of what the covariates leave
unexplained, in the score and in the offer weights, that it would explain."

What is wrong: correct for the score side (`cf_y`, "its share of the residual outcome variation").
For the weights, `cf_d` is $1 - R^2_{\alpha \sim \alpha_s}$, the share of the weights' average
square (second moment of the Riesz representer) that only the confounder would add. Its
denominator is the whole second moment, not a part the covariates leave unexplained. Read
literally, the part of the weights the covariates cannot produce is exactly the confounder's
contribution, so "the share of it that the confounder would explain" would be 1. The printed
benchmark note says it plainly: "cf_d the share of the average squared weight that only they would
add".

Evidence: `validation-methods.md` line 822 ("`cf_d` is its share of the representer's second
moment") and the benchmark table at line 1236; the summary note of
`result.sensitivity.omitted_confounding(...)` in the run.

Fix: "A missing confounder has two strengths here: the share of the score's variation left after
adjustment that it would explain, and the share of the offer weights' average square that only it
would add."

### 4. (minor) DR-TMLE: "only when the treatment probabilities are known" is too narrow, and the paragraph omits that TMLE is then valid too

Line 336-338: "DR-TMLE (`drtmle`) adds corrections meant to keep the interval valid when one helper
model is wrong; the package has shown this only when the treatment probabilities are known".

What is wrong: the owning page also gives a conservative (so valid) interval for a correctly
specified parametric treatment model, so "only" is false. It also says that in every case an
analyst can name before a fit, ordinary TMLE's interval is valid or conservative whenever the
DR-TMLE interval is, which is what a reader deciding whether to switch needs. The ledger row
"DR-TMLE claim: corrected: shown only with known treatment probabilities" carries the same
narrowing.

Evidence: `dr-tmle/index.md` line 33-35 ("valid for a declared known mechanism and conservative for
a correctly specified parametric mechanism") and line 98-100. Run: `drtmle` reports [1.422, 1.603]
on the quickstart data, as TMLE does.

Fix: "...; the package has shown this only when the treatment probabilities are known or the
treatment model is a correctly specified parametric one, and in those cases the ordinary TMLE
interval holds as well ([DR-TMLE](...))." Update the ledger row.

### 5. (nit) "slow" does not fit the cap-on-weights row

Line 209-210: "for each check deferred because it is slow or needs an argument". The cap row reads
"not run by default because it retargets the fit". Retargeting is a cost opt-in, so "slow" is
close; "because it refits or retargets the models, or needs an argument" matches the printed
reasons. Also "lists the checks the default call skips" covers three rows that do not apply to
this fit rather than being skipped; "lists the checks that did not run" is exact.

### 6. (nit) The printed `planned_fits` counts the default library, not the fit that follows it

Line 286 and 300-303. The fence prints `planned_fits` with no learners (360 candidate fits) and then
fits two explicit learners (20 fits; run with those learners: `candidate fits=20`). The paragraph
does frame the count under "When you leave out both learners", so it is accurate; "called without
learners, as in the fence, it prints 360 candidate fits" would stop a reader from taking 360 as
the cost of the fit just run.

### 7. (nit) The 1.24 to 1.79 range is for the point estimate (round-1 nit 8, still open)

Line 233-235. True at `rho = 1`; the printed 95% one-sided limits [1.161, 1.865] also exclude zero.
Optional.

### 8. (nit) "push the other way" is ambiguous

Line 126-127: "`prior_utilization` and `medication_burden` push the other way." In `linear_dgp`,
`prior_utilization` lowers the offer chance (-0.2) and raises the score (+0.5), and
`medication_burden` raises the offer chance (+0.1) and lowers the score (-0.8). So each moves the
offer and the score in opposite directions, which is the reading the sentence needs; a reader may
take it to mean both lower the offer and the score. Optional: "each move the offer chance and the
score in opposite directions".

### 9. (nit) Output-guide link placement (round-1 nit 10, still open)

Optional, as in round 1.

### 10. (nit) Key: section names are stale

`key.md` quiz answers cite "The question and the estimand" and "A comparison with a known cause";
the headings are now "The question to answer" and "Why a simple comparison misleads". The answers
themselves match the page and the run (Q2 1.42 to 1.60; Q3 1.62 and 0.12; Q4 three no, overlap
partly; Q7 matches lines 310-312 and 323-326).

## Checks with no finding

- Opening and result paragraph: 1.513 [1.422, 1.603]; difference in means 1.6205; gap 0.12 is 8%
  of 1.5; `age` not in the propensity; constant effect, so ATT equals ATE (`make_linear_ate` notes).
- "the only pass-or-fail check, equations solved, passed": the Checks table holds one row,
  `equations solved` `passed`; every other ran row is `completed` (status contract: no pass or fail
  rule). Header "nothing needs attention".
- Overlap row: "0.0% of units were capped at [0.015, 0.985], so the estimate does not lean on the
  cap"; the page's reading is exact.
- Effective sample size above 97% of each arm: `support()` gives eff. share 0.973 (treated) and
  0.972 (control); note [1] "keeps an effective 97%". The dropdown's plain gloss of effective sample
  size matches the note's definition.
- Probability limits sentence (line 167-169): header [0.01471, 0.9853]; the bounds clip each offer
  chance so one over it stays finite; accurate.
- Interval reading: sides differ by 0.000026 (< 0.0001), `interval_scale` `skew_t`, "250 or more
  degrees of freedom"; `supported`.
- Robustness value 0.514 (point), reading as printed; benchmark 0.870 / 0.020, 1.513 to 1.775
  without `discharge_risk`; range [1.237, 1.788], "range excludes 0"; E-values 3.52 and 3.34,
  approximate conversion.
- Binary example: "Out-of-fold predictions: 10 folds", 0.217 [0.173, 0.260], the log-odds note;
  `planned_fits` 360 candidate fits with default learners (20 fits); the 30 to 120 s cost was timed
  in round 1 (108 s).
- `q_bounds` paragraph: matches the refusal reason in `tmle.py` and `cv-tmle.md` ("the outcome scale
  is taken from every observed outcome, held-out rows included ... no shipped result covers that
  scale"); "no cross-fitted route" for an outcome with no statable range matches the refusal's
  advice to fit in sample.
- `adaptive_iptw` clause: `.ci` raises with an estimated mechanism (run).
- `effect.available_methods()`: four fit, "8 do not".
- Collaborative TMLE: see round-1 finding 4 above.
- Dropdowns hold only formulas, the graph and its exact assumptions, the death strategy (an
  estimand definition with no effect on these numbers), interval construction, probe numbers, and
  the evidence table. The main path keeps a plain reading of each (the plain conditions table, the
  interval reading, the readings of the assessment). No main-path explanation sits only in a
  dropdown.
- Claim ledger against the before page: every before claim is kept, moved, or dropped with a
  reason. "Only the Checks table passes or fails ... a Results row is not a pass" survives as "the
  only pass-or-fail check"; "one interval that contains the truth does not show the method works"
  and "no study covers this unbounded law" survive in the limits paragraph (line 266-268). The two
  ledger corrections from round 1 are made. The ledger has no row for the new plain claims of
  findings 1 to 3, which are additions rather than losses.
