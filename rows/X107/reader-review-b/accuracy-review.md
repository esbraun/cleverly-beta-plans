# Accuracy review: X107 part (b), getting started

Scope: `git diff claude/project-thread-55nl39..x107-b -- docs/getting-started/` (`quickstart.md`,
`index.md`) at x107-b `992b415d9`. Findings in scope: GS-U1 to GS-U5, GS-P1; plan "Part (b)" and
rev 2 M4. Cell ids are the `L<n>` ids of `quickstart.reader.md` (rendered to
`/tmp/claude-0/x107-acc-b`); line numbers are `docs/getting-started/quickstart.md`.

**Verdict: fix then merge.**

Counts: blocker 0, major 4, minor 2, nit 6.

Key: approved with two corrections (see "Answer key and Q7"). No persona round has run yet, so no
quiz answers were graded.

## What I ran

- Every quickstart fence, verbatim, at full size (`n=2_000`, the million-row population), in
  sequence in one namespace. All printed numbers below come from that run.
- `python scripts/render_for_reader_review.py docs/getting-started/quickstart.md` (PASS, 1,974
  main-path words of 2,000) and the same for `index.md` (PASS, 312 words).
- `pytest -q tests/unit/test_documentation_runtime.py::test_every_nonsemantic_example_runs -k
  "quickstart or getting"`: 2 passed (installation and quickstart, shrunken size).
- `pytest -q tests/unit/test_documentation_links.py`: 5308 passed. Each anchor the rewrite adds was
  also matched against its heading by hand.
- `effect.available_methods()`, `planned_fits` on the continuous and binary questions, a
  default-library fit of the binary example (timed), the three alternative methods on the
  quickstart data, and a cross-fitted continuous fit with `q_bounds`.

## Findings

### 1. (major) DR-TMLE is said to keep a valid interval with one model wrong

L316, line 322-324: "DR-TMLE (`drtmle`) keeps a valid interval when one of the two helper models is
wrong".

What is wrong: false as stated. The owning page says the one-wrong interval is established only in
narrow cases and is not established in the case a reader of "On your own data" will be in.

Evidence: `docs/technical-reference/dr-tmle/index.md`, "The release claim, in brief": "The one-wrong
interval is valid for a declared known mechanism and conservative for a correctly specified
parametric mechanism. With the mechanism wrong, the interval is not established, even for a
correctly specified parametric outcome regression. With a data-adaptive learner for the consistent
nuisance it is not established." Also "Ordinary TMLE is doubly robust for consistency and singly
robust for inference. DR-TMLE narrows that gap. It closes it only in the cases the theorem lists."

Fix: for example "DR-TMLE (`drtmle`) adds correction steps aimed at the case where one of the two
helper models is wrong; its interval survives that only in the cases [DR-TMLE](...) lists, such as
known treatment probabilities." The sentence sits under "Go deeper", so it costs no main-path words.

### 2. (major) `effect.planned_fits(random_state=7)` raises on the page's `effect`

L256, line 282-284: "That default fits each candidate on every fold, 360 model fits for this
question, and often takes half a minute to two minutes. `effect.planned_fits(random_state=7)` counts
the fits before you start".

What is wrong: `effect` on this page is the continuous transition-score question. With default
cross-fitting and no `q_bounds`, `effect.planned_fits(random_state=7)` raises the same
`CapabilityError` as `estimate()` ("a cross-fitted fit of a continuous outcome (Y,
family='gaussian') needs a declared q_bounds ..."). The 360 belongs to the binary question, which the
fence never binds to a name (`binary_study.identify(ATE(reference=0)).estimate(...)`). "This
question" therefore points at a question whose call fails. A reader who pastes the call gets an
error.

Evidence (run): continuous `effect.planned_fits(random_state=7)` raises; with `q_bounds=(-20, 20)`
it prints `PlannedFits(fits=20, candidate fits=360, exact)`; the binary question prints the same
(10 folds x 2 models = 20 fits, 120 per candidate, lasso with its own 5 CV folds). The sentence is
prose, not a fence, so no test runs it.

Fix: bind the binary question in the fence (`binary_effect = binary_study.identify(ATE(reference=0))`,
then `binary_effect.estimate(...)`) and write `binary_effect.planned_fits(random_state=7)`; better,
put `print(binary_effect.planned_fits(random_state=7))` in the fence so the fast tier runs it. Say
"360 candidate fits", the label the output prints.

### 3. (major) "fitted in sample instead" drops the condition that makes an in-sample fit valid

L256, line 288-289: "An outcome with no fixed range, like this page's score, is fitted in sample
instead."

What is wrong: the same section has just told the reader to "use flexible models". An in-sample fit
keeps the interval valid only when the models are simple (parametric, a Donsker class); with
gradient boosting fitted in sample it does not. That condition now lives only in "Go deeper"
("`cross_fit=False` | a parametric model class is a Donsker class, so an in-sample fit keeps the
interval valid") and in the three conditions of "Why TMLE with these settings". A reader with an
unbounded outcome who follows the main path fits flexible learners in sample. This is the one place
where moving "Why TMLE with these settings" out of the main path lost something the reader needs
(R7: the condition stays in the sentence).

Evidence: `quickstart.md` lines 300-302 and 311; the refusal message itself (`tmle.py`
`_refuse_unbounded_cross_fitted_scale`) says "Without a known finite support, fit in sample with
cross_fit=False", which the page echoes, but the page's own validity condition is the one the
reader needs.

Fix: "An outcome with no fixed range, like this page's score, is fitted in sample instead, and then
the interval holds only with simple models such as the linear ones above." About ten words; the page
has 26 to spare.

### 4. (major) Collaborative TMLE withholds its interval here, and the paragraph does not say so

L316, line 319-322: "Collaborative TMLE (`collaborative_tmle`) chooses how much of the treatment
model to use, which helps when one covariate almost decides who gets the offer".

What is wrong: the paragraph's job (GS-U3) is when to switch, and it states an interval rule only for
`adaptive_iptw`, which implies the other two report one. The default collaborative fit reports no
standard error, interval or p-value. A reader who switches to it for the strong-predictor case loses
the interval.

Evidence (run): `effect.estimate(method="collaborative_tmle", ...)` on the quickstart data (linear
learners, in sample) and on the binary example (cross-fitted) both raise `CapabilityError` on
`.ci`; `to_frame()` reads `inference = working_mechanism_plugin`, `support = experimental`.
`docs/technical-reference/inference.md` status table: `working_mechanism_plugin` covers CTMLE with
the greedy, ordered, discrete, lasso and learners strategies, roadmap F18.
`docs/user-guide/methods-learners.md:107` "The collaborative fit above reports no confidence
interval". `drtmle` does report one on the quickstart data ([1.422, 1.603]); `adaptive_iptw` with an
estimated mechanism does not, as the page says.

Fix: add "and in its default form reports no interval" to the collaborative clause, and link the
inference status table ([inference](../technical-reference/inference.md)), which owns this fact
("Facts a reader page borrows"), for the rest.

### 5. (minor) The Not run note is said to give a call for every row

L186, line 208-209: "The Not run table names the checks the default call skips, and the first note
gives the call that runs each one."

What is wrong: note [1] gives calls for five of the eight rows (cap on extreme weights, refutation,
covariate benchmark, simulated confounder, worst-case bounds). The other three (DR-TMLE corrections,
missing not at random, missing-data tipping point) do not apply to this fit and have no call. The
before text limited the claim ("for a deferred check, the first note gives the call"); the
simplification made it false, and the ledger does not record it.

Evidence: the printed assessment (Not run table and note [1]).

Fix: "... names the checks the default call skips and why, and for a check that applies, the first
note gives the call that runs it."

### 6. (minor) The E-value is an approximation for this outcome, and the page states it as exact

L186, line 232-234: "a missing confounder would need a risk ratio of 3.52 with both the offer and the
score to explain the effect away, and 3.34 to move the interval to zero."

What is wrong: the score is continuous, so there is no risk ratio with it. The code converts the
standardized difference to a risk-ratio scale and marks the result approximate. The numbers are
right; the statement drops that it is an approximation.

Evidence: `docs/technical-reference/validation-methods.md`, "E-value": "Gaussian ATE ... standardize
by the observed outcome standard deviation ... and mark the result approximate"; "The resulting
conversion is $RR \approx \exp(0.905d)$. This retains an approximate analysis, not an exact
continuous-outcome risk ratio." Printed row: 3.52 and 3.34 (verified).

Fix: "... would need a risk ratio of about 3.52, after the code converts the score difference to a
risk-ratio scale, ..." or one clause saying the E-value is approximate for a score.

### 7. (nit) "the fit below" now points up

L295, line 305: "Each setting of the fit below matches a feature of this problem." The section moved
under "Go deeper"; the fit is above. Fix: "the fit above" or "the quickstart fit".

### 8. (nit) The benchmark range is for the point estimate only

L186, line 230-231: "could, at worst, move the estimate anywhere from 1.237 to 1.788, a range that
stays well above zero." True as written (bias range at `rho = 1`). The printed 95% one-sided limits
[1.161, 1.865] add sampling error and also exclude zero. Optional: "and with sampling error, 1.16 to
1.87" so a reader does not take the range for an interval.

### 9. (nit) The binary output has no reading

L256, after the fence at line 263-278: the summary prints (0.217, [0.173, 0.260], 10 folds, the
log-odds note) and the prose moves straight to the default library. R5 asks for two to four
sentences; one sentence pointing at "Out-of-fold predictions: 10 folds" and the interval suffices.

### 10. (nit) The output guide link is not at the first printed table

Line 157: GS-U4 and the plan put the `reading-output.md` link at the first printed table, which is
`effect.summary()` (L47). The link sits after the second. Its wording ("in this summary and in the
assessment below") is accurate, so moving it is optional.

### 11. (nit) The plan's `#learner-choices` link is missing

Plan GS-U1 links `methods-learners.md#learner-choices` and `#count-the-model-fits-before-a-long-run`;
only the second is on the page. The "Choose the next path" list links the guide itself, so nothing is
lost.

### 12. (nit) "360 model fits"

Line 282: the output calls these "candidate fits"; the lasso candidate also runs its own 5-fold CV
inside each, which the count does not include. Folded into the fix of finding 2.

## Checks with no finding

- Benchmark and bounds numbers: 0.870 (cf_y), 0.020 (cf_d), 1.513 to 1.775 without
  `discharge_risk`, range [1.237, 1.788] "range excludes 0": no finding.
- E-value numbers 3.52 and 3.34: no finding (wording in finding 6).
- Robustness value 0.514 and its reading: no finding.
- Interval paragraph: sides differ by 0.000026 (< 0.0001), `interval_scale` `skew_t`, `supported`,
  estimate 0.013 from the truth: no finding.
- Default learner library: three scikit-learn candidates (HistGradientBoosting, RandomForest, lasso),
  combined by cross-validated meta-learner weights (`learners/library.py`,
  `super_learner.py` meta_learner `auto`): no finding.
- Time claim: a default-library fit of the binary example took 108 s on 4 vCPU, inside "half a
  minute to two minutes" (CLAUDE.md: 30 to 120 s): no finding.
- `q_bounds` rule: a cross-fitted continuous fit without it refuses with the quoted reason; with
  `q_bounds=(-30, 30)` passed to `estimate()` it fits (1.513 [1.422, 1.604]); the
  `cv-tmle.md#fold-and-outcome-scale-rules` heading exists and gives the rule: no finding (the
  in-sample sentence is finding 3).
- Binary cross-fitted example: runs without `q_bounds`, 10 folds, 1.7 s at full size, 0.217
  [0.173, 0.260]: no finding.
- `adaptive_iptw` clause: fits no outcome regression, interval only with declared treatment
  probabilities (`adaptive-iptw.md` table; run: estimated mechanism raises on `.ci`): no finding.
- `effect.available_methods()` lists the four methods and "8 do not", matching the summary: no
  finding.
- Every link target and anchor in both pages: no finding (link test, and each new heading checked).
- `index.md` routing rows: each guide and example covers its question. Survival guide and
  `longitudinal-survival.ipynb` (readmission, death first, leaving follow-up);
  `longitudinal.md` and `sequential-offers.ipynb` (weekly offers that change later behavior);
  `estimands.md` (known regimes, MTP, incremental) and `interventions.ipynb` (high-risk-only and
  raised-chance policies); `#a-curve-over-a-continuous-dose` and `dose-response.ipynb` (0% to 40%);
  `conditional-effects.md`, `#learned-treatment-rules`, `conditional-effects.ipynb`,
  `treatment-rules.ipynb`; `trial-with-external-data.md` and its notebook;
  `#controlled-direct-effects` and `population-impact.ipynb` (a visit within 7 days guaranteed for
  everyone). M4 holds: the row names controlled direct effects only, no mediation. `installation.md`
  says what Arrow input needs: no finding.
- GS-U5 comment and `data-design.md` link; GS-U2 links; GS-U4 `capabilities.md` and
  `data-design.md` in the next-path list: no finding.
- Mechanical report: gated measures pass, no dropdowns, no tables under three rows: no finding.
- Main path versus "Go deeper": the plain paragraph before the estimate fence keeps what the reader
  needs to run and read the fit, and "Other methods" is a comparison that R2 places after the
  conclusion. The one loss is the in-sample condition (finding 3).
- Claim ledger against the rewrite: every before claim has a fate except the two noted below.

## Answer key and Q7

Q7 is approved: only this page answers it, and the answer needs both "Estimate the effect" and "On
your own data", so it is not guessable. Q1 to Q6 answers match the page and the run.

Corrections before the persona round:

1. Q7 answer, "a cross-fitted continuous fit (which needs `q_bounds`) is not possible": it is
   possible with a declared range; the point is that this score has no known range to declare. Say
   so, and add that an outcome with no fixed range is fitted in sample with simple models (the
   condition of finding 3), so the key matches the fixed page.
2. Ledger row "explanation of Checks / Results / Not run tables": record that "and why" and the
   "for a deferred check" qualifier were dropped (the source of finding 5; restore them), and give a
   reason for dropping "`assessment.to_frame()` lists every row with its status" (redundant with the
   printed note [2]). Record the dropped link "The methods and learners guide explains both" as
   redundant with the next-path list.
