# X109 PR A accuracy and implementation review 2

Verdict: fix then pass (0 blockers, 2 major, 4 minor).

Reviewed: commit `ffbcc47e` (round-1 fixes, including quickstart.md:382), plus the uncommitted
`git diff HEAD` of `docs/user-guide/capabilities.md` and `tests/unit/test_documentation_capability_map.py`,
against key.md as amended.

Checks run:
- `pytest -q tests/unit/test_documentation_capability_map.py`: 3 passed. The matrix parser still
  finds 41 families; the mutation controls are unchanged and still real.
- `ruff check` and `ruff format --check` on the test and the page: pass.
- `pytest -q -n 4 tests/unit/test_documentation_links.py tests/unit/test_documentation_prose.py`:
  **1 failed**, 5450 passed (finding 1).
- `python -m tests.prose`: no gated finding on capabilities.md (advisory: 3 sentences over 30 words,
  longest 43 at line 137).
- `render_for_reader_review.py`: PASS at **2000 of 2000** main-path words, with no slack left.
- `nox -s docs` not run.

## Round-1 findings

| # | status |
| --- | --- |
| 1 learned two-time rule | fixed: `LTMLE(regimens=LearnedRegimen())`, called directly, with a link to longitudinal.md "Declare a dynamic rule" |
| 2 `causes=` | fixed: `causes=` on `TimeToEvent` or a mapping in `outcome=` |
| 3 ruff format | fixed (format and check pass). Test annotations not added; not gated |
| 4 hazard option | fixed: `survival_model="hazard"` with `targeting="one_step"` |
| 5 section intro | fixed ("Two rows, the trend and the learned rule, also give the form for a treatment that repeats") |
| 6 "capability row" | fixed: `effect.available_methods()` |
| 7 ledger owner | fixed in key.md |
| 8 EP subject | fixed by rewrite ("The EP learner fits no target other than a conditional effect and a learned rule"); see finding 6 for the ledger |
| 9 quickstart link text | fixed in `ffbcc47e`, but the new sentence is an unjudged prose finding (finding 1) |
| 10 theory-link check | not adopted; it was a nit, so acceptable |

## Key

Approved, with one more amendment. Q5's answer is stale: the page now has the row "How do I use my
own scikit-learn models?" (`outcome_learner=`, `treatment_learner=`, `ModelSpec`, linking
methods-learners.md "Learner choices", a heading that exists at methods-learners.md:253). The answer
should be that row; drop "the page does not cover it". Q7 as amended is hard enough: the scenario
does not echo the row's wording.

## Findings

### 1. major: the fast tier fails on an unjudged prose finding from the quickstart edit

Evidence: `tests/unit/test_documentation_prose.py::test_every_finding_carries_a_judgment` fails with
`Finding(file='docs/getting-started/quickstart.md', rule='unlinked-claim', line=382, text='Read what
cleverly can estimate for every kind of question the package answers, and why it refuses a request
it cannot answer correctly.')`. The finding comes from the round-1 fix 9, committed in `ffbcc47e`.

Fix: judge the finding. Either reword the line so that the claim is the link's own, or run
`python -m tests.prose --update` and record `accepted: <reason>` in `tests/prose-report.md`. Then
rerun the prose test.

### 2. major: the opening states the causal conditions too strongly for some rows and misses others

Quoted: "Every answer is causal only if the data hold every common cause of the treatment and the
outcome, and every kind of person had a real chance of each option."

Wrong:
- **The overlap condition is false for some rows.** It is not needed for the incremental rows, whose
  point is to drop it. estimands.md "Incremental propensity-score interventions" says
  "`Incremental(delta)` ... avoids a conventional positivity requirement" (estimands.md:623-625).
  longitudinal.md says "It needs no treatment positivity at a tilt node" (longitudinal.md:871).
  A modified treatment policy needs support only for the shifted dose, not for "each option".
- **The condition list is incomplete for others.** The time-to-event and treatment-over-time rows
  also need dropout to depend only on recorded data. The hazard contract lists "censoring at random
  given (A, W)" as an identification condition (longitudinal-tmle.md hazard table, row
  "identification"). The missing-outcome row needs the same of missingness.
- **"Only if" makes it a necessary condition.** For a randomized trial, or a declared known
  mechanism, the first condition holds by design.

As written, the sentence would steer a reader away from the one row built for poor overlap.

Fix, keeping it short: "Most answers are causal only if the data record every common cause of the
treatment and the outcome (and of dropout, when people leave the study), and every kind of person
had a real chance of each option the question compares. Some questions, such as changing the odds
of treatment, relax the second condition; each row's guide page states what its answer needs."

### 3. minor: the opening says every estimator fits both models and corrects

Quoted: "`cleverly` estimates causal effects with targeted maximum likelihood estimation (TMLE) and
related estimators. Each fits a model of the outcome and a model of who gets the treatment, then
runs a correction step that uses the treatment model to remove the bias the outcome model leaves."

Wrong: the page's own rows contradict "Each":
- `GComputationMethod` uses outcome models alone and `IPWMethod` uses weights alone (row "What do
  simpler estimators say").
- `AdaptiveIPTWMethod` uses "no outcome model" (its row; adaptive-iptw.md:6 "The estimator fits no
  outcome regression").
- `ParametricGFormulaMethod` runs no correction step (parametric-gformula.md:314-315: "No
  fluctuation exists").

Fix: "TMLE fits a model of the outcome and a model of who gets the treatment, then runs a
correction step ...; the related estimators on this page use one of the two models, or both
without that step."

### 4. minor: the mediation sentence now reads as if every split of an effect is unimplemented

Quoted: "Mediation effects, which split an effect into the part that runs through a later variable
and the rest, are roadmap item [X5](../roadmap.md)."

Wrong: X5 is "Natural and interventional mediation effects" (roadmap.md:1013). Two kinds of split
ship, and both sit in the tables:
- the `Separable` row ("splits the treatment's effect on the two events", survival.md:446-489);
- controlled direct effects.

Round 1 kept these apart with the sentence the rewrite removed, and the ledger row "unimplemented
... kept, made precise: separable effects and CDE ship" still claims it. The generic gloss now
contradicts the `Separable` row.

Fix: "Natural and interventional mediation effects, which split an effect into the part that runs
through a later variable and the rest, are roadmap item X5; controlled direct effects and separable
effects on two events, in the tables above, ship." Alternatively, update the ledger row and accept
the imprecision, but the first fix costs eight words. The word budget is at 2000 of 2000, so trim
elsewhere.

### 5. minor: declared limits are a design argument, not a `ModifiedTreatmentPolicy` option

Quoted: "`ModifiedTreatmentPolicy` with declared limits, or a learned or tuned cap".

Wrong: estimands.md "Modified treatment policies" (582-585) declares the dose range with
`Support(lower, upper)` passed as `treatment_support=` to `PointTreatment` (or `TMLE.fit`). The
learned and tuned caps (`DoseQuantile`, `SupportBoundary`, estimands.md:594-605) are policy inputs,
so that half is right.

Fix: "`treatment_support=` on the design for declared limits; a learned or tuned cap
(`DoseQuantile`, `SupportBoundary`) on the policy".

### 6. minor: three ledger rows no longer match the page

- **"EP: ... sets LearnedRule(loss="ep") rule; nothing else | kept".** The page now says only "The
  EP learner fits no target other than a conditional effect and a learned rule". The
  `LearnedRule(loss="ep")` spelling and "whose value keeps its interval" are gone. Mark the row
  simplified, with the owner estimands.md "Learned treatment rules" (`loss="ep"`) and
  point-treatment-tmle.md "The EP rule learner".
- **"roadmap states evidence for a release claim | kept".** The sentence was removed. Mark it
  dropped, with the owner docs/roadmap.md.
- **"unimplemented ... separable effects and CDE ship".** See finding 4. If the page is not
  changed, mark the clause moved to the table rows.

The other ledger rows still hold.

## New claims checked and found correct

- "Most rows run through `CausalStudy`; a few name an estimator you call directly". The direct ones
  are `DoseResponseTMLE`, `StructuralNestedMean` and `LTMLE(regimens=LearnedRegimen())`
  (study.py:5469-5480).
- "`cleverly` marks a result experimental when no validation study covers its setup". This matches
  the support-label wording on estimands.md:643-645 and dose-response.
- MSM gloss: "a line or curve across the options" is consistent with estimands.md "Marginal
  structural models".
- "efficient plug-in (EP) learner" matches conditional-effects.md:169 and the technical page :221.
- IPTW row: "treatment weights alone (IPTW), tuned to the outcome, and no outcome model". The
  estimator fits a reduced regression of the outcome on the propensity and no outcome regression
  (adaptive-iptw.md:6).
- DR-TMLE row: "The default interval needs both models close to right". dr-tmle/index.md:28 says
  "valid when both nuisances are consistent at the product rates", and survival.md:675-676 says the
  same.
- Front-door ("through a fully observed path") and instrumental-variable ("a variable that moves
  the treatment and nothing else") glosses are loose but not false for a reader page, and both are
  on the out-of-scope list (no roadmap item).
- `LongitudinalTreatment` "one row per person" (wide columns per time), `LongPanel` "one row per
  person and time" (`unit`, `time` parameters).
- `targeting_curve` "the gain over a random choice" matches its docstring (study.py:6170, "How
  much treating by an external priority score first gains over treating at random").
- `Separable` "splits the treatment's effect on the two events" matches survival.md:448-450.
- "studies cover three to five times" matches the matrix family "Longitudinal evidence at three to
  five decisions".
- Variable-importance row: `variable_importance_plan` "Count the model fits
  :func:`variable_importance` would make, without fitting any" (the `variable_importance_plan` docstring), and
  the p-values are adjusted by Benjamini-Hochberg (variable_importance.py:474).
- Trial row: "correcting for how they differ" matches trial-with-external-data.md:5-7 ("learn how
  their outcomes differ from the trial's, remove that difference").
- Continuous-time "default method only" and the trial's "only method" still hold
  (`_continuous_methods`, `_trial_methods`).
