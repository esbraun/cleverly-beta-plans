# Part (c) reader-review rounds

## Round 1 (persona + accuracy)
- Persona: quiz answered from the page; blocking flags on the opening (no answer), protocol not
  matching the data, undefined protocol fields, roles/design vocabulary, unread outputs, TMLE
  purpose, binary outcome with LinearRegression, inner folds, assess vocabulary, benchmark reading,
  overlap plot reading, few-cluster vocabulary. Tells: narration, X-not-Y habit.
- Accuracy: key.md missing (copy failed; rewritten). Majors: PAR row direction; assess arguments
  need include_refits. Minors: strata in adjustment; MOVER scope; C-TMLE no interval; support-label
  definition; variable_importance gloss; mechanism_law; lost claims; protocol mismatch;
  replayability wording.
- All fixed in the round 2 draft (commit "WIP workflow rewrite (part c)").

## Round 2 (persona + accuracy)
- Persona: Q1-Q7 correct; opening gave the answer. Blocking flags: protocol effect on estimate,
  random weights, optional weights/cluster, "typed object", overlap "partly", TMLE before defined,
  "learners", learner_folds/repeats, estimating equation, probability limits, strengths, benchmark
  conclusion and units, overlap plot reading, floor/status string, omitting cluster. Tells:
  narration opener, repeated answer, q_bounds aside, no-cluster aside.
- Accuracy: key approved (Q7 tightened to page-only parts). Major: C-TMLE refuses clusters (also
  a code issue: available_methods() lists collaborative_tmle as yes on a clustered study).
  Minors: cross-fitting "cannot", inner folds weigh not choose, q_bounds range source, "small
  because", "the condition", Not run note qualifier, 40 threshold, time zero alignment.
- All fixed in commit "WIP workflow round 2 fixes".

## Round 3 (persona)
- Q1-Q7 correct; opening gave the answer. Blocking flags: "contrast", protocol fields as free text
  and assumption_rationale, how to choose adjustment columns, well-defined treatment, "marked
  partly", folds rule for own data, "estimating equation ... among other conditions", sensitivity
  reading not brought together, refute expected column, "some methods", floor value, a plain line on
  an interval that includes 0. Tells: restated output digits, narration of the Not run table,
  stacked qualifiers, X-not-Y habit, imperative headings, backticks.
- Fixed in commit "WIP workflow round 3 fixes"; estimand table moved under Go deeper.
- Three rounds without a strict pass: reported to the maintainer (decision card), recommending a
  fourth round, as for part (b).

## Round 4 (persona) and accuracy round 3
- Persona: Q1-Q7 correct (Q7 with doubt about "cross-validated estimate"); opening gave the answer.
  Blocking flags: cross-validated estimate undefined, raw gap used before defined, model-check row
  not read, offer-side strength scale, next step for experimental, cluster reason placed under
  Report. Tells: forward narration, stacked few-cluster thresholds, X-not-Y.
- Accuracy round 3: major, "five times ... ten times" misreads the robustness value (equal
  strengths only); minors: cv_evaluation meaning, floor 10 is family-specific, Not run note reasons,
  adjustment rule (now the disjunctive form: causes of treatment or outcome), well-defined
  treatment covers both levels, "both groups are large".
- Fixed in commit "Workflow page: answer reader round 4 and accuracy round 3": cluster reason and
  this fit's multiplier moved to Describe the data; thresholds to a Details dropdown (exact
  conditions only).
